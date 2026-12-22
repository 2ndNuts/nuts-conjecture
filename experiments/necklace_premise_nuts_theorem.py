#!/usr/bin/env python3
"""ネックレス前提形ナッツ定理の厳密な検証（実装A）。

仮定は、首飾り（二値の列）の切れ方だけで書く。「全ての偶数長の区間が、真ん中の一本の切れ目で、
偶奇が許す限り公平に分かれる」（中央公平）。計算する族は四つである。

    iid_control    独立な公平コイン（負の対照）。長さ n の全ての語を、定義どおりに調べる
    words          ずれ C までの中央公平な語（長さ M まで）と、その先頭 n 個の集合
    rotation       傾きが既知の、位相が一様な回転の過程 S_γ（有理数と二次の無理数）
    uniform_slope  傾きが (a,b) の上で一様な S_{a,b}

コマンド:

    run             --request <path>                    正規のJSONを標準出力へ書く
    write-artifact  --request <path> --output <path>    run の出力に meta を足して、ファイルへ書く
    check-artifact  --request <path> --path <path>      計算し直して、ファイルと照合する
    select-holdout  --seed <64桁の十六進>                封印の後の条件を選ぶ

決まりは、tasks/necklace-premise-nuts-theorem-20261125/ の design-contract.md と adopted-proposal.md に従う。
証拠になる数は、整数、fractions.Fraction、Q(√d) の元（整数の三つ組）だけで持つ。浮動小数点は使わない。
標準ライブラリだけを使い、この一つのファイルで閉じる。

終了コード: 0（全ての check が true か "not_applicable"）、1（false の check がある）、2（入力が不正）。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from bisect import bisect_left
from collections import Counter
from fractions import Fraction
from itertools import accumulate
from math import gcd, isqrt
from operator import sub

if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)

MARKOV_ORDERS = (2, 4, 7)
ROTATION_TABLE_LIMIT = 34  # rotation の表を出力に入れる n の上限
UNIFORM_TABLE_LIMIT = 8  # uniform_slope の表を出力に入れる n の上限
IID_N_LIMIT = 20
WORDS_M_LIMIT = {1: 104, 2: 24, 3: 20}
ROTATION_N_LIMIT = 1200
UNIFORM_N_LIMIT = 40
NA = "not_applicable"
NOT_FOUND = "not_found"
ZERO, ONE, QUARTER, EIGHTH = Fraction(0), Fraction(1), Fraction(1, 4), Fraction(1, 8)

IID_CHECKS = (
    "all_prefixes_kept",
    "every_bucket_exactly_half",
    "every_risk_is_quarter",
    "balanced_count_matches_formula",
    "undetermined_count_matches_formula",
    "every_balanced_word_extends",
    "balanced_implies_central_fair",
    "even_count_form_equals_central_fair",
    "necklace_bisection_exists",
    "short_words_fair_equals_balanced",
)
WORDS_CHECKS = (
    "prefix_counts_nonincreasing",
    "doubling_inequality_holds",
    "balanced_count_matches_formula",
    "prefix_sets_contain_balanced",
    "long_extension_forces_balanced_prefix",
    "window_difference_within_bound",
    "pair_words_are_fair",
    "prefix_count_at_least_pair_bound",
    "pair_process_risk_at_least_eighth",
    "short_extension_forces_balanced_prefix",
    "window_difference_within_short_bound",
    "stabilization_matches_formula",
)
SHARED_CHECKS = (
    "total_probability_is_one",
    "word_count_matches",
    "stationary_marginals_match",
    "undetermined_count_matches",
    "none_risk_closed_form",
    "risk_within_entropy_bound",
    "no_predictor_beats_full_history",
)
ROTATION_CHECKS = SHARED_CHECKS + (
    "floor_and_ceiling_forms_agree",
    "words_are_central_fair",
    "window_counts_floor_or_ceiling",
    "rational_phase_single_cycle",
    "full_history_risk_closed_form",
    "coin_lift_matches_rotation_coin",
    "coin_component_count_matches_parity",
    "cyclic_family_recovered",
)
UNIFORM_CHECKS = SHARED_CHECKS + (
    "support_is_balanced_words",
    "history_probability_matches",
    "next_probability_matches",
    "markov_risk_matches_shorter_history",
    "full_history_risk_nonincreasing",
    "strict_over_none_matches_theorem",
    "full_family_baseline_values",
)

popcount = int.bit_count if hasattr(int, "bit_count") else (lambda value: bin(value).count("1"))


# ---------------------------------------------------------------------------
# 1. 数: Q(√d) の元
# ---------------------------------------------------------------------------


class Quad:
    """(p + q√d) / r。p, q, r は整数で、r > 0、三つの最大公約数は1。d = 1 のときは q = 0（有理数）。

    d は平方因子を持たない整数（2以上）か1。同じ d どうしでだけ演算する。比較は、差の符号で厳密に決める。
    """

    __slots__ = ("p", "q", "r", "d")

    def __init__(self, p: int, q: int, r: int, d: int):
        if r < 0:
            p, q, r = -p, -q, -r
        common = gcd(gcd(p, q), r)
        if common > 1:
            p, q, r = p // common, q // common, r // common
        self.p, self.q, self.r, self.d = p, q, r, d

    @classmethod
    def of(cls, a: Fraction, b: Fraction, d: int) -> "Quad":
        """a + b√d。"""
        return cls(a.numerator * b.denominator, b.numerator * a.denominator, a.denominator * b.denominator, d)

    def _lift(self, other) -> "Quad":
        if isinstance(other, Quad):
            return other
        other = Fraction(other)
        return Quad(other.numerator, 0, other.denominator, self.d)

    def __add__(self, other) -> "Quad":
        other = self._lift(other)
        return Quad(self.p * other.r + other.p * self.r, self.q * other.r + other.q * self.r, self.r * other.r, self.d)

    def __neg__(self) -> "Quad":
        return Quad(-self.p, -self.q, self.r, self.d)

    def __sub__(self, other) -> "Quad":
        return self + (-self._lift(other))

    def __mul__(self, other) -> "Quad":
        other = self._lift(other)
        return Quad(
            self.p * other.p + self.d * self.q * other.q, self.p * other.q + self.q * other.p, self.r * other.r, self.d
        )

    def scaled(self, num: int, den: int = 1) -> "Quad":
        """有理数 num/den を掛ける。"""
        return Quad(self.p * num, self.q * num, self.r * den, self.d)

    def inverse(self) -> "Quad":
        norm = self.p * self.p - self.d * self.q * self.q
        if norm == 0:
            raise ZeroDivisionError("Quad の逆数: 0 の逆数は無い")
        return Quad(self.p * self.r, -self.q * self.r, norm, self.d)

    def sign(self) -> int:
        p, q = self.p, self.q
        if q == 0:
            return (p > 0) - (p < 0)
        if p == 0:
            return (q > 0) - (q < 0)
        if (p > 0) == (q > 0):
            return 1 if p > 0 else -1
        larger_rational = p * p > self.d * q * q
        return ((p > 0) - (p < 0)) if larger_rational else ((q > 0) - (q < 0))

    def floor(self) -> int:
        return (self.p + floor_root_multiple(self.q, self.d)) // self.r

    def frac(self) -> "Quad":
        return self - self.floor()

    def is_zero(self) -> bool:
        return self.p == 0 and self.q == 0

    def __eq__(self, other) -> bool:
        if not isinstance(other, (Quad, int, Fraction)):
            return NotImplemented
        other = self._lift(other)
        return (self.p, self.q, self.r) == (other.p, other.q, other.r)

    def __hash__(self) -> int:
        return hash((self.p, self.q, self.r))

    def __lt__(self, other) -> bool:
        return (self - other).sign() < 0

    def __le__(self, other) -> bool:
        return (self - other).sign() <= 0

    def __gt__(self, other) -> bool:
        return (self - other).sign() > 0

    def __ge__(self, other) -> bool:
        return (self - other).sign() >= 0

    def parts(self) -> tuple:
        """(a, b)。値は a + b√d。"""
        return Fraction(self.p, self.r), Fraction(self.q, self.r)

    def __repr__(self) -> str:
        return f"Quad({self.p}, {self.q}, {self.r}, d={self.d})"


def floor_root_multiple(q: int, d: int) -> int:
    """⌊q√d⌋ を、整数の平方根で厳密に求める。"""
    square = q * q * d
    root = isqrt(square)
    if q >= 0 or root * root == square:
        return root if q >= 0 else -root
    return -root - 1


def floors_along(step: Quad, start: Quad, count: int) -> list:
    """[⌊start + t·step⌋ for t in range(count)]。整数の演算だけで求める。"""
    d = step.d
    den = step.r * start.r
    step_p, step_q = step.p * start.r, step.q * start.r
    base_p, base_q = start.p * step.r, start.q * step.r
    if step_q == 0 and base_q == 0:
        return [(base_p + t * step_p) // den for t in range(count)]
    return [(base_p + t * step_p + floor_root_multiple(base_q + t * step_q, d)) // den for t in range(count)]


# ---------------------------------------------------------------------------
# 2. 正規のJSON
# ---------------------------------------------------------------------------


def plain(value):
    """整数を十進の文字列に、分数を {"den","num"} に、Q(√d) の元を {"a","b"} に直す。浮動小数点を受け取ったら止まる。"""
    if isinstance(value, (bool, str)):
        return value
    if isinstance(value, int):
        return str(value)
    if isinstance(value, Fraction):
        return {"den": str(value.denominator), "num": str(value.numerator)}
    if isinstance(value, Quad):
        a, b = value.parts()
        return {"a": plain(a), "b": plain(b)}
    if isinstance(value, (list, tuple)):
        return [plain(item) for item in value]
    if isinstance(value, dict):
        if not all(isinstance(key, str) for key in value):
            raise TypeError("正規のJSONのキーは文字列だけ")
        return {key: plain(item) for key, item in value.items()}
    raise TypeError(f"正規のJSONに書けない値: {type(value).__name__}（整数、分数、Q(√d) の元のほかの数は使わない）")


def canonical(value) -> str:
    """正規のJSON: キーは符号位置の昇順、区切りは , と : だけ、ASCIIだけ。改行は付けない。"""
    return json.dumps(plain(value), sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def digest(value) -> str:
    return hashlib.sha256(canonical(value).encode("ascii")).hexdigest()


# ---------------------------------------------------------------------------
# 3. 入力
# ---------------------------------------------------------------------------


class InvalidInput(Exception):
    """終了コード2にする入力の不正。"""


_INTEGER = re.compile(r"0|-?[1-9][0-9]*")
_SPLITS = ("exploration", "validation", "holdout")
_CASE_KEYS = {
    "iid_control": ("family", "label", "split", "n"),
    "words": ("family", "label", "split", "C", "n", "M"),
    "rotation": ("family", "label", "split", "slope", "n"),
    "uniform_slope": ("family", "label", "split", "a", "b", "n"),
}


def _integer(value, name: str) -> int:
    if not isinstance(value, str) or not _INTEGER.fullmatch(value):
        raise InvalidInput(f"{name} must be an integer string")
    return int(value)


def _exact_keys(obj, keys, name: str) -> None:
    if not isinstance(obj, dict) or set(obj) != set(keys):
        raise InvalidInput(f"{name} must be an object with exactly the keys {sorted(keys)}")


def _fraction(obj, name: str) -> Fraction:
    _exact_keys(obj, ("num", "den"), name)
    num, den = _integer(obj["num"], f"{name}.num"), _integer(obj["den"], f"{name}.den")
    if den < 1:
        raise InvalidInput(f"{name}.den must be at least 1")
    return Fraction(num, den)


def is_squarefree(d: int) -> bool:
    return all(d % (k * k) for k in range(2, isqrt(d) + 1))


def _slope(obj, name: str) -> Quad:
    _exact_keys(obj, ("d", "a", "b"), name)
    d = _integer(obj["d"], f"{name}.d")
    a, b = _fraction(obj["a"], f"{name}.a"), _fraction(obj["b"], f"{name}.b")
    if d < 1:
        raise InvalidInput(f"{name}.d must be at least 1")
    if d == 1 and b != 0:
        raise InvalidInput(f"{name}: d = 1 requires b = 0")
    if d >= 2 and (b == 0 or not is_squarefree(d)):
        raise InvalidInput(f"{name}: d >= 2 requires a squarefree d and b != 0")
    slope = Quad.of(a, b, d)
    if not (slope.sign() > 0 and (slope - 1).sign() < 0):
        raise InvalidInput(f"{name} must lie strictly between 0 and 1")
    return slope


def parse_request(text: str) -> list:
    """入力の全体を検査して、条件の一覧を返す。一件でも不正なら InvalidInput。"""
    try:
        document = json.loads(text)
    except (ValueError, RecursionError):
        raise InvalidInput("request is not JSON") from None
    _exact_keys(document, ("cases", "schemaVersion"), "request")
    if document["schemaVersion"] != "1":
        raise InvalidInput('schemaVersion must be "1"')
    if not isinstance(document["cases"], list):
        raise InvalidInput("cases must be an array")
    cases, seen = [], set()
    for index, raw in enumerate(document["cases"]):
        name = f"cases[{index}]"
        if not isinstance(raw, dict):
            raise InvalidInput(f"{name} must be an object")
        family = raw.get("family")
        if not isinstance(family, str) or family not in _CASE_KEYS:
            raise InvalidInput(f"{name}.family is unknown")
        _exact_keys(raw, _CASE_KEYS[family], name)
        label, split = raw["label"], raw["split"]
        if not isinstance(split, str) or split not in _SPLITS:
            raise InvalidInput(f"{name}.split is unknown")
        if not isinstance(label, str) or not label or any(not 0x20 <= ord(ch) <= 0x7E for ch in label):
            raise InvalidInput(f"{name}.label must be a non-empty printable ASCII string")
        if label in seen:
            raise InvalidInput(f"{name}.label is duplicated")
        seen.add(label)
        n = _integer(raw["n"], f"{name}.n")
        if n < 1:
            raise InvalidInput(f"{name}.n must be at least 1")
        case = {"family": family, "label": label, "split": split, "n": n}
        if family == "iid_control":
            if n > IID_N_LIMIT:
                raise InvalidInput(f"{name}.n must be at most {IID_N_LIMIT}")
        elif family == "words":
            deviation, length = _integer(raw["C"], f"{name}.C"), _integer(raw["M"], f"{name}.M")
            if deviation not in WORDS_M_LIMIT:
                raise InvalidInput(f"{name}.C must be 1, 2 or 3")
            if not n <= length <= WORDS_M_LIMIT[deviation]:
                raise InvalidInput(f"{name} must satisfy n <= M <= {WORDS_M_LIMIT[deviation]}")
            case.update(C=deviation, M=length)
        elif family == "rotation":
            if n > ROTATION_N_LIMIT:
                raise InvalidInput(f"{name}.n must be at most {ROTATION_N_LIMIT}")
            case["slope"] = _slope(raw["slope"], f"{name}.slope")
        else:
            a, b = _fraction(raw["a"], f"{name}.a"), _fraction(raw["b"], f"{name}.b")
            if not ZERO <= a < b <= ONE:
                raise InvalidInput(f"{name} must satisfy 0 <= a < b <= 1")
            if n > UNIFORM_N_LIMIT:
                raise InvalidInput(f"{name}.n must be at most {UNIFORM_N_LIMIT}")
            case.update(a=a, b=b)
        cases.append(case)
    return cases


# ---------------------------------------------------------------------------
# 4. 語の定義（中央のずれ、偶数の区間だけの形、窓の差）と、数え上げの式
# ---------------------------------------------------------------------------


def text_sums(word: str) -> list:
    """語（'0' と '1' の文字列。左端が y_0）の累積和 S(0..len)。"""
    return list(accumulate(map(int, word), initial=0))


def bits_sums(word: int, length: int) -> list:
    """語（整数。y_i がビット i）の累積和 S(0..length)。"""
    if length == 0:
        return [0]
    return list(accumulate(map(int, format(word, f"0{length}b")[::-1]), initial=0))


def window_profile(sums: list, stop_when_all_broken: bool = False) -> tuple:
    """語の全ての窓を、定義どおりに調べる。

    返すのは (中央のずれの絶対値の最大, 偶数の区間だけの形を満たすか, 窓の差の最大, 長さごとの (最小, 最大))。
    stop_when_all_broken を立てると、「ずれが1以下」「偶数の区間だけの形」「窓の差が1以下」の三つが
    全部破れた所で止める（そのとき、返す最大は「破れている」ことだけを表す）。
    """
    size = len(sums) - 1
    deviation, even_form, spread, extremes = 0, True, 0, []
    for length in range(1, size + 1):
        counts = list(map(sub, sums[length:], sums))  # counts[s] = c(s, length)
        low, high = min(counts), max(counts)
        extremes.append((low, high))
        spread = max(spread, high - low)
        if 2 * length <= size:
            for first, second in set(zip(counts, counts[length:])):  # 区間 [s, s+2·length) の前半と後半
                deviation = max(deviation, abs(second - first))
                if (first + second) % 2 == 0 and second != first:
                    even_form = False
        if stop_when_all_broken and deviation > 1 and not even_form and spread > 1:
            break
    return deviation, even_form, spread, extremes


def central_deviation(sums: list) -> int:
    """全ての偶数長の区間にわたる |Δ(s,L)| の最大（区間が無ければ0）。"""
    return window_profile(sums)[0]


def window_difference(sums: list) -> int:
    """同じ長さの二つの窓の、1の数の差の最大。1以下が balanced。"""
    size, spread = len(sums) - 1, 0
    for length in range(1, size + 1):
        counts = list(map(sub, sums[length:], sums))
        spread = max(spread, max(counts) - min(counts))
    return spread


def totients(limit: int) -> list:
    """Euler の関数 φ(0..limit)。"""
    phi = list(range(limit + 1))
    for p in range(2, limit + 1):
        if phi[p] == p:
            for k in range(p, limit + 1, p):
                phi[k] -= phi[k] // p
    return phi


def balanced_count(n: int) -> int:
    """g(n) = 1 + Σ_{i=1}^{n} (n+1-i) φ(i)。長さ n の balanced な語の数。"""
    phi = totients(n)
    return 1 + sum((n + 1 - i) * phi[i] for i in range(1, n + 1))


def undetermined_count(n: int) -> int:
    """r(n) = Σ_{i=1}^{n+1} φ(i) = g(n+1) - g(n)。"""
    return sum(totients(n + 1)[1:])


def coprime_count(a: Fraction, b: Fraction, q: int) -> int:
    """φ_{a,b}(q) = #{p: gcd(p,q) = 1, a < p/q < b}。端は含まない。"""
    first = (a.numerator * q) // a.denominator + 1
    last = -((-b.numerator * q) // b.denominator) - 1
    return sum(1 for p in range(first, last + 1) if gcd(p, q) == 1)


def interval_word_count(a: Fraction, b: Fraction, n: int) -> int:
    """W_{a,b}(n) = (n+1) + Σ_{q=2}^{n} (n+1-q) φ_{a,b}(q)。"""
    return (n + 1) + sum((n + 1 - q) * coprime_count(a, b, q) for q in range(2, n + 1))


def interval_undetermined_count(a: Fraction, b: Fraction, n: int) -> int:
    """1 + Σ_{q=2}^{n+1} φ_{a,b}(q) = W_{a,b}(n+1) - W_{a,b}(n)。"""
    return 1 + sum(coprime_count(a, b, q) for q in range(2, n + 2))


def ceil_log2(value: int) -> int:
    """2^j >= value となる最小の整数 j。"""
    return (value - 1).bit_length()


def sigma(n: int) -> int:
    """そろい始める長さ σ(n)（K2 の6）。"""
    if n <= 5:
        return n
    return 9 if n == 8 else n + n // 3


def brier_of(buckets) -> Fraction:
    """区分 (重み, 次が1の重み) の並びから、Brier risk Σ w·p(1-p) を求める。"""
    total = None
    for weight, ones in buckets:
        term = ones * (weight - ones) * (weight.inverse() if isinstance(weight, Quad) else 1 / weight)
        total = term if total is None else total + term
    return total


# ---------------------------------------------------------------------------
# 5. iid_control: 独立な公平コイン（負の対照）
# ---------------------------------------------------------------------------

_FAIR, _EVEN, _BALANCED, _NEXT0, _NEXT1 = 1, 2, 4, 8, 16


def classify_word(word: int, n: int) -> int:
    """語を定義どおりに調べて、性質を一つの整数にまとめる。

    ビット: 中央公平、偶数の区間だけの形、balanced、0を足しても balanced、1を足しても balanced。
    """
    deviation, even_form, spread, _ = window_profile(bits_sums(word, n), stop_when_all_broken=True)
    code = (_FAIR if deviation <= 1 else 0) | (_EVEN if even_form else 0)
    if spread <= 1:
        code |= _BALANCED
        if window_difference(bits_sums(word, n + 1)) <= 1:
            code |= _NEXT0
        if window_difference(bits_sums(word | (1 << n), n + 1)) <= 1:
            code |= _NEXT1
    return code


def premise_key(code: int) -> str:
    if not code & _FAIR:
        return "s=unfair"
    if not code & _BALANCED:
        return "s=fair"
    following = {_NEXT0: "0", _NEXT1: "1", _NEXT0 | _NEXT1: "both"}.get(code & (_NEXT0 | _NEXT1), "none")
    return f"s=balanced|next={following}"


def iid_keys(word: int, n: int, code: int) -> dict:
    """基準ごとの区分の鍵。受け取るのは、観測した語と、語から決まる性質だけである（y_n は受け取らない）。"""
    last = word >> (n - 1)
    count = popcount(word)
    run = 1
    while run < n and (word >> (n - 1 - run)) & 1 == last:
        run += 1
    keys = {"last": last, "count": count, "count_last": (count, last), "run": (last, run)}
    for order in MARKOV_ORDERS:
        if order <= n:
            keys[f"markov_{order}"] = word >> (n - order)
    keys["premise"] = premise_key(code)
    keys["full_history"] = word
    return keys


def iid_atoms(n: int):
    """長さ n の全ての語と、次の一個。2^(n+1) 個の、同じ重みの原子。"""
    for word in range(1 << n):
        yield word, 0
        yield word, 1


def bucket_atoms(atoms, keys_of) -> tuple:
    """原子 (語, 次の一個) を、基準ごとの区分に数える。keys_of が受け取るのは、語だけである。

    返すのは ({基準: {鍵: [原子の数, 次が1の原子の数]}}, 数えた原子の数)。
    """
    buckets, count, seen, keys = {}, 0, None, None
    for word, upcoming in atoms:
        count += 1
        if word != seen:
            seen, keys = word, keys_of(word)
        for name, key in keys.items():
            cell = buckets.setdefault(name, {}).setdefault(key, [0, 0])
            cell[0] += 1
            cell[1] += upcoming
    return buckets, count


def iid_summary(buckets: dict, atoms: int) -> dict:
    """基準ごとに、全ての区分で次が1の原子がちょうど半分か（all_half）、Brier risk、区分の数。"""
    summary = {}
    for name, table in buckets.items():
        shapes = Counter((total, ones) for total, ones in table.values())
        summary[name] = {
            "all_half": all(2 * ones == total for total, ones in shapes),
            "brier": sum((times * Fraction(ones * (total - ones), total * atoms) for (total, ones), times in shapes.items()), ZERO),
            "classes": len(table),
        }
    return summary


def has_fair_bisection(word: int, n: int) -> bool:
    """長さ n/2 の窓 [s, s+n/2)（0 <= s < n/2）のどれかが、1をちょうど半分含むか。"""
    half, ones = n // 2, popcount(word)
    mask = (1 << half) - 1
    return any(2 * popcount((word >> start) & mask) == ones for start in range(half))


def iid_result(case: dict) -> dict:
    n = case["n"]
    codes = bytearray(classify_word(word, n) for word in range(1 << n))
    tally = Counter(codes)

    def having(mask: int) -> int:
        return sum(times for code, times in tally.items() if code & mask == mask)

    counts = {
        "balanced": having(_BALANCED),
        "central_fair": having(_FAIR),
        "even_count_form": having(_EVEN),
        "undetermined": having(_BALANCED | _NEXT0 | _NEXT1),
        "words": len(codes),
    }
    closed = {"balanced": balanced_count(n), "undetermined": undetermined_count(n)}
    buckets, atoms = bucket_atoms(iid_atoms(n), lambda word: iid_keys(word, n, codes[word]))
    predictors = iid_summary(buckets, atoms)
    checks = {
        "all_prefixes_kept": atoms == 2 ** (n + 1) and counts["words"] == 2**n,
        "every_bucket_exactly_half": all(entry["all_half"] for entry in predictors.values()),
        "every_risk_is_quarter": all(entry["brier"] == QUARTER for entry in predictors.values()),
        "balanced_count_matches_formula": counts["balanced"] == closed["balanced"],
        "undetermined_count_matches_formula": counts["undetermined"] == closed["undetermined"],
        "every_balanced_word_extends": all(code & (_NEXT0 | _NEXT1) for code in tally if code & _BALANCED),
        "balanced_implies_central_fair": all(code & _FAIR for code in tally if code & _BALANCED),
        "even_count_form_equals_central_fair": all(bool(code & _FAIR) == bool(code & _EVEN) for code in tally),
        "necklace_bisection_exists": NA,
        "short_words_fair_equals_balanced": NA,
    }
    if n % 2 == 0:
        checks["necklace_bisection_exists"] = all(
            has_fair_bisection(word, n) for word in range(1 << n) if popcount(word) % 2 == 0
        )
    if n <= 5:
        checks["short_words_fair_equals_balanced"] = counts["central_fair"] == counts["balanced"]
    assert tuple(checks) == IID_CHECKS
    return {
        "family": "iid_control", "label": case["label"], "split": case["split"], "n": n, "atoms": atoms,
        "counts": counts, "closed_forms": closed, "p_central_fair": Fraction(counts["central_fair"], 2**n),
        "predictors": predictors, "checks": checks,
    }


# ---------------------------------------------------------------------------
# 6. words: ずれ C までの中央公平な語
# ---------------------------------------------------------------------------

_FAIR_LEVELS = {}  # C -> [長さ0の語の一覧, 長さ1の語の一覧, ...]。語は整数（y_i がビット i）
_DOUBLING_OK = {}  # (C, 長さ) -> 倍にする不等式が、その長さの全ての語で成り立つか


def extend_fair_level(level: list, length: int, deviation: int) -> list:
    """長さ length の語の一覧から、長さ length+1 の、ずれ deviation までの中央公平な語の一覧を作る。

    親の語は全ての区間で条件を満たしているので、調べるのは、足した玉を含む偶数長の区間
    [length+1-2L, length+1)（L = 1..⌊(length+1)/2⌋）だけである。親の末尾 j 個の1の数を T(j) と書くと、
    足した玉が b のとき、この区間の中央のずれは 2T(L-1) - T(2L-1) + b になる。
    """
    if length == 0:
        return [0, 1]
    half, bit, grown = (length + 1) // 2, 1 << length, []
    for word in level:
        tail = list(accumulate(map(int, format(word, f"0{length}b")), initial=0))  # tail[j] = T(j)
        shifts = [2 * near - far for near, far in zip(tail[:half], tail[1::2])]
        low, high = min(shifts), max(shifts)
        if -deviation <= low and high <= deviation:
            grown.append(word)
        if -deviation <= low + 1 and high + 1 <= deviation:
            grown.append(word | bit)
    return grown


def fair_levels(deviation: int, length: int) -> list:
    """長さ 0..length の、ずれ deviation までの中央公平な語の一覧。一度並べたものは、使い回す。"""
    levels = _FAIR_LEVELS.setdefault(deviation, [[0]])
    while len(levels) <= length:
        levels.append(extend_fair_level(levels[-1], len(levels) - 1, deviation))
    return levels[: length + 1]


def doubling_holds(deviation: int, length: int, level: list) -> bool:
    """長さ length の全ての語と、2^k | length となる全ての k >= 1 で |S(length) - 2^k S(length/2^k)| <= C(2^k - 1)。"""
    key = (deviation, length)
    if key not in _DOUBLING_OK:
        ok, power = True, 2
        while ok and length % power == 0:
            mask, bound = (1 << (length // power)) - 1, deviation * (power - 1)
            ok = all(abs(popcount(word) - power * popcount(word & mask)) <= bound for word in level)
            power *= 2
        _DOUBLING_OK[key] = ok
    return _DOUBLING_OK[key]


def pair_word(choice: int, length: int, shift: int) -> int:
    """組の並び（組 i の一個目が choice のビット i、二個目がその反対）を、shift 個ずらして読んだ、長さ length の語。"""
    word = 0
    for position in range(length):
        index = position + shift
        word |= (((choice >> (index // 2)) & 1) ^ (index % 2)) << position
    return word


def pair_words(length: int, shift: int) -> set:
    """組（01 か 10）を並べた列を、shift 個ずらして読んだ、長さ length の語の集合。"""
    return {pair_word(choice, length, shift) for choice in range(1 << ((length + shift + 1) // 2))}


def pair_process_law(length: int) -> dict:
    """組の過程（ずらしを公平に選び、各組を独立に公平に選ぶ）の、長さ length の語の法則。原子を全部並べる。"""
    law = {}
    for shift in (0, 1):
        pairs = (length + shift + 1) // 2
        for choice in range(1 << pairs):
            word = pair_word(choice, length, shift)
            law[word] = law.get(word, ZERO) + Fraction(1, 2 * 2**pairs)
    return law


def pair_process_risk(n: int) -> Fraction:
    """組の過程の R_H(n)。長さ n+1 の語の法則から求める。"""
    law, bit = pair_process_law(n + 1), 1 << n
    risk = ZERO
    for word in {word & (bit - 1) for word in law}:
        zero, one = law.get(word, ZERO), law.get(word | bit, ZERO)
        risk += zero * one / (zero + one)
    return risk


def pair_word_formula(n: int) -> int:
    return 2 if n == 1 else 2 ** ((n + 1) // 2) + 2 ** (1 + n // 2) - 2


def words_result(case: dict) -> dict:
    deviation, n, length = case["C"], case["n"], case["M"]
    levels = fair_levels(deviation, length)
    mask = (1 << n) - 1
    balanced = {word for word in levels[n] if window_difference(bits_sums(word, n)) <= 1}
    prefix_sets = [{word & mask for word in levels[m]} for m in range(n, length + 1)]
    prefix_counts = [len(prefixes) for prefixes in prefix_sets]
    final = prefix_sets[-1]
    spread = max(window_difference(bits_sums(word, n)) for word in final)
    long_room, short_room = max(n, 2 * n - 4), n + n // 3
    window_bound, short_bound = 3 * deviation // 2, max(3 * deviation // 2, 2 * deviation - 1)
    stabilization, expected_stabilization = NA, NA
    if deviation == 1:
        stabilization = next((n + i for i, size in enumerate(prefix_counts) if size == len(balanced)), NOT_FOUND)
        expected_stabilization = sigma(n)
    closed = {
        "balanced": balanced_count(n), "pair_words": NA, "proved_room": long_room, "window_bound": window_bound,
        "short_room": short_room, "short_window_bound": short_bound, "stabilization": expected_stabilization,
    }
    checks = {
        "prefix_counts_nonincreasing": all(later <= earlier for earlier, later in zip(prefix_counts, prefix_counts[1:])),
        "doubling_inequality_holds": all(doubling_holds(deviation, m, levels[m]) for m in range(1, length + 1)),
        "balanced_count_matches_formula": len(balanced) == closed["balanced"],
        "prefix_sets_contain_balanced": all(balanced <= prefixes for prefixes in prefix_sets),
        "long_extension_forces_balanced_prefix": NA,
        "window_difference_within_bound": NA,
        "pair_words_are_fair": NA,
        "prefix_count_at_least_pair_bound": NA,
        "pair_process_risk_at_least_eighth": NA,
        "short_extension_forces_balanced_prefix": NA,
        "window_difference_within_short_bound": NA,
        "stabilization_matches_formula": NA,
    }
    if length >= long_room:
        checks["window_difference_within_bound"] = spread <= window_bound
        if deviation == 1:
            checks["long_extension_forces_balanced_prefix"] = final == balanced
    if length >= short_room:
        checks["window_difference_within_short_bound"] = spread <= short_bound
        if deviation == 1:
            checks["short_extension_forces_balanced_prefix"] = final == balanced
    pair = NA
    if deviation == 1:
        checks["stabilization_matches_formula"] = stabilization == (
            expected_stabilization if length >= expected_stabilization else NOT_FOUND
        )
    else:
        pair = {"brier": pair_process_risk(n), "words": len(pair_words(n, 0) | pair_words(n, 1))}
        closed["pair_words"] = pair_word_formula(n)
        longest = set(levels[length])
        checks["pair_words_are_fair"] = all(
            word in longest and central_deviation(bits_sums(word, length)) <= deviation
            for word in pair_words(length, 0) | pair_words(length, 1)
        )
        checks["prefix_count_at_least_pair_bound"] = prefix_counts[-1] >= pair["words"] == closed["pair_words"]
        checks["pair_process_risk_at_least_eighth"] = pair["brier"] >= EIGHTH
    assert tuple(checks) == WORDS_CHECKS
    return {
        "family": "words", "label": case["label"], "split": case["split"], "C": deviation, "n": n, "M": length,
        "fair_counts": [len(level) for level in levels], "balanced": len(balanced),
        "prefix_counts": prefix_counts, "prefix_max_window_difference": spread, "stabilization": stabilization,
        "closed_forms": closed, "pair": pair, "checks": checks,
    }


# ---------------------------------------------------------------------------
# 7. rotation: 傾きが既知の回転の過程 S_γ
# ---------------------------------------------------------------------------


def floor_word(slope: Quad, phase: Quad, length: int) -> list:
    """切り捨ての形 ℓ_{γ,θ}(t) = ⌊γ(t+1)+θ⌋ - ⌊γt+θ⌋（t = 0..length-1）。定義どおりに求める。"""
    floors = floors_along(slope, phase, length + 1)
    return [floors[t + 1] - floors[t] for t in range(length)]


def ceiling_word(slope: Quad, phase: Quad, length: int) -> list:
    """切り上げの形 ℓ'_{γ,θ}(t) = ⌈γ(t+1)+θ⌉ - ⌈γt+θ⌉。⌈z⌉ = -⌊-z⌋ を使う。"""
    floors = floors_along(-slope, -phase, length + 1)
    return [floors[t] - floors[t + 1] for t in range(length)]


def cross_point(word: list, times: list, n: int) -> bool:
    """位相が区切り frac(-tγ) を越えるときの入れ替え。玉 t-1 が0から1に、玉 t が1から0に変わる（端は一個だけ）。

    返すのは、入れ替える前の値が (0, 1) だったか。
    """
    ok = True
    for t in times:
        if t >= 1:
            ok = ok and word[t - 1] == 0
            word[t - 1] = 1
        if t <= n:
            ok = ok and word[t] == 1
            word[t] = 0
    return ok


def rotation_cells(slope: Quad, n: int) -> tuple:
    """方法E。位相の区切り frac(-tγ)（0 <= t <= n+1）を厳密に並べ、区画ごとに長さ n+1 の語を作る。

    最初の区画だけ中点から定義どおりに作り、あとは区切りを昇順に越えるごとに玉を入れ替える。
    返すのは (区画の端の一覧（最後は1）, 区画ごとの語の一覧, 入れ替えが定義と矛盾しなかったか)。
    """
    d, groups = slope.d, {}
    for t in range(n + 2):
        groups.setdefault(slope.scaled(-t).frac(), []).append(t)
    points = sorted(groups)
    bounds = points + [Quad(1, 0, 1, d)]
    word = floor_word(slope, (bounds[0] + bounds[1]).scaled(1, 2), n + 1)
    words, consistent = ["".join(map(str, word))], set(word) <= {0, 1}
    for point in points[1:]:
        consistent = cross_point(word, groups[point], n) and consistent
        words.append("".join(map(str, word)))
    consistent = cross_point(word, groups[points[0]], n) and consistent  # 一周して、最初の語に戻る
    return bounds, words, consistent and "".join(map(str, word)) == words[0]


def forms_agree(slope: Quad, bounds: list, words: list, n: int) -> bool:
    """どの区画でも、切り捨ての形の語が左端と中点で、切り上げの形の語が中点と右端で、その区画の語に等しいか。"""
    for index, text in enumerate(words):
        low, high = bounds[index], bounds[index + 1]
        middle = (low + high).scaled(1, 2)
        word = [int(ch) for ch in text]
        if not (
            floor_word(slope, low, n + 1) == word
            and floor_word(slope, middle, n + 1) == word
            and ceiling_word(slope, middle, n + 1) == word
            and ceiling_word(slope, high, n + 1) == word
        ):
            return False
    return True


def rotation_history_risk(slope: Quad, n: int):
    """方法F。R_H(n) は、点 frac(-(n+1)γ) が区切り {frac(-tγ): 0 <= t <= n} に一致すれば0、
    しなければ、両隣までの距離 a、b で ab/(a+b)。区切りは、一つずつ挿入して並べる。"""
    points = []
    for t in range(n + 1):
        point = slope.scaled(-t).frac()
        index = bisect_left(points, point)
        if index == len(points) or points[index] != point:
            points.insert(index, point)
    fresh = slope.scaled(-(n + 1)).frac()
    index = bisect_left(points, fresh)
    if index < len(points) and points[index] == fresh:
        return Quad(0, 0, 1, slope.d)
    before = fresh - points[index - 1]
    after = (points[index] if index < len(points) else Quad(1, 0, 1, slope.d)) - fresh
    return before * after * (before + after).inverse()


def coin_cells(slope: Quad, n: int) -> dict:
    """定義 x_t = 1{frac(Φ+tα) >= 1/2}（α = γ/2、0 <= t <= n）から作った、長さ n+1 のコインの列の法則。

    Φ の区切り frac(-tα)、frac(1/2-tα) を厳密に並べ、区画ごとに中点で定義を評価する。
    """
    d, alpha = slope.d, slope.scaled(1, 2)
    half = Quad(1, 0, 2, d)
    cuts = set()
    for t in range(n + 1):
        cuts.add(alpha.scaled(-t).frac())
        cuts.add((half - alpha.scaled(t)).frac())
    bounds = sorted(cuts) + [Quad(1, 0, 1, d)]
    law = {}
    for low, high in zip(bounds, bounds[1:]):
        middle = (low + high).scaled(1, 2)
        whole = floors_along(alpha, middle, n + 1)  # ⌊Φ+tα⌋
        doubled = floors_along(slope, middle.scaled(2), n + 1)  # ⌊2(Φ+tα)⌋。frac >= 1/2 は、差が1であることと同じ
        coins = "".join(str(doubled[t] - 2 * whole[t]) for t in range(n + 1))
        law[coins] = law[coins] + (high - low) if coins in law else high - low
    return law


def coin_components(p: int, q: int) -> list:
    """状態 (j, x) を (j+1, x xor W_j) で進めた巡回ごとの、x = 1 の状態の数（昇順）。W_j = ⌊(j+1)p/q⌋ - ⌊jp/q⌋。"""
    steps = [((j + 1) * p) // q - (j * p) // q for j in range(q)]
    seen, heads = set(), []
    for start in ((j, x) for j in range(q) for x in (0, 1)):
        if start in seen:
            continue
        state, ones = start, 0
        while state not in seen:
            seen.add(state)
            ones += state[1]
            state = ((state[0] + 1) % q, state[1] ^ steps[state[0]])
        heads.append(ones)
    return sorted(heads)


def is_single_cycle(table: dict) -> bool:
    """「先頭の一個を除いて、決まっている次の一個を足す」写像が、表の全部の語の一巡になるか。"""
    start = min(table)
    current, steps = start, 0
    while steps <= len(table):
        weight, ones = table[current]
        if not (ones.is_zero() or ones == weight):
            return False
        current = current[1:] + ("0" if ones.is_zero() else "1")
        steps += 1
        if current not in table:
            return False
        if current == start:
            return steps == len(table)
    return False


def rotation_result(case: dict, closed_form_slope: Quad = None) -> dict:
    """closed_form_slope は、閉じた式に渡す傾き（test が、check が形だけでないことを確かめるために替える）。"""
    slope, n = case["slope"], case["n"]
    formula_slope = slope if closed_form_slope is None else closed_form_slope
    d = slope.d
    zero, one = Quad(0, 0, 1, d), Quad(1, 0, 1, d)
    irrational = d != 1
    numerator, denominator = (None, None) if irrational else (slope.p, slope.r)

    # 方法E
    bounds, cell_words, walk_ok = rotation_cells(slope, n)
    lengths = [high - low for low, high in zip(bounds, bounds[1:])]
    law_long, table = {}, {}
    for text, weight in zip(cell_words, lengths):
        law_long[text] = law_long[text] + weight if text in law_long else weight
        entry = table.setdefault(text[:n], [zero, zero])
        entry[0] = entry[0] + weight
        if text[n] == "1":
            entry[1] = entry[1] + weight
    rows = [{"p": ones * weight.inverse(), "w": weight, "word": word} for word, (weight, ones) in sorted(table.items())]
    total = sum((weight for weight, _ in table.values()), zero)
    next_one = sum((ones for _, ones in table.values()), zero)
    undetermined = sum(1 for weight, ones in table.values() if not ones.is_zero() and ones != weight)
    risk_none = next_one * (one - next_one)
    risk_full = brier_of(table.values())

    drop_first, drop_last = {}, {}
    for text, weight in law_long.items():
        for marginal, key in ((drop_first, text[1:]), (drop_last, text[:-1])):
            marginal[key] = marginal[key] + weight if key in marginal else weight

    floors = floors_along(slope, zero, n + 2)  # ⌊γL⌋
    ceilings = [-value for value in floors_along(-slope, zero, n + 2)]  # ⌈γL⌉
    fair_words, window_counts = True, True
    for text in cell_words:
        deviation, even_form, spread, extremes = window_profile(text_sums(text))
        fair_words = fair_words and deviation <= 1 and even_form and spread <= 1
        window_counts = window_counts and all(
            floors[size] <= low and high <= ceilings[size] for size, (low, high) in enumerate(extremes, start=1)
        )

    coin_law = coin_cells(slope, n)
    coin_lift = len(coin_law) == 2 * len(table)
    for coins, weight in coin_law.items():
        flips = "".join("1" if coins[t] != coins[t + 1] else "0" for t in range(n))
        coin_lift = coin_lift and flips in table and weight == table[flips][0].scaled(1, 2)

    # 方法F
    formula_irrational = formula_slope.d != 1
    formula_q = None if formula_irrational else formula_slope.r
    closed = {
        "full_history": rotation_history_risk(formula_slope, n),
        "none": formula_slope * (one - formula_slope),
        "undetermined_words": 1 if formula_irrational or n + 1 < formula_q else 0,
        "words": n + 1 if formula_irrational else min(n + 1, formula_q),
    }
    coin = {"components": NA, "heads_per_period": [], "words": len(coin_law)}
    if not irrational:
        heads = coin_components(numerator, denominator)
        coin.update(components=len(heads), heads_per_period=heads)

    checks = {
        "total_probability_is_one": total == one,
        "word_count_matches": len(table) == closed["words"],
        "stationary_marginals_match": drop_first == drop_last,
        "undetermined_count_matches": undetermined == closed["undetermined_words"],
        "none_risk_closed_form": risk_none == closed["none"],
        "risk_within_entropy_bound": risk_full.scaled(4 * (n + 1)) <= ceil_log2(balanced_count(n + 1)),
        "no_predictor_beats_full_history": risk_none >= risk_full,
        "floor_and_ceiling_forms_agree": walk_ok and forms_agree(slope, bounds, cell_words, n),
        "words_are_central_fair": fair_words,
        "window_counts_floor_or_ceiling": window_counts,
        "rational_phase_single_cycle": NA,
        "full_history_risk_closed_form": risk_full == closed["full_history"],
        "coin_lift_matches_rotation_coin": coin_lift,
        "coin_component_count_matches_parity": NA,
        "cyclic_family_recovered": NA,
    }
    if not irrational:
        if n >= denominator:
            checks["rational_phase_single_cycle"] = (
                len(table) == denominator
                and all(weight == Fraction(1, denominator) for weight, _ in table.values())
                and is_single_cycle(table)
            )
        expected = [denominator] if numerator % 2 else [(denominator - 1) // 2, (denominator + 1) // 2]
        checks["coin_component_count_matches_parity"] = coin["heads_per_period"] == expected
        if numerator == 1 and denominator % 2 == 0 and n == 2 * denominator - 1:  # 傾き 1/(2k)、n = 4k-1
            block = "0" * denominator + "1" * denominator
            turns = {block[i:] + block[:i] for i in range(2 * denominator)}
            checks["cyclic_family_recovered"] = set(coin_law) == turns and all(
                weight == Fraction(1, 2 * denominator) for weight in coin_law.values()
            )
    assert tuple(checks) == ROTATION_CHECKS
    a, b = slope.parts()
    inline = n <= ROTATION_TABLE_LIMIT
    return {
        "family": "rotation", "label": case["label"], "split": case["split"], "slope": {"a": a, "b": b, "d": d}, "n": n,
        "derived": {
            "irrational": irrational,
            "p_parity": NA if irrational else ("odd" if numerator % 2 else "even"),
            "q": "infinite" if irrational else denominator,
        },
        "enumeration": {"total_probability": total, "undetermined_words": undetermined, "words": len(table)},
        "table_inline": inline, "table_sha256": digest(rows), "table": rows if inline else [],
        "predictors": {
            "full_history": {"brier": risk_full, "classes": len(table)},
            "none": {"brier": risk_none, "classes": 1},
        },
        "closed_forms": closed, "coin": coin, "checks": checks,
    }


# ---------------------------------------------------------------------------
# 8. uniform_slope: 傾きが (a,b) の上で一様な S_{a,b}
# ---------------------------------------------------------------------------


def polygon_area(polygon: list) -> Fraction:
    doubled = ZERO
    for (x0, y0), (x1, y1) in zip(polygon, polygon[1:] + polygon[:1]):
        doubled += x0 * y1 - x1 * y0
    return abs(doubled) / 2


def split_polygon(polygon: list, multiple: int, level: int) -> tuple:
    """凸な多角形を、直線 ρ + multiple·γ = level で二つに切る。返すのは (下側, 上側)。"""
    values = [rho + multiple * gamma - level for gamma, rho in polygon]
    lower, upper = [], []
    for index, vertex in enumerate(polygon):
        follower = polygon[(index + 1) % len(polygon)]
        here, there = values[index], values[(index + 1) % len(polygon)]
        if here <= 0:
            lower.append(vertex)
        if here >= 0:
            upper.append(vertex)
        if (here < 0 < there) or (there < 0 < here):
            share = here / (here - there)
            crossing = (vertex[0] + share * (follower[0] - vertex[0]), vertex[1] + share * (follower[1] - vertex[1]))
            lower.append(crossing)
            upper.append(crossing)
    return lower, upper


def uniform_laws(a: Fraction, b: Fraction, length: int) -> list:
    """方法E。(γ, ρ) の長方形 (a,b)×[0,1) から始めて、玉を一個ずつ伸ばす。

    玉 t が1である部分は、直線 ρ + (t+1)γ = S_t + 1 の上側である。多角形を直線で切り、面積を頂点から求める。
    返すのは、長さ 0..length の語の法則（語 -> 確率）の一覧。面積が0の部分は捨てる。
    """
    width = b - a
    pieces = [("", 0, [(a, ZERO), (b, ZERO), (b, ONE), (a, ONE)])]
    laws = [{"": ONE}]
    for t in range(length):
        grown, law = [], {}
        for word, ones, polygon in pieces:
            lower, upper = split_polygon(polygon, t + 1, ones + 1)
            for bead, part in (("0", lower), ("1", upper)):
                area = polygon_area(part) if len(part) >= 3 else ZERO
                if area > 0:
                    grown.append((word + bead, ones + (bead == "1"), part))
                    law[word + bead] = area / width
        pieces = grown
        laws.append(law)
    return laws


def slope_grid(a: Fraction, b: Fraction, order: int) -> list:
    """[a,b] に入る分母 order 以下の分数と、a、b を、昇順に並べたもの。"""
    points = {a, b}
    for q in range(1, order + 1):
        first = -((-a.numerator * q) // a.denominator)
        last = (b.numerator * q) // b.denominator
        points.update(Fraction(p, q) for p in range(first, last + 1))
    return sorted(points)


def trapezoid_weights(grid: list) -> list:
    """台形則の重み。∫f = Σ f(x_i)·weights[i]。"""
    weights = []
    for index, point in enumerate(grid):
        before = grid[index - 1] if index else point
        after = grid[index + 1] if index + 1 < len(grid) else point
        weights.append((after - before) / 2)
    return weights


def band_integral(sums: list, grid: list, weights: list) -> Fraction:
    """方法F。∫_a^b w_+(γ)dγ、w_+(γ) = (min_j(S_j+1-jγ) - max_j(S_j-jγ))_+ を、分点の上の台形則で求める。

    γ = P/Q での値は、整数 Q·S_j - j·P の最小と最大から、(Q + 最小 - 最大)_+ / Q。
    """
    total = ZERO
    for point, weight in zip(grid, weights):
        top, bottom = point.numerator, point.denominator
        values = [bottom * count - j * top for j, count in enumerate(sums)]
        width = bottom + min(values) - max(values)
        if width > 0:
            total += Fraction(width, bottom) * weight
    return total


def uniform_keys(word: str) -> dict:
    """基準ごとの区分の鍵。受け取るのは、観測した語だけである。"""
    n, last, ones = len(word), word[-1], word.count("1")
    run = n - len(word.rstrip(last))
    keys = {"none": "", "last": f"y={last}", "count": f"c={ones}", "count_last": f"c={ones}|y={last}", "run": f"y={last}|r={run}"}
    for order in MARKOV_ORDERS:
        if order <= n:
            keys[f"markov_{order}"] = word[-order:]
    return keys


def history_risk(shorter: dict, longer: dict) -> Fraction:
    """長さ k と k+1 の語の法則から、R_H(k) = Σ_w P(w0)P(w1)/P(w)。"""
    return sum((longer.get(word + "0", ZERO) * longer.get(word + "1", ZERO) / weight for word, weight in shorter.items()), ZERO)


def balanced_words(length: int) -> set:
    """長さ length の balanced な語を、一個ずつ伸ばして、定義どおりに調べて並べる。"""
    words = [""]
    for _ in range(length):
        words = [word + bead for word in words for bead in "01" if window_difference(text_sums(word + bead)) <= 1]
    return set(words)


def uniform_result(case: dict, closed_form_interval: tuple = None) -> dict:
    """closed_form_interval は、閉じた式と台形則に渡す区間（test が、check が形だけでないことを確かめるために替える）。"""
    a, b, n = case["a"], case["b"], case["n"]
    fa, fb = (a, b) if closed_form_interval is None else closed_form_interval
    full = a == 0 and b == 1
    width = b - a

    # 方法E
    laws = uniform_laws(a, b, n + 1)
    law, longer = laws[n], laws[n + 1]
    risks = [history_risk(laws[k], laws[k + 1]) for k in range(n + 1)]
    ones_weight = {word: longer.get(word + "1", ZERO) for word in law}
    rows = [{"p": ones_weight[word] / weight, "w": weight, "word": word} for word, weight in sorted(law.items())]
    undetermined = [word for word in law if word + "0" in longer and word + "1" in longer]
    buckets = {}
    for word, weight in law.items():
        for name, key in uniform_keys(word).items():
            cell = buckets.setdefault(name, {}).setdefault(key, [ZERO, ZERO])
            cell[0] += weight
            cell[1] += ones_weight[word]
    order = ["none", "last", "count", "count_last", "run"] + [f"markov_{k}" for k in MARKOV_ORDERS if k <= n]
    predictors = {
        name: {
            "brier": brier_of(buckets[name].values()),
            "classes": len(buckets[name]),
            "table": [{"key": key, "p": ones / weight, "w": weight} for key, (weight, ones) in sorted(buckets[name].items())],
        }
        for name in order
    }
    predictors["full_history"] = {"brier": risks[n], "classes": len(law)}
    comparisons = [
        {"baseline": name, "gap": predictors[name]["brier"] - risks[n], "strict": predictors[name]["brier"] > risks[n]}
        for name in order
    ]
    drop_first, drop_last = {}, {}
    for word, weight in longer.items():
        drop_first[word[1:]] = drop_first.get(word[1:], ZERO) + weight
        drop_last[word[:-1]] = drop_last.get(word[:-1], ZERO) + weight

    # 方法F
    mean = (fa + fb) / 2
    closed = {
        "none": mean * (1 - mean),
        "undetermined_words": interval_undetermined_count(fa, fb, n),
        "words": interval_word_count(fa, fb, n),
    }
    grid, finer = slope_grid(fa, fb, n), slope_grid(fa, fb, n + 1)
    weights, finer_weights = trapezoid_weights(grid), trapezoid_weights(finer)
    history_matches, next_matches = True, True
    for word, weight in law.items():
        sums = text_sums(word)
        history_matches = history_matches and band_integral(sums, grid, weights) / (fb - fa) == weight
        zero = band_integral(sums + [sums[-1]], finer, finer_weights)
        one = band_integral(sums + [sums[-1] + 1], finer, finer_weights)
        next_matches = next_matches and zero + one > 0 and one / (zero + one) == ones_weight[word] / weight

    support = all(window_difference(text_sums(word)) <= 1 for word in law)
    if full:
        support = support and set(law) == balanced_words(n)
    risk_none = predictors["none"]["brier"]
    checks = {
        "total_probability_is_one": sum(law.values(), ZERO) == 1,
        "word_count_matches": len(law) == closed["words"],
        "stationary_marginals_match": drop_first == drop_last,
        "undetermined_count_matches": len(undetermined) == closed["undetermined_words"],
        "none_risk_closed_form": risk_none == closed["none"],
        "risk_within_entropy_bound": all(4 * (k + 1) * risks[k] <= ceil_log2(balanced_count(k + 1)) for k in range(n + 1)),
        "no_predictor_beats_full_history": all(entry["brier"] >= risks[n] for entry in predictors.values()),
        "support_is_balanced_words": support,
        "history_probability_matches": history_matches,
        "next_probability_matches": next_matches,
        "markov_risk_matches_shorter_history": predictors["last"]["brier"] == risks[1]
        and all(predictors[f"markov_{k}"]["brier"] == risks[k] for k in MARKOV_ORDERS if k <= n),
        "full_history_risk_nonincreasing": all(later <= earlier for earlier, later in zip(risks, risks[1:])),
        "strict_over_none_matches_theorem": (risks[n] < risk_none) == (n >= 2 or (n == 1 and not full)),
        "full_family_baseline_values": NA,
    }
    if full:
        checks["full_family_baseline_values"] = (
            risk_none == QUARTER
            and predictors["last"]["brier"] == QUARTER
            and (n < 2 or predictors["markov_2"]["brier"] == Fraction(2, 9))
        )
    assert tuple(checks) == UNIFORM_CHECKS
    inline = n <= UNIFORM_TABLE_LIMIT
    return {
        "family": "uniform_slope", "label": case["label"], "split": case["split"], "a": a, "b": b, "n": n,
        "derived": {"full_family": full, "mean_slope": (a + b) / 2},
        "enumeration": {
            "total_probability": sum(law.values(), ZERO),
            "undetermined_probability": sum((law[word] for word in undetermined), ZERO),
            "undetermined_words": len(undetermined),
            "words": len(law),
        },
        "table_inline": inline, "table_sha256": digest(rows), "table": rows if inline else [],
        "risk_by_length": risks, "predictors": predictors, "closed_forms": closed, "comparisons": comparisons,
        "checks": checks,
    }


def compute_case(case: dict) -> dict:
    return {
        "iid_control": iid_result, "words": words_result, "rotation": rotation_result, "uniform_slope": uniform_result,
    }[case["family"]](case)


# ---------------------------------------------------------------------------
# 9. 封印の後の条件の選び方
# ---------------------------------------------------------------------------

_SEED = re.compile(r"[0-9a-f]{64}")
HOLDOUT_DENOMINATORS = (43, 47, 53)


def fraction_json(value: Fraction) -> dict:
    return {"num": str(value.numerator), "den": str(value.denominator)}


def fraction_label(value: Fraction) -> str:
    return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"


def words_case(deviation: int, n: int, length: int) -> dict:
    return {"family": "words", "label": f"cf:C={deviation}:n={n}:M={length}", "split": "holdout",
            "C": str(deviation), "n": str(n), "M": str(length)}


def rotation_case(label: str, d: int, a: Fraction, b: Fraction, n: int) -> dict:
    return {"family": "rotation", "label": label, "split": "holdout",
            "slope": {"d": str(d), "a": fraction_json(a), "b": fraction_json(b)}, "n": str(n)}


def irrational_case(d: int, c: int, n: int) -> dict:
    """mech-irr:d:c:n。傾きは (√d - ⌊√d⌋)/c。"""
    return rotation_case(f"mech-irr:d={d}:c={c}:n={n}", d, Fraction(-isqrt(d), c), Fraction(1, c), n)


def rational_case(p: int, q: int, n: int) -> dict:
    return rotation_case(f"mech-rat:p={p}:q={q}:n={n}", 1, Fraction(p, q), ZERO, n)


def cyclic_case(k: int) -> dict:
    """mech-cyc:k。傾きは 1/(2k)、玉は 4k-1 個。"""
    return rotation_case(f"mech-cyc:k={k}", 1, Fraction(1, 2 * k), ZERO, 4 * k - 1)


def uniform_case(a: Fraction, b: Fraction, n: int) -> dict:
    return {"family": "uniform_slope", "label": f"unif:a={fraction_label(a)}:b={fraction_label(b)}:n={n}",
            "split": "holdout", "a": fraction_json(a), "b": fraction_json(b), "n": str(n)}


def holdout_strata() -> list:
    """層の一覧 [(層の名前, 候補の一覧, 件数)]。並びは Design Contract 8.4節の表の順で、候補は採用案の2.5節で直したもの。"""
    roots = [(d, c) for d in range(200, 400) if is_squarefree(d) for c in (1, 2, 3)]
    ratios = [(p, q) for q in range(335, 377) for p in range(1, q) if gcd(p, q) == 1 and (p, q) != (1, 368)]
    intervals = [
        (Fraction(i, bottom), Fraction(j, bottom))
        for bottom in HOLDOUT_DENOMINATORS
        for i in range(bottom + 1)
        for j in range(i + 1, bottom + 1)
        if (i, j) != (0, bottom)
    ]
    wide = [(a, b) for a, b in intervals if 4 * (b - a) >= 1]
    narrow = [(a, b) for a, b in intervals if 4 * (b - a) < 1]

    def rationals(parity: int) -> list:
        return [rational_case(p, q, n) for p, q in ratios if p % 2 == parity for n in (q // 3, q - 2, q - 1, q, q + 5)]

    return [
        ("np-cf1-proved", [words_case(1, n, 2 * n - 4) for n in range(49, 55)], 2),
        ("np-cf1-short", [words_case(1, n, m) for n in range(49, 67) for m in (n + n // 3 - 1, n + n // 3, n + n // 2)], 2),
        ("np-cf2", [words_case(2, n, m) for m in (23, 24) for n in range(5, 15)], 2),
        ("np-cf3", [words_case(3, n, m) for m in (19, 20) for n in range(5, 13)], 1),
        ("np-mech-irr-small", [irrational_case(d, c, n) for d, c in roots for n in range(3, 41)], 2),
        ("np-mech-irr-medium", [irrational_case(d, c, n) for d, c in roots for n in range(41, 151)], 2),
        ("np-mech-irr-large", [irrational_case(d, c, n) for d, c in roots for n in range(151, 401)], 1),
        ("np-mech-rat-odd", rationals(1), 2),
        ("np-mech-rat-even", rationals(0), 2),
        ("np-mech-cyc", [cyclic_case(k) for k in range(201, 261)], 1),
        ("np-unif-full", [uniform_case(ZERO, ONE, n) for n in (37, 38, 39)], 1),
        ("np-unif-wide", [uniform_case(a, b, n) for a, b in wide for n in range(12, 25)], 2),
        ("np-unif-narrow", [uniform_case(a, b, n) for a, b in narrow for n in range(12, 33)], 2),
        ("np-unif-small", [uniform_case(a, b, n) for a, b in intervals for n in range(2, 12)], 2),
        ("iid-np", [{"family": "iid_control", "label": f"iid-np:n={n}", "split": "holdout", "n": str(n)} for n in (18, 19, 20)], 1),
    ]


def select_holdout(seed_hex: str, strata: list = None) -> dict:
    """層ごとに、sha256(seed_hex + ":" + ラベル) の十六進が小さい順に、決めた件数をとる。同じなら、ラベルの昇順。"""
    if not isinstance(seed_hex, str) or not _SEED.fullmatch(seed_hex):
        raise InvalidInput("seed must be 64 lowercase hexadecimal digits")
    cases = []
    for _, candidates, count in holdout_strata() if strata is None else strata:
        ordered = sorted(
            candidates,
            key=lambda case: (hashlib.sha256(f"{seed_hex}:{case['label']}".encode("ascii")).hexdigest(), case["label"]),
        )
        cases.extend(ordered[:count])
    return {"cases": cases, "schemaVersion": "1"}


# ---------------------------------------------------------------------------
# 10. コマンド
# ---------------------------------------------------------------------------


def has_false_check(results: list) -> bool:
    return any(value is False for result in results for value in result["checks"].values())


def check_tally(results: list) -> dict:
    tally = {"true": 0, "not_applicable": 0, "false": 0}
    for result in results:
        for value in result["checks"].values():
            tally["true" if value is True else "not_applicable" if value == NA else "false"] += 1
    return tally


def _read(path: str) -> bytes:
    try:
        with open(path, "rb") as handle:
            return handle.read()
    except OSError as error:
        raise InvalidInput(f"cannot read {path}: {error.strerror}") from None


def _decode(data: bytes, path: str) -> str:
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        raise InvalidInput(f"{path} is not UTF-8") from None


def run_request(text: str) -> dict:
    """入力の全体を先に検査してから、条件ごとに計算する。"""
    results = [compute_case(case) for case in parse_request(text)]
    return {"results": results, "results_sha256": digest(results), "schemaVersion": "1"}


def decimal(value: Fraction, digits: int = 10) -> str:
    """表示用の小数（四捨五入）。整数の演算だけで作る。"""
    scaled = (2 * abs(value.numerator) * 10**digits + value.denominator) // (2 * value.denominator)
    text = str(scaled).rjust(digits + 1, "0")
    return ("-" if value < 0 and scaled else "") + text[:-digits] + "." + text[-digits:]


def quad_decimal(value: Quad, digits: int = 10) -> str:
    """表示用の小数。√d を、整数の平方根で40桁まで求めた有理数に置き換えて作る。"""
    a, b = value.parts()
    root = Fraction(isqrt(value.d * 10**80), 10**40)
    return decimal(a + b * root, digits)


def display_of(result: dict) -> dict:
    """定理の文書の表に載せる、表示用の小数。厳密な値は results にある。"""
    family = result["family"]
    if family == "iid_control":
        return {"p_central_fair": decimal(result["p_central_fair"])}
    if family == "words":
        return {} if result["pair"] == NA else {"pair_brier": decimal(result["pair"]["brier"])}
    if family == "rotation":
        return {name: quad_decimal(entry["brier"]) for name, entry in result["predictors"].items()}
    return {
        "brier": {name: decimal(entry["brier"]) for name, entry in result["predictors"].items()},
        "risk_by_length": [decimal(value) for value in result["risk_by_length"]],
        "undetermined_probability": decimal(result["enumeration"]["undetermined_probability"]),
    }


def build_meta(request: bytes, document: dict) -> dict:
    """artifact の meta。実装Aだけが書く部分で、二つの実装の照合の対象にしない。"""
    results = document["results"]
    tally = {}
    for result in results:
        key = f"{result['split']}/{result['family']}"
        tally[key] = tally.get(key, 0) + 1
    return {
        "title": "ネックレス前提形ナッツ定理の厳密な検証（実装A）",
        "theorem": "research/necklace-premise-nuts-theorem.md",
        "configuration": {
            "implementation": "experiments/necklace_premise_nuts_theorem.py（Python 3 の標準ライブラリだけ）",
            "request_sha256": hashlib.sha256(request).hexdigest(),
            "cases": len(results),
            "cases_by_split_and_family": dict(sorted(tally.items())),
            "check_values": check_tally(results),
            "markov_orders": list(MARKOV_ORDERS),
            "table_inline_limit_n": {"rotation": ROTATION_TABLE_LIMIT, "uniform_slope": UNIFORM_TABLE_LIMIT},
            "input_limits": {
                "iid_control_n": IID_N_LIMIT,
                "words_M": {str(deviation): limit for deviation, limit in WORDS_M_LIMIT.items()},
                "rotation_n": ROTATION_N_LIMIT,
                "uniform_slope_n": UNIFORM_N_LIMIT,
            },
            "random_seed": "乱数は使わない（全列挙）",
        },
        "reproduce": "同じ入力（request_sha256 のファイル）に対して write-artifact を実行すると、同じ results と results_sha256 になる。"
        "check-artifact は、計算し直して results と results_sha256 を照合する。コマンドは research/necklace-premise-nuts-theorem.md の8.3節にある。",
        "method": [
            "方法E（定義からの全列挙）と方法F（閉じた式と、別の計算）を、同じ条件で厳密に照合する。出力するriskと表は方法Eの値である。",
            "iid_control: 長さ n の全ての語（2^n 個）の全ての窓を、定義どおりに調べる（中央のずれ、偶数の区間だけの形、窓の差、一個の延長）。"
            "原子は (語, 次の一個) の 2^(n+1) 個で、区分の鍵は語だけから作る。",
            "words: ずれ C までの中央公平な語を、長さの順に一個ずつ伸ばして全部並べる。調べるのは、足した玉を含む偶数長の区間である。"
            "同じ C の一覧は、条件をまたいで使い回す。先頭 n 個の集合、窓の差、balanced の判定は、並べた語から定義どおりに求める。",
            "rotation: 位相の区切り frac(-tγ)（0 <= t <= n+1）を厳密に並べる。最初の区画の語だけを中点から定義どおりに作り、"
            "区切りを越えるごとに玉を入れ替える。どの区画でも、切り捨ての形（左端、中点）と切り上げの形（中点、右端）の語を定義から作って照合する。"
            "コインの列は、Φ の区切りを並べ、区画の中点で定義 x_t = 1{frac(Φ+tα) >= 1/2} を評価して作る。",
            "uniform_slope: (γ, ρ) の長方形 (a,b)×[0,1) から始めて、玉を一個ずつ伸ばす。多角形を直線 ρ + (t+1)γ = S_t + 1 で切り、面積を頂点から求める。"
            "方法Fは、語ごとに、分母 n（次の一個は n+1）以下の分数の分点の上の台形則で、多角形を使わずに確率を求める。",
            "数は、整数、分数、Q(√d) の元（整数の三つ組）だけで持つ。二次の無理数の比較と床関数は、整数の平方根で厳密に決める。浮動小数点は使わない。",
            "区分の鍵を作る関数は、観測した語だけを引数にとる。次の玉、位相、傾きの実現値を渡す引数は無い。",
        ],
        "not_shown": [
            "Necklace Splitting の定理（公平な分け方が在ること）だけから予測が出ること。仮定は、定理より強い（真ん中の一本で足りる）。",
            "無限の列についての命題（K2 の2、K3 の1、K4、K6 の無理数の部分、K7 の1）。計算で確かめるのは、有限の面だけである。",
            "C >= 2 の列の数の式、増え方の率、定常な過程の全体の形、最良の余地。C >= 4 で窓の差の上界に届くか。組の過程のriskの式。",
            "個数、個数と直前の一個、連の長さの基準に対する一般の命題。次が決まらない確率の式。傾きの分布が一様でない場合の値。",
            "二次でない無理数の傾きの計算。六値のサイコロ、三人以上で分ける場合、現実の列、因果の主張。",
            "列の全体を使う予測を上回ること、独立なコインの次の一回を1/2より良く当てること、固有性と新規性。",
        ],
        "next_verification": [
            "実装B（experiments/necklace_premise_nuts_theorem.mjs）の同じ入力に対する results_sha256 との照合（Commanderが行う）。",
            "実装、test、この artifact、定理の文書を封印した後に、封印から決まる種で選ぶ25件での再現"
            "（results/necklace_premise_nuts_theorem_holdout_preregistration.json、results/necklace_premise_nuts_theorem_holdout_result.json）。",
            "Reviewer 二名による評価。足した命題（K2 の3′、6、7、K4 の2′、K10 の補足）は、独立の導き直しが要る。",
        ],
        "display": {
            "note": "表示用の小数（小数10桁に四捨五入した文字列）。厳密な値は results にある。証拠にも照合にも使わない。",
            "cases": {result["label"]: display_of(result) for result in results},
        },
    }


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        raise InvalidInput(message)


def main(argv=None) -> int:
    parser = _Parser(prog="necklace_premise_nuts_theorem.py", description="ネックレス前提形ナッツ定理の厳密な検証（実装A）")
    commands = parser.add_subparsers(dest="command", required=True, parser_class=_Parser)
    commands.add_parser("run", allow_abbrev=False).add_argument("--request", required=True)
    commands.add_parser("select-holdout", allow_abbrev=False).add_argument("--seed", required=True)
    write = commands.add_parser("write-artifact", allow_abbrev=False)
    write.add_argument("--request", required=True)
    write.add_argument("--output", "--path", dest="path", required=True)  # 設計は --output。前の二つの実装は --path
    check = commands.add_parser("check-artifact", allow_abbrev=False)
    check.add_argument("--request", required=True)
    check.add_argument("--path", required=True)
    try:
        args = parser.parse_args(argv)
        if args.command == "select-holdout":
            sys.stdout.write(canonical(select_holdout(args.seed)) + "\n")
            return 0
        request = _read(args.request)
        if args.command == "check-artifact":
            try:
                stored = json.loads(_decode(_read(args.path), args.path))
            except (ValueError, RecursionError):
                raise InvalidInput(f"{args.path} is not JSON") from None
            if not isinstance(stored, dict):
                raise InvalidInput(f"{args.path} is not an artifact")
        document = run_request(_decode(request, args.request))
    except InvalidInput as error:
        sys.stderr.write(f"invalid input: {error}\n")
        return 2
    failed = has_false_check(document["results"])
    if args.command == "run":
        sys.stdout.write(canonical(document) + "\n")
        return 1 if failed else 0
    summary = {"cases": len(document["results"]), "check_values": check_tally(document["results"]),
               "false_checks": failed, "results_sha256": document["results_sha256"]}
    if args.command == "write-artifact":
        artifact = dict(document, meta=build_meta(request, document))
        try:
            with open(args.path, "w", encoding="ascii", newline="\n") as handle:
                handle.write(canonical(artifact) + "\n")
        except OSError as error:
            sys.stderr.write(f"invalid input: cannot write {args.path}: {error.strerror}\n")
            return 2
    else:
        matches = {
            "results_sha256_matches": stored.get("results_sha256") == document["results_sha256"],
            "results_match": "results" in stored and canonical(stored["results"]) == canonical(document["results"]),
            "stored_digest_is_consistent": "results" in stored and digest(stored["results"]) == stored.get("results_sha256"),
        }
        summary.update(matches)
        failed = failed or not all(matches.values())
    sys.stdout.write(canonical(summary) + "\n")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
