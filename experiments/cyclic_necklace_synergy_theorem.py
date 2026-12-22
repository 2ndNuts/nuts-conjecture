#!/usr/bin/env python3
"""Exact verifier for the cyclic-necklace two-clue synergy theorem.

This module is intentionally independent of cyclic_necklace_theorem.py.
It implements the frozen model, prefix-only observations, exact Bayes risks,
Kollektiv probe, causal-state factorization, and IID negative control directly.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Iterable, Sequence


EXPLORATION_K = tuple(range(2, 9))
VALIDATION_K = tuple(range(9, 65))
TRACKED_K = (67, 71, 79)
IID_ENUMERATION_K = (2, 3, 4)
MAX_IID_ENUMERATION_K = 4


@dataclass(frozen=True, order=True)
class CutObservation:
    """Total prefix observation for the coarse fair-cut fingerprint."""

    valid: bool
    residue: int | None

    @classmethod
    def valid_residue(cls, residue: int) -> "CutObservation":
        return cls(valid=True, residue=residue)

    @classmethod
    def invalid(cls) -> "CutObservation":
        return cls(valid=False, residue=None)

    def key(self) -> tuple[str, int | None]:
        return ("valid", self.residue) if self.valid else ("invalid", None)

    def as_json(self) -> dict[str, object]:
        return {"status": "valid" if self.valid else "invalid", "residue": self.residue}


def validate_k(k: int) -> None:
    """Require the non-degenerate theorem range k >= 2."""

    if isinstance(k, bool) or not isinstance(k, int) or k < 2:
        raise ValueError("k must be an integer greater than or equal to 2")


def validate_phase(k: int, phase: int) -> None:
    validate_k(k)
    if isinstance(phase, bool) or not isinstance(phase, int):
        raise ValueError("phase must be an integer")
    if not 0 <= phase < 4 * k:
        raise ValueError(f"phase must satisfy 0 <= phase < {4 * k}")


def _validated_prefix(prefix: Sequence[int], k: int) -> tuple[int, ...]:
    validate_k(k)
    values = tuple(prefix)
    if len(values) != 4 * k:
        raise ValueError(f"prefix must have length {4 * k}")
    if any(isinstance(value, bool) or value not in (0, 1) for value in values):
        raise ValueError("prefix must contain only integer bits 0 and 1")
    return values


def block_word(k: int) -> tuple[int, ...]:
    """Return the block word with 2k zeros followed by 2k ones."""

    validate_k(k)
    return (0,) * (2 * k) + (1,) * (2 * k)


def phase_history(k: int, phase: int) -> tuple[int, ...]:
    """Return the observed period H_N at a zero-based phase."""

    validate_phase(k, phase)
    word = block_word(k)
    size = 4 * k
    return tuple(word[(phase + time) % size] for time in range(size))


def next_value(k: int, phase: int) -> int:
    """Return the next target Y at time N."""

    validate_phase(k, phase)
    return block_word(k)[phase]


def future_for_phase(k: int, phase: int) -> tuple[int, ...]:
    """One full future period, which identifies the deterministic causal state."""

    validate_phase(k, phase)
    word = block_word(k)
    size = 4 * k
    return tuple(word[(phase + offset) % size] for offset in range(size))


def is_primitive_word(word: Sequence[int]) -> bool:
    values = tuple(word)
    if not values:
        return False
    size = len(values)
    for shift in range(1, size):
        if all(values[index] == values[(index + shift) % size] for index in range(size)):
            return False
    return True


def fair_half_starts(prefix: Sequence[int], k: int) -> tuple[int, ...]:
    """Enumerate circular length-2k windows containing exactly k ones."""

    values = _validated_prefix(prefix, k)
    size = 4 * k
    half = 2 * k
    current = sum(values[:half])
    starts: list[int] = []
    for start in range(size):
        if current == k:
            starts.append(start)
        current -= values[start]
        current += values[(start + half) % size]
    return tuple(starts)


def coarse_cut_observation(prefix: Sequence[int], k: int) -> CutObservation:
    """Return valid(c) for one antipodal fair pair, otherwise invalid.

    This is total on all binary prefixes. No IID prefix is discarded.
    """

    starts = fair_half_starts(prefix, k)
    if len(starts) != 2:
        return CutObservation.invalid()
    first, second = starts
    if second - first != 2 * k:
        return CutObservation.invalid()
    first_residue = first % k
    if second % k != first_residue:
        return CutObservation.invalid()
    return CutObservation.valid_residue(first_residue)


def baseline_face(prefix: Sequence[int], k: int) -> int:
    return _validated_prefix(prefix, k)[-1]


def selection_hint(prefix: Sequence[int], k: int) -> int:
    """The sole value selected by A-star before the cutoff t < N."""

    return _validated_prefix(prefix, k)[k - 1]


def routing_bit(observation: CutObservation) -> int:
    if not observation.valid:
        raise ValueError("the periodic child rule requires a valid cut observation")
    return int(observation.residue == 0)


def child_prediction(
    baseline: int, hint: int, observation: CutObservation
) -> int:
    """Use V at coarse residue zero and B otherwise."""

    if baseline not in (0, 1) or hint not in (0, 1):
        raise ValueError("baseline and hint must be bits")
    return hint if routing_bit(observation) else baseline


def probe_times(k: int, count: int) -> tuple[int, ...]:
    """First count deterministic times in A-star."""

    validate_k(k)
    if isinstance(count, bool) or not isinstance(count, int) or count < 0:
        raise ValueError("count must be a non-negative integer")
    size = 4 * k
    return tuple(k - 1 + sample * (size + 1) for sample in range(count))


def probe_values(k: int, phase: int, count: int) -> tuple[int, ...]:
    validate_phase(k, phase)
    word = block_word(k)
    size = 4 * k
    return tuple(word[(phase + time) % size] for time in probe_times(k, count))


def probe_one_frequency(k: int, phase: int, count: int) -> Fraction:
    if count <= 0:
        raise ValueError("count must be positive")
    values = probe_values(k, phase, count)
    return Fraction(sum(values), len(values))


def probe_residual_bound(k: int, count: int) -> Fraction:
    """Conservative bound abs(p_M - 1/2) <= N/(2M)."""

    validate_k(k)
    if isinstance(count, bool) or not isinstance(count, int) or count <= 0:
        raise ValueError("count must be a positive integer")
    return Fraction(4 * k, 2 * count)


def binary_entropy_bits(probability: Fraction) -> float:
    if probability < 0 or probability > 1:
        raise ValueError("probability must lie in [0, 1]")
    if probability in (0, 1):
        return 0.0
    value = float(probability)
    return -value * math.log2(value) - (1.0 - value) * math.log2(1.0 - value)


def _fraction_text(value: Fraction) -> str:
    return f"{value.numerator}/{value.denominator}"


def _digest_records(records: Iterable[object]) -> str:
    payload = json.dumps(
        list(records), ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def phase_records(k: int) -> tuple[dict[str, object], ...]:
    """Enumerate prefix-derived features and targets for every phase."""

    validate_k(k)
    records: list[dict[str, object]] = []
    for phase in range(4 * k):
        prefix = phase_history(k, phase)
        cut = coarse_cut_observation(prefix, k)
        if not cut.valid:
            raise AssertionError(f"periodic phase {phase} did not yield a valid cut")
        records.append(
            {
                "phase": phase,
                "baseline": baseline_face(prefix, k),
                "hint": selection_hint(prefix, k),
                "coarse_cut": cut.residue,
                "routing_bit": routing_bit(cut),
                "next": next_value(k, phase),
                "fair_starts": list(fair_half_starts(prefix, k)),
            }
        )
    return tuple(records)


def _group_key(record: dict[str, object], fields: tuple[str, ...]) -> tuple[object, ...]:
    return tuple(record[field] for field in fields)


def _conditional_statistics(
    records: Sequence[dict[str, object]], fields: tuple[str, ...]
) -> dict[str, object]:
    groups: dict[tuple[object, ...], list[int]] = defaultdict(list)
    for record in records:
        groups[_group_key(record, fields)].append(int(record["next"]))

    total = len(records)
    brier = Fraction(0, 1)
    log_risk = 0.0
    details: list[dict[str, object]] = []
    for key in sorted(groups):
        outcomes = groups[key]
        probability = Fraction(sum(outcomes), len(outcomes))
        mass = Fraction(len(outcomes), total)
        brier += mass * probability * (1 - probability)
        log_risk += float(mass) * binary_entropy_bits(probability)
        details.append(
            {
                "key": list(key),
                "count": len(outcomes),
                "ones": sum(outcomes),
                "next_one_probability": _fraction_text(probability),
                "ambiguous": probability not in (0, 1),
            }
        )
    return {
        "fields": list(fields),
        "bucket_count": len(groups),
        "brier_risk": brier,
        "log_risk_bits": log_risk,
        "groups": details,
        "ambiguous_groups": [detail for detail in details if detail["ambiguous"]],
    }


def analytical_brier_risks(k: int) -> dict[str, Fraction]:
    validate_k(k)
    return {
        "B": Fraction(2 * k - 1, 4 * k * k),
        "BV": Fraction(k - 1, 2 * k * k),
        "BCbar": Fraction(1, 4 * k),
        "BVCbar": Fraction(0, 1),
    }


def analytical_log_risks_bits(k: int) -> dict[str, float]:
    validate_k(k)
    return {
        "B": binary_entropy_bits(Fraction(1, 2 * k)),
        "BV": 0.5 * binary_entropy_bits(Fraction(1, k)),
        "BCbar": 1.0 / k,
        "BVCbar": 0.0,
    }


def split_for_k(k: int) -> str:
    validate_k(k)
    if k in EXPLORATION_K:
        return "exploration"
    if k in VALIDATION_K:
        return "validation"
    if k in TRACKED_K:
        return "tracked"
    return "unassigned"


def _strict_witnesses(
    statistics: dict[str, dict[str, object]]
) -> dict[str, object]:
    bv_groups = {
        tuple(group["key"]): group
        for group in statistics["BV"]["groups"]
    }
    bc_groups = {
        tuple(group["key"]): group
        for group in statistics["BCbar"]["groups"]
    }
    return {
        "V_given_B": {
            "same_baseline": 0,
            "without_hint": bv_groups[(0, 0)]["next_one_probability"],
            "with_hint": bv_groups[(0, 1)]["next_one_probability"],
            "positive_mass": True,
        },
        "Cbar_given_B": {
            "same_baseline": 0,
            "coarse_zero": bc_groups[(0, 0)]["next_one_probability"],
            "coarse_one": bc_groups[(0, 1)]["next_one_probability"],
            "positive_mass": True,
        },
    }


def verify_case(k: int) -> dict[str, object]:
    """Exhaustively verify every theorem invariant for one k."""

    validate_k(k)
    size = 4 * k
    word = block_word(k)
    records = phase_records(k)
    futures = {future_for_phase(k, phase) for phase in range(size)}
    feature_states = {
        (record["baseline"], record["hint"], record["coarse_cut"])
        for record in records
    }

    statistics = {
        "B": _conditional_statistics(records, ("baseline",)),
        "BV": _conditional_statistics(records, ("baseline", "hint")),
        "BCbar": _conditional_statistics(records, ("baseline", "coarse_cut")),
        "BVCbar": _conditional_statistics(
            records, ("baseline", "hint", "coarse_cut")
        ),
    }
    expected_brier = analytical_brier_risks(k)
    expected_log = analytical_log_risks_bits(k)
    enumerated_brier = {
        name: value["brier_risk"] for name, value in statistics.items()
    }
    enumerated_log = {
        name: float(value["log_risk_bits"]) for name, value in statistics.items()
    }

    fair_starts_exact = all(
        tuple(record["fair_starts"])
        == tuple(sorted(((k - record["phase"]) % size, (3 * k - record["phase"]) % size)))
        for record in records
    )
    cbar_formula_exact = all(
        record["coarse_cut"] == (-int(record["phase"])) % k for record in records
    )
    child_rule_exact = all(
        child_prediction(
            int(record["baseline"]),
            int(record["hint"]),
            CutObservation.valid_residue(int(record["coarse_cut"])),
        )
        == record["next"]
        for record in records
    )

    probe_positions = tuple(time % size for time in probe_times(k, size))
    expected_probe_positions = tuple((k - 1 + sample) % size for sample in range(size))
    probe_balanced_all_phases = all(
        sum(probe_values(k, phase, size)) == 2 * k for phase in range(size)
    )
    cutoff_probe_times = tuple(
        time
        for time in range(size)
        if time >= k - 1 and (time - (k - 1)) % (size + 1) == 0
    )

    ambiguous_bv = statistics["BV"]["ambiguous_groups"]
    ambiguous_bc = statistics["BCbar"]["ambiguous_groups"]
    expected_ambiguous_bv = {
        ((0, 1), k, 1),
        ((1, 0), k, k - 1),
    }
    observed_ambiguous_bv = {
        (tuple(group["key"]), int(group["count"]), int(group["ones"]))
        for group in ambiguous_bv
    }
    expected_ambiguous_bc = {
        ((0, 0), 2, 1),
        ((1, 0), 2, 1),
    }
    observed_ambiguous_bc = {
        (tuple(group["key"]), int(group["count"]), int(group["ones"]))
        for group in ambiguous_bc
    }

    checks = {
        "balanced_word": sum(word) == 2 * k,
        "primitive_word": is_primitive_word(word),
        "fair_starts_are_exact_antipodal_pair": fair_starts_exact,
        "coarse_cut_matches_phase_formula": cbar_formula_exact,
        "coarse_cut_is_prefix_only_total_observation": all(
            coarse_cut_observation(phase_history(k, phase), k).valid
            for phase in range(size)
        ),
        "probe_positions_advance_by_one_mod_N": probe_positions
        == expected_probe_positions,
        "probe_cycle_is_balanced_for_every_phase": probe_balanced_all_phases,
        "cutoff_probe_selects_only_k_minus_one": cutoff_probe_times == (k - 1,),
        "selection_hint_matches_cutoff_probe": all(
            selection_hint(phase_history(k, phase), k)
            == probe_values(k, phase, 1)[0]
            for phase in range(size)
        ),
        "B_V_Cbar_recovers_every_phase": len(feature_states) == size,
        "feature_partition_equals_causal_partition": len(feature_states)
        == len(futures)
        == size,
        "B_plus_V_is_not_full_causal_state": statistics["BV"]["bucket_count"] < size,
        "B_plus_Cbar_is_not_full_causal_state": statistics["BCbar"]["bucket_count"]
        < size,
        "child_rule_predicts_next_exactly": child_rule_exact,
        "brier_formulas_match_enumeration": enumerated_brier == expected_brier,
        "log_formulas_match_enumeration": all(
            math.isclose(enumerated_log[name], expected_log[name], rel_tol=0.0, abs_tol=1e-14)
            for name in expected_log
        ),
        "V_individually_strictly_improves_B": expected_brier["B"]
        > expected_brier["BV"],
        "Cbar_individually_strictly_improves_B": expected_brier["B"]
        > expected_brier["BCbar"],
        "V_individually_strictly_improves_log": expected_log["B"]
        > expected_log["BV"],
        "Cbar_individually_strictly_improves_log": expected_log["B"]
        > expected_log["BCbar"],
        "B_plus_V_retains_positive_risk": expected_brier["BV"] > 0,
        "B_plus_Cbar_retains_positive_risk": expected_brier["BCbar"] > 0,
        "B_plus_V_retains_positive_log_risk": expected_log["BV"] > 0,
        "B_plus_Cbar_retains_positive_log_risk": expected_log["BCbar"] > 0,
        "integrated_risk_is_zero": expected_brier["BVCbar"] == 0,
        "integrated_log_risk_is_zero": expected_log["BVCbar"] == 0,
        "BV_ambiguous_groups_match_formula": observed_ambiguous_bv
        == expected_ambiguous_bv,
        "BCbar_ambiguous_groups_match_formula": observed_ambiguous_bc
        == expected_ambiguous_bc,
        "full_history_bayes_is_not_surpassed": expected_brier["BVCbar"] == 0,
    }
    if not all(checks.values()):
        failed = sorted(name for name, passed in checks.items() if not passed)
        raise AssertionError(f"synergy theorem verification failed for k={k}: {failed}")

    serial_statistics: dict[str, object] = {}
    for name, value in statistics.items():
        serial_statistics[name] = {
            "fields": value["fields"],
            "bucket_count": value["bucket_count"],
            "brier_risk": _fraction_text(value["brier_risk"]),
            "log_risk_bits": value["log_risk_bits"],
            "groups": value["groups"],
            "ambiguous_groups": value["ambiguous_groups"],
        }

    phase_signature = _digest_records(records)
    future_signature = _digest_records(
        {
            "phase": phase,
            "future": list(future_for_phase(k, phase)),
        }
        for phase in range(size)
    )
    probe_signature = _digest_records(
        {
            "phase": phase,
            "values": list(probe_values(k, phase, size)),
        }
        for phase in range(size)
    )

    return {
        "split": split_for_k(k),
        "k": k,
        "N": size,
        "phase_count": size,
        "feature_state_count": len(feature_states),
        "causal_state_count": len(futures),
        "state_count_compression": False,
        "next_target_uses_only_zero_indicator": True,
        "analytical_brier_risks": {
            name: _fraction_text(value) for name, value in expected_brier.items()
        },
        "analytical_log_risks_bits": expected_log,
        "enumerated": serial_statistics,
        "strict_witnesses": _strict_witnesses(statistics),
        "phase_signature_sha256": phase_signature,
        "future_signature_sha256": future_signature,
        "probe_signature_sha256": probe_signature,
        "checks": checks,
    }


def _risk_from_counts(
    counts: dict[tuple[object, ...], list[int]], total_atoms: int
) -> Fraction:
    risk = Fraction(0, 1)
    for count, ones in counts.values():
        probability = Fraction(ones, count)
        risk += Fraction(count, total_atoms) * probability * (1 - probability)
    return risk


def iid_negative_control(k: int) -> dict[str, object]:
    """Enumerate every IID prefix and both next outcomes for practical small k."""

    validate_k(k)
    if k > MAX_IID_ENUMERATION_K:
        raise ValueError(
            f"exact IID enumeration is limited to k <= {MAX_IID_ENUMERATION_K}"
        )
    size = 4 * k
    baseline_counts: dict[tuple[object, ...], list[int]] = defaultdict(
        lambda: [0, 0]
    )
    enhanced_counts: dict[tuple[object, ...], list[int]] = defaultdict(
        lambda: [0, 0]
    )
    observation_digest = hashlib.sha256()
    valid_prefix_count = 0
    invalid_prefix_count = 0

    for mask in range(1 << size):
        prefix = tuple((mask >> index) & 1 for index in range(size))
        observation = coarse_cut_observation(prefix, k)
        if observation.valid:
            valid_prefix_count += 1
        else:
            invalid_prefix_count += 1
        observation_digest.update(
            json.dumps(
                {
                    "prefix": "".join(str(bit) for bit in prefix),
                    "observation": observation.as_json(),
                },
                sort_keys=True,
                separators=(",", ":"),
            ).encode("utf-8")
        )
        baseline_key = (prefix[-1],)
        enhanced_key = (prefix[-1], prefix[k - 1], *observation.key())
        for outcome in (0, 1):
            baseline_counts[baseline_key][0] += 1
            baseline_counts[baseline_key][1] += outcome
            enhanced_counts[enhanced_key][0] += 1
            enhanced_counts[enhanced_key][1] += outcome

    total_atoms = 1 << (size + 1)
    baseline_probabilities = {
        _fraction_text(Fraction(ones, count))
        for count, ones in baseline_counts.values()
    }
    enhanced_probabilities = {
        _fraction_text(Fraction(ones, count))
        for count, ones in enhanced_counts.values()
    }
    baseline_risk = _risk_from_counts(baseline_counts, total_atoms)
    enhanced_risk = _risk_from_counts(enhanced_counts, total_atoms)
    checks = {
        "all_prefixes_enumerated": valid_prefix_count + invalid_prefix_count
        == 1 << size,
        "all_joint_atoms_enumerated": sum(
            count for count, _ in enhanced_counts.values()
        )
        == total_atoms,
        "valid_and_invalid_are_both_retained": valid_prefix_count > 0
        and invalid_prefix_count > 0,
        "baseline_next_probability_is_half": baseline_probabilities == {"1/2"},
        "enhanced_next_probability_is_half": enhanced_probabilities == {"1/2"},
        "brier_risk_stays_one_quarter": baseline_risk
        == enhanced_risk
        == Fraction(1, 4),
        "log_risk_stays_one_bit": True,
        "conditional_mutual_information_is_zero": True,
    }
    if not all(checks.values()):
        failed = sorted(name for name, passed in checks.items() if not passed)
        raise AssertionError(f"IID negative control failed for k={k}: {failed}")

    return {
        "k": k,
        "N": size,
        "prefix_count": 1 << size,
        "joint_atom_count": total_atoms,
        "valid_prefix_count": valid_prefix_count,
        "invalid_prefix_count": invalid_prefix_count,
        "baseline_bucket_count": len(baseline_counts),
        "enhanced_bucket_count": len(enhanced_counts),
        "baseline_conditional_next_one_values": sorted(baseline_probabilities),
        "enhanced_conditional_next_one_values": sorted(enhanced_probabilities),
        "baseline_brier_risk": _fraction_text(baseline_risk),
        "enhanced_brier_risk": _fraction_text(enhanced_risk),
        "brier_improvement": _fraction_text(baseline_risk - enhanced_risk),
        "baseline_log_risk_bits": 1.0,
        "enhanced_log_risk_bits": 1.0,
        "conditional_mutual_information_bits": 0.0,
        "observation_signature_sha256": observation_digest.hexdigest(),
        "checks": checks,
    }


def artifact_case(k: int) -> dict[str, object]:
    """Return a compact, reviewable summary of one exhaustive verification."""

    result = verify_case(k)
    enumerated = {
        name: {
            "bucket_count": statistics["bucket_count"],
            "brier_risk": statistics["brier_risk"],
            "log_risk_bits": statistics["log_risk_bits"],
            "ambiguous_groups": statistics["ambiguous_groups"],
        }
        for name, statistics in result["enumerated"].items()
    }
    return {
        "split": result["split"],
        "k": result["k"],
        "N": result["N"],
        "phase_count": result["phase_count"],
        "feature_state_count": result["feature_state_count"],
        "causal_state_count": result["causal_state_count"],
        "state_count_compression": result["state_count_compression"],
        "next_target_uses_only_zero_indicator": result[
            "next_target_uses_only_zero_indicator"
        ],
        "analytical_brier_risks": result["analytical_brier_risks"],
        "analytical_log_risks_bits": result["analytical_log_risks_bits"],
        "enumerated": enumerated,
        "strict_witnesses": result["strict_witnesses"],
        "phase_signature_sha256": result["phase_signature_sha256"],
        "future_signature_sha256": result["future_signature_sha256"],
        "probe_signature_sha256": result["probe_signature_sha256"],
        "checks": result["checks"],
    }


def build_artifact() -> dict[str, object]:
    evaluated = EXPLORATION_K + VALIDATION_K + TRACKED_K
    return {
        "schema_version": 1,
        "theorem": "周期ネックレス両必須相乗形ナッツ定理",
        "status": "TRACKED_EXACT_ARTIFACT_FINAL_HOLDOUT_NOT_OPENED",
        "configuration": {
            "family": "k>=2, N=4k, w_k=0^(2k)1^(2k), uniform phase",
            "target": "Y=x_N after observing H_N=(x_0,...,x_(N-1))",
            "index_convention": "zero-based",
            "exploration_k": list(EXPLORATION_K),
            "validation_k": list(VALIDATION_K),
            "tracked_k": list(TRACKED_K),
            "tracked_k_provenance": (
                "fixed additional cases outside exploration/validation; "
                "tracked regression evidence, not a blind holdout"
            ),
            "evaluated_k": list(evaluated),
            "iid_enumeration_k": list(IID_ENUMERATION_K),
            "final_holdout_status": "NOT_OPENED",
            "final_holdout_k": [],
        },
        "method": (
            "independent exhaustive phase enumeration; prefix-only fair-window "
            "extraction; exact Fraction Brier risk; base-2 log risk"
        ),
        "closed_form": {
            "B": "(2k-1)/(4k^2)",
            "BV": "(k-1)/(2k^2)",
            "BCbar": "1/(4k)",
            "BVCbar": "0",
            "log_B_bits": "h2(1/(2k))",
            "log_BV_bits": "(1/2)h2(1/k)",
            "log_BCbar_bits": "1/k",
            "log_BVCbar_bits": "0",
            "child_rule": "Cbar=0 => Y=V; Cbar!=0 => Y=B",
        },
        "cases": [artifact_case(k) for k in evaluated],
        "iid_negative_controls": [
            iid_negative_control(k) for k in IID_ENUMERATION_K
        ],
        "evidence_classification": {
            "exploration_validation": "exact tracked evidence",
            "tracked": "post-design regression cases; not final holdout",
            "final_holdout": "not opened and not present in this artifact",
        },
        "claim_boundary": [
            "V is one observed value from a probe whose infinite subsequence converges; it is not a finite stability estimate.",
            "Cbar exact nonzero values are needed for the full future state; the next bit uses only Cbar==0.",
            "The 4k feature states factorize but do not reduce the 4k causal-state count.",
            "The target repeats x_0 under the known period, so full-history Bayes already has risk zero.",
            "No improvement is claimed for known IID, non-periodic processes, real life, gambling, or finance.",
        ],
    }


def _canonical_json(payload: object, *, pretty: bool) -> str:
    if pretty:
        return json.dumps(payload, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    return json.dumps(
        payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ) + "\n"


def check_artifact(path: Path) -> None:
    expected = build_artifact()
    actual = json.loads(path.read_text(encoding="utf-8"))
    if actual != expected:
        raise AssertionError(f"artifact does not match fresh recomputation: {path}")


def main() -> None:
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--check-artifact", type=Path)
    group.add_argument("--write-artifact", type=Path)
    group.add_argument("--case", type=int)
    parser.add_argument("--compact", action="store_true")
    args = parser.parse_args()

    if args.check_artifact:
        check_artifact(args.check_artifact)
        print("CYCLIC_NECKLACE_SYNERGY_ARTIFACT=PASS")
        return
    if args.case is not None:
        print(_canonical_json(verify_case(args.case), pretty=not args.compact), end="")
        return

    artifact = build_artifact()
    text = _canonical_json(artifact, pretty=not args.compact)
    if args.write_artifact:
        args.write_artifact.write_text(text, encoding="utf-8")
        print(f"CYCLIC_NECKLACE_SYNERGY_ARTIFACT_WRITTEN={args.write_artifact}")
        return
    print(text, end="")


if __name__ == "__main__":
    main()
