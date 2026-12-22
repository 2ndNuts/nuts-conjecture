"""Tests for the independent cyclic-necklace synergy verifier."""

from __future__ import annotations

import json
import math
import sys
import unittest
from fractions import Fraction
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXPERIMENTS = ROOT / "experiments"
if str(EXPERIMENTS) not in sys.path:
    sys.path.insert(0, str(EXPERIMENTS))

import cyclic_necklace_synergy_theorem as theorem


class FamilyAndInputTests(unittest.TestCase):
    def test_k_starts_at_two_and_rejects_bool(self) -> None:
        for invalid in (True, False, 1, 0, -1, 2.0, "2"):
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    theorem.validate_k(invalid)  # type: ignore[arg-type]

    def test_block_word_is_balanced_primitive_and_has_expected_length(self) -> None:
        for k in (2, 3, 8, 17):
            with self.subTest(k=k):
                word = theorem.block_word(k)
                self.assertEqual(len(word), 4 * k)
                self.assertEqual(sum(word), 2 * k)
                self.assertTrue(theorem.is_primitive_word(word))

    def test_phase_history_and_next_use_zero_based_index(self) -> None:
        self.assertEqual(theorem.phase_history(2, 0), (0, 0, 0, 0, 1, 1, 1, 1))
        self.assertEqual(theorem.phase_history(2, 1), (0, 0, 0, 1, 1, 1, 1, 0))
        self.assertEqual(theorem.next_value(2, 0), 0)
        self.assertEqual(theorem.next_value(2, 4), 1)
        with self.assertRaises(ValueError):
            theorem.phase_history(2, 8)

    def test_prefix_validation_rejects_wrong_shape_and_non_bits(self) -> None:
        with self.assertRaises(ValueError):
            theorem.fair_half_starts((0, 1), 2)
        with self.assertRaises(ValueError):
            theorem.fair_half_starts((0,) * 7 + (2,), 2)
        with self.assertRaises(ValueError):
            theorem.fair_half_starts((0,) * 7 + (True,), 2)


class FairCutObservationTests(unittest.TestCase):
    def test_periodic_fair_starts_and_coarse_residue_match_phase(self) -> None:
        for k in (2, 3, 7, 16):
            size = 4 * k
            for phase in range(size):
                with self.subTest(k=k, phase=phase):
                    prefix = theorem.phase_history(k, phase)
                    self.assertEqual(
                        theorem.fair_half_starts(prefix, k),
                        tuple(
                            sorted(
                                ((k - phase) % size, (3 * k - phase) % size)
                            )
                        ),
                    )
                    observation = theorem.coarse_cut_observation(prefix, k)
                    self.assertTrue(observation.valid)
                    self.assertEqual(observation.residue, (-phase) % k)

    def test_total_extractor_keeps_invalid_prefixes(self) -> None:
        all_zero = (0,) * 8
        alternating = (0, 1) * 4
        self.assertEqual(
            theorem.coarse_cut_observation(all_zero, 2),
            theorem.CutObservation.invalid(),
        )
        self.assertEqual(
            theorem.coarse_cut_observation(alternating, 2),
            theorem.CutObservation.invalid(),
        )

    def test_child_rule_rejects_invalid_cut(self) -> None:
        with self.assertRaises(ValueError):
            theorem.child_prediction(0, 1, theorem.CutObservation.invalid())


class KollektivProbeTests(unittest.TestCase):
    def test_probe_positions_advance_by_one_mod_period(self) -> None:
        for k in (2, 5, 13):
            size = 4 * k
            positions = tuple(time % size for time in theorem.probe_times(k, size))
            expected = tuple((k - 1 + sample) % size for sample in range(size))
            self.assertEqual(positions, expected)

    def test_every_complete_probe_cycle_is_balanced(self) -> None:
        for k in (2, 3, 8):
            size = 4 * k
            for phase in range(size):
                with self.subTest(k=k, phase=phase):
                    values = theorem.probe_values(k, phase, 3 * size)
                    for block in range(3):
                        selected = values[block * size : (block + 1) * size]
                        self.assertEqual(sum(selected), 2 * k)

    def test_finite_probe_frequency_obeys_residual_bound(self) -> None:
        for k in (2, 5):
            size = 4 * k
            for phase in range(size):
                for count in (1, size - 1, size, size + 3, 2 * size + 1):
                    frequency = theorem.probe_one_frequency(k, phase, count)
                    deviation = abs(frequency - Fraction(1, 2))
                    self.assertLessEqual(
                        deviation, theorem.probe_residual_bound(k, count)
                    )

    def test_cutoff_contains_exactly_one_probe_value(self) -> None:
        for k in (2, 9):
            size = 4 * k
            selected = tuple(
                time
                for time in range(size)
                if time >= k - 1 and (time - (k - 1)) % (size + 1) == 0
            )
            self.assertEqual(selected, (k - 1,))
            for phase in range(size):
                prefix = theorem.phase_history(k, phase)
                self.assertEqual(
                    theorem.selection_hint(prefix, k),
                    theorem.probe_values(k, phase, 1)[0],
                )


class FactorizationAndRiskTests(unittest.TestCase):
    def test_k_two_fixed_four_quadrant_table(self) -> None:
        expected = {
            0: (1, 0, 0, 0),
            1: (0, 0, 1, 0),
            2: (0, 0, 0, 0),
            3: (0, 1, 1, 0),
            4: (0, 1, 0, 1),
            5: (1, 1, 1, 1),
            6: (1, 1, 0, 1),
            7: (1, 0, 1, 1),
        }
        records = {record["phase"]: record for record in theorem.phase_records(2)}
        for phase, values in expected.items():
            baseline, hint, coarse, target = values
            record = records[phase]
            self.assertEqual(
                (
                    record["baseline"],
                    record["hint"],
                    record["coarse_cut"],
                    record["next"],
                ),
                (baseline, hint, coarse, target),
            )

    def test_features_are_bijective_with_phase_and_full_future(self) -> None:
        for k in (2, 3, 8, 17):
            result = theorem.verify_case(k)
            self.assertEqual(result["feature_state_count"], 4 * k)
            self.assertEqual(result["causal_state_count"], 4 * k)
            self.assertFalse(result["state_count_compression"])

    def test_child_rule_is_exact_for_every_phase(self) -> None:
        for k in (2, 3, 11):
            for record in theorem.phase_records(k):
                observation = theorem.CutObservation.valid_residue(
                    int(record["coarse_cut"])
                )
                prediction = theorem.child_prediction(
                    int(record["baseline"]), int(record["hint"]), observation
                )
                self.assertEqual(prediction, record["next"])

    def test_fraction_brier_formulas_match_enumeration(self) -> None:
        for k in (2, 3, 8, 17, 64):
            result = theorem.verify_case(k)
            expected = {
                name: f"{value.numerator}/{value.denominator}"
                for name, value in theorem.analytical_brier_risks(k).items()
            }
            self.assertEqual(result["analytical_brier_risks"], expected)
            for name, risk in expected.items():
                self.assertEqual(result["enumerated"][name]["brier_risk"], risk)

    def test_log_risk_formulas_match_enumeration(self) -> None:
        for k in (2, 3, 9, 64):
            result = theorem.verify_case(k)
            expected = theorem.analytical_log_risks_bits(k)
            for name, risk in expected.items():
                self.assertTrue(
                    math.isclose(
                        result["enumerated"][name]["log_risk_bits"],
                        risk,
                        rel_tol=0.0,
                        abs_tol=1e-14,
                    )
                )

    def test_each_feature_strictly_improves_B_but_each_ablation_is_ambiguous(
        self,
    ) -> None:
        for k in (2, 5, 19):
            result = theorem.verify_case(k)
            risks = theorem.analytical_brier_risks(k)
            self.assertGreater(risks["B"], risks["BV"])
            self.assertGreater(risks["B"], risks["BCbar"])
            self.assertGreater(risks["BV"], 0)
            self.assertGreater(risks["BCbar"], 0)
            self.assertEqual(risks["BVCbar"], 0)
            log_risks = theorem.analytical_log_risks_bits(k)
            self.assertGreater(log_risks["B"], log_risks["BV"])
            self.assertGreater(log_risks["B"], log_risks["BCbar"])
            self.assertGreater(log_risks["BV"], 0)
            self.assertGreater(log_risks["BCbar"], 0)
            self.assertEqual(log_risks["BVCbar"], 0)
            self.assertEqual(
                len(result["enumerated"]["BV"]["ambiguous_groups"]), 2
            )
            self.assertEqual(
                len(result["enumerated"]["BCbar"]["ambiguous_groups"]), 2
            )

    def test_strict_witnesses_have_same_baseline_and_positive_mass(self) -> None:
        result = theorem.verify_case(5)
        v_witness = result["strict_witnesses"]["V_given_B"]
        c_witness = result["strict_witnesses"]["Cbar_given_B"]
        self.assertEqual(v_witness["same_baseline"], 0)
        self.assertNotEqual(v_witness["without_hint"], v_witness["with_hint"])
        self.assertTrue(v_witness["positive_mass"])
        self.assertEqual(c_witness["same_baseline"], 0)
        self.assertNotEqual(c_witness["coarse_zero"], c_witness["coarse_one"])
        self.assertTrue(c_witness["positive_mass"])

    def test_exact_nonzero_cut_value_is_for_full_future_not_next_bit(self) -> None:
        k = 5
        records = theorem.phase_records(k)
        for record in records:
            if record["coarse_cut"] != 0:
                self.assertEqual(record["next"], record["baseline"])
        self.assertEqual(
            len(
                {
                    (
                        record["baseline"],
                        record["hint"],
                        int(record["coarse_cut"] == 0),
                    )
                    for record in records
                }
            ),
            8,
        )


class IIDNegativeControlTests(unittest.TestCase):
    def test_all_iid_atoms_keep_probability_half_and_zero_improvement(self) -> None:
        for k in (2, 3):
            with self.subTest(k=k):
                result = theorem.iid_negative_control(k)
                self.assertEqual(result["joint_atom_count"], 1 << (4 * k + 1))
                self.assertGreater(result["valid_prefix_count"], 0)
                self.assertGreater(result["invalid_prefix_count"], 0)
                self.assertEqual(
                    result["enhanced_conditional_next_one_values"], ["1/2"]
                )
                self.assertEqual(result["baseline_brier_risk"], "1/4")
                self.assertEqual(result["enhanced_brier_risk"], "1/4")
                self.assertEqual(result["brier_improvement"], "0/1")
                self.assertEqual(result["conditional_mutual_information_bits"], 0.0)

    def test_iid_enumerator_rejects_impractical_k(self) -> None:
        with self.assertRaises(ValueError):
            theorem.iid_negative_control(5)


class SplitAndArtifactTests(unittest.TestCase):
    def test_splits_are_disjoint_and_tracked_cases_are_explicit(self) -> None:
        exploration = set(theorem.EXPLORATION_K)
        validation = set(theorem.VALIDATION_K)
        tracked = set(theorem.TRACKED_K)
        self.assertFalse(exploration & validation)
        self.assertFalse(exploration & tracked)
        self.assertFalse(validation & tracked)
        self.assertEqual(theorem.TRACKED_K, (67, 71, 79))
        self.assertTrue(all(theorem.split_for_k(k) == "tracked" for k in tracked))

    def test_artifact_matches_fresh_recomputation_and_holdout_is_unopened(
        self,
    ) -> None:
        artifact_path = ROOT / "results" / "cyclic_necklace_synergy_exact.json"
        recorded = json.loads(artifact_path.read_text(encoding="utf-8"))
        fresh = theorem.build_artifact()
        self.assertEqual(recorded, fresh)
        self.assertEqual(
            recorded["configuration"]["final_holdout_status"], "NOT_OPENED"
        )
        self.assertEqual(recorded["configuration"]["final_holdout_k"], [])
        self.assertEqual(
            [case["k"] for case in recorded["cases"]],
            list(
                theorem.EXPLORATION_K
                + theorem.VALIDATION_K
                + theorem.TRACKED_K
            ),
        )


if __name__ == "__main__":
    unittest.main()
