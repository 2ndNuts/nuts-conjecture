"""公平切断形ナッツ定理の実装A（experiments/fair_cut_nuts_theorem.py）のtest。

群の名前は、採用案の「test」（提案Aの9.1節と提案Bの9.1節を合わせたもの）に従い、各testの説明の先頭に
[群の名前] として書く。実装B（Node）の成果物は読まない。照合の相手は、Design Contract の式、採用案の照合点、
このファイルの中に書いた「定義どおりの計算」と「素朴な再計算」である。

使う条件は、登録した探索の31件、採用案の照合点、設計の15節と二つの提案が期待値に挙げた条件、
登録にも候補にも封印の前の照合にも無い小さい条件だけである。validation の条件、封印の後に選ぶ候補、
封印の前の照合の条件と、それらの回転数は、このファイルでは一件も計算しない
（負の対照は n=4,8,10,12 だけを使う。封印の前の照合にある n=2,6,14 は使わない）。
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
from bisect import bisect_right
from fractions import Fraction
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
EXPERIMENTS = ROOT / "experiments"
if str(EXPERIMENTS) not in sys.path:
    sys.path.insert(0, str(EXPERIMENTS))

import fair_cut_nuts_theorem as fc

Q = fc.Q
SCRIPT = EXPERIMENTS / "fair_cut_nuts_theorem.py"
TASK = ROOT / "tasks" / "fair-cut-nuts-theorem-20261125"
REGISTERED = TASK / "checks" / "registered-request.json"
PROPOSAL_A = TASK / "proposals" / "proposal-a.md"

GOLDEN = Q(3, -1, 2, 5)  # (3-√5)/2
SILVER = Q(-1, 1, 1, 2)  # √2-1
SILVER4 = Q(-1, 1, 4, 2)  # (√2-1)/4


def rational(p: int, q: int) -> Q:
    return Q(p, 0, q, 1)


def surd(a: Fraction, b: Fraction, d: int) -> Q:
    """a + b√d。"""
    common = a.denominator * b.denominator
    return Q(a.numerator * b.denominator, b.numerator * a.denominator, common, d)


def F(num: int, den: int = 1) -> Fraction:
    return Fraction(num, den)


def exact(a: Fraction, b: Fraction = Fraction(0)) -> dict:
    """出力の中の厳密な数 {"a":分数,"b":分数} の形。"""
    return {"a": fc.fraction_json(Fraction(a)), "b": fc.fraction_json(Fraction(b))}


def case(alpha: Q, n: int, label: str = "t") -> dict:
    return {"family": "rotation", "label": label, "split": "exploration", "alpha": alpha, "n": n}


def result_of(alpha: Q, n: int, **hooks) -> dict:
    return fc.rotation_result(case(alpha, n), **hooks)[0]


def rotation_json(alpha: Q, n: int, label: str = "t") -> dict:
    return {"family": "rotation", "label": label, "split": "exploration", "alpha": fc.alpha_json(alpha), "n": str(n)}


def iid_json(n: int, label: str = "i") -> dict:
    return {"family": "iid_control", "label": label, "split": "exploration", "n": str(n)}


def request_text(cases: list) -> str:
    return json.dumps({"cases": cases, "schemaVersion": "1"})


def run_main(argv: list) -> tuple:
    """コマンドを同じプロセスで呼び、(終了コード, 標準出力, 標準エラー) を返す。"""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = fc.main(argv)
    return code, out.getvalue(), err.getvalue()


def run_request_file(document, command: str = "run", extra: tuple = ()) -> tuple:
    """入力の文書（辞書か、そのままの文字列）を一時ファイルに書いて、コマンドを呼ぶ。"""
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "request.json"
        path.write_text(document if isinstance(document, str) else json.dumps(document), encoding="utf-8")
        return run_main([command, "--request", str(path), *extra])


def exploration_cases() -> list:
    """登録した入力のうち、split が exploration の31件だけ（validation は読み飛ばし、計算しない）。"""
    document = json.loads(REGISTERED.read_text(encoding="utf-8"))
    return [entry for entry in document["cases"] if entry["split"] == "exploration"]


MATCH_CASES = [
    rotation_json(rational(1, 4), 4, "rot-cyc:k=1"),
    rotation_json(rational(1, 6), 4, "rot-rat:p=1:q=6:n=4"),
    rotation_json(GOLDEN, 2, "rot-alg:d=5:a=3/2:b=-1/2:n=2"),
    iid_json(4, "iid-fc:n=4"),
]
MATCH_SHA256 = [
    "d7bf683302a542ac9b6dd0186231cf431f6f10153af579324e08d299ec1a15e4",
    "e8ef9e28c52d543de0ea6461bcfdaced6fded807f9b56124939cdf485aebecc5",
    "ac2d1f66f512892894a27a2f9d0eb8d86aa18796631f3d44eea92b2597c3a95b",
    "f420ab68043f3131740f19c923a083a5edcf53dea1f6c61053a8ddb88b98ab43",
]
MATCH_BYTES = [8826, 11086, 9058, 1316]
MATCH_RESULTS_SHA256 = "df7867ac6376b7f0a3ba6c8e9ebaa1bbc9d272158790345d0b4b2d30fa3d54e5"
MATCH_STDOUT_SHA256 = "9b2d269a2b31b0123e445172cd81ee1e52bbdb2d64ad3abbaccb01e209fcff8a"
EXPLORATION_RESULTS_SHA256 = "e3ff8c3ded032f52b2fa15068e8780998866bd43924a282b9d2ad59715358bf4"
EXPLORATION_SHA256 = {
    "rot-alg:d=5:a=3/2:b=-1/2:n=2": "ac2d1f66f512892894a27a2f9d0eb8d86aa18796631f3d44eea92b2597c3a95b",
    "rot-alg:d=5:a=3/2:b=-1/2:n=8": "6e002b2b6539f09860f8d4b0e9fc0c0347010166cbcbe55a844771f55ec43208",
    "rot-alg:d=5:a=3/2:b=-1/2:n=10": "e44868ac844528c61193d5129c6da6db0cc5484c989906fc08df4161995bbd35",
    "rot-alg:d=5:a=3/2:b=-1/2:n=16": "337a21b7216d4005124caf47cbbf3d1d79279c21981746ae9c093d992b07438f",
    "rot-alg:d=5:a=3/2:b=-1/2:n=24": "de0fb8f54317c150ff40451ba2f211e3dce9a8c04ef471e7fe910e3b13d47c5a",
    "rot-alg:d=5:a=3/2:b=-1/2:n=64": "8d72e27ab56e2db4e382d0d9a7af9f654df1c0dc13d7e778c161a382b9c3472c",
    "rot-alg:d=2:a=-1:b=1:n=34": "c6d7a188eee365079a45230f39852a7fdfaa8fc45abd57165561c27df71f9911",
    "rot-alg:d=2:a=-1:b=1:n=40": "f6024d53e8100ebe82e77a546f07a0973eb887a98738c4e49d4913c8d55df972",
    "rot-alg:d=2:a=-1:b=1:n=58": "7b79c8a4c263a32c084d1933edfbeebcd63901bc4ef0a4f7ba5685d3989b8499",
    "rot-irr:d=2:c=4:n=18": "8c1bdcada35a163937f27920d50f2cc70f697ce40019eb0b08c668f66028d045",
    "rot-irr:d=2:c=4:n=30": "a6297e79a4d9d010292bc8bfb613c7614078b7324bb54fe9b12278c93406c29c",
    "rot-rat:p=144:q=377:n=8": "926118e05fd52b4836d95f3167def926cee4ca648aa61c4588b591b1d2063b33",
    "rot-rat:p=144:q=377:n=10": "42333bac5bcfaeafa5b48315c34856dce37f7a95ae5e9b3a206f1e43c4252edc",
    "rot-rat:p=144:q=377:n=16": "80b83261b92ce3b83d9666a468657f2b329c628ead72739289582e56c5fa715f",
    "rot-rat:p=144:q=377:n=24": "f11673e1934d374a39e4f366035527602c728656be326791205921caa55849b9",
    "rot-rat:p=144:q=377:n=64": "7cc86cc9a23aba5635fe0ef9377e04b82c6640326e0c42215599cc14cf872db7",
    "rot-cyc:k=1": "d7bf683302a542ac9b6dd0186231cf431f6f10153af579324e08d299ec1a15e4",
    "rot-cyc:k=2": "ca2cf97ac2f5c65c6086a5112e6596bed0dfef77a6567ae7d23e3718f8e8ff77",
    "rot-cyc:k=3": "6fdd070a1ef04d2c8ef34b924761e6f9aec0a2e2eb58fa0166dfcd3c12ede63f",
    "rot-cyc:k=4": "cdcfcc4d58b37bc61f04fc0285f55698ba846f48e3c8b2e120a13b1960797621",
    "rot-cyc:k=5": "588c2401ad159de9c7ad424539cbb769c808efb52740442a1a76bea6599822a2",
    "rot-cyc:k=6": "55900886ef98494d62e558d8558f68e49c154e216054ca8be22a1622d13e2d41",
    "rot-rat:p=1:q=3:n=6": "017d4e86fb25906716b9c355eb7807e8a6dec72ec8ca711397012ca3144af445",
    "rot-rat:p=1:q=4:n=8": "b12c57ccf6e0382b7f59b887081fc4e13375e335f9a0790085fe63b48463a466",
    "rot-rat:p=1:q=8:n=16": "0b2f2a33558548e6a85c6d123fef5542323595eb6364e7c4803174c643765088",
    "rot-rat:p=3:q=8:n=6": "d11063f7170fb246e2afe7e25f4b7cfc8bd82286d62cdda4df43bc32dcfe9e0a",
    "rot-rat:p=3:q=10:n=10": "07f8a5f0285d8f6898564819fda3467778b507cfa9e1e6734e60bdde35d8daff",
    "rot-rat:p=1:q=6:n=4": "e8ef9e28c52d543de0ea6461bcfdaced6fded807f9b56124939cdf485aebecc5",
    "rot-rat:p=311:q=1009:n=6": "3f057c18b387dd18e101e57672736c7c18f0d67ab9852ef6718fda4c6397941a",
    "iid-fc:n=8": "f72b15ad0beec78238562b3bec9400d462cd3f3925afd4ba64736ba643a3f7fd",
    "iid-fc:n=12": "d07d08c4275b1d7d0e6b37e8ffd863039bc929e87a8fa22167eef9595c352002",
}
SELECT_STDOUT_SHA256 = {
    "0" * 64: "0ea8e5085062914015b8368bc43811b65c256e0f5769d073655f902c2eb1722e",
    "f" * 64: "33cd96ee9b0676a466dfa32d7e9403e8c019fb4d3a8eccac51474f63b5dffed0",
}
STRATA_SIZES = {
    "fc-irr-first-false": 301,
    "fc-irr-first-true": 484,
    "fc-irr-small": 10994,
    "fc-irr-medium": 18239,
    "fc-irr-large": 45599,
    "fc-cyc": 91,
    "fc-rat-const": 20309,
    "fc-rat-full": 28425,
    "fc-rat-short": 24392,
    "iid-fc": 2,
}

# 登録にも候補にも封印の前の照合にも無い、小さい有理数の回転数（分母13以下。1/5 は照合の条件なので除く）
SMALL_RATIONALS = [
    (p, q) for q in range(3, 14) for p in range(1, q) if math.gcd(p, q) == 1 and 2 * p < q and (p, q) != (1, 5)
]


# ---------------------------------------------------------------------------
# このファイルの中の「定義どおりの計算」と「素朴な再計算」（実装の部品を使わない）
# ---------------------------------------------------------------------------


def naive_features(xs: tuple) -> dict:
    """列から、定義どおりに特徴を数える（窓ごとに足す）。"""
    n = len(xs)
    h = n // 2
    total = sum(xs)
    d = [2 * sum(xs[s:s + h]) - total for s in range(h)]
    run = 1
    while run < n and xs[n - 1 - run] == xs[n - 1]:
        run += 1
    return {
        "B": xs[-1],
        "T": total,
        "D": tuple(d),
        "Z": tuple(s for s in range(h) if abs(d[s]) <= 1),
        "sigma": tuple(0 if v == 0 else 1 if v > 0 else -1 for v in d),
        "c20": sum(xs[t] for t in range(0, n, 2)),
        "c21": sum(xs[t] for t in range(1, n, 2)),
        "run": run,
    }


def naive_keys(xs: tuple) -> dict:
    f = naive_features(xs)
    n = len(xs)
    keys = {
        "none": "",
        "face": "B=%d" % f["B"],
        "count": "c=%d" % f["T"],
        "count_face": "c=%d|B=%d" % (f["T"], f["B"]),
        "run": "B=%d|r=%d" % (f["B"], f["run"]),
        "BV": "B=%d|c20=%d|c21=%d" % (f["B"], f["c20"], f["c21"]),
        "C": ("C",) + f["D"],
        "BC": ("BC", f["B"]) + f["D"],
        "BVC": ("BVC", f["B"], f["c20"], f["c21"]) + f["D"],
        "BZ": ("BZ", f["B"], f["Z"]),
        "BS": ("BS", f["B"], min(f["Z"])),
        "BG": ("BG", f["B"]) + f["sigma"],
        "full_history": xs,
    }
    for k in (1, 2, 3, 5, 8):
        if k <= n:
            keys["markov_%d" % k] = "".join(str(v) for v in xs[n - k:])
    return keys


def naive_rational(p: int, q: int, n: int) -> dict:
    """α=p/q。Φ を、間隔 1/(2q) の格子の区画の中点 (2j+1)/(4q) に置き、整数だけで列を作る。

    返すのは {観測した列: (確率, x_n=1 の確率)}。
    """
    rows: dict = {}
    for j in range(2 * q):
        xs = tuple(1 if ((2 * j + 1) + 4 * t * p) % (4 * q) >= 2 * q else 0 for t in range(n + 1))
        weight, up = rows.get(xs[:n], (Fraction(0), Fraction(0)))
        rows[xs[:n]] = (weight + Fraction(1, 2 * q), up + Fraction(xs[n], 2 * q))
    return rows


def naive_tables(rows: dict) -> dict:
    tables: dict = {}
    for xs, (weight, up) in rows.items():
        for name, key in naive_keys(xs).items():
            cell = tables.setdefault(name, {}).setdefault(key, [Fraction(0), Fraction(0)])
            cell[0] += weight
            cell[1] += up
    return tables


def naive_brier(table: dict) -> Fraction:
    return sum((up * (weight - up) / weight for weight, up in table.values()), Fraction(0))


def naive_gap(p: int, q: int, h: int) -> dict:
    """α=p/q の P_h のすき間を、1/(2q) を単位にした整数で数える。"""
    unit = 2 * q
    points = sorted({(-2 * t * p) % unit for t in range(h)} | {(q - 2 * t * p) % unit for t in range(h)})
    turn = (2 * h * p) % unit
    eta = min(turn, unit - turn)
    gaps = [b - a for a, b in zip(points, points[1:])] + [unit - points[-1]]
    return {
        "points": len(points),
        "max_gap": Fraction(max(gaps), unit),
        "long_gaps": sum(1 for g in gaps if g > eta),
        "zero_probability": Fraction(sum(g - eta for g in gaps if g > eta), unit),
        "condition": max(gaps) <= eta,
        "eta": Fraction(eta, unit),
    }


def definitional_pieces(alpha: Q, total: int) -> list:
    """全部の区画で、中点から定義 x_t=1{frac(Φ+tα)≥1/2} を評価する（反転で進めない）。"""
    half, one = Q(1, 0, 2, alpha.d), Q(1, 0, 1, alpha.d)
    points = sorted({(-(alpha * t)).frac() for t in range(total)} | {(half - alpha * t).frac() for t in range(total)})
    pieces = []
    for index, left in enumerate(points):
        right = points[index + 1] if index + 1 < len(points) else one
        middle = (left + right) * half
        bits = 0
        for t in range(total):
            if (middle + alpha * t).frac() >= half:
                bits |= 1 << t
        pieces.append((left, right - left, bits))
    return pieces


def separates_by_definition(alpha: Q, n: int, length: int) -> bool:
    """提案Bの M2: 内側に未来の区切りを持たない状態のどの二つも、未来の区切りが作る同じ弧に入らない。"""
    half, one = Q(1, 0, 2, alpha.d), Q(1, 0, 1, alpha.d)
    bounds = sorted({(-(alpha * t)).frac() for t in range(n)} | {(half - alpha * t).frac() for t in range(n)})
    future = sorted(
        {(-(alpha * t)).frac() for t in range(n, n + length)} | {(half - alpha * t).frac() for t in range(n, n + length)}
    )
    arcs = []
    for index, left in enumerate(bounds):
        right = bounds[index + 1] if index + 1 < len(bounds) else one
        if any(left < point < right for point in future):
            continue
        arcs.append((bisect_right(future, left) - 1) % len(future))  # 左端以下で最大の区切りから始まる弧
    return len(set(arcs)) == len(arcs)


def expected_applicability(result: dict) -> dict:
    """提案Bの4.3節の表を、出力の値だけから読む（実装の判定を使わない）。"""
    alpha = result["alpha"]
    a = Fraction(int(alpha["a"]["num"]), int(alpha["a"]["den"]))
    b = Fraction(int(alpha["b"]["num"]), int(alpha["b"]["den"]))
    d, n = int(alpha["d"]), int(result["n"])
    h = n // 2
    rational_alpha = d == 1
    turn = surd(h * a, h * b, d)
    long_gaps = int(result["gap"]["long_gaps"])
    horizon = result["minimality"]["horizon"]
    table = {name: True for name in fc.ROTATION_CHECKS}
    table["first_turn_formula"] = turn * 2 <= 1
    table["rational_full_period_dichotomy"] = rational_alpha and h >= (2 * a).denominator
    table["state_risk_equals_full_history"] = long_gaps <= 2
    table["strict_over_run_matches_theorem"] = long_gaps <= 2
    table["future_partition_separates_states"] = rational_alpha or n <= 160
    table["future_laws_brute_force_agrees"] = n <= 21 and horizon.isdigit() and int(horizon) <= 1024
    cyclic = rational_alpha and a.numerator == 1 and a.denominator % 4 == 0 and n == a.denominator
    table["cyclic_reproduction"] = cyclic
    table["cyclic_fingerprint_correspondence"] = cyclic
    return table


def assert_checks_follow_table(test: unittest.TestCase, result: dict) -> None:
    expected = expected_applicability(result)
    test.assertEqual(sorted(result["checks"]), sorted(expected))
    for name, applies in expected.items():
        test.assertEqual(result["checks"][name], True if applies else "not_applicable", (result["label"], name))


# ---------------------------------------------------------------------------
# test
# ---------------------------------------------------------------------------


class NumberTests(unittest.TestCase):
    def test_signs_floors_and_inverse(self):
        """[数] 符号、床関数、逆数（前の採用案の七つの値）。"""
        self.assertEqual(Q(1393, -985, 1, 2).sign(), -1)
        self.assertEqual(Q(3363, -2378, 1, 2).sign(), 1)
        self.assertEqual(Q(3, -1, 2, 5).floor(), 0)
        self.assertEqual(Q(0, -1, 1, 2).floor(), -2)
        self.assertEqual(Q(1, -1, 2, 5).floor(), -1)
        self.assertEqual((Q(-1, 1, 7, 2) * 10**40).floor(), 591733660532992926859555320299568683670)
        self.assertEqual(Q(3, -1, 2, 5).inverse(), Q(3, 1, 2, 5))

    def test_half_turn_on_the_far_side(self):
        """[数] ω_h>1/2 の側: α=(3-√5)/2、h=5 で η_h=-11/2+(5/2)√5。"""
        omega, eta, plus_lo, minus_lo = fc.half_turn(GOLDEN, 5)
        self.assertEqual(omega, Q(13, -5, 2, 5))
        self.assertEqual(eta, Q(-11, 5, 2, 5))
        self.assertEqual((plus_lo, minus_lo), (Q(0, 0, 1, 5), Q(1, 0, 2, 5)))
        omega, eta, plus_lo, minus_lo = fc.half_turn(rational(1, 6), 2)  # ω=1/3≤1/2 の側
        self.assertEqual((omega, eta, plus_lo, minus_lo), (rational(1, 3), rational(1, 3), rational(1, 6), rational(2, 3)))
        self.assertEqual(fc.half_turn(rational(1, 4), 4)[:2], (rational(0, 1), rational(0, 1)))  # hα が整数
        self.assertEqual(fc.half_turn(rational(1, 4), 2)[1], rational(1, 2))  # ω=1/2 は ω≤1/2 の側

    def test_large_radicand(self):
        """[数] 十桁の d: 0<√4294967297-65536<1/131072。平方因子の検査と、大きい整数の平方根。"""
        value = Q(-65536, 1, 1, 4294967297)
        self.assertTrue(value > 0)
        self.assertTrue(value < Fraction(1, 131072))
        self.assertEqual(value.floor(), 0)
        self.assertTrue(fc.squarefree(4294967297))  # 641 × 6700417
        self.assertFalse(fc.squarefree(4294967296))
        self.assertTrue(all(fc.squarefree(d) for d in (1, 2, 3, 5, 6, 7, 10, 14, 30)))
        self.assertFalse(any(fc.squarefree(d) for d in (4, 8, 9, 12, 18, 50, 98)))

    def test_fractional_part_and_reciprocal_of_beta(self):
        """[数] frac は [0,1) に入る。β=3-√5 で ⌊1/β⌋=1、frac(1/β)=-1/4+(1/4)√5。"""
        for value in (Q(-7, 3, 2, 5), Q(22, -9, 1, 5), Q(5, 0, 3, 5), Q(-5, 0, 3, 1), Q(4, 0, 1, 1)):
            part = value.frac()
            self.assertTrue(0 <= part < 1, value)
            self.assertEqual(part + value.floor(), value)
        inverse = (GOLDEN * 2).inverse()
        self.assertEqual(inverse.floor(), 1)
        self.assertEqual(inverse.frac(), Q(-1, 1, 4, 5))

    def test_equal_points_compare_equal(self):
        """[数] 弧の端に等しい点の比較。同じ値は、同じ形になり、辞書のキーとして重なる。"""
        self.assertEqual(Q(2, 0, 4, 5), Q(1, 0, 2, 5))
        self.assertEqual(hash(Q(2, 0, 4, 5)), hash(Q(1, 0, 2, 1)))
        self.assertEqual(len({Q(6, -2, 4, 5), Q(3, -1, 2, 5), GOLDEN}), 1)
        self.assertTrue(Q(1, 0, 2, 1) <= Fraction(1, 2) and not Q(1, 0, 2, 1) < Fraction(1, 2))
        self.assertTrue(GOLDEN < Fraction(1, 2) and GOLDEN > Fraction(3, 8))
        self.assertEqual(Q(3, 5, 2, 1), Q(4, 0, 1, 1))  # d=1 では √1=1

    def test_floats_are_rejected(self):
        """[数] 浮動小数点とは計算できない。"""
        with self.assertRaises(TypeError):
            GOLDEN + 0.5
        with self.assertRaises(TypeError):
            GOLDEN < 0.5
        with self.assertRaises(ValueError):
            GOLDEN + SILVER


class CanonicalJsonTests(unittest.TestCase):
    def test_key_order_and_digest(self):
        """[正規のJSON] キーの順（B、D、history。BC、BG、BS、BV、BVC、BZ、C、count）、負の整数、空の key、ダイジェスト。"""
        result = result_of(rational(1, 4), 4, )
        text = fc.canonical(result)
        self.assertEqual(text, json.dumps(result, sort_keys=True, separators=(",", ":"), ensure_ascii=True))
        self.assertEqual(list(json.loads(text)["predictors"])[:8], ["BC", "BG", "BS", "BV", "BVC", "BZ", "C", "count"])
        row = json.loads(text)["state"]["table"][0]
        self.assertEqual(list(row), ["B", "D", "history", "p", "w"])
        self.assertEqual(row["D"], ["-2", "0"])
        self.assertEqual(result["predictors"]["none"]["table"][0]["key"], "")
        self.assertEqual(fc.digest(result), hashlib.sha256(text.encode("ascii")).hexdigest())
        self.assertEqual(fc.digest([]), "4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945")

    def test_writer_stops_on_other_values(self):
        """[正規のJSON] 文字列、真偽、配列、辞書のほかの値（浮動小数点、None、整数）を受け取ったら止まる。"""
        for bad in (0.5, None, 3, Fraction(1, 2), GOLDEN, {"a": [True, 1.0]}, {1: "a"}, ("a",)):
            with self.assertRaises(TypeError):
                fc.canonical(bad)
        self.assertEqual(fc.canonical({"b": [True, "x"], "a": {}}), '{"a":{},"b":[true,"x"]}')

    def test_no_numbers_or_nulls_in_output(self):
        """[正規のJSON] 出力のどこにも、JSONの数値と null が出ない。標準出力の末尾は改行一つ。"""
        code, out, _ = run_request_file({"cases": MATCH_CASES, "schemaVersion": "1"})
        self.assertEqual(code, 0)
        self.assertTrue(out.endswith("}\n") and not out.endswith("\n\n"))

        def walk(value):
            if isinstance(value, dict):
                for item in value.values():
                    walk(item)
            elif isinstance(value, list):
                for item in value:
                    walk(item)
            else:
                self.assertIn(type(value), (str, bool))

        walk(json.loads(out))


class MatchingPointTests(unittest.TestCase):
    def test_four_cases_byte_for_byte(self):
        """[照合点] 採用案の四件の一件ぶんのバイト（SHA-256 と長さ）と、四件を並べた results_sha256。"""
        document, _ = fc.run_request(request_text(MATCH_CASES))
        texts = [fc.canonical(result) for result in document["results"]]
        self.assertEqual([hashlib.sha256(text.encode("ascii")).hexdigest() for text in texts], MATCH_SHA256)
        self.assertEqual([len(text) for text in texts], MATCH_BYTES)
        self.assertEqual(document["results_sha256"], MATCH_RESULTS_SHA256)
        self.assertEqual(hashlib.sha256((fc.canonical(document) + "\n").encode("ascii")).hexdigest(), MATCH_STDOUT_SHA256)
        self.assertFalse(fc.has_false_check(document["results"]))

    @unittest.skipUnless(PROPOSAL_A.exists(), "提案Aの文書が無い")
    def test_four_cases_equal_the_proposal_text(self):
        """[照合点] 提案Aの5節に書かれたJSONの行と、同じバイトである。"""
        lines = [
            line
            for line in PROPOSAL_A.read_text(encoding="utf-8").splitlines()
            if line.startswith('{"ablation":') or line.startswith('{"atoms":')
        ]
        document, _ = fc.run_request(request_text(MATCH_CASES))
        self.assertEqual(lines, [fc.canonical(result) for result in document["results"]])

    def test_registered_exploration_cases(self):
        """[照合点] 登録した探索の31件を登録の順に並べた results_sha256 と、一件ごとのSHA-256。"""
        cases = exploration_cases()
        self.assertEqual(len(cases), 31)
        document, _ = fc.run_request(request_text(cases))
        self.assertEqual(document["results_sha256"], EXPLORATION_RESULTS_SHA256)
        for result in document["results"]:
            self.assertEqual(fc.digest(result), EXPLORATION_SHA256[result["label"]], result["label"])


class NaiveRecomputationTests(unittest.TestCase):
    CASES = ((1, 6, 4), (3, 8, 6), (3, 10, 10), (2, 7, 12), (1, 4, 8), (1, 3, 6), (311, 1009, 6), (144, 377, 16))

    def test_whole_output_against_integer_lattice(self):
        """[定義（素朴な再計算）] 有理数の小さい条件で、整数だけの再計算と、出力の表の全体を照合する。"""
        for p, q, n in self.CASES:
            with self.subTest(p=p, q=q, n=n):
                rows = naive_rational(p, q, n)
                tables = naive_tables(rows)
                result = result_of(rational(p, q), n)
                self.assertEqual(sorted(result["predictors"]), sorted(tables))
                for name, table in tables.items():
                    entry = result["predictors"][name]
                    self.assertEqual(entry["brier"], exact(naive_brier(table)), name)
                    self.assertEqual(entry["classes"], str(len(table)), name)
                    if isinstance(next(iter(table)), str):
                        expected = [
                            {"key": key, "p": exact(up / weight), "w": exact(weight)} for key, (weight, up) in sorted(table.items())
                        ]
                        self.assertEqual(entry["table"], expected, name)
                    else:
                        self.assertNotIn("table", entry)
                zero = [xs for xs in rows if not any(naive_features(xs)["D"])]
                self.assertEqual(
                    result["enumeration"],
                    {
                        "classes_BC": str(len(tables["BC"])),
                        "classes_C": str(len(tables["C"])),
                        "histories": str(len(rows)),
                        "total_probability": exact(sum(weight for weight, _ in rows.values())),
                        "zero_histories": str(len(zero)),
                        "zero_probability": exact(sum((rows[xs][0] for xs in zero), Fraction(0))),
                    },
                )
                expected_rows = [
                    {
                        "B": str(xs[-1]),
                        "D": [str(v) for v in naive_features(xs)["D"]],
                        "history": "".join(map(str, xs)),
                        "p": exact(up / weight),
                        "w": exact(weight),
                    }
                    for xs, (weight, up) in sorted(rows.items())
                ]
                self.assertEqual(result["state"]["table"], expected_rows)
                self.assertEqual(result["state"]["table_sha256"], fc.digest(expected_rows))
                self.assertNotIn(False, result["checks"].values())

    def test_gap_against_integer_lattice(self):
        """[定義（素朴な再計算）] すき間（方法F）を、1/(2q) を単位にした整数の数え方と照合する。|P_h|=2min(h,q_β)。"""
        for p, q in SMALL_RATIONALS:
            period = q // 2 if q % 2 == 0 else q
            for h in range(1, 21):
                naive = naive_gap(p, q, h)
                gap = fc.gap_summary(rational(p, q), h)
                self.assertEqual(gap["points"], naive["points"], (p, q, h))
                self.assertEqual(gap["points"], 2 * min(h, period))
                self.assertEqual(gap["max_gap"], naive["max_gap"])
                self.assertEqual(gap["long_gaps"], naive["long_gaps"])
                self.assertEqual(gap["zero_probability"], naive["zero_probability"])
                self.assertEqual(gap["condition"], naive["condition"])
                self.assertEqual(fc.half_turn(rational(p, q), h)[1], naive["eta"])


class NormalCaseTests(unittest.TestCase):
    def test_exploration_checks_and_applicability(self):
        """[正常系] 登録した探索の31件で、check が全部 true か "not_applicable" で、適用が値で決めた表のとおり。"""
        document, _ = fc.run_request(request_text(exploration_cases()))
        for result in document["results"]:
            if result["family"] == "rotation":
                assert_checks_follow_table(self, result)
            else:
                self.assertEqual(result["checks"], {name: True for name in fc.IID_CHECKS})

    def test_small_sweep(self):
        """[正常系] 登録にも候補にも照合にも無い小さい条件（分母13以下、n≤24）で、偽の check が無い。"""
        for p, q in SMALL_RATIONALS:
            for n in (2, 4, 6, 10, 16, 24):
                result = result_of(rational(p, q), n, )
                assert_checks_follow_table(self, result)
        for alpha in (GOLDEN, SILVER, SILVER4):
            for n in (2, 4, 6, 12, 20, 26):
                assert_checks_follow_table(self, result_of(alpha, n))

    def test_output_keys(self):
        """[正常系] 一件のキーは、決めた集合だけ（足さず、省かない）。"""
        result = result_of(GOLDEN, 10)
        self.assertEqual(
            sorted(result),
            sorted("ablation alpha checks closed_forms coarse comparisons derived enumeration family gap label "
                   "minimality n predictors split state".split()),
        )
        self.assertEqual(sorted(result["derived"]), ["beta", "eta", "h", "irrational", "omega", "q_beta"])
        self.assertEqual(sorted(result["gap"]), ["condition", "long_gaps", "max_gap", "points", "zero_probability"])
        self.assertEqual(sorted(result["closed_forms"]), ["classes_BC", "classes_C", "face", "full_history", "histories"])
        self.assertEqual(sorted(result["state"]), ["table", "table_inline", "table_sha256"])
        self.assertEqual(result["minimality"], {"horizon": "16"})
        self.assertEqual([entry["baseline"] for entry in result["comparisons"]],
                         ["none", "face", "count", "count_face", "run", "markov_1", "markov_2", "markov_3", "markov_5", "markov_8", "BV"])
        self.assertEqual([entry["name"] for entry in result["ablation"]], ["C_after_B", "V_after_B", "C_after_BV", "V_after_BC"])
        self.assertEqual([entry["feature"] for entry in result["coarse"]], ["BZ", "BS", "BG"])
        self.assertEqual(len(result["checks"]), 23)
        for name in ("C", "BC", "BVC", "BZ", "BS", "BG", "full_history"):
            self.assertEqual(sorted(result["predictors"][name]), ["brier", "classes"])
        self.assertEqual((result["derived"]["q_beta"], result["derived"]["irrational"]), ("infinite", True))
        iid = fc.iid_result({"family": "iid_control", "label": "i", "split": "exploration", "n": 4})[0]
        self.assertEqual(sorted(iid), ["atoms", "checks", "family", "label", "n", "predictors", "split"])
        self.assertNotIn("none", iid["predictors"])


class DerivedValueTests(unittest.TestCase):
    def test_golden_rotation(self):
        """[導き直した値] α=(3-√5)/2 の n=10（設計の15節）と n=2。全部0の確率は 8(g-η)=36-16√5。"""
        result = result_of(GOLDEN, 10)
        self.assertEqual(result["enumeration"]["histories"], "20")
        self.assertEqual(result["enumeration"]["zero_histories"], "8")
        self.assertEqual(result["enumeration"]["classes_C"], "13")
        self.assertEqual(result["enumeration"]["classes_BC"], "14")
        self.assertEqual(result["gap"]["zero_probability"], exact(36, -16))
        self.assertEqual(result["gap"]["long_gaps"], "8")
        expected = {
            "face": exact(-11, 5),
            "BV": exact(F(3, 2), F(-3, 5)),
            "BC": exact(23, F(-41, 4)),
            "BVC": exact(F(83, 4), F(-37, 4)),
            "full_history": exact(F(65, 4), F(-29, 4)),
        }
        for name, value in expected.items():
            self.assertEqual(result["predictors"][name]["brier"], value, name)
        small = result_of(GOLDEN, 2)
        self.assertEqual(small["predictors"]["C"]["brier"], exact(F(-17, 4), 2))
        self.assertTrue(Q(-17, 8, 4, 5) > Q(-11, 5, 1, 5))  # D_n だけの予測が、現在の面の基準より悪い

    def test_golden_gap_condition_fails_at_fibonacci_h(self):
        """[導き直した値] α=(3-√5)/2 で、すき間の条件を満たさない h（h≤64）と、長いすき間の数。"""
        failing = {h: fc.gap_summary(GOLDEN, h)["long_gaps"] for h in range(1, 65) if not fc.gap_summary(GOLDEN, h)["condition"]}
        self.assertEqual(failing, {1: 2, 2: 2, 3: 2, 5: 8, 8: 8, 13: 8, 21: 34, 34: 34, 55: 34})

    def test_risk_is_not_monotone_in_n(self):
        """[導き直した値] R(B,D_n) は n について単調でない（α=(3-√5)/2 の n=8、10、16）。"""
        risks = {n: result_of(GOLDEN, n)["predictors"]["BC"]["brier"] for n in (8, 10, 16)}
        self.assertEqual(risks[8], exact(47, -21))
        self.assertEqual(risks[10], exact(23, F(-41, 4)))
        self.assertEqual(risks[16], exact(F(-1501, 71), F(673, 71)))
        self.assertTrue(Q(92, -41, 4, 5) > Q(47, -21, 1, 5))
        self.assertTrue(Q(-1501, 673, 71, 5) > Q(47, -21, 1, 5))

    def test_three_eighths(self):
        """[導き直した値] α=3/8、n=6: 列は8個で確率 1/8 ずつ。全ての列で Z={0,1,2}。"""
        result = result_of(rational(3, 8), 6)
        self.assertEqual([row["w"] for row in result["state"]["table"]], [exact(F(1, 8))] * 8)
        self.assertEqual(result["gap"]["long_gaps"], "2")
        for row in result["state"]["table"]:
            self.assertEqual(fc.features(tuple(map(int, row["history"])))["Z"], (0, 1, 2))
        risks = {name: entry["brier"] for name, entry in result["predictors"].items()}
        for name in ("face", "BZ", "BS"):
            self.assertEqual(risks[name], exact(F(3, 16)), name)
        self.assertEqual(risks["C"], exact(F(1, 16)))
        for name in ("BC", "BV", "full_history"):
            self.assertEqual(risks[name], exact(0), name)
        self.assertEqual(result["ablation"][2], {"gap": exact(0), "name": "C_after_BV", "strict": False})

    def test_rationals_from_the_design(self):
        """[導き直した値] α=311/1009 の n=6、α=144/377 の n=2,4,16、α=1/6 の n=4（設計の15節）。"""
        result = result_of(rational(311, 1009), 6)
        risks = {name: entry["brier"] for name, entry in result["predictors"].items()}
        self.assertEqual(result["gap"]["long_gaps"], "6")
        for name in ("face", "BZ", "BS"):
            self.assertEqual(risks[name], exact(F(240714, 1018081)), name)
        self.assertEqual(risks["BC"], exact(F(74730, 557977)))
        self.assertEqual(risks["C"], exact(F(553, 4036)))
        self.assertEqual(risks["full_history"], exact(F(12616, 237115)))
        self.assertEqual([entry["strict_over_face"] for entry in result["coarse"]][:2], [False, False])

        alpha = rational(144, 377)
        two = result_of(alpha, 2)["predictors"]
        self.assertEqual((two["BC"]["brier"], two["C"]["brier"]), (exact(F(17711, 108576)), exact(F(24119, 108576))))
        four = result_of(alpha, 4)["predictors"]
        self.assertEqual((four["BC"]["brier"], four["BZ"]["brier"]), (exact(F(1869, 41470)), exact(F(17711, 108576))))
        sixteen = result_of(alpha, 16)["enumeration"]
        self.assertEqual([sixteen[key] for key in ("histories", "zero_histories", "classes_C", "classes_BC")], ["32", "8", "25", "26"])

        sixth = result_of(rational(1, 6), 4)
        risks = {name: entry["brier"] for name, entry in sixth["predictors"].items()}
        self.assertEqual((sixth["gap"]["long_gaps"], sixth["enumeration"]["histories"]), ("0", "6"))
        self.assertEqual((risks["BC"], risks["full_history"], risks["BZ"], risks["face"]), (exact(0), exact(0), exact(F(1, 6)), exact(F(2, 9))))
        self.assertEqual(sixth["ablation"][2]["strict"], False)  # (B,V) の後で、D_n が何も足さない

    def test_constant_feature(self):
        """[導き直した値] α=1/4 の n=8 と α=1/8 の n=16: D_n は定数で、BC は face に等しく、run と列の全体は0。"""
        for alpha, n, face in ((rational(1, 4), 8, F(1, 4)), (rational(1, 8), 16, F(3, 16))):
            result = result_of(alpha, n)
            risks = {name: entry["brier"] for name, entry in result["predictors"].items()}
            self.assertEqual(result["enumeration"]["classes_C"], "1")
            self.assertEqual((risks["BC"], risks["face"]), (exact(face), exact(face)))
            self.assertEqual((risks["run"], risks["full_history"]), (exact(0), exact(0)))
            self.assertEqual(result["gap"]["condition"], False)
            self.assertEqual(result["ablation"][0]["strict"], False)


class BoundaryTests(unittest.TestCase):
    def test_single_window(self):
        """[境界] h=1（n=2）: D_2=(x_0-x_1)。(B,D_2) は列と一対一で、狭義に face を下回る。"""
        for alpha in (GOLDEN, rational(1, 4), rational(1, 6), rational(3, 8)):
            result = result_of(alpha, 2)
            self.assertEqual(result["enumeration"]["classes_BC"], result["enumeration"]["histories"])
            self.assertTrue(result["comparisons"][1]["strict"])
            for row in result["state"]["table"]:
                self.assertEqual(row["D"], [str(int(row["history"][0]) - int(row["history"][1]))])
            assert_checks_follow_table(self, result)

    def test_zero_half_turn(self):
        """[境界] η_h=0（hα が整数）: 特徴は定数で、長いすき間の数は点の数に等しい。点が重なる条件（h>q_β）を含む。"""
        quarter = result_of(rational(1, 4), 8)  # h=4 > q_β=2
        self.assertEqual((quarter["derived"]["eta"], quarter["derived"]["omega"]), (exact(0), exact(0)))
        self.assertEqual((quarter["gap"]["points"], quarter["gap"]["long_gaps"], quarter["gap"]["zero_probability"]), ("4", "4", exact(1)))
        self.assertEqual((quarter["enumeration"]["classes_C"], quarter["enumeration"]["classes_BC"]), ("1", "2"))
        self.assertEqual(quarter["checks"]["strict_over_face_matches_theorem"], True)
        self.assertEqual(quarter["comparisons"][1]["strict"], False)
        third = result_of(rational(1, 3), 6)
        self.assertEqual((third["gap"]["long_gaps"], third["gap"]["condition"]), ("6", False))
        self.assertEqual(third["checks"]["rational_full_period_dichotomy"], True)
        self.assertEqual(third["checks"]["state_risk_equals_full_history"], "not_applicable")

    def test_exact_half_turn(self):
        """[境界] η_h=1/2: 向かい合う二枚は必ず逆の面で、すき間の条件を満たす（周期ネックレスでない条件を含む）。"""
        for alpha, n in ((rational(1, 4), 4), (rational(3, 10), 10), (rational(1, 6), 6)):
            result = result_of(alpha, n)
            self.assertEqual(result["derived"]["eta"], exact(F(1, 2)))
            self.assertEqual((result["gap"]["condition"], result["gap"]["long_gaps"]), (True, "0"))
            for row in result["state"]["table"]:
                h = n // 2
                self.assertTrue(all(row["history"][s] != row["history"][s + h] for s in range(h)))
        self.assertEqual(result_of(rational(3, 10), 10)["checks"]["cyclic_reproduction"], "not_applicable")

    def test_first_turn_boundary(self):
        """[境界] 最初の一周の境目 (2h-1)α=1/2（α=1/6、n=4）: 最大のすき間が η_h に等しく、長いすき間に数えない。"""
        result = result_of(rational(1, 6), 4)
        self.assertEqual((result["gap"]["max_gap"], result["derived"]["eta"]), (exact(F(1, 3)), exact(F(1, 3))))
        self.assertEqual((result["gap"]["long_gaps"], result["gap"]["condition"]), ("0", True))
        self.assertEqual(result["checks"]["first_turn_formula"], True)
        self.assertEqual(result["minimality"]["horizon"], "4")
        inside = result_of(rational(1, 7), 4)  # (2h-1)α=3/7<1/2: 長いすき間が二つ
        self.assertEqual((inside["gap"]["long_gaps"], inside["gap"]["zero_probability"]), ("2", exact(F(1, 7))))
        self.assertEqual(inside["checks"]["first_turn_formula"], True)
        self.assertEqual([row["history"] for row in inside["state"]["table"] if not any(int(v) for v in row["D"])], ["0000", "1111"])
        self.assertEqual(result_of(rational(2, 7), 4)["checks"]["first_turn_formula"], "not_applicable")  # hα=4/7>1/2

    def test_rotation_points_on_arc_ends(self):
        """[境界] 回転の点が弧の端に乗る有理数（α=1/6、h=2）: 弧は左端を含み、右端を含まない。"""
        alpha, h = rational(1, 6), 2
        _, eta, plus_lo, minus_lo = fc.half_turn(alpha, h)  # A_+=[1/6,1/2)、A_-=[2/3,1)
        # 手で求めた値。Φ=1/3 では z_1=1/2 が A_+ の右端に乗り（入らない）、Φ=1/6 では z_0=1/6 が左端に乗る（入る）
        expected = {rational(0, 1): (0, 1), rational(1, 6): (1, 1), rational(1, 3): (1, 0),
                    rational(1, 2): (0, -1), rational(2, 3): (-1, -1), rational(5, 6): (-1, 0)}
        pieces = fc.rotation_pieces(alpha, 2 * h)
        self.assertEqual([left for left, _, _ in pieces], sorted(expected))
        for left, _, bits in pieces:
            z, by_arc = left, []
            for _ in range(h):
                by_arc.append(1 if plus_lo <= z < plus_lo + eta else -1 if minus_lo <= z < minus_lo + eta else 0)
                z = (z + alpha).frac()
            self.assertEqual(tuple(by_arc), expected[left])
            self.assertEqual(fc.features(fc.bits_to_seq(bits, 2 * h))["e"], expected[left])

    def test_long_gap_counts(self):
        """[境界] μ_h=2 では D_n では決まらず (B,D_n) で決まる。μ_h≥4 では (B,D_n) でも決まらない。"""
        two = result_of(rational(3, 8), 6)
        self.assertEqual((two["enumeration"]["histories"], two["enumeration"]["classes_C"], two["enumeration"]["classes_BC"]), ("8", "7", "8"))
        self.assertEqual(two["checks"]["state_risk_equals_full_history"], True)
        many = result_of(GOLDEN, 10)
        self.assertEqual((many["enumeration"]["histories"], many["enumeration"]["classes_C"], many["enumeration"]["classes_BC"]), ("20", "13", "14"))
        for name in ("state_risk_equals_full_history", "strict_over_run_matches_theorem"):
            self.assertEqual(many["checks"][name], "not_applicable")

    def test_odd_total_uses_nearly_fair_cuts(self):
        """[境界] T が奇数の列の Z_n は、偏りの絶対値が1の位置（0001 は Z={0,1}）。s=h は入れない。"""
        f = fc.features((0, 0, 0, 1))
        self.assertEqual((f["T"], f["D"], f["d"], f["Z"], f["s_star"]), (1, (-1, -1), (-1, -1, 1), (0, 1), 0))
        g = fc.features((0, 0, 1, 1))
        self.assertEqual((g["D"], g["d"], g["Z"], g["s_star"], g["sigma"]), ((-2, 0), (-2, 0, 2), (1,), 1, (-1, 0)))
        k = fc.features((1, 1, 1, 0, 0, 1))
        self.assertEqual((k["B"], k["T"], k["e"], k["c20"], k["c21"], k["run"]), (1, 4, (-1, -1, 0), 2, 2, 1))
        self.assertEqual(fc.features((1, 1, 1, 1))["run"], 4)

    def test_large_irrational_n(self):
        """[境界] 無理数で n>160: horizon は "not_computed" で、future_partition_separates_states を適用しない。"""
        result = result_of(GOLDEN, 162)
        self.assertEqual(result["minimality"]["horizon"], "not_computed")
        for name in ("future_partition_separates_states", "future_laws_brute_force_agrees"):
            self.assertEqual(result["checks"][name], "not_applicable")
        assert_checks_follow_table(self, result)
        self.assertEqual(result_of(SILVER, 160)["checks"]["future_partition_separates_states"], True)

    def test_cyclic_value_with_rational_label(self):
        """[境界] ラベルが rot-rat でも、値が周期ネックレスの条件なら、二つの check を適用する。"""
        document, _ = fc.run_request(request_text([rotation_json(rational(1, 12), 12, "rot-rat:p=1:q=12:n=12")]))
        checks = document["results"][0]["checks"]
        self.assertEqual((checks["cyclic_reproduction"], checks["cyclic_fingerprint_correspondence"]), (True, True))
        other = result_of(rational(1, 12), 10)["checks"]
        self.assertEqual(other["cyclic_reproduction"], "not_applicable")
        self.assertEqual(result_of(rational(1, 10), 10)["checks"]["cyclic_reproduction"], "not_applicable")  # 分母が4の倍数でない

    def test_equals_full_is_about_risk(self):
        """[境界] coarse の equals_full は risk の一致で決める（α=1/6、n=6 で、BS は区分が4、列は6、riskは同じ0）。"""
        result = result_of(rational(1, 6), 6)
        coarse = {entry["feature"]: entry for entry in result["coarse"]}
        self.assertEqual((result["predictors"]["BS"]["classes"], result["enumeration"]["histories"]), ("4", "6"))
        self.assertEqual((coarse["BS"]["equals_full"], coarse["BS"]["gap_to_full"]), (True, exact(0)))
        self.assertEqual(result["predictors"]["BZ"]["classes"], "6")

    def test_state_table_inline_boundary(self):
        """[境界] 状態の表を出力に入れるのは n≤34。table_sha256 は、いつも全部の行のダイジェスト。"""
        inline = result_of(SILVER, 34)["state"]
        self.assertEqual((inline["table_inline"], len(inline["table"])), (True, 68))
        self.assertEqual(inline["table_sha256"], fc.digest(inline["table"]))
        folded = result_of(SILVER, 36)["state"]
        self.assertEqual((folded["table_inline"], folded["table"]), (False, []))
        self.assertNotEqual(folded["table_sha256"], fc.digest([]))


class InvalidInputTests(unittest.TestCase):
    GOOD = rotation_json(rational(1, 6), 4)

    def assert_rejected(self, document) -> None:
        code, out, err = run_request_file(document)
        self.assertEqual((code, out), (2, ""), document)
        self.assertEqual(err.count("\n"), 1)

    def variant(self, **changes) -> dict:
        entry = json.loads(json.dumps(self.GOOD))
        entry.update(changes)
        return {"cases": [entry], "schemaVersion": "1"}

    def alpha(self, a=("1", "6"), b=("0", "1"), d="1") -> dict:
        return {"a": {"num": a[0], "den": a[1]}, "b": {"num": b[0], "den": b[1]}, "d": d}

    def test_n(self):
        """[不可能な入力] n が奇数、0、負、JSONの数値、先頭の0、符号つき、空白つき。"""
        for n in ("3", "0", "-2", "1", 4, "04", "+4", " 4", "4 ", "4.0", ""):
            self.assert_rejected(self.variant(n=n))
        for n in ("3", "0", 8):
            self.assert_rejected({"cases": [dict(iid_json(4), n=n)], "schemaVersion": "1"})

    def test_alpha(self):
        """[不可能な入力] α が 0 と 1/2、範囲の外。d=1 で b≠0。d=4、d=12。d≥2 で b=0。分母が0と負。"""
        bad = [
            self.alpha(a=("0", "1")),
            self.alpha(a=("1", "2")),
            self.alpha(a=("2", "3")),
            self.alpha(a=("-1", "6")),
            self.alpha(b=("1", "7")),
            self.alpha(a=("-1", "1"), b=("1", "2"), d="4"),
            self.alpha(a=("-3", "1"), b=("1", "1"), d="12"),
            self.alpha(d="2"),
            self.alpha(d="0"),
            self.alpha(d="-5"),
            self.alpha(a=("1", "0")),
            self.alpha(a=("-1", "-6")),
            self.alpha(a=(1, "6")),
            self.alpha(d=1),
            {"a": {"num": "1", "den": "6"}, "b": {"num": "0", "den": "1"}},
            {"a": {"num": "1", "den": "6", "x": "1"}, "b": {"num": "0", "den": "1"}, "d": "1"},
            "1/6",
        ]
        for alpha in bad:
            self.assert_rejected(self.variant(alpha=alpha))

    def test_keys_family_split_label(self):
        """[不可能な入力] family が band、features つき、負の対照の alpha、label の重複と空、split、schemaVersion。"""
        self.assert_rejected(self.variant(family="band"))
        self.assert_rejected(self.variant(family="unknown_rotation"))
        self.assert_rejected(self.variant(features="rotation"))
        self.assert_rejected(self.variant(split="test"))
        self.assert_rejected(self.variant(label=""))
        self.assert_rejected(self.variant(label="a\tb"))
        self.assert_rejected(self.variant(label="é"))
        self.assert_rejected(self.variant(label=5))
        missing = json.loads(json.dumps(self.GOOD))
        del missing["split"]
        self.assert_rejected({"cases": [missing], "schemaVersion": "1"})
        self.assert_rejected({"cases": [dict(iid_json(4), alpha=self.GOOD["alpha"])], "schemaVersion": "1"})
        self.assert_rejected({"cases": [dict(iid_json(4), features="rotation")], "schemaVersion": "1"})
        self.assert_rejected({"cases": [self.GOOD, self.GOOD], "schemaVersion": "1"})
        self.assert_rejected({"cases": [self.GOOD, iid_json(4, "t")], "schemaVersion": "1"})
        self.assert_rejected({"cases": [self.GOOD], "schemaVersion": "2"})
        self.assert_rejected({"cases": [self.GOOD], "schemaVersion": 1})
        self.assert_rejected({"cases": [self.GOOD]})
        self.assert_rejected({"cases": [self.GOOD], "schemaVersion": "1", "extra": "x"})
        self.assert_rejected({"cases": {"a": self.GOOD}, "schemaVersion": "1"})
        self.assert_rejected({"cases": ["x"], "schemaVersion": "1"})
        self.assert_rejected([self.GOOD])
        self.assert_rejected("{not json")

    def test_whole_input_is_checked_first(self):
        """[不可能な入力] 後ろの条件が不正なら、前の条件も計算せず、標準出力に何も書かない。"""
        with mock.patch.object(fc, "compute_case", side_effect=AssertionError("計算してはいけない")):
            self.assert_rejected({"cases": [self.GOOD, dict(iid_json(4), n="5")], "schemaVersion": "1"})

    def test_commands_and_files(self):
        """[不可能な入力] 読めないファイル、知らないコマンドと引数、種の形。"""
        for argv in (
            ["run", "--request", "/nonexistent/request.json"],
            ["run"],
            ["frobnicate"],
            [],
            ["run", "--request", "x", "--limit", "2"],
            ["select-holdout", "--seed", "0" * 63],
            ["select-holdout", "--seed", "F" * 64],
            ["select-holdout", "--seed", "g" * 64],
            ["write-artifact", "--request", "x"],
        ):
            code, out, err = run_main(argv)
            self.assertEqual((code, out), (2, ""), argv)
            self.assertEqual(err.count("\n"), 1, argv)

    def test_accepted_edge_inputs(self):
        """[不可能な入力] 既約でない分数は受け付けて、出力の alpha は既約。空の cases は受け付ける。"""
        code, out, _ = run_request_file(self.variant(alpha=self.alpha(a=("3", "18"), b=("0", "5"))))
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["results"][0]["alpha"], {"a": {"den": "6", "num": "1"}, "b": {"den": "1", "num": "0"}, "d": "1"})
        code, out, _ = run_request_file(self.variant(alpha=self.alpha(a=("6", "4"), b=("-2", "4"), d="5"), n="2"))
        self.assertEqual(json.loads(out)["results"][0]["alpha"], fc.alpha_json(GOLDEN))
        code, out, _ = run_request_file({"cases": [], "schemaVersion": "1"})
        self.assertEqual(code, 0)
        self.assertEqual(out, '{"results":[],"results_sha256":"4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945","schemaVersion":"1"}\n')


class DeterminismTests(unittest.TestCase):
    def test_same_input_same_bytes(self):
        """[決定性] 同じ入力で二回実行して、出力のバイトが同じ。"""
        document = {"cases": MATCH_CASES + [rotation_json(GOLDEN, 10, "g"), rotation_json(rational(3, 8), 6, "r"), iid_json(8, "j")], "schemaVersion": "1"}
        first, second = run_request_file(document), run_request_file(document)
        self.assertEqual(first, second)
        self.assertEqual(first[0], 0)


class InformationCutoffTests(unittest.TestCase):
    def test_feature_functions_take_only_the_sequence(self):
        """[情報の締切] 特徴の関数の引数は列だけ（α も x_n も受け取らない）。すき間の計算は α と h だけ。"""
        self.assertEqual(list(inspect.signature(fc.features).parameters), ["seq"])
        self.assertEqual(list(inspect.signature(fc.predictor_keys).parameters), ["seq"])
        self.assertEqual(list(inspect.signature(fc.gap_summary).parameters), ["alpha", "h"])
        self.assertEqual(list(inspect.signature(fc.half_turn).parameters), ["alpha", "h"])

    def test_next_coin_does_not_change_features(self):
        """[情報の締切] 同じ列に違う x_n が続いても、特徴は同じ。違う x_n が続く列が実際にある。"""
        n = 10
        seen: dict = {}
        split = 0
        for _, _, bits in fc.rotation_pieces(GOLDEN, n + 1):
            seq = fc.bits_to_seq(bits, n)
            keys = fc.predictor_keys(seq)
            if seq in seen:
                split += 1
                self.assertEqual(seen[seq], keys)
            seen[seq] = keys
        self.assertEqual((len(seen), split), (20, 2))


class FutureHorizonLemmaTests(unittest.TestCase):
    CASES = ((rational(1, 4), 4), (rational(1, 6), 4), (rational(3, 8), 6), (rational(3, 10), 10), (rational(2, 7), 12),
             (GOLDEN, 2), (GOLDEN, 6), (GOLDEN, 10), (SILVER, 8), (SILVER4, 12))

    def test_criterion_agrees_with_brute_force_laws(self):
        """[補題（未来の長さ）] L=2,4,…,64 の全部で、M2 の判定と、未来の分布の全列挙の判定が一致する。"""
        for alpha, n in self.CASES:
            states = len(fc.boundary_points(alpha, n))
            first = None
            for length in (2, 4, 8, 16, 32, 64):
                by_definition = separates_by_definition(alpha, n, length)
                laws = fc.future_laws(alpha, n, length)
                self.assertEqual(len(laws), states)
                self.assertEqual(by_definition, fc.distinct_future_laws(laws, length) == states, (alpha, n, length))
                if by_definition and first is None:
                    first = length
            self.assertEqual(fc.separation_horizon(alpha, n), first, (alpha, n))

    def test_known_horizons(self):
        """[補題（未来の長さ）] 値: 1/4 の n=4 は2、1/6 の n=4 は4、(3-√5)/2 の n=2,8,10,16 は 2,4,16,16。"""
        self.assertEqual(fc.separation_horizon(rational(1, 4), 4), 2)
        self.assertEqual(fc.separation_horizon(rational(1, 6), 4), 4)
        self.assertEqual([fc.separation_horizon(GOLDEN, n) for n in (2, 8, 10, 16)], [2, 4, 16, 16])
        self.assertFalse(separates_by_definition(rational(1, 6), 4, 2))
        self.assertTrue(separates_by_definition(rational(1, 6), 4, 4))
        laws = fc.future_laws(rational(1, 6), 4, 4)
        self.assertEqual((fc.distinct_future_laws(laws, 4), fc.distinct_future_laws(laws, 2)), (6, 4))  # 0001 と 1000、0111 と 1110 が、次の二枚では同じ


class ProcedureAgreementTests(unittest.TestCase):
    ALPHAS = (GOLDEN, SILVER, SILVER4, rational(1, 4), rational(1, 6), rational(3, 8), rational(3, 10), rational(2, 7), rational(5, 12))

    def test_flip_walk_equals_midpoint_definition(self):
        """[進め方の照合] 区切りを昇順に進んで反転させる全列挙が、全部の区画を中点から定義どおりに作る全列挙と同じ。"""
        for alpha in self.ALPHAS:
            for total in (1, 2, 3, 5, 9, 14, 23):
                self.assertEqual(fc.rotation_pieces(alpha, total), definitional_pieces(alpha, total), (alpha, total))

    def test_first_entry_time_equals_definitional_horizon(self):
        """[進め方の照合] 開区間に初めて入る時刻から求めた未来の長さが、L ごとの定義どおりの判定と同じ。"""
        for alpha in self.ALPHAS:
            for n in (2, 4, 6, 8, 12, 14):
                expected = next((length for length in (2, 4, 8, 16, 32, 64, 128) if separates_by_definition(alpha, n, length)), None)
                self.assertEqual(fc.separation_horizon(alpha, n, 128), expected, (alpha, n))

    def test_prefix_sums_equal_window_counts(self):
        """[進め方の照合] 累積和の差で求めた窓の偏りが、窓ごとに数えた値と同じ（全ての二値列。n=4,8,10）。"""
        for n in (4, 8, 10):
            h = n // 2
            for xs in itertools.product((0, 1), repeat=n):
                f, naive = fc.features(xs), naive_features(xs)
                self.assertEqual(f["d"], tuple(2 * sum(xs[s:s + h]) - sum(xs) for s in range(h + 1)))
                for key in ("B", "T", "D", "Z", "sigma", "c20", "c21", "run"):
                    self.assertEqual(f[key], naive[key], (xs, key))
                self.assertEqual(f["s_star"], min(naive["Z"]))
                self.assertEqual(f["e"], tuple(xs[s + h] - xs[s] for s in range(h)))

    def test_ring_windows_equal_definition(self):
        """[進め方の照合] 差分で更新する円環の窓が、窓ごとに数えた値と同じ。"""
        for n, width in ((4, 2), (8, 4), (12, 6)):
            for xs in itertools.product((0, 1), repeat=n):
                expected = [u for u in range(n) if 2 * sum(xs[(u + j) % n] for j in range(width)) == width]
                self.assertEqual(fc.fair_ring_starts(xs, width), expected)

    def test_half_horizon_by_cutting_equals_separate_enumeration(self):
        """[進め方の照合] L 枚を一度並べて半分に切った集計が、L/2 枚を別に全列挙した集計と同じ。"""
        for alpha, n in ((GOLDEN, 10), (rational(1, 6), 4), (SILVER, 8), (rational(2, 7), 12)):
            for length in (4, 8, 16):
                long_laws = fc.future_laws(alpha, n, length)
                short_laws = fc.future_laws(alpha, n, length // 2)
                self.assertEqual(fc.distinct_future_laws(long_laws, length // 2), fc.distinct_future_laws(short_laws, length // 2))

    def test_closed_forms_equal_enumeration(self):
        """[進め方の照合] 閉じた式（列の数、列の全体のrisk、face）が、全列挙の値と同じ。"""
        for alpha in self.ALPHAS:
            for n in (2, 4, 6, 10, 14):
                pieces = fc.rotation_pieces(alpha, n + 1)
                histories = fc.merge_histories(pieces, n, Q(0, 0, 1, alpha.d))
                self.assertEqual(len(histories), fc.history_count_closed_form(alpha, n))
                risk = fc.partition_risk(histories, Q(0, 0, 1, alpha.d))
                self.assertEqual(risk, fc.full_history_closed_form(alpha, n), (alpha, n))
        self.assertEqual(fc.full_history_closed_form(rational(1, 7), 4), rational(1, 14))
        self.assertEqual(fc.full_history_closed_form(GOLDEN, 1), GOLDEN * 2 * (1 - GOLDEN * 2))  # R_H(1)=β(1-β)


class NegativeControlTests(unittest.TestCase):
    def test_checks_and_class_counts(self):
        """[負の対照] n=4,8,10 で、五つの check が真。区分の数は C が 3^h、BC が 4·3^(h-1)。"""
        expected = {4: ("9", "12"), 8: ("81", "108"), 10: ("243", "324")}
        for n, (c, bc) in expected.items():
            result, _ = fc.iid_result({"family": "iid_control", "label": "i", "split": "exploration", "n": n})
            self.assertEqual(result["checks"], {name: True for name in fc.IID_CHECKS})
            self.assertEqual(result["atoms"], str(2 ** (n + 1)))
            self.assertEqual((result["predictors"]["C"]["classes"], result["predictors"]["BC"]["classes"]), (c, bc))
            self.assertEqual(result["predictors"]["full_history"]["classes"], str(2**n))
            for entry in result["predictors"].values():
                self.assertEqual((entry["all_half"], entry["brier"]), (True, {"den": "4", "num": "1"}))
        four = fc.iid_result({"family": "iid_control", "label": "i", "split": "exploration", "n": 4})[0]["predictors"]
        self.assertEqual({name: four[name]["classes"] for name in ("BZ", "BS", "BG", "BV", "BVC", "count_face", "run")},
                         {"BZ": "6", "BS": "4", "BG": "12", "BV": "12", "BVC": "16", "count_face": "8", "run": "8"})
        self.assertEqual(sorted(four), sorted(["face", "count", "count_face", "run", "markov_1", "markov_2", "markov_3",
                                               "BV", "C", "BC", "BVC", "BZ", "BS", "BG", "full_history"]))

    def test_leaked_next_coin_is_detected(self):
        """[負の対照] 特徴に x_n を混ぜた版を作ると、every_bucket_exactly_half が false になる。"""
        n = 4

        def leaking_atoms():
            for xs in itertools.product((0, 1), repeat=n):
                for nxt in (0, 1):
                    yield xs[1:] + (nxt,), nxt  # 特徴が、x_1..x_n を見てしまう

        result, _ = fc.iid_result({"family": "iid_control", "label": "i", "split": "exploration", "n": n}, atoms=leaking_atoms())
        self.assertEqual(result["checks"]["all_prefixes_kept"], True)
        self.assertEqual(result["checks"]["every_bucket_exactly_half"], False)
        self.assertEqual(result["checks"]["every_risk_is_quarter"], False)
        self.assertEqual(result["predictors"]["face"]["brier"], {"den": "1", "num": "0"})

    def test_dropped_prefixes_are_detected(self):
        """[負の対照] 列を捨てると、all_prefixes_kept が false になる。"""
        atoms = [(xs, nxt) for xs in itertools.product((0, 1), repeat=4) if sum(xs) % 2 == 0 for nxt in (0, 1)]
        result, _ = fc.iid_result({"family": "iid_control", "label": "i", "split": "exploration", "n": 4}, atoms=atoms)
        self.assertEqual(result["checks"]["all_prefixes_kept"], False)
        self.assertEqual(result["checks"]["iid_class_counts_match"], False)


class ProvedValueTests(unittest.TestCase):
    def test_cyclic_necklace_family(self):
        """[証明済みの値] k=1..6 で、R(face)=(2k-1)/(4k²)、Z_n は (k-φ) mod 2k の一点、cyclic_* が true。"""
        for k in range(1, 7):
            alpha, n = rational(1, 4 * k), 4 * k
            result = result_of(alpha, n)
            self.assertEqual(result["enumeration"]["histories"], str(4 * k))
            self.assertEqual(result["predictors"]["face"]["brier"], exact(F(2 * k - 1, 4 * k * k)))
            for name in ("BZ", "BS", "C", "BC", "run", "full_history"):
                self.assertEqual(result["predictors"][name]["brier"], exact(0), (k, name))
            self.assertEqual(result["predictors"]["BV"]["brier"], result["predictors"]["face"]["brier"])
            self.assertEqual(result["predictors"]["BV"]["classes"], "2")
            self.assertEqual((result["checks"]["cyclic_reproduction"], result["checks"]["cyclic_fingerprint_correspondence"]), (True, True))
            self.assertEqual((result["derived"]["eta"], result["gap"]["condition"]), (exact(F(1, 2)), True))
            pieces = fc.rotation_pieces(alpha, n)
            self.assertEqual(len(pieces), 4 * k)
            for left, _, bits in pieces:
                phase = (left * (4 * k)).floor()  # φ=⌊4kΦ⌋
                f = fc.features(fc.bits_to_seq(bits, n))
                self.assertEqual(f["Z"], ((k - phase) % (2 * k),))
                self.assertEqual(f["T"], 2 * k)


class ChecksAreNotVacuousTests(unittest.TestCase):
    def test_closed_forms_with_another_alpha(self):
        """[check が形だけでないこと] 閉じた式にだけ別の α（1/7）を渡すと、方法Fと照合する check が false になる。"""
        result = result_of(rational(1, 6), 4, closed_alpha=rational(1, 7))
        self.assertEqual(result["closed_forms"]["face"], exact(F(10, 49)))
        self.assertEqual(result["predictors"]["face"]["brier"], exact(F(2, 9)))
        self.assertEqual(result["closed_forms"]["full_history"], exact(F(1, 14)))
        for name in ("face_risk_closed_form", "full_history_risk_closed_form", "zero_probability_closed_form",
                     "class_counts_match", "history_count_matches", "gap_condition_matches_bijection"):
            self.assertEqual(result["checks"][name], False, name)
        self.assertEqual(result_of(rational(1, 6), 4)["checks"]["face_risk_closed_form"], True)

    def test_gap_with_another_h(self):
        """[check が形だけでないこと] すき間を h+1 で計算すると、zero_probability_closed_form が false になる。"""
        result = result_of(GOLDEN, 8, gap_h=5)
        self.assertEqual((result["gap"]["long_gaps"], result["enumeration"]["zero_histories"]), ("8", "0"))
        for name in ("zero_probability_closed_form", "class_counts_match", "gap_condition_matches_bijection"):
            self.assertEqual(result["checks"][name], False, name)

    def test_swapped_arcs(self):
        """[check が形だけでないこと] 弧の規則に A_+ と A_- を入れ替えて渡すと、arc_rule_matches が false になる。"""
        for alpha, n in ((rational(1, 6), 4), (GOLDEN, 10), (rational(1, 4), 4)):
            self.assertEqual(result_of(alpha, n, swap_arcs=True)["checks"]["arc_rule_matches"], False)
            self.assertEqual(result_of(alpha, n)["checks"]["arc_rule_matches"], True)

    def test_enumeration_guards(self):
        """[check が形だけでないこと] 全列挙は、反転の前の値が期待と違えば止まる。"""
        with self.assertRaises(AssertionError):
            fc._flip(0b01, [(0, 1)])
        self.assertEqual(fc._flip(0b01, [(0, 0), (1, 1)]), 0b10)


class PropositionsWithoutChecksTests(unittest.TestCase):
    def test_first_nearly_fair_cut_bound_and_complement(self):
        """[check の無い命題] F1 の6: 2s*≥|d(0)|-1。F1 の5: 補数で D_n の符号が変わり、Z_n が変わらない。F1 の2。"""
        for n in (4, 8, 10, 12):
            for xs in itertools.product((0, 1), repeat=n):
                f = fc.features(xs)
                self.assertGreaterEqual(2 * f["s_star"], abs(f["d"][0]) - 1)
                g = fc.features(tuple(1 - v for v in xs))
                self.assertEqual(g["D"], tuple(-v for v in f["D"]))
                self.assertEqual((g["Z"], g["s_star"]), (f["Z"], f["s_star"]))
                self.assertTrue(f["Z"])
                if f["T"] % 2 == 0:
                    self.assertIn(0, f["D"])
                else:
                    self.assertTrue(any(abs(v) == 1 for v in f["D"]))

    def test_gap_condition_needs_wide_half_turn(self):
        """[check の無い命題] F4 の6: μ_h=0 なら 2h·η_h≥1。"""
        alphas = [rational(p, q) for p, q in SMALL_RATIONALS] + [GOLDEN, SILVER, SILVER4]
        for alpha in alphas:
            for h in range(1, 31):
                if fc.gap_summary(alpha, h)["condition"]:
                    self.assertTrue(fc.half_turn(alpha, h)[1] * (2 * h) >= 1, (alpha, h))


class OrderingTests(unittest.TestCase):
    def test_tables_are_sorted_by_key_bytes(self):
        """[並び] count の表は c=10 を c=2 より前に置く。run の r=10、BV の c20=10 も同じ。状態の表は history の昇順。"""
        result = result_of(rational(1, 60), 20)
        for name in ("count", "count_face", "run", "BV", "markov_5"):
            keys = [row["key"] for row in result["predictors"][name]["table"]]
            self.assertEqual(keys, sorted(keys), name)
        count = [row["key"] for row in result["predictors"]["count"]["table"]]
        self.assertEqual(count[:5], ["c=0", "c=1", "c=10", "c=11", "c=12"])
        self.assertLess(count.index("c=10"), count.index("c=2"))
        run = [row["key"] for row in result["predictors"]["run"]["table"]]
        self.assertLess(run.index("B=0|r=10"), run.index("B=0|r=2"))
        bv = [row["key"] for row in result["predictors"]["BV"]["table"]]
        self.assertLess(bv.index("B=1|c20=10|c21=10"), bv.index("B=1|c20=2|c21=2"))
        histories = [row["history"] for row in result["state"]["table"]]
        self.assertEqual(histories, sorted(histories))
        self.assertTrue(any(value.startswith("-") for row in result["state"]["table"] for value in row["D"]))


class SelectHoldoutTests(unittest.TestCase):
    def test_strata_sizes(self):
        """[select-holdout] 層ごとの候補の数（採用案の「設計の変更」の後の数。合計148,836）と、(d,c) が380組。"""
        strata = fc.holdout_strata()
        self.assertEqual({name: len(cases) for name, cases in strata.items()}, STRATA_SIZES)
        labels = [entry["label"] for cases in strata.values() for entry in cases]
        self.assertEqual((len(labels), len(set(labels))), (148836, 148836))
        pairs = {(entry["alpha"]["d"], entry["alpha"]["b"]["den"]) for entry in strata["fc-irr-large"]}
        self.assertEqual(len(pairs), 380)
        for removed in ("rot-irr:d=95:c=4:n=42", "rot-irr:d=34:c=5:n=78", "rot-irr:d=149:c=3:n=314", "rot-rat:p=1:q=192:n=48",
                        "rot-rat:p=1:q=192:n=94", "rot-rat:p=1:q=192:n=194", "rot-rat:p=1:q=192:n=384", "rot-rat:p=1:q=192:n=386",
                        "rot-rat:p=1:q=104:n=104", "rot-cyc:k=116", "rot-rat:p=1:q=192:n=192"):
            self.assertNotIn(removed, labels)
        self.assertIn("rot-rat:p=1:q=102:n=102", labels)  # p=1、n=q でも、q が4の倍数でなければ候補に残る
        self.assertTrue(all(int(entry["n"]) % 2 == 0 for cases in strata.values() for entry in cases))
        registered = {entry["label"] for entry in json.loads(REGISTERED.read_text(encoding="utf-8"))["cases"]}
        self.assertEqual(registered & set(labels), set())

    def test_selection_is_deterministic_and_matches_reference(self):
        """[select-holdout] でたらめな種二つで、標準出力のSHA-256が採用案の値。22件。層の順。出力はそのまま入力になる。"""
        for seed, expected in SELECT_STDOUT_SHA256.items():
            code, out, _ = run_main(["select-holdout", "--seed", seed])
            self.assertEqual(code, 0)
            self.assertEqual(hashlib.sha256(out.encode("ascii")).hexdigest(), expected)
            self.assertEqual(run_main(["select-holdout", "--seed", seed])[1], out)
            selected = json.loads(out)
            self.assertEqual(sorted(selected), ["cases", "schemaVersion"])
            self.assertEqual(len(selected["cases"]), 22)
            self.assertTrue(all(entry["split"] == "holdout" for entry in selected["cases"]))
            prefixes = [entry["label"].split(":")[0] for entry in selected["cases"]]
            self.assertEqual(prefixes, ["rot-irr"] * 12 + ["rot-cyc"] * 2 + ["rot-rat"] * 7 + ["iid-fc"])
            # 選ばれた条件は計算しない。入力の検査だけを通す
            parsed = fc.parse_request(out)
            self.assertEqual([entry["label"] for entry in parsed], [entry["label"] for entry in selected["cases"]])

    def test_selection_rule(self):
        """[select-holdout] 層の中は sha256(種 + ":" + ラベル) の昇順で、決めた件数をとる。"""
        seed = hashlib.sha256(b"fair-cut test seed").hexdigest()
        strata = fc.holdout_strata()
        selected = fc.select_holdout(seed)["cases"]
        position = 0
        for name, size in fc.HOLDOUT_SIZES:
            ranked = sorted(strata[name], key=lambda entry: hashlib.sha256((seed + ":" + entry["label"]).encode()).hexdigest())
            self.assertEqual(selected[position:position + size], ranked[:size], name)
            position += size
        self.assertEqual(position, 22)

    def test_candidate_alpha_forms(self):
        """[select-holdout] 候補の alpha の形（rot-irr は a=-⌊√d⌋/c を既約にして b=1/c。rot-cyc は 1/(4k)）。"""
        strata = fc.holdout_strata()
        by_label = {entry["label"]: entry for cases in strata.values() for entry in cases}
        self.assertEqual(by_label["rot-irr:d=10:c=2:n=4"]["alpha"],
                         {"a": {"den": "2", "num": "-3"}, "b": {"den": "2", "num": "1"}, "d": "10"})
        self.assertEqual(by_label["rot-irr:d=17:c=2:n=400"]["alpha"],
                         {"a": {"den": "1", "num": "-2"}, "b": {"den": "2", "num": "1"}, "d": "17"})
        self.assertNotIn("rot-irr:d=17:c=4:n=400", by_label)  # α=(√17-4)/4 < 1/20 は族に入らない
        self.assertEqual(by_label["rot-cyc:k=100"], {"alpha": {"a": {"den": "400", "num": "1"}, "b": {"den": "1", "num": "0"}, "d": "1"},
                                                      "family": "rotation", "label": "rot-cyc:k=100", "n": "400", "split": "holdout"})
        self.assertEqual(by_label["iid-fc:n=18"], {"family": "iid_control", "label": "iid-fc:n=18", "n": "18", "split": "holdout"})
        self.assertEqual(sorted(entry["label"] for entry in strata["iid-fc"]), ["iid-fc:n=18", "iid-fc:n=20"])


class CommandTests(unittest.TestCase):
    def test_exit_code_one_writes_whole_output(self):
        """[コマンド] 終了コード1: 探す範囲を2にして α=1/6、n=4 を計算すると、horizon が "not_found" で、出力は全部書かれる。"""
        result = result_of(rational(1, 6), 4, horizon_limit=2)
        self.assertEqual(result["minimality"]["horizon"], "not_found")
        self.assertEqual(result["checks"]["future_partition_separates_states"], False)
        self.assertEqual(result["checks"]["future_laws_brute_force_agrees"], "not_applicable")
        self.assertEqual([name for name, value in result["checks"].items() if value is False], ["future_partition_separates_states"])

        def short_search(entry):
            return fc.rotation_result(entry, horizon_limit=2) if entry["family"] == "rotation" else fc.iid_result(entry)

        with mock.patch.object(fc, "compute_case", side_effect=short_search):
            code, out, err = run_request_file({"cases": MATCH_CASES, "schemaVersion": "1"})
        self.assertEqual((code, err), (1, ""))
        document = json.loads(out)
        self.assertEqual(len(document["results"]), 4)
        self.assertEqual(document["results_sha256"], fc.digest(document["results"]))
        self.assertEqual(document["results"][1]["minimality"]["horizon"], "not_found")

    def test_write_and_check_artifact(self):
        """[コマンド] write-artifact が書いたファイルを check-artifact が通す。書き換えたファイルは終了コード1。"""
        with tempfile.TemporaryDirectory() as folder:
            request = Path(folder) / "request.json"
            artifact = Path(folder) / "artifact.json"
            request.write_text(json.dumps({"cases": MATCH_CASES, "schemaVersion": "1"}), encoding="utf-8")
            code, out, _ = run_main(["write-artifact", "--request", str(request), "--path", str(artifact)])
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(out), {"cases": "4", "false_checks": False, "results_sha256": MATCH_RESULTS_SHA256})
            raw = artifact.read_bytes()
            self.assertTrue(raw.endswith(b"}\n") and all(byte < 128 for byte in raw))
            stored = json.loads(raw)
            self.assertEqual(sorted(stored), ["meta", "results", "results_sha256", "schemaVersion"])
            self.assertEqual(stored["results_sha256"], MATCH_RESULTS_SHA256)
            self.assertEqual(raw.decode("ascii"), fc.canonical(stored) + "\n")
            display = stored["meta"]["display"]["cases"]
            self.assertEqual(display["rot-rat:p=1:q=6:n=4"]["brier"]["face"], "0.2222222222")
            self.assertEqual(display["rot-alg:d=5:a=3/2:b=-1/2:n=2"]["brier"]["face"], "0.1803398875")
            self.assertEqual(display["iid-fc:n=4"]["log_bits"]["face"], "1.0000000000")
            code, out, _ = run_main(["check-artifact", "--request", str(request), "--path", str(artifact)])
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(out)["results_match"], True)
            stored["results"][0]["n"] = "6"
            artifact.write_text(json.dumps(stored), encoding="utf-8")
            code, out, _ = run_main(["check-artifact", "--request", str(request), "--path", str(artifact)])
            self.assertEqual(code, 1)
            self.assertEqual(json.loads(out)["results_match"], False)
            artifact.write_text("[]", encoding="utf-8")
            self.assertEqual(run_main(["check-artifact", "--request", str(request), "--path", str(artifact)])[0], 2)

    def test_isolated_process(self):
        """[コマンド] python3 -I で呼んで、照合点の四件の標準出力のSHA-256が、提案の値になる。終了コード0と2。"""
        environment = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        with tempfile.TemporaryDirectory() as folder:
            request = Path(folder) / "request.json"
            request.write_text(json.dumps({"cases": MATCH_CASES, "schemaVersion": "1"}), encoding="utf-8")
            done = subprocess.run([sys.executable, "-I", str(SCRIPT), "run", "--request", str(request)],
                                  capture_output=True, env=environment, cwd=folder)
            self.assertEqual((done.returncode, done.stderr), (0, b""))
            self.assertEqual(hashlib.sha256(done.stdout).hexdigest(), MATCH_STDOUT_SHA256)
            request.write_text(json.dumps({"cases": [dict(MATCH_CASES[0], n="5")], "schemaVersion": "1"}), encoding="utf-8")
            done = subprocess.run([sys.executable, "-I", str(SCRIPT), "run", "--request", str(request)],
                                  capture_output=True, env=environment, cwd=folder)
            self.assertEqual((done.returncode, done.stdout), (2, b""))
            self.assertEqual(done.stderr.count(b"\n"), 1)

    def test_decimal_display(self):
        """[コマンド] 表示用の小数は、厳密な値を整数の計算だけで四捨五入した文字列。"""
        self.assertEqual(fc.decimal_string(Q(-11, 5, 1, 5)), "0.1803398875")
        self.assertEqual(fc.decimal_string(Fraction(1, 4)), "0.2500000000")
        self.assertEqual(fc.decimal_string(Fraction(-1, 3), 4), "-0.3333")
        self.assertEqual(fc.decimal_string(Q(0, 1, 1, 2), 12), "1.414213562373")
        self.assertEqual(fc.decimal_string(Q(5, 0, 1, 1), 2), "5.00")


def load_tests(loader, standard_tests, pattern):
    """照合点の群（四件のバイトと、探索の31件）を最初に走らせる。ほかの群は、このファイルに書いた順に走らせる。"""
    cases = [value for value in globals().values() if isinstance(value, type) and issubclass(value, unittest.TestCase)]
    cases.sort(key=lambda case: case is not MatchingPointTests)
    suite = unittest.TestSuite()
    for case in cases:
        suite.addTests(loader.loadTestsFromTestCase(case))
    return suite


if __name__ == "__main__":
    unittest.main()
