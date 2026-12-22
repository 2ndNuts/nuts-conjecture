"""偏差帯形ナッツ定理の実装A（experiments/band_nuts_theorem.py）のtest。

群の名前は、提案Aの6.1節と採用案の「test」に従い、各testの説明の先頭に [群の名前] として書く。
実装B（Node）の成果物は読まない。照合の相手は、Design Contract の式、採用案の照合点、
このファイルの中に書いた「定義どおりの計算」と「素朴な再計算」である。
"""

from __future__ import annotations

import contextlib
import hashlib
import inspect
import io
import itertools
import json
import math
import os
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
EXPERIMENTS = ROOT / "experiments"
if str(EXPERIMENTS) not in sys.path:
    sys.path.insert(0, str(EXPERIMENTS))

import band_nuts_theorem as bn

Q = bn.Q
SCRIPT = EXPERIMENTS / "band_nuts_theorem.py"
REGISTERED = ROOT / "tasks" / "band-nuts-theorem-20261125" / "checks" / "registered-request.json"

GOLDEN = Q(3, -1, 2, 5)  # (3-√5)/2
SILVER = Q(-1, 1, 1, 2)  # √2-1


def rational(p: int, q: int) -> Q:
    return Q(p, 0, q, 1)


SMALL_ALPHAS = (GOLDEN, SILVER, Q(-1, 1, 4, 2), rational(1, 4), rational(3, 10), rational(2, 7), rational(1, 8), rational(5, 12))


def rotation_case(alpha: Q, n: int, label: str = "t") -> dict:
    return {"family": "rotation", "label": label, "split": "exploration", "alpha": alpha, "n": n}


def band_case(K: int, T: int, n: int, method: str, label: str = "t") -> dict:
    return {"family": "band", "label": label, "split": "exploration", "K": K, "T": T, "n": n, "method": method}


def rotation_json(alpha: Q, n: int, label: str = "t") -> dict:
    return {"family": "rotation", "label": label, "split": "exploration", "alpha": bn.alpha_json(alpha), "n": str(n)}


def band_json(K: int, T: int, n: int, method: str, label: str = "t") -> dict:
    return {"family": "band", "label": label, "split": "exploration", "K": str(K), "T": str(T), "n": str(n), "method": method}


def request_text(cases: list) -> str:
    return json.dumps({"schemaVersion": "1", "cases": cases})


def run_main(argv: list) -> tuple:
    """コマンドを同じプロセスで実行し、(終了コード, 標準出力, 標準エラー) を返す。"""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = bn.main(argv)
    return code, out.getvalue(), err.getvalue()


def all_checks_pass(result: dict) -> bool:
    return all(value is True or value == bn.NA for value in result["checks"].values())


# --- 定義どおりの計算（実装Aの進め方と突き合わせる相手） ---------------------------------


def breakpoints(gamma: Q, times) -> list:
    half = Q(1, 0, 2, gamma.d)
    points = set()
    for t in times:
        points.add((-(gamma * t)).frac())
        points.add((half - gamma * t).frac())
    return sorted(points)


def intervals_by_definition(gamma: Q, total: int) -> list:
    """全ての区間で、中点から定義 x_t = 1{frac(Φ+tγ) ≥ 1/2} どおりに列を作る。"""
    points = breakpoints(gamma, range(total))
    intervals = []
    for index, left in enumerate(points):
        right = points[index + 1] if index + 1 < len(points) else Q(1, 0, 1, gamma.d)
        middle = (left + right) / 2
        bits = sum(bn.coin(middle, t, gamma) << t for t in range(total))
        intervals.append((bits, right - left))
    return intervals


def lemma_separates(alpha: Q, n: int, h: int) -> bool:
    """定義どおり: 長さ h の未来の区切りをまたがない状態のどの二つも、同じ弧に入らない。"""
    bounds = breakpoints(alpha, range(n))
    cuts = breakpoints(alpha, range(n, n + h))
    arcs = []
    for index, left in enumerate(bounds):
        right = bounds[index + 1] if index + 1 < len(bounds) else Q(1, 0, 1, alpha.d)
        if any(left < cut and cut < right for cut in cuts):
            continue  # 区切りをまたぐ状態
        arcs.append(sum(1 for cut in cuts if cut <= left) % len(cuts))
    return len(arcs) == len(set(arcs))


def horizon_by_definition(alpha: Q, n: int, limit: int = 4096):
    h = 2
    while h <= limit:
        if lemma_separates(alpha, n, h):
            return h
        h *= 2
    return None


def laws_separate(alpha: Q, n: int, h: int) -> bool:
    """未来の分布の全列挙: 状態ごとの (x_n..x_{n+h-1}) の分布が、全ての組で違う。"""
    laws = bn.future_laws(alpha, n, h)
    return bn.distinct_future_laws(laws, h) == len(laws)


def risks_by_resorting(beta: Q, n: int) -> list:
    """R5 の3を、k ごとに閾値を並べ直して計算する。"""
    zero, one = Q(0, 0, 1, beta.d), Q(1, 0, 1, beta.d)
    risks = []
    for k in range(1, n + 1):
        tau = one - (beta * k).frac()
        ticks = sorted({zero, one} | {one - (beta * j).frac() for j in range(1, k)})
        if tau in ticks:
            risks.append(zero)
            continue
        left = max(tick for tick in ticks if tick < tau)
        right = min(tick for tick in ticks if tau < tick)
        risks.append((tau - left) * (right - tau) / (right - left))
    return risks


def omega_by_definition(K: int, T: int) -> tuple:
    """全ての組 (a, s) を並べ、定義どおりに帯の条件 0 ≤ ℓ_j ≤ K（j=0..T）を調べる。"""
    per_sequence: dict = {}
    size = 0
    for start in range(K + 1):
        for steps in itertools.product((1, -1), repeat=T):
            level, inside = start, True
            for step in steps:
                level += step
                if not 0 <= level <= K:
                    inside = False
                    break
            if inside:
                bits = sum(1 << t for t, step in enumerate(steps) if step == 1)
                per_sequence[bits] = per_sequence.get(bits, 0) + 1
                size += 1
    return per_sequence, size


# --- 素朴な再計算（モジュールの生成、特徴、表の部品を使わない） ---------------------------


def naive_keys(seq: str) -> dict:
    n, last = len(seq), seq[-1]
    run = 1
    while run < n and seq[n - 1 - run] == last:
        run += 1
    ones = seq.count("1")
    keys = {"none": "", "face": f"B={last}", "count": f"c={ones}", "count_face": f"c={ones}|B={last}", "run": f"B={last}|r={run}"}
    for k in (1, 2, 3, 5, 8):
        if k <= n:
            keys[f"markov_{k}"] = seq[-k:]
    return keys


def naive_predictors(cells: list, total, number) -> dict:
    """cells は (基準ごとのキー, 重み, 次が表の重み) の並び。基準ごとの brier、classes、table を作る。"""
    tables: dict = {}
    for keys, weight, weight_up in cells:
        for name, key in keys.items():
            cell = tables.setdefault(name, {}).setdefault(key, [Fraction(0), Fraction(0)])
            cell[0] += weight
            cell[1] += weight_up
    predictors = {}
    for name, table in tables.items():
        risk = sum(w1 * (w - w1) / w for w, w1 in table.values()) / total
        predictors[name] = {"brier": number(risk), "classes": str(len(table))}
        if all(isinstance(key, str) for key in table) and name != "full_history":
            predictors[name]["table"] = [{"key": key, "p": number(table[key][1] / table[key][0]), "w": number(table[key][0] / total)}
                                         for key in sorted(table)]
    return predictors


def naive_rotation(p: int, q: int, n: int) -> tuple:
    """有理数 α=p/q。Φ を幅 1/(4q) の升目の中点で動かし、定義どおりに列を作る（区切りは 1/(2q) の倍数にある）。"""
    alpha, half = Fraction(p, q), Fraction(1, 2)
    beta = 2 * alpha
    grid = 4 * q
    weights: dict = {}
    for index in range(grid):
        phi = Fraction(2 * index + 1, 2 * grid)
        seq = "".join("1" if (phi + t * alpha) % 1 >= half else "0" for t in range(n + 1))
        cell = weights.setdefault(seq[:n], [Fraction(0), Fraction(0)])
        cell[0] += Fraction(1, grid)
        cell[1] += Fraction(1, grid) if seq[n] == "1" else 0

    def number(value: Fraction) -> dict:
        return {"a": bn.fraction_json(value), "b": {"den": "1", "num": "0"}}

    cells, state = [], []
    for seq, (weight, weight_up) in weights.items():
        flips = list(itertools.accumulate([0] + [int(seq[j] != seq[j - 1]) for j in range(1, n)]))
        delta = [j * beta - flips[j] for j in range(n)]
        roundups = sum(flips[j] - math.floor(j * beta) for j in range(1, n))
        keys = naive_keys(seq)
        keys["BV"] = f"B={seq[-1]}|c20={seq[0::2].count('1')}|c21={seq[1::2].count('1')}"
        keys["BC"] = (seq[-1], roundups)
        keys["BVC"] = (keys["BV"], roundups)
        keys["full_history"] = seq
        cells.append((keys, weight, weight_up))
        state.append({"B": seq[-1], "H": str(roundups), "history": seq, "p": number(weight_up / weight),
                      "u": number(delta[-1] - min(delta)), "v": number(max(delta) - delta[-1]), "w": number(weight)})
    state.sort(key=lambda row: (int(row["B"]), int(row["H"]), row["history"]))
    return naive_predictors(cells, Fraction(1), number), state


def naive_band(K: int, T: int, n: int) -> tuple:
    """全ての組 (a, s) を並べ、帯の条件を定義どおりに調べて、列ごとの重みを数える。"""
    weights: dict = {}
    for start in range(K + 1):
        for steps in itertools.product("10", repeat=T):
            level, inside = start, True
            for ch in steps:
                level += 1 if ch == "1" else -1
                if not 0 <= level <= K:
                    inside = False
                    break
            if inside:
                cell = weights.setdefault("".join(steps[:n]), [0, 0])
                cell[0] += 1
                cell[1] += steps[n] == "1"
    total = sum(weight for weight, _ in weights.values())
    cells, states = [], {}
    for seq, (weight, weight_up) in weights.items():
        path = [0] + list(itertools.accumulate(1 if ch == "1" else -1 for ch in seq))
        u, v = path[-1] - min(path), max(path) - path[-1]
        keys = naive_keys(seq)
        keys["uv"] = (u, v)
        keys["full_history"] = seq
        cells.append((keys, Fraction(weight), Fraction(weight_up)))
        state = states.setdefault((u, v), [0, 0, 0])
        state[0] += 1
        state[1] += weight
        state[2] += weight_up
    table = [{"histories": str(number), "p": bn.fraction_json(Fraction(weight_up, weight)), "u": str(u), "v": str(v),
              "w": bn.fraction_json(Fraction(weight, total))} for (u, v), (number, weight, weight_up) in sorted(states.items())]
    return naive_predictors(cells, Fraction(total), bn.fraction_json), table, {"histories": str(len(weights)), "omega_size": str(total)}


CHECKPOINT_ROTATION_SHA256 = "fad71c15cfae70540fcd477209642c5ebfef6237e75bb86954ec81d1adb41bd0"
CHECKPOINT_BAND_SHA256 = "5c2d6e34bfa96e14a63d989a2360aeba3f1713971704af035bcfb6198484d4d1"
# 採用案の照合点（提案Aの4.1節、4.2節のJSON。提案Bの4.1節、4.2節と同じバイト）。
CHECKPOINT_ROTATION = r'''{"alpha":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"},"d":"1"},"checks":{"bh_bijective":true,"cyclic_fingerprint_correspondence":true,"cyclic_reproduction":true,"cyclic_synergy_reproduction":"not_applicable","face_risk_closed_form":true,"flip_formula_matches":true,"full_history_risk_closed_form":true,"full_history_risk_nonincreasing":true,"future_laws_brute_force_agrees":true,"future_partition_separates_states":true,"history_probability_matches":true,"interval_length_kinds_at_most_three":true,"markov_risk_matches_shorter_history":true,"no_predictor_beats_full_history":true,"roundup_bits_are_binary":true,"run_risk_closed_form":true,"selection_certificate":"not_applicable","selection_cycle_balance":true,"state_count_matches":true,"state_risk_equals_full_history":true,"strict_over_face_matches_theorem":true,"strict_over_run_matches_theorem":true,"total_probability_is_one":true,"uv_bijective":true},"closed_forms":{"face":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"full_history":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"markov_1":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"markov_2":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"markov_3":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"run":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}}},"comparisons":[{"baseline":"none","gap":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"strict":true},{"baseline":"face","gap":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"strict":true},{"baseline":"count","gap":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"strict":true},{"baseline":"count_face","gap":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"strict":true},{"baseline":"run","gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"strict":false},{"baseline":"markov_1","gap":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"strict":true},{"baseline":"markov_2","gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"strict":false},{"baseline":"markov_3","gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"strict":false},{"baseline":"BV","gap":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"strict":true}],"derived":{"beta":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"irrational":false,"m":"2","q_beta":"2","theta":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}}},"enumeration":{"histories":"4","total_probability":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}}},"family":"rotation","label":"rot-cyc:k=1","minimality":{"horizon":"2"},"n":"4","predictors":{"BC":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"4"},"BV":{"brier":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"classes":"2","table":[{"key":"B=0|c20=1|c21=1","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=1|c20=1|c21=1","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}}]},"BVC":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"4"},"count":{"brier":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"classes":"1","table":[{"key":"c=2","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}}}]},"count_face":{"brier":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"classes":"2","table":[{"key":"c=2|B=0","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"c=2|B=1","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}}]},"face":{"brier":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"classes":"2","table":[{"key":"B=0","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=1","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}}]},"full_history":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"4"},"markov_1":{"brier":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"classes":"2","table":[{"key":"0","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"1","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}}]},"markov_2":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"4","table":[{"key":"00","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"01","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"10","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"11","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}}]},"markov_3":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"4","table":[{"key":"001","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"011","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"100","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"110","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}}]},"none":{"brier":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"classes":"1","table":[{"key":"","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}}}]},"run":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"4","table":[{"key":"B=0|r=1","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=0|r=2","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=1|r=1","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=1|r=2","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}}]}},"selection":[{"cycle_length":"4","cycle_ones":["2"],"good_denominators":[],"s":"1"},{"cycle_length":"2","cycle_ones":["1"],"good_denominators":[],"s":"2"},{"cycle_length":"4","cycle_ones":["2"],"good_denominators":[],"s":"3"},{"cycle_length":"1","cycle_ones":["0","1"],"good_denominators":[],"s":"4"}],"split":"exploration","state":{"count":"4","expected_count":"4","interval_length_kinds":"1","table":[{"B":"0","H":"0","history":"1100","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"u":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"v":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"B":"0","H":"2","history":"0110","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"u":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"v":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"B":"1","H":"0","history":"0011","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"u":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"v":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"B":"1","H":"2","history":"1001","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"u":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"v":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}}],"table_inline":true,"table_sha256":"0841f0cf3cc416698c25228ec6e478b452f09d594cf9cf1e6fc15debbb744f7d"}}'''
CHECKPOINT_BAND = r'''{"K":"2","T":"4","checks":{"future_law_matches_brute_force":true,"minimality_when_horizon_ge_K":true,"no_predictor_beats_full_history":true,"omega_size_matches_transfer_count":true,"prefix_weights_match_brute_force":true,"reflection_symmetry":true,"sequence_weight_is_K_plus_1_minus_range":true,"state_count_within_bound":true,"strict_over_count_matches_theorem":true,"uv_closed_form_matches":true,"uv_prediction_equals_history_prediction":true,"uv_risk_equals_full_history":true,"wide_band_bound":"not_applicable"},"comparisons":[{"baseline":"none","gap":{"den":"8","num":"1"},"strict":true},{"baseline":"face","gap":{"den":"72","num":"1"},"strict":true},{"baseline":"count","gap":{"den":"24","num":"1"},"strict":true},{"baseline":"count_face","gap":{"den":"1","num":"0"},"strict":false},{"baseline":"run","gap":{"den":"1","num":"0"},"strict":false},{"baseline":"markov_1","gap":{"den":"72","num":"1"},"strict":true},{"baseline":"markov_2","gap":{"den":"1","num":"0"},"strict":false}],"enumeration":{"histories":"4","omega_size":"12"},"family":"band","label":"band:K=2:T=4:n=2:omega","method":"omega","minimality":{"distinct_future_laws":"4","horizon":"2"},"n":"2","predictors":{"count":{"brier":{"den":"6","num":"1"},"classes":"3","table":[{"key":"c=0","p":{"den":"1","num":"1"},"w":{"den":"6","num":"1"}},{"key":"c=1","p":{"den":"2","num":"1"},"w":{"den":"3","num":"2"}},{"key":"c=2","p":{"den":"1","num":"0"},"w":{"den":"6","num":"1"}}]},"count_face":{"brier":{"den":"8","num":"1"},"classes":"4","table":[{"key":"c=0|B=0","p":{"den":"1","num":"1"},"w":{"den":"6","num":"1"}},{"key":"c=1|B=0","p":{"den":"4","num":"3"},"w":{"den":"3","num":"1"}},{"key":"c=1|B=1","p":{"den":"4","num":"1"},"w":{"den":"3","num":"1"}},{"key":"c=2|B=1","p":{"den":"1","num":"0"},"w":{"den":"6","num":"1"}}]},"face":{"brier":{"den":"36","num":"5"},"classes":"2","table":[{"key":"B=0","p":{"den":"6","num":"5"},"w":{"den":"2","num":"1"}},{"key":"B=1","p":{"den":"6","num":"1"},"w":{"den":"2","num":"1"}}]},"full_history":{"brier":{"den":"8","num":"1"},"classes":"4"},"markov_1":{"brier":{"den":"36","num":"5"},"classes":"2","table":[{"key":"0","p":{"den":"6","num":"5"},"w":{"den":"2","num":"1"}},{"key":"1","p":{"den":"6","num":"1"},"w":{"den":"2","num":"1"}}]},"markov_2":{"brier":{"den":"8","num":"1"},"classes":"4","table":[{"key":"00","p":{"den":"1","num":"1"},"w":{"den":"6","num":"1"}},{"key":"01","p":{"den":"4","num":"1"},"w":{"den":"3","num":"1"}},{"key":"10","p":{"den":"4","num":"3"},"w":{"den":"3","num":"1"}},{"key":"11","p":{"den":"1","num":"0"},"w":{"den":"6","num":"1"}}]},"none":{"brier":{"den":"4","num":"1"},"classes":"1","table":[{"key":"","p":{"den":"2","num":"1"},"w":{"den":"1","num":"1"}}]},"run":{"brier":{"den":"8","num":"1"},"classes":"4","table":[{"key":"B=0|r=1","p":{"den":"4","num":"3"},"w":{"den":"3","num":"1"}},{"key":"B=0|r=2","p":{"den":"1","num":"1"},"w":{"den":"6","num":"1"}},{"key":"B=1|r=1","p":{"den":"4","num":"1"},"w":{"den":"3","num":"1"}},{"key":"B=1|r=2","p":{"den":"1","num":"0"},"w":{"den":"6","num":"1"}}]},"uv":{"brier":{"den":"8","num":"1"},"classes":"4"}},"split":"exploration","state":{"count":"4","max_count":"5","table":[{"histories":"1","p":{"den":"4","num":"3"},"u":"0","v":"1","w":{"den":"3","num":"1"}},{"histories":"1","p":{"den":"1","num":"1"},"u":"0","v":"2","w":{"den":"6","num":"1"}},{"histories":"1","p":{"den":"4","num":"1"},"u":"1","v":"0","w":{"den":"3","num":"1"}},{"histories":"1","p":{"den":"1","num":"0"},"u":"2","v":"0","w":{"den":"6","num":"1"}}]}}'''


class NumberTests(unittest.TestCase):
    def test_sign(self) -> None:
        """[数] 符号: 近い二つの値、負の係数、0。"""
        self.assertEqual(Q(1393, -985, 1, 2).sign(), -1)
        self.assertEqual(Q(3363, -2378, 1, 2).sign(), 1)
        self.assertEqual(Q(-1393, 985, 1, 2).sign(), 1)
        self.assertEqual(Q(-3, -1, 7, 5).sign(), -1)
        self.assertEqual(Q(0, 0, 1, 5).sign(), 0)
        self.assertEqual(Q(0, -1, 3, 5).sign(), -1)
        self.assertEqual(Q(-7, 0, 2, 1).sign(), -1)
        self.assertEqual(abs(Q(1393, -985, 1, 2)), Q(-1393, 985, 1, 2))

    def test_comparison(self) -> None:
        """[数] 比較: √2-1 の近似分数との大小と、並べ替え。"""
        silver = SILVER
        below, above = Q(12, 0, 29, 2), Q(29, 0, 70, 2)
        self.assertTrue(below < silver < above)
        self.assertTrue(above > silver >= silver)
        self.assertFalse(silver < silver)
        self.assertEqual(sorted([above, silver, below, Q(0, 0, 1, 2)]), [Q(0, 0, 1, 2), below, silver, above])
        big = 10 ** 40
        self.assertTrue(Q(big, 0, big + 1, 2) < 1)
        self.assertTrue(Q(big * 14142135623730950488, -big * 10 ** 19, 1, 2) < 0)  # 1.4142…048 < √2

    def test_floor(self) -> None:
        """[数] 床関数: 負の係数、大きい整数、有理数。"""
        self.assertEqual(Q(3, -1, 2, 5).floor(), 0)
        self.assertEqual(Q(0, -1, 1, 2).floor(), -2)
        self.assertEqual(Q(1, -1, 2, 5).floor(), -1)
        self.assertEqual(Q(-(10 ** 40), 10 ** 40, 7, 2).floor(), 591733660532992926859555320299568683670)
        self.assertEqual(Q(-7, 0, 2, 1).floor(), -4)
        self.assertEqual(Q(7, 0, 2, 1).floor(), 3)
        self.assertEqual(Q(0, 10 ** 35, 1, 3).floor(), math.isqrt(3 * 10 ** 70))
        self.assertEqual(Q(0, -(10 ** 35), 1, 3).floor(), -math.isqrt(3 * 10 ** 70) - 1)
        self.assertEqual(Q(5, 0, 1, 7).floor(), 5)
        self.assertEqual(Q(1, -1, 2, 5).frac(), Q(3, -1, 2, 5))

    def test_inverse_and_arithmetic(self) -> None:
        """[数] 逆数と四則。"""
        self.assertEqual(Q(3, -1, 2, 5).inverse(), Q(3, 1, 2, 5))
        for value in (GOLDEN, SILVER, Q(-5, 3, 11, 7), Q(10 ** 31 + 1, -(10 ** 30), 3, 2), rational(-7, 3)):
            self.assertEqual(value * value.inverse(), 1)
            self.assertEqual(value / value, 1)
            self.assertEqual(value - value, 0)
            self.assertEqual(1 - (1 - value), value)
        self.assertEqual(SILVER * SILVER, Q(3, -2, 1, 2))
        self.assertEqual(rational(1, 3) + rational(1, 6), rational(1, 2))
        with self.assertRaises(ZeroDivisionError):
            Q(0, 0, 1, 5).inverse()
        with self.assertRaises(ValueError):
            GOLDEN + SILVER

    def test_normal_form_is_unique(self) -> None:
        """[数] 既約の三つ組は一意で、辞書のキーに使える。"""
        self.assertEqual(Q(2, 4, 6, 5), Q(1, 2, 3, 5))
        self.assertEqual(hash(Q(2, 4, 6, 5)), hash(Q(1, 2, 3, 5)))
        self.assertEqual(Q(-1, 0, -2, 1), rational(1, 2))
        self.assertEqual(len({Q(2, 4, 6, 5), Q(1, 2, 3, 5), Q(-1, -2, -3, 5)}), 1)
        self.assertEqual(Q(2, 4, 6, 5).to_json(), {"a": {"den": "3", "num": "1"}, "b": {"den": "3", "num": "2"}})
        self.assertEqual(rational(0, 5).to_json(), {"a": {"den": "1", "num": "0"}, "b": {"den": "1", "num": "0"}})
        self.assertEqual(Q(3, -1, 2, 5).to_json(), {"a": {"den": "2", "num": "3"}, "b": {"den": "2", "num": "-1"}})


class CanonicalJsonTests(unittest.TestCase):
    def test_key_order_and_separators(self) -> None:
        """[正規のJSON] キーは符号位置の昇順（大文字、_、小文字）。空白を入れない。"""
        self.assertEqual(bn.canonical({"a": "1", "_": "2", "B": "3", "BV": [], "b": {"z": True, "A": "x/y"}}),
                         '{"B":"3","BV":[],"_":"2","a":"1","b":{"A":"x/y","z":true}}')
        self.assertEqual(bn.canonical({"key": ""}), '{"key":""}')
        self.assertEqual(bn.canonical({"日本語": "表"}), '{"\\u65e5\\u672c\\u8a9e":"\\u8868"}')

    def test_output_ends_with_one_newline_and_digest_excludes_it(self) -> None:
        """[正規のJSON] 出力の末尾の改行は一つ。ダイジェストは改行を含めない。"""
        code, out, _ = run_main(["run", "--request", self._request()])
        self.assertEqual(code, 0)
        self.assertTrue(out.endswith("}\n") and not out.endswith("\n\n"))
        self.assertTrue(out.isascii())
        document = json.loads(out)
        self.assertEqual(sorted(document), ["results", "results_sha256", "schemaVersion"])
        self.assertEqual(out, bn.canonical(document) + "\n")
        expected = hashlib.sha256(bn.canonical(document["results"]).encode("ascii")).hexdigest()
        self.assertEqual(document["results_sha256"], expected)
        result = document["results"][0]
        self.assertEqual(result["predictors"]["none"]["table"][0]["key"], "")
        rows = result["state"]["table"]
        self.assertEqual(result["state"]["table_sha256"], hashlib.sha256(bn.canonical(rows).encode("ascii")).hexdigest())

    def _request(self) -> str:
        self._directory = tempfile.TemporaryDirectory()
        self.addCleanup(self._directory.cleanup)
        path = Path(self._directory.name) / "request.json"
        path.write_text(request_text([rotation_json(rational(1, 8), 8, "a"), band_json(2, 5, 3, "omega", "b")]))
        return str(path)


class CheckpointTests(unittest.TestCase):
    def test_rotation_checkpoint_bytes(self) -> None:
        """[計算例] rot-cyc:k=1 の一件を、採用案の照合点とバイトで再現する。"""
        self.assertEqual(hashlib.sha256(CHECKPOINT_ROTATION.encode("ascii")).hexdigest(), CHECKPOINT_ROTATION_SHA256)
        result, _ = bn.rotation_result(rotation_case(rational(1, 4), 4, "rot-cyc:k=1"))
        self.assertEqual(bn.canonical(result), CHECKPOINT_ROTATION)
        self.assertEqual(bn.digest(result), CHECKPOINT_ROTATION_SHA256)

    def test_band_checkpoint_bytes(self) -> None:
        """[計算例] band:K=2:T=4:n=2:omega の一件を、採用案の照合点とバイトで再現する。"""
        self.assertEqual(hashlib.sha256(CHECKPOINT_BAND.encode("ascii")).hexdigest(), CHECKPOINT_BAND_SHA256)
        result, _ = bn.band_result(band_case(2, 4, 2, "omega", "band:K=2:T=4:n=2:omega"))
        self.assertEqual(bn.canonical(result), CHECKPOINT_BAND)
        self.assertEqual(bn.digest(result), CHECKPOINT_BAND_SHA256)

    def test_checkpoints_through_the_command(self) -> None:
        """[計算例] run コマンドの出力の results の一件ぶんが、照合点と同じバイトになる。"""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "request.json"
            path.write_text(request_text([
                rotation_json(rational(2, 8), 4, "rot-cyc:k=1"),  # 既約でない分数は既約に直して使う
                band_json(2, 4, 2, "omega", "band:K=2:T=4:n=2:omega"),
            ]))
            code, out, _ = run_main(["run", "--request", str(path)])
        self.assertEqual(code, 0)
        self.assertEqual(out, '{"results":[' + CHECKPOINT_ROTATION + "," + CHECKPOINT_BAND + '],"results_sha256":"'
                         + hashlib.sha256(("[" + CHECKPOINT_ROTATION + "," + CHECKPOINT_BAND + "]").encode("ascii")).hexdigest()
                         + '","schemaVersion":"1"}\n')

    def test_proposer_b_reference_digests(self) -> None:
        """[計算例] 提案Bの4.3節が挙げた二件のダイジェスト（提案者の試作の値。拘束する照合点ではない）。"""
        result, _ = bn.rotation_result(rotation_case(GOLDEN, 13, "rot-alg:d=5:a=3/2:b=-1/2:n=13"))
        self.assertEqual(bn.digest(result), "eb5032ea789ef0f55e78d4752a34fa8d350fea8904b38bb04f3b63fe391a30c5")
        control = {"family": "iid_control", "label": "iid-rot-alg:d=5:a=3/2:b=-1/2:n=8", "split": "exploration",
                   "features": "rotation", "alpha": GOLDEN, "n": 8}
        result, _ = bn.iid_result(control)
        self.assertEqual(bn.digest(result), "be10483e53f7e14c00923f66c1fbdcbb39e5a1e7cc1cdc65c1ca909e88fab2de")


class DefinitionTests(unittest.TestCase):
    def test_rotation_table_of_the_checkpoint(self) -> None:
        """[定義] α=1/4、n=4 の四つの列の B、H、u、v（提案の4.1節の表）。"""
        half, zero = rational(1, 2), rational(0, 1)
        expected = {"0011": (1, 0, half, zero), "0110": (0, 2, zero, half), "1100": (0, 0, half, zero), "1001": (1, 2, zero, half)}
        for seq, (face, roundups, u, v) in expected.items():
            features = bn.rotation_features(seq, rational(1, 4))
            self.assertEqual((features["B"], features["H"], features["u"], features["v"]), (face, roundups, u, v))
            self.assertTrue(features["valid"] and features["binary"])
            self.assertEqual(features["V"], (1, 1))
        observed = {bn.bits_to_sequence(bits, 4): bits >> 4 for bits, _ in bn.rotation_intervals(rational(1, 4), 5)}
        self.assertEqual(observed, {"0011": 0, "0110": 0, "1100": 1, "1001": 1})

    def test_band_table_of_the_checkpoint(self) -> None:
        """[定義] K=2、T=4、n=2 の四つの列の (u,v)、重み、次が表の重み（提案の4.2節の表）。"""
        self.assertEqual(bn.walk_counts(2, 4)[1], [1, 2, 1])
        self.assertEqual(bn.walk_counts(2, 4)[2], [2, 2, 2])
        self.assertEqual(bn.walk_counts(2, 4)[4], [4, 4, 4])
        self.assertEqual({seq: bn.band_features(seq) for seq in ("11", "10", "01", "00")},
                         {"11": (2, 0), "10": (0, 1), "01": (1, 0), "00": (0, 2)})
        self.assertEqual(bn.band_prefix_weights(2, 4, 2), {"11": (2, 0), "10": (4, 3), "01": (4, 1), "00": (2, 2)})

    def test_invalid_is_decided_by_u_plus_v(self) -> None:
        """[定義] α=1/5 の列 0010 は、e_j が全部0か1なのに、u+v=6/5 で invalid になる。"""
        features = bn.rotation_features("0010", rational(1, 5))
        self.assertTrue(features["binary"])
        self.assertEqual(features["u"] + features["v"], rational(6, 5))
        self.assertFalse(features["valid"])
        self.assertEqual(bn.rotation_feature_keys("0010", rational(1, 5))["BC"], (0, ("invalid",)))

    def test_rotation_output_agrees_with_naive_recomputation(self) -> None:
        """[定義] 有理数の回転数で、素朴な再計算（モジュールの生成、特徴、表の部品を使わない）と、predictors と状態の表の全体が一致。"""
        for p, q, n in ((3, 10, 4), (2, 7, 9), (5, 12, 6), (1, 8, 8), (3, 19, 11)):
            with self.subTest(alpha=f"{p}/{q}", n=n):
                result, _ = bn.rotation_result(rotation_case(rational(p, q), n))
                predictors, state = naive_rotation(p, q, n)
                self.assertEqual(result["predictors"], predictors)
                self.assertEqual(result["state"]["table"], state)

    def test_band_output_agrees_with_naive_recomputation(self) -> None:
        """[定義] 帯つき族で、全ての組の素朴な再計算と、predictors、状態の表、組の数、列の数が一致。"""
        for K, T, n in ((1, 5, 3), (3, 7, 4), (2, 9, 8), (5, 5, 4), (6, 9, 2)):
            predictors, table, enumeration = naive_band(K, T, n)
            for method in ("omega", "prefix"):
                with self.subTest(K=K, T=T, n=n, method=method):
                    result, _ = bn.band_result(band_case(K, T, n, method))
                    self.assertEqual(result["predictors"], predictors)
                    self.assertEqual(result["state"]["table"], table)
                    self.assertEqual(result["enumeration"], enumeration)

    def test_baseline_keys(self) -> None:
        """[定義] 基準の区分のキー（連の長さは x_{n-1} を含めて数える。直近 k 個は時刻の順）。"""
        keys = bn.baseline_keys("0110111")
        self.assertEqual(keys, {"face": "B=1", "count": "c=5", "count_face": "c=5|B=1", "run": "B=1|r=3",
                                "markov_1": "1", "markov_2": "11", "markov_3": "111", "markov_5": "10111"})
        self.assertEqual(bn.baseline_keys("000")["run"], "B=0|r=3")
        self.assertEqual(bn.rotation_feature_keys("0110111", GOLDEN)["BV"], "B=1|c20=3|c21=2")
        self.assertEqual(bn.fair_half_window_starts("0011"), [1, 3])
        self.assertEqual(bn.fair_half_window_starts("0110"), [0, 2])


class NormalTests(unittest.TestCase):
    def test_registered_exploration_cases(self) -> None:
        """[正常系] 登録した探索の条件で、check が全部 true か not_applicable。"""
        document = json.loads(REGISTERED.read_text())
        exploration = [case for case in document["cases"] if case["split"] == "exploration"]
        self.assertEqual(len(exploration), 18)
        output, _ = bn.run_request(request_text(exploration))
        self.assertEqual([result["label"] for result in output["results"]], [case["label"] for case in exploration])
        for result in output["results"]:
            with self.subTest(label=result["label"]):
                self.assertTrue(all_checks_pass(result), result["checks"])
        self.assertFalse(bn.has_false_check(output["results"]))

    def test_cyclic_necklace_formulas(self) -> None:
        """[正常系] 証明済みの値: k=1..8 の周期ネックレス形の式（状態 4k、R(face)、相乗形の三つのrisk）。"""
        for k in range(1, 9):
            with self.subTest(k=k):
                result, _ = bn.rotation_result(rotation_case(rational(1, 4 * k), 4 * k))
                checks = result["checks"]
                self.assertTrue(all_checks_pass(result), checks)
                self.assertIs(checks["cyclic_reproduction"], True)
                self.assertIs(checks["cyclic_fingerprint_correspondence"], True)
                self.assertEqual(checks["cyclic_synergy_reproduction"], bn.NA if k == 1 else True)
                self.assertEqual(result["state"]["count"], str(4 * k))
                self.assertEqual(result["enumeration"]["histories"], str(4 * k))
                self.assertEqual(result["predictors"]["face"]["brier"], rational(2 * k - 1, 4 * k * k).to_json())
                self.assertEqual(result["predictors"]["BV"]["brier"], result["predictors"]["face"]["brier"])
                for name in ("run", "BC", "BVC", "full_history"):
                    self.assertEqual(result["predictors"][name]["brier"], rational(0, 1).to_json())
                self.assertEqual(result["derived"]["q_beta"], str(2 * k))

    def test_irrational_structure(self) -> None:
        """[正常系] 無理数の回転数: 状態 2n、区間の長さは3種類以下、良い分母と |2S-q|。"""
        result, _ = bn.rotation_result(rotation_case(GOLDEN, 13))
        self.assertTrue(all_checks_pass(result), result["checks"])
        self.assertEqual(result["state"]["count"], "26")
        self.assertEqual(result["derived"], {"beta": Q(3, -1, 1, 5).to_json(), "irrational": True, "m": "1",
                                             "q_beta": "infinite", "theta": Q(-1, 1, 4, 5).to_json()})
        first = result["selection"][0]
        self.assertEqual((first["cycle_length"], first["cycle_ones"]), (bn.NA, []))
        self.assertEqual([(entry["q"], entry["max_abs_2S_minus_q"]) for entry in first["good_denominators"]],
                         [("1", "1"), ("2", "2"), ("3", "1"), ("5", "1"), ("8", "2"), ("13", "1"), ("21", "1"), ("34", "2"), ("55", "1")])
        second = result["selection"][1]["good_denominators"]
        self.assertNotIn("2", [entry["q"] for entry in second])  # p=2、q=2 は既約でないので載せない
        self.assertIn(("3", "3"), [(entry["q"], entry["max_abs_2S_minus_q"]) for entry in second])  # 上界の3に届く例
        self.assertEqual([item["baseline"] for item in result["comparisons"]],
                         ["none", "face", "count", "count_face", "run", "markov_1", "markov_2", "markov_3", "markov_5", "markov_8", "BV"])

    def test_band_structure(self) -> None:
        """[正常系] 帯つき族: 探索の条件 (3,16,8) の組の数、列の数、状態の数。"""
        result, _ = bn.band_result(band_case(3, 16, 8, "omega"))
        self.assertTrue(all_checks_pass(result), result["checks"])
        self.assertEqual(result["enumeration"], {"histories": "130", "omega_size": "8362"})
        self.assertEqual((result["state"]["count"], result["state"]["max_count"]), ("9", "9"))
        self.assertEqual([row["histories"] for row in result["state"]["table"]], ["1", "15", "18", "1", "14", "24", "15", "24", "18"])
        self.assertEqual(result["minimality"], {"distinct_future_laws": "9", "horizon": "8"})
        prefix, _ = bn.band_result(band_case(3, 16, 8, "prefix"))
        for key in ("enumeration", "state", "predictors", "comparisons", "minimality"):
            self.assertEqual(prefix[key], result[key])


class BoundaryTests(unittest.TestCase):
    def assert_pass(self, result: dict) -> None:
        self.assertTrue(all_checks_pass(result), {k: v for k, v in result["checks"].items() if v is False})

    def test_n_is_one(self) -> None:
        """[境界] n=1: 状態は二つ、horizon は2、直近 k 個は k=1 だけ、R(run) の閉じた式は適用しない。"""
        for alpha in SMALL_ALPHAS:
            with self.subTest(alpha=alpha):
                result, _ = bn.rotation_result(rotation_case(alpha, 1))
                self.assert_pass(result)
                self.assertEqual(result["state"]["count"], "2")
                self.assertEqual(result["minimality"], {"horizon": "2"})
                self.assertEqual(sorted(result["closed_forms"]), ["face", "full_history", "markov_1", "run"])
                self.assertEqual(result["closed_forms"]["run"], bn.NA)
                self.assertEqual(result["checks"]["run_risk_closed_form"], bn.NA)
                self.assertIs(result["checks"]["full_history_risk_nonincreasing"], True)
                self.assertEqual(result["predictors"]["full_history"]["brier"], result["predictors"]["face"]["brier"])
                self.assertFalse(any(item["strict"] for item in result["comparisons"] if item["baseline"] != "none"))

    def test_small_n_for_every_small_alpha(self) -> None:
        """[境界] n=2..12: β=1/2、閾値が重なる有理数（n が周期を超える場合を含む）、無理数。"""
        for alpha in SMALL_ALPHAS:
            for n in range(2, 13):
                with self.subTest(alpha=alpha, n=n):
                    result, _ = bn.rotation_result(rotation_case(alpha, n))
                    self.assert_pass(result)
                    face = next(item for item in result["comparisons"] if item["baseline"] == "face")
                    self.assertTrue(face["strict"])  # R5 の5: n≥2 なら現在の面の基準に狭義に勝つ

    def test_rational_beyond_period(self) -> None:
        """[境界] 有理数で n が周期以上: 状態は 2q_β、列の全体のriskは0。"""
        for alpha, q_beta in ((rational(3, 10), 5), (rational(2, 7), 7), (rational(1, 4), 2), (rational(5, 12), 6)):
            for n in (q_beta, q_beta + 1, 2 * q_beta + 3):
                with self.subTest(alpha=alpha, n=n):
                    result, _ = bn.rotation_result(rotation_case(alpha, n))
                    self.assert_pass(result)
                    self.assertEqual(result["state"]["count"], str(2 * q_beta))
                    self.assertEqual(result["predictors"]["full_history"]["brier"], rational(0, 1).to_json())
                    self.assertEqual(result["derived"]["irrational"], False)

    def test_run_closed_form_applicability(self) -> None:
        """[境界] n < m_β+2 では R(run) の閉じた式を適用しない。n = m_β+2 から適用する。"""
        alpha = rational(1, 20)  # β=1/10、m_β=10、θ=0
        below, _ = bn.rotation_result(rotation_case(alpha, 11))
        self.assert_pass(below)
        self.assertEqual((below["checks"]["run_risk_closed_form"], below["closed_forms"]["run"]), (bn.NA, bn.NA))
        at, _ = bn.rotation_result(rotation_case(alpha, 12))
        self.assert_pass(at)
        self.assertIs(at["checks"]["run_risk_closed_form"], True)
        self.assertEqual(at["closed_forms"]["run"], rational(0, 1).to_json())
        run = next(item for item in at["comparisons"] if item["baseline"] == "run")
        self.assertFalse(run["strict"])  # 1/β が整数の族では、連の長さの基準に対する改善は0

    def test_strict_over_run_threshold(self) -> None:
        """[境界] R5 の6: 連の長さの基準に狭義に勝つのは θ≠0 かつ n≥2m_β+1 のときに限る。"""
        for alpha in (GOLDEN, SILVER, Q(-1, 1, 4, 2), rational(3, 10), rational(2, 7), rational(1, 8), rational(3, 16)):
            inverse = (alpha * 2).inverse()
            m, theta = inverse.floor(), inverse.frac()
            for n in range(1, 2 * m + 5):
                with self.subTest(alpha=alpha, n=n):
                    result, _ = bn.rotation_result(rotation_case(alpha, n))
                    self.assert_pass(result)
                    run = next(item for item in result["comparisons"] if item["baseline"] == "run")
                    self.assertEqual(run["strict"], theta != 0 and n >= 2 * m + 1)

    def test_irrational_beyond_horizon_limit(self) -> None:
        """[境界] 無理数で n>160: horizon は not_computed、状態の表は出力に入れずダイジェストだけを残す。"""
        result, _ = bn.rotation_result(rotation_case(GOLDEN, 161))
        self.assert_pass(result)
        self.assertEqual(result["minimality"], {"horizon": "not_computed"})
        self.assertEqual(result["checks"]["future_partition_separates_states"], bn.NA)
        self.assertEqual(result["checks"]["future_laws_brute_force_agrees"], bn.NA)
        self.assertEqual((result["state"]["table_inline"], result["state"]["table"]), (False, []))
        self.assertRegex(result["state"]["table_sha256"], r"^[0-9a-f]{64}$")
        self.assertEqual(result["state"]["count"], "322")
        inline, _ = bn.rotation_result(rotation_case(GOLDEN, 34))
        self.assertEqual((inline["state"]["table_inline"], len(inline["state"]["table"])), (True, 68))
        cut, _ = bn.rotation_result(rotation_case(GOLDEN, 35))
        self.assertEqual((cut["state"]["table_inline"], cut["state"]["table"]), (False, []))

    def test_cyclic_checks_are_applied_by_value(self) -> None:
        """[境界] ラベルが rot-rat でも、α=1/8、n=8 なら周期ネックレスの check を適用する。"""
        result, _ = bn.rotation_result(rotation_case(rational(1, 8), 8, "rot-rat:p=1:q=8:n=8"))
        for name in ("cyclic_reproduction", "cyclic_fingerprint_correspondence", "cyclic_synergy_reproduction"):
            self.assertIs(result["checks"][name], True)
        other, _ = bn.rotation_result(rotation_case(rational(1, 8), 7, "rot-cyc:k=2"))
        for name in ("cyclic_reproduction", "cyclic_fingerprint_correspondence", "cyclic_synergy_reproduction"):
            self.assertEqual(other["checks"][name], bn.NA)

    def test_band_boundaries(self) -> None:
        """[境界] 帯: K=1、T=n+1、r<K、K≥T、r>16。"""
        for K, T, n in ((1, 4, 3), (1, 5, 4), (2, 3, 2), (3, 5, 4), (5, 4, 3), (8, 6, 3), (2, 2, 1)):
            for method in ("omega", "prefix"):
                with self.subTest(K=K, T=T, n=n, method=method):
                    result, _ = bn.band_result(band_case(K, T, n, method))
                    self.assert_pass(result)
                    self.assertEqual(result["checks"]["wide_band_bound"], True if K >= T else bn.NA)
                    self.assertEqual(result["checks"]["minimality_when_horizon_ge_K"], True if K <= T - n else bn.NA)
                    self.assertEqual(result["checks"]["future_law_matches_brute_force"], True if method == "omega" else bn.NA)
        short, _ = bn.band_result(band_case(3, 5, 4, "omega"))  # r=1 < K=3: 違う (u,v) が同じ未来の分布を持つ
        self.assertEqual((short["state"]["count"], short["minimality"]), ("9", {"distinct_future_laws": "7", "horizon": "1"}))
        far, _ = bn.band_result(band_case(2, 20, 3, "prefix"))  # r=17 > 16
        self.assert_pass(far)
        self.assertEqual(far["minimality"], {"distinct_future_laws": "not_computed", "horizon": "not_computed"})
        self.assertEqual(far["checks"]["minimality_when_horizon_ge_K"], bn.NA)

    def test_strict_over_count_pattern(self) -> None:
        """[境界] U3: 個数の基準に狭義に勝つのは（K≥2 かつ n≥2）または（K=1 かつ n が偶数）のときに限る。"""
        for K in range(1, 5):
            for n in range(1, 7):
                for extra in (1, 2, 5):
                    with self.subTest(K=K, n=n, T=n + extra):
                        result, _ = bn.band_result(band_case(K, n + extra, n, "prefix"))
                        self.assert_pass(result)
                        count = next(item for item in result["comparisons"] if item["baseline"] == "count")
                        self.assertEqual(count["strict"], (K >= 2 and n >= 2) or (K == 1 and n % 2 == 0))


class InvalidInputTests(unittest.TestCase):
    def cases(self) -> dict:
        good_rotation = rotation_json(rational(1, 8), 8)
        good_band = band_json(3, 16, 8, "omega")
        good_control = {"family": "iid_control", "label": "c", "split": "validation", "features": "band", "n": "5"}

        def changed(base: dict, **updates) -> dict:
            return {key: value for key, value in {**base, **updates}.items() if value is not None}

        def alpha(d, a, b) -> dict:
            return {"d": d, "a": {"num": a[0], "den": a[1]}, "b": {"num": b[0], "den": b[1]}}

        return {
            "alpha is zero": changed(good_rotation, alpha=alpha("1", ("0", "1"), ("0", "1"))),
            "alpha is negative": changed(good_rotation, alpha=alpha("1", ("-1", "8"), ("0", "1"))),
            "alpha is one half": changed(good_rotation, alpha=alpha("1", ("1", "2"), ("0", "1"))),
            "alpha above one half": changed(good_rotation, alpha=alpha("2", ("0", "1"), ("1", "2"))),
            "irrational alpha is negative": changed(good_rotation, alpha=alpha("2", ("1", "1"), ("-1", "1"))),
            "d has a square factor": changed(good_rotation, alpha=alpha("12", ("-3", "1"), ("1", "1"))),
            "d is a square": changed(good_rotation, alpha=alpha("4", ("0", "1"), ("1", "8"))),
            "d=1 with b": changed(good_rotation, alpha=alpha("1", ("1", "8"), ("1", "8"))),
            "d>=2 without b": changed(good_rotation, alpha=alpha("2", ("1", "8"), ("0", "1"))),
            "d is zero": changed(good_rotation, alpha=alpha("0", ("1", "8"), ("0", "1"))),
            "d is negative": changed(good_rotation, alpha=alpha("-2", ("1", "8"), ("1", "8"))),
            "denominator is zero": changed(good_rotation, alpha=alpha("1", ("1", "0"), ("0", "1"))),
            "denominator is negative": changed(good_rotation, alpha=alpha("1", ("-1", "-8"), ("0", "1"))),
            "b denominator is zero": changed(good_rotation, alpha=alpha("1", ("1", "8"), ("0", "0"))),
            "alpha lacks a key": changed(good_rotation, alpha={"d": "1", "a": {"num": "1", "den": "8"}}),
            "alpha has an extra key": changed(good_rotation, alpha={**good_rotation["alpha"], "c": "1"}),
            "fraction has an extra key": changed(good_rotation, alpha={"d": "1", "a": {"num": "1", "den": "8", "x": "1"}, "b": {"num": "0", "den": "1"}}),
            "alpha is not an object": changed(good_rotation, alpha="1/8"),
            "n is zero": changed(good_rotation, n="0"),
            "n is negative": changed(good_rotation, n="-3"),
            "n is a JSON number": changed(good_rotation, n=8),
            "n has a plus sign": changed(good_rotation, n="+3"),
            "n has a leading zero": changed(good_rotation, n="03"),
            "n is minus zero": changed(good_rotation, n="-0"),
            "n has a leading space": changed(good_rotation, n=" 3"),
            "n has a trailing newline": changed(good_rotation, n="3\n"),
            "n is empty": changed(good_rotation, n=""),
            "n is a decimal": changed(good_rotation, n="3.0"),
            "rotation has an extra key": changed(good_rotation, K="3"),
            "rotation lacks split": changed(good_rotation, split=None),
            "rotation lacks alpha": changed(good_rotation, alpha=None),
            "unknown split": changed(good_rotation, split="test"),
            "label is empty": changed(good_rotation, label=""),
            "label is not ASCII": changed(good_rotation, label="回転"),
            "label has a control character": changed(good_rotation, label="a\tb"),
            "label is not a string": changed(good_rotation, label=["a"]),
            "unknown family": changed(good_rotation, family="walk"),
            "family is missing": changed(good_rotation, family=None),
            "K is zero": changed(good_band, K="0"),
            "T equals n": changed(good_band, T="8"),
            "T below n": changed(good_band, T="7"),
            "band n is zero": changed(good_band, n="0"),
            "unknown method": changed(good_band, method="exact"),
            "method is missing": changed(good_band, method=None),
            "band has alpha": changed(good_band, alpha=good_rotation["alpha"]),
            "K is a JSON number": changed(good_band, K=3),
            "unknown features": changed(good_control, features="dice"),
            "features is missing": changed(good_control, features=None),
            "band control with alpha": changed(good_control, alpha=good_rotation["alpha"]),
            "rotation control without alpha": changed(good_control, features="rotation"),
            "control n is zero": changed(good_control, n="0"),
            "case is not an object": ["rotation"],
        }

    def documents(self) -> dict:
        good = rotation_json(rational(1, 8), 8)
        documents = {name: request_text([case]) for name, case in self.cases().items()}
        documents["duplicate label"] = request_text([good, band_json(3, 16, 8, "omega")])
        documents["not JSON"] = "{"
        documents["empty text"] = ""
        documents["top level is a list"] = json.dumps([good])
        documents["schemaVersion is wrong"] = json.dumps({"schemaVersion": "2", "cases": [good]})
        documents["schemaVersion is a number"] = json.dumps({"schemaVersion": 1, "cases": [good]})
        documents["schemaVersion is missing"] = json.dumps({"cases": [good]})
        documents["top level has an extra key"] = json.dumps({"schemaVersion": "1", "cases": [good], "meta": {}})
        documents["cases is not a list"] = json.dumps({"schemaVersion": "1", "cases": {"0": good}})
        return documents

    def test_parse_request_rejects_every_invalid_input(self) -> None:
        """[不可能な入力] Design Contract 12.3節の全部と、提案Aの I1〜I4 を、不正な入力として退ける。"""
        for name, text in self.documents().items():
            with self.subTest(name=name):
                with self.assertRaises(bn.InvalidInput):
                    bn.parse_request(text)

    def test_exit_code_two_with_empty_stdout(self) -> None:
        """[不可能な入力] 終了コードは2で、標準出力は空、標準エラーは一行。不正な条件が一つでもあれば何も出さない。"""
        documents = self.documents()
        documents["one bad case after a good one"] = request_text(
            [rotation_json(rational(1, 8), 8, "good"), rotation_json(rational(1, 8), 8, "bad") | {"n": "0"}]
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "request.json"
            for name, text in documents.items():
                with self.subTest(name=name):
                    path.write_text(text)
                    for argv in (["run", "--request", str(path)],
                                 ["write-artifact", "--request", str(path), "--output", str(Path(directory) / "out.json")]):
                        code, out, err = run_main(argv)
                        self.assertEqual((code, out), (2, ""))
                        self.assertEqual(err.count("\n"), 1)
            self.assertFalse((Path(directory) / "out.json").exists())
            code, out, err = run_main(["run", "--request", str(Path(directory) / "missing.json")])
            self.assertEqual((code, out, err.count("\n")), (2, "", 1))
            for argv in (["run"], ["unknown-command"], [], ["run", "--request"], ["select-holdout", "--seed", "0" * 63],
                         ["select-holdout", "--seed", "F" * 64], ["select-holdout", "--seed", "g" * 64]):
                with self.subTest(argv=argv):
                    code, out, err = run_main(argv)
                    self.assertEqual((code, out, err.count("\n")), (2, "", 1))

    def test_valid_edge_inputs_are_accepted(self) -> None:
        """[不可能な入力] 既約でない分数は既約に直して使う。α は 1/2 のすぐ下まで受け付ける。"""
        cases = bn.parse_request(request_text([
            {"family": "rotation", "label": " ~", "split": "holdout", "n": "1",
             "alpha": {"d": "1", "a": {"num": "6", "den": "48"}, "b": {"num": "0", "den": "7"}}},
            {"family": "rotation", "label": "b", "split": "validation", "n": "2",
             "alpha": {"d": "2", "a": {"num": "-4", "den": "4"}, "b": {"num": "3", "den": "3"}}},
            {"family": "rotation", "label": "c", "split": "exploration", "n": "2",
             "alpha": {"d": "1", "a": {"num": "499", "den": "1000"}, "b": {"num": "0", "den": "1"}}},
        ]))
        self.assertEqual(cases[0]["alpha"], rational(1, 8))
        self.assertEqual(bn.alpha_json(cases[0]["alpha"]),
                         {"a": {"den": "8", "num": "1"}, "b": {"den": "1", "num": "0"}, "d": "1"})
        self.assertEqual(cases[1]["alpha"], SILVER)
        self.assertEqual(bn.alpha_json(cases[1]["alpha"]),
                         {"a": {"den": "1", "num": "-1"}, "b": {"den": "1", "num": "1"}, "d": "2"})
        self.assertEqual(bn.parse_request(request_text([])), [])


class DeterminismTests(unittest.TestCase):
    def test_two_processes_write_the_same_bytes(self) -> None:
        """[決定性] 同じ入力を別のプロセスで二回実行して、出力のバイトが同じ。"""
        control = {"family": "iid_control", "label": "c", "split": "exploration", "features": "rotation",
                   "alpha": bn.alpha_json(GOLDEN), "n": "5"}
        text = request_text([rotation_json(GOLDEN, 9, "a"), rotation_json(rational(3, 10), 7, "b"),
                             band_json(3, 9, 5, "omega", "d"), band_json(4, 12, 6, "prefix", "e"), control])
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "request.json"
            path.write_text(text)
            outputs = []
            for seed in ("1", "2"):
                completed = subprocess.run([sys.executable, str(SCRIPT), "run", "--request", str(path)],
                                           capture_output=True, env={**os.environ, "PYTHONHASHSEED": seed}, check=False)
                self.assertEqual(completed.returncode, 0, completed.stderr)
                outputs.append(completed.stdout)
        self.assertEqual(outputs[0], outputs[1])
        self.assertEqual(outputs[0].decode("ascii"), bn.canonical(bn.run_request(text)[0]) + "\n")


class InformationCutoffTests(unittest.TestCase):
    def test_feature_functions_take_only_the_sequence(self) -> None:
        """[情報の締切] 特徴の関数の引数は、列（と既知の α）だけ。x_n、Φ、a を渡す引数は無い。"""
        expected = {
            bn.rotation_features: ["seq", "alpha"],
            bn.rotation_feature_keys: ["seq", "alpha"],
            bn.band_features: ["seq"],
            bn.band_feature_keys: ["seq"],
            bn.baseline_keys: ["seq"],
            bn.swing: ["seq"],
            bn.fair_half_window_starts: ["seq"],
        }
        for function, names in expected.items():
            with self.subTest(function=function.__name__):
                self.assertEqual(list(inspect.signature(function).parameters), names)

    def test_features_do_not_change_with_the_next_coin(self) -> None:
        """[情報の締切] x_n だけが違う二つの原子で、特徴に渡る列も、特徴の値も同じ。"""
        n = 5  # iid-band:n=6 は封印の後に選ぶ候補なので、test では使わない
        for feature_keys in (bn.band_feature_keys, lambda seq: bn.rotation_feature_keys(seq, GOLDEN)):
            seen: dict = {}

            def recording(seq: str, feature_keys=feature_keys) -> dict:
                self.assertEqual(len(seq), n)
                return feature_keys(seq)

            for seq, following in bn.iid_atoms(n):
                seen.setdefault(seq, []).append((following, recording(seq)))
            self.assertEqual(len(seen), 2 ** n)
            for seq, pair in seen.items():
                self.assertEqual([following for following, _ in pair], [0, 1])
                self.assertEqual(pair[0][1], pair[1][1])
            buckets, atoms = bn.bucket_atoms(bn.iid_atoms(n), recording)
            self.assertEqual(atoms, 2 ** (n + 1))

    def test_rotation_state_table_uses_only_the_history(self) -> None:
        """[情報の締切] 状態の表の特徴は、列と α から計算し直した値と同じ（Φ と x_n に依らない）。"""
        result, _ = bn.rotation_result(rotation_case(SILVER, 9))
        for row in result["state"]["table"]:
            features = bn.rotation_features(row["history"], SILVER)
            self.assertEqual((row["B"], row["H"]), (str(features["B"]), str(features["H"])))
            self.assertEqual((row["u"], row["v"]), (features["u"].to_json(), features["v"].to_json()))


class LemmaTests(unittest.TestCase):
    def test_lemma_agrees_with_brute_force_future_laws(self) -> None:
        """[R4 の補題] 小さい条件で、h=2,4,…,128 の全部について、補題の判定と、未来の分布の全列挙の判定が一致。"""
        compared = separated = 0
        for alpha in SMALL_ALPHAS:
            for n in range(1, 13):
                for h in (2, 4, 8, 16, 32, 64, 128):
                    with self.subTest(alpha=alpha, n=n, h=h):
                        lemma = lemma_separates(alpha, n, h)
                        self.assertEqual(lemma, laws_separate(alpha, n, h))
                        compared += 1
                        separated += lemma
        self.assertEqual(compared, len(SMALL_ALPHAS) * 12 * 7)
        self.assertTrue(0 < separated < compared)  # 両方の判定が現れている

    def test_reported_horizon_is_the_minimal_separating_power_of_two(self) -> None:
        """[R4 の補題] 出力の horizon では未来の分布が全ての組で違い、その半分では同じ分布の組がある。"""
        for alpha in (GOLDEN, SILVER, rational(2, 7), rational(1, 12)):
            for n in (3, 8, 13):
                with self.subTest(alpha=alpha, n=n):
                    horizon = bn.separation_horizon(alpha, n)
                    self.assertTrue(laws_separate(alpha, n, horizon))
                    if horizon >= 4:
                        self.assertFalse(laws_separate(alpha, n, horizon // 2))


class ProcedureTests(unittest.TestCase):
    def test_flipping_agrees_with_midpoints(self) -> None:
        """[進め方の照合] 区切りを昇順に進んで反転させる進め方と、全ての区間の中点からの定義どおりの計算。"""
        for alpha in SMALL_ALPHAS:
            for s in (1, 2, 3, 4):
                gamma = alpha * s  # 選んだ部分列の回転数 sα（1/2 以上や整数になる場合を含む）
                for total in (1, 2, 3, 5, 8, 13):
                    with self.subTest(gamma=gamma, total=total):
                        self.assertEqual(bn.rotation_intervals(gamma, total), intervals_by_definition(gamma, total))

    def test_first_entry_time_agrees_with_definition(self) -> None:
        """[進め方の照合] 開区間に初めて入る時刻から求めた horizon と、h ごとの定義どおりの判定。"""
        for alpha in SMALL_ALPHAS:
            for n in range(1, 26):
                with self.subTest(alpha=alpha, n=n):
                    self.assertEqual(bn.separation_horizon(alpha, n), horizon_by_definition(alpha, n))
        self.assertEqual(bn.state_boundaries(GOLDEN, 7), breakpoints(GOLDEN, range(7)))

    def test_threshold_insertion_agrees_with_resorting_and_enumeration(self) -> None:
        """[進め方の照合] 閾値を一つずつ挿入する R_H(k) と、k ごとに並べ直す計算、定義からの全列挙の値。"""
        for alpha in SMALL_ALPHAS:
            beta = alpha * 2
            inserted = bn.full_history_risks(beta, 40)
            self.assertEqual(inserted, risks_by_resorting(beta, 40))
            for k in (1, 2, 3, 6, 11):
                with self.subTest(alpha=alpha, k=k):
                    result, _ = bn.rotation_result(rotation_case(alpha, k))
                    self.assertEqual(result["predictors"]["full_history"]["brier"], inserted[k - 1].to_json())

    def test_pruned_search_agrees_with_all_tuples(self) -> None:
        """[進め方の照合] 枝を刈る深さ優先の数え上げと、全ての組 (a,s) の列挙。"""
        for K in range(1, 5):
            for T in range(1, 9):
                with self.subTest(K=K, T=T):
                    per_sequence, size = bn.band_omega_counts(K, T)
                    expected, expected_size = omega_by_definition(K, T)
                    self.assertEqual((per_sequence, size), (expected, expected_size))
                    self.assertEqual(size, sum(bn.walk_counts(K, T)[T]))
                    within = sum(1 for bits in range(1 << T) if bn.swing(bn.bits_to_sequence(bits, T)) <= K)
                    self.assertEqual(bn.count_sequences_within_range(K, T), within)
                    self.assertEqual(len(per_sequence), within)


class NegativeControlTests(unittest.TestCase):
    def control(self, features: str, n: int, alpha: Q = None) -> dict:
        case = {"family": "iid_control", "label": "c", "split": "exploration", "features": features, "n": n}
        if alpha is not None:
            case["alpha"] = alpha
        return bn.iid_result(case)[0]

    def test_rotation_features(self) -> None:
        """[負の対照] 回転の特徴: 原子は 2^(n+1) 個、族に入らない列も捨てず、どの区分でも次が表はちょうど半分。"""
        result = self.control("rotation", 8, GOLDEN)
        self.assertEqual((result["atoms"], result["invalid_prefixes"]), ("512", "240"))
        self.assertEqual(result["checks"], {"all_prefixes_kept": True, "every_bucket_exactly_half": True, "every_risk_is_quarter": True})
        self.assertEqual(sorted(result["predictors"]),
                         ["BC", "BV", "BVC", "count", "count_face", "face", "full_history", "markov_1", "markov_2",
                          "markov_3", "markov_5", "markov_8", "run"])
        self.assertEqual({name: result["predictors"][name]["classes"] for name in ("BC", "BV", "BVC", "full_history")},
                         {"BC": "18", "BV": "40", "BVC": "56", "full_history": "256"})
        for entry in result["predictors"].values():
            self.assertEqual((entry["all_half"], entry["brier"]), (True, {"den": "4", "num": "1"}))
        self.assertEqual(result["alpha"], bn.alpha_json(GOLDEN))

    def test_invalid_bucket_keeps_its_atoms(self) -> None:
        """[負の対照] invalid の区分にも原子が入っていて、そこでも次が表はちょうど半分。"""
        buckets, atoms = bn.bucket_atoms(bn.iid_atoms(8), lambda seq: bn.rotation_feature_keys(seq, GOLDEN))
        self.assertEqual(atoms, 512)
        invalid = {key: cell for key, cell in buckets["BC"].items() if key[1] == ("invalid",)}
        self.assertEqual(sorted(invalid), [(0, ("invalid",)), (1, ("invalid",))])
        self.assertEqual(sum(cell[0] for cell in invalid.values()), 480)
        for cell in invalid.values():
            self.assertEqual(2 * cell[1], cell[0])
        self.assertEqual(sum(cell[0] for cell in buckets["BC"].values()), 512)

    def test_band_features(self) -> None:
        """[負の対照] 帯の特徴: (u,v) は切り詰めない。alpha は無く、invalid_prefixes は0。"""
        for n in (1, 4, 8):
            with self.subTest(n=n):
                result = self.control("band", n)
                self.assertEqual((result["atoms"], result["invalid_prefixes"]), (str(2 ** (n + 1)), "0"))
                self.assertNotIn("alpha", result)
                self.assertTrue(all(result["checks"].values()))
                swings = {bn.band_features(seq) for seq, _ in bn.iid_atoms(n)}
                self.assertEqual(result["predictors"]["uv"]["classes"], str(len(swings)))
                self.assertEqual(max(u + v for u, v in swings), n)  # 帯の幅 K で切り詰めていない
                self.assertNotIn("none", result["predictors"])

    def test_leak_is_detected(self) -> None:
        """[負の対照] 特徴に x_n を混ぜた版を作ると、every_bucket_exactly_half が false になる。"""
        n = 5  # iid-band:n=6 は封印の後に選ぶ候補なので、test では使わない
        for feature_keys in (bn.band_feature_keys, lambda seq: bn.rotation_feature_keys(seq, GOLDEN)):
            clean, atoms = bn.bucket_atoms(bn.iid_atoms(n), feature_keys)
            self.assertTrue(all(bn.iid_summary(clean, atoms, n)[1].values()))
            leaky_atoms = ((seq + str(following), following) for seq, following in bn.iid_atoms(n))
            leaky, atoms = bn.bucket_atoms(leaky_atoms, feature_keys)
            predictors, checks = bn.iid_summary(leaky, atoms, n)
            self.assertIs(checks["all_prefixes_kept"], True)
            self.assertIs(checks["every_bucket_exactly_half"], False)
            self.assertIs(checks["every_risk_is_quarter"], False)
            self.assertIs(predictors["face"]["all_half"], False)


class ChecksAreNotVacuousTests(unittest.TestCase):
    def test_closed_forms_with_another_alpha_fail(self) -> None:
        """[check が形だけでないこと] 閉じた式に別の α を渡すと、照合の check が false になる。"""
        # 有理数は n を二つの α の周期より短くとる（周期以上では、どの有理数でも R_H=0 で一致するため）。
        for alpha, other, n in ((GOLDEN, Q(7, -3, 2, 5), 13), (rational(3, 10), rational(2, 7), 4), (SILVER, Q(-1, 1, 4, 2), 8)):
            with self.subTest(alpha=alpha):
                right, _ = bn.rotation_result(rotation_case(alpha, n))
                wrong, _ = bn.rotation_result(rotation_case(alpha, n), closed_form_alpha=other)
                for name in ("flip_formula_matches", "full_history_risk_closed_form", "face_risk_closed_form"):
                    self.assertIs(right["checks"][name], True)
                    self.assertIs(wrong["checks"][name], False)
                self.assertTrue(bn.has_false_check([wrong]))
                self.assertFalse(bn.has_false_check([right]))
                for key in ("state", "predictors", "enumeration", "derived"):
                    self.assertEqual(right[key], wrong[key])  # 方法Eの値は、閉じた式の α に依らない


class OrderTests(unittest.TestCase):
    def test_cycle_ones_are_sorted_as_integers(self) -> None:
        """[並び] α=3/19 の cycle_ones は ["9","10"]（整数として昇順）。"""
        rows, cycle, certificate = bn.selection_rows(rational(3, 19))
        self.assertEqual([row["cycle_ones"] for row in rows], [["9", "10"]] * 4)
        self.assertEqual([row["cycle_length"] for row in rows], ["19"] * 4)
        self.assertEqual((cycle, certificate), (True, bn.NA))
        rows, cycle, _ = bn.selection_rows(rational(1, 4))
        self.assertEqual([(row["cycle_length"], row["cycle_ones"]) for row in rows],
                         [("4", ["2"]), ("2", ["1"]), ("4", ["2"]), ("1", ["0", "1"])])

    def test_table_rows_are_sorted_by_key_bytes(self) -> None:
        """[並び] 予測の表は key のバイトの昇順（c=10 は c=2 より前）。状態の表は整数として昇順。"""
        result, _ = bn.band_result(band_case(12, 30, 12, "prefix"))
        keys = [row["key"] for row in result["predictors"]["count"]["table"]]
        self.assertEqual(keys[:6], ["c=0", "c=1", "c=10", "c=11", "c=12", "c=2"])
        self.assertEqual(keys, sorted(keys))
        states = [(int(row["u"]), int(row["v"])) for row in result["state"]["table"]]
        self.assertEqual(states, sorted(states))
        self.assertTrue(any(u >= 10 for u, _ in states))
        rotation, _ = bn.rotation_result(rotation_case(GOLDEN, 21))
        order = [(int(row["B"]), int(row["H"])) for row in rotation["state"]["table"]]
        self.assertEqual(order, sorted(order))
        self.assertTrue(any(h >= 10 for _, h in order))


class SelectHoldoutTests(unittest.TestCase):
    EXPECTED = {
        "rot-irr-small": (2, 18240), "rot-irr-medium": (2, 36100), "rot-irr-large": (2, 90820), "rot-cyc": (3, 94),
        "rot-rat-even": (3, 22242), "rot-rat-odd": (2, 26583), "band-omega": (2, 77), "band-prefix": (3, 541),
        "band-K1-odd": (1, 29), "band-K1-even": (1, 23), "band-wide": (2, 453), "iid-rot": (1, 2660), "iid-band": (1, 4),
    }

    @classmethod
    def setUpClass(cls) -> None:
        cls.strata = bn.holdout_strata()

    def test_candidate_counts(self) -> None:
        """[select-holdout] 層の順、層ごとの件数（合わせて25）、候補の数（rot-rat-even は63件を除いた22242）。"""
        self.assertEqual([name for name, _, _ in self.strata], list(self.EXPECTED))
        self.assertEqual({name: (number, len(candidates)) for name, number, candidates in self.strata}, self.EXPECTED)
        self.assertEqual(sum(number for _, number, _ in self.strata), 25)
        labels = [case["label"] for _, _, candidates in self.strata for case in candidates]
        self.assertEqual(len(labels), len(set(labels)))

    def test_excluded_conditions(self) -> None:
        """[select-holdout] 除く条件が候補に無い。候補は、登録した条件と値でも重ならない。"""
        candidates = {name: cases for name, _, cases in self.strata}
        even = {case["label"] for case in candidates["rot-rat-even"]}
        removed = [f"rot-rat:p=1:q={q}:n={q}" for q in range(52, 301, 4)]
        self.assertEqual(len(removed), 63)
        self.assertFalse(even & set(removed))
        self.assertIn("rot-rat:p=1:q=64:n=16", even)
        self.assertIn("rot-rat:p=1:q=50:n=50", even)
        cyclic = {case["label"] for case in candidates["rot-cyc"]}
        self.assertFalse(cyclic & {f"rot-cyc:k={k}" for k in (104, 115, 119, 139, 161, 164)})
        for name in ("rot-irr-small", "rot-irr-medium", "rot-irr-large", "iid-rot"):
            for case in candidates[name]:
                self.assertNotIn(case["alpha"]["d"], ("14",))
                self.assertNotIn(case["n"], ("64", "160", "400"))
        for name in ("band-omega", "band-prefix", "band-K1-odd", "band-K1-even", "band-wide"):
            for case in candidates[name]:
                K, T, n = int(case["K"]), int(case["T"]), int(case["n"])
                self.assertNotIn((K, n), bn._BAND_EXCLUDED_KN)
                self.assertNotIn((K, T, n), bn._BAND_EXCLUDED_KTN)
        self.assertEqual(len(bn._BAND_EXCLUDED_KTN), 18)

        def value(case: dict) -> tuple:
            if case["family"] == "band":
                return ("band", case["K"], case["T"], case["n"])
            return (case["family"], json.dumps(case.get("alpha"), sort_keys=True), case["n"])

        registered = {value(case) for case in json.loads(REGISTERED.read_text())["cases"]}
        self.assertEqual(len(registered), 84)
        for cases in candidates.values():
            for case in cases:
                self.assertNotIn(value(case), registered)

    def test_selection_is_deterministic_and_is_a_valid_request(self) -> None:
        """[select-holdout] 固定した種で二回実行してバイトが同じ。出力はそのまま run の入力になる（計算はしない）。"""
        outputs = []
        for seed in ("0" * 64, "f" * 64, hashlib.sha256(b"band-nuts-theorem test seed").hexdigest()):
            with self.subTest(seed=seed):
                code, first, _ = run_main(["select-holdout", "--seed", seed])
                self.assertEqual(code, 0)
                outputs.append(first)
                document = json.loads(first)
                self.assertEqual(first, bn.canonical(document) + "\n")
                self.assertEqual(sorted(document), ["cases", "schemaVersion"])
                cases = document["cases"]
                self.assertEqual(len(cases), 25)
                self.assertTrue(all(case["split"] == "holdout" for case in cases))
                self.assertEqual(len(bn.parse_request(first)), 25)
                position = 0
                for name, number, candidates in self.strata:
                    chosen = cases[position:position + number]
                    position += number
                    ranked = sorted(candidates, key=lambda case: hashlib.sha256(f"{seed}:{case['label']}".encode("ascii")).hexdigest())
                    self.assertEqual(chosen, ranked[:number])
        self.assertEqual(run_main(["select-holdout", "--seed", "0" * 64])[1], outputs[0])
        self.assertEqual(len(set(outputs)), 3)
        # 提案Bの6節の値（63件を除く前の規則で、別々に書いた二つの計算が一致した値）。
        # 種が 0 を64個のときは、除いた63件が選ばれないので、変更の後も同じ25件になる。
        zero_seed = json.loads(outputs[0])
        self.assertEqual(hashlib.sha256(bn.canonical(zero_seed).encode("ascii")).hexdigest(),
                         "8855dddd2fb3d0efd590aacb2ca59f609ae6b560f12cc70b9ad38ae721ba5f00")
        self.assertEqual((zero_seed["cases"][0]["label"], zero_seed["cases"][-1]["label"]), ("rot-irr:d=177:c=5:n=54", "iid-band:n=7"))

    def test_alpha_of_candidates_is_canonical(self) -> None:
        """[select-holdout] 候補の alpha は既約の形（rot-irr は a=-⌊√d⌋/c、b=1/c）。"""
        by_label = {case["label"]: case for _, _, candidates in self.strata for case in candidates}
        self.assertEqual(by_label["rot-irr:d=10:c=2:n=16"]["alpha"],
                         {"a": {"den": "2", "num": "-3"}, "b": {"den": "2", "num": "1"}, "d": "10"})
        self.assertEqual(by_label["rot-irr:d=17:c=2:n=399"]["alpha"],
                         {"a": {"den": "1", "num": "-2"}, "b": {"den": "2", "num": "1"}, "d": "17"})
        self.assertNotIn("rot-irr:d=17:c=4:n=399", by_label)  # 400d < (c+20⌊√d⌋)^2
        self.assertEqual(by_label["rot-cyc:k=100"], {"family": "rotation", "label": "rot-cyc:k=100", "split": "holdout", "n": "400",
                                                     "alpha": {"a": {"den": "400", "num": "1"}, "b": {"den": "1", "num": "0"}, "d": "1"}})
        self.assertEqual(by_label["rot-rat:p=3:q=50:n=12"]["alpha"],
                         {"a": {"den": "50", "num": "3"}, "b": {"den": "1", "num": "0"}, "d": "1"})
        self.assertEqual(by_label["band:K=1:T=25:n=19:omega"],
                         {"family": "band", "label": "band:K=1:T=25:n=19:omega", "split": "holdout", "K": "1", "T": "25", "n": "19", "method": "omega"})
        self.assertEqual(by_label["iid-band:n=13"], {"family": "iid_control", "label": "iid-band:n=13", "split": "holdout", "features": "band", "n": "13"})
        self.assertEqual(by_label["iid-rot:d=199:c=2:n=12"]["features"], "rotation")
        self.assertNotIn("rot-irr:d=10:c=5:n=16", by_label)  # α<1/20 になる組は候補に入れない


class CommandTests(unittest.TestCase):
    def setUp(self) -> None:
        self._directory = tempfile.TemporaryDirectory()
        self.addCleanup(self._directory.cleanup)
        self.directory = Path(self._directory.name)
        self.request = self.directory / "request.json"
        self.request.write_text(request_text([rotation_json(rational(1, 8), 8, "a"), rotation_json(SILVER, 6, "b"),
                                              band_json(2, 6, 3, "omega", "c"),
                                              {"family": "iid_control", "label": "d", "split": "validation", "features": "band", "n": "3"}]))

    def test_exit_code_zero(self) -> None:
        """[コマンド] 全ての check が true か not_applicable なら、終了コードは0。"""
        code, out, err = run_main(["run", "--request", str(self.request)])
        self.assertEqual((code, err), (0, ""))
        document = json.loads(out)
        self.assertEqual([result["label"] for result in document["results"]], ["a", "b", "c", "d"])
        self.assertEqual([len(result["checks"]) for result in document["results"]], [24, 24, 13, 3])
        self.assertEqual(sorted(document["results"][0]["checks"]), sorted(bn.ROTATION_CHECKS))
        self.assertEqual(sorted(document["results"][2]["checks"]), sorted(bn.BAND_CHECKS))

    def test_exit_code_one_writes_the_whole_output(self) -> None:
        """[コマンド] false の check があれば終了コードは1で、出力は全部書く。"""
        original = bn.rotation_closed_forms
        with mock.patch.object(bn, "rotation_closed_forms", lambda alpha, n: original(alpha * 3 / 4, n)):
            code, out, _ = run_main(["run", "--request", str(self.request)])
            artifact = self.directory / "bad.json"
            code_write, _, _ = run_main(["write-artifact", "--request", str(self.request), "--output", str(artifact)])
        self.assertEqual((code, code_write), (1, 1))
        document = json.loads(out)
        self.assertEqual(len(document["results"]), 4)
        self.assertIs(document["results"][0]["checks"]["face_risk_closed_form"], False)
        self.assertEqual(document["results_sha256"], bn.digest(document["results"]))
        self.assertTrue(artifact.exists())
        self.assertEqual(run_main(["check-artifact", "--request", str(self.request), "--path", str(artifact)])[0], 1)

    def test_write_and_check_artifact(self) -> None:
        """[コマンド] write-artifact は run の出力に meta を足して書き、check-artifact は計算し直して照合する。"""
        artifact = self.directory / "artifact.json"
        code, out, _ = run_main(["write-artifact", "--request", str(self.request), "--output", str(artifact)])
        self.assertEqual(code, 0)
        data = artifact.read_bytes()
        self.assertTrue(data.isascii() and data.endswith(b"}\n"))
        stored = json.loads(data)
        self.assertEqual(data.decode("ascii"), bn.canonical(stored) + "\n")
        self.assertEqual(sorted(stored), ["meta", "results", "results_sha256", "schemaVersion"])
        run_document = json.loads(run_main(["run", "--request", str(self.request)])[1])
        self.assertEqual({key: stored[key] for key in run_document}, run_document)
        self.assertEqual(json.loads(out)["results_sha256"], run_document["results_sha256"])
        meta = stored["meta"]
        for key in ("configuration", "method", "not_shown", "next_verification", "display", "reproduce"):
            self.assertIn(key, meta)
        self.assertEqual(sorted(meta["display"]["cases"]), ["a", "b", "c", "d"])
        self.assertEqual(meta["display"]["cases"]["a"]["brier"]["face"], "0.1875000000")
        self.assertEqual(meta["display"]["cases"]["a"]["log_bits"]["full_history"], "0.000000")
        self.assertEqual(meta["display"]["cases"]["d"]["brier"]["face"], "0.2500000000")
        self.assertEqual(meta["configuration"]["request_sha256"], hashlib.sha256(self.request.read_bytes()).hexdigest())

        code, out, _ = run_main(["check-artifact", "--request", str(self.request), "--path", str(artifact)])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out), {"false_checks": False, "results_match": True, "results_sha256": stored["results_sha256"],
                                           "results_sha256_matches": True, "stored_digest_is_consistent": True})

        tampered = json.loads(data)
        tampered["results"][0]["predictors"]["face"]["brier"]["a"]["num"] = "4"
        artifact.write_text(bn.canonical(tampered) + "\n")
        self.assertEqual(run_main(["check-artifact", "--request", str(self.request), "--path", str(artifact)])[0], 1)
        tampered = json.loads(data)
        tampered["results_sha256"] = "0" * 64
        artifact.write_text(bn.canonical(tampered) + "\n")
        self.assertEqual(run_main(["check-artifact", "--request", str(self.request), "--path", str(artifact)])[0], 1)
        other = self.directory / "other.json"
        other.write_text(request_text([rotation_json(rational(1, 8), 8, "a")]))
        artifact.write_bytes(data)
        self.assertEqual(run_main(["check-artifact", "--request", str(other), "--path", str(artifact)])[0], 1)
        artifact.write_text("{")
        self.assertEqual(run_main(["check-artifact", "--request", str(self.request), "--path", str(artifact)])[0], 2)
        self.assertEqual(run_main(["check-artifact", "--request", str(self.request), "--path", str(self.directory / "none.json")])[0], 2)

    def test_script_runs_as_a_program(self) -> None:
        """[コマンド] スクリプトとして実行したときの終了コード（0 と 2）と、標準出力。"""
        completed = subprocess.run([sys.executable, str(SCRIPT), "run", "--request", str(self.request)], capture_output=True, check=False)
        self.assertEqual(completed.returncode, 0)
        self.assertEqual(completed.stdout.decode("ascii"), run_main(["run", "--request", str(self.request)])[1])
        self.request.write_text("{}")
        completed = subprocess.run([sys.executable, str(SCRIPT), "run", "--request", str(self.request)], capture_output=True, check=False)
        self.assertEqual((completed.returncode, completed.stdout), (2, b""))
        self.assertEqual(completed.stderr.count(b"\n"), 1)


if __name__ == "__main__":
    unittest.main()
