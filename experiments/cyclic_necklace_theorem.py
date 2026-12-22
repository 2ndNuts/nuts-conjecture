#!/usr/bin/env python3
"""Exact verifier for the cyclic-necklace form of the Nuts theorem.

The implementation uses zero-based indices throughout:

* ``w[i]`` is the bead at necklace position ``i``;
* ``x[t] = w[(phi + t) mod N]`` is the process at time ``t``;
* the observed history is ``x[0:N]`` and the target is ``x[N]``;
* a fair-window start ``s`` denotes ``history[s:s + 2k]`` on the circle.

No random sampling is used.  Every phase and every preregistered congruence
selection rule is enumerated exactly.  Rational quantities use ``Fraction``;
only the entropy values require floating-point logarithms.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from pathlib import Path
from typing import Iterable, Iterator, Sequence


EXPLORATION_K = tuple(range(1, 9))
VALIDATION_K = tuple(range(9, 33))
HOLDOUT_K = (37, 53, 97)
ALL_K = EXPLORATION_K + VALIDATION_K + HOLDOUT_K


def validate_k(k: int) -> int:
    """Validate and return the positive integer family parameter ``k``."""

    if type(k) is not int or k < 1:
        raise ValueError("k must be a positive integer")
    return k


def validate_phase(k: int, phase: int) -> int:
    """Validate a zero-based phase in ``Z_(4k)``."""

    size = 4 * validate_k(k)
    if type(phase) is not int or not 0 <= phase < size:
        raise ValueError(f"phase must be an integer in [0, {size})")
    return phase


def base_word(k: int) -> tuple[int, ...]:
    """Return ``w_k = 0^(2k) 1^(2k)``."""

    validate_k(k)
    return (0,) * (2 * k) + (1,) * (2 * k)


def is_primitive_word(word: Sequence[int]) -> bool:
    """Return whether ``word`` has no strictly shorter cyclic period."""

    size = len(word)
    if size == 0:
        raise ValueError("word must be nonempty")
    for period in range(1, size):
        if size % period == 0 and all(
            word[index] == word[index % period] for index in range(size)
        ):
            return False
    return True


def history_for_phase(k: int, phase: int) -> tuple[int, ...]:
    """Return one observed period ``x[0:4k]`` for a fixed phase."""

    phase = validate_phase(k, phase)
    word = base_word(k)
    size = len(word)
    return tuple(word[(phase + time) % size] for time in range(size))


def future_for_phase(k: int, phase: int, horizon: int) -> tuple[int, ...]:
    """Return the future block ``x[N:N+horizon]`` for a fixed phase."""

    phase = validate_phase(k, phase)
    if type(horizon) is not int or horizon < 0:
        raise ValueError("horizon must be a nonnegative integer")
    word = base_word(k)
    size = len(word)
    return tuple(word[(phase + offset) % size] for offset in range(horizon))


def next_value(k: int, phase: int) -> int:
    """Return the target ``Y=x[N]=w[phase]``."""

    return future_for_phase(k, phase, 1)[0]


def _validate_history(history: Sequence[int], k: int) -> tuple[int, ...]:
    validate_k(k)
    normalized = tuple(history)
    if len(normalized) != 4 * k:
        raise ValueError(f"history must contain exactly {4 * k} binary values")
    if any(type(value) is not int or value not in (0, 1) for value in normalized):
        raise ValueError("history must contain only integer zeroes and ones")
    return normalized


def fair_half_starts(history: Sequence[int], k: int) -> tuple[int, ...]:
    """Enumerate starts of length-``2k`` arcs containing ``k`` ones."""

    normalized = _validate_history(history, k)
    size = len(normalized)
    doubled = normalized + normalized
    starts = []
    for start in range(size):
        if sum(doubled[start : start + 2 * k]) == k:
            starts.append(start)
    return tuple(starts)


def fair_fingerprint(history: Sequence[int], k: int) -> int:
    """Return the fair split location modulo unavoidable half-turn symmetry.

    This compact fingerprint is defined for the block-necklace family, where
    exactly two fair starts occur and they are ``2k`` positions apart.
    """

    starts = fair_half_starts(history, k)
    if len(starts) != 2 or (starts[1] - starts[0]) % (4 * k) != 2 * k:
        raise ValueError(
            "the compact fingerprint requires exactly two opposite fair starts"
        )
    fingerprints = {start % (2 * k) for start in starts}
    if len(fingerprints) != 1:
        raise AssertionError("opposite starts must have one quotient location")
    return fingerprints.pop()


def recover_phase(k: int, current_face: int, fingerprint: int) -> int:
    """Recover ``phase`` from the current face and fair-cut fingerprint."""

    validate_k(k)
    if type(current_face) is not int or current_face not in (0, 1):
        raise ValueError("current_face must be integer zero or one")
    if type(fingerprint) is not int or not 0 <= fingerprint < 2 * k:
        raise ValueError(f"fingerprint must be an integer in [0, {2 * k})")

    residue = (k - fingerprint) % (2 * k)
    candidates = (residue, residue + 2 * k)
    word = base_word(k)
    matches = [
        candidate
        for candidate in candidates
        if word[(candidate - 1) % (4 * k)] == current_face
    ]
    if len(matches) != 1:
        raise AssertionError("current face must resolve the half-turn ambiguity")
    return matches[0]


def current_run_length(history: Sequence[int]) -> int:
    """Return the length of the equal-valued suffix of ``history``."""

    normalized = tuple(history)
    if not normalized:
        raise ValueError("history must be nonempty")
    if any(type(value) is not int or value not in (0, 1) for value in normalized):
        raise ValueError("history must contain only integer zeroes and ones")
    face = normalized[-1]
    run_length = 0
    for value in reversed(normalized):
        if value != face:
            break
        run_length += 1
    return run_length


@dataclass(frozen=True, order=True)
class SelectionRule:
    """A preregistered time-congruence place-selection rule."""

    q: int
    a: int

    def validate_for(self, k: int) -> None:
        validate_k(k)
        if type(self.q) is not int or self.q < 1 or (2 * k) % self.q != 0:
            raise ValueError("q must be a positive divisor of 2k")
        if type(self.a) is not int or not 0 <= self.a < self.q:
            raise ValueError("a must be an integer in Z_q")


@dataclass(frozen=True)
class SelectionStats:
    """Finite observation for one selection rule."""

    selected: int
    ones: int

    @property
    def frequency(self) -> Fraction | None:
        if self.selected == 0:
            return None
        return Fraction(self.ones, self.selected)


def divisors(value: int) -> tuple[int, ...]:
    """Return the positive divisors of ``value`` in increasing order."""

    if type(value) is not int or value < 1:
        raise ValueError("value must be a positive integer")
    return tuple(candidate for candidate in range(1, value + 1) if value % candidate == 0)


def selection_rules(k: int) -> tuple[SelectionRule, ...]:
    """Return every rule ``(q,a)`` with ``q|2k`` and ``a in Z_q``."""

    validate_k(k)
    return tuple(
        SelectionRule(q=q, a=a)
        for q in divisors(2 * k)
        for a in range(q)
    )


def selection_prefix_stats(
    k: int,
    phase: int,
    prefix_length: int,
    rule: SelectionRule,
) -> SelectionStats:
    """Compute selected count and one count before ``prefix_length``."""

    phase = validate_phase(k, phase)
    if type(prefix_length) is not int or prefix_length < 0:
        raise ValueError("prefix_length must be a nonnegative integer")
    rule.validate_for(k)
    word = base_word(k)
    size = 4 * k
    selected_times = range(rule.a, prefix_length, rule.q)
    selected_values = [word[(phase + time) % size] for time in selected_times]
    return SelectionStats(selected=len(selected_values), ones=sum(selected_values))


def selection_profile(
    k: int, phase: int, prefix_length: int
) -> tuple[tuple[int, int, int, int], ...]:
    """Return finite ``V_n`` as ``(q,a,selected,ones)`` components."""

    return tuple(
        (rule.q, rule.a, stats.selected, stats.ones)
        for rule in selection_rules(k)
        for stats in (selection_prefix_stats(k, phase, prefix_length, rule),)
    )


def binary_entropy_bits(probability: Fraction) -> float:
    """Return binary entropy in bits using a base-2 logarithm."""

    if not 0 <= probability <= 1:
        raise ValueError("probability must lie in [0, 1]")
    if probability in (0, 1):
        return 0.0
    value = float(probability)
    return -value * math.log2(value) - (1.0 - value) * math.log2(1.0 - value)


def q_face_probabilities(k: int) -> dict[int, Fraction]:
    """Enumerate ``P(Y=1 | current face)`` over the uniform phases."""

    validate_k(k)
    totals = {0: 0, 1: 0}
    next_ones = {0: 0, 1: 0}
    for phase in range(4 * k):
        history = history_for_phase(k, phase)
        face = history[-1]
        totals[face] += 1
        next_ones[face] += next_value(k, phase)
    return {
        face: Fraction(next_ones[face], totals[face]) for face in (0, 1)
    }


def q_face_brier_risk(k: int) -> Fraction:
    """Enumerate the scalar Brier Bayes risk for the current-face baseline."""

    probabilities = q_face_probabilities(k)
    total = Fraction(0, 1)
    for phase in range(4 * k):
        history = history_for_phase(k, phase)
        forecast = probabilities[history[-1]]
        error = forecast - next_value(k, phase)
        total += error * error
    return total / (4 * k)


def q_face_log_risk_bits(k: int) -> float:
    """Enumerate the base-2 log-loss Bayes risk in bits."""

    probabilities = q_face_probabilities(k)
    total = 0.0
    for phase in range(4 * k):
        history = history_for_phase(k, phase)
        target = next_value(k, phase)
        probability_one = probabilities[history[-1]]
        assigned = probability_one if target == 1 else 1 - probability_one
        total -= math.log2(float(assigned))
    return total / (4 * k)


def predict_from_run(current_face: int, run_length: int, k: int) -> int:
    """Predict the next value from current face and current run length."""

    validate_k(k)
    if current_face not in (0, 1):
        raise ValueError("current_face must be zero or one")
    if type(run_length) is not int or not 1 <= run_length <= 2 * k:
        raise ValueError(f"run_length must be in [1, {2 * k}]")
    return 1 - current_face if run_length == 2 * k else current_face


def _fraction_text(value: Fraction) -> str:
    return f"{value.numerator}/{value.denominator}"


def _digest_records(records: Iterable[dict[str, object]]) -> str:
    digest = hashlib.sha256()
    for record in records:
        encoded = json.dumps(
            record, ensure_ascii=False, sort_keys=True, separators=(",", ":")
        ).encode("utf-8")
        digest.update(encoded)
        digest.update(b"\n")
    return digest.hexdigest()


def _phase_records(k: int) -> Iterator[dict[str, object]]:
    for phase in range(4 * k):
        history = history_for_phase(k, phase)
        fingerprint = fair_fingerprint(history, k)
        yield {
            "phase": phase,
            "history": "".join(map(str, history)),
            "fair_starts": list(fair_half_starts(history, k)),
            "fingerprint": fingerprint,
            "current_face": history[-1],
            "recovered_phase": recover_phase(k, history[-1], fingerprint),
            "run_length": current_run_length(history),
            "echo": history[0],
            "next_value": next_value(k, phase),
        }


def _selection_records(k: int) -> Iterator[dict[str, object]]:
    cutoff = 4 * k
    for phase in range(cutoff):
        for rule in selection_rules(k):
            stats = selection_prefix_stats(k, phase, cutoff, rule)
            yield {
                "phase": phase,
                "q": rule.q,
                "a": rule.a,
                "selected": stats.selected,
                "ones": stats.ones,
            }


def split_for_k(k: int) -> str:
    if k in EXPLORATION_K:
        return "exploration"
    if k in VALIDATION_K:
        return "validation"
    if k in HOLDOUT_K:
        return "holdout"
    return "external"


def verify_case(k: int) -> dict[str, object]:
    """Exhaustively verify all theorem invariants for one ``k``."""

    validate_k(k)
    size = 4 * k
    word = base_word(k)
    rules = selection_rules(k)
    expected_q_face = {
        0: Fraction(1, 2 * k),
        1: Fraction(2 * k - 1, 2 * k),
    }
    enumerated_q_face = q_face_probabilities(k)
    expected_brier = Fraction(2 * k - 1, 4 * k * k)
    enumerated_brier = q_face_brier_risk(k)
    expected_entropy = binary_entropy_bits(Fraction(1, 2 * k))
    enumerated_log = q_face_log_risk_bits(k)

    phase_records = tuple(_phase_records(k))
    selection_records = tuple(_selection_records(k))

    exact_fair_starts = fair_half_starts(word, k) == (k, 3 * k)
    rotation_covariant = all(
        tuple(record["fair_starts"])
        == tuple(sorted(((k - record["phase"]) % size, (3 * k - record["phase"]) % size)))
        for record in phase_records
    )
    all_phases_recovered = all(
        record["recovered_phase"] == record["phase"] for record in phase_records
    )
    run_predicts = all(
        predict_from_run(record["current_face"], record["run_length"], k)
        == record["next_value"]
        for record in phase_records
    )
    echo_predicts = all(
        record["echo"] == record["next_value"] for record in phase_records
    )
    selection_balanced = all(
        record["selected"] == size // record["q"]
        and record["ones"] == (2 * k) // record["q"]
        for record in selection_records
    )
    profile_zero = selection_profile(k, 0, size)
    selection_constant = all(
        selection_profile(k, phase, size) == profile_zero for phase in range(size)
    )

    state_keys = {
        (record["current_face"], record["fingerprint"])
        for record in phase_records
    }
    future_keys = {future_for_phase(k, phase, size) for phase in range(size)}

    checks = {
        "balanced_word": sum(word) == 2 * k,
        "primitive_word": is_primitive_word(word),
        "base_fair_starts_exactly_k_and_3k": exact_fair_starts,
        "fair_starts_rotation_covariant": rotation_covariant,
        "bc_recovers_every_phase": all_phases_recovered,
        "bc_partition_equals_causal_partition": len(state_keys) == len(future_keys) == size,
        "every_selection_cycle_is_balanced": selection_balanced,
        "v_at_cutoff_is_phase_constant": selection_constant,
        "q_face_formula_matches_enumeration": enumerated_q_face == expected_q_face,
        "q_face_brier_matches_formula": enumerated_brier == expected_brier,
        "q_face_log_matches_formula": math.isclose(
            enumerated_log, expected_entropy, rel_tol=0.0, abs_tol=1e-14
        ),
        "bc_predicts_next_exactly": all_phases_recovered,
        "q_run_predicts_next_exactly": run_predicts,
        "q_echo_predicts_next_exactly": echo_predicts,
        "q_history_predicts_next_exactly": echo_predicts,
    }
    if not all(checks.values()):
        failed = sorted(name for name, passed in checks.items() if not passed)
        raise AssertionError(f"theorem verification failed for k={k}: {failed}")

    return {
        "split": split_for_k(k),
        "k": k,
        "N": size,
        "phase_count": size,
        "selection_rule_count": len(rules),
        "fair_starts_base": [k, 3 * k],
        "bc_state_count": len(state_keys),
        "causal_state_count": len(future_keys),
        "q_face_next_one": {
            "current_0": _fraction_text(enumerated_q_face[0]),
            "current_1": _fraction_text(enumerated_q_face[1]),
        },
        "mutual_information_bits": expected_entropy,
        "q_face_brier_risk": _fraction_text(enumerated_brier),
        "q_bc_brier_risk": "0/1",
        "q_face_log_risk_bits": enumerated_log,
        "q_bc_log_risk_bits": 0.0,
        "q_run_improvement": "0/1",
        "q_echo_improvement": "0/1",
        "q_history_improvement": "0/1",
        "phase_signature_sha256": _digest_records(phase_records),
        "selection_signature_sha256": _digest_records(selection_records),
        "checks": checks,
    }


def _iid_prefix_feature_keys(prefix: Sequence[int]) -> tuple[object, object]:
    """Return small baseline/enhanced prefix buckets for the IID control.

    The enhanced bucket deliberately combines the same *kinds* of information
    used by the theorem: the current face, two fixed congruence counts, and all
    circular half-windows that split the observed one-count equally.  It is a
    deterministic function of the prefix and never reads the next value.
    """

    normalized = tuple(prefix)
    size = len(normalized)
    if size < 2 or size % 2:
        raise ValueError("IID control prefix length must be positive and even")
    if any(type(value) is not int or value not in (0, 1) for value in normalized):
        raise ValueError("IID control prefix must contain integer zeroes and ones")

    baseline = normalized[-1]
    congruence_counts = (sum(normalized[0::2]), sum(normalized[1::2]))
    doubled = normalized + normalized
    total_ones = sum(normalized)
    fair_starts = tuple(
        start
        for start in range(size)
        if 2 * sum(doubled[start : start + size // 2]) == total_ones
    )
    enhanced = (baseline, congruence_counts, fair_starts)
    return baseline, enhanced


def iid_prefix_bucket_enumeration(prefix_length: int = 4) -> dict[str, object]:
    """Exactly enumerate a fair-IID prefix, prefix buckets, and the next bit."""

    if type(prefix_length) is not int or prefix_length < 2 or prefix_length % 2:
        raise ValueError("prefix_length must be a positive even integer")

    joint_mass = Fraction(1, 2 ** (prefix_length + 1))
    baseline_groups: dict[object, list[Fraction]] = {}
    enhanced_groups: dict[object, list[Fraction]] = {}

    for prefix in product((0, 1), repeat=prefix_length):
        baseline_key, enhanced_key = _iid_prefix_feature_keys(prefix)
        for target in (0, 1):
            for groups, key in (
                (baseline_groups, baseline_key),
                (enhanced_groups, enhanced_key),
            ):
                total_mass, one_mass = groups.setdefault(
                    key, [Fraction(0, 1), Fraction(0, 1)]
                )
                groups[key] = [
                    total_mass + joint_mass,
                    one_mass + (joint_mass if target == 1 else 0),
                ]

    def probabilities(
        groups: dict[object, list[Fraction]],
    ) -> tuple[Fraction, ...]:
        return tuple(one_mass / total_mass for total_mass, one_mass in groups.values())

    def brier_risk(groups: dict[object, list[Fraction]]) -> Fraction:
        return sum(
            (
                total_mass
                * (one_mass / total_mass)
                * (1 - one_mass / total_mass)
            )
            for total_mass, one_mass in groups.values()
        )

    baseline_probabilities = probabilities(baseline_groups)
    enhanced_probabilities = probabilities(enhanced_groups)
    half = Fraction(1, 2)
    max_deviation = max(
        abs(probability - half)
        for probability in baseline_probabilities + enhanced_probabilities
    )
    baseline_risk = brier_risk(baseline_groups)
    enhanced_risk = brier_risk(enhanced_groups)

    return {
        "prefix_length": prefix_length,
        "joint_atom_count": 2 ** (prefix_length + 1),
        "baseline_bucket_count": len(baseline_groups),
        "enhanced_bucket_count": len(enhanced_groups),
        "baseline_conditional_next_one_values": sorted(
            {_fraction_text(value) for value in baseline_probabilities}
        ),
        "enhanced_conditional_next_one_values": sorted(
            {_fraction_text(value) for value in enhanced_probabilities}
        ),
        "max_abs_deviation_from_half": _fraction_text(max_deviation),
        "baseline_brier_risk": _fraction_text(baseline_risk),
        "enhanced_brier_risk": _fraction_text(enhanced_risk),
        "brier_improvement": _fraction_text(baseline_risk - enhanced_risk),
        "conditional_mutual_information_bits": 0.0,
    }


def iid_negative_control() -> dict[str, object]:
    """Return analytic and independently enumerated known-IID boundaries."""

    probability = Fraction(1, 2)
    risk = probability * (1 - probability)
    return {
        "model": "known IID Bernoulli(1/2)",
        "next_one_before_features": _fraction_text(probability),
        "next_one_after_prefix_features": _fraction_text(probability),
        "conditional_mutual_information_bits": 0.0,
        "brier_risk_before": _fraction_text(risk),
        "brier_risk_after": _fraction_text(risk),
        "brier_improvement": "0/1",
        "prefix_bucket_enumeration": iid_prefix_bucket_enumeration(),
    }


def build_payload(k_values: Sequence[int] = ALL_K) -> dict[str, object]:
    """Build the canonical exact-verification artifact payload."""

    normalized = tuple(validate_k(k) for k in k_values)
    if len(set(normalized)) != len(normalized):
        raise ValueError("k_values must not contain duplicates")
    return {
        "schema_version": 2,
        "theorem": "周期ネックレス形ナッツ定理",
        "entropy_unit": "bits (base-2 logarithm)",
        "index_convention": (
            "all time, phase, bead, and fair-window indices are zero-based"
        ),
        "method": (
            "exact exhaustive enumeration of every phase and every preregistered "
            "congruence selection rule; Fraction for rational quantities"
        ),
        "configuration": {
            "family": "k>=1, N=4k, w_k=0^(2k)1^(2k)",
            "exploration_k": list(EXPLORATION_K),
            "validation_k": [VALIDATION_K[0], VALIDATION_K[-1]],
            "tracked_holdout_k": list(HOLDOUT_K),
            "evaluated_k": list(normalized),
        },
        "evidence_classification": {
            "holdout": (
                "tracked holdout with post-implementation provenance; "
                "not a preregistered blind holdout"
            )
        },
        "iid_negative_control": iid_negative_control(),
        "cases": [verify_case(k) for k in normalized],
        "not_shown": [
            "Church randomness for all computable place selections",
            "prediction from the standard Necklace Splitting theorem alone",
            "improvement over run-position, one-period echo, or full-history Bayes baselines",
            "IID, real-life luck, gambling, finance, or arbitrary stochastic processes",
        ],
    }


def check_artifact(path: Path, payload: dict[str, object]) -> None:
    """Fail unless a checked-in JSON artifact equals a fresh recomputation."""

    expected = json.loads(path.read_text(encoding="utf-8"))
    if expected != payload:
        raise AssertionError(f"artifact differs from exact recomputation: {path}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check-artifact",
        type=Path,
        help="compare an existing JSON artifact with a fresh exact recomputation",
    )
    parser.add_argument(
        "--compact",
        action="store_true",
        help="emit compact JSON instead of indented JSON",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    payload = build_payload()
    if args.check_artifact is not None:
        check_artifact(args.check_artifact, payload)
        print("CYCLIC_NECKLACE_ARTIFACT=PASS")
        return
    if args.compact:
        print(json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")))
    else:
        print(json.dumps(payload, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
