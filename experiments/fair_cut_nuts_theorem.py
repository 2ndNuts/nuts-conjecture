#!/usr/bin/env python3
"""公平切断形ナッツ定理の厳密な検証（実装A）。

回転コイン族 R_α（α は既知、最初の位置 Φ は一様で未知）と、独立な公平コイン（負の対照）について、
半分の窓の偏りの並び D_n を特徴にした予測を、定義からの全列挙（方法E）と、閉じた式・別の計算
（方法F）の二通りで計算し、整数、分数、Q(√d) の元の厳密な計算で照合する。

命題の番号、出力の形、check の名前は、次の文書に従う。
  tasks/fair-cut-nuts-theorem-20261125/design-contract.md
  tasks/fair-cut-nuts-theorem-20261125/adopted-proposal.md
  tasks/fair-cut-nuts-theorem-20261125/proposals/proposal-a.md（4節）、proposal-b.md（4節）

決まり:
  - 証拠になる値と並べ替えには、浮動小数点を使わない。浮動小数点を使うのは、artifact の meta に入れる
    表示用の log risk だけで、それも文字列にしてから書く。正規のJSONを書く関数は、文字列、真偽、配列、
    辞書のほかの値（整数、浮動小数点、None）を受け取ったら止まる。
  - 特徴の関数（features、predictor_keys）は、観測した列だけを引数にとる。α も x_n も Φ も受け取らない。
  - 方法Fの「すき間」（gap_summary）は、α と h だけから計算する。列挙の結果を受け取らない。
  - 計算の進め方は、採用案の「計算の進め方」の表の実装Aの列に従う（区切りを昇順に進んで反転、累積和の差、
    開区間に初めて入る時刻、L 枚を一度並べて半分に切る、円環の窓の差分の更新、整数の組のキー）。

コマンド:
  run --request <path>
  write-artifact --request <path> --path <path>
  check-artifact --request <path> --path <path>
  select-holdout --seed <64桁の十六進>

終了コード: 0（false の check が無い）、1（false の check がある。出力は全部書く）、2（入力が不正。標準出力は空）。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from bisect import bisect_right
from fractions import Fraction
from itertools import accumulate

MARKOV_ORDERS = (1, 2, 3, 5, 8)
STATE_TABLE_INLINE_LIMIT = 34
HORIZON_LIMIT = 65536
HORIZON_IRRATIONAL_N_LIMIT = 160
FUTURE_LAW_N_LIMIT = 21
FUTURE_LAW_HORIZON_LIMIT = 1024
NA = "not_applicable"

ROTATION_CHECKS = (
    "total_probability_is_one",
    "history_count_matches",
    "complement_symmetry",
    "bias_definition_consistent",
    "arc_rule_matches",
    "nonzero_bias_determines_history",
    "zero_histories_are_squares",
    "zero_probability_closed_form",
    "class_counts_match",
    "gap_condition_matches_bijection",
    "first_turn_formula",
    "rational_full_period_dichotomy",
    "face_risk_closed_form",
    "full_history_risk_closed_form",
    "state_risk_equals_full_history",
    "strict_over_face_matches_theorem",
    "strict_over_run_matches_theorem",
    "no_predictor_beats_full_history",
    "coarse_chain_holds",
    "future_partition_separates_states",
    "future_laws_brute_force_agrees",
    "cyclic_reproduction",
    "cyclic_fingerprint_correspondence",
)
IID_CHECKS = (
    "all_prefixes_kept",
    "every_bucket_exactly_half",
    "every_risk_is_quarter",
    "iid_class_counts_match",
    "necklace_bisection_exists",
)
FEATURE_PREDICTORS = ("C", "BC", "BVC", "BZ", "BS", "BG", "full_history")  # 予測の表を持たない（brier と classes だけ）


# ---------------------------------------------------------------------------
# 1. 数: Q(√d) の元を、整数の三つ組 (p + q√d)/c で持つ
# ---------------------------------------------------------------------------


def _sign(p: int, q: int, d: int) -> int:
    """p + q√d の符号。d は平方因子を持たない正の整数（d=1 のとき q は0）。"""
    if q == 0:
        return (p > 0) - (p < 0)
    if p == 0:
        return (q > 0) - (q < 0)
    if (p > 0) == (q > 0):
        return 1 if p > 0 else -1
    if p * p > d * q * q:
        return 1 if p > 0 else -1
    return 1 if q > 0 else -1


class Q:
    """(p + q√d)/c。c>0、gcd(p,q,c)=1 の形は一意なので、等しさの判定と辞書のキーに使える。

    有理数は q=0 で持つ（d=1 のときは必ず q=0）。浮動小数点とは混ぜられない（TypeError）。
    """

    __slots__ = ("p", "q", "c", "d")

    def __init__(self, p: int, q: int = 0, c: int = 1, d: int = 1):
        if c == 0:
            raise ZeroDivisionError("Q: 分母が0")
        if d == 1 and q:
            p, q = p + q, 0
        if c < 0:
            p, q, c = -p, -q, -c
        g = math.gcd(p, q, c)
        if g > 1:
            p, q, c = p // g, q // g, c // g
        self.p, self.q, self.c, self.d = p, q, c, d

    def _lift(self, other) -> "Q":
        kind = type(other)
        if kind is Q:
            if other.d != self.d and other.q and self.q:
                raise ValueError("Q: 違う体の無理数どうしは混ぜられない")
            return other
        if kind is int:
            return Q(other, 0, 1, self.d)
        if kind is Fraction:
            return Q(other.numerator, 0, other.denominator, self.d)
        raise TypeError(f"Q: {kind.__name__} とは計算できない")

    def __add__(self, other) -> "Q":
        o = self._lift(other)
        return Q(self.p * o.c + o.p * self.c, self.q * o.c + o.q * self.c, self.c * o.c, self.d if self.d != 1 else o.d)

    __radd__ = __add__

    def __neg__(self) -> "Q":
        return Q(-self.p, -self.q, self.c, self.d)

    def __sub__(self, other) -> "Q":
        o = self._lift(other)
        return Q(self.p * o.c - o.p * self.c, self.q * o.c - o.q * self.c, self.c * o.c, self.d if self.d != 1 else o.d)

    def __rsub__(self, other) -> "Q":
        return (-self) + other

    def __mul__(self, other) -> "Q":
        o = self._lift(other)
        d = self.d if self.d != 1 else o.d
        return Q(self.p * o.p + d * self.q * o.q, self.p * o.q + self.q * o.p, self.c * o.c, d)

    __rmul__ = __mul__

    def inverse(self) -> "Q":
        norm = self.p * self.p - self.d * self.q * self.q
        if norm == 0:
            raise ZeroDivisionError("Q: 0の逆数")
        return Q(self.c * self.p, -self.c * self.q, norm, self.d)

    def __truediv__(self, other) -> "Q":
        return self * self._lift(other).inverse()

    def __rtruediv__(self, other) -> "Q":
        return self._lift(other) * self.inverse()

    def sign(self) -> int:
        return _sign(self.p, self.q, self.d)

    def _cmp(self, other) -> int:
        o = self._lift(other)
        return _sign(self.p * o.c - o.p * self.c, self.q * o.c - o.q * self.c, self.d if self.d != 1 else o.d)

    def __lt__(self, other) -> bool:
        return self._cmp(other) < 0

    def __le__(self, other) -> bool:
        return self._cmp(other) <= 0

    def __gt__(self, other) -> bool:
        return self._cmp(other) > 0

    def __ge__(self, other) -> bool:
        return self._cmp(other) >= 0

    def __eq__(self, other) -> bool:
        if type(other) is not Q:
            if type(other) not in (int, Fraction):
                return NotImplemented
            other = self._lift(other)
        return self.p == other.p and self.q == other.q and self.c == other.c and (self.q == 0 or self.d == other.d)

    def __hash__(self) -> int:
        return hash((self.p, self.q, self.c))

    def floor(self) -> int:
        """床関数。⌊q√d⌋ は、q≥0 なら isqrt(q²d)、q<0 なら -isqrt(q²d)-1（q√d は無理数）。"""
        if self.q == 0:
            return self.p // self.c
        root = math.isqrt(self.q * self.q * self.d)
        return (self.p + (root if self.q > 0 else -root - 1)) // self.c

    def frac(self) -> "Q":
        return self - self.floor()

    def to_json(self) -> dict:
        return {"a": fraction_json(Fraction(self.p, self.c)), "b": fraction_json(Fraction(self.q, self.c))}

    def __repr__(self) -> str:
        return f"Q({self.p}, {self.q}, {self.c}, {self.d})"


def fraction_json(value: Fraction) -> dict:
    return {"den": str(value.denominator), "num": str(value.numerator)}


def alpha_json(alpha: Q) -> dict:
    return dict(alpha.to_json(), d=str(alpha.d))


def squarefree(d: int) -> bool:
    """d≥1 が平方因子を持たないこと。小さい因子で割りながら調べる。"""
    f = 2
    while f * f <= d:
        if d % f == 0:
            d //= f
            if d % f == 0:
                return False
        f += 1
    return True


# ---------------------------------------------------------------------------
# 2. 正規のJSON
# ---------------------------------------------------------------------------


def _assert_plain(value) -> None:
    """文字列、真偽、配列、辞書（キーは文字列）だけを通す。整数、浮動小数点、None は止める。"""
    kind = type(value)
    if kind is str or kind is bool:
        return
    if kind is list:
        for item in value:
            _assert_plain(item)
        return
    if kind is dict:
        for key, item in value.items():
            if type(key) is not str:
                raise TypeError(f"正規のJSON: キーが文字列でない（{type(key).__name__}）")
            _assert_plain(item)
        return
    raise TypeError(f"正規のJSON: 書けない値（{kind.__name__}）")


def canonical(value) -> str:
    """正規のJSON: キーは符号位置の昇順、区切りは , と : だけ、ASCIIだけ。改行は付けない。"""
    _assert_plain(value)
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def digest(value) -> str:
    return hashlib.sha256(canonical(value).encode("ascii")).hexdigest()


# ---------------------------------------------------------------------------
# 3. 入力
# ---------------------------------------------------------------------------


class InvalidInput(Exception):
    """入力が不正（終了コード2）。"""


_INTEGER = re.compile(r"0|-?[1-9][0-9]*")
_SPLITS = ("exploration", "validation", "holdout")


def _integer(value, name: str) -> int:
    if type(value) is not str or not _INTEGER.fullmatch(value):
        raise InvalidInput(f"{name}: 整数の文字列でない")
    return int(value)


def _exact_keys(obj, keys, name: str) -> None:
    if type(obj) is not dict or sorted(obj) != sorted(keys):
        raise InvalidInput(f"{name}: キーは {', '.join(sorted(keys))} だけ")


def _fraction(obj, name: str) -> Fraction:
    _exact_keys(obj, ("den", "num"), name)
    den = _integer(obj["den"], f"{name}.den")
    if den <= 0:
        raise InvalidInput(f"{name}: 分母が0以下")
    return Fraction(_integer(obj["num"], f"{name}.num"), den)


def _alpha(obj, name: str) -> Q:
    _exact_keys(obj, ("a", "b", "d"), name)
    d = _integer(obj["d"], f"{name}.d")
    a = _fraction(obj["a"], f"{name}.a")
    b = _fraction(obj["b"], f"{name}.b")
    if d < 1:
        raise InvalidInput(f"{name}: d が1未満")
    if d == 1:
        if b != 0:
            raise InvalidInput(f"{name}: d=1 なのに b が0でない")
    elif b == 0 or not squarefree(d):
        raise InvalidInput(f"{name}: d≥2 は、平方因子が無く b≠0 のときだけ")
    common = a.denominator * b.denominator
    alpha = Q(a.numerator * b.denominator, b.numerator * a.denominator, common, d)
    if not (alpha > 0 and alpha * 2 < 1):
        raise InvalidInput(f"{name}: 0<α<1/2 でない")
    return alpha


def parse_request(text: str) -> list:
    """入力の全体を検査して、条件の一覧（alpha は Q、n は整数）を返す。一つでも不正なら InvalidInput。"""
    try:
        document = json.loads(text)
    except ValueError:
        raise InvalidInput("入力がJSONでない") from None
    _exact_keys(document, ("cases", "schemaVersion"), "入力")
    if document["schemaVersion"] != "1":
        raise InvalidInput('schemaVersion が "1" でない')
    if type(document["cases"]) is not list:
        raise InvalidInput("cases が配列でない")
    cases, labels = [], set()
    for index, raw in enumerate(document["cases"]):
        name = f"cases[{index}]"
        if type(raw) is not dict:
            raise InvalidInput(f"{name}: オブジェクトでない")
        family = raw.get("family")
        if family == "rotation":
            _exact_keys(raw, ("family", "label", "split", "alpha", "n"), name)
        elif family == "iid_control":
            _exact_keys(raw, ("family", "label", "split", "n"), name)
        else:
            raise InvalidInput(f"{name}: 知らない family")
        label, split = raw["label"], raw["split"]
        if type(label) is not str or not label or any(not 0x20 <= ord(ch) <= 0x7E for ch in label):
            raise InvalidInput(f"{name}: label は、空でない印字できるASCIIの文字列")
        if label in labels:
            raise InvalidInput(f"{name}: label の重複")
        labels.add(label)
        if split not in _SPLITS:
            raise InvalidInput(f"{name}: 知らない split")
        n = _integer(raw["n"], f"{name}.n")
        if n < 2 or n % 2:
            raise InvalidInput(f"{name}: n は2以上の偶数")
        case = {"family": family, "label": label, "split": split, "n": n}
        if family == "rotation":
            case["alpha"] = _alpha(raw["alpha"], f"{name}.alpha")
        cases.append(case)
    return cases


# ---------------------------------------------------------------------------
# 4. 特徴（観測した列だけの関数）
# ---------------------------------------------------------------------------


def features(seq: tuple) -> dict:
    """観測した列 x_0..x_{n-1}（n=2h、0と1の組）だけから作る特徴。α も x_n も受け取らない。

    窓の表の数 c(s) は累積和の差で求める（向かい合う差から差分で作らない）。
    d は d(0),…,d(h) の h+1 個で、d(h) は後半の窓から数えた値。D は d(0),…,d(h-1)。
    """
    n = len(seq)
    h = n // 2
    prefix = (0, *accumulate(seq))
    total = prefix[n]
    d = tuple(2 * (prefix[s + h] - prefix[s]) - total for s in range(h + 1))
    D = d[:h]
    Z = tuple(s for s in range(h) if -1 <= D[s] <= 1)
    run = 1
    while run < n and seq[n - 1 - run] == seq[n - 1]:
        run += 1
    return {
        "n": n,
        "h": h,
        "B": seq[n - 1],
        "T": total,
        "d": d,
        "D": D,
        "e": tuple(seq[s + h] - seq[s] for s in range(h)),
        "Z": Z,
        "s_star": Z[0] if Z else -1,  # F1 の2により Z は空でない。-1 は、check が偽を返せるようにするための値
        "sigma": tuple((v > 0) - (v < 0) for v in D),
        "c20": sum(seq[0::2]),
        "c21": sum(seq[1::2]),
        "run": run,
    }


def predictor_keys(seq: tuple) -> dict:
    """予測ごとの区分のキー。表を持つ予測は出力の key（文字列）、ほかは整数の組。"""
    f = features(seq)
    n, B, D = f["n"], f["B"], f["D"]
    keys = {
        "none": "",
        "face": f"B={B}",
        "count": f"c={f['T']}",
        "count_face": f"c={f['T']}|B={B}",
        "run": f"B={B}|r={f['run']}",
    }
    for k in MARKOV_ORDERS:
        if k <= n:
            keys[f"markov_{k}"] = "".join(map(str, seq[n - k:]))
    keys["BV"] = f"B={B}|c20={f['c20']}|c21={f['c21']}"
    keys["C"] = D
    keys["BC"] = (B, D)
    keys["BVC"] = (B, f["c20"], f["c21"], D)
    keys["BZ"] = (B, f["Z"])
    keys["BS"] = (B, f["s_star"])
    keys["BG"] = (B, f["sigma"])
    keys["full_history"] = seq
    return keys


def predictor_names(n: int, with_none: bool = True) -> list:
    """出力に載せる予測の名前（comparisons の順に並べた基準、続けて特徴）。"""
    names = ["none"] if with_none else []
    names += ["face", "count", "count_face", "run"]
    names += [f"markov_{k}" for k in MARKOV_ORDERS if k <= n]
    return names + ["BV", *FEATURE_PREDICTORS]


def bits_to_seq(bits: int, n: int) -> tuple:
    """整数（ビット t が x_t）を、x_0..x_{n-1} の組にする。"""
    return tuple((bits >> t) & 1 for t in range(n))


def fair_ring_starts(seq: tuple, width: int) -> list:
    """観測した列を円環にして、長さ width の窓のうち、表がちょうど width/2 個のものの始まり。

    窓の表の数は、始まりを一つ進めるごとに差分で更新する。
    """
    n = len(seq)
    ones = sum(seq[:width])
    starts = []
    for u in range(n):
        if 2 * ones == width:
            starts.append(u)
        ones += seq[(u + width) % n] - seq[u]
    return starts


# ---------------------------------------------------------------------------
# 5. 回転コイン族: 全列挙（方法E）
# ---------------------------------------------------------------------------


def rotation_pieces(alpha: Q, total: int) -> list:
    """P_total（t=0..total-1 の区切り）の区画を昇順に並べ、(左端, 長さ, 列) の一覧を返す。

    列は整数で、ビット t が x_t（t<total）。最初の区画だけ、中点で定義 x_t=1{frac(Φ+tα)≥1/2} から作り、
    以後は区切りを昇順に進んで、その点に乗るコインを反転させる。反転の前の値と、一周して最初の列に
    戻ることを、実行のたびに確かめる。
    """
    d = alpha.d
    zero, half, one = Q(0, 0, 1, d), Q(1, 0, 2, d), Q(1, 0, 1, d)
    events: dict = {}
    down = zero  # frac(-tα): Φ がこの点を越えると x_t は 1 から 0 へ変わる
    for t in range(total):
        up = down + half if down < half else down - half  # frac(1/2-tα): x_t は 0 から 1 へ変わる
        events.setdefault(down, []).append((t, 0))
        events.setdefault(up, []).append((t, 1))
        down = down - alpha
        if down < zero:
            down = down + one
    points = sorted(events)
    z = points[1] * half  # 最初の区画 [0, points[1]) の中点
    first = 0
    for t in range(total):
        if z >= half:
            first |= 1 << t
        z = z + alpha
        if z >= one:
            z = z - one
    pieces = []
    bits = first
    for index, point in enumerate(points):
        if index:
            bits = _flip(bits, events[point])
        right = points[index + 1] if index + 1 < len(points) else one
        pieces.append((point, right - point, bits))
    if _flip(bits, events[points[0]]) != first:
        raise AssertionError("全列挙: 一周しても最初の列に戻らない")
    return pieces


def _flip(bits: int, changes: list) -> int:
    for t, new in changes:
        if (bits >> t) & 1 == new:
            raise AssertionError("全列挙: 反転の前の値が、期待した値でない")
        bits ^= 1 << t
    return bits


def merge_histories(pieces: list, n: int, zero: Q) -> dict:
    """区画を、先頭 n 枚（観測した列）ごとにまとめる。{列: [確率, x_n=1 の確率]}。"""
    mask = (1 << n) - 1
    histories: dict = {}
    for _, length, bits in pieces:
        entry = histories.setdefault(bits & mask, [zero, zero])
        entry[0] = entry[0] + length
        if (bits >> n) & 1:
            entry[1] = entry[1] + length
    return histories


def partition_risk(table: dict, zero: Q) -> Q:
    """区分 {キー: [重み, 次が表の重み]} のBrier risk。Σ w1(w-w1)/w。"""
    risk = zero
    for weight, up in table.values():
        risk = risk + up * (weight - up) / weight
    return risk


# ---------------------------------------------------------------------------
# 6. 回転コイン族: 閉じた式・別の計算（方法F）
# ---------------------------------------------------------------------------


def boundary_points(alpha: Q, k: int) -> list:
    """P_k = {frac(-tα), frac(1/2-tα): 0≤t<k} を、定義どおりに作って昇順に並べる（重なる点は一つ）。"""
    half = Q(1, 0, 2, alpha.d)
    points = set()
    for t in range(k):
        turn = alpha * t
        points.add((-turn).frac())
        points.add((half - turn).frac())
    return sorted(points)


def half_turn(alpha: Q, h: int) -> tuple:
    """(ω_h, η_h, A_+ の左端, A_- の左端)。二つの弧は、左端から長さ η_h の半開の区間（0をまたがない）。"""
    d = alpha.d
    half, one = Q(1, 0, 2, d), Q(1, 0, 1, d)
    omega = (alpha * h).frac()
    if omega <= half:
        eta = omega
        return omega, eta, half - eta, one - eta
    return omega, one - omega, Q(0, 0, 1, d), half


def gap_summary(alpha: Q, h: int) -> dict:
    """P_h のすき間から、点の数、最大のすき間、長いすき間の数、全部0の確率を求める。α と h だけを使う。"""
    d = alpha.d
    eta = half_turn(alpha, h)[1]
    points = boundary_points(alpha, h)
    gaps = [right - left for left, right in zip(points, points[1:])]
    gaps.append(Q(1, 0, 1, d) - points[-1])
    long_gaps = [gap for gap in gaps if gap > eta]
    probability = Q(0, 0, 1, d)
    for gap in long_gaps:
        probability = probability + (gap - eta)
    max_gap = max(gaps)
    return {
        "points": len(points),
        "max_gap": max_gap,
        "long_gaps": len(long_gaps),
        "zero_probability": probability,
        "condition": max_gap <= eta,
    }


def q_beta(alpha: Q):
    """β=2α の既約分母。無理数なら None。"""
    if alpha.q:
        return None
    return alpha.c // 2 if alpha.c % 2 == 0 else alpha.c


def history_count_closed_form(alpha: Q, n: int) -> int:
    period = q_beta(alpha)
    return 2 * n if period is None else 2 * min(n, period)


def full_history_closed_form(alpha: Q, n: int) -> Q:
    """F0 の4: c=frac(-nα) が P_n の点なら0。そうでなければ、両隣までの距離 a、b で 2ab/(a+b)。"""
    d = alpha.d
    c = (-(alpha * n)).frac()
    points = boundary_points(alpha, n)
    index = bisect_right(points, c)
    left = points[index - 1]  # points[0]=0 なので、必ずある
    if left == c:
        return Q(0, 0, 1, d)
    right = points[index] if index < len(points) else Q(1, 0, 1, d)
    a, b = c - left, right - c
    return a * b * 2 / (a + b)


def separation_horizon(alpha: Q, n: int, limit: int = HORIZON_LIMIT):
    """状態（P_n の区画）の全部を分ける最小の L∈{2,4,8,…,limit}。無ければ None。

    隣り合う二つの状態（最後と最初も隣り合う）を合わせた開区間 (s_i, s_{i+2}) ごとに、未来の区切り
    frac(-tα)、frac(1/2-tα)（t≥n）が初めて入る時刻を求める。境界 s_{i+1} にちょうど乗る区切りは、
    その一組の開区間だけに入ったと数える。要る枚数の最大以上の、最小の2の冪（2以上）が答えである。
    """
    d = alpha.d
    zero, half, one = Q(0, 0, 1, d), Q(1, 0, 2, d), Q(1, 0, 1, d)
    bounds = boundary_points(alpha, n)
    count = len(bounds)
    entered = [False] * count
    pending = count
    point = (-(alpha * n)).frac()
    for needed in range(1, limit + 1):  # 未来の時刻 t=n+needed-1 まで、needed 枚
        for p in (point, point + half if point < half else point - half):
            j = bisect_right(bounds, p) - 1  # s_j ≤ p < s_{j+1}
            for i in ((j - 1,) if bounds[j] == p else (j - 1, j)):
                if not entered[i % count]:
                    entered[i % count] = True
                    pending -= 1
        if pending == 0:
            length = 2
            while length < needed:
                length *= 2
            return length
        point = point - alpha
        if point < zero:
            point = point + one
    return None


def future_laws(alpha: Q, n: int, length: int) -> dict:
    """状態ごとに、未来 (x_n,…,x_{n+length-1}) の重みを全列挙で求める。{列: {未来: 重み}}。"""
    mask = (1 << n) - 1
    laws: dict = {}
    for _, weight, bits in rotation_pieces(alpha, n + length):
        law = laws.setdefault(bits & mask, {})
        future = bits >> n
        law[future] = law[future] + weight if future in law else weight
    return laws


def distinct_future_laws(laws: dict, length: int) -> int:
    """未来を先頭の length 枚に切って集計し直し、条件付き分布（未来の列と確率の組の集合）の種類を数える。"""
    cut = (1 << length) - 1
    kinds = set()
    for law in laws.values():
        merged: dict = {}
        for future, weight in law.items():
            key = future & cut
            merged[key] = merged[key] + weight if key in merged else weight
        total = None
        for weight in merged.values():
            total = weight if total is None else total + weight
        kinds.add(frozenset((future, weight / total) for future, weight in merged.items()))
    return len(kinds)


def cyclic_k(alpha: Q, n: int):
    """周期ネックレスの条件（α=1/(4k)、n=4k）なら k。そうでなければ None。ラベルは見ない。"""
    if alpha.q == 0 and alpha.p == 1 and alpha.c % 4 == 0 and n == alpha.c:
        return n // 4
    return None


# ---------------------------------------------------------------------------
# 7. 表示用の小数（artifact の meta だけに入れる。証拠にも照合にも使わない）
# ---------------------------------------------------------------------------


def decimal_string(value, digits: int = 10) -> str:
    """厳密な値（Q か Fraction）を、小数 digits 桁に四捨五入した文字列。整数の計算だけで求める。"""
    scale = 10**digits
    if type(value) is Q:
        units = (value * scale + Fraction(1, 2)).floor()
    else:
        units = math.floor(value * scale + Fraction(1, 2))
    sign = "-" if units < 0 else ""
    units = abs(units)
    return f"{sign}{units // scale}.{units % scale:0{digits}d}"


def _to_float(value) -> float:
    if type(value) is Q:
        return (value * (1 << 80)).floor() / (1 << 80)
    return float(value)


def _log_bits(cells) -> str:
    """区分 (重み, 次が表の重み) の一覧から、log risk（bits）を浮動小数点で求めて、文字列にする。"""
    total = 0.0
    for weight, up in cells:
        w, p = _to_float(weight), _to_float(up) / _to_float(weight)
        if 0.0 < p < 1.0:
            total -= w * (p * math.log2(p) + (1.0 - p) * math.log2(1.0 - p))
    return f"{total:.10f}"


# ---------------------------------------------------------------------------
# 8. 回転コイン族の一件
# ---------------------------------------------------------------------------


def rotation_result(case: dict, *, horizon_limit: int = HORIZON_LIMIT, closed_alpha: Q = None,
                    gap_h: int = None, swap_arcs: bool = False) -> tuple:
    """回転コイン族の一件を計算して、(出力の一件, 表示用の小数) を返す。

    closed_alpha、gap_h、swap_arcs は test のための引数である（方法Fの側だけを別の値にして、
    check が偽になることを確かめる）。コマンドからは渡さない。
    """
    alpha, n = case["alpha"], case["n"]
    d, h = alpha.d, n // 2
    zero, half, one = Q(0, 0, 1, d), Q(1, 0, 2, d), Q(1, 0, 1, d)
    f_alpha = alpha if closed_alpha is None else closed_alpha
    beta = alpha * 2
    omega, eta, plus_lo, minus_lo = half_turn(alpha, h)
    if swap_arcs:
        plus_lo, minus_lo = minus_lo, plus_lo
    period = q_beta(alpha)

    # 方法F: すき間（α と h だけ）と、閉じた式
    gap = gap_summary(f_alpha, h if gap_h is None else gap_h)
    mu = gap["long_gaps"]
    closed_histories = history_count_closed_form(f_alpha, n)
    closed = {
        "histories": closed_histories,
        "classes_C": closed_histories - mu + (1 if mu >= 1 else 0),
        "classes_BC": closed_histories - mu + (2 if mu >= 2 else 0),
        "face": f_alpha * 2 * (one - f_alpha * 2),
        "full_history": full_history_closed_form(f_alpha, n),
    }

    # 方法E: 定義からの全列挙
    pieces = rotation_pieces(alpha, n + 1)
    histories = merge_histories(pieces, n, zero)
    total_probability = zero
    for weight, _ in histories.values():
        total_probability = total_probability + weight
    seqs = {bits: bits_to_seq(bits, n) for bits in histories}
    feats = {bits: features(seq) for bits, seq in seqs.items()}
    names = predictor_names(n)
    tables: dict = {name: {} for name in names}
    for bits, (weight, up) in histories.items():
        keys = predictor_keys(seqs[bits])
        for name in names:
            cell = tables[name].get(keys[name])
            if cell is None:
                tables[name][keys[name]] = [weight, up]
            else:
                cell[0] = cell[0] + weight
                cell[1] = cell[1] + up
    risk = {name: partition_risk(tables[name], zero) for name in names}

    zero_bits = [bits for bits, f in feats.items() if not any(f["D"])]
    zero_probability = zero
    for bits in zero_bits:
        zero_probability = zero_probability + histories[bits][0]
    enumeration = {
        "histories": len(histories),
        "zero_histories": len(zero_bits),
        "classes_C": len(tables["C"]),
        "classes_BC": len(tables["BC"]),
    }

    # 状態の表（列ごとに一行。history の文字列の昇順）
    rows = []
    for bits, (weight, up) in histories.items():
        f = feats[bits]
        rows.append({
            "B": str(f["B"]),
            "D": [str(v) for v in f["D"]],
            "history": "".join(map(str, seqs[bits])),
            "p": (up / weight).to_json(),
            "w": weight.to_json(),
        })
    rows.sort(key=lambda row: row["history"])

    # 状態を分ける未来の長さ
    if period is None and n > HORIZON_IRRATIONAL_N_LIMIT:
        horizon = None
        horizon_text = "not_computed"
    else:
        horizon = separation_horizon(alpha, n, horizon_limit)
        horizon_text = "not_found" if horizon is None else str(horizon)

    # ---- checks ----
    checks = {}
    checks["total_probability_is_one"] = total_probability == one
    checks["history_count_matches"] = enumeration["histories"] == closed["histories"]

    mask = (1 << n) - 1
    symmetric = all(
        (bits ^ mask) in histories and histories[bits ^ mask][0] == weight
        for bits, (weight, _) in histories.items()
    )
    for feature in ("Z", "s_star"):  # B を足さない区分で、次が表の確率がちょうど 1/2
        alone: dict = {}
        for bits, (weight, up) in histories.items():
            cell = alone.setdefault(feats[bits][feature], [zero, zero])
            cell[0] = cell[0] + weight
            cell[1] = cell[1] + up
        symmetric = symmetric and all(up * 2 == weight for weight, up in alone.values())
    checks["complement_symmetry"] = symmetric

    def bias_consistent(f: dict) -> bool:
        dd, e, total = f["d"], f["e"], f["T"]
        if dd[h] != -dd[0] or not f["Z"]:
            return False
        if any((v - total) % 2 for v in dd):
            return False
        left, right = 0, sum(e)
        for s in range(h):
            if dd[s + 1] - dd[s] != 2 * e[s] or left - right != dd[s]:
                return False
            left += e[s]
            right -= e[s]
        return True

    checks["bias_definition_consistent"] = all(bias_consistent(f) for f in feats.values())

    # 弧の規則（F2）: Φ を回して z_s を作り、弧と比べる。全ての区画の、左端と中点で
    plus_hi, minus_hi = plus_lo + eta, minus_lo + eta
    arc_ok = True
    for left, length, bits in pieces:
        e = feats[bits & mask]["e"]
        for z in (left, left + length * half):
            for s in range(h):
                value = 1 if plus_lo <= z < plus_hi else -1 if minus_lo <= z < minus_hi else 0
                if value != e[s]:
                    arc_ok = False
                    break
                z = z + alpha
                if z >= one:
                    z = z - one
            if not arc_ok:
                break
        if not arc_ok:
            break
    checks["arc_rule_matches"] = arc_ok

    nonzero = [f["D"] for f in feats.values() if any(f["D"])]
    checks["nonzero_bias_determines_history"] = len(set(nonzero)) == len(nonzero)
    checks["zero_histories_are_squares"] = all(
        (not any(f["D"])) == (seqs[bits][:h] == seqs[bits][h:]) for bits, f in feats.items()
    )
    checks["zero_probability_closed_form"] = (
        zero_probability == gap["zero_probability"] and enumeration["zero_histories"] == mu and mu % 2 == 0
    )
    checks["class_counts_match"] = (
        enumeration["classes_C"] == closed["classes_C"] and enumeration["classes_BC"] == closed["classes_BC"]
    )
    injective = enumeration["classes_C"] == enumeration["histories"]
    checks["gap_condition_matches_bijection"] = (
        gap["condition"] == (mu == 0) == (enumeration["zero_histories"] == 0) == injective
        and (enumeration["classes_BC"] == enumeration["histories"]) == (mu <= 2)
    )
    if alpha * h <= half:
        if alpha * (2 * h - 1) < half:
            checks["first_turn_formula"] = mu == 2 and gap["zero_probability"] == one - alpha * (4 * h - 2)
        else:
            checks["first_turn_formula"] = mu == 0
    else:
        checks["first_turn_formula"] = NA
    if period is not None and h >= period:
        divides = h % alpha.c == 0
        checks["rational_full_period_dichotomy"] = (mu == 0) == (not divides) and (not divides or enumeration["classes_C"] == 1)
    else:
        checks["rational_full_period_dichotomy"] = NA
    checks["face_risk_closed_form"] = risk["face"] == closed["face"]
    checks["full_history_risk_closed_form"] = risk["full_history"] == closed["full_history"]
    full = risk["full_history"]
    if mu <= 2:
        checks["state_risk_equals_full_history"] = (
            risk["BC"] == full and risk["BVC"] == full and (mu != 0 or risk["C"] == full)
        )
        inverse_beta = beta.inverse()
        whole = inverse_beta.floor()
        expected = inverse_beta != whole and n >= 2 * whole + 1
        checks["strict_over_run_matches_theorem"] = (risk["run"] > risk["BC"]) == expected
    else:
        checks["state_risk_equals_full_history"] = NA
        checks["strict_over_run_matches_theorem"] = NA
    checks["strict_over_face_matches_theorem"] = (risk["face"] > risk["BC"]) == (eta != zero)
    checks["no_predictor_beats_full_history"] = all(risk[name] >= full for name in names)
    checks["coarse_chain_holds"] = (
        full <= risk["BC"] <= risk["BZ"] <= risk["BS"] <= risk["face"]
        and risk["BC"] <= risk["BG"] <= risk["face"]
        and risk["BVC"] <= risk["BC"]
        and risk["BVC"] <= risk["BV"] <= risk["face"]
    )
    checks["future_partition_separates_states"] = NA if horizon_text == "not_computed" else horizon is not None
    if n <= FUTURE_LAW_N_LIMIT and horizon is not None and horizon <= FUTURE_LAW_HORIZON_LIMIT:
        laws = future_laws(alpha, n, horizon)
        checks["future_laws_brute_force_agrees"] = (
            len(laws) == len(histories)
            and distinct_future_laws(laws, horizon) == len(laws)
            and (horizon < 4 or distinct_future_laws(laws, horizon // 2) < len(laws))
        )
    else:
        checks["future_laws_brute_force_agrees"] = NA
    k = cyclic_k(alpha, n)
    if k is None:
        checks["cyclic_reproduction"] = NA
        checks["cyclic_fingerprint_correspondence"] = NA
    else:
        checks["cyclic_reproduction"] = (
            enumeration["histories"] == 4 * k
            and risk["face"] == Q(2 * k - 1, 0, 4 * k * k, d)
            and all(risk[name] == zero for name in ("BZ", "BS", "C", "BC", "run", "full_history"))
            and risk["BV"] == risk["face"]
        )

        def fingerprint_matches(seq: tuple, f: dict) -> bool:
            starts = fair_ring_starts(seq, 2 * k)
            return (
                len(f["Z"]) == 1
                and len(starts) == 2
                and all(u % (2 * k) == f["Z"][0] for u in starts)
                and all(f["e"][s] == 1 - 2 * seq[s] for s in range(h))
            )

        checks["cyclic_fingerprint_correspondence"] = all(fingerprint_matches(seqs[bits], f) for bits, f in feats.items())
    if sorted(checks) != sorted(ROTATION_CHECKS):
        raise AssertionError("checks のキーが、決めた23個でない")

    # ---- 出力 ----
    predictors = {}
    for name in names:
        entry = {"brier": risk[name].to_json(), "classes": str(len(tables[name]))}
        if name not in FEATURE_PREDICTORS:
            entry["table"] = [
                {"key": key, "p": (up / weight).to_json(), "w": weight.to_json()}
                for key, (weight, up) in sorted(tables[name].items())
            ]
        predictors[name] = entry
    baselines = names[: names.index("BV") + 1]
    comparisons = [
        {"baseline": name, "gap": (risk[name] - risk["BC"]).to_json(), "strict": risk[name] > risk["BC"]}
        for name in baselines
    ]
    ablation_gaps = (
        ("C_after_B", risk["face"] - risk["BC"]),
        ("V_after_B", risk["face"] - risk["BV"]),
        ("C_after_BV", risk["BV"] - risk["BVC"]),
        ("V_after_BC", risk["BC"] - risk["BVC"]),
    )
    ablation = [{"gap": value.to_json(), "name": name, "strict": value > zero} for name, value in ablation_gaps]
    coarse = [
        {
            "equals_full": risk[name] == full,
            "feature": name,
            "gap_over_face": (risk["face"] - risk[name]).to_json(),
            "gap_to_full": (risk[name] - full).to_json(),
            "strict_over_face": risk["face"] > risk[name],
        }
        for name in ("BZ", "BS", "BG")
    ]
    inline = n <= STATE_TABLE_INLINE_LIMIT
    result = {
        "family": "rotation",
        "label": case["label"],
        "split": case["split"],
        "alpha": alpha_json(alpha),
        "n": str(n),
        "derived": {
            "beta": beta.to_json(),
            "eta": eta.to_json(),
            "h": str(h),
            "irrational": period is None,
            "omega": omega.to_json(),
            "q_beta": "infinite" if period is None else str(period),
        },
        "gap": {
            "condition": gap["condition"],
            "long_gaps": str(mu),
            "max_gap": gap["max_gap"].to_json(),
            "points": str(gap["points"]),
            "zero_probability": gap["zero_probability"].to_json(),
        },
        "enumeration": {
            "classes_BC": str(enumeration["classes_BC"]),
            "classes_C": str(enumeration["classes_C"]),
            "histories": str(enumeration["histories"]),
            "total_probability": total_probability.to_json(),
            "zero_histories": str(enumeration["zero_histories"]),
            "zero_probability": zero_probability.to_json(),
        },
        "state": {"table": rows if inline else [], "table_inline": inline, "table_sha256": digest(rows)},
        "predictors": predictors,
        "closed_forms": {
            "classes_BC": str(closed["classes_BC"]),
            "classes_C": str(closed["classes_C"]),
            "face": closed["face"].to_json(),
            "full_history": closed["full_history"].to_json(),
            "histories": str(closed["histories"]),
        },
        "comparisons": comparisons,
        "ablation": ablation,
        "coarse": coarse,
        "minimality": {"horizon": horizon_text},
        "checks": checks,
    }
    display = {
        "brier": {name: decimal_string(risk[name]) for name in names},
        "log_bits": {name: _log_bits(tables[name].values()) for name in names},
        "ablation": {name: decimal_string(value) for name, value in ablation_gaps},
        "quantities": {
            "alpha": decimal_string(alpha),
            "eta": decimal_string(eta),
            "max_gap": decimal_string(gap["max_gap"]),
            "zero_probability": decimal_string(gap["zero_probability"]),
        },
    }
    return result, display


# ---------------------------------------------------------------------------
# 9. 負の対照（独立な公平コイン）
# ---------------------------------------------------------------------------


def iid_atoms(n: int):
    """長さ n の全ての列（整数のビットで持ち、組にして渡す）と、次の一回2通り。2^(n+1) 個の同じ重みの原子。"""
    for bits in range(1 << n):
        seq = bits_to_seq(bits, n)
        yield seq, 0
        yield seq, 1


def bucket_atoms(atoms, keys_of, names: list, shift: int) -> tuple:
    """原子を、予測ごとの区分に数える。区分の値は 整数 N + (N1 << shift)（N は原子の数、N1 は次が表の数）。

    keys_of は列だけを引数にとる。同じ列が続けて来たときは、キーを計算し直さない。
    """
    buckets: dict = {name: {} for name in names}
    count = 0
    last, keys = None, None
    up_unit = 1 + (1 << shift)
    for seq, nxt in atoms:
        if seq is not last:
            last, keys = seq, keys_of(seq)
        count += 1
        unit = up_unit if nxt else 1
        for name in names:
            bucket = buckets[name]
            key = keys[name]
            bucket[key] = bucket.get(key, 0) + unit
    return buckets, count


def iid_summary(buckets: dict, atoms: int, shift: int) -> dict:
    """区分ごとの数から、予測ごとの all_half、brier（分数）、classes を作る。"""
    low = (1 << shift) - 1
    summary = {}
    for name, bucket in buckets.items():
        all_half, brier = True, Fraction(0)
        for packed, times in _kinds(bucket).items():
            size, ups = packed & low, packed >> shift
            all_half = all_half and 2 * ups == size
            brier += times * Fraction(ups * (size - ups), size)
        summary[name] = {"all_half": all_half, "brier": brier / atoms, "classes": len(bucket)}
    return summary


def iid_result(case: dict, atoms=None, keys_of=predictor_keys) -> tuple:
    """負の対照の一件。atoms と keys_of は test のための引数（特徴に x_n を混ぜた版を作る）。"""
    n = case["n"]
    h = n // 2
    names = predictor_names(n, with_none=False)
    shift = n + 2
    buckets, count = bucket_atoms(iid_atoms(n) if atoms is None else atoms, keys_of, names, shift)
    summary = iid_summary(buckets, count, shift)
    bisection = True
    for bits in range(1 << n):
        f = features(bits_to_seq(bits, n))
        if not f["Z"] or (f["T"] % 2 == 0 and 0 not in f["D"]):
            bisection = False
            break
    checks = {
        "all_prefixes_kept": count == 2 ** (n + 1),
        "every_bucket_exactly_half": all(entry["all_half"] for entry in summary.values()),
        "every_risk_is_quarter": all(entry["brier"] == Fraction(1, 4) for entry in summary.values()),
        "iid_class_counts_match": summary["C"]["classes"] == 3**h and summary["BC"]["classes"] == 4 * 3 ** (h - 1),
        "necklace_bisection_exists": bisection,
    }
    result = {
        "family": "iid_control",
        "label": case["label"],
        "split": case["split"],
        "n": str(n),
        "atoms": str(count),
        "predictors": {
            name: {"all_half": entry["all_half"], "brier": fraction_json(entry["brier"]), "classes": str(entry["classes"])}
            for name, entry in summary.items()
        },
        "checks": checks,
    }
    low = (1 << shift) - 1
    display = {
        "brier": {name: decimal_string(entry["brier"]) for name, entry in summary.items()},
        "log_bits": {
            name: _log_bits(
                (Fraction(times * (packed & low), count), Fraction(times * (packed >> shift), count))
                for packed, times in _kinds(bucket).items()
            )
            for name, bucket in buckets.items()
        },
    }
    return result, display


def _kinds(bucket: dict) -> dict:
    """区分の値（N と N1 を詰めた整数）ごとに、その値を持つ区分の数を数える。"""
    kinds: dict = {}
    for packed in bucket.values():
        kinds[packed] = kinds.get(packed, 0) + 1
    return kinds


def compute_case(case: dict) -> tuple:
    if case["family"] == "rotation":
        return rotation_result(case)
    return iid_result(case)


# ---------------------------------------------------------------------------
# 10. 封印の後に選ぶ条件（Design Contract 9.4節と、採用案の「設計の変更」）
# ---------------------------------------------------------------------------

_PAST_HOLDOUT_K = (104, 115, 116, 119, 130, 139, 161, 164, 184)
# 偏差帯形の定理の holdout で、同じ回転数と観測の数が計算済みの三件
_EXCLUDED_LABELS = ("rot-irr:d=95:c=4:n=42", "rot-irr:d=34:c=5:n=78", "rot-irr:d=149:c=3:n=314")
# validation の rot-cyc:k=48 と同じ回転数
_EXCLUDED_PQ = (1, 192)
HOLDOUT_SIZES = (
    ("fc-irr-first-false", 2),
    ("fc-irr-first-true", 2),
    ("fc-irr-small", 3),
    ("fc-irr-medium", 3),
    ("fc-irr-large", 2),
    ("fc-cyc", 2),
    ("fc-rat-const", 2),
    ("fc-rat-full", 3),
    ("fc-rat-short", 2),
    ("iid-fc", 1),
)


def _rotation_case(label: str, alpha: Q, n: int) -> dict:
    return {"alpha": alpha_json(alpha), "family": "rotation", "label": label, "n": str(n), "split": "holdout"}


def holdout_strata() -> dict:
    """層ごとの候補の一覧（条件は計算しない。ラベルと alpha と n を並べるだけ）。"""
    strata: dict = {name: [] for name, _ in HOLDOUT_SIZES}
    for d in range(10, 200):
        if d == 14 or not squarefree(d):
            continue
        f = math.isqrt(d)
        for c in (2, 3, 4, 5):
            if 400 * d < (c + 20 * f) ** 2:  # α=(√d-f)/c ≥ 1/20
                continue
            alpha = Q(-f, 1, c, d)
            for n in range(4, 401, 2):
                label = f"rot-irr:d={d}:c={c}:n={n}"
                if label in _EXCLUDED_LABELS:
                    continue
                if n > 160:
                    name = "fc-irr-large"
                elif n > 64:
                    name = "fc-irr-medium"
                elif 4 * (n - 1) ** 2 * d < (c + 2 * (n - 1) * f) ** 2:  # (n-1)α < 1/2
                    name = "fc-irr-first-false"
                elif n * n * d < (c + n * f) ** 2:  # (n-1)α > 1/2 かつ nα < 1
                    name = "fc-irr-first-true"
                else:  # nα > 1
                    name = "fc-irr-small"
                strata[name].append(_rotation_case(label, alpha, n))
    for k in range(100, 200):
        if k not in _PAST_HOLDOUT_K:
            strata["fc-cyc"].append(_rotation_case(f"rot-cyc:k={k}", Q(1, 0, 4 * k, 1), 4 * k))
    for q in range(100, 301):
        for p in range(1, (q + 1) // 2):
            if math.gcd(p, q) != 1 or (p, q) == _EXCLUDED_PQ:
                continue
            if q % 2 == 0:
                const = (2 * q,)
                full = tuple(n for n in (q, q + 2, 2 * q + 2) if not (p == 1 and q % 4 == 0 and n == q))
                short = (2 * (q // 8), 2 * (q // 4) - 2)
            else:
                const = (2 * q, 4 * q)
                full = (2 * q + 2, 2 * q + 4)
                short = (q - 1, 2 * q - 2)
            for name, sizes in (("fc-rat-const", const), ("fc-rat-full", full), ("fc-rat-short", short)):
                for n in sizes:
                    strata[name].append(_rotation_case(f"rot-rat:p={p}:q={q}:n={n}", Q(p, 0, q, 1), n))
    for n in (18, 20):
        strata["iid-fc"].append({"family": "iid_control", "label": f"iid-fc:n={n}", "n": str(n), "split": "holdout"})
    return strata


def select_holdout(seed_hex: str) -> dict:
    if not re.fullmatch(r"[0-9a-f]{64}", seed_hex):
        raise InvalidInput("seed は、小文字の十六進64桁")
    strata = holdout_strata()
    cases = []
    for name, size in HOLDOUT_SIZES:
        ranked = sorted(
            strata[name],
            key=lambda case: (hashlib.sha256(f"{seed_hex}:{case['label']}".encode("ascii")).hexdigest(), case["label"]),
        )
        cases.extend(ranked[:size])
    return {"cases": cases, "schemaVersion": "1"}


# ---------------------------------------------------------------------------
# 11. コマンド
# ---------------------------------------------------------------------------


def has_false_check(results: list) -> bool:
    return any(value is False for result in results for value in result["checks"].values())


def run_request(text: str) -> tuple:
    """入力の全体を先に検査してから、条件ごとに計算する。返すのは (出力の文書, 表示用の小数の一覧)。"""
    cases = parse_request(text)
    computed = [compute_case(case) for case in cases]
    results = [result for result, _ in computed]
    document = {"results": results, "results_sha256": digest(results), "schemaVersion": "1"}
    return document, {case["label"]: display for case, (_, display) in zip(cases, computed)}


def build_meta(request: bytes, document: dict, displays: dict) -> dict:
    """artifact の meta。実装Aだけが書く部分で、二つの実装の照合の対象にしない。"""
    results = document["results"]
    tally: dict = {}
    values = {"true": 0, "not_applicable": 0, "false": 0}
    for result in results:
        key = f"{result['split']}/{result['family']}"
        tally[key] = tally.get(key, 0) + 1
        for value in result["checks"].values():
            values["true" if value is True else "false" if value is False else "not_applicable"] += 1
    return {
        "title": "公平切断形ナッツ定理の厳密な検証（実装A）",
        "theorem": "research/fair-cut-nuts-theorem.md",
        "configuration": {
            "implementation": "experiments/fair_cut_nuts_theorem.py（Python 3 の標準ライブラリだけ）",
            "request_sha256": hashlib.sha256(request).hexdigest(),
            "cases": str(len(results)),
            "cases_by_split_and_family": {key: str(value) for key, value in sorted(tally.items())},
            "check_values": {key: str(value) for key, value in values.items()},
            "markov_orders": [str(k) for k in MARKOV_ORDERS],
            "selection_moduli": ["1", "2"],
            "state_table_inline_limit_n": str(STATE_TABLE_INLINE_LIMIT),
            "horizon_search": "L = 2, 4, 8, ..., 65536。無理数の回転数では n <= 160 のときだけ探す",
            "future_law_brute_force": "n <= 21 かつ horizon <= 1024",
            "random_seed": "乱数は使わない（全列挙）",
        },
        "reproduce": "同じ入力（request_sha256 のファイル）に対して write-artifact を実行すると、同じ results と results_sha256 になる。"
        "check-artifact は、計算し直して results と results_sha256 を照合する。コマンドは research/fair-cut-nuts-theorem.md の8.3節にある。"
        "meta の display の log_bits は浮動小数点で計算した文字列なので、環境によって末尾の桁が変わり得る。",
        "method": [
            "方法E（定義からの全列挙）と方法F（閉じた式・別の計算）を、同じ条件で厳密に照合する。出力するriskと表は方法Eの値である。",
            "方法E: Φ の区切り frac(-tα)、frac(1/2-tα)（t=0..n）を厳密に並べ、最初の区画は中点で定義から列を作り、"
            "以後は区切りを昇順に進んで、その点に乗るコインを反転させる。反転の前の値と、一周して最初の列に戻ることを毎回確かめる。",
            "特徴: 観測した列だけから、半分の窓の表の数を累積和の差で数え、偏りの並び D_n、向かい合う差、Z_n、s*、符号の並び、V_n を作る。",
            "方法F: すき間（点の数、最大のすき間、長いすき間の数、全部0の確率）は α と h だけから計算する。"
            "向かい合う差は、回転の点が二つの弧に入るかで決める（F2）。区分の数は F4 の3、列の全体のriskは F0 の4の式である。",
            "状態を分ける未来の長さは、隣り合う二つの状態を合わせた開区間に、未来の区切りが初めて入る時刻から求める。"
            "n <= 21 で長さが1024以下なら、状態ごとの未来の分布そのものを全列挙して確かめる。",
            "負の対照: 長さ n の全ての列と次の一回の、2^(n+1) 個の同じ重みの原子を数える。列を一つも捨てない。",
            "数は、整数、分数、(p + q√d)/c の整数の三つ組だけで持つ。浮動小数点は、この meta の display の log_bits にだけ使う。",
            "特徴の関数は、観測した列だけを引数にとる。α、x_n、Φ を渡す引数は無い。",
        ],
        "not_shown": [
            "観測の数が奇数の場合。半分でない窓、三人以上、三色以上の場合。",
            "すき間の条件を満たさない h が、無理数の回転数ごとに無限にあるか。",
            "長いすき間が4以上のときに、(B, D_n) が列の全体に届かないこと。",
            "個数、個数と現在の面、直近 k 個、(B, V) の基準に対する一般の命題。(B, V) の後で C が狭義に足す条件。",
            "粗い特徴（公平な切れ目の位置、最初の公平な切れ目、符号の並び）が現在の面の基準に勝つ条件と、列の全体に届く条件。",
            "状態の数を到達可能な列の数より減らす圧縮。h 個より少ない数での D_n の書き直し。",
            "選択収束（偏差帯形ナッツ定理の R1、R1b を引くだけで、今回は証明も計算もしない）。",
            "回転数が未知の族、帯つき一様コイン族、六値のサイコロ、未来の区間のrisk、現実の列。",
            "列の全体を使う予測を上回ること、独立なコインの次の一回を1/2より良く当てること、固有性と新規性。",
        ],
        "next_verification": [
            "実装B（experiments/fair_cut_nuts_theorem.mjs）の同じ入力に対する results_sha256 との照合（Commanderが行う）。",
            "実装、test、この artifact、定理の文書を封印した後に、封印から決まる種で選ぶ22件での再現"
            "（results/fair_cut_nuts_theorem_holdout_preregistration.json、results/fair_cut_nuts_theorem_holdout_result.json）。",
            "Reviewer 二名による評価。",
        ],
        "display": {
            "note": "表示用の小数。厳密な値は results にある。brier、ablation、quantities は厳密な値を小数10桁に四捨五入した文字列、"
            "log_bits は浮動小数点で計算した log risk（bits）で、証拠にも照合にも使わない。",
            "cases": displays,
        },
    }


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        raise InvalidInput(message)


def _read(path: str) -> bytes:
    try:
        with open(path, "rb") as handle:
            return handle.read()
    except OSError as error:
        raise InvalidInput(f"{path} を読めない: {error.strerror}") from None


def _decode(data: bytes, path: str) -> str:
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        raise InvalidInput(f"{path} がUTF-8でない") from None


def main(argv=None) -> int:
    parser = _Parser(prog="fair_cut_nuts_theorem.py", description="公平切断形ナッツ定理の厳密な検証（実装A）")
    commands = parser.add_subparsers(dest="command", required=True, parser_class=_Parser)
    commands.add_parser("run").add_argument("--request", required=True)
    commands.add_parser("select-holdout").add_argument("--seed", required=True)
    for name in ("write-artifact", "check-artifact"):
        command = commands.add_parser(name)
        command.add_argument("--request", required=True)
        command.add_argument("--path", required=True)
    try:
        args = parser.parse_args(argv)
        if args.command == "select-holdout":
            sys.stdout.write(canonical(select_holdout(args.seed)) + "\n")
            return 0
        request = _read(args.request)
        if args.command == "check-artifact":
            try:
                stored = json.loads(_decode(_read(args.path), args.path))
            except ValueError:
                raise InvalidInput(f"{args.path} がJSONでない") from None
            if type(stored) is not dict:
                raise InvalidInput(f"{args.path} が artifact でない")
        document, displays = run_request(_decode(request, args.request))
    except InvalidInput as error:
        sys.stderr.write(f"invalid input: {error}\n")
        return 2
    failed = has_false_check(document["results"])
    if args.command == "run":
        sys.stdout.write(canonical(document) + "\n")
    elif args.command == "write-artifact":
        artifact = dict(document, meta=build_meta(request, document, displays))
        try:
            with open(args.path, "w", encoding="ascii", newline="\n") as handle:
                handle.write(canonical(artifact) + "\n")
        except OSError as error:
            sys.stderr.write(f"invalid input: {args.path} に書けない: {error.strerror}\n")
            return 2
        summary = {"cases": str(len(document["results"])), "false_checks": failed, "results_sha256": document["results_sha256"]}
        sys.stdout.write(canonical(summary) + "\n")
    else:
        matches = {
            "results_sha256_matches": stored.get("results_sha256") == document["results_sha256"],
            "results_match": stored.get("results") == document["results"],
            "stored_digest_is_consistent": "results" in stored and _stored_digest(stored["results"]) == stored.get("results_sha256"),
        }
        summary = dict(matches, false_checks=failed, results_sha256=document["results_sha256"])
        sys.stdout.write(canonical(summary) + "\n")
        failed = failed or not all(matches.values())
    return 1 if failed else 0


def _stored_digest(results) -> str:
    """読み込んだ artifact の results のダイジェスト。正規のJSONに書けない値が混ざっていれば、空の文字列。"""
    try:
        return digest(results)
    except TypeError:
        return ""


if __name__ == "__main__":
    sys.exit(main())
