#!/usr/bin/env python3
"""偏差帯形ナッツ定理の厳密な検証（実装A）。

回転コイン族 R_α、帯つき一様コイン族 U_{K,T}、独立な公平コイン（負の対照）について、
定義からの全列挙（方法E）と閉じた式（方法F）を、整数、分数、Q(√d) の元の厳密な計算で照合する。

命題の番号、出力の形、check の名前は、次の二つの文書に従う。
  tasks/band-nuts-theorem-20261125/design-contract.md
  tasks/band-nuts-theorem-20261125/adopted-proposal.md

決まり:
  - 証拠になる値と並べ替えには、浮動小数点を使わない。浮動小数点を使うのは、
    artifact の meta に入れる表示用の小数（log risk）だけである。
  - 特徴の関数は、観測した列（と既知の α）だけを引数にとる。x_n、Φ、a を渡す引数は無い。
  - 計算の進め方は、採用案の「計算の進め方」の表の実装Aの列に従う
    （区切りを昇順に進んで反転、開区間に初めて入る時刻、閾値の挿入、枝を刈る深さ優先）。

コマンド:
  run --request <path>
  select-holdout --seed <64桁の十六進>
  write-artifact --request <path> --output <path>
  check-artifact --request <path> --path <path>
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from bisect import bisect_left, bisect_right
from fractions import Fraction

MARKOV_ORDERS = (1, 2, 3, 5, 8)
SELECTION_MODULI = (1, 2, 3, 4)
GOOD_DENOMINATOR_LIMIT = 64
STATE_TABLE_INLINE_LIMIT = 34
HORIZON_LIMIT = 65536
HORIZON_IRRATIONAL_N_LIMIT = 160
FUTURE_LAW_N_LIMIT = 21
FUTURE_LAW_H_LIMIT = 1024
BAND_FUTURE_LIMIT = 16
NA = "not_applicable"

ROTATION_CHECKS = (
    "total_probability_is_one",
    "state_count_matches",
    "roundup_bits_are_binary",
    "bh_bijective",
    "uv_bijective",
    "history_probability_matches",
    "flip_formula_matches",
    "face_risk_closed_form",
    "full_history_risk_closed_form",
    "full_history_risk_nonincreasing",
    "strict_over_face_matches_theorem",
    "run_risk_closed_form",
    "strict_over_run_matches_theorem",
    "markov_risk_matches_shorter_history",
    "state_risk_equals_full_history",
    "no_predictor_beats_full_history",
    "interval_length_kinds_at_most_three",
    "future_partition_separates_states",
    "future_laws_brute_force_agrees",
    "selection_cycle_balance",
    "selection_certificate",
    "cyclic_reproduction",
    "cyclic_fingerprint_correspondence",
    "cyclic_synergy_reproduction",
)
BAND_CHECKS = (
    "omega_size_matches_transfer_count",
    "sequence_weight_is_K_plus_1_minus_range",
    "prefix_weights_match_brute_force",
    "reflection_symmetry",
    "uv_prediction_equals_history_prediction",
    "uv_closed_form_matches",
    "uv_risk_equals_full_history",
    "no_predictor_beats_full_history",
    "strict_over_count_matches_theorem",
    "state_count_within_bound",
    "minimality_when_horizon_ge_K",
    "future_law_matches_brute_force",
    "wide_band_bound",
)
IID_CHECKS = ("all_prefixes_kept", "every_bucket_exactly_half", "every_risk_is_quarter")


# ---------------------------------------------------------------------------
# 1. 数: Q(√d) の元を、整数の三つ組 (p + q√d)/c で持つ
# ---------------------------------------------------------------------------


def _sign(p: int, q: int, d: int) -> int:
    """p + q√d の符号（Design Contract 10節の規則）。d は平方因子を持たない正の整数。"""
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

    有理数は d=1、q=0 で持つ。
    """

    __slots__ = ("p", "q", "c", "d")

    def __init__(self, p: int, q: int = 0, c: int = 1, d: int = 1):
        if c == 0:
            raise ZeroDivisionError("Q: denominator is zero")
        if d == 1 and q:
            p, q = p + q, 0
        if c < 0:
            p, q, c = -p, -q, -c
        g = math.gcd(math.gcd(p, q), c)
        if g > 1:
            p, q, c = p // g, q // g, c // g
        self.p, self.q, self.c, self.d = p, q, c, d

    def _lift(self, other) -> "Q":
        if isinstance(other, Q):
            if other.d != self.d:
                raise ValueError("Q: different d")
            return other
        if isinstance(other, int) and not isinstance(other, bool):
            return Q(other, 0, 1, self.d)
        raise TypeError("Q: unsupported operand")

    def __add__(self, other) -> "Q":
        o = self._lift(other)
        return Q(self.p * o.c + o.p * self.c, self.q * o.c + o.q * self.c, self.c * o.c, self.d)

    __radd__ = __add__

    def __neg__(self) -> "Q":
        return Q(-self.p, -self.q, self.c, self.d)

    def __sub__(self, other) -> "Q":
        o = self._lift(other)
        return Q(self.p * o.c - o.p * self.c, self.q * o.c - o.q * self.c, self.c * o.c, self.d)

    def __rsub__(self, other) -> "Q":
        return self._lift(other) - self

    def __mul__(self, other) -> "Q":
        o = self._lift(other)
        return Q(
            self.p * o.p + self.d * self.q * o.q,
            self.p * o.q + self.q * o.p,
            self.c * o.c,
            self.d,
        )

    __rmul__ = __mul__

    def inverse(self) -> "Q":
        norm = self.p * self.p - self.d * self.q * self.q
        if norm == 0:
            raise ZeroDivisionError("Q: inverse of zero")
        return Q(self.p * self.c, -self.q * self.c, norm, self.d)

    def __truediv__(self, other) -> "Q":
        return self * self._lift(other).inverse()

    def __rtruediv__(self, other) -> "Q":
        return self._lift(other) * self.inverse()

    def sign(self) -> int:
        return _sign(self.p, self.q, self.d)

    def __abs__(self) -> "Q":
        return -self if self.sign() < 0 else self

    def _cmp(self, other) -> int:
        o = self._lift(other)
        return _sign(self.p * o.c - o.p * self.c, self.q * o.c - o.q * self.c, self.d)

    def __lt__(self, other) -> bool:
        return self._cmp(other) < 0

    def __le__(self, other) -> bool:
        return self._cmp(other) <= 0

    def __gt__(self, other) -> bool:
        return self._cmp(other) > 0

    def __ge__(self, other) -> bool:
        return self._cmp(other) >= 0

    def __eq__(self, other) -> bool:
        if isinstance(other, int) and not isinstance(other, bool):
            other = Q(other, 0, 1, self.d)
        if not isinstance(other, Q):
            return NotImplemented
        return (self.p, self.q, self.c, self.d) == (other.p, other.q, other.c, other.d)

    def __hash__(self) -> int:
        return hash((self.p, self.q, self.c))

    def floor(self) -> int:
        """床関数（Design Contract 10節）。⌊q√d⌋ を整数の平方根で求める。"""
        square = self.q * self.q * self.d
        root = math.isqrt(square) if self.q >= 0 else -math.isqrt(square) - 1
        return (self.p + root) // self.c

    def frac(self) -> "Q":
        return self - self.floor()

    def to_json(self) -> dict:
        return {"a": fraction_json(Fraction(self.p, self.c)), "b": fraction_json(Fraction(self.q, self.c))}

    def __repr__(self) -> str:
        return f"Q({self.p}, {self.q}, {self.c}, d={self.d})"


def fraction_json(value: Fraction) -> dict:
    return {"den": str(value.denominator), "num": str(value.numerator)}


def alpha_json(alpha: Q) -> dict:
    out = alpha.to_json()
    out["d"] = str(alpha.d)
    return out


def squarefree(d: int) -> bool:
    return all(d % (f * f) for f in range(2, math.isqrt(d) + 1))


# ---------------------------------------------------------------------------
# 2. 入力の検査（Design Contract 12.3節、提案Aの I1〜I4）
# ---------------------------------------------------------------------------


class InvalidInput(Exception):
    """不正な入力（終了コード2）。"""


_INTEGER = re.compile(r"0|-?[1-9][0-9]*")
_SPLITS = ("exploration", "validation", "holdout")


def _integer(value, name: str) -> int:
    if not isinstance(value, str) or not _INTEGER.fullmatch(value):
        raise InvalidInput(f"{name}: not a canonical integer string")
    return int(value)


def _exact_keys(obj, keys, name: str) -> None:
    if not isinstance(obj, dict) or set(obj) != set(keys):
        raise InvalidInput(f"{name}: keys must be exactly {sorted(keys)}")


def _fraction(obj, name: str) -> Fraction:
    _exact_keys(obj, ("den", "num"), name)
    den = _integer(obj["den"], name + ".den")
    num = _integer(obj["num"], name + ".num")
    if den <= 0:
        raise InvalidInput(f"{name}: denominator must be positive")
    return Fraction(num, den)


def _alpha(obj, name: str) -> Q:
    _exact_keys(obj, ("a", "b", "d"), name)
    d = _integer(obj["d"], name + ".d")
    a = _fraction(obj["a"], name + ".a")
    b = _fraction(obj["b"], name + ".b")
    if d < 1:
        raise InvalidInput(f"{name}: d must be at least 1")
    if d == 1 and b != 0:
        raise InvalidInput(f"{name}: d=1 requires b=0")
    if d >= 2 and not squarefree(d):
        raise InvalidInput(f"{name}: d has a square factor")
    if d >= 2 and b == 0:
        raise InvalidInput(f"{name}: d>=2 requires b!=0")
    c = a.denominator * b.denominator // math.gcd(a.denominator, b.denominator)
    alpha = Q(a.numerator * (c // a.denominator), b.numerator * (c // b.denominator), c, d)
    if not (alpha.sign() > 0 and alpha < Q(1, 0, 2, d)):
        raise InvalidInput(f"{name}: alpha must satisfy 0 < alpha < 1/2")
    return alpha


def parse_request(text: str) -> list:
    """入力の全体を検査し、計算に使う形の条件の一覧を返す。不正なら InvalidInput。"""
    try:
        document = json.loads(text)
    except ValueError as error:
        raise InvalidInput(f"request is not JSON: {error}") from None
    _exact_keys(document, ("cases", "schemaVersion"), "request")
    if document["schemaVersion"] != "1":
        raise InvalidInput('schemaVersion must be "1"')
    if not isinstance(document["cases"], list):
        raise InvalidInput("cases must be a list")
    cases, labels = [], set()
    for index, raw in enumerate(document["cases"]):
        name = f"cases[{index}]"
        if not isinstance(raw, dict):
            raise InvalidInput(f"{name}: must be an object")
        family = raw.get("family")
        if family == "rotation":
            _exact_keys(raw, ("family", "label", "split", "alpha", "n"), name)
            case = {"alpha": _alpha(raw["alpha"], name + ".alpha")}
        elif family == "band":
            _exact_keys(raw, ("family", "label", "split", "K", "T", "n", "method"), name)
            case = {"K": _integer(raw["K"], name + ".K"), "T": _integer(raw["T"], name + ".T"), "method": raw["method"]}
            if case["method"] not in ("omega", "prefix"):
                raise InvalidInput(f"{name}: method must be omega or prefix")
            if case["K"] < 1:
                raise InvalidInput(f"{name}: K must be at least 1")
        elif family == "iid_control":
            features = raw.get("features")
            if features == "rotation":
                _exact_keys(raw, ("family", "label", "split", "features", "n", "alpha"), name)
                case = {"features": features, "alpha": _alpha(raw["alpha"], name + ".alpha")}
            elif features == "band":
                _exact_keys(raw, ("family", "label", "split", "features", "n"), name)
                case = {"features": features}
            else:
                raise InvalidInput(f"{name}: features must be rotation or band")
        else:
            raise InvalidInput(f"{name}: unknown family")
        label, split = raw["label"], raw["split"]
        if not isinstance(label, str) or not label or any(not 0x20 <= ord(ch) <= 0x7E for ch in label):
            raise InvalidInput(f"{name}: label must be a non-empty printable ASCII string")
        if label in labels:
            raise InvalidInput(f"{name}: duplicate label")
        labels.add(label)
        if split not in _SPLITS:
            raise InvalidInput(f"{name}: unknown split")
        n = _integer(raw["n"], name + ".n")
        if n < 1:
            raise InvalidInput(f"{name}: n must be at least 1")
        if family == "band" and case["T"] <= n:
            raise InvalidInput(f"{name}: T must be greater than n")
        case.update(family=family, label=label, split=split, n=n)
        cases.append(case)
    return cases


# ---------------------------------------------------------------------------
# 3. 生成（方法E: 定義からの全列挙）
# ---------------------------------------------------------------------------


def coin(phi: Q, t: int, gamma: Q) -> int:
    """定義: x_t = 1{frac(Φ + tγ) ≥ 1/2}。"""
    return 1 if (phi + gamma * t).frac() >= Q(1, 0, 2, gamma.d) else 0


def rotation_intervals(gamma: Q, total: int) -> list:
    """Φ∈[0,1) を、コイン x_0..x_{total-1} のどれかが変わる点で区切り、(列のビット, 区間の長さ) を並べる。

    ビット t が x_t。区切りは frac(-tγ)（ここで x_t は1から0へ）と frac(1/2-tγ)（0から1へ）。
    最初の区間は中点で定義から作り、以後は区切りを昇順に進んで、その点に乗るコインを反転させる。
    反転の前の値が期待どおりであることと、一周して最初の列に戻ることを、実行のたびに確かめる。
    """
    d = gamma.d
    half = Q(1, 0, 2, d)
    events: dict = {}
    for t in range(total):
        turn = gamma * t
        events.setdefault((-turn).frac(), []).append((t, 1))
        events.setdefault((half - turn).frac(), []).append((t, 0))
    points = sorted(events)
    if points[0] != 0:
        raise AssertionError("the smallest breakpoint must be 0")
    middle = (points[0] + points[1]) / 2
    bits = 0
    for t in range(total):
        bits |= coin(middle, t, gamma) << t
    first = bits
    intervals = []
    for index, left in enumerate(points):
        if index:
            for t, before in events[left]:
                if (bits >> t) & 1 != before:
                    raise AssertionError("coin value before a breakpoint is not as expected")
                bits ^= 1 << t
        right = points[index + 1] if index + 1 < len(points) else Q(1, 0, 1, d)
        intervals.append((bits, right - left))
    for t, before in events[points[0]]:
        if (bits >> t) & 1 != before:
            raise AssertionError("coin value before the wrap-around is not as expected")
        bits ^= 1 << t
    if bits != first:
        raise AssertionError("one full turn does not return to the first sequence")
    return intervals


def bits_to_sequence(bits: int, n: int) -> str:
    """下位 n ビットを、x_0 を先頭にした文字列にする。"""
    return format(bits & ((1 << n) - 1), f"0{n}b")[::-1] if n else ""


def walk_counts(K: int, T: int) -> list:
    """N_j(ℓ)（j=0..T、ℓ=0..K）: 水位 ℓ から始めて [0,K] にとどまる長さ j の歩みの数。"""
    table = [[1] * (K + 1)]
    for _ in range(T):
        last = table[-1]
        table.append([(last[level - 1] if level else 0) + (last[level + 1] if level < K else 0) for level in range(K + 1)])
    return table


def band_prefix_weights(K: int, T: int, n: int) -> dict:
    """`prefix`: 長さ n の列を全て並べ、列ごとに (続き方の数, 次が表の続き方の数) を N_r で数える。

    重みが0の列（振れ幅が K を超える列）は載せない。
    """
    counts = walk_counts(K, T)
    remaining, before_last = counts[T - n], counts[T - n - 1]
    weights = {}
    for code in range(1 << n):
        seq = format(code, f"0{n}b")
        level = low = high = 0
        for ch in seq:
            level += 1 if ch == "1" else -1
            if level < low:
                low = level
            elif level > high:
                high = level
        weight = weight_up = 0
        for start in range(-low, K - high + 1):
            now = start + level
            weight += remaining[now]
            if now < K:
                weight_up += before_last[now + 1]
        if weight:
            weights[seq] = (weight, weight_up)
    return weights


def band_omega_counts(K: int, T: int) -> tuple:
    """`omega`: 組 (a, s) を、水位が帯を出た枝を捨てる深さ優先で全て並べる。

    葉の一枚が一組。N_j は使わない。返すのは、(列のビット -> 組の数, 組の総数)。上がる歩みが1。
    """
    per_sequence: dict = {}
    size = 0
    for start in range(K + 1):
        stack = [(0, start, 0)]
        while stack:
            t, level, bits = stack.pop()
            if t == T:
                per_sequence[bits] = per_sequence.get(bits, 0) + 1
                size += 1
                continue
            if level < K:
                stack.append((t + 1, level + 1, bits | (1 << t)))
            if level > 0:
                stack.append((t + 1, level - 1, bits))
    return per_sequence, size


def count_sequences_within_range(K: int, T: int) -> int:
    """振れ幅が K 以下である長さ T の列の数（列だけを深さ優先で伸ばして数える）。"""
    total = 0
    stack = [(0, 0, 0, 0)]
    while stack:
        t, level, low, high = stack.pop()
        if t == T:
            total += 1
            continue
        for step in (1, -1):
            now = level + step
            new_low, new_high = min(low, now), max(high, now)
            if new_high - new_low <= K:
                stack.append((t + 1, now, new_low, new_high))
    return total


def iid_atoms(n: int):
    """独立な公平コイン: 長さ n の全ての列と次の一回の組（2^{n+1} 個の同じ重みの原子）。"""
    for code in range(1 << n):
        seq = format(code, f"0{n}b")
        yield seq, 0
        yield seq, 1


# ---------------------------------------------------------------------------
# 4. 特徴（観測した列と、既知の α だけを引数にとる）
# ---------------------------------------------------------------------------


def rotation_features(seq: str, alpha: Q) -> dict:
    """列 x_0..x_{n-1} と既知の α から、B、H、u、v、C_n の判定、V_n を作る（2.1節。全関数）。"""
    beta = alpha * 2
    flips = roundups = 0
    binary = True
    low = high = current = beta * 0  # δ_0 = 0
    for j in range(1, len(seq)):
        if seq[j] != seq[j - 1]:
            flips += 1
        share = beta * j  # 長さに比例した取り分 jβ
        roundup = flips - share.floor()  # e_j = F_j - ⌊jβ⌋
        roundups += roundup
        if roundup not in (0, 1):
            binary = False
        current = share - flips  # δ_j = jβ - F_j
        if current < low:
            low = current
        elif high < current:
            high = current
    u, v = current - low, high - current
    return {
        "B": int(seq[-1]),
        "H": roundups,
        "u": u,
        "v": v,
        "valid": u + v < 1,  # C_n は u+v<1 のとき valid(H)、そうでなければ invalid
        "binary": binary,
        "V": (seq[0::2].count("1"), seq[1::2].count("1")),  # (c_{2,0}, c_{2,1})
    }


def band_features(seq: str) -> tuple:
    """列 s_0..s_{n-1} から、底からの高さ u と天井からの深さ v を作る（2.2節。切り詰めない）。"""
    level = low = high = 0
    for ch in seq:
        level += 1 if ch == "1" else -1
        if level < low:
            low = level
        elif level > high:
            high = level
    return level - low, high - level


def swing(seq: str) -> int:
    """コインの偏差 W_0..W_n の振れ幅（最高点と最低点の差）。u + v に等しい。"""
    return sum(band_features(seq))


def baseline_keys(seq: str) -> dict:
    """列から作る、通常の基準の区分のキー（8節、12.5節）。"""
    n, last, ones = len(seq), seq[-1], seq.count("1")
    run = n - len(seq.rstrip(last))
    keys = {
        "face": f"B={last}",
        "count": f"c={ones}",
        "count_face": f"c={ones}|B={last}",
        "run": f"B={last}|r={run}",
    }
    for k in MARKOV_ORDERS:
        if k <= n:
            keys[f"markov_{k}"] = seq[n - k:]
    return keys


def _rotation_keys(seq: str, features: dict) -> dict:
    keys = baseline_keys(seq)
    face, (evens, odds) = features["B"], features["V"]
    cut = ("valid", features["H"]) if features["valid"] else ("invalid",)
    keys["BV"] = f"B={face}|c20={evens}|c21={odds}"
    keys["BC"] = (face, cut)
    keys["BVC"] = (face, evens, odds, cut)
    keys["full_history"] = seq
    return keys


def rotation_feature_keys(seq: str, alpha: Q) -> dict:
    """回転コイン族の特徴で作る、全ての基準の区分のキー。"""
    return _rotation_keys(seq, rotation_features(seq, alpha))


def band_feature_keys(seq: str) -> dict:
    """帯つき一様コイン族の特徴で作る、全ての基準の区分のキー。"""
    keys = baseline_keys(seq)
    keys["uv"] = band_features(seq)
    keys["full_history"] = seq
    return keys


def fair_half_window_starts(seq: str) -> list:
    """観測した一周期を円環にし、長さが半分の窓で、表が窓のちょうど半分になる始まりを全て返す。"""
    n = len(seq)
    half = n // 2
    ones = seq[:half].count("1")
    starts = []
    for start in range(n):
        if 2 * ones == half:
            starts.append(start)
        ones += (seq[(start + half) % n] == "1") - (seq[start] == "1")
    return starts


# ---------------------------------------------------------------------------
# 5. 表とrisk
# ---------------------------------------------------------------------------


def partition_risk(table: dict, zero):
    """区分ごとの [重み w, 次が表の重み w1] から、Brier risk Σ w·p(1-p) = Σ w1(w-w1)/w。"""
    return sum((cell[1] * (cell[0] - cell[1]) / cell[0] for cell in table.values()), zero)


def _add(table: dict, key, weight, weight_up, zero) -> None:
    cell = table.setdefault(key, [zero, zero])
    cell[0] = cell[0] + weight
    cell[1] = cell[1] + weight_up


def _predictor_names(n: int, special: tuple) -> list:
    names = ["none", "face", "count", "count_face", "run"]
    names += [f"markov_{k}" for k in MARKOV_ORDERS if k <= n]
    return names + list(special)


# ---------------------------------------------------------------------------
# 6. 閉じた式（方法F。生成の部品を呼ばない）
# ---------------------------------------------------------------------------


def full_history_risks(beta: Q, n: int) -> list:
    """R_H(1..n) の閉じた式（R5 の3）。閾値 τ_k = 1 - frac(kβ) を一つずつ挿入する。"""
    d = beta.d
    zero, one = Q(0, 0, 1, d), Q(1, 0, 1, d)
    ticks = [zero, one]
    risks = []
    for k in range(1, n + 1):
        tau = one - (beta * k).frac()
        index = bisect_left(ticks, tau)
        if ticks[index] == tau:
            risks.append(zero)
            continue
        left, right = tau - ticks[index - 1], ticks[index] - tau
        risks.append(left * right / (left + right))
        ticks.insert(index, tau)
    return risks


def rotation_closed_forms(alpha: Q, n: int) -> dict:
    """回転コイン族の閉じた式（R5）。"""
    beta = alpha * 2
    inverse = beta.inverse()
    m, theta = inverse.floor(), inverse.frac()
    return {
        "beta": beta,
        "m": m,
        "theta": theta,
        "face": beta * (1 - beta),
        "run": beta * theta * (1 - theta),
        "full_history": full_history_risks(beta, n),
    }


def predicted_next(beta: Q, face: int, u: Q, v: Q) -> Q:
    """R5 の1: (B, u, v) のもとで次が表である確率。"""
    if v >= beta:
        flip = Q(0, 0, 1, beta.d)
    elif u >= 1 - beta:
        flip = Q(1, 0, 1, beta.d)
    else:
        flip = (beta - v) / (1 - u - v)
    return flip if face == 0 else 1 - flip


def band_uv_closed_form(counts: list, K: int, r: int, u: int, v: int) -> Fraction:
    """U1 の二つ目の式: π_{u,v} = 1/2 + (G_{r-1}(v) - G_{r-1}(u)) / (2Z)。"""

    def g(w: int) -> int:
        row = counts[r - 1]
        return (row[w] if 0 <= w <= K else 0) + (row[w - 1] if 0 <= w - 1 <= K else 0)

    z = sum(counts[r][u:K - v + 1])
    return Fraction(1, 2) + Fraction(g(v) - g(u), 2 * z)


# ---------------------------------------------------------------------------
# 7. 最小性と選択
# ---------------------------------------------------------------------------


def state_boundaries(alpha: Q, n: int) -> list:
    """状態（Φ の区間）の境界: t=0..n-1 の区切りを昇順に並べたもの。"""
    half = Q(1, 0, 2, alpha.d)
    points = set()
    for t in range(n):
        turn = alpha * t
        points.add((-turn).frac())
        points.add((half - turn).frac())
    return sorted(points)


def separation_horizon(alpha: Q, n: int):
    """未来の区切り（R4 の補題）が全ての状態を分ける最小の h∈{2,4,…,65536}。無ければ None。

    隣り合う二つの状態を合わせた開区間 (s_i, s_{i+2})（円周として数える）ごとに、
    未来の区切りが初めて入る時刻を調べる。区切りが境界 s_{i+1} に重なる場合は、
    (s_i, s_{i+2}) だけに入ったと数える。
    """
    bounds = state_boundaries(alpha, n)
    size = len(bounds)
    entered = [False] * size  # entered[i]: 開区間 (s_i, s_{i+2}) に未来の区切りが入った
    missing = size
    half = Q(1, 0, 2, alpha.d)
    for t in range(n, n + HORIZON_LIMIT):
        turn = alpha * t
        for point in ((-turn).frac(), (half - turn).frac()):
            index = bisect_right(bounds, point) - 1  # s_index <= point < s_{index+1}
            touched = (index - 1,) if bounds[index] == point else (index - 1, index)
            for pair in touched:
                if not entered[pair % size]:
                    entered[pair % size] = True
                    missing -= 1
        if not missing:
            horizon = 2
            while horizon < t - n + 1:
                horizon *= 2
            return horizon
    return None


def future_laws(alpha: Q, n: int, h: int) -> dict:
    """状態（観測した列のビット）ごとに、未来 (x_n..x_{n+h-1}) のビット -> Φ の長さ。"""
    zero = Q(0, 0, 1, alpha.d)
    mask = (1 << n) - 1
    laws: dict = {}
    for bits, length in rotation_intervals(alpha, n + h):
        law = laws.setdefault(bits & mask, {})
        future = bits >> n
        law[future] = law.get(future, zero) + length
    return laws


def distinct_future_laws(laws: dict, h: int) -> int:
    """未来の最初の h 個の条件付き分布（状態の重みで割ったもの）が、状態の間で何種類あるか。"""
    keep = (1 << h) - 1
    kinds = set()
    for law in laws.values():
        cut: dict = {}
        total = None
        for future, length in law.items():
            key = future & keep
            cut[key] = cut[key] + length if key in cut else length
            total = length if total is None else total + length
        kinds.add(frozenset((key, length / total) for key, length in cut.items()))
    return len(kinds)


def selection_rows(alpha: Q) -> tuple:
    """R1（有理数: 一巡の表の数）と R1b（無理数: 良い分母ごとの |2S-q| の最大）。

    返すのは (selection の配列, selection_cycle_balance, selection_certificate)。
    """
    irrational = alpha.d != 1
    half = Q(1, 0, 2, alpha.d)
    rows, cycle_ok, certificate_ok = [], True, True
    for s in SELECTION_MODULI:
        gamma = alpha * s
        row = {"s": str(s), "cycle_length": NA, "cycle_ones": [], "good_denominators": []}
        if irrational:
            for q in range(1, GOOD_DENOMINATOR_LIMIT + 1):
                scaled = gamma * q
                p = (scaled + half).floor()
                if math.gcd(p, q) != 1 or not abs(scaled - p) * q < 1:
                    continue
                worst = max(abs(2 * bin(bits).count("1") - q) for bits, _ in rotation_intervals(gamma, q))
                row["good_denominators"].append({"q": str(q), "p": str(p), "max_abs_2S_minus_q": str(worst)})
                certificate_ok = certificate_ok and worst <= 3
        else:
            length = alpha.c // math.gcd(s, alpha.c)
            ones = sorted({bin(bits).count("1") for bits, _ in rotation_intervals(gamma, length)})
            row["cycle_length"] = str(length)
            row["cycle_ones"] = [str(value) for value in ones]
            expected = [length // 2] if length % 2 == 0 else [(length - 1) // 2, (length + 1) // 2]
            cycle_ok = cycle_ok and ones == expected
        rows.append(row)
    return rows, (NA if irrational else cycle_ok), (certificate_ok if irrational else NA)


def cyclic_k(alpha: Q, n: int):
    """値による適用: α = 1/(4k) かつ n = 4k なら k。そうでなければ None（ラベルでは決めない）。"""
    if alpha.d == 1 and alpha.p == 1 and alpha.c % 4 == 0 and n == alpha.c:
        return alpha.c // 4
    return None


def band_future_counts(K: int, r: int) -> list:
    """水位 ℓ=0..K ごとに、ℓ から始めて帯にとどまる長さ r の歩みを全て並べる。

    返す cumulative[j][f] は、ℓ<j のうち、未来の列 f（ビット。上がる歩みが1）が帯にとどまる水位の数。
    状態 (u,v) の未来の数え上げは cumulative[K-v+1] - cumulative[u]（水位 ℓ∈[u,K-v] の分の和）。
    """
    cumulative = [[0] * (1 << r)]
    for start in range(K + 1):
        row = cumulative[-1][:]
        stack = [(0, start, 0)]
        while stack:
            t, level, bits = stack.pop()
            if t == r:
                row[bits] += 1
                continue
            if level < K:
                stack.append((t + 1, level + 1, bits | (1 << t)))
            if level > 0:
                stack.append((t + 1, level - 1, bits))
        cumulative.append(row)
    return cumulative


# ---------------------------------------------------------------------------
# 8. checks と、一件の出力
# ---------------------------------------------------------------------------


def _table_json(table: dict, to_json, total=None) -> list:
    rows = []
    for key in sorted(table):
        weight, weight_up = table[key]
        probability = weight_up / weight if total is None else Fraction(weight_up, weight)
        share = weight if total is None else Fraction(weight, total)
        rows.append({"key": key, "p": to_json(probability), "w": to_json(share)})
    return rows


def _to_float(value: Q) -> float:
    """表示用。2^-64 までの厳密な切り捨てを経て、浮動小数点へ直す。"""
    return (value * (1 << 64)).floor() / (1 << 64)


def _decimal(value, digits: int = 10) -> str:
    """表示用の小数（厳密な値を四捨五入した文字列）。value は 0 以上の Q か Fraction。"""
    scaled = value * 10 ** digits
    whole = (scaled + Q(1, 0, 2, value.d)).floor() if isinstance(value, Q) else math.floor(scaled + Fraction(1, 2))
    text = str(whole).rjust(digits + 1, "0")
    return f"{text[:-digits]}.{text[-digits:]}"


def _entropy_bits(p: float) -> float:
    return 0.0 if p <= 0.0 or p >= 1.0 else -(p * math.log2(p) + (1 - p) * math.log2(1 - p))


def _log_bits(cells) -> str:
    """表示用の log risk（bits）。cells は (区分の確率, 次が表の確率) の浮動小数点の組。"""
    return f"{sum(weight * _entropy_bits(p) for weight, p in cells):.6f}"


def rotation_result(case: dict, closed_form_alpha: Q = None) -> tuple:
    """回転コイン族の一件。返すのは (出力の一件, 表示用の小数)。

    closed_form_alpha は、閉じた式（方法F）に渡す α。省けば条件の α。
    別の α を渡すと、方法Eと方法Fの照合が偽になる（check が形だけでないことの確認に使う）。
    """
    alpha, n = case["alpha"], case["n"]
    d = alpha.d
    zero, one = Q(0, 0, 1, d), Q(1, 0, 1, d)
    irrational = d != 1
    beta = alpha * 2
    q_beta = None if irrational else (alpha.c // 2 if alpha.c % 2 == 0 else alpha.c)
    inverse = beta.inverse()
    m, theta = inverse.floor(), inverse.frac()

    # 方法E: 定義からの全列挙。観測した列ごとに、Φ の長さと、次が表の長さを足す。
    weights: dict = {}
    total = zero
    for bits, length in rotation_intervals(alpha, n + 1):
        _add(weights, bits_to_sequence(bits, n), length, length if bits >> n & 1 else zero, zero)
        total = total + length

    # 列ごとの特徴（列と α だけから）と、基準ごとの区分。
    names = _predictor_names(n, ("BV", "BC", "BVC", "full_history"))
    tables: dict = {name: {} for name in names}
    rows = []
    for seq, (weight, weight_up) in weights.items():
        features = rotation_features(seq, alpha)
        keys = _rotation_keys(seq, features)
        keys["none"] = ""
        for name in names:
            _add(tables[name], keys[name], weight, weight_up, zero)
        rows.append((features, seq, weight, weight_up))
    risks = {name: partition_risk(tables[name], zero) for name in names}
    risk_history = risks["full_history"]

    # 方法F: 閉じた式。
    closed = rotation_closed_forms(closed_form_alpha if closed_form_alpha is not None else alpha, n)
    closed_history = closed["full_history"]
    markov = [k for k in MARKOV_ORDERS if k <= n]

    checks = dict.fromkeys(ROTATION_CHECKS, NA)
    expected_count = 2 * (n if irrational else min(n, q_beta))
    state_count = len({(f["B"], f["H"]) for f, _, _, _ in rows})
    length_kinds = len({weight for _, _, weight, _ in rows})
    checks["total_probability_is_one"] = total == one
    checks["state_count_matches"] = len(weights) == expected_count
    checks["roundup_bits_are_binary"] = all(f["binary"] and f["valid"] for f, _, _, _ in rows)
    checks["bh_bijective"] = state_count == len(weights)
    checks["uv_bijective"] = len({(f["B"], f["u"], f["v"]) for f, _, _, _ in rows}) == len(weights)
    checks["history_probability_matches"] = all(weight == (1 - f["u"] - f["v"]) / 2 for f, _, weight, _ in rows)
    checks["flip_formula_matches"] = all(
        weight_up / weight == predicted_next(closed["beta"], f["B"], f["u"], f["v"]) for f, _, weight, weight_up in rows
    )
    checks["face_risk_closed_form"] = risks["face"] == closed["face"]
    checks["full_history_risk_closed_form"] = risk_history == closed_history[n - 1]
    checks["full_history_risk_nonincreasing"] = all(closed_history[k] <= closed_history[k - 1] for k in range(1, n))
    checks["strict_over_face_matches_theorem"] = (risk_history < risks["face"]) == (n >= 2)
    if n >= m + 2:
        checks["run_risk_closed_form"] = risks["run"] == closed["run"]
    checks["strict_over_run_matches_theorem"] = (risk_history < risks["run"]) == (
        closed["theta"] != 0 and n >= 2 * closed["m"] + 1
    )
    checks["markov_risk_matches_shorter_history"] = all(risks[f"markov_{k}"] == closed_history[k - 1] for k in markov)
    checks["state_risk_equals_full_history"] = risks["BC"] == risk_history and risks["BVC"] == risk_history
    checks["no_predictor_beats_full_history"] = all(risk >= risk_history for risk in risks.values())
    checks["interval_length_kinds_at_most_three"] = length_kinds <= 3

    # R4: 状態を分ける未来の長さ。
    if irrational and n > HORIZON_IRRATIONAL_N_LIMIT:
        horizon = "not_computed"
    else:
        found = separation_horizon(alpha, n)
        horizon = "not_found" if found is None else str(found)
        checks["future_partition_separates_states"] = found is not None
        if found is not None and n <= FUTURE_LAW_N_LIMIT and found <= FUTURE_LAW_H_LIMIT:
            laws = future_laws(alpha, n, found)
            checks["future_laws_brute_force_agrees"] = (
                len(laws) == len(weights)
                and distinct_future_laws(laws, found) == len(laws)
                and (found < 4 or distinct_future_laws(laws, found // 2) < len(laws))
            )

    # R1、R1b: 選択収束。
    selection, checks["selection_cycle_balance"], checks["selection_certificate"] = selection_rows(alpha)

    # R3: 周期ネックレス形の再現（α = 1/(4k)、n = 4k）。
    k = cyclic_k(alpha, n)
    if k is not None:
        face_table = tables["face"]
        checks["cyclic_reproduction"] = (
            len(weights) == 4 * k
            and risks["face"] == Q(2 * k - 1, 0, 4 * k * k, d)
            and sorted(face_table) == ["B=0", "B=1"]
            and all(cell[0] == Q(1, 0, 2, d) for cell in face_table.values())
            and face_table["B=0"][1] / face_table["B=0"][0] == Q(1, 0, 2 * k, d)
            and face_table["B=1"][1] / face_table["B=1"][0] == Q(2 * k - 1, 0, 2 * k, d)
            and risks["run"] == zero
            and risk_history == zero
            and risks["BV"] == risks["face"]
        )
        checks["cyclic_fingerprint_correspondence"] = all(
            f["H"] % 2 == 0
            and len(starts) == 2
            and all(start % (2 * k) == (k - f["H"] // 2) % (2 * k) for start in starts)
            for f, starts in ((f, fair_half_window_starts(seq)) for f, seq, _, _ in rows)
        )
        if k >= 2:
            synergy = {"probe": {}, "cut": {}, "both": {}}
            even = all(f["H"] % 2 == 0 for f, _, _, _ in rows)
            for f, seq, weight, weight_up in rows:
                probe, cut = seq[k - 1], (-(f["H"] // 2)) % k
                _add(synergy["probe"], (f["B"], probe), weight, weight_up, zero)
                _add(synergy["cut"], (f["B"], cut), weight, weight_up, zero)
                _add(synergy["both"], (f["B"], probe, cut), weight, weight_up, zero)
            checks["cyclic_synergy_reproduction"] = (
                even
                and partition_risk(synergy["probe"], zero) == Q(k - 1, 0, 2 * k * k, d)
                and partition_risk(synergy["cut"], zero) == Q(1, 0, 4 * k, d)
                and partition_risk(synergy["both"], zero) == zero
            )

    # 出力。
    rows.sort(key=lambda row: (row[0]["B"], row[0]["H"], row[1]))
    state_table = [
        {
            "B": str(f["B"]),
            "H": str(f["H"]),
            "history": seq,
            "p": (weight_up / weight).to_json(),
            "u": f["u"].to_json(),
            "v": f["v"].to_json(),
            "w": weight.to_json(),
        }
        for f, seq, weight, weight_up in rows
    ]
    inline = n <= STATE_TABLE_INLINE_LIMIT
    predictors = {}
    for name in names:
        predictors[name] = {"brier": risks[name].to_json(), "classes": str(len(tables[name]))}
        if name not in ("BC", "BVC", "full_history"):
            predictors[name]["table"] = _table_json(tables[name], Q.to_json)
    closed_forms = {
        "face": closed["face"].to_json(),
        "full_history": closed_history[n - 1].to_json(),
        "run": closed["run"].to_json() if n >= m + 2 else NA,
    }
    for k_order in markov:
        closed_forms[f"markov_{k_order}"] = closed_history[k_order - 1].to_json()
    comparisons = []
    for name in _predictor_names(n, ("BV",)):
        gap = risks[name] - risks["BC"]
        comparisons.append({"baseline": name, "gap": gap.to_json(), "strict": gap.sign() > 0})
    result = {
        "family": "rotation",
        "label": case["label"],
        "split": case["split"],
        "alpha": alpha_json(alpha),
        "n": str(n),
        "derived": {
            "beta": beta.to_json(),
            "irrational": irrational,
            "q_beta": "infinite" if irrational else str(q_beta),
            "m": str(m),
            "theta": theta.to_json(),
        },
        "enumeration": {"histories": str(len(weights)), "total_probability": total.to_json()},
        "state": {
            "count": str(state_count),
            "expected_count": str(expected_count),
            "interval_length_kinds": str(length_kinds),
            "table_inline": inline,
            "table_sha256": digest(state_table),
            "table": state_table if inline else [],
        },
        "predictors": predictors,
        "closed_forms": closed_forms,
        "comparisons": comparisons,
        "selection": selection,
        "minimality": {"horizon": horizon},
        "checks": checks,
    }
    display = {
        "brier": {name: _decimal(risks[name]) for name in names},
        "log_bits": {
            name: _log_bits((_to_float(w), _to_float(w1) / _to_float(w)) for w, w1 in tables[name].values())
            for name in names
        },
        "ablation_brier": {
            "B_minus_BV": _decimal(risks["face"] - risks["BV"]),
            "B_minus_BC": _decimal(risks["face"] - risks["BC"]),
            "BV_minus_BVC": _decimal(risks["BV"] - risks["BVC"]),
            "BC_minus_BVC": _decimal(risks["BC"] - risks["BVC"]),
        },
    }
    return result, display


def band_result(case: dict) -> tuple:
    """帯つき一様コイン族の一件。返すのは (出力の一件, 表示用の小数)。"""
    K, T, n, method = case["K"], case["T"], case["n"], case["method"]
    r = T - n
    counts = walk_counts(K, T)
    checks = dict.fromkeys(BAND_CHECKS, NA)

    # 方法E: 列ごとの (重み, 次が表の重み)。`omega` は組の全列挙、`prefix` は N_r による数え上げ。
    from_prefix = band_prefix_weights(K, T, n)
    per_sequence = None
    if method == "omega":
        per_sequence, omega_size = band_omega_counts(K, T)
        tally: dict = {}
        for bits, tuples in per_sequence.items():
            _add(tally, bits_to_sequence(bits, n), tuples, tuples if bits >> n & 1 else 0, 0)
        weights = {seq: tuple(cell) for seq, cell in tally.items()}
        checks["omega_size_matches_transfer_count"] = omega_size == sum(counts[T])
        checks["sequence_weight_is_K_plus_1_minus_range"] = len(per_sequence) == count_sequences_within_range(
            K, T
        ) and all(tuples == K + 1 - swing(bits_to_sequence(bits, T)) for bits, tuples in per_sequence.items())
        checks["prefix_weights_match_brute_force"] = weights == from_prefix
    else:
        weights = from_prefix
        omega_size = sum(weight for weight, _ in weights.values())

    # 列ごとの特徴（列だけから）と、基準ごとの区分。重みは整数のまま足す。
    names = _predictor_names(n, ("uv",))
    tables: dict = {name: {} for name in names}
    states: dict = {}  # (u,v) -> [列の数, 重み, 次が表の重み, 列ごとの (重み, 次が表の重み) の種類]
    history_kinds: dict = {}  # (重み, 次が表の重み) -> 列の数
    for seq, (weight, weight_up) in weights.items():
        keys = band_feature_keys(seq)
        keys["none"] = ""
        for name in names:
            _add(tables[name], keys[name], weight, weight_up, 0)
        state = states.setdefault(keys["uv"], [0, 0, 0, set()])
        state[0] += 1
        state[1] += weight
        state[2] += weight_up
        state[3].add((weight, weight_up))
        history_kinds[(weight, weight_up)] = history_kinds.get((weight, weight_up), 0) + 1

    def risk_of(table: dict) -> Fraction:
        return sum((Fraction(cell[1] * (cell[0] - cell[1]), cell[0]) for cell in table.values()), Fraction(0)) / omega_size

    risks = {name: risk_of(tables[name]) for name in names}
    risks["full_history"] = (
        sum((Fraction(w1 * (w - w1), w) * number for (w, w1), number in history_kinds.items()), Fraction(0)) / omega_size
    )
    risk_history = risks["full_history"]
    predictions = {state: Fraction(cell[2], cell[1]) for state, cell in states.items()}
    max_count = (K + 1) * (K + 2) // 2 - 1

    checks["reflection_symmetry"] = risks["none"] == Fraction(1, 4) and all(
        predictions[(u, v)] + predictions[(v, u)] == 1 for (u, v) in states if (v, u) in states
    )
    checks["uv_prediction_equals_history_prediction"] = all(
        Fraction(w1, w) == predictions[state] for state, cell in states.items() for (w, w1) in cell[3]
    )
    checks["uv_closed_form_matches"] = all(
        predictions[(u, v)] == band_uv_closed_form(counts, K, r, u, v) for (u, v) in states
    )
    checks["uv_risk_equals_full_history"] = risks["uv"] == risk_history
    checks["no_predictor_beats_full_history"] = all(risk >= risk_history for risk in risks.values())
    checks["strict_over_count_matches_theorem"] = (risks["uv"] < risks["count"]) == (
        (K >= 2 and n >= 2) or (K == 1 and n % 2 == 0)
    )
    checks["state_count_within_bound"] = len(states) <= max_count
    if K >= T:
        bound = Fraction(T, 2 * (2 * K + 2 - T))
        checks["wide_band_bound"] = all(abs(Fraction(w1, w) - Fraction(1, 2)) <= bound for (w, w1) in history_kinds)

    # U2: 状態ごとの未来の分布（r ≤ 16）。水位 ℓ∈[u,K-v] から始まる歩みを全て並べて作る。
    minimality = {"horizon": "not_computed", "distinct_future_laws": "not_computed"}
    if r <= BAND_FUTURE_LIMIT:
        cumulative = band_future_counts(K, r)
        future = {(u, v): [high - low for high, low in zip(cumulative[K - v + 1], cumulative[u])] for (u, v) in states}
        kinds = set()
        for vector in future.values():
            common = math.gcd(*vector)
            kinds.add(tuple(value // common for value in vector))
        minimality = {"horizon": str(r), "distinct_future_laws": str(len(kinds))}
        if K <= r:
            checks["minimality_when_horizon_ge_K"] = len(kinds) == len(states)
        if method == "omega":
            direct = {state: [0] * (1 << r) for state in states}
            for bits, tuples in per_sequence.items():
                direct[band_features(bits_to_sequence(bits, n))][bits >> n] += tuples
            checks["future_law_matches_brute_force"] = all(
                [value * sum(future[state]) for value in direct[state]]
                == [value * sum(direct[state]) for value in future[state]]
                for state in states
            )

    # 出力。
    state_table = [
        {
            "u": str(u),
            "v": str(v),
            "histories": str(states[(u, v)][0]),
            "p": fraction_json(predictions[(u, v)]),
            "w": fraction_json(Fraction(states[(u, v)][1], omega_size)),
        }
        for (u, v) in sorted(states)
    ]
    predictors = {}
    for name in names:
        predictors[name] = {"brier": fraction_json(risks[name]), "classes": str(len(tables[name]))}
        if name != "uv":
            predictors[name]["table"] = _table_json(tables[name], fraction_json, omega_size)
    predictors["full_history"] = {"brier": fraction_json(risk_history), "classes": str(len(weights))}
    comparisons = []
    for name in _predictor_names(n, ()):
        gap = risks[name] - risks["uv"]
        comparisons.append({"baseline": name, "gap": fraction_json(gap), "strict": gap > 0})
    result = {
        "family": "band",
        "label": case["label"],
        "split": case["split"],
        "K": str(K),
        "T": str(T),
        "n": str(n),
        "method": method,
        "enumeration": {"omega_size": str(omega_size), "histories": str(len(weights))},
        "state": {"count": str(len(states)), "max_count": str(max_count), "table": state_table},
        "predictors": predictors,
        "comparisons": comparisons,
        "minimality": minimality,
        "checks": checks,
    }
    display = {
        "brier": {name: _decimal(risk) for name, risk in risks.items()},
        "log_bits": {
            name: _log_bits((w / omega_size, w1 / w) for w, w1 in tables[name].values()) for name in names
        },
    }
    display["log_bits"]["full_history"] = _log_bits(
        (number * w / omega_size, w1 / w) for (w, w1), number in history_kinds.items()
    )
    return result, display


def bucket_atoms(atoms, feature_keys) -> tuple:
    """原子 (列, 次の一回) を、列だけから作る特徴の区分に入れる。

    feature_keys には列だけを渡す。返すのは (基準 -> 区分 -> [原子の数, 次が表の原子の数], 原子の数)。
    """
    buckets: dict = {}
    total = 0
    for seq, following in atoms:
        total += 1
        for name, key in feature_keys(seq).items():
            cell = buckets.setdefault(name, {}).setdefault(key, [0, 0])
            cell[0] += 1
            cell[1] += following
    return buckets, total


def iid_summary(buckets: dict, atoms: int, n: int) -> tuple:
    """負の対照の、基準ごとの出力と三つの check。"""
    predictors = {}
    for name, table in buckets.items():
        risk = sum((Fraction(cell[1] * (cell[0] - cell[1]), cell[0]) for cell in table.values()), Fraction(0)) / atoms
        predictors[name] = {
            "all_half": all(2 * cell[1] == cell[0] for cell in table.values()),
            "brier": fraction_json(risk),
            "classes": str(len(table)),
        }
    checks = {
        "all_prefixes_kept": atoms == 2 ** (n + 1),
        "every_bucket_exactly_half": all(entry["all_half"] for entry in predictors.values()),
        "every_risk_is_quarter": all(entry["brier"] == {"den": "4", "num": "1"} for entry in predictors.values()),
    }
    return predictors, checks


def iid_result(case: dict) -> tuple:
    """独立な公平コイン（負の対照）の一件。族に入らない列も捨てずに、全ての原子を数える。"""
    n, features = case["n"], case["features"]
    if features == "rotation":
        alpha = case["alpha"]
        buckets, atoms = bucket_atoms(iid_atoms(n), lambda seq: rotation_feature_keys(seq, alpha))
        invalid = sum(cell[0] for key, cell in buckets["BC"].items() if key[1] == ("invalid",)) // 2
    else:
        buckets, atoms = bucket_atoms(iid_atoms(n), band_feature_keys)
        invalid = 0
    predictors, checks = iid_summary(buckets, atoms, n)
    result = {
        "family": "iid_control",
        "label": case["label"],
        "split": case["split"],
        "features": features,
        "n": str(n),
        "atoms": str(atoms),
        "invalid_prefixes": str(invalid),
        "predictors": predictors,
        "checks": checks,
    }
    if features == "rotation":
        result["alpha"] = alpha_json(alpha)
    display = {"brier": {name: "0.2500000000" for name in predictors}, "log_bits": {name: "1.000000" for name in predictors}}
    return result, display


def compute_case(case: dict) -> tuple:
    if case["family"] == "rotation":
        return rotation_result(case)
    if case["family"] == "band":
        return band_result(case)
    return iid_result(case)


# ---------------------------------------------------------------------------
# 9. 封印の後に選ぶ条件（Design Contract 11.4節と、採用案の「設計の変更」）
# ---------------------------------------------------------------------------

_PAST_HOLDOUT_K = (104, 115, 119, 139, 161, 164)
_BAND_EXCLUDED_KN = ((5, 11), (6, 11), (6, 12))
_BAND_EXCLUDED_KTN = (
    (3, 16, 8), (4, 20, 10), (6, 24, 12), (12, 30, 12), (2, 14, 11), (3, 15, 12),
    (4, 16, 12), (8, 16, 12), (9, 15, 11), (1, 13, 11), (1, 14, 12), (16, 14, 11),
    (4, 26, 14), (6, 28, 16), (9, 30, 17), (3, 30, 15), (11, 29, 13), (30, 15, 12),
)  # fmt: skip


def _rotation_case(label: str, alpha: Q, n: int) -> dict:
    return {"family": "rotation", "label": label, "split": "holdout", "alpha": alpha_json(alpha), "n": str(n)}


def _band_cases(triples, method: str) -> list:
    return [
        {
            "family": "band",
            "label": f"band:K={K}:T={T}:n={n}:{method}",
            "split": "holdout",
            "K": str(K),
            "T": str(T),
            "n": str(n),
            "method": method,
        }
        for K, T, n in triples
        if (K, n) not in _BAND_EXCLUDED_KN and (K, T, n) not in _BAND_EXCLUDED_KTN
    ]


def holdout_strata() -> list:
    """層ごとの (名前, 件数, 候補の一覧) を、11.4節の表の順で返す。条件は計算しない。"""
    irrational = [
        (d, c, Q(-math.isqrt(d), 1, c, d))
        for d in range(10, 200)
        if d != 14 and squarefree(d)
        for c in (2, 3, 4, 5)
        if 400 * d >= (c + 20 * math.isqrt(d)) ** 2
    ]

    def irrational_cases(low: int, high: int) -> list:
        return [
            _rotation_case(f"rot-irr:d={d}:c={c}:n={n}", alpha, n)
            for d, c, alpha in irrational
            for n in range(low, high + 1)
        ]

    cyclic = [
        _rotation_case(f"rot-cyc:k={k}", Q(1, 0, 4 * k, 1), 4 * k) for k in range(100, 200) if k not in _PAST_HOLDOUT_K
    ]
    # 採用案の変更: p=1、q が4の倍数、n=q の63件（周期ネックレスの条件そのもの）は、rot-cyc の層が受け持つ。
    even = [
        _rotation_case(f"rot-rat:p={p}:q={q}:n={n}", Q(p, 0, q, 1), n)
        for q in range(50, 301, 2)
        for p in range(1, q // 2)
        if math.gcd(p, q) == 1
        for n in (q // 4, q // 2 - 1, q // 2, q, q + 3)
        if not (p == 1 and q % 4 == 0 and n == q)
    ]
    odd = [
        _rotation_case(f"rot-rat:p={p}:q={q}:n={n}", Q(p, 0, q, 1), n)
        for q in range(51, 300, 2)
        for p in range(1, (q + 1) // 2)
        if math.gcd(p, q) == 1
        for n in (q - 1, q, q + 2)
    ]
    k1 = [(1, T, n) for n in range(11, 20) for T in range(n + 1, n + 7)]
    control_rotation = [
        {
            "family": "iid_control",
            "label": f"iid-rot:d={d}:c={c}:n={n}",
            "split": "holdout",
            "features": "rotation",
            "alpha": alpha_json(alpha),
            "n": str(n),
        }
        for d, c, alpha in irrational
        for n in range(6, 13)
    ]
    control_band = [
        {"family": "iid_control", "label": f"iid-band:n={n}", "split": "holdout", "features": "band", "n": str(n)}
        for n in (6, 7, 10, 13)
    ]
    return [
        ("rot-irr-small", 2, irrational_cases(16, 63)),
        ("rot-irr-medium", 2, irrational_cases(65, 159)),
        ("rot-irr-large", 2, irrational_cases(161, 399)),
        ("rot-cyc", 3, cyclic),
        ("rot-rat-even", 3, even),
        ("rot-rat-odd", 2, odd),
        ("band-omega", 2, _band_cases(((K, T, n) for K in range(2, 10) for n in range(11, 14) for T in range(n + 1, 17)), "omega")),
        ("band-prefix", 3, _band_cases(((K, T, n) for K in range(2, 11) for n in range(11, 20) for T in range(n + K, n + K + 7)), "prefix")),
        ("band-K1-odd", 1, _band_cases((triple for triple in k1 if triple[2] % 2 == 1), "omega")),
        ("band-K1-even", 1, _band_cases((triple for triple in k1 if triple[2] % 2 == 0), "omega")),
        ("band-wide", 2, _band_cases(((K, T, n) for T in range(12, 17) for K in range(T, 3 * T + 1) for n in range(11, T)), "prefix")),
        ("iid-rot", 1, control_rotation),
        ("iid-band", 1, control_band),
    ]  # fmt: skip


def select_holdout(seed_hex: str) -> dict:
    """層ごとに、sha256(seed_hex + ":" + ラベル) の十六進が小さい順に、決めた件数をとる。"""
    if not re.fullmatch(r"[0-9a-f]{64}", seed_hex):
        raise InvalidInput("seed must be 64 lowercase hexadecimal digits")
    cases = []
    for _, number, candidates in holdout_strata():
        ranked = sorted(
            candidates,
            key=lambda case: (hashlib.sha256(f"{seed_hex}:{case['label']}".encode("ascii")).hexdigest(), case["label"]),
        )
        cases.extend(ranked[:number])
    return {"cases": cases, "schemaVersion": "1"}


# ---------------------------------------------------------------------------
# 10. 正規のJSONとコマンド
# ---------------------------------------------------------------------------


def canonical(value) -> str:
    """正規のJSON（12.4節）: キーは符号位置の昇順、区切りは , と : だけ、ASCIIだけ。改行は付けない。"""
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def digest(value) -> str:
    return hashlib.sha256(canonical(value).encode("ascii")).hexdigest()


def has_false_check(results: list) -> bool:
    return any(value is False for result in results for value in result["checks"].values())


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
    for result in results:
        key = f"{result['split']}/{result['family']}"
        tally[key] = tally.get(key, 0) + 1
    return {
        "title": "偏差帯形ナッツ定理の厳密な検証（実装A）",
        "theorem": "research/band-nuts-theorem.md",
        "configuration": {
            "implementation": "experiments/band_nuts_theorem.py（Python 3 の標準ライブラリだけ）",
            "request_sha256": hashlib.sha256(request).hexdigest(),
            "cases": str(len(results)),
            "cases_by_split_and_family": {key: str(value) for key, value in sorted(tally.items())},
            "markov_orders": [str(k) for k in MARKOV_ORDERS],
            "selection_moduli": [str(s) for s in SELECTION_MODULI],
            "good_denominator_limit": str(GOOD_DENOMINATOR_LIMIT),
            "state_table_inline_limit_n": str(STATE_TABLE_INLINE_LIMIT),
            "horizon_search": "h = 2, 4, 8, ..., 65536。無理数の回転数では n <= 160 のときだけ探す",
            "future_law_brute_force": "回転は n <= 21 かつ horizon <= 1024、帯は r <= 16",
            "random_seed": "乱数は使わない（全列挙）",
        },
        "reproduce": "同じ入力（request_sha256 のファイル）に対して write-artifact を実行すると、同じ results と results_sha256 になる。"
        "check-artifact は、計算し直して results と results_sha256 を照合する。コマンドは research/band-nuts-theorem.md の8.3節にある。"
        "meta の display の log_bits は浮動小数点なので、環境によって末尾の桁が変わり得る。",
        "method": [
            "方法E（定義からの全列挙）と方法F（閉じた式）を、同じ条件で厳密に照合する。出力するriskと表は方法Eの値である。",
            "回転コイン族: Φ の区切り frac(-tα)、frac(1/2-tα) を厳密に並べ、最初の区間は中点で定義から列を作り、"
            "以後は区切りを昇順に進んで、その点に乗るコインを反転させる。反転の前の値と、一周して最初の列に戻ることを毎回確かめる。",
            "帯つき一様コイン族: omega は、組 (a, s) を、水位が帯を出た枝を捨てる深さ優先で全て並べる。"
            "prefix は、長さ n の列を全て並べ、続き方の数を N_r で数える。",
            "負の対照: 長さ n の全ての列と次の一回の、2^(n+1) 個の同じ重みの原子を数える。族に入らない列も捨てない。",
            "数は、整数、分数、(p + q√d)/c の整数の三つ組だけで持つ。浮動小数点は、この meta の display（表示用）にだけ使う。",
            "特徴の関数は、観測した列（と既知の α）だけを引数にとる。x_n、Φ、a を渡す引数は無い。",
        ],
        "not_shown": [
            "V と C の両方が必要な形の、非周期の族での版。",
            "無理数の回転数で、Necklace Splitting の定理の公平な分割から C を導くこと。",
            "回転コイン族で、状態の数を到達可能な列の数より減らす圧縮。",
            "帯つき一様コイン族での選択収束と、統合形の六項目。r < K での最小性。",
            "未来の区間のrisk、六値のサイコロ、現実の列、仮想収束点の一般形、生成の法則が未知の場合。",
            "無理数の回転数での選択収束の極限（引用した定理に依る。計算で確かめるのは R1b の有限の不等式だけである）。",
            "列の全体を使う予測を上回ること、独立なコインの次の一回を1/2より良く当てること、固有性と新規性。",
        ],
        "next_verification": [
            "実装B（experiments/band_nuts_theorem.mjs）の同じ入力に対する results_sha256 との照合（Commanderが行う）。",
            "実装、test、この artifact、定理の文書を封印した後に、封印から決まる種で選ぶ25件での再現"
            "（results/band_nuts_theorem_holdout_preregistration.json、results/band_nuts_theorem_holdout_result.json）。",
            "Reviewer 二名による評価。",
        ],
        "display": {
            "note": "表示用の小数。厳密な値は results にある。brier と ablation_brier は厳密な値を小数10桁に四捨五入した文字列、"
            "log_bits は浮動小数点で計算した log risk（bits）で、証拠にも照合にも使わない。",
            "cases": displays,
        },
    }


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        raise InvalidInput(message)


def main(argv=None) -> int:
    parser = _Parser(prog="band_nuts_theorem.py", description="偏差帯形ナッツ定理の厳密な検証（実装A）")
    commands = parser.add_subparsers(dest="command", required=True, parser_class=_Parser)
    run = commands.add_parser("run")
    run.add_argument("--request", required=True)
    select = commands.add_parser("select-holdout")
    select.add_argument("--seed", required=True)
    write = commands.add_parser("write-artifact")
    write.add_argument("--request", required=True)
    write.add_argument("--output", required=True)
    check = commands.add_parser("check-artifact")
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
            except ValueError:
                raise InvalidInput(f"{args.path} is not JSON") from None
            if not isinstance(stored, dict):
                raise InvalidInput(f"{args.path} is not an artifact")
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
            with open(args.output, "w", encoding="ascii", newline="\n") as handle:
                handle.write(canonical(artifact) + "\n")
        except OSError as error:
            sys.stderr.write(f"invalid input: cannot write {args.output}: {error.strerror}\n")
            return 2
        summary = {"cases": str(len(document["results"])), "false_checks": failed, "results_sha256": document["results_sha256"]}
        sys.stdout.write(canonical(summary) + "\n")
    else:
        matches = {
            "results_sha256_matches": stored.get("results_sha256") == document["results_sha256"],
            "results_match": stored.get("results") == document["results"],
            "stored_digest_is_consistent": "results" in stored and digest(stored["results"]) == stored.get("results_sha256"),
        }
        summary = dict(matches, false_checks=failed, results_sha256=document["results_sha256"])
        sys.stdout.write(canonical(summary) + "\n")
        failed = failed or not all(matches.values())
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
