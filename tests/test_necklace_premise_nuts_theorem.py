"""ネックレス前提形ナッツ定理の実装A（experiments/necklace_premise_nuts_theorem.py）のtest。

群の名前は、Design Contract の9.5節、採用案の2.7節、提案Aの5.1節に従い、class の名前と説明に書く。
実装B（Node）の成果物は読まない。照合の相手は、Design Contract と採用案の式、二つの提案の照合点、
このファイルの中に書いた「定義どおりの計算」と「素朴な再計算」である。

計算する条件は、登録した探索の53件、採用案の照合点、設計と二つの提案が期待値として挙げた条件、
登録にも候補にも無い小さい条件だけである。validation の条件、封印の後の候補、封印の前の照合の条件は計算しない。
"""

from __future__ import annotations

import contextlib
import hashlib
import importlib.util
import inspect
import io
import itertools
import json
import math
import random
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "experiments" / "necklace_premise_nuts_theorem.py"
REGISTERED = ROOT / "tasks" / "necklace-premise-nuts-theorem-20261125" / "checks" / "registered-request.json"
CONFORMANCE = ROOT / "tasks" / "necklace-premise-nuts-theorem-20261125" / "checks" / "conformance-request.json"

# 実装は一つのファイルで閉じているので、場所で指定して読み込む。
_spec = importlib.util.spec_from_file_location("necklace_premise_nuts_theorem", SCRIPT)
npt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(npt)

F = Fraction
Quad = npt.Quad
ADDED_CHECKS = ("short_extension_forces_balanced_prefix", "window_difference_within_short_bound", "stabilization_matches_formula")
ADDED_CLOSED_FORMS = ("short_room", "short_window_bound", "stabilization")


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def fr(value) -> dict:
    value = F(value)
    return {"num": str(value.numerator), "den": str(value.denominator)}


def iid_case(n: int, split: str = "exploration") -> dict:
    return {"family": "iid_control", "label": f"iid-np:n={n}", "split": split, "n": str(n)}


def cf_case(deviation: int, n: int, length: int, split: str = "exploration") -> dict:
    return {"family": "words", "label": f"cf:C={deviation}:n={n}:M={length}", "split": split,
            "C": str(deviation), "n": str(n), "M": str(length)}


def rat_case(p: int, q: int, n: int, label: str = None) -> dict:
    return {"family": "rotation", "label": label or f"mech-rat:p={p}:q={q}:n={n}", "split": "exploration",
            "slope": {"d": "1", "a": fr(F(p, q)), "b": fr(0)}, "n": str(n)}


def alg_case(d: int, a, b, n: int) -> dict:
    a, b = F(a), F(b)
    return {"family": "rotation", "label": f"mech-alg:d={d}:a={a}:b={b}:n={n}", "split": "exploration",
            "slope": {"d": str(d), "a": fr(a), "b": fr(b)}, "n": str(n)}


def unif_case(a, b, n: int) -> dict:
    a, b = F(a), F(b)
    return {"family": "uniform_slope", "label": f"unif:a={a}:b={b}:n={n}", "split": "exploration",
            "a": fr(a), "b": fr(b), "n": str(n)}


def request_text(cases: list) -> str:
    return json.dumps({"schemaVersion": "1", "cases": cases})


def compute(case: dict) -> dict:
    """一件を計算して、正規のJSONを読み直した形（文字列と辞書だけ）で返す。"""
    (parsed,) = npt.parse_request(request_text([case]))
    return json.loads(npt.canonical(npt.compute_case(parsed)))


def one_line(case: dict) -> str:
    (parsed,) = npt.parse_request(request_text([case]))
    return npt.canonical(npt.compute_case(parsed))


def without_added_keys(result: dict) -> dict:
    """採用案の2.2節が words に足した六つを除く（二つの提案が一致した、足す前の形に戻す）。"""
    result = json.loads(json.dumps(result))
    if result["family"] == "words":
        for key in ADDED_CHECKS:
            del result["checks"][key]
        for key in ADDED_CLOSED_FORMS:
            del result["closed_forms"][key]
    return result


def canonical_text(value) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def frac_of(obj: dict) -> Fraction:
    return F(int(obj["num"]), int(obj["den"]))


def run_cli(*args: str, text: str = None) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-I", "-B", str(SCRIPT), *args], input=text, capture_output=True, text=True, check=False)


# --- 定義どおりの、素朴な計算（実装の部品を使わない） -----------------------------------------


def bits(text: str) -> list:
    return [int(ch) for ch in text]


def bits_text(word: int, length: int) -> str:
    """実装が整数で持つ語（y_i がビット i）を、左端が y_0 の文字列に直す。"""
    return format(word, f"0{length}b")[::-1] if length else ""


def all_words(length: int):
    return ("".join(word) for word in itertools.product("01", repeat=length))


def naive_delta(y: list, s: int, half: int) -> int:
    return sum(y[s + half : s + 2 * half]) - sum(y[s : s + half])


def naive_deviation(y: list) -> int:
    return max((abs(naive_delta(y, s, half)) for half in range(1, len(y) // 2 + 1) for s in range(len(y) - 2 * half + 1)), default=0)


def naive_even_form(y: list) -> bool:
    return all(
        naive_delta(y, s, half) == 0
        for half in range(1, len(y) // 2 + 1)
        for s in range(len(y) - 2 * half + 1)
        if sum(y[s : s + 2 * half]) % 2 == 0
    )


def naive_window_difference(y: list) -> int:
    worst = 0
    for size in range(1, len(y) + 1):
        counts = [sum(y[s : s + size]) for s in range(len(y) - size + 1)]
        worst = max(worst, max(counts) - min(counts))
    return worst


def naive_fair_words(deviation: int, length: int) -> set:
    return {word for word in all_words(length) if naive_deviation(bits(word)) <= deviation}


def level_texts(deviation: int, length: int) -> set:
    return {bits_text(word, length) for word in npt.fair_levels(deviation, length)[length]}


def extremal_word(gap: int, margin: int) -> str:
    """V_{L,z} = 0^z 1 0^L 1 0^(L-1) 1 0^(L-2) 1 0^(L-1)（提案Bの2.2節）。"""
    return "0" * margin + "1" + "0" * gap + "1" + "0" * (gap - 1) + "1" + "0" * (gap - 2) + "1" + "0" * (gap - 1)


def has_broken_block_shape(y: list) -> bool:
    """提案Aの補題の形。長さ g >= 2 の塊が t+1 個（t は2以上の偶数）で、1の数が κ-1, κ, …, κ, κ+1 か、その逆。"""
    size = len(y)
    for block in range(2, size // 3 + 1):
        for blocks in range(3, size // block + 1, 2):
            for start in range(size - blocks * block + 1):
                counts = [sum(y[start + i * block : start + (i + 1) * block]) for i in range(blocks)]
                middle = counts[1]
                if any(count != middle for count in counts[1:-1]):
                    continue
                if (counts[0], counts[-1]) in ((middle - 1, middle + 1), (middle + 1, middle - 1)):
                    return True
    return False


def eventually_periodic(head: str, period: str, length: int) -> list:
    text = head + period * (length // len(period) + 1)
    return bits(text[:length])


def naive_rotation_law(slope: Fraction, length: int) -> dict:
    """有理数の傾き p/q の回転の過程の、長さ length の語の法則。位相を (2j+1)/(2q) に置いて、定義から作る。"""
    q, law = slope.denominator, {}
    for j in range(q):
        phase = F(2 * j + 1, 2 * q)
        word = "".join(str(math.floor(slope * (t + 1) + phase) - math.floor(slope * t + phase)) for t in range(length))
        law[word] = law.get(word, 0) + F(1, q)
    return law


def strip_law(a: Fraction, b: Fraction, length: int) -> dict:
    """傾きを、分母 length 以下の分数で帯に分ける素朴な再計算（多角形も台形則も使わない）。

    帯の中では、位相の区切り frac(-tγ)（0 <= t <= length）の順が変わらず、区画の長さは傾きの一次式なので、
    帯の中点の傾きで作った法則に帯の幅を掛けて足せば、厳密な確率になる。
    """
    cuts = sorted({a, b} | {F(p, q) for q in range(1, length + 1) for p in range(q + 1) if a < F(p, q) < b})
    law = {}
    for low, high in zip(cuts, cuts[1:]):
        slope = (low + high) / 2
        points = sorted({(-t * slope) % 1 for t in range(length + 1)}) + [F(1)]
        for left, right in zip(points, points[1:]):
            phase = (left + right) / 2
            word = "".join(str(math.floor(slope * (t + 1) + phase) - math.floor(slope * t + phase)) for t in range(length))
            law[word] = law.get(word, 0) + (right - left) * (high - low) / (b - a)
    return law


def registered_exploration() -> list:
    return [case for case in json.loads(REGISTERED.read_text(encoding="utf-8"))["cases"] if case["split"] == "exploration"]


# 二つの提案が一致した値（採用案の1節、提案Aの2.3節、提案Bの3.3節）。cf の二件は、キーを足す前の形の値である。
CHECKPOINTS = {
    "iid-np:n=4": (iid_case(4), 1243, "75db098ab274cfe0243a9fbcf6c3c506892d2258f85c301405711f0a496cf3eb"),
    "cf:C=1:n=6:M=8": (cf_case(1, 6, 8), 754, "2abfeb7089cc1aa0cba56c5dcf6ceb7d3bb601e088c4474034656e573b76cb88"),
    "cf:C=2:n=4:M=6": (cf_case(2, 4, 6), 750, "7000c18537ba624846a80842f3be110f6bfd7c4c6e8c081ffba25cf96fa63972"),
    "mech-rat:p=2:q=5:n=3": (rat_case(2, 5, 3), 1972, "c0b43fb2bd1a157b617adfd53d248869c96fb59ae7ccb63836129ba6d1aace6c"),
    "mech-cyc:k=1": (rat_case(1, 2, 3, label="mech-cyc:k=1"), 1669, "49a54278484668706ff0a1acd75c0111ecabedfc47f3d30e93be53ec75b2fb68"),
    "unif:a=0:b=1:n=2": (unif_case(0, 1, 2), 3467, "b876589576604f346946746fca6437b2fdbd44d1acd8c0dd6cca1920aadfdc0d"),
}
SIX_RESULTS_SHA256 = "9ea64364528826f883fe11a5e11461eb8c1b8319f87ebd9d79806f6daa90b698"
EXPLORATION_RESULTS_SHA256 = "454ebdd5040e19abb7d4b31994b505de8b3b2e9e87d13ccaca8e712ad41ffc59"
# 片方の提案（提案B）だけの値。キーを足した形の cf の二件と、無理数の小さい条件。
CF_WITH_ADDED_KEYS = {
    "cf:C=1:n=6:M=8": "39f3f49b098b8226f17c245ad0e00764b15a4e1623f0ce3ad70b817acbdd0976",
    "cf:C=2:n=4:M=6": "3b18e86954ca23b2ef28034dccbc5da962aab170976f15a2fdb8174f141b517d",
}
IRRATIONAL_CHECKPOINT = "98441a0191c387a21d5762c7abab7f90bfc0be5b5c5904c9d0eeac3be913a0b5"
# 探索の53件の一件ごとの値（提案Bの3.3節。SHA-256 の先頭16桁。cf は、キーを足す前の形の値）。
EXPLORATION_DIGESTS = dict(
    line.rsplit(" ", 1)
    for line in """iid-np:n=6 dfc35497a927436d
iid-np:n=12 04b1990c51736a71
iid-np:n=16 4d28a896374274c3
cf:C=1:n=5:M=6 878461b8d190f1bc
cf:C=1:n=6:M=8 2abfeb7089cc1aa0
cf:C=1:n=8:M=12 03950d2079e2abcf
cf:C=1:n=12:M=20 a06506e262747358
cf:C=1:n=20:M=26 567dcb78b496218e
cf:C=1:n=20:M=36 4c2de46cd96a4fb4
cf:C=1:n=40:M=64 9f191b5829a22b95
cf:C=2:n=6:M=22 e4bd8d1f18693fbb
cf:C=2:n=8:M=22 edb3a3851d77e8b1
cf:C=2:n=10:M=22 48a01c6078265527
cf:C=2:n=12:M=22 ac5a9e35085d51d0
cf:C=3:n=6:M=18 bc7cdc1417364230
cf:C=3:n=8:M=18 482350163a907806
cf:C=3:n=10:M=18 a9d122c9216dbe7f
cf:C=3:n=12:M=18 f52620fce3e34992
mech-alg:d=5:a=3/2:b=-1/2:n=5 bbbc14055ecd45fa
mech-alg:d=5:a=3/2:b=-1/2:n=13 c34cffee89cbede4
mech-alg:d=5:a=3/2:b=-1/2:n=20 cc8bfe12fc66cfc7
mech-alg:d=5:a=3:b=-1:n=7 eff962e29bbfa560
mech-alg:d=5:a=3:b=-1:n=11 c54e78e0d626f235
mech-alg:d=5:a=3:b=-1:n=23 cf5d79536ba7121f
mech-alg:d=2:a=-1:b=1:n=8 fc63ded6fef0544d
mech-alg:d=2:a=-1:b=1:n=13 ba9c4ff96fe1f35a
mech-rat:p=1:q=3:n=5 eb5146459eb2ccff
mech-rat:p=2:q=5:n=8 9b21a7c3699525e5
mech-rat:p=3:q=8:n=13 dc2043c6a103c78c
mech-rat:p=2:q=3:n=7 2a5bb2d8fa85ce1d
mech-rat:p=4:q=5:n=7 7446b0cb6d01ebff
mech-rat:p=1:q=2:n=4 150290a9a0b61a04
mech-rat:p=3:q=7:n=11 f964494904529ef5
mech-rat:p=4:q=7:n=7 f395192c443c28cb
mech-cyc:k=1 49a5427848466870
mech-cyc:k=2 c2898a8203490a60
mech-cyc:k=3 4daba28d7e303fa0
mech-cyc:k=4 5fdec3bb74080965
mech-cyc:k=5 3e0284ff3406b07f
mech-cyc:k=6 eac3850a8f967524
mech-cyc:k=7 16a6dd258be6a3fc
unif:a=0:b=1:n=1 cc80e2e286427ff2
unif:a=0:b=1:n=2 b876589576604f34
unif:a=0:b=1:n=3 5601bd80bf27ca1d
unif:a=0:b=1:n=4 ab3ff0edc434c830
unif:a=0:b=1:n=7 a5407b70b455a1be
unif:a=0:b=1:n=8 8fc2f5cf795e6f66
unif:a=0:b=1:n=11 10f9dc2c77a141e3
unif:a=2/5:b=4/5:n=9 c0ff778db298fdb8
unif:a=1/5:b=1/4:n=9 da216886b5cae829
unif:a=0:b=1/2:n=9 51044bc1802f7fab
unif:a=1/2:b=1:n=9 509cfc27e2ce399e
unif:a=2/5:b=3/5:n=8 26f3375d36677c8a""".splitlines()
)


class T00Checkpoints(unittest.TestCase):
    """[照合点] 二つの提案が一致したバイトを再現する。"""

    def test_four_checkpoints_reproduce_bytes(self):
        for label in ("iid-np:n=4", "mech-rat:p=2:q=5:n=3", "mech-cyc:k=1", "unif:a=0:b=1:n=2"):
            case, size, expected = CHECKPOINTS[label]
            text = one_line(case)
            self.assertEqual((len(text), sha(text)), (size, expected), label)

    def test_cf_checkpoints_before_and_after_the_added_keys(self):
        for label, with_keys in CF_WITH_ADDED_KEYS.items():
            case, size, expected = CHECKPOINTS[label]
            text = one_line(case)
            self.assertEqual(sha(text), with_keys, label)  # 提案Bだけの値（参考）
            stripped = canonical_text(without_added_keys(json.loads(text)))
            self.assertEqual((len(stripped), sha(stripped)), (size, expected), label)  # 二つの提案が一致した値

    def test_six_checkpoints_as_one_run(self):
        results = [without_added_keys(compute(case)) for case, _, _ in CHECKPOINTS.values()]
        self.assertEqual(sha(canonical_text(results)), SIX_RESULTS_SHA256)

    def test_small_irrational_checkpoint(self):
        result = compute(alg_case(5, F(3, 2), F(-1, 2), 2))
        self.assertEqual(sha(canonical_text(result)), IRRATIONAL_CHECKPOINT)
        self.assertEqual([row["word"] for row in result["table"]], ["00", "01", "10"])
        self.assertEqual(result["predictors"]["full_history"]["brier"], {"a": fr(F(-11, 2)), "b": fr(F(5, 2))})

    def test_registered_exploration_reproduces_both_proposals(self):
        cases = registered_exploration()
        self.assertEqual([case["label"] for case in cases], list(EXPLORATION_DIGESTS))
        document = npt.run_request(request_text(cases))
        results = json.loads(npt.canonical(document["results"]))
        tally = npt.check_tally(document["results"])
        self.assertEqual(tally["false"], 0)
        self.assertFalse(npt.has_false_check(document["results"]))
        stripped = [without_added_keys(result) for result in results]
        for result in stripped:
            self.assertEqual(sha(canonical_text(result))[:16], EXPLORATION_DIGESTS[result["label"]], result["label"])
        self.assertEqual(sha(canonical_text(stripped)), EXPLORATION_RESULTS_SHA256)
        self.assertEqual(document["results_sha256"], sha(canonical_text(results)))
        # 足した三つの check は、探索の cf の15件で、適用の条件どおりに真になる。
        for result in results:
            if result["family"] == "words":
                first = result["C"] == "1"
                self.assertEqual(result["checks"]["stabilization_matches_formula"], True if first else "not_applicable")
                self.assertEqual(result["checks"]["short_extension_forces_balanced_prefix"], True if first else "not_applicable")
                self.assertIs(result["checks"]["window_difference_within_short_bound"], True)


class T01Numbers(unittest.TestCase):
    """[数] Q(√d) の符号、床、逆数。浮動小数点を使わないこと。"""

    def test_signs_floors_and_inverse(self):
        self.assertEqual(Quad(1393, -985, 1, 2).sign(), -1)
        self.assertEqual(Quad(-1393, 985, 1, 2).sign(), 1)  # 985√2 - 1393 > 0
        self.assertEqual(Quad(3363, -2378, 1, 2).sign(), 1)
        self.assertEqual(Quad.of(F(3, 2), F(-1, 2), 5).floor(), 0)
        self.assertEqual(Quad(0, -1, 1, 2).floor(), -2)
        self.assertEqual(Quad(1, -1, 2, 5).floor(), -1)
        self.assertEqual(Quad(-(10**40), 10**40, 7, 2).floor(), 591733660532992926859555320299568683670)
        self.assertEqual(Quad.of(F(3, 2), F(-1, 2), 5).inverse(), Quad.of(F(3, 2), F(1, 2), 5))
        self.assertEqual(Quad(0, 0, 5, 3).sign(), 0)
        self.assertEqual(Quad(6, 0, 4, 1), F(3, 2))

    def test_order_is_exact_near_ties(self):
        near = Quad(1393, -985, 1, 2)  # 約 -0.00036
        self.assertTrue(near < 0 < -near)
        self.assertEqual(sorted([Quad(1, 0, 2, 2), Quad(0, 1, 2, 2), Quad(-1, 1, 1, 2)]), [Quad(-1, 1, 1, 2), Quad(1, 0, 2, 2), Quad(0, 1, 2, 2)])
        self.assertEqual(Quad(-1, 1, 1, 2).frac(), Quad(-1, 1, 1, 2))
        self.assertEqual(Quad(-3, -2, 1, 2).frac(), Quad(3, -2, 1, 2))  # -3-2√2 = -6 + (3-2√2)

    def test_floors_along_matches_single_floors(self):
        for step, start in ((Quad(3, -1, 1, 5), Quad(-7, 3, 5, 5)), (Quad(-2, 0, 5, 1), Quad(1, 0, 3, 1)), (Quad(-1, 1, 1, 2), Quad(5, -3, 7, 2))):
            expected = [(start + step.scaled(t)).floor() for t in range(40)]
            self.assertEqual(npt.floors_along(step, start, 40), expected)

    def test_canonical_rejects_floats(self):
        with self.assertRaises(TypeError):
            npt.canonical({"x": 0.5})
        self.assertEqual(npt.canonical({"b": F(2, 4), "a": 3, "c": [True, "x"]}), '{"a":"3","b":{"den":"2","num":"1"},"c":[true,"x"]}')

    def test_results_hold_no_float_and_no_null(self):
        def walk(value):
            self.assertNotIsInstance(value, float)
            self.assertIsNotNone(value)
            if isinstance(value, dict):
                for item in value.values():
                    walk(item)
            elif isinstance(value, list):
                for item in value:
                    walk(item)
            elif not isinstance(value, bool):
                self.assertIsInstance(value, str)

        for case, _, _ in CHECKPOINTS.values():
            walk(compute(case))

    def test_display_decimal(self):
        self.assertEqual(npt.decimal(F(1, 3)), "0.3333333333")
        self.assertEqual(npt.decimal(F(2, 3)), "0.6666666667")
        self.assertEqual(npt.decimal(F(-1, 8), 2), "-0.13")
        self.assertEqual(npt.quad_decimal(Quad(47, -21, 1, 5)), "0.0425724725")

    def test_counting_formulas(self):
        self.assertEqual([npt.balanced_count(n) for n in range(1, 9)], [2, 4, 8, 14, 24, 36, 54, 76])
        self.assertEqual([npt.undetermined_count(n) for n in range(1, 8)], [2, 4, 6, 10, 12, 18, 22])
        for n in range(1, 40):
            self.assertEqual(npt.balanced_count(n + 1) - npt.balanced_count(n), npt.undetermined_count(n))
            self.assertEqual(npt.interval_word_count(F(0), F(1), n), npt.balanced_count(n))
            self.assertEqual(npt.interval_undetermined_count(F(0), F(1), n), npt.undetermined_count(n))
            a, b = F(3, 17), F(11, 23)
            self.assertEqual(npt.interval_word_count(a, b, n + 1) - npt.interval_word_count(a, b, n), npt.interval_undetermined_count(a, b, n))
        self.assertEqual(npt.coprime_count(F(1, 3), F(2, 3), 3), 0)  # 端は含まない
        self.assertEqual(npt.coprime_count(F(0), F(1, 2), 5), 2)
        self.assertEqual([npt.ceil_log2(value) for value in (1, 2, 3, 4, 5, 8, 9)], [0, 1, 2, 2, 3, 3, 4])


class T02Identities(unittest.TestCase):
    """[恒等式] K0 の3、4、5（二倍の恒等式）と、K1 の帰納法の一歩。"""

    @staticmethod
    def delta(S, s, half):
        return S[s + 2 * half] - 2 * S[s + half] + S[s]

    @staticmethod
    def mu(S, i, size, shift):
        return (S[i + shift + size] - S[i + shift]) - (S[i + size] - S[i])

    @classmethod
    def identities_hold(cls, S) -> bool:
        total = len(S) - 1
        delta, mu = cls.delta, cls.mu
        for i in range(total):
            for size in range(1, total - i):
                for shift in range(1, total - i - size + 1):
                    value = mu(S, i, size, shift)
                    if value != S[i + size + shift] - S[i + shift] - S[i + size] + S[i] or value != mu(S, i, shift, size):
                        return False  # K0 の1。L と D を入れ替えても同じ
                    small, large, end = min(size, shift), max(size, shift), i + size + shift
                    if size == shift:
                        if value != delta(S, i, size):  # K0 の2
                            return False
                        continue
                    if i + 2 * large <= total and 2 * value != (
                        delta(S, i, size) + delta(S, i, shift) - delta(S, i + 2 * small, large - small)
                    ):
                        return False  # K0 の3
                    if end - 2 * large >= 0 and 2 * value != (
                        delta(S, end - 2 * size, size) + delta(S, end - 2 * shift, shift) - delta(S, end - 2 * large, large - small)
                    ):
                        return False  # K0 の4（鏡像）
                    if mu(S, i, 2 * small, large - small) != 2 * value - delta(S, i, small) - delta(S, i + large - small, small):
                        return False  # K0 の5（二倍の恒等式）。余地は要らない
        return True

    def test_identities_for_arbitrary_integer_sequences(self):
        rng = random.Random(20261126)
        for _ in range(40):
            self.assertTrue(self.identities_hold([rng.randint(-50, 50) for _ in range(15)]))

    def test_identities_for_all_binary_words_of_length_twelve(self):
        # 長さ12の語の先頭は、長さ12以下の全ての語を尽くす。
        for word in all_words(12):
            self.assertTrue(self.identities_hold(npt.text_sums(word)), word)

    def test_mu_is_bounded_by_the_shorter_of_window_and_shift(self):
        for word in all_words(10):
            S = npt.text_sums(word)
            for i in range(10):
                for size in range(1, 10 - i):
                    for shift in range(1, 10 - i - size + 1):
                        self.assertLessEqual(abs(self.mu(S, i, size, shift)), min(size, shift))

    def test_k1_parity_and_induction_step(self):
        for word in all_words(12):
            y, S = bits(word), npt.text_sums(word)
            for half in range(1, 7):
                for s in range(12 - 2 * half + 1):
                    value = self.delta(S, s, half)
                    self.assertEqual((value - (S[s + 2 * half] - S[s])) % 2, 0)  # Δ と c(s,2L) は偶奇が同じ
                    if half >= 2:
                        self.assertEqual(self.delta(S, s + 1, half - 1), value + y[s] - y[s + 2 * half - 1])

    def test_central_fair_equals_even_count_form_for_all_short_words(self):
        for length in range(1, 13):
            for word in all_words(length):
                y = bits(word)
                self.assertEqual(naive_deviation(y) <= 1, naive_even_form(y), word)


class T03WordDefinitions(unittest.TestCase):
    """[語の定義] 中央公平、偶数の区間だけの形、balanced を、定義どおりの素朴な計算と比べる。"""

    def test_window_profile_matches_naive_definitions(self):
        for length in range(1, 11):
            for word in all_words(length):
                y = bits(word)
                deviation, even_form, spread, extremes = npt.window_profile(npt.text_sums(word))
                self.assertEqual((deviation, even_form, spread), (naive_deviation(y), naive_even_form(y), naive_window_difference(y)), word)
                self.assertEqual(len(extremes), length)
                self.assertEqual(extremes[0], (min(y), max(y)))
                self.assertEqual(npt.window_difference(npt.text_sums(word)), spread)
                self.assertEqual(npt.central_deviation(npt.text_sums(word)), deviation)

    def test_early_stop_keeps_the_three_verdicts(self):
        for length in (1, 2, 5, 9, 11):
            for word in range(1 << length):
                sums = npt.bits_sums(word, length)
                deviation, even_form, spread, _ = npt.window_profile(sums)
                quick = npt.window_profile(sums, stop_when_all_broken=True)
                self.assertEqual((quick[0] <= 1, quick[1], quick[2] <= 1), (deviation <= 1, even_form, spread <= 1))

    def test_bit_words_read_left_to_right(self):
        self.assertEqual(bits_text(0b0110, 5), "01100")
        self.assertEqual(npt.bits_sums(0b0110, 5), [0, 0, 1, 2, 2, 2])
        self.assertEqual(npt.text_sums("01100"), [0, 0, 1, 2, 2, 2])
        self.assertEqual(npt.bits_sums(0, 0), [0])

    def test_the_two_fair_but_unbalanced_words_of_length_six(self):
        for word in ("001011", "110100"):
            self.assertEqual(naive_deviation(bits(word)), 1)
            self.assertEqual(naive_window_difference(bits(word)), 2)
        unbalanced = {word for word in naive_fair_words(1, 6) if naive_window_difference(bits(word)) > 1}
        self.assertEqual(unbalanced, {"001011", "110100"})
        for length in range(1, 6):  # 長さ5以下では、中央公平な語は全て balanced
            self.assertTrue(all(naive_window_difference(bits(word)) <= 1 for word in naive_fair_words(1, length)))

    def test_fair_word_counts(self):
        npt.fair_levels(1, 15)  # 先に長く並べてあっても、返るのは求めた長さまで
        counts = [len(level) for level in npt.fair_levels(1, 12)]
        self.assertEqual(counts, [1, 2, 4, 8, 14, 24, 38, 58, 78, 108, 146, 194, 238])
        self.assertEqual([len(level) for level in npt.fair_levels(2, 10)][6:], [62, 120, 224, 418, 752])
        self.assertEqual(set(all_words(6)) - level_texts(2, 6), {"000111", "111000"})

    def test_extension_matches_brute_force_over_all_words(self):
        for deviation, top in ((1, 13), (2, 11), (3, 11)):
            for length in range(top + 1):
                self.assertEqual(level_texts(deviation, length), naive_fair_words(deviation, length), (deviation, length))

    def test_reused_levels_equal_a_fresh_enumeration(self):
        npt.fair_levels(1, 18)
        reused = [list(level) for level in npt.fair_levels(1, 14)]
        with mock.patch.object(npt, "_FAIR_LEVELS", {}):
            fresh = [list(level) for level in npt.fair_levels(1, 14)]
        self.assertEqual(reused, fresh)
        before = one_line(cf_case(1, 7, 10))
        with mock.patch.object(npt, "_FAIR_LEVELS", {}), mock.patch.object(npt, "_DOUBLING_OK", {}):
            self.assertEqual(one_line(cf_case(1, 7, 10)), before)

    def test_design_values_for_all_words(self):
        expected = {6: (38, 36, 18, F(19, 32)), 12: (238, 224, 58, F(119, 2048)), 16: (536, 498, 96, F(67, 8192))}
        for n, (fair, balanced, undetermined, probability) in expected.items():
            result = compute(iid_case(n))
            counts = result["counts"]
            self.assertEqual((counts["central_fair"], counts["even_count_form"], counts["balanced"], counts["undetermined"]),
                             (str(fair), str(fair), str(balanced), str(undetermined)))
            self.assertEqual(frac_of(result["p_central_fair"]), probability)
            self.assertEqual(counts["words"], str(2**n))

    def test_doubling_inequality_by_definition(self):
        def holds(S, deviation):  # K3 の3: 全ての始まり s、長さ L、倍率 2^k
            for s in range(len(S) - 1):
                for size in range(1, len(S) - 1 - s):
                    power = 2
                    while s + power * size < len(S):
                        if abs((S[s + power * size] - S[s]) - power * (S[s + size] - S[s])) > deviation * (power - 1):
                            return False
                        power *= 2
            return True

        for deviation in (1, 2, 3):
            for word in level_texts(deviation, 12):
                self.assertTrue(holds(npt.text_sums(word), deviation), word)
            self.assertTrue(all(npt.doubling_holds(deviation, m, npt.fair_levels(deviation, m)[m]) for m in range(1, 13)))
        self.assertFalse(holds(npt.text_sums("0011"), 1))
        with mock.patch.object(npt, "_DOUBLING_OK", {}):
            self.assertFalse(npt.doubling_holds(1, 4, [0b1100]))  # 0011 は S(4) - 2S(2) = 2


class T04Room(unittest.TestCase):
    """[余地] K2 の3（2n-4）、3′（n+⌊n/3⌋）、6（σ(n) と極値の語）、7（崩れ方の形）。"""

    def test_sigma_by_definition(self):
        expected = [1, 2, 3, 4, 5, 8, 9, 9, 12, 13, 14, 16, 17, 18, 20, 21]
        self.assertEqual([npt.sigma(n) for n in range(1, 17)], expected)
        levels = npt.fair_levels(1, 24)
        for n, wanted in zip(range(1, 17), expected):
            mask = (1 << n) - 1

            def all_balanced(m):
                return all(npt.window_difference(npt.bits_sums(word, n)) <= 1 for word in {word & mask for word in levels[m]})

            self.assertTrue(all(all_balanced(m) for m in range(wanted, wanted + 4)), n)
            if wanted > n:
                self.assertFalse(all_balanced(wanted - 1), n)
            result = compute(cf_case(1, n, wanted + 3))
            self.assertEqual((result["stabilization"], result["closed_forms"]["stabilization"]), (str(wanted), str(wanted)))
            self.assertIs(result["checks"]["stabilization_matches_formula"], True)

    def test_room_boundaries(self):
        # n = 10: 2n-5 = 15、2n-4 = 16、n+⌊n/3⌋ = 13
        below, at = compute(cf_case(1, 10, 15)), compute(cf_case(1, 10, 16))
        self.assertEqual(below["checks"]["long_extension_forces_balanced_prefix"], "not_applicable")
        self.assertEqual(below["checks"]["window_difference_within_bound"], "not_applicable")
        self.assertIs(at["checks"]["long_extension_forces_balanced_prefix"], True)
        self.assertIs(at["checks"]["window_difference_within_bound"], True)
        self.assertEqual((at["closed_forms"]["proved_room"], at["closed_forms"]["short_room"], at["closed_forms"]["stabilization"]), ("16", "13", "13"))
        short, shorter = compute(cf_case(1, 10, 13)), compute(cf_case(1, 10, 12))
        self.assertIs(short["checks"]["short_extension_forces_balanced_prefix"], True)
        self.assertEqual(short["stabilization"], "13")
        self.assertEqual(shorter["checks"]["short_extension_forces_balanced_prefix"], "not_applicable")
        self.assertEqual(shorter["checks"]["window_difference_within_short_bound"], "not_applicable")
        self.assertEqual(shorter["stabilization"], "not_found")
        self.assertIs(shorter["checks"]["stabilization_matches_formula"], True)
        self.assertEqual(shorter["prefix_max_window_difference"], "2")
        same = compute(cf_case(1, 7, 7))  # M = n
        self.assertEqual((same["prefix_counts"], same["balanced"], same["stabilization"]), (["58"], "54", "not_found"))
        self.assertEqual(same["checks"]["long_extension_forces_balanced_prefix"], "not_applicable")  # 2n-4 = 10 > 7
        four = compute(cf_case(1, 4, 4))  # n <= 4 では max(n, 2n-4) = n で、余地が無くても適用される
        self.assertIs(four["checks"]["long_extension_forces_balanced_prefix"], True)
        self.assertEqual(four["checks"]["short_extension_forces_balanced_prefix"], "not_applicable")  # n+⌊n/3⌋ = 5 > 4
        self.assertEqual(four["stabilization"], "4")
        self.assertEqual(compute(cf_case(1, 12, 20))["prefix_counts"][:5], ["238", "232", "228", "228", "224"])

    def test_short_words_are_balanced_without_room(self):
        for n in range(1, 6):
            for word in npt.fair_levels(1, n)[n]:
                self.assertLessEqual(npt.window_difference(npt.bits_sums(word, n)), 1)
            self.assertEqual(len(npt.fair_levels(1, n)[n]), npt.balanced_count(n))

    def test_extremal_words(self):
        for gap in range(2, 13):
            for margin in range(gap - 1):
                word = extremal_word(gap, margin)
                self.assertEqual(len(word), 4 * gap + margin)
                self.assertEqual(naive_deviation(bits(word)), 1, word)
                self.assertGreater(naive_deviation(bits(word + "0")), 1, word)  # 右に0を足すと、中央公平でなくなる
            self.assertGreater(naive_deviation(bits(extremal_word(gap, gap - 1))), 1)  # z = L-1 は、中央公平でない
        self.assertEqual(extremal_word(2, 0), "10010110")
        self.assertEqual(naive_window_difference(bits("10010110")), 2)
        self.assertGreater(naive_deviation(bits("010010110")), 1)

    def test_extremal_words_reach_sigma_minus_one(self):
        for n in range(6, 40):
            if n == 8:
                continue
            gap, rest = divmod(n, 3)
            word = extremal_word(gap, rest - 1) if rest else extremal_word(gap, 0)[1:]
            self.assertEqual(len(word), npt.sigma(n) - 1, n)
            self.assertEqual(naive_deviation(bits(word)), 1, n)
            self.assertGreater(naive_window_difference(bits(word[:n])), 1, n)

    def test_broken_prefix_has_the_block_shape(self):
        for length in range(1, 15):
            for word in level_texts(1, length):
                y = bits(word)
                self.assertEqual(has_broken_block_shape(y), naive_window_difference(y) > 1, word)

    def test_block_shape_forces_unbalanced_for_any_word(self):
        for word in all_words(11):
            if has_broken_block_shape(bits(word)):
                self.assertGreater(naive_window_difference(bits(word)), 1, word)

    def test_doubling_step_never_shrinks_a_large_difference(self):
        """K2 の3′の (a)。|μ| >= 2C なら、(m, X) を (2m, X-m) に替えても |μ| は小さくならない。"""
        mu, delta = T02Identities.mu, T02Identities.delta
        for length in (20, 23):  # 中央公平な語（C = 1）で、実際に当たる窓の組
            hits = 0
            for word in npt.fair_levels(1, length)[length]:
                S = npt.bits_sums(word, length)
                for i in range(length):
                    for small in range(1, (length - i) // 3 + 1):
                        for large in range(2 * small + 1, length - i - small + 1):
                            value = mu(S, i, small, large)
                            if abs(value) >= 2:
                                hits += 1
                                self.assertGreaterEqual(abs(mu(S, i, 2 * small, large - small)), abs(value))
            self.assertGreater(hits, 0)
        hits = 0
        for word in all_words(12):  # 任意の語では、二つの区間の中央のずれの大きいほうを C と読む
            S = npt.text_sums(word)
            for i in range(12):
                for small in range(1, (12 - i) // 3 + 1):
                    for large in range(2 * small + 1, 12 - i - small + 1):
                        value = abs(mu(S, i, small, large))
                        local = max(abs(delta(S, i, small)), abs(delta(S, i + large - small, small)))
                        grown = abs(mu(S, i, 2 * small, large - small))
                        if grown < 2 * value - 2 * local or (value >= 2 * local and grown < value):
                            self.fail((word, i, small, large))
                        hits += value >= 2 * local > 0
        self.assertGreater(hits, 1000)

    def test_short_room_statement_by_definition(self):
        """K2 の3′。長さ n+⌊n/3⌋ の、ずれ C までの中央公平な語の先頭 n 個は、窓の差が B_C 以下。"""
        for deviation, top, bound in ((1, 16, 1), (2, 17, 3), (3, 14, 5)):  # 語の長さは、探索の条件の M まで
            for n in range(1, top + 1):
                room = n + n // 3
                heads = {bits_text(word, room)[:n] for word in npt.fair_levels(deviation, room)[room]}
                worst = max(naive_window_difference(bits(head)) for head in heads)
                self.assertLessEqual(worst, bound, (deviation, n))
                self.assertEqual(worst, max(npt.window_difference(npt.text_sums(head)) for head in heads))
                if deviation == 1 and n >= 6 and n != 8:  # 一個短いと、balanced でない先頭が残る（最良性）
                    shorter = {bits_text(word, room - 1)[:n] for word in npt.fair_levels(1, room - 1)[room - 1]}
                    self.assertEqual(max(naive_window_difference(bits(head)) for head in shorter), 2, n)

    def test_window_difference_bounds_for_larger_deviation(self):
        for case in (cf_case(2, 5, 9), cf_case(2, 7, 9), cf_case(3, 5, 9), cf_case(3, 6, 8)):
            result = compute(case)
            deviation, n, length = int(result["C"]), int(result["n"]), int(result["M"])
            self.assertEqual(result["closed_forms"]["short_window_bound"], str({2: 3, 3: 5}[deviation]))
            self.assertEqual(result["closed_forms"]["window_bound"], str({2: 3, 3: 4}[deviation]))
            self.assertEqual(result["checks"]["window_difference_within_short_bound"], True if length >= n + n // 3 else "not_applicable")
            self.assertEqual(result["checks"]["window_difference_within_bound"], True if length >= max(n, 2 * n - 4) else "not_applicable")
            self.assertEqual(result["checks"]["stabilization_matches_formula"], "not_applicable")
        self.assertEqual(compute(cf_case(2, 6, 9))["prefix_max_window_difference"], "2")

    def test_iid_fair_count_bound_from_k13(self):
        counts = [len(level) for level in npt.fair_levels(1, 20)]
        for n in range(4, 21):
            m = n // 2 + 2
            self.assertLessEqual(counts[n], npt.balanced_count(m) * 2 ** (n - m))
            self.assertLessEqual(npt.balanced_count(m), m**3)


class T05InfiniteSequences(unittest.TestCase):
    """[無限の列の有限の面] K4 の二つの列、欠けの数、ずれ2と3の周期の列。"""

    def test_k4_examples_are_fair_balanced_and_have_one_defect(self):
        for head, period, p, q, defect in (("1", "0", 0, 1, 0), ("0100", "10", 1, 2, 2)):
            y = eventually_periodic(head, period, 60)
            for length in range(1, 61):
                deviation, even_form, spread, _ = npt.window_profile(npt.text_sums("".join(map(str, y[:length]))))
                self.assertTrue(deviation <= 1 and even_form and spread <= 1)
            self.assertEqual([n for n in range(60 - q) if sum(y[n : n + q]) != p], [defect])

    def test_k4_examples_are_not_rotation_words(self):
        zero_slope = {"".join(map(str, npt.floor_word(Quad(0, 0, 1, 1), Quad(j, 0, 7, 1), 2))) for j in range(7)}
        self.assertEqual(zero_slope, {"00"})  # 傾き0の回転で作る列は、全部0の列だけ
        self.assertEqual(set(naive_rotation_law(F(1, 2), 4)), {"0101", "1010"})  # 傾き1/2では、交互の列だけ
        self.assertNotIn("0100", naive_rotation_law(F(1, 2), 4))

    def test_eventually_periodic_fair_sequences_have_at_most_one_defect(self):
        seen = {0: 0, 1: 0}
        for head_size in range(6):
            for period_size in range(1, 6):
                reach = head_size + period_size
                for head in all_words(head_size):
                    for period in all_words(period_size):
                        y = eventually_periodic(head, period, 3 * reach)
                        # 周期性から、s < reach、L <= reach の区間が、全部の区間を尽くす。
                        if any(abs(naive_delta(y, s, half)) > 1 for s in range(reach) for half in range(1, reach + 1)):
                            continue
                        slope = F(period.count("1"), period_size)
                        p, q = slope.numerator, slope.denominator
                        defects = [n for n in range(reach) if sum(y[n : n + q]) != p]
                        self.assertLessEqual(len(defects), 1, (head, period))
                        self.assertTrue(all(n < head_size for n in defects), (head, period))
                        seen[len(defects)] += 1
        self.assertGreater(seen[0], 0)
        self.assertGreater(seen[1], 0)

    def test_periodic_sequences_reach_the_window_bound(self):
        for deviation, period in ((2, "000101110011"), (3, "00001011110011")):
            size = len(period)
            y = eventually_periodic("", period, 3 * size)
            deviations = [abs(naive_delta(y, s, half)) for s in range(size) for half in range(1, size + 1)]
            self.assertEqual(max(deviations), deviation)
            spread = max(
                max(sum(y[s : s + width]) for s in range(size)) - min(sum(y[s : s + width]) for s in range(size))
                for width in range(1, size + 1)
            )
            self.assertEqual(spread, 3 * deviation // 2)
            self.assertIn("0" * (deviation + 1), period * 2)
            self.assertIn("1" * (deviation + 1), period * 2)
            first = eventually_periodic("", period, 96)
            self.assertEqual(naive_deviation(first), deviation)
            self.assertEqual(naive_window_difference(first), 3 * deviation // 2)

    def test_fair_periodic_sequences_are_balanced(self):
        for size in range(1, 11):
            for period in all_words(size):
                y = eventually_periodic("", period, 3 * size)
                if all(abs(naive_delta(y, s, half)) <= 1 for s in range(size) for half in range(1, size + 1)):
                    self.assertLessEqual(naive_window_difference(y[: 2 * size]), 1, period)


class T06PairProcess(unittest.TestCase):
    """[組] 組の語と、組の過程（ずれ2までの中央公平で、未来が決まらない対照）。"""

    def test_pair_word_counts_and_formula(self):
        counts = [len(npt.pair_words(n, 0) | npt.pair_words(n, 1)) for n in range(1, 13)]
        self.assertEqual(counts[:6], [2, 4, 6, 10, 14, 22])
        self.assertEqual(counts, [npt.pair_word_formula(n) for n in range(1, 13)])
        for n in range(1, 13):
            self.assertEqual(len(npt.pair_words(n, 0)), 2 ** ((n + 1) // 2))
            self.assertGreaterEqual(len(npt.pair_words(n, 0)), 2 ** (n // 2))

    def test_pair_words_by_definition(self):
        for n in range(1, 11):
            for shift in (0, 1):
                expected = {
                    word for word in all_words(n)
                    if all(word[t] != word[t + 1] for t in range(n - 1) if (t + shift) % 2 == 0)
                }
                self.assertEqual({bits_text(word, n) for word in npt.pair_words(n, shift)}, expected)
                self.assertTrue(all(naive_deviation(bits(word)) <= 2 for word in expected))
                longer = {bits_text(word, n + 2)[:n] for word in npt.pair_words(n + 2, shift)}
                self.assertEqual(longer, expected)  # 組の語は、組の語として先へ伸ばせる

    def test_pair_process_risk_values(self):
        values = [npt.pair_process_risk(n) for n in range(1, 7)]
        self.assertEqual(values, [F(3, 16), F(1, 6), F(5, 32), F(7, 48), F(9, 64), F(13, 96)])
        for n in range(1, 15):
            risk = npt.pair_process_risk(n)
            self.assertGreater(risk, F(1, 8))
            # 値の観察（命題にしない）: 奇数 n = 2j-1 で 1/8 + 2^-(j+3)、偶数 n = 2j で 1/8 + 1/(3·2^(j+2))
            j = (n + 1) // 2
            self.assertEqual(risk, F(1, 8) + (F(1, 2 ** (j + 3)) if n % 2 else F(1, 3 * 2 ** (j + 2))))
        self.assertEqual(npt.pair_process_risk(0), F(1, 4))

    def test_pair_process_is_stationary_and_normalized(self):
        for length in range(1, 11):
            law = npt.pair_process_law(length + 1)
            self.assertEqual(sum(law.values()), 1)
            first, last = {}, {}
            for word, weight in law.items():
                first[word >> 1] = first.get(word >> 1, 0) + weight
                last[word & ((1 << length) - 1)] = last.get(word & ((1 << length) - 1), 0) + weight
            self.assertEqual(first, last)
            self.assertEqual(last, npt.pair_process_law(length))

    def test_knowing_the_shift_gives_exactly_one_eighth(self):
        for n in range(1, 9):
            risk = F(0)
            for shift in (0, 1):
                if (n + shift) % 2 == 0:  # 次の玉は組の一個目で、過去と独立な公平な一枚
                    risk += F(1, 2) * F(1, 4)
            self.assertEqual(risk, F(1, 8))
            self.assertLessEqual(risk, npt.pair_process_risk(n))

    def test_pair_checks_in_the_words_family(self):
        result = compute(cf_case(2, 5, 9))
        self.assertEqual(result["pair"], {"brier": fr(F(9, 64)), "words": "14"})
        self.assertEqual(result["closed_forms"]["pair_words"], "14")
        for name in ("pair_words_are_fair", "prefix_count_at_least_pair_bound", "pair_process_risk_at_least_eighth"):
            self.assertIs(result["checks"][name], True)
        single = compute(cf_case(1, 5, 9))
        self.assertEqual((single["pair"], single["closed_forms"]["pair_words"]), ("not_applicable", "not_applicable"))


class T07Rotation(unittest.TestCase):
    """[回転とコイン] 傾きが既知の回転の過程と、コインに戻す対応。"""

    def test_hand_computed_two_fifths(self):
        slope = Quad(2, 0, 5, 1)
        bounds, words, consistent = npt.rotation_cells(slope, 3)
        self.assertTrue(consistent)
        self.assertEqual(words, ["0010", "0100", "0101", "1001", "1010"])
        self.assertEqual([bound.parts()[0] for bound in bounds], [F(j, 5) for j in range(6)])
        result = compute(rat_case(2, 5, 3))
        self.assertEqual(result["enumeration"]["words"], "4")
        self.assertEqual(result["enumeration"]["undetermined_words"], "1")
        self.assertEqual(result["predictors"]["full_history"]["brier"]["a"], fr(F(1, 10)))
        self.assertEqual(result["predictors"]["none"]["brier"]["a"], fr(F(6, 25)))
        self.assertEqual(result["coin"], {"components": "2", "heads_per_period": ["2", "3"], "words": "8"})

    def test_golden_slope_values(self):
        for n in (5, 7):
            result = compute(alg_case(5, 3, -1, n))
            self.assertEqual(result["predictors"]["full_history"]["brier"], {"a": fr(47), "b": fr(-21)})
            self.assertEqual(result["predictors"]["none"]["brier"], {"a": fr(-11), "b": fr(5)})
            self.assertEqual(result["enumeration"]["words"], str(n + 1))
            self.assertEqual(result["derived"], {"irrational": True, "p_parity": "not_applicable", "q": "infinite"})
            self.assertEqual(result["coin"]["components"], "not_applicable")

    def test_walk_matches_the_definition_in_every_cell(self):
        slopes = [Quad(2, 0, 5, 1), Quad(3, 0, 7, 1), Quad(1, 0, 2, 1), Quad(5, 0, 6, 1), Quad(3, -1, 1, 5), Quad(-1, 1, 1, 2), Quad(3363, -2378, 1, 2)]
        for slope in slopes:
            for n in (1, 2, 5, 9, 16, 30):
                bounds, words, consistent = npt.rotation_cells(slope, n)
                self.assertTrue(consistent)
                self.assertTrue(npt.forms_agree(slope, bounds, words, n))
                self.assertEqual(len(set(words)), len(words))
                for low, high, word in zip(bounds, bounds[1:], words):
                    middle = (low + high).scaled(1, 2)
                    direct = "".join(
                        str((slope.scaled(t + 1) + middle).floor() - (slope.scaled(t) + middle).floor()) for t in range(n + 1)
                    )
                    self.assertEqual(word, direct)

    def test_ceiling_form_differs_exactly_at_a_cut(self):
        slope = Quad(2, 0, 5, 1)
        bounds, words, _ = npt.rotation_cells(slope, 3)
        at_cut = "".join(map(str, npt.ceiling_word(slope, bounds[1], 4)))
        self.assertEqual(at_cut, words[0])  # 切り上げの形は、右端で、左の区画の語になる
        self.assertEqual("".join(map(str, npt.floor_word(slope, bounds[1], 4))), words[1])
        broken = list(words)
        broken[2] = words[3]
        self.assertFalse(npt.forms_agree(slope, bounds, broken, 3))

    def test_rational_law_matches_naive_phases(self):
        for p, q in ((1, 3), (2, 5), (3, 7), (4, 7), (5, 8), (7, 9)):
            for n in (1, q - 2, q - 1, q, q + 3):
                if n < 1:
                    continue
                result = compute(rat_case(p, q, n))
                naive = naive_rotation_law(F(p, q), n)
                self.assertEqual({row["word"]: frac_of(row["w"]["a"]) for row in result["table"]}, naive)
                self.assertEqual(result["enumeration"]["words"], str(min(n + 1, q)))
                self.assertEqual(result["enumeration"]["undetermined_words"], "1" if n + 1 < q else "0")
                self.assertEqual(result["checks"]["rational_phase_single_cycle"], True if n >= q else "not_applicable")
                self.assertEqual(result["derived"]["p_parity"], "odd" if p % 2 else "even")
                self.assertEqual(result["coin"]["components"], "1" if p % 2 else "2")
                self.assertEqual(result["coin"]["heads_per_period"], [str(q)] if p % 2 else [str((q - 1) // 2), str((q + 1) // 2)])
                self.assertEqual(result["coin"]["words"], str(2 * min(n + 1, q)))
                self.assertNotIn(False, result["checks"].values())

    def test_law_is_invariant_under_reversal(self):
        for case in (rat_case(3, 7, 5), rat_case(4, 9, 12), alg_case(5, 3, -1, 9), alg_case(2, -1, 1, 8)):
            table = {row["word"]: (row["w"]["a"], row["w"]["b"]) for row in compute(case)["table"]}
            self.assertEqual({word[::-1]: weight for word, weight in table.items()}, table)

    def test_coin_law_by_definition_on_a_fine_grid(self):
        for p, q, n in ((2, 5, 4), (1, 4, 6), (3, 7, 6), (1, 3, 5)):
            alpha, fine = F(p, 2 * q), 8 * q
            naive = {}
            for j in range(fine):
                phase = F(2 * j + 1, 2 * fine)
                coins = "".join("1" if (phase + t * alpha) % 1 >= F(1, 2) else "0" for t in range(n + 1))
                naive[coins] = naive.get(coins, 0) + F(1, fine)
            law = {coins: weight.parts()[0] for coins, weight in npt.coin_cells(Quad(p, 0, q, 1), n).items()}
            self.assertEqual(law, naive)

    def test_heads_per_period_by_direct_simulation(self):
        for p, q in ((2, 5), (4, 7), (2, 3), (8, 13)):  # 分子が偶数: 成分は二つ
            alpha, heads = F(p, 2 * q), set()
            for j in range(4 * q):
                phase = F(2 * j + 1, 8 * q)
                count = sum(1 for t in range(q) if (phase + t * alpha) % 1 >= F(1, 2))
                self.assertEqual(count, (q + 1) // 2 if (q * phase) % 1 >= F(1, 2) else (q - 1) // 2)
                heads.add(count)
            self.assertEqual(sorted(heads), npt.coin_components(p, q))
        self.assertEqual(npt.coin_components(3, 19), [19])
        self.assertEqual(npt.coin_components(18, 19), [9, 10])  # 整数として昇順（"9" が "10" より前）

    def test_cyclic_check_applies_by_value_not_by_label(self):
        labelled = compute(rat_case(1, 6, 11))  # 周期ネックレスの条件（k = 3）を、mech-rat のラベルで
        self.assertIs(labelled["checks"]["cyclic_family_recovered"], True)
        self.assertEqual(compute(rat_case(1, 6, 10))["checks"]["cyclic_family_recovered"], "not_applicable")
        self.assertEqual(compute(rat_case(1, 5, 9))["checks"]["cyclic_family_recovered"], "not_applicable")
        coins = npt.coin_cells(Quad(1, 0, 6, 1), 11)
        self.assertEqual(set(coins), {("000000111111" * 2)[i : i + 12] for i in range(12)})

    def test_face_necklace_of_rotation_coin_is_not_central_fair(self):
        self.assertIn("0011", npt.coin_cells(Quad(1, 0, 2, 1), 3))  # 周期ネックレスの族の面の列
        self.assertEqual(naive_deviation(bits("0011")), 2)

    def test_table_inline_limit(self):
        inside, outside = compute(alg_case(2, -1, 1, 34)), compute(alg_case(2, -1, 1, 35))
        self.assertTrue(inside["table_inline"])
        self.assertEqual(len(inside["table"]), 35)
        self.assertEqual((outside["table_inline"], outside["table"]), (False, []))
        self.assertEqual(len(outside["table_sha256"]), 64)
        self.assertEqual(inside["table_sha256"], sha(canonical_text(inside["table"])))

    def test_point_insertion_matches_enumeration(self):
        for slope in (Quad(3, -1, 1, 5), Quad(3, 0, 8, 1), Quad(-2, 1, 1, 6)):
            for n in range(1, 25):
                points = sorted({slope.scaled(-t).frac() for t in range(n + 1)}) + [Quad(1, 0, 1, slope.d)]
                fresh = slope.scaled(-(n + 1)).frac()
                if fresh in points:
                    expected = Quad(0, 0, 1, slope.d)
                else:
                    before = max(point for point in points if point < fresh)
                    after = min(point for point in points if point > fresh)
                    expected = (fresh - before) * (after - fresh) * (after - before).inverse()
                self.assertEqual(npt.rotation_history_risk(slope, n), expected)


class T08UniformSlope(unittest.TestCase):
    """[一様] 傾きが一様な場合。方法E（多角形）、方法F（台形則）、素朴な再計算（帯）。"""

    def test_full_family_values(self):
        seven = compute(unif_case(0, 1, 7))
        self.assertEqual([frac_of(value) for value in seven["risk_by_length"]][:6],
                         [F(1, 4), F(1, 4), F(2, 9), F(3, 16), F(31, 200), F(973, 7200)])
        counts = {n: frac_of(compute(unif_case(0, 1, n))["predictors"]["count"]["brier"]) for n in (2, 3, 4)}
        self.assertEqual(counts, {2: F(17, 72), 3: F(7, 32), 4: F(83, 400)})
        self.assertEqual(frac_of(compute(unif_case(0, 1, 3))["enumeration"]["undetermined_probability"]), F(5, 6))
        self.assertEqual(frac_of(seven["enumeration"]["undetermined_probability"]), F(17, 28))
        eleven = compute(unif_case(0, 1, 11))
        self.assertEqual(frac_of(eleven["predictors"]["full_history"]["brier"]), F(10054769, 139708800))
        self.assertEqual(frac_of(eleven["enumeration"]["undetermined_probability"]), F(12979, 27720))
        self.assertEqual(frac_of(compute(unif_case(0, 1, 2))["table"][0]["p"]), F(1, 3))
        for result in (seven, eleven):  # 全域では、語は balanced な語の全部で、次が決まらない語は r(n) 個
            n = int(result["n"])
            self.assertEqual(result["enumeration"]["words"], str(npt.balanced_count(n)))
            self.assertEqual(result["enumeration"]["undetermined_words"], str(npt.undetermined_count(n)))
            self.assertEqual((frac_of(result["predictors"]["last"]["brier"]), frac_of(result["predictors"]["markov_2"]["brier"])), (F(1, 4), F(2, 9)))

    def test_interval_values(self):
        wide, narrow = compute(unif_case(F(2, 5), F(4, 5), 9)), compute(unif_case(F(1, 5), F(1, 4), 9))
        self.assertEqual((wide["enumeration"]["words"], wide["enumeration"]["undetermined_words"]), ("50", "13"))
        self.assertEqual(frac_of(wide["predictors"]["full_history"]["brier"]), F(3453173, 43545600))
        self.assertEqual((narrow["enumeration"]["words"], narrow["enumeration"]["undetermined_words"]), ("11", "2"))
        self.assertEqual(frac_of(narrow["predictors"]["full_history"]["brier"]), F(1, 18))
        self.assertEqual(narrow["checks"]["full_family_baseline_values"], "not_applicable")

    def test_single_bead_with_and_without_the_full_family(self):
        full, part = compute(unif_case(0, 1, 1)), compute(unif_case(F(1, 4), F(3, 4), 1))
        self.assertEqual(frac_of(full["predictors"]["full_history"]["brier"]), F(1, 4))
        self.assertEqual(full["comparisons"][0], {"baseline": "none", "gap": fr(0), "strict": False})
        self.assertEqual(frac_of(part["predictors"]["full_history"]["brier"]), F(3, 16))
        self.assertTrue(part["comparisons"][0]["strict"])
        for result in (full, part):
            self.assertIs(result["checks"]["strict_over_none_matches_theorem"], True)
            self.assertEqual(sorted(result["predictors"]), ["count", "count_last", "full_history", "last", "none", "run"])

    def test_methods_match_the_naive_strip_recomputation(self):
        for a, b, n in ((F(0), F(1), 6), (F(2, 5), F(4, 5), 5), (F(1, 5), F(1, 4), 6), (F(0), F(1, 9), 5), (F(7, 20), F(9, 25), 5), (F(8, 9), F(1), 5)):
            laws = npt.uniform_laws(a, b, n)
            for length in range(1, n + 1):
                naive = strip_law(a, b, length)
                self.assertEqual(laws[length], naive, (a, b, length))
                grid = npt.slope_grid(a, b, length)
                weights = npt.trapezoid_weights(grid)
                for word, weight in naive.items():
                    self.assertEqual(npt.band_integral(npt.text_sums(word), grid, weights) / (b - a), weight)
                self.assertEqual(len(naive), npt.interval_word_count(a, b, length))

    def test_trapezoid_needs_every_denominator_up_to_n(self):
        a, b, n = F(0), F(1), 6
        law = npt.uniform_laws(a, b, n)[n]
        coarse = npt.slope_grid(a, b, n - 1)
        weights = npt.trapezoid_weights(coarse)
        wrong = [word for word, weight in law.items() if npt.band_integral(npt.text_sums(word), coarse, weights) != weight]
        self.assertTrue(wrong)

    def test_zero_probability_words_integrate_to_zero(self):
        grid = npt.slope_grid(F(0), F(1), 6)
        weights = npt.trapezoid_weights(grid)
        self.assertEqual(npt.band_integral(npt.text_sums("001011"), grid, weights), 0)
        self.assertEqual(sum(weights), 1)

    def test_mirror_and_reversal(self):
        flip = str.maketrans("01", "10")
        for a, b, n in ((F(1, 5), F(1, 2), 7), (F(0), F(2, 7), 6), (F(3, 8), F(5, 8), 7)):
            law = npt.uniform_laws(a, b, n)[n]
            mirrored = npt.uniform_laws(1 - b, 1 - a, n)[n]
            self.assertEqual({word.translate(flip): weight for word, weight in law.items()}, mirrored)
            self.assertEqual({word[::-1]: weight for word, weight in law.items()}, law)
        symmetric = npt.uniform_laws(F(3, 8), F(5, 8), 7)[7]
        self.assertEqual({word.translate(flip): weight for word, weight in symmetric.items()}, symmetric)

    def test_keys_and_row_order(self):
        self.assertEqual(npt.uniform_keys("0110111"), {
            "none": "", "last": "y=1", "count": "c=5", "count_last": "c=5|y=1", "run": "y=1|r=3",
            "markov_2": "11", "markov_4": "0111", "markov_7": "0110111",
        })
        result = compute(unif_case(0, 1, 11))
        keys = [row["key"] for row in result["predictors"]["count"]["table"]]
        self.assertEqual(keys, sorted(keys))
        self.assertLess(keys.index("c=10"), keys.index("c=2"))  # バイトの昇順
        self.assertEqual([entry["baseline"] for entry in result["comparisons"]],
                         ["none", "last", "count", "count_last", "run", "markov_2", "markov_4", "markov_7"])
        self.assertEqual((result["table_inline"], result["table"]), (False, []))
        self.assertTrue(compute(unif_case(0, 1, 8))["table_inline"])

    def test_risks_recomputed_from_the_tables(self):
        result = compute(unif_case(F(2, 5), F(3, 5), 6))
        full = frac_of(result["predictors"]["full_history"]["brier"])
        self.assertEqual(sum(frac_of(row["w"]) * frac_of(row["p"]) * (1 - frac_of(row["p"])) for row in result["table"]), full)
        self.assertEqual(frac_of(result["risk_by_length"][-1]), full)
        for name, entry in result["predictors"].items():
            if name == "full_history":
                continue
            rows = entry["table"]
            self.assertEqual(sum(frac_of(row["w"]) for row in rows), 1)
            self.assertEqual(sum(frac_of(row["w"]) * frac_of(row["p"]) * (1 - frac_of(row["p"])) for row in rows), frac_of(entry["brier"]))
            self.assertEqual(entry["classes"], str(len(rows)))
        for entry in result["comparisons"]:
            gap = frac_of(result["predictors"][entry["baseline"]]["brier"]) - full
            self.assertEqual((frac_of(entry["gap"]), entry["strict"]), (gap, gap > 0))

    def test_entropy_bound_ingredients(self):
        for m in range(2, 200):
            self.assertLessEqual(npt.balanced_count(m), m**3)
            self.assertLessEqual(2 * npt.balanced_count(m - 1), m**3)

    def test_individual_sequence_form_of_k10(self):
        for size in range(2, 11):
            words = npt.balanced_words(size)
            self.assertEqual(len(words), npt.balanced_count(size))
            self.assertEqual(words, {word for word in all_words(size) if naive_window_difference(bits(word)) <= 1})
            prefixes = {}
            for word in words:
                for k in range(size + 1):
                    prefixes[word[:k]] = prefixes.get(word[:k], 0) + 1
            for word in words:
                product = F(1)
                for k in range(size):
                    product *= F(prefixes[word[: k + 1]], prefixes[word[:k]])  # q_k = Q_N(次の玉 | 先頭 k 個)
                self.assertEqual(product, F(1, npt.balanced_count(size)))
            self.assertLessEqual(npt.balanced_count(size), size**3)  # 累積の log loss は log2 g(N) <= 3 log2 N
        # 長さ N+⌊N/3⌋ 以上の中央公平な語の先頭 N 個は、この分布の台に入る（K2 の3′）。
        for size in (6, 9, 10):
            mask = (1 << size) - 1
            room = size + size // 3
            heads = {bits_text(word & mask, size) for word in npt.fair_levels(1, room)[room]}
            self.assertLessEqual(heads, npt.balanced_words(size))


class T09NegativeControl(unittest.TestCase):
    """[独立なコイン] 負の対照。区分に次の玉を混ぜると、検査が偽になること。"""

    def test_premise_classes(self):
        result = compute(iid_case(4))
        self.assertEqual(result["predictors"]["premise"]["classes"], "4")  # s=fair は出ない
        self.assertEqual(compute(iid_case(6))["predictors"]["premise"]["classes"], "5")
        self.assertEqual([npt.premise_key(code) for code in (0, 3, 7 | 8, 7 | 16, 7 | 24, 2)],
                         ["s=unfair", "s=fair", "s=balanced|next=0", "s=balanced|next=1", "s=balanced|next=both", "s=unfair"])

    def test_classification_matches_naive_definitions(self):
        for n in range(1, 10):
            for word in range(1 << n):
                text = bits_text(word, n)
                y, code = bits(text), npt.classify_word(word, n)
                balanced = naive_window_difference(y) <= 1
                self.assertEqual(bool(code & 1), naive_deviation(y) <= 1)
                self.assertEqual(bool(code & 2), naive_even_form(y))
                self.assertEqual(bool(code & 4), balanced)
                self.assertEqual(bool(code & 8), balanced and naive_window_difference(y + [0]) <= 1)
                self.assertEqual(bool(code & 16), balanced and naive_window_difference(y + [1]) <= 1)

    def test_keys_use_only_the_observed_word(self):
        self.assertEqual(list(inspect.signature(npt.iid_keys).parameters), ["word", "n", "code"])
        self.assertEqual(list(inspect.signature(npt.uniform_keys).parameters), ["word"])
        self.assertEqual(list(inspect.signature(npt.classify_word).parameters), ["word", "n"])
        keys = npt.iid_keys(0b1011001, 7, 0)  # y = 1001101
        self.assertEqual((keys["last"], keys["count"], keys["count_last"], keys["run"]), (1, 4, (4, 1), (1, 1)))
        self.assertEqual((keys["markov_2"], keys["markov_4"], keys["markov_7"], keys["full_history"]), (0b10, 0b1011, 0b1011001, 0b1011001))
        self.assertEqual(npt.iid_keys(0b0011, 4, 0)["run"], (0, 2))
        calls = []
        buckets, atoms = npt.bucket_atoms(npt.iid_atoms(5), lambda word: calls.append(word) or {"word": word})
        self.assertEqual((atoms, len(calls), len(buckets["word"])), (64, 32, 32))  # 鍵は、語ごとに一回だけ作る
        self.assertTrue(all(cell == [2, 1] for cell in buckets["word"].values()))

    def test_leaky_feature_is_detected(self):
        n = 6
        honest, atoms = npt.bucket_atoms(npt.iid_atoms(n), lambda word: {"last": word >> (n - 1)})
        self.assertEqual(npt.iid_summary(honest, atoms)["last"], {"all_half": True, "brier": F(1, 4), "classes": 2})
        # 次の玉を語に混ぜた原子を渡すと、区分が y_n を見る。
        leaky_atoms = ((word | (upcoming << n), upcoming) for word, upcoming in npt.iid_atoms(n))
        leaky, atoms = npt.bucket_atoms(leaky_atoms, lambda word: {"leak": (word >> n) & word & 1})
        summary = npt.iid_summary(leaky, atoms)["leak"]
        self.assertFalse(summary["all_half"])
        self.assertLess(summary["brier"], F(1, 4))

    def test_bisection_and_small_n(self):
        for n in (2, 4, 6, 8, 10):
            for word in range(1 << n):
                if npt.popcount(word) % 2 == 0:
                    y = bits(bits_text(word, n))
                    expected = any(2 * sum(y[s : s + n // 2]) == sum(y) for s in range(n // 2))
                    self.assertEqual(npt.has_fair_bisection(word, n), expected)
                    self.assertTrue(expected)
        self.assertFalse(npt.has_fair_bisection(0b0111, 4))  # 1の数が奇数なら、ちょうど半分の窓は無い
        two, three, nine = compute(iid_case(2)), compute(iid_case(3)), compute(iid_case(9))
        self.assertIs(two["checks"]["necklace_bisection_exists"], True)
        self.assertEqual(three["checks"]["necklace_bisection_exists"], "not_applicable")
        self.assertIs(three["checks"]["short_words_fair_equals_balanced"], True)
        self.assertEqual(nine["checks"]["short_words_fair_equals_balanced"], "not_applicable")
        self.assertEqual(sorted(nine["predictors"]), ["count", "count_last", "full_history", "last", "markov_2", "markov_4", "markov_7", "premise", "run"])
        self.assertEqual(sorted(three["predictors"]), ["count", "count_last", "full_history", "last", "markov_2", "premise", "run"])
        self.assertEqual(nine["counts"], {"balanced": "104", "central_fair": "108", "even_count_form": "108", "undetermined": "32", "words": "512"})
        for result in (two, three, nine):
            self.assertNotIn(False, result["checks"].values())
            self.assertEqual(result["atoms"], str(2 ** (int(result["n"]) + 1)))
            self.assertTrue(all(entry["brier"] == fr(F(1, 4)) and entry["all_half"] for entry in result["predictors"].values()))


class T10ChecksInputsCommands(unittest.TestCase):
    """[check が形だけでないこと、不正な入力、決定性、select-holdout、コマンド]"""

    def parsed(self, case: dict) -> dict:
        (parsed,) = npt.parse_request(request_text([case]))
        return parsed

    def test_wrong_slope_in_closed_forms_fails_the_checks(self):
        case = self.parsed(rat_case(2, 5, 3))
        right = npt.rotation_result(case)["checks"]
        self.assertNotIn(False, right.values())
        wrong = npt.rotation_result(case, closed_form_slope=Quad(1, 0, 2, 1))["checks"]
        for name in ("full_history_risk_closed_form", "none_risk_closed_form", "word_count_matches", "undetermined_count_matches"):
            self.assertIs(wrong[name], False, name)
        irrational = self.parsed(alg_case(5, 3, -1, 7))
        wrong = npt.rotation_result(irrational, closed_form_slope=Quad(-1, 1, 2, 5))["checks"]  # (√5-1)/2 を、3-√5 の代わりに渡す
        for name in ("full_history_risk_closed_form", "none_risk_closed_form"):
            self.assertIs(wrong[name], False, name)

    def test_wrong_interval_in_closed_forms_fails_the_checks(self):
        case = self.parsed(unif_case(F(2, 5), F(4, 5), 5))
        self.assertNotIn(False, npt.uniform_result(case)["checks"].values())
        wrong = npt.uniform_result(case, closed_form_interval=(F(1, 5), F(4, 5)))["checks"]
        for name in ("history_probability_matches", "next_probability_matches", "none_risk_closed_form", "word_count_matches", "undetermined_count_matches"):
            self.assertIs(wrong[name], False, name)

    def test_words_checks_fail_when_the_formula_or_the_words_are_wrong(self):
        case = self.parsed(cf_case(1, 6, 8))
        with mock.patch.object(npt, "sigma", lambda n: n):
            self.assertIs(npt.words_result(case)["checks"]["stabilization_matches_formula"], False)
        with mock.patch.object(npt, "balanced_count", lambda n: 35):
            self.assertIs(npt.words_result(case)["checks"]["balanced_count_matches_formula"], False)
        loose = npt.fair_levels(2, 8)
        with mock.patch.object(npt, "fair_levels", lambda deviation, length: loose), mock.patch.object(npt, "_DOUBLING_OK", {}):
            checks = npt.words_result(case)["checks"]  # ずれ2までの語を、ずれ1として渡す
        for name in ("short_extension_forces_balanced_prefix", "long_extension_forces_balanced_prefix", "window_difference_within_short_bound",
                     "window_difference_within_bound", "stabilization_matches_formula", "doubling_inequality_holds"):
            self.assertIs(checks[name], False, name)
        pair_case = self.parsed(cf_case(2, 4, 6))
        with mock.patch.object(npt, "pair_word_formula", lambda n: 11):
            self.assertIs(npt.words_result(pair_case)["checks"]["prefix_count_at_least_pair_bound"], False)
        tight = npt.fair_levels(1, 6)
        with mock.patch.object(npt, "fair_levels", lambda deviation, length: tight), mock.patch.object(npt, "_DOUBLING_OK", {}):
            checks = npt.words_result(pair_case)["checks"]  # ずれ1までの語には、組の語が入りきらない
        self.assertIs(checks["pair_words_are_fair"], False)
        with mock.patch.object(npt, "pair_process_risk", lambda n: F(1, 9)):
            self.assertIs(npt.words_result(pair_case)["checks"]["pair_process_risk_at_least_eighth"], False)

    def test_iid_checks_fail_when_the_formula_is_wrong(self):
        case = self.parsed(iid_case(6))
        with mock.patch.object(npt, "balanced_count", lambda n: 37), mock.patch.object(npt, "undetermined_count", lambda n: 17):
            checks = npt.iid_result(case)["checks"]
        self.assertIs(checks["balanced_count_matches_formula"], False)
        self.assertIs(checks["undetermined_count_matches_formula"], False)
        with mock.patch.object(npt, "has_fair_bisection", lambda word, n: word != 0b001111):
            self.assertIs(npt.iid_result(case)["checks"]["necklace_bisection_exists"], False)

    def test_exit_code_one_writes_the_whole_output(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "request.json"
            path.write_text(request_text([cf_case(1, 6, 8), iid_case(3)]), encoding="utf-8")
            out = io.StringIO()
            with mock.patch.object(npt, "sigma", lambda n: n), contextlib.redirect_stdout(out):
                code = npt.main(["run", "--request", str(path)])
        self.assertEqual(code, 1)
        document = json.loads(out.getvalue())
        self.assertEqual(len(document["results"]), 2)
        self.assertIs(document["results"][0]["checks"]["stabilization_matches_formula"], False)
        self.assertTrue(out.getvalue().endswith("\n") and not out.getvalue().endswith("\n\n"))

    def test_impossible_inputs(self):
        def slope_case(d, a, b, n=3):
            return {"family": "rotation", "label": "x", "split": "exploration", "slope": {"d": str(d), "a": fr(a), "b": fr(b)}, "n": str(n)}

        base = iid_case(3)
        bad_cases = [
            dict(base, family="band"),
            dict(base, split="test"),
            dict(base, split="conformance"),  # split は exploration、validation、holdout のどれか
            dict(base, label=""),
            dict(base, label="é"),
            dict(base, n=3),
            dict(base, n="03"),
            dict(base, n="+3"),
            dict(base, n="0"),
            dict(base, n="21"),
            dict(base, extra="1"),
            {key: value for key, value in base.items() if key != "split"},
            dict(cf_case(1, 3, 5), C="4"),
            dict(cf_case(1, 3, 5), C="0"),
            cf_case(1, 6, 5),
            cf_case(1, 6, 105),
            cf_case(2, 6, 25),
            cf_case(3, 6, 21),
            cf_case(1, 0, 5),
            slope_case(1, 0, 0),
            slope_case(1, 1, 0),
            slope_case(1, F(3, 2), 0),
            slope_case(1, F(-1, 2), 0),
            slope_case(1, F(1, 2), 1),
            slope_case(2, F(1, 2), 0),
            slope_case(4, 0, F(1, 4)),
            slope_case(12, -3, 1),
            slope_case(0, F(1, 2), 0),
            slope_case(2, 0, 1),  # √2 > 1
            slope_case(2, -2, 1),  # √2 - 2 < 0
            slope_case(1, F(1, 2), 0, n=1201),
            slope_case(1, F(1, 2), 0, n=0),
            dict(rat_case(1, 2, 3), slope={"d": "1", "a": {"num": "1", "den": "0"}, "b": fr(0)}),
            dict(rat_case(1, 2, 3), slope={"d": "1", "a": {"num": "-1", "den": "-2"}, "b": fr(0)}),
            dict(rat_case(1, 2, 3), slope={"d": "1", "a": fr(F(1, 2))}),
            unif_case(F(-1, 5), F(1, 2), 3),
            unif_case(F(1, 5), F(6, 5), 3),
            unif_case(F(1, 2), F(1, 2), 3),
            unif_case(F(3, 5), F(2, 5), 3),
            unif_case(0, 1, 41),
            dict(unif_case(0, 1, 3), a="0"),
        ]
        for case in bad_cases:
            with self.assertRaises(npt.InvalidInput, msg=json.dumps(case)):
                npt.parse_request(request_text([case]))
        for text in ("", "[]", "{}", '{"schemaVersion":"2","cases":[]}', '{"schemaVersion":"1","cases":{}}',
                     '{"schemaVersion":"1","cases":[1]}', request_text([base, base]), '{"schemaVersion":"1","cases":[],"x":1}'):
            with self.assertRaises(npt.InvalidInput, msg=text):
                npt.parse_request(text)
        self.assertEqual(npt.run_request(request_text([]))["results"], [])

    def test_boundary_inputs_are_accepted(self):
        accepted = [iid_case(20, split="holdout"), cf_case(1, 104, 104), cf_case(2, 1, 24), cf_case(3, 20, 20), unif_case(0, 1, 40),
                    dict(rat_case(1, 2, 1200), label="top"), dict(iid_case(2, split="validation"), label="validation")]
        self.assertEqual(len(npt.parse_request(request_text(accepted))), len(accepted))
        unreduced = dict(rat_case(1, 2, 3), slope={"d": "1", "a": {"num": "4", "den": "10"}, "b": {"num": "0", "den": "7"}}, label="unreduced")
        result = compute(unreduced)
        self.assertEqual(result["slope"], {"a": fr(F(2, 5)), "b": fr(0), "d": "1"})
        self.assertEqual(without_label(result), without_label(compute(rat_case(2, 5, 3))))
        loose = dict(unif_case(0, 1, 2), a={"num": "0", "den": "5"}, b={"num": "3", "den": "3"}, label="loose")
        self.assertEqual(without_label(compute(loose)), without_label(compute(unif_case(0, 1, 2))))

    def test_command_line_exit_codes_and_streams(self):
        with tempfile.TemporaryDirectory() as folder:
            good, bad, garbage = Path(folder) / "good.json", Path(folder) / "bad.json", Path(folder) / "garbage.txt"
            garbage.write_text("not json", encoding="utf-8")
            cases = [CHECKPOINTS[label][0] for label in ("iid-np:n=4", "mech-rat:p=2:q=5:n=3", "unif:a=0:b=1:n=2")]
            good.write_text(request_text(cases), encoding="utf-8")
            bad.write_text(request_text(cases + [iid_case(21)]), encoding="utf-8")
            first, second = run_cli("run", "--request", str(good)), run_cli("run", "--request", str(good))
            self.assertEqual((first.returncode, first.stderr), (0, ""))
            self.assertEqual(first.stdout, second.stdout)  # 決定性
            self.assertEqual(first.stdout, npt.canonical(npt.run_request(good.read_text(encoding="utf-8"))) + "\n")
            document = json.loads(first.stdout)
            self.assertEqual(sorted(document), ["results", "results_sha256", "schemaVersion"])
            self.assertEqual(document["results_sha256"], sha(canonical_text(document["results"])))
            self.assertEqual([sha(canonical_text(result)) for result in document["results"]], [CHECKPOINTS[case["label"]][2] for case in cases])
            failed = run_cli("run", "--request", str(bad))
            self.assertEqual((failed.returncode, failed.stdout), (2, ""))
            self.assertEqual(failed.stderr.count("\n"), 1)
            for args in (("run", "--request", str(Path(folder) / "missing.json")), ("run",), ("nothing",), ("select-holdout", "--seed", "0" * 63),
                         ("select-holdout", "--seed", "G" * 64), ("check-artifact", "--request", str(good), "--path", str(garbage)),
                         ("run", "--request", str(garbage)), ("write-artifact", "--request", str(good))):
                outcome = run_cli(*args)
                self.assertEqual((outcome.returncode, outcome.stdout), (2, ""), args)

            artifact = Path(folder) / "artifact.json"
            written = run_cli("write-artifact", "--request", str(good), "--output", str(artifact))
            self.assertEqual(written.returncode, 0, written.stderr)
            stored = json.loads(artifact.read_text(encoding="ascii"))
            self.assertEqual(sorted(stored), ["meta", "results", "results_sha256", "schemaVersion"])
            self.assertEqual(stored["results"], document["results"])
            self.assertEqual(stored["meta"]["configuration"]["check_values"]["false"], "0")
            self.assertEqual(stored["meta"]["display"]["cases"]["mech-rat:p=2:q=5:n=3"], {"full_history": "0.1000000000", "none": "0.2400000000"})
            checked = run_cli("check-artifact", "--request", str(good), "--path", str(artifact))
            self.assertEqual(checked.returncode, 0, checked.stderr)
            summary = json.loads(checked.stdout)
            self.assertTrue(summary["results_match"] and summary["results_sha256_matches"] and summary["stored_digest_is_consistent"])
            stored["results"][0]["counts"]["balanced"] = "15"  # 手で直した結果は、照合で落ちる
            artifact.write_text(json.dumps(stored), encoding="ascii")
            self.assertEqual(run_cli("check-artifact", "--request", str(good), "--path", str(artifact)).returncode, 1)

    def test_select_holdout_strata(self):
        strata = npt.holdout_strata()
        sizes = {name: (len(candidates), count) for name, candidates, count in strata}
        self.assertEqual(sizes, {
            "np-cf1-proved": (6, 2), "np-cf1-short": (54, 2), "np-cf2": (20, 2), "np-cf3": (16, 1),
            "np-mech-irr-small": (13794, 2), "np-mech-irr-medium": (39930, 2), "np-mech-irr-large": (90750, 1),
            "np-mech-rat-odd": (30130, 2), "np-mech-rat-even": (15065, 2), "np-mech-cyc": (60, 1),
            "np-unif-full": (3, 1), "np-unif-wide": (26572, 2), "np-unif-narrow": (30618, 2), "np-unif-small": (35020, 2),
            "iid-np": (3, 1),
        })
        self.assertEqual(list(sizes), [name for name, _, _ in strata])
        labels = [case["label"] for _, candidates, _ in strata for case in candidates]
        self.assertEqual((len(labels), len(set(labels))), (282041, 282041))
        # 候補は、登録した条件とも、封印の前の照合の条件とも重ならない（照合の入力は封印の対象でないので、在るときだけ見る）。
        known = {case["label"] for path in (REGISTERED, CONFORMANCE) if path.exists()
                 for case in json.loads(path.read_text(encoding="utf-8"))["cases"]}
        self.assertGreaterEqual(len(known), 121)
        self.assertFalse(known & set(labels))
        self.assertFalse([label for label in labels if label.startswith("mech-rat:p=1:q=368:")])
        by_name = {name: candidates for name, candidates, _ in strata}
        self.assertEqual({case["label"] for case in by_name["np-unif-full"]}, {f"unif:a=0:b=1:n={n}" for n in (37, 38, 39)})
        self.assertEqual({case["label"] for case in by_name["np-cf1-proved"]}, {f"cf:C=1:n={n}:M={2 * n - 4}" for n in range(49, 55)})
        self.assertIn("cf:C=1:n=66:M=99", {case["label"] for case in by_name["np-cf1-short"]})
        # 候補は、どれも正しい入力である（全部を読む。計算はしない）。
        everything = [case for _, candidates, _ in strata for case in candidates]
        self.assertEqual(len(npt.parse_request(request_text(everything))), 282041)

    def test_select_holdout_output(self):
        for seed in ("0" * 64, "f" * 64, "0123456789abcdef" * 4):
            selected = npt.select_holdout(seed)
            self.assertEqual(sorted(selected), ["cases", "schemaVersion"])
            self.assertEqual(len(selected["cases"]), 25)
            self.assertEqual(len({case["label"] for case in selected["cases"]}), 25)
            self.assertTrue(all(case["split"] == "holdout" for case in selected["cases"]))
            self.assertEqual(len(npt.parse_request(npt.canonical(selected))), 25)
        position, zero_seed = 0, npt.select_holdout("0" * 64)["cases"]
        for name, candidates, count in npt.holdout_strata():  # 層の順、層の中はハッシュの昇順
            hashes = sorted((hashlib.sha256(f"{'0' * 64}:{case['label']}".encode("ascii")).hexdigest(), case["label"]) for case in candidates)
            self.assertEqual([case["label"] for case in zero_seed[position : position + count]], [label for _, label in hashes[:count]], name)
            position += count
        with self.assertRaises(npt.InvalidInput):
            npt.select_holdout("0" * 63)
        with self.assertRaises(npt.InvalidInput):
            npt.select_holdout("A" * 64)
        outcome = run_cli("select-holdout", "--seed", "f" * 64)
        self.assertEqual(outcome.stdout, npt.canonical(npt.select_holdout("f" * 64)) + "\n")

    def test_select_holdout_bytes_for_the_design_candidates(self):
        """設計のままの候補（採用案で直す前）に戻すと、二つの提案が一致した出力のSHA-256になる。選び方と書き方の照合。"""
        strata = []
        for name, candidates, count in npt.holdout_strata():
            if name == "np-cf1-proved":
                candidates = [npt.words_case(1, n, 2 * n - 4) for n in range(43, 53)]
            elif name == "np-cf1-short":
                candidates = [npt.words_case(1, n, m) for n in range(43, 61) for m in (n + n // 3 - 1, n + n // 3, n + n // 2)]
            elif name == "np-mech-rat-odd":
                candidates = candidates + [npt.rational_case(1, 368, n) for n in (122, 366, 367, 368, 373)]
            elif name == "np-unif-full":
                candidates = [npt.uniform_case(F(0), F(1), n) for n in (30, 31, 32, 35, 37, 38, 39)]
            strata.append((name, candidates, count))
        self.assertEqual(sum(len(candidates) for _, candidates, _ in strata), 282054)
        expected = {"0" * 64: (3306, "961f0f56d81931f429f9c1c74bd6019055be428167f23f4bd4dcd70b751d0525"),
                    "f" * 64: (3315, "9c5137e37cb989f5acbb89038f7d7c0325f03c7cc69cd8d92765cb07960bdc7f")}
        for seed, (size, digest) in expected.items():
            text = npt.canonical(npt.select_holdout(seed, strata)) + "\n"
            self.assertEqual((len(text), sha(text)), (size, digest))

    def test_holdout_case_shapes(self):
        self.assertEqual(npt.cyclic_case(3), {"family": "rotation", "label": "mech-cyc:k=3", "split": "holdout",
                                              "slope": {"d": "1", "a": {"num": "1", "den": "6"}, "b": {"num": "0", "den": "1"}}, "n": "11"})
        self.assertEqual(npt.irrational_case(203, 3, 7)["slope"], {"d": "203", "a": {"num": "-14", "den": "3"}, "b": {"num": "1", "den": "3"}})
        self.assertEqual(npt.irrational_case(226, 3, 7)["slope"]["a"], {"num": "-5", "den": "1"})  # 既約に直す
        self.assertEqual(npt.uniform_case(F(0), F(43, 43), 5)["label"], "unif:a=0:b=1:n=5")
        self.assertEqual(npt.uniform_case(F(4, 47), F(20, 47), 2)["label"], "unif:a=4/47:b=20/47:n=2")
        self.assertEqual(npt.rational_case(254, 331, 330)["label"], "mech-rat:p=254:q=331:n=330")
        self.assertEqual(npt.words_case(2, 9, 24), {"family": "words", "label": "cf:C=2:n=9:M=24", "split": "holdout", "C": "2", "n": "9", "M": "24"})

    def test_key_sets(self):
        keys = {
            "iid_control": ["atoms", "checks", "closed_forms", "counts", "family", "label", "n", "p_central_fair", "predictors", "split"],
            "words": ["C", "M", "balanced", "checks", "closed_forms", "fair_counts", "family", "label", "n", "pair", "prefix_counts",
                      "prefix_max_window_difference", "split", "stabilization"],
            "rotation": ["checks", "closed_forms", "coin", "derived", "enumeration", "family", "label", "n", "predictors", "slope", "split",
                         "table", "table_inline", "table_sha256"],
            "uniform_slope": ["a", "b", "checks", "closed_forms", "comparisons", "derived", "enumeration", "family", "label", "n", "predictors",
                              "risk_by_length", "split", "table", "table_inline", "table_sha256"],
        }
        checks = {"iid_control": npt.IID_CHECKS, "words": npt.WORDS_CHECKS, "rotation": npt.ROTATION_CHECKS, "uniform_slope": npt.UNIFORM_CHECKS}
        self.assertEqual({family: len(names) for family, names in checks.items()}, {"iid_control": 10, "words": 12, "rotation": 15, "uniform_slope": 14})
        for case, _, _ in CHECKPOINTS.values():
            result = compute(case)
            self.assertEqual(sorted(result), keys[result["family"]])
            self.assertEqual(sorted(result["checks"]), sorted(checks[result["family"]]))
        words = compute(cf_case(1, 6, 8))
        self.assertEqual(sorted(words["closed_forms"]), ["balanced", "pair_words", "proved_room", "short_room", "short_window_bound", "stabilization", "window_bound"])
        self.assertEqual((len(words["fair_counts"]), len(words["prefix_counts"])), (9, 3))


def without_label(result: dict) -> dict:
    return {key: value for key, value in result.items() if key != "label"}


if __name__ == "__main__":
    unittest.main()
