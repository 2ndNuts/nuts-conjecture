"""未知回転形ナッツ定理の実装A（experiments/unknown_rotation_nuts_theorem.py）のtest。

群の名前は、提案Aの8.1節と採用案の「test」に従い、各testの説明の先頭に [群の名前] として書く。
実装B（Node）の成果物は読まない。照合の相手は、Design Contract の式、採用案の照合点、
このファイルの中に書いた「定義どおりの計算」と「素朴な再計算」である。

計算する条件は、登録した探索の17件、採用案の照合点、二つの提案が期待値として挙げた条件、
登録にも候補にも無い小さい条件だけである。validation の条件、封印の後の候補、封印の前の照合の条件は計算しない。
"""

from __future__ import annotations

import contextlib
import functools
import hashlib
import importlib.util
import inspect
import io
import itertools
import json
import math
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "experiments" / "unknown_rotation_nuts_theorem.py"
REGISTERED = ROOT / "tasks" / "unknown-rotation-nuts-theorem-20261125" / "checks" / "registered-request.json"

# 実装は一つのファイルで閉じているので、場所で指定して読み込む。
_spec = importlib.util.spec_from_file_location("unknown_rotation_nuts_theorem", SCRIPT)
ur = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ur)

F = Fraction
ZERO, HALF = F(0), F(1, 2)
FULL = (F(0), F(1, 2))


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def case_json(family: str, a: Fraction, b: Fraction, n: int, split: str = "exploration") -> dict:
    prefix = "unk" if family == "unknown_rotation" else "iid-unk"
    return {
        "family": family, "label": ur.case_label(prefix, a, b, n), "split": split,
        "a": {"num": str(a.numerator), "den": str(a.denominator)},
        "b": {"num": str(b.numerator), "den": str(b.denominator)}, "n": str(n),
    }


def request_text(cases: list) -> str:
    return json.dumps({"schemaVersion": "1", "cases": cases})


@functools.lru_cache(maxsize=None)
def solve(a: Fraction, b: Fraction, n: int) -> dict:
    """未知回転の一件（結果はtestの間で使い回す）。"""
    return ur.unknown_result({"family": "unknown_rotation", "label": ur.case_label("unk", a, b, n), "split": "exploration", "a": a, "b": b, "n": n})[0]


@functools.lru_cache(maxsize=None)
def solve_iid(a: Fraction, b: Fraction, n: int) -> dict:
    return ur.iid_result({"family": "iid_control", "label": ur.case_label("iid-unk", a, b, n), "split": "exploration", "a": a, "b": b, "n": n})


@functools.lru_cache(maxsize=None)
def exploration_document() -> dict:
    """登録した探索の17件を、登録の順に並べた入力の出力。"""
    cases = [case for case in json.loads(REGISTERED.read_text(encoding="utf-8"))["cases"] if case["split"] == "exploration"]
    return ur.run_request(request_text(cases))[0]


def exploration(label: str) -> dict:
    return next(result for result in exploration_document()["results"] if result["label"] == label)


def run_main(argv: list) -> tuple:
    """コマンドを同じプロセスで実行し、(終了コード, 標準出力, 標準エラー) を返す。"""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = ur.main(argv)
    return code, out.getvalue(), err.getvalue()


def run_text(text: str) -> tuple:
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "request.json"
        path.write_text(text, encoding="utf-8")
        return run_main(["run", "--request", str(path)])


def all_checks_pass(result: dict) -> bool:
    return all(value is True or value == ur.NA for value in result["checks"].values())


def brier(result: dict, name: str) -> Fraction:
    return result["predictors"][name]["brier"]


# --- 定義どおりの計算と、素朴な再計算（実装Aの部品を使わない） --------------------------------


def clip(poly: list, ca, cb, cc) -> list:
    """凸な多角形のうち、ca*x + cb*y + cc >= 0 の側を残す。"""
    out = []
    for i, p in enumerate(poly):
        q = poly[(i + 1) % len(poly)]
        sp, sq = ca * p[0] + cb * p[1] + cc, ca * q[0] + cb * q[1] + cc
        if sp >= 0:
            out.append(p)
        if (sp > 0 > sq) or (sp < 0 < sq):
            k = sp / (sp - sq)
            out.append((p[0] + k * (q[0] - p[0]), p[1] + k * (q[1] - p[1])))
    return out


def area(poly: list) -> Fraction:
    if len(poly) < 3:
        return ZERO
    return abs(sum((p[0] * q[1] - q[0] * p[1] for p, q in zip(poly, poly[1:] + poly[:1])), ZERO)) / 2


def all_bands_law(a: Fraction, b: Fraction, length: int) -> dict:
    """Design Contract 8節の方法Eの文のとおり: コイン c ごとに、c と偶奇が同じ全ての m（0<=m<=t+1）の帯で切る。"""
    pieces = [("", [(a, ZERO), (b, ZERO), (b, F(1)), (a, F(1))])]
    for t in range(length):
        longer = []
        for history, poly in pieces:
            for coin in (0, 1):
                for m in range(coin, t + 2, 2):
                    part = clip(clip(poly, 2 * t, 2, -m), -2 * t, -2, m + 1)  # m <= 2(Φ+tα) <= m+1
                    if area(part) > 0:
                        longer.append((history + str(coin), part))
        pieces = longer
    law = {}
    for history, poly in pieces:
        law[history] = law.get(history, ZERO) + area(poly) / (b - a)
    return law


def flip_regions(a: Fraction, b: Fraction, n: int) -> dict:
    """(β, ψ) の平面で、制約 F_j <= ψ+jβ < F_j+1 を一本ずつ足して、反転の列ごとの候補の領域を作る。"""
    regions = {(0,): [(2 * a, ZERO), (2 * b, ZERO), (2 * b, F(1)), (2 * a, F(1))]}
    for j in range(1, n):
        longer = {}
        for counts, poly in regions.items():
            for level in (counts[-1], counts[-1] + 1):
                part = clip(clip(poly, j, 1, -level), -j, -1, level + 1)
                if area(part) > 0:
                    longer[counts + (level,)] = part
        regions = longer
    return regions


def counts_of(seq: str) -> tuple:
    counts = [0]
    for t in range(1, len(seq)):
        counts.append(counts[-1] + (seq[t] != seq[t - 1]))
    return tuple(counts)


def grid_integrals(counts: tuple, a: Fraction, b: Fraction) -> tuple:
    """全ての折れ点が乗る等間隔の格子の上の台形則。(∫w_+, ∫(次に反転する部分の長さ))。M4 の式の左辺の形で評価する。"""
    n = len(counts)
    step = F(1, math.lcm(*range(1, n + 1), (2 * a).denominator, (2 * b).denominator))
    total = flip_total = ZERO
    previous = None
    for k in range(int(2 * a / step), int(2 * b / step) + 1):
        beta = k * step
        low = max(count - j * beta for j, count in enumerate(counts))
        high = min(count + 1 - j * beta for j, count in enumerate(counts))
        current = (max(high - low, ZERO), max(high - max(low, counts[-1] + 1 - n * beta), ZERO))
        if previous is not None:
            total += (previous[0] + current[0]) * step / 2
            flip_total += (previous[1] + current[1]) * step / 2
        previous = current
    return total, flip_total


def definition_cut(seq: str, a: Fraction, b: Fraction) -> tuple:
    """定義どおりの C_n: (2a,2b) を分母 n-1 以下の分数で区切り、区切りの間の中点で、w>0 かと、包みに触れる切れ目を調べる。"""
    counts, n = counts_of(seq), len(seq)
    cuts = sorted({2 * a, 2 * b} | {F(p, q) for q in range(1, n) for p in range(q + 1) if 2 * a < F(p, q) < 2 * b})
    ends, floor, ceiling = [], set(), set()
    for left, right in zip(cuts, cuts[1:]):
        middle = (left + right) / 2
        lines = [count - j * middle for j, count in enumerate(counts)]
        if min(lines) + 1 - max(lines) > 0:
            ends += [left, right]
            floor |= {j for j, value in enumerate(lines) if value == max(lines)}
            ceiling |= {j for j, value in enumerate(lines) if value == min(lines)}
    if not ends:
        return ("invalid",)
    return ("valid", min(ends), max(ends), tuple((j, counts[j]) for j in sorted(floor)), tuple((j, counts[j]) for j in sorted(ceiling)))


def balanced_by_definition(word: list) -> bool:
    """同じ長さの全ての窓の組で、1の数の差が1以下。"""
    for length in range(1, len(word) + 1):
        windows = [sum(word[i : i + length]) for i in range(len(word) - length + 1)]
        if any(abs(x - y) > 1 for x in windows for y in windows):
            return False
    return True


def brute_horizon(a: Fraction, b: Fraction, n: int, limit: int):
    """全部の状態を伸ばして、全ての組で続く h 枚の条件付き分布が違う最小の h を探す。"""
    base = ur.law_of(ur.enumerate_pieces(a, b, n), b - a)
    for h in range(1, limit + 1):
        laws = {state: {} for state in base}
        for history, weight in ur.law_of(ur.enumerate_pieces(a, b, n + h), b - a).items():
            laws[history[:n]][history[n:]] = weight / base[history[:n]]
        if len({tuple(sorted(law.items())) for law in laws.values()}) == len(laws):
            return h
    return None


def all_sequences(n: int):
    return ("".join(bits) for bits in itertools.product("01", repeat=n))


CHECKPOINTS = (  # 採用案の「照合点」
    ("unknown_rotation", FULL, 3, "7e993cb95f9774aa2d307d697f53c66c28e7fc0ba17158c034bdbf69e1adc2e2", 7829),
    ("unknown_rotation", (F(1, 5), F(2, 5)), 3, "8dc3d52bd1ed2406e9300b36b276b2b12275ae044e7027234b6bae4aa7dd889c", 8045),
    ("iid_control", FULL, 3, "15e85a4937fab1236e1c1df1cb34807f13f7462df8c0ac583cbdc09e287dfaa7", 1130),
)
EXPLORATION_DIGESTS = {  # 提案Bの4.6節（二つの提案で、17件を並べた値が一致している）
    "unk:a=0:b=1/2:n=1": "f1ace650e4c79e265928ca0614ee526b5e712cf8d0366f296b8d54abeef56997",
    "unk:a=0:b=1/2:n=2": "1cc098fb19a0a35a41495477a85792b9b0f66f68a56d93e215f3237fba01361c",
    "unk:a=0:b=1/2:n=3": "7e993cb95f9774aa2d307d697f53c66c28e7fc0ba17158c034bdbf69e1adc2e2",
    "unk:a=0:b=1/2:n=4": "6e277616c301d6d468f1c78bdbd4127f17fa046141714d130883f7588c267e9e",
    "unk:a=0:b=1/2:n=5": "1d9d00d889c7230116bd310757ee266cf3459777c7d889e523dda5224621e94d",
    "unk:a=0:b=1/2:n=6": "52ce971b0326ef5cf9bce7dd5aa8bc88a18aa4bd44c569ea12f1eb9b28afaa17",
    "unk:a=0:b=1/2:n=7": "4e449e8ce5013cd864f28d08d0f61b6f5ca371d5026a5ae2e2ba2dc57a91f9ea",
    "unk:a=0:b=1/2:n=8": "1c9be27466580b25752bc7249dbe46470e57dc800da8ab9eb9aaa73acd7e45ee",
    "unk:a=0:b=1/2:n=12": "f786bbff8dec51ae33add2d3d1b976957504edb0e3f8b0a835ca31c8654d8443",
    "unk:a=0:b=1/2:n=16": "deef15719ce77d87e4ccd12dcdeebb59b9078a9f83719d5632dd70d4fd93c517",
    "unk:a=1/5:b=2/5:n=10": "6f31c26e6b0568b83e29053ae032f87c681389913b313664a20f176768245988",
    "unk:a=1/10:b=1/8:n=10": "94de10d04ef5abef11b4f0e1a7f36e22231998907666414d145982bb83e66e25",
    "unk:a=0:b=1/4:n=10": "c1efb11c58f57415d9c715fe3a3fbbbb6919d885372fc4f1201eab53522b958d",
    "unk:a=1/4:b=1/2:n=10": "5f45861cc7c12d42e490d6c92198a9da99f9d8592815aab94818ffcf6c40d0a9",
    "unk:a=1/5:b=3/10:n=9": "08a9523cbf0e1f5235ba91a47032a77b3a61e2d3285fbe2fa91bfb497c43fd45",
    "iid-unk:a=0:b=1/2:n=8": "72187d0a263822208482b5dd17a57ba8b5b650741a4ab1aa5745f835ba356e7f",
    "iid-unk:a=1/5:b=2/5:n=8": "949279367b8d3d74aaed9fbb57df8eaee6c30d3326f1d53413d82b0b9ddd31a8",
}
SMALL_INTERVALS = (FULL, (F(1, 5), F(2, 5)), (F(1, 10), F(1, 8)), (F(0), F(1, 4)), (F(1, 4), F(1, 2)), (F(1, 6), F(1, 3)), (F(1, 5), F(3, 10)))


class T00Checkpoints(unittest.TestCase):
    def test_three_checkpoints_reproduce_bytes(self):
        """[照合点] 採用案の三件の一件ぶんのバイト（SHA-256 と長さ）と、三件を並べた results_sha256、標準出力の全体。"""
        cases = [case_json(family, a, b, n) for family, (a, b), n, _, _ in CHECKPOINTS]
        code, out, err = run_text(request_text(cases))
        self.assertEqual((code, err), (0, ""))
        document = json.loads(out)
        for result, (_, _, _, digest, size) in zip(document["results"], CHECKPOINTS):
            text = ur.canonical(result)
            self.assertEqual((sha(text), len(text)), (digest, size))
        self.assertEqual(document["results_sha256"], "078ae7d1d77b67209c67b1ba5de5eb046ea6b75bfd57b8f08239b6c03942bfcf")
        self.assertEqual(document["results_sha256"], ur.digest(document["results"]))
        self.assertEqual((sha(out), len(out)), ("a0827677456eff7d261c8b463a9ba0d9a0c071907f479dd90bafe6912462165b", 17125))
        self.assertEqual(document["results"][0]["state"]["table_sha256"], "abf3c7efc9a7c70e435a1a35008e57b5998a3c3ae812566dbfbd59f0a87d303d")
        self.assertEqual(document["results"][1]["state"]["table_sha256"], "7202f9d6b5e019d8baf835169d91a8bfe7b0751fafdfc74113e6d7620b793205")

    def test_registered_exploration_reproduces_digest(self):
        """[照合点] 登録した探索の17件を登録の順に並べた results_sha256 と、一件ごとのSHA-256。"""
        document = exploration_document()
        self.assertEqual(document["results_sha256"], "6d12ed04751c1ac9424ba4ad02af88fe8cd1087d039dd805851e7da7196ef159")
        self.assertEqual({result["label"]: sha(ur.canonical(result)) for result in document["results"]}, EXPLORATION_DIGESTS)

    def test_endpoint_touching_reference(self):
        """[照合点] 支えの切れ目が区間の端の一点で触れる場合を縛る参考の値（提案Aの8.2節。(1/4,1/2)、n=3）。"""
        text = ur.canonical(solve(F(1, 4), F(1, 2), 3))
        self.assertEqual((sha(text), len(text)), ("51d898cb4aa212bbda6e4ad81c3a4184ae3fb02647d8f7ebad4eb9a0c28c967e", 6764))


class T01Numbers(unittest.TestCase):
    def test_fractions_are_reduced_and_signed(self):
        """[数] 分数の既約化、負の数の床、桁の多い整数。"""
        self.assertEqual(ur.plain(F(2, 4)), {"den": "2", "num": "1"})
        self.assertEqual(ur.plain(F(0, 7)), {"den": "1", "num": "0"})
        self.assertEqual(ur.plain(F(3, -9)), {"den": "3", "num": "-1"})
        self.assertEqual(math.floor(F(-7, 2)), -4)
        self.assertEqual(ur.plain(10**60 + 7), "1" + "0" * 59 + "7")
        self.assertEqual(ur.plain(F(10**5000 + 1, 10**5000))["num"], str(10**5000 + 1))

    def test_canonical_rejects_floats(self):
        """[数] 正規のJSONを書く関数は、整数と分数のほかの値（浮動小数点）を受け取ったら止まる。"""
        for bad in (0.5, {"x": [1, 0 / 2]}, [F(1, 2), 1e3], None, {"x": None}, {1: "x"}, max(F(-1, 2), 0) / 2):
            with self.assertRaises(TypeError):
                ur.canonical(bad)
        self.assertEqual(ur.canonical({"x": [1, F(1, 2), True, "s"]}), '{"x":["1",{"den":"2","num":"1"},true,"s"]}')

    def test_results_hold_no_float(self):
        """[数] 出力の一件に、浮動小数点が一つも無い。"""

        def walk(value):
            self.assertNotIsInstance(value, float)
            for item in value.values() if isinstance(value, dict) else value if isinstance(value, (list, tuple)) else ():
                walk(item)

        for result in exploration_document()["results"]:
            walk(result)

    def test_display_decimal(self):
        """[数] 表示用の小数は、厳密な値の四捨五入。"""
        self.assertEqual(ur._decimal(F(1, 4)), "0.2500000000")
        self.assertEqual(ur._decimal(F(2, 9)), "0.2222222222")
        self.assertEqual(ur._decimal(F(2, 3)), "0.6666666667")
        self.assertEqual(ur._decimal(F(-1, 3), 3), "-0.333")
        self.assertEqual(ur._decimal(F(5, 4), 2), "1.25")


class T02CanonicalJson(unittest.TestCase):
    def test_key_order_and_strings(self):
        """[正規のJSON] キーの順（大文字、_、小文字）、空の key、label の中の " と \\、ダイジェスト。"""
        row = dict.fromkeys(("w", "p", "history", "floor", "ceiling", "beta_lo", "beta_hi", "B"), "x")
        self.assertEqual(list(json.loads(ur.canonical(row))), ["B", "beta_hi", "beta_lo", "ceiling", "floor", "history", "p", "w"])
        self.assertEqual(list(json.loads(ur.canonical(dict.fromkeys(("count", "BVC", "BV", "BC"), "x")))), ["BC", "BV", "BVC", "count"])
        self.assertEqual(list(json.loads(ur.canonical(dict.fromkeys(("second_moment", "s", "c", "M"), "x")))), ["M", "c", "s", "second_moment"])
        self.assertEqual(ur.canonical({"key": ""}), '{"key":""}')
        self.assertEqual(ur.canonical({"label": 'a"b\\c'}), '{"label":"a\\"b\\\\c"}')
        self.assertEqual(ur.digest({"a": 1}), sha('{"a":"1"}'))

    def test_stdout_ends_with_one_newline_and_label_round_trips(self):
        """[正規のJSON] 標準出力は、正規のJSONの後に改行を一つ。label は解釈せず、入力のまま返す。"""
        case = dict(case_json("unknown_rotation", *FULL, 1), label='q"\\ :n=99')
        code, out, _ = run_text(request_text([case]))
        self.assertEqual(code, 0)
        self.assertTrue(out.endswith("}\n") and not out.endswith("\n\n"))
        document = json.loads(out)
        self.assertEqual(out, ur.canonical(document) + "\n")
        self.assertEqual(document["results"][0]["label"], 'q"\\ :n=99')
        self.assertEqual(list(document), ["results", "results_sha256", "schemaVersion"])

    def test_key_sets(self):
        """[正規のJSON] 一件のキーの集合（K1、K2）と、check の個数（23個と5個）。"""
        unknown, control = solve(*FULL, 3), solve_iid(*FULL, 3)
        self.assertEqual(sorted(unknown), sorted("a b checks closed_forms comparisons derived enumeration family label minimality n predictors risk_by_length selection split state".split()))
        self.assertEqual(sorted(control), sorted("a atoms b checks family invalid_prefixes label n predictors split".split()))
        self.assertEqual((len(unknown["checks"]), len(control["checks"])), (23, 5))
        self.assertEqual(sorted(unknown["closed_forms"]), ["face", "lag", "state_count"])
        self.assertEqual(sorted(unknown["state"]), ["count", "expected_count", "table", "table_inline", "table_sha256"])
        self.assertEqual([entry["baseline"] for entry in solve(*FULL, 9)["comparisons"]],
                         ["none", "face", "count", "count_face", "run", "markov_1", "markov_2", "markov_3", "markov_5", "markov_8", "BV"])
        self.assertNotIn("none", control["predictors"])
        self.assertNotIn("table", unknown["predictors"]["BC"])


class T03Normal(unittest.TestCase):
    def test_all_checks_pass_on_exploration(self):
        """[正常系] 探索の17件で、check が全て true か "not_applicable"。"""
        for result in exploration_document()["results"]:
            self.assertTrue(all_checks_pass(result), result["label"])

    def test_full_family_values(self):
        """[正常系] 全域の族の、列の数、R_H(n)、状態を分ける未来の長さ（設計15節、提案Aの8.2節、提案Bの8.1節）。"""
        counts = {1: 2, 2: 4, 3: 8, 4: 16, 5: 28, 6: 48, 7: 72, 8: 108, 12: 356, 16: 836}
        horizons = {1: 3, 2: 3, 3: 3, 4: 2, 5: 2, 6: 3, 7: 4, 8: 5, 12: 9, 16: "not_computed"}
        for n, count in counts.items():
            result = exploration(f"unk:a=0:b=1/2:n={n}")
            self.assertEqual((result["enumeration"]["histories"], result["enumeration"]["pieces"], result["state"]["count"]), (count,) * 3)
            self.assertEqual(result["minimality"]["horizon"], horizons[n])
        risks = [F(1, 4), F(1, 4), F(1, 4), F(2, 9), F(3, 16), F(31, 200), F(973, 7200), F(1301, 11025), F(24223, 235200)]
        self.assertEqual(exploration("unk:a=0:b=1/2:n=8")["risk_by_length"], risks)
        self.assertEqual(exploration("unk:a=0:b=1/2:n=12")["risk_by_length"][12], F(10054769, 139708800))
        self.assertEqual(exploration("unk:a=0:b=1/2:n=16")["risk_by_length"][16], F(9480489479, 173145772800))
        three, four = exploration("unk:a=0:b=1/2:n=3"), exploration("unk:a=0:b=1/2:n=4")
        self.assertEqual([brier(three, name) for name in ("face", "count", "run", "markov_2", "BV", "full_history")],
                         [F(1, 4), F(2, 9), F(17, 72), F(1, 4), F(2, 9), F(2, 9)])
        self.assertEqual([brier(four, name) for name in ("count", "count_face", "run", "BV")], [F(7, 32), F(5, 24), F(67, 288), F(3, 16)])
        self.assertTrue(all(row["w"] == F(1, 8) for row in three["state"]["table"]))
        flips = {row["history"]: row["p"] if row["B"] == 0 else 1 - row["p"] for row in three["state"]["table"]}
        self.assertEqual([flips[h] for h in ("000", "001", "011", "010")], [F(1, 3), F(1, 3), F(2, 3), F(2, 3)])

    def test_narrowed_family_values(self):
        """[正常系] 区間を狭めた族の値（設計15節、提案Aの8.2節、提案Bの8.1節）。"""
        expected = {
            "unk:a=1/5:b=2/5:n=10": (100, F(3453173, 43545600), 5),
            "unk:a=1/10:b=1/8:n=10": (22, F(1, 18), 7),
            "unk:a=0:b=1/4:n=10": (106, F(32104571, 381024000), 7),
            "unk:a=1/4:b=1/2:n=10": (106, F(32104571, 381024000), 7),
            "unk:a=1/5:b=3/10:n=9": (40, F(97, 1323), 5),
        }
        for label, (count, risk, horizon) in expected.items():
            result = exploration(label)
            self.assertEqual((result["enumeration"]["histories"], result["risk_by_length"][-1], result["minimality"]["horizon"]), (count, risk, horizon))
        narrow = exploration("unk:a=1/10:b=1/8:n=10")
        self.assertEqual(narrow["risk_by_length"][1:6], [F(279, 1600), F(99, 620), F(117, 880), F(9, 130), F(1, 18)])
        self.assertEqual(set(narrow["risk_by_length"][5:]), {F(1, 18)})  # 狭義に減るとは限らない
        self.assertEqual(brier(narrow, "run"), F(1, 18))  # 連の長さの基準と同点
        self.assertEqual(brier(exploration("unk:a=0:b=1/4:n=10"), "count"), F(1188839, 5392800))
        self.assertEqual([solve(F(1, 5), F(2, 5), n)["enumeration"]["histories"] for n in range(1, 7)], [2, 4, 8, 14, 22, 32])
        self.assertEqual(solve(F(1, 5), F(2, 5), 4)["risk_by_length"], [F(1, 4), F(6, 25), F(21, 128), F(131, 810), F(3079613, 19918080)])
        self.assertEqual({brier(solve(F(1, 5), F(2, 5), n), "run") for n in range(3, 7)}, {F(787, 4800)})
        row = solve(F(1, 5), F(2, 5), 3)["state"]["table"][0]
        self.assertEqual((row["history"], row["w"], row["p"]), ("000", F(1, 80), F(1)))  # 次は必ず表

    def test_design_example_001(self):
        """[正常系] Design Contract 2節の例（全域の族、列 001）。"""
        self.assertEqual(ur.cut_feature("001", *FULL), ("valid", F(0), F(1), ((0, 0), (2, 1)), ((1, 0),)))
        self.assertEqual(ur.trapezoid_integrals("001", ur.breakpoints_for(*FULL, 3))[0], F(1, 4))
        self.assertEqual(solve(*FULL, 3)["state"]["table"][1]["w"], F(1, 8))

    def test_full_family_is_not_exchangeable(self):
        """[正常系] M5 の3: 全域の族の長さ5で、01010 は 1/16、00011 は 1/24、00010 は出ない（設計13節の B1）。0101 は 1/12、符号の積の期待値は 1/3。"""
        law = ur.law_of(ur.enumerate_pieces(*FULL, 5), HALF)
        self.assertEqual((law["01010"], law["00011"], law.get("00010")), (F(1, 16), F(1, 24), None))
        four = ur.law_of(ur.enumerate_pieces(*FULL, 4), HALF)
        self.assertEqual(four["0101"], F(1, 12))
        self.assertEqual(sum(weight if history.count("1") % 2 == 0 else -weight for history, weight in four.items()), F(1, 3))

    def test_lag_formula_values(self):
        """[正常系] M5 の4: κ_1 = a+b。a+b = 1/2 なら κ_2 = (1+4a)/2。全域の族では全部 1/2。"""
        for a, b in SMALL_INTERVALS + ((F(1, 41), F(39, 82)),):
            self.assertEqual(ur.lag_formula(a, b, 1), a + b)
            if a + b == HALF:
                self.assertEqual(ur.lag_formula(a, b, 2), (1 + 4 * a) / 2)
        self.assertEqual(ur.lag_formula(F(1, 41), F(39, 82), 2), F(45, 82))
        self.assertEqual({ur.lag_formula(*FULL, ell) for ell in range(1, 40)}, {HALF})
        self.assertEqual([ur.lag_formula(F(1, 5), F(2, 5), ell) for ell in (1, 2, 3)], [F(3, 5), F(3, 4), F(1, 3)])


class T04Boundaries(unittest.TestCase):
    def test_n_equals_one(self):
        """[境界] n=1: 傾きの範囲は (2a,2b)、支えは切れ目0だけ、selection は4個、列の全体は現在の面と同点。"""
        for a, b in SMALL_INTERVALS:
            result = solve(a, b, 1)
            self.assertTrue(all_checks_pass(result))
            self.assertEqual(result["enumeration"]["histories"], 2)
            for row in result["state"]["table"]:
                self.assertEqual((row["beta_lo"], row["beta_hi"], row["floor"], row["ceiling"]), (2 * a, 2 * b, ((0, 0),), ((0, 0),)))
            self.assertEqual([(entry["s"], entry["c"], entry["M"]) for entry in result["selection"]], [(1, 0, 1), (2, 0, 1), (3, 0, 1), (4, 0, 1)])
            self.assertEqual(brier(result, "full_history"), brier(result, "face"))
            self.assertEqual(sorted(result["predictors"]), sorted(["none", "face", "count", "count_face", "run", "markov_1", "BV", "BC", "BVC", "full_history"]))

    def test_n_two_and_three(self):
        """[境界] M7 の4。n=2: 全域の族では現在の面と同点、ほかの区間では狭義（a+b=1/2 でも）。n=3: どの区間でも狭義。"""
        for a, b in SMALL_INTERVALS:
            two, three = solve(a, b, 2), solve(a, b, 3)
            self.assertTrue(all_checks_pass(two) and all_checks_pass(three))
            self.assertEqual(brier(two, "full_history") < brier(two, "face"), (a, b) != FULL)
            self.assertLess(brier(three, "full_history"), brier(three, "face"))
            self.assertEqual(len(two["selection"]), 7)
            self.assertEqual(len(three["selection"]), 9)
        symmetric = solve(F(1, 5), F(3, 10), 2)  # a+b = 1/2 で、全域でない
        self.assertEqual(brier(symmetric, "face"), F(1, 4))
        self.assertLess(brier(symmetric, "full_history"), F(1, 4))
        self.assertEqual(symmetric["closed_forms"]["lag"], [F(1, 2), F(9, 10)])
        near = solve(F(1, 41), F(39, 82), 2)  # 差がごく小さい厳密な比較
        self.assertEqual((brier(near, "full_history"), near["minimality"]["horizon"]), (F(1665, 6724), 2))

    def test_narrow_interval_without_interior_fraction(self):
        """[境界] 分母 n-1 以下の分数を内側に含まない狭い区間: 列の数は 2n、全部の列で傾きの範囲が (2a,2b)。"""
        result = solve(F(1, 41), F(2, 41), 5)
        self.assertTrue(all_checks_pass(result))
        self.assertEqual(result["enumeration"]["histories"], 10)
        self.assertEqual({(row["beta_lo"], row["beta_hi"]) for row in result["state"]["table"]}, {(F(2, 41), F(4, 41))})
        self.assertEqual(result["minimality"]["horizon"], 9)

    def test_endpoint_on_small_fraction(self):
        """[境界] 端が分母の小さい分数に重なる区間。端の分数は、列の数の式に数えない。"""
        self.assertEqual(solve(F(1, 6), F(1, 3), 5)["enumeration"]["histories"], 16)
        self.assertEqual(solve(F(1, 6), F(1, 3), 9)["enumeration"]["histories"], 60)
        self.assertTrue(all_checks_pass(solve(F(1, 6), F(1, 3), 9)))
        quarter = solve(F(1, 4), F(1, 2), 3)
        self.assertEqual(quarter["enumeration"]["histories"], 6)  # 000 と 111 は出ない
        rows = {row["history"]: row for row in quarter["state"]["table"]}
        self.assertEqual((rows["001"]["beta_lo"], rows["001"]["beta_hi"]), (F(1, 2), F(1)))
        self.assertEqual((rows["001"]["floor"], rows["001"]["ceiling"], rows["001"]["p"], rows["001"]["w"]), (((0, 0),), ((1, 0),), F(1, 3), F(1, 8)))
        self.assertEqual((rows["010"]["floor"], rows["010"]["ceiling"], rows["010"]["p"], rows["010"]["w"]), (((2, 2),), ((0, 0),), F(2, 3), F(1, 4)))
        self.assertEqual((rows["011"]["floor"], rows["011"]["ceiling"], rows["011"]["p"], rows["011"]["w"]), (((1, 1),), ((2, 1),), F(0), F(1, 8)))
        for history, row in rows.items():
            self.assertEqual(rows[history.translate(ur.FLIP_ALL)]["p"], 1 - row["p"])
        self.assertEqual((quarter["minimality"]["horizon"], quarter["risk_by_length"]), (2, [F(1, 4), F(3, 16), F(1, 6), F(1, 6)]))
        # 全域の族では、同じ列 001 の底の支えに切れ目2が入る（傾きの範囲が (0,1) なので）
        self.assertEqual(solve(*FULL, 3)["state"]["table"][1]["floor"], ((0, 0), (2, 1)))

    def test_table_inline_limit(self):
        """[境界] n=9: table は [] で、table_sha256 は全部の行のダイジェスト。"""
        nine = solve(F(1, 6), F(1, 3), 9)
        self.assertEqual((nine["state"]["table_inline"], nine["state"]["table"]), (False, []))
        with mock.patch.object(ur, "TABLE_INLINE_LIMIT", 9):
            inline = ur.unknown_result({"family": "unknown_rotation", "label": "t", "split": "exploration", "a": F(1, 6), "b": F(1, 3), "n": 9})[0]
        self.assertEqual(len(inline["state"]["table"]), 60)
        self.assertEqual(ur.digest(inline["state"]["table"]), nine["state"]["table_sha256"])
        self.assertEqual([row["history"] for row in inline["state"]["table"]], sorted(row["history"] for row in inline["state"]["table"]))
        eight = solve(*FULL, 8)
        self.assertTrue(eight["state"]["table_inline"])
        self.assertEqual(ur.digest(eight["state"]["table"]), eight["state"]["table_sha256"])

    def test_horizon_not_computed_above_twelve(self):
        """[境界] n=13: horizon は "not_computed" で、check は "not_applicable"。全域でない族では、全域だけの check も同じ。"""
        result = solve(*FULL, 13)
        self.assertEqual((result["minimality"]["horizon"], result["checks"]["future_laws_separate_states"]), ("not_computed", ur.NA))
        self.assertTrue(all_checks_pass(result))
        part = solve(F(1, 5), F(2, 5), 3)["checks"]
        self.assertEqual([name for name, value in part.items() if value == ur.NA],
                         ["full_family_pairs_and_triples_uniform", "full_family_four_not_independent", "full_family_baseline_values"])
        self.assertEqual(solve(*FULL, 2)["checks"]["full_family_four_not_independent"], ur.NA)
        self.assertIs(solve(*FULL, 2)["checks"]["full_family_baseline_values"], True)
        self.assertIs(solve(*FULL, 1)["checks"]["full_family_pairs_and_triples_uniform"], True)


class T05InvalidInput(unittest.TestCase):
    def assert_rejected(self, text: str):
        code, out, err = run_text(text)
        self.assertEqual((code, out), (2, ""), text[:120])
        self.assertTrue(err.startswith("invalid input: ") and err.endswith("\n") and err.count("\n") == 1)

    def test_impossible_inputs(self):
        """[不可能な入力] どれも終了コード2で、標準出力は空、標準エラーに一行。"""
        good = case_json("unknown_rotation", F(1, 5), F(2, 5), 2)

        def changed(**fields):
            return request_text([dict(good, **fields)])

        def frac(num, den):
            return {"num": num, "den": den}

        bad = [
            changed(a=frac("-1", "5")),  # a < 0
            changed(b=frac("3", "5")),  # b > 1/2
            changed(b=frac("1", "5")),  # a = b
            changed(b=frac("1", "10")),  # a > b
            changed(n="0"), changed(n="-1"), changed(n="03"), changed(n="+3"), changed(n=" 3"), changed(n="3\n"), changed(n=3), changed(n="-0"), changed(n=""),
            changed(a=frac("1", "0")), changed(a=frac("1", "-2")), changed(a=frac(1, 5)), changed(a=frac("1", "05")),
            changed(a={"num": "1"}), changed(a={"num": "1", "den": "5", "x": "1"}), changed(a="1/5"),
            changed(family="rotation"), changed(family=1), changed(split="test"), changed(label=""), changed(label="日本語"), changed(label="a\tb"), changed(label=7),
            changed(features="rotation"),  # 余分なキー
            request_text([{key: value for key, value in good.items() if key != "split"}]),  # 欠けたキー
            request_text([good, good]),  # label の重複
            json.dumps({"schemaVersion": "2", "cases": [good]}),
            json.dumps({"schemaVersion": 1, "cases": [good]}),
            json.dumps({"cases": [good]}),
            json.dumps({"schemaVersion": "1", "cases": [good], "extra": []}),
            json.dumps({"schemaVersion": "1", "cases": {"0": good}}),
            json.dumps([good]),
            request_text([good, "x"]),
            "{not json",
            "",
        ]
        for text in bad:
            self.assert_rejected(text)

    def test_later_invalid_case_prints_nothing(self):
        """[不可能な入力] 全ての条件を先に検査する。二件目が不正なら、一件目も出力しない。"""
        good = case_json("unknown_rotation", *FULL, 1)
        self.assert_rejected(request_text([good, dict(good, label="second", n="0")]))

    def test_unreadable_request_and_unknown_arguments(self):
        """[不可能な入力] ファイルが読めない、UTF-8でない、知らないコマンドや引数は終了コード2。"""
        with tempfile.TemporaryDirectory() as folder:
            binary = Path(folder) / "binary.json"
            binary.write_bytes(b"\xff\xfe{}")
            good = Path(folder) / "good.json"
            good.write_text(request_text([]), encoding="utf-8")
            for argv in (["run", "--request", str(Path(folder) / "missing.json")], ["run", "--request", str(binary)], ["run"], ["explode"], [],
                         ["run", "--request", str(good), "--extra", "1"], ["run", "--req", str(good)],
                         ["check-artifact", "--request", str(good)], ["write-artifact", "--request", str(good), "--output", str(Path(folder) / "o.json")],
                         ["check-artifact", "--request", str(good), "--path", str(Path(folder) / "missing.json")],
                         ["check-artifact", "--request", str(good), "--path", str(binary)]):
                code, out, err = run_main(argv)
                self.assertEqual((code, out), (2, ""), argv)
                self.assertTrue(err.startswith("invalid input: "))

    def test_unreduced_fractions_and_boundary_values_are_accepted(self):
        """[不可能な入力] 既約でない分数は受け付け、出力は既約。a=0 と b=1/2 は有効。cases が空なら results は []。"""
        case = dict(case_json("unknown_rotation", F(1, 5), F(2, 5), 2), a={"num": "2", "den": "10"}, b={"num": "4", "den": "10"})
        code, out, _ = run_text(request_text([case]))
        result = json.loads(out)["results"][0]
        self.assertEqual((code, result["a"], result["b"]), (0, {"den": "5", "num": "1"}, {"den": "5", "num": "2"}))
        self.assertEqual(ur.canonical({key: value for key, value in result.items() if key != "label"}),
                         ur.canonical({key: value for key, value in solve(F(1, 5), F(2, 5), 2).items() if key != "label"}))
        full = dict(case_json("unknown_rotation", *FULL, 1), a={"num": "0", "den": "9"}, b={"num": "3", "den": "6"})
        code, out, _ = run_text(request_text([full]))
        self.assertEqual((code, json.loads(out)["results"][0]["derived"]["full_family"]), (0, True))
        code, out, _ = run_text(request_text([]))
        self.assertEqual((code, json.loads(out)["results"]), (0, []))
        self.assertEqual(json.loads(out)["results_sha256"], sha("[]"))


class T06Determinism(unittest.TestCase):
    def test_same_input_same_bytes(self):
        """[決定性] 同じ入力で二回実行して、バイトが同じ。"""
        text = request_text([case_json("unknown_rotation", F(1, 5), F(2, 5), 5), case_json("iid_control", F(1, 5), F(2, 5), 5), case_json("unknown_rotation", *FULL, 6)])
        first, second = run_text(text), run_text(text)
        self.assertEqual(first, second)
        self.assertEqual(first[0], 0)


class T07InformationCutoff(unittest.TestCase):
    def test_feature_functions_take_only_the_history_and_known_ends(self):
        """[情報の締切] 特徴の関数の引数は、列と a、b だけ。x_n、α、Φ を渡す引数は無い。"""
        self.assertEqual(list(inspect.signature(ur.flip_counts).parameters), ["seq"])
        self.assertEqual(list(inspect.signature(ur.baseline_keys).parameters), ["seq"])
        for function in (ur.cut_parts, ur.cut_feature, ur.feature_keys):
            self.assertEqual(list(inspect.signature(function).parameters), ["seq", "a", "b"])

    def test_features_do_not_change_with_the_next_coin(self):
        """[情報の締切] 同じ列に違う x_n を続けても、特徴は同じ。状態の表の特徴は、長さ n の列だけから決まる。"""
        seen = []
        buckets, atoms = ur.bucket_atoms(ur.iid_atoms(4), lambda seq: seen.append(seq) or ur.feature_keys(seq, F(1, 5), F(2, 5)))
        self.assertEqual((atoms, len(seen), {len(seq) for seq in seen}), (32, 16, {4}))
        for a, b in SMALL_INTERVALS:
            result = solve(a, b, 5)
            for row in result["state"]["table"]:
                lo, hi, floor, ceiling = ur.cut_parts(row["history"], a, b)
                self.assertEqual((row["beta_lo"], row["beta_hi"], row["floor"], row["ceiling"]), (lo, hi, floor, ceiling))


class T08NaiveRecomputation(unittest.TestCase):
    def test_flip_plane_recomputation_matches_methods_e_and_f(self):
        """[方法Eと方法Fの素朴な再計算] (β,ψ) の平面で制約を一本ずつ足した領域の面積と、本体の方法E、方法Fの一致（n<=6）。"""
        for a, b in SMALL_INTERVALS:
            for n in range(1, 7):
                regions = flip_regions(a, b, n)
                pieces = ur.enumerate_pieces(a, b, n)
                law, law_next = ur.law_of(pieces, b - a), ur.law_of(ur.extend(pieces, n), b - a)
                self.assertEqual({counts_of(history) for history in law}, set(regions))
                points = ur.breakpoints_for(a, b, n)
                for history, weight in law.items():
                    counts = counts_of(history)
                    region = regions[counts]
                    flip_part = clip(region, n, 1, -(counts[-1] + 1))  # ψ + nβ >= F_{n-1} + 1
                    self.assertEqual(weight, area(region) / (4 * (b - a)))
                    flip = law_next.get(history + ("1" if history[-1] == "0" else "0"), ZERO) / weight
                    self.assertEqual(flip, area(flip_part) / area(region))
                    integral, flip_integral = ur.trapezoid_integrals(history, points)
                    self.assertEqual((integral, flip_integral), (area(region), area(flip_part)))

    def test_grid_trapezoid_matches_method_e(self):
        """[方法Eと方法Fの素朴な再計算] 等間隔の格子の上の台形則（多角形も Farey の分点も使わない）と、方法Eの一致。"""
        for a, b in ((F(1, 5), F(2, 5)), FULL, (F(1, 4), F(1, 2)), (F(1, 10), F(1, 8))):
            for n in (1, 2, 3, 5):
                for row in solve(a, b, n)["state"]["table"]:
                    total, flip_total = grid_integrals(counts_of(row["history"]), a, b)
                    self.assertEqual(row["w"], total / (4 * (b - a)))
                    self.assertEqual(row["p"] if row["B"] == 0 else 1 - row["p"], flip_total / total)

    def test_breakpoints_need_denominator_n_and_the_interval_ends(self):
        """[方法Eと方法Fの素朴な再計算] 分点の分母を n-1 までにすると flip_formula_matches が偽、2a と 2b を外すと history_probability_matches も偽。"""
        a, b, n = F(1, 5), F(2, 5), 3
        case = {"family": "unknown_rotation", "label": "t", "split": "exploration", "a": a, "b": b, "n": n}
        self.assertEqual(ur.breakpoints_for(a, b, n), [F(2, 5), F(1, 2), F(2, 3), F(4, 5)])
        short = ur.unknown_result(case, breakpoints=ur.breakpoints_for(a, b, n - 1))[0]["checks"]
        self.assertEqual((short["history_probability_matches"], short["flip_formula_matches"]), (True, False))
        inner = ur.unknown_result(case, breakpoints=[F(1, 2), F(2, 3)])[0]["checks"]
        self.assertEqual((inner["history_probability_matches"], inner["flip_formula_matches"]), (False, False))
        self.assertEqual([name for name, value in short.items() if value is False], ["flip_formula_matches"])
        # 全域の族では、0 と 1 がもともと分点なので、端を外した分点というものが無い
        self.assertEqual(ur.breakpoints_for(*FULL, 3), [F(0), F(1, 3), F(1, 2), F(2, 3), F(1)])

    def test_point_law_is_the_known_rotation_law(self):
        """[方法Eと方法Fの素朴な再計算] M12: 列の確率は、回転数を知っている族の確率 w_+(2α)/2 の、α についての平均（証明の式）。"""
        a, b, n = F(1, 5), F(2, 5), 4
        for row in solve(a, b, n)["state"]["table"]:
            counts = ur.flip_counts(row["history"])
            points = ur.breakpoints_for(a, b, n)
            average = sum(((ur.band_shape(counts, x)[0] + ur.band_shape(counts, y)[0]) / 2 * (y - x) for x, y in zip(points, points[1:])), ZERO) / (2 * (b - a))
            self.assertEqual(row["w"], average / 2)


class T09Mirror(unittest.TestCase):
    def test_mirror_family_shares_the_listed_values(self):
        """[鏡映] (a,b) と (1/2-b,1/2-a) で、列の数、face、markov_k、BV、full_history のrisk、risk_by_length、horizon が同じ。"""
        pairs = [(exploration("unk:a=0:b=1/4:n=10"), exploration("unk:a=1/4:b=1/2:n=10")),
                 (solve(F(1, 10), F(1, 8), 6), solve(F(3, 8), F(2, 5), 6)), (solve(F(1, 6), F(1, 3), 5), solve(F(1, 6), F(1, 3), 5))]
        for left, right in pairs:
            n = left["n"]
            self.assertEqual((right["a"], right["b"]), (HALF - left["b"], HALF - left["a"]))
            self.assertEqual(left["enumeration"]["histories"], right["enumeration"]["histories"])
            for name in ["face", "BV", "full_history"] + [f"markov_{k}" for k in ur.MARKOV_ORDERS if k <= n]:
                self.assertEqual(brier(left, name), brier(right, name), name)
            self.assertEqual(left["risk_by_length"], right["risk_by_length"])
            self.assertEqual(left["minimality"], right["minimality"])
            for ell, (x, y) in enumerate(zip(left["closed_forms"]["lag"], right["closed_forms"]["lag"]), start=1):
                self.assertEqual(x + y if ell % 2 else x - y, 1 if ell % 2 else 0)
        left, right = pairs[0]
        for name in ("count", "count_face", "run"):  # 個数と連の長さは、鏡映で同じにならない
            self.assertNotEqual(brier(left, name), brier(right, name), name)

    def test_flipping_odd_times_gives_the_mirror_law(self):
        """[鏡映] 奇数の時刻のコインだけを反転した列は、M_{1/2-b,1/2-a} の法則を持つ（M0 の3）。全部の反転では法則が変わらない。"""
        for a, b in ((F(1, 10), F(1, 8)), (F(1, 5), F(2, 5)), (F(0), F(1, 4))):
            law = ur.law_of(ur.enumerate_pieces(a, b, 7), b - a)
            mirror = ur.law_of(ur.enumerate_pieces(HALF - b, HALF - a, 7), b - a)
            flipped = {"".join(ch if t % 2 == 0 else "10"[int(ch)] for t, ch in enumerate(history)): weight for history, weight in law.items()}
            self.assertEqual(flipped, mirror)
            self.assertEqual({history.translate(ur.FLIP_ALL): weight for history, weight in law.items()}, law)


class T10NegativeControl(unittest.TestCase):
    def test_counts_match_proposals(self):
        """[負の対照] invalid の列の数と区分の数（設計15節、提案Aの8.2節）。全ての原子を数え、全ての区分でちょうど半分。"""
        invalid = [0, 0, 0, 0, 4, 16, 56, 148, 360]
        bc = [2, 4, 8, 16, 30, 50, 74, 110, 154]
        bvc = [2, 4, 8, 16, 30, 56, 96, 140, 194]
        for n in range(1, 10):
            result = solve_iid(*FULL, n)
            self.assertEqual(set(result["checks"].values()), {True}, n)
            self.assertEqual((result["atoms"], result["invalid_prefixes"]), (2 ** (n + 1), invalid[n - 1]))
            self.assertEqual((result["predictors"]["BC"]["classes"], result["predictors"]["BVC"]["classes"]), (bc[n - 1], bvc[n - 1]))
            self.assertEqual(result["predictors"]["full_history"]["classes"], 2**n)
            self.assertEqual({entry["brier"] for entry in result["predictors"].values()}, {F(1, 4)})
        part = solve_iid(F(1, 5), F(2, 5), 8)
        self.assertEqual((part["invalid_prefixes"], part["predictors"]["BV"]["classes"], part["predictors"]["BC"]["classes"], part["predictors"]["BVC"]["classes"]), (198, 40, 60, 98))
        self.assertEqual(part["checks"]["valid_iff_balanced"], ur.NA)
        self.assertEqual([name for name, value in part["checks"].items() if value is True], list(ur.IID_CHECKS[:4]))
        self.assertEqual(sorted(solve_iid(*FULL, 7)["predictors"]), sorted(["face", "count", "count_face", "run", "markov_1", "markov_2", "markov_3", "markov_5", "BV", "BC", "BVC", "full_history"]))

    def test_invalid_prefixes_are_kept_in_one_bucket_per_face(self):
        """[負の対照] 族に入らない列を捨てない。invalid は B ごとに一つの区分にまとまり、そこでも次が表はちょうど半分。"""
        buckets, atoms = ur.bucket_atoms(ur.iid_atoms(6), lambda seq: ur.feature_keys(seq, *FULL))
        invalid = {key: cell for key, cell in buckets["BC"].items() if key[1] == ("invalid",)}
        self.assertEqual((atoms, sorted(invalid), [cell for _, cell in sorted(invalid.items())]), (128, [("0", ("invalid",)), ("1", ("invalid",))], [[16, 8], [16, 8]]))
        self.assertEqual(sum(cell[0] for cell in buckets["BC"].values()), 128)

    def test_leaky_feature_is_detected(self):
        """[負の対照] 特徴に x_n を混ぜると、every_bucket_exactly_half が偽になる。"""
        leaky_atoms = ((seq + str(upcoming), upcoming) for seq, upcoming in ur.iid_atoms(5))  # 列の末尾に x_n が混ざった版
        buckets, atoms = ur.bucket_atoms(leaky_atoms, lambda seq: {"face": f"B={seq[-1]}", "count": f"c={seq.count('1')}"})
        summary = ur.iid_summary(buckets, atoms)
        self.assertEqual((summary["face"]["all_half"], summary["count"]["all_half"]), (False, False))
        self.assertEqual(summary["face"]["brier"], 0)
        clean = ur.iid_summary(*ur.bucket_atoms(ur.iid_atoms(5), ur.baseline_keys))
        self.assertTrue(all(entry["all_half"] and entry["brier"] == F(1, 4) for entry in clean.values()))

    def test_balanced_check_and_validity_by_definition(self):
        """[負の対照] M1 の3: 累積和による balanced の判定は、全ての窓の組を調べる定義どおりの判定と同じ。全域の族では valid と同じ。"""
        for n in range(1, 10):
            for seq in all_sequences(n):
                word = [int(seq[t] != seq[t - 1]) for t in range(1, n)]
                self.assertEqual(ur.is_balanced(word), balanced_by_definition(word))
                self.assertEqual(ur.cut_feature(seq, *FULL)[0] == "valid", balanced_by_definition(word), seq)
        self.assertTrue(ur.is_balanced([]) and ur.is_balanced([1]) and not ur.is_balanced([1, 1, 0, 0]))

    def test_same_valid_set_gives_same_control_output(self):
        """[負の対照] 出力は valid な列の集合だけで決まる。区間が違っても、同じ数になることがある。"""
        first, second = solve_iid(F(1, 41), F(2, 41), 5), solve_iid(F(1, 100), F(1, 50), 5)
        strip = lambda result: {key: value for key, value in result.items() if key not in ("a", "b", "label")}
        self.assertEqual(strip(first), strip(second))
        self.assertEqual(first["invalid_prefixes"], 2**5 - 10)


class T11ChecksAreNotVacuous(unittest.TestCase):
    def test_wrong_interval_in_closed_forms_fails_the_checks(self):
        """[check が形だけでないこと] 閉じた式に別の (a,b) を渡すと、方法Eと方法Fを比べる check が偽になる。"""
        names = ("state_count_matches", "history_probability_matches", "flip_formula_matches", "face_risk_closed_form", "pair_law_closed_form")
        for (a, b), other, n in ((FULL, (F(1, 5), F(2, 5)), 5), ((F(1, 5), F(2, 5)), FULL, 5), ((F(1, 10), F(1, 8)), (F(1, 10), F(1, 4)), 6)):
            case = {"family": "unknown_rotation", "label": "t", "split": "exploration", "a": a, "b": b, "n": n}
            wrong = ur.unknown_result(case, closed_form_ab=other)[0]["checks"]
            self.assertEqual([wrong[name] for name in names], [False] * 5, (a, b))
            right = ur.unknown_result(case, closed_form_ab=(a, b))[0]
            self.assertEqual(ur.canonical(right), ur.canonical(solve(a, b, n) | {"label": "t"}))

    def test_strict_comparison_is_exact(self):
        """[check が形だけでないこと] strict は、gap が正のときだけ true。0 は false。"""
        for a, b in SMALL_INTERVALS:
            for n in (1, 2, 4):
                result = solve(a, b, n)
                for entry in result["comparisons"]:
                    self.assertEqual(entry["gap"], brier(result, entry["baseline"]) - brier(result, "BC"))
                    self.assertEqual(entry["strict"], entry["gap"] > 0)
                    self.assertGreaterEqual(entry["gap"], 0)
        gaps = {entry["baseline"]: entry for entry in solve(*FULL, 3)["comparisons"]}
        self.assertEqual((gaps["count"]["gap"], gaps["count"]["strict"], gaps["run"]["gap"], gaps["run"]["strict"]), (0, False, F(1, 72), True))

    def test_risk_identities_recomputed_from_tables(self):
        """[check が形だけでないこと] brier は表の Σ w p(1-p)。直近 k 個の基準は R_H(k)。列の全体は状態の表から。"""
        for a, b in SMALL_INTERVALS:
            result = solve(a, b, 6)
            for name, entry in result["predictors"].items():
                if "table" in entry:
                    self.assertEqual(entry["brier"], sum(row["w"] * row["p"] * (1 - row["p"]) for row in entry["table"]))
                    self.assertEqual((sum(row["w"] for row in entry["table"]), entry["classes"]), (1, len(entry["table"])))
                    self.assertEqual([row["key"] for row in entry["table"]], sorted(row["key"] for row in entry["table"]))
            table = result["state"]["table"]
            self.assertEqual(brier(result, "full_history"), sum(row["w"] * row["p"] * (1 - row["p"]) for row in table))
            for k in (1, 2, 3, 5):
                self.assertEqual(brier(result, f"markov_{k}"), result["risk_by_length"][k])
                self.assertEqual(brier(result, f"markov_{k}"), solve(a, b, k)["risk_by_length"][k])
            self.assertEqual(brier(result, "face"), (a + b) * (1 - a - b))
            self.assertEqual(brier(result, "none"), F(1, 4))


class T12SelectHoldout(unittest.TestCase):
    COUNTS = {"unk-full": (6, 2), "unk-wide": (1200, 3), "unk-mid": (2368, 3), "unk-narrow": (3744, 3), "unk-edge0": (928, 2),
              "unk-edgehalf": (928, 2), "unk-sym": (448, 2), "unk-small": (6028, 3), "iid-unk": (3836, 1), "iid-unk-full": (2, 1)}

    def test_strata_counts(self):
        """[select-holdout] 層ごとの候補の数と件数。unk-full は6（採用案の変更）、合計は19,488、区間は548個で相異なる。"""
        strata = ur.holdout_strata()
        self.assertEqual([name for name, *_ in strata], list(self.COUNTS))
        labels, intervals = [], set()
        for name, family, pairs, lengths, count in strata:
            candidates = ur.holdout_candidates(family, pairs, lengths)
            self.assertEqual((len(candidates), count), self.COUNTS[name], name)
            labels += [case["label"] for case in candidates]
            if name not in ("unk-full", "iid-unk-full", "unk-small", "iid-unk"):
                self.assertEqual(len(set(pairs)), len(pairs))
                self.assertFalse(intervals & set(pairs))
                intervals |= set(pairs)
        self.assertEqual((len(labels), len(set(labels)), len(intervals)), (19488, 19488, 548))
        self.assertEqual({max(a.denominator, b.denominator) in (23, 29, 31, 37, 46, 58, 62, 74) for a, b in intervals}, {True})
        self.assertEqual(set(strata[7][2]), intervals)  # unk-small は、六つの層の区間の全部
        self.assertEqual(sorted(strata[0][3]), [35, 36, 37, 38, 39, 40])
        registered = json.loads(REGISTERED.read_text(encoding="utf-8"))["cases"]
        self.assertFalse(set(labels) & {case["label"] for case in registered})
        self.assertFalse(intervals & {(F(int(c["a"]["num"]), int(c["a"]["den"])), F(int(c["b"]["num"]), int(c["b"]["den"]))) for c in registered})

    def test_selection_bytes_for_dummy_seeds(self):
        """[select-holdout] でたらめな種での標準出力（改行を含む）のSHA-256（採用案の値）。選ばれた条件は計算しない。"""
        expected = {"0" * 64: "b663b34ec845cc6872ad74b16897c675d16c9009d82389462a619728a5f028c9",
                    "f" * 64: "59307599fb5d643f22c9250bfc06108b056a25da04bba64467b72c69646cfd31"}
        for seed, digest in expected.items():
            code, out, err = run_main(["select-holdout", "--seed", seed])
            self.assertEqual((code, err, hashlib.sha256(out.encode("ascii")).hexdigest()), (0, "", digest))
            self.assertEqual(run_main(["select-holdout", "--seed", seed])[1], out)
            document = json.loads(out)
            self.assertEqual(out, ur.canonical(document) + "\n")
            self.assertEqual((len(document["cases"]), {case["split"] for case in document["cases"]}), (22, {"holdout"}))
            cases = ur.parse_request(out)  # そのまま run の入力の検査を通る（計算はしない）
            self.assertEqual([case["label"] for case in cases], [ur.case_label("unk" if case["family"] == "unknown_rotation" else "iid-unk", case["a"], case["b"], case["n"]) for case in cases])
            self.assertEqual([case["family"] for case in cases], ["unknown_rotation"] * 20 + ["iid_control"] * 2)

    def test_selection_order_within_stratum(self):
        """[select-holdout] 層の中は sha256(種 + ":" + ラベル) の昇順。出力は層の順。"""
        seed = "0123456789abcdef" * 4
        selected = ur.select_holdout(seed)["cases"]
        position = 0
        for _, family, pairs, lengths, count in ur.holdout_strata():
            labels = [case["label"] for case in ur.holdout_candidates(family, pairs, lengths)]
            ranked = sorted(labels, key=lambda label: (hashlib.sha256(f"{seed}:{label}".encode("ascii")).hexdigest(), label))
            self.assertEqual([case["label"] for case in selected[position : position + count]], ranked[:count])
            position += count
        self.assertEqual(position, 22)

    def test_bad_seed_is_rejected(self):
        """[select-holdout] 種が小文字の十六進64桁でなければ、終了コード2。"""
        for seed in ("0" * 63, "0" * 65, "F" * 64, "g" * 64, "", "0" * 64 + "\n"):
            code, out, err = run_main(["select-holdout", "--seed", seed])
            self.assertEqual((code, out), (2, ""), repr(seed))

    def test_labels(self):
        """[select-holdout] ラベルの書き方: 既約の p/q、0 は 0、1/2 は 1/2。"""
        self.assertEqual(ur.case_label("unk", F(0), F(1, 2), 36), "unk:a=0:b=1/2:n=36")
        self.assertEqual(ur.case_label("unk", F(2, 37), HALF - F(2, 37), 28), "unk:a=2/37:b=33/74:n=28")
        self.assertEqual(ur.case_label("iid-unk", F(4, 37), F(16, 37), 8), "iid-unk:a=4/37:b=16/37:n=8")


class T13Commands(unittest.TestCase):
    def test_exit_code_one_writes_the_whole_output(self):
        """[コマンド] horizon を探す範囲を2にすると、全域の族の n=1 は "not_found"。check は false、終了コード1で、出力は全部書かれる。"""
        case = {"family": "unknown_rotation", "label": "unk:a=0:b=1/2:n=1", "split": "exploration", "a": F(0), "b": HALF, "n": 1}
        short = ur.unknown_result(case, horizon_limit=2)[0]
        self.assertEqual((short["minimality"]["horizon"], short["checks"]["future_laws_separate_states"]), ("not_found", False))
        self.assertEqual([name for name, value in short["checks"].items() if value is False], ["future_laws_separate_states"])
        self.assertEqual(ur.unknown_result(case, horizon_limit=3)[0]["minimality"]["horizon"], 3)
        with mock.patch.object(ur, "compute_case", lambda item: ur.unknown_result(item, horizon_limit=2)):
            code, out, err = run_text(request_text([case_json("unknown_rotation", *FULL, 1), case_json("unknown_rotation", *FULL, 2)]))
        document = json.loads(out)
        self.assertEqual((code, err, len(document["results"])), (1, "", 2))
        self.assertEqual(document["results"][0]["minimality"], {"horizon": "not_found"})
        self.assertEqual(out, ur.canonical(document) + "\n")
        self.assertEqual(document["results_sha256"], ur.digest(document["results"]))

    def test_write_and_check_artifact(self):
        """[コマンド] write-artifact と check-artifact。meta は照合の対象外で、results は run と同じ。"""
        text = request_text([case_json("unknown_rotation", F(1, 5), F(2, 5), 4), case_json("iid_control", *FULL, 4)])
        with tempfile.TemporaryDirectory() as folder:
            request, artifact = Path(folder) / "request.json", Path(folder) / "artifact.json"
            request.write_text(text, encoding="utf-8")
            code, out, err = run_main(["write-artifact", "--request", str(request), "--path", str(artifact)])
            self.assertEqual((code, err), (0, ""))
            raw = artifact.read_bytes()
            self.assertTrue(raw.endswith(b"}\n") and raw.isascii())
            stored = json.loads(raw)
            self.assertEqual(sorted(stored), ["meta", "results", "results_sha256", "schemaVersion"])
            self.assertEqual(raw.decode("ascii"), ur.canonical(stored) + "\n")
            run_document = json.loads(run_main(["run", "--request", str(request)])[1])
            self.assertEqual((stored["results"], stored["results_sha256"]), (run_document["results"], run_document["results_sha256"]))
            self.assertEqual(json.loads(out)["results_sha256"], stored["results_sha256"])
            self.assertEqual(stored["meta"]["configuration"]["check_values"], {"false": "0", "not_applicable": "3", "true": "25"})
            self.assertEqual(stored["meta"]["display"]["cases"]["unk:a=1/5:b=2/5:n=4"]["brier"]["face"], "0.2400000000")
            code, out, _ = run_main(["check-artifact", "--request", str(request), "--path", str(artifact)])
            self.assertEqual((code, json.loads(out)["results_match"], json.loads(out)["results_sha256_matches"]), (0, True, True))
            # meta を変えても照合は通る。results を変えると通らない。
            artifact.write_text(ur.canonical(dict(stored, meta={})) + "\n", encoding="ascii")
            self.assertEqual(run_main(["check-artifact", "--request", str(request), "--path", str(artifact)])[0], 0)
            stored["results"][0]["risk_by_length"][0]["num"] = "2"
            artifact.write_text(ur.canonical(stored) + "\n", encoding="ascii")
            code, out, _ = run_main(["check-artifact", "--request", str(request), "--path", str(artifact)])
            self.assertEqual((code, json.loads(out)["results_match"]), (1, False))
            artifact.write_text("[]\n", encoding="ascii")
            self.assertEqual(run_main(["check-artifact", "--request", str(request), "--path", str(artifact)])[0], 2)

    def test_isolated_subprocess_reproduces_checkpoint_stdout(self):
        """[コマンド] python3 -I（スクリプトのフォルダが読み込みの経路に入らない形）で、照合点の標準出力がそのまま出る。"""
        cases = [case_json(family, a, b, n) for family, (a, b), n, _, _ in CHECKPOINTS]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "request.json"
            path.write_text(request_text(cases), encoding="utf-8")
            done = subprocess.run([sys.executable, "-I", "-B", str(SCRIPT), "run", "--request", str(path)], capture_output=True, cwd=folder)
            bad = subprocess.run([sys.executable, "-I", "-B", str(SCRIPT), "run", "--request", str(Path(folder) / "none.json")], capture_output=True, cwd=folder)
        self.assertEqual((done.returncode, done.stderr), (0, b""))
        self.assertEqual(hashlib.sha256(done.stdout).hexdigest(), "a0827677456eff7d261c8b463a9ba0d9a0c071907f479dd90bafe6912462165b")
        self.assertEqual((bad.returncode, bad.stdout), (2, b""))


class T14ProcedureAgreement(unittest.TestCase):
    def test_line_splitting_matches_all_bands(self):
        """[進め方の照合] 直線で分けて内点で定義を評価する進め方と、全ての帯で切る定義どおりの進め方で、列の法則が同じ。"""
        for a, b in SMALL_INTERVALS + ((F(1, 100), F(1, 50)), (F(3, 8), F(2, 5))):
            for length in range(0, 8):
                self.assertEqual(ur.law_of(ur.enumerate_pieces(a, b, length), b - a), all_bands_law(a, b, length), (a, b, length))

    def test_pieces_and_prefix_laws(self):
        """[進め方の照合] 一つの列に部分が一つ。先頭の法則（周辺化）は、その長さで直接に求めた面積と同じ。"""
        for a, b in SMALL_INTERVALS:
            pieces = ur.enumerate_pieces(a, b, 8)
            self.assertEqual(len({history for history, _ in pieces}), len(pieces))
            laws = ur.marginal_laws(ur.law_of(pieces, b - a), 8)
            for k in range(9):
                self.assertEqual(laws[k], ur.law_of(ur.enumerate_pieces(a, b, k), b - a))
            self.assertEqual(laws[0], {"": 1})

    def test_pruned_horizon_matches_extending_every_state(self):
        """[進め方の照合] M3 の3: 分かれた状態を伸ばさない進め方と、全部の状態を伸ばす進め方で、未来の長さが同じ。"""
        conditions = [(FULL, n) for n in range(1, 8)] + [((F(1, 5), F(2, 5)), n) for n in range(1, 7)]
        conditions += [((F(1, 10), F(1, 8)), 4), ((F(1, 4), F(1, 2)), 3), ((F(1, 6), F(1, 3)), 5), ((F(99, 400), F(101, 400)), 3)]
        for (a, b), n in conditions:
            pruned = ur.separation_horizon(ur.enumerate_pieces(a, b, n), 12)
            self.assertEqual(pruned, brute_horizon(a, b, n, 12), (a, b, n))
            self.assertIsNotNone(pruned, (a, b, n))
            self.assertEqual(pruned, solve(a, b, n)["minimality"]["horizon"])
        self.assertIsNone(ur.separation_horizon(ur.enumerate_pieces(*FULL, 1), 2))
        self.assertIsNone(brute_horizon(*FULL, 1, 2))

    def test_trapezoid_with_and_without_skipping(self):
        """[進め方の照合] 傾きの範囲の外の分点を飛ばす台形則と、飛ばさない台形則で、値が同じ。"""
        for a, b in SMALL_INTERVALS:
            for n in (1, 2, 3, 6, 8):
                points = ur.breakpoints_for(a, b, n)
                for row in solve(a, b, n)["state"]["table"]:
                    skipped = ur.trapezoid_integrals(row["history"], points, row["beta_lo"], row["beta_hi"])
                    self.assertEqual(skipped, ur.trapezoid_integrals(row["history"], points))
                    self.assertIn(row["beta_lo"], points)
                    self.assertIn(row["beta_hi"], points)

    def test_support_formula_matches_definition(self):
        """[進め方の照合] 二点ごとの傾きの式（S1、S2）による C_n と、定義どおりの C_n が、全ての二値列で同じ（n<=8）。"""
        for a, b in SMALL_INTERVALS + ((F(1, 100), F(1, 50)), (F(1, 3), F(1, 2))):
            for n in range(1, 9):
                for seq in all_sequences(n):
                    self.assertEqual(ur.cut_feature(seq, a, b), definition_cut(seq, a, b), (a, b, seq))

    def test_farey_recurrence_and_state_count_formula(self):
        """[進め方の照合] M2: Farey 列の漸化式は総当たりと同じ。列の数の式は、証明の形（区切りの数え上げ）と同じ。"""
        for order in range(1, 30):
            self.assertEqual(list(ur.farey(order)), sorted({F(p, q) for q in range(1, order + 1) for p in range(q + 1)}))
        for a, b in SMALL_INTERVALS + ((F(1, 100), F(1, 50)), (F(1, 3), F(1, 2))):
            for n in range(1, 16):
                inner = [f for f in ur.farey(max(n - 1, 1)) if 2 * a < f < 2 * b] if n > 1 else []
                self.assertEqual(ur.state_count_formula(a, b, n), 2 * ((len(inner) + 1) * n - sum(f.denominator for f in inner)))
        totient = lambda q: sum(1 for p in range(1, q + 1) if math.gcd(p, q) == 1)
        for n in range(1, 20):  # 全域の族では、長さ n-1 の balanced な語の数の2倍
            self.assertEqual(ur.state_count_formula(*FULL, n), 2 * (1 + sum((n - i) * totient(i) for i in range(1, n))))

    def test_triangle_integral_matches_unit_trapezoids(self):
        """[進め方の照合] 三角波の原始関数の式と、整数の点で区切った台形の和が同じ。"""
        distance = lambda z: abs(z - 2 * round(z / 2))
        for a, b in SMALL_INTERVALS:
            for ell in range(1, 13):
                low, high = 2 * a * ell, 2 * b * ell
                knots = sorted({low, high} | {F(k) for k in range(math.ceil(low), math.floor(high) + 1)})
                total = sum(((distance(x) + distance(y)) / 2 * (y - x) for x, y in zip(knots, knots[1:])), ZERO)
                self.assertEqual(ur.lag_formula(a, b, ell), total / (2 * (b - a) * ell))


class T15FutureHorizon(unittest.TestCase):
    def test_number_of_distinct_laws_grows_until_all_differ(self):
        """[未来の長さ] 全域の族の n=3 で、続く h 枚の分布の種類は、h=1,2,3 の順に 2、6、8。"""
        base = ur.law_of(ur.enumerate_pieces(*FULL, 3), HALF)
        kinds, pairs = [], {}
        for h in (1, 2, 3):
            laws = {state: {} for state in base}
            for history, weight in ur.law_of(ur.enumerate_pieces(*FULL, 3 + h), HALF).items():
                laws[history[:3]][history[3:]] = weight / base[history[:3]]
            kinds.append(len({tuple(sorted(law.items())) for law in laws.values()}))
            pairs[h] = {frozenset((s, t)) for s in laws for t in laws if s < t and laws[s] == laws[t]}
        self.assertEqual(kinds, [2, 6, 8])
        self.assertEqual(pairs[2], {frozenset(("001", "100")), frozenset(("011", "110"))})
        self.assertTrue(pairs[3] <= pairs[2] <= pairs[1])  # h で分かれた組は、h+1 でも分かれている

    def test_horizon_readings(self):
        """[未来の長さ] 全域の族の n=1 で3、(1/5,2/5) の n=3 で1、(1/10,1/8) の n=10 で7、(99/400,101/400) の n=3 で2。"""
        self.assertEqual(solve(*FULL, 1)["minimality"]["horizon"], 3)
        self.assertEqual(solve(F(1, 5), F(2, 5), 3)["minimality"]["horizon"], 1)
        self.assertEqual(len({row["p"] for row in solve(F(1, 5), F(2, 5), 3)["state"]["table"]}), 8)
        self.assertEqual(exploration("unk:a=1/10:b=1/8:n=10")["minimality"]["horizon"], 7)
        self.assertEqual(solve(F(99, 400), F(101, 400), 3)["minimality"]["horizon"], 2)
        self.assertEqual([solve(F(1, 5), F(2, 5), n)["minimality"]["horizon"] for n in range(1, 7)], [1, 1, 1, 2, 3, 4])
        self.assertEqual(solve(*FULL, 9)["minimality"]["horizon"], 6)
        self.assertEqual(solve(*FULL, 9)["enumeration"]["histories"], 152)

    def test_complement_states_are_compared_as_coins(self):
        """[未来の長さ] 比べるのはコインの分布。全域の族の n=1 の二つの状態は、h=1,2 では同じ分布で、h=3 で分かれる。"""
        four = ur.law_of(ur.enumerate_pieces(*FULL, 4), HALF)
        for h in (1, 2):
            laws = [{} for _ in "01"]
            for history, weight in four.items():
                laws[int(history[0])][history[1 : 1 + h]] = laws[int(history[0])].get(history[1 : 1 + h], ZERO) + 2 * weight
            self.assertEqual(laws[0], laws[1])
        self.assertNotEqual({h[1:]: w for h, w in four.items() if h[0] == "0"}, {h[1:]: w for h, w in four.items() if h[0] == "1"})


class T16EntropyBound(unittest.TestCase):
    def test_sufficient_condition_for_m7_part_3(self):
        """[M7 の3] 探索の条件の全ての k<=n で、4(k+1)R_H(k) <= floor(log2 N_{a,b}(k+1))。全域の族の k=1,2 では等号。"""
        checked = 0
        for result in exploration_document()["results"]:
            if result["family"] != "unknown_rotation":
                continue
            for k, risk in enumerate(result["risk_by_length"]):
                bound = ur.state_count_formula(result["a"], result["b"], k + 1).bit_length() - 1
                self.assertLessEqual(4 * (k + 1) * risk, bound, (result["label"], k))
                if result["derived"]["full_family"] and k in (1, 2):
                    self.assertEqual(4 * (k + 1) * risk, bound)
                checked += 1
        self.assertEqual(checked, sum(result["n"] + 1 for result in exploration_document()["results"] if result["family"] == "unknown_rotation"))

    def test_state_count_bound(self):
        """[M7 の3] n>=2 なら N_{a,b}(n) <= N_{0,1/2}(n) <= n^3。"""
        for n in range(2, 60):
            full = ur.state_count_formula(*FULL, n)
            self.assertLessEqual(full, n**3)
            for a, b in SMALL_INTERVALS:
                self.assertLessEqual(ur.state_count_formula(a, b, n), full)
        self.assertEqual((ur.state_count_formula(*FULL, 1), ur.state_count_formula(*FULL, 2)), (2, 4))  # n=1 では 2 > 1


class T17SelectionMoments(unittest.TestCase):
    def test_second_moment_values(self):
        """[正常系] M8 の2: 選んだ M 個の表の数の二次のモーメント。全域の族では M/4（独立な公平コインと同じ）。"""
        for n in (1, 2, 3, 5, 8):
            for entry in solve(*FULL, n)["selection"]:
                self.assertEqual(entry["second_moment"], F(entry["M"], 4))
                self.assertEqual(entry["M"], len(range(entry["c"], n, entry["s"])))
        entries = {(entry["s"], entry["c"]): entry for entry in solve(F(1, 5), F(2, 5), 3)["selection"]}
        self.assertEqual((entries[(1, 0)]["second_moment"], entries[(2, 0)]["second_moment"], entries[(4, 2)]["second_moment"]), (F(3, 10), F(1, 4), F(1, 4)))
        self.assertEqual(len(solve(F(1, 5), F(2, 5), 6)["selection"]), 10)
        # 上界 |ρ_ℓ| <= 1/(4(b-a)ℓ) と、頻度の二乗の誤差の上界（M8 の2）
        for a, b in SMALL_INTERVALS:
            result = solve(a, b, 8)
            for ell, kappa in enumerate(result["closed_forms"]["lag"], start=1):
                self.assertLessEqual(abs(1 - 2 * kappa), 1 / (4 * (b - a) * ell))
            for entry in result["selection"]:
                count, s = entry["M"], entry["s"]
                harmonic = sum((F(1, d) for d in range(1, count)), ZERO)
                self.assertLessEqual(entry["second_moment"] / count**2, (1 + harmonic / (2 * s * (b - a))) / (4 * count))


if __name__ == "__main__":
    unittest.main()
