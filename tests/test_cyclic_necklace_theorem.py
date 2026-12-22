import hashlib
import json
import sys
import unittest
from fractions import Fraction
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "experiments"))

import cyclic_necklace_theorem as cyclic


class FamilyDefinitionTests(unittest.TestCase):
    def test_base_word_is_balanced_primitive_and_has_expected_length(self) -> None:
        for k in range(1, 13):
            word = cyclic.base_word(k)
            self.assertEqual(len(word), 4 * k)
            self.assertEqual(sum(word), 2 * k)
            self.assertTrue(cyclic.is_primitive_word(word))

    def test_invalid_k_phase_and_history_are_rejected(self) -> None:
        for invalid in (0, -1, 1.5, True):
            with self.assertRaises(ValueError):
                cyclic.base_word(invalid)
        with self.assertRaises(ValueError):
            cyclic.history_for_phase(2, -1)
        with self.assertRaises(ValueError):
            cyclic.history_for_phase(2, 8)
        with self.assertRaises(ValueError):
            cyclic.fair_half_starts((0, 1), 2)
        with self.assertRaises(ValueError):
            cyclic.fair_half_starts((0,) * 7 + (2,), 2)

    def test_one_observed_period_and_future_use_zero_based_phase(self) -> None:
        self.assertEqual(cyclic.history_for_phase(1, 0), (0, 0, 1, 1))
        self.assertEqual(cyclic.history_for_phase(1, 1), (0, 1, 1, 0))
        self.assertEqual(cyclic.future_for_phase(1, 1, 6), (0, 1, 1, 0, 0, 1))
        self.assertEqual(cyclic.next_value(1, 1), 0)


class FairFingerprintTests(unittest.TestCase):
    def test_block_word_has_exactly_two_opposite_fair_starts(self) -> None:
        for k in range(1, 25):
            self.assertEqual(cyclic.fair_half_starts(cyclic.base_word(k), k), (k, 3 * k))

    def test_fair_starts_rotate_covariantly_and_bc_recovers_phase(self) -> None:
        for k in range(1, 13):
            size = 4 * k
            seen_states = set()
            for phase in range(size):
                history = cyclic.history_for_phase(k, phase)
                expected = tuple(sorted(((k - phase) % size, (3 * k - phase) % size)))
                self.assertEqual(cyclic.fair_half_starts(history, k), expected)
                fingerprint = cyclic.fair_fingerprint(history, k)
                state = (history[-1], fingerprint)
                seen_states.add(state)
                self.assertEqual(cyclic.recover_phase(k, *state), phase)
            self.assertEqual(len(seen_states), size)

    def test_c_alone_keeps_exactly_the_half_turn_ambiguity(self) -> None:
        for k in range(1, 10):
            groups: dict[int, list[int]] = {}
            for phase in range(4 * k):
                fingerprint = cyclic.fair_fingerprint(
                    cyclic.history_for_phase(k, phase), k
                )
                groups.setdefault(fingerprint, []).append(phase)
            self.assertEqual(len(groups), 2 * k)
            for phases in groups.values():
                self.assertEqual(len(phases), 2)
                self.assertEqual((phases[1] - phases[0]) % (4 * k), 2 * k)

    def test_compact_fingerprint_rejects_non_block_profile(self) -> None:
        with self.assertRaises(ValueError):
            cyclic.fair_fingerprint((0, 1, 0, 1), 1)


class SelectionConvergenceTests(unittest.TestCase):
    def test_rule_family_is_exactly_all_q_dividing_2k_and_residues(self) -> None:
        rules = cyclic.selection_rules(6)
        expected = {
            (q, a)
            for q in (1, 2, 3, 4, 6, 12)
            for a in range(q)
        }
        self.assertEqual({(rule.q, rule.a) for rule in rules}, expected)

    def test_invalid_selection_rules_are_rejected(self) -> None:
        phase = 0
        for rule in (
            cyclic.SelectionRule(0, 0),
            cyclic.SelectionRule(3, 0),
            cyclic.SelectionRule(2, -1),
            cyclic.SelectionRule(2, 2),
        ):
            with self.assertRaises(ValueError):
                cyclic.selection_prefix_stats(2, phase, 8, rule)

    def test_each_rule_is_balanced_after_one_selected_cycle(self) -> None:
        for k in range(1, 17):
            cutoff = 4 * k
            for phase in range(cutoff):
                for rule in cyclic.selection_rules(k):
                    stats = cyclic.selection_prefix_stats(k, phase, cutoff, rule)
                    self.assertEqual(stats.selected, cutoff // rule.q)
                    self.assertEqual(stats.ones, (2 * k) // rule.q)
                    self.assertEqual(stats.frequency, Fraction(1, 2))

    def test_v_at_cutoff_is_constant_but_finite_v_before_cutoff_can_vary(self) -> None:
        k = 3
        cutoff_profiles = {
            cyclic.selection_profile(k, phase, 4 * k) for phase in range(4 * k)
        }
        short_profiles = {
            cyclic.selection_profile(k, phase, k) for phase in range(4 * k)
        }
        self.assertEqual(len(cutoff_profiles), 1)
        self.assertGreater(len(short_profiles), 1)

    def test_selected_frequency_converges_on_complete_time_periods(self) -> None:
        k = 5
        for phase in range(4 * k):
            for rule in cyclic.selection_rules(k):
                for period_count in (1, 2, 7):
                    stats = cyclic.selection_prefix_stats(
                        k, phase, period_count * 4 * k, rule
                    )
                    self.assertEqual(stats.frequency, Fraction(1, 2))


class CausalStateAndPredictionTests(unittest.TestCase):
    def test_bc_partition_equals_phase_causal_state_partition(self) -> None:
        for k in range(1, 17):
            bc_states = set()
            future_laws = set()
            for phase in range(4 * k):
                history = cyclic.history_for_phase(k, phase)
                bc_states.add((history[-1], cyclic.fair_fingerprint(history, k)))
                future_laws.add(cyclic.future_for_phase(k, phase, 4 * k))
            self.assertEqual(len(bc_states), 4 * k)
            self.assertEqual(len(future_laws), 4 * k)

    def test_current_face_baseline_formula_and_strict_risks(self) -> None:
        for k in range(1, 33):
            r = Fraction(1, 2 * k)
            self.assertEqual(cyclic.q_face_probabilities(k), {0: r, 1: 1 - r})
            self.assertEqual(cyclic.q_face_brier_risk(k), r * (1 - r))
            self.assertAlmostEqual(
                cyclic.q_face_log_risk_bits(k),
                cyclic.binary_entropy_bits(r),
                places=13,
            )
            self.assertGreater(cyclic.q_face_brier_risk(k), 0)
            self.assertGreater(cyclic.q_face_log_risk_bits(k), 0.0)

    def test_bc_run_echo_and_full_history_predict_exactly(self) -> None:
        for k in range(1, 13):
            for phase in range(4 * k):
                history = cyclic.history_for_phase(k, phase)
                target = cyclic.next_value(k, phase)
                fingerprint = cyclic.fair_fingerprint(history, k)
                recovered = cyclic.recover_phase(k, history[-1], fingerprint)
                self.assertEqual(cyclic.next_value(k, recovered), target)
                self.assertEqual(
                    cyclic.predict_from_run(
                        history[-1], cyclic.current_run_length(history), k
                    ),
                    target,
                )
                self.assertEqual(history[0], target)

    def test_known_iid_negative_control_has_zero_improvement(self) -> None:
        control = cyclic.iid_negative_control()
        self.assertEqual(control["next_one_before_features"], "1/2")
        self.assertEqual(control["next_one_after_prefix_features"], "1/2")
        self.assertEqual(control["conditional_mutual_information_bits"], 0.0)
        self.assertEqual(control["brier_improvement"], "0/1")

        enumeration = control["prefix_bucket_enumeration"]
        self.assertEqual(enumeration["prefix_length"], 4)
        self.assertEqual(enumeration["joint_atom_count"], 32)
        self.assertEqual(enumeration["baseline_bucket_count"], 2)
        self.assertGreater(enumeration["enhanced_bucket_count"], 2)
        self.assertEqual(
            enumeration["baseline_conditional_next_one_values"], ["1/2"]
        )
        self.assertEqual(
            enumeration["enhanced_conditional_next_one_values"], ["1/2"]
        )
        self.assertEqual(enumeration["max_abs_deviation_from_half"], "0/1")
        self.assertEqual(enumeration["baseline_brier_risk"], "1/4")
        self.assertEqual(enumeration["enhanced_brier_risk"], "1/4")
        self.assertEqual(enumeration["brier_improvement"], "0/1")

    def test_iid_prefix_bucket_enumerator_rejects_invalid_lengths(self) -> None:
        for invalid in (0, 1, 3, -2, 2.5, True):
            with self.assertRaises(ValueError):
                cyclic.iid_prefix_bucket_enumeration(invalid)


class ArtifactTests(unittest.TestCase):
    def test_exploration_validation_and_holdout_sets_are_disjoint(self) -> None:
        exploration = set(cyclic.EXPLORATION_K)
        validation = set(cyclic.VALIDATION_K)
        holdout = set(cyclic.HOLDOUT_K)
        self.assertFalse(exploration & validation)
        self.assertFalse(exploration & holdout)
        self.assertFalse(validation & holdout)
        self.assertEqual(cyclic.HOLDOUT_K, (37, 53, 97))

    def test_holdout_cases_recompute_all_invariants(self) -> None:
        for k in cyclic.HOLDOUT_K:
            result = cyclic.verify_case(k)
            self.assertEqual(result["split"], "holdout")
            self.assertTrue(all(result["checks"].values()))
            self.assertEqual(result["bc_state_count"], 4 * k)
            self.assertEqual(result["causal_state_count"], 4 * k)

    def test_checked_artifact_matches_fresh_exact_recomputation(self) -> None:
        artifact_path = ROOT / "results" / "cyclic_necklace_theorem_exact.json"
        if not artifact_path.exists():
            self.skipTest("artifact is added after the verifier output is audited")
        payload = cyclic.build_payload()
        cyclic.check_artifact(artifact_path, payload)
        loaded = json.loads(artifact_path.read_text(encoding="utf-8"))
        self.assertEqual(len(loaded["cases"]), len(cyclic.ALL_K))
        self.assertEqual(loaded["entropy_unit"], "bits (base-2 logarithm)")
        self.assertIn("tracked holdout", loaded["evidence_classification"]["holdout"])

    def test_tracked_holdout_provenance_matches_sources_and_recomputation(self) -> None:
        provenance_path = ROOT / "results" / "cyclic_necklace_holdout_provenance.json"
        provenance = json.loads(provenance_path.read_text(encoding="utf-8"))
        source_path = ROOT / provenance["source"]["path"]
        artifact_path = ROOT / provenance["exact_artifact"]["path"]
        self.assertEqual(
            hashlib.sha256(source_path.read_bytes()).hexdigest(),
            provenance["source"]["sha256"],
        )
        self.assertEqual(
            hashlib.sha256(artifact_path.read_bytes()).hexdigest(),
            provenance["exact_artifact"]["sha256"],
        )
        self.assertEqual(provenance["tracked_k"], list(cyclic.HOLDOUT_K))
        self.assertIn("not a preregistered blind holdout", provenance["classification"])

        for recorded in provenance["first_tracked_results"]:
            recomputed = cyclic.verify_case(recorded["k"])
            self.assertEqual(recorded["N"], recomputed["N"])
            self.assertEqual(recorded["all_checks_passed"], all(recomputed["checks"].values()))
            self.assertEqual(recorded["q_face_brier_risk"], recomputed["q_face_brier_risk"])
            self.assertEqual(
                recorded["mutual_information_bits"],
                recomputed["mutual_information_bits"],
            )
            self.assertEqual(
                recorded["phase_signature_sha256"],
                recomputed["phase_signature_sha256"],
            )
            self.assertEqual(
                recorded["selection_signature_sha256"],
                recomputed["selection_signature_sha256"],
            )


if __name__ == "__main__":
    unittest.main()
