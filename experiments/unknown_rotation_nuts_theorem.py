#!/usr/bin/env python3
"""未知回転形ナッツ定理の厳密な検証（実装A）。

回転数が未知の回転コイン族 M_{a,b}: α~Unif(a,b)、Φ~Unif[0,1) は独立で、どちらも未知。
x_t = 1{frac(Φ+tα) >= 1/2}。観測者が知っているのは、有理数 a、b（0 <= a < b <= 1/2）と n だけである。

    run             --request <path>                 正規のJSONを標準出力へ書く
    write-artifact  --request <path> --path <path>   run の出力に meta を足して、ファイルへ書く
    check-artifact  --request <path> --path <path>   計算し直して、ファイルと照合する
    select-holdout  --seed <64桁の十六進>             封印の後の条件を選ぶ

決まりは、tasks/unknown-rotation-nuts-theorem-20261125/ の design-contract.md と adopted-proposal.md に従う。
証拠になる数は、整数と fractions.Fraction だけで持つ。浮動小数点は、meta の表示用の小数にだけ使う。
標準ライブラリだけを使い、この一つのファイルで閉じる（python3 -I で呼ばれる）。

終了コード: 0（全ての check が true か "not_applicable"）、1（false の check がある）、2（入力が不正）。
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
from itertools import combinations

if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)  # 大きさの上限を設けない（I5）

MARKOV_ORDERS = (1, 2, 3, 5, 8)
SELECTION_MODULI = (1, 2, 3, 4)
TABLE_INLINE_LIMIT = 8  # 状態の表を出力に入れる n の上限
HORIZON_N_LIMIT = 12  # 状態を分ける未来の長さを探す n の上限
HORIZON_LIMIT = 96  # 探す h の上限（見立て。証明ではない）
UNIFORM_POSITIONS = 12  # 全域の族で、二枚と三枚を調べる位置の上限
NA = "not_applicable"
ZERO, ONE, HALF, QUARTER = Fraction(0), Fraction(1), Fraction(1, 2), Fraction(1, 4)
FLIP_ALL = str.maketrans("01", "10")

UNKNOWN_CHECKS = (
    "total_probability_is_one",
    "one_convex_piece_per_history",
    "complement_symmetry",
    "state_count_matches",
    "state_count_polynomial_bound",
    "history_probability_matches",
    "flip_formula_matches",
    "bc_bijective",
    "pair_law_closed_form",
    "lag_independence_matches_theorem",
    "full_family_pairs_and_triples_uniform",
    "full_family_four_not_independent",
    "face_risk_closed_form",
    "markov_risk_matches_shorter_history",
    "full_family_baseline_values",
    "full_history_risk_nonincreasing",
    "full_history_risk_positive",
    "strict_over_face_matches_theorem",
    "state_risk_equals_full_history",
    "no_predictor_beats_full_history",
    "selection_second_moment_matches",
    "future_laws_separate_states",
    "point_limit_law_bound",
)
IID_CHECKS = (
    "all_prefixes_kept",
    "every_bucket_exactly_half",
    "every_risk_is_quarter",
    "invalid_count_matches_formula",
    "valid_iff_balanced",
)


# ---------------------------------------------------------------------------
# 1. 正規のJSON
# ---------------------------------------------------------------------------


def plain(value):
    """整数を十進の文字列に、分数を {"den","num"} に直す。それ以外の数（浮動小数点など）を受け取ったら止まる。"""
    if isinstance(value, (bool, str)):
        return value
    if isinstance(value, int):
        return str(value)
    if isinstance(value, Fraction):
        return {"den": str(value.denominator), "num": str(value.numerator)}
    if isinstance(value, (list, tuple)):
        return [plain(item) for item in value]
    if isinstance(value, dict):
        if not all(isinstance(key, str) for key in value):
            raise TypeError("正規のJSONのキーは文字列だけ")
        return {key: plain(item) for key, item in value.items()}
    raise TypeError(f"正規のJSONに書けない値: {type(value).__name__}（整数と分数のほかの数は使わない）")


def canonical(value) -> str:
    """正規のJSON（N1）: キーは符号位置の昇順、区切りは , と : だけ、ASCIIだけ。改行は付けない。"""
    return json.dumps(plain(value), sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def digest(value) -> str:
    return hashlib.sha256(canonical(value).encode("ascii")).hexdigest()


# ---------------------------------------------------------------------------
# 2. 入力
# ---------------------------------------------------------------------------


class InvalidInput(Exception):
    """終了コード2にする入力の不正。"""


_INTEGER = re.compile(r"0|-?[1-9][0-9]*")
_SPLITS = ("exploration", "validation", "holdout")
_FAMILIES = ("unknown_rotation", "iid_control")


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


def parse_request(text: str) -> list:
    """入力の全体を検査して、条件の一覧を返す（I1〜I5）。一件でも不正なら InvalidInput。"""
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
        _exact_keys(raw, ("family", "label", "split", "a", "b", "n"), name)
        family, label, split = raw["family"], raw["label"], raw["split"]
        if not isinstance(family, str) or family not in _FAMILIES:
            raise InvalidInput(f"{name}.family is unknown")
        if not isinstance(split, str) or split not in _SPLITS:
            raise InvalidInput(f"{name}.split is unknown")
        if not isinstance(label, str) or not label or any(not 0x20 <= ord(ch) <= 0x7E for ch in label):
            raise InvalidInput(f"{name}.label must be a non-empty printable ASCII string")
        if label in seen:
            raise InvalidInput(f"{name}.label is duplicated")
        seen.add(label)
        a, b, n = _fraction(raw["a"], f"{name}.a"), _fraction(raw["b"], f"{name}.b"), _integer(raw["n"], f"{name}.n")
        if not ZERO <= a < b <= HALF:
            raise InvalidInput(f"{name} must satisfy 0 <= a < b <= 1/2")
        if n < 1:
            raise InvalidInput(f"{name}.n must be at least 1")
        cases.append({"family": family, "label": label, "split": split, "a": a, "b": b, "n": n})
    return cases


# ---------------------------------------------------------------------------
# 3. 方法E: 定義からの全列挙（(α, Φ) の長方形を、直線で分ける）
# ---------------------------------------------------------------------------


def _area2(poly) -> Fraction:
    """多角形の面積の2倍（頂点は反時計回り）。"""
    total = ZERO
    x0, y0 = poly[-1]
    for x1, y1 in poly:
        total += x0 * y1 - x1 * y0
        x0, y0 = x1, y1
    return total


def _cut(poly, values, m: int):
    """凸な多角形を、直線 g = m で二つに分ける。values は頂点での g の値。返すのは (g<=m の側, その値, g>=m の側, その値)。"""
    level = Fraction(m)
    below, below_values, above, above_values = [], [], [], []
    count = len(poly)
    for i in range(count):
        j = i + 1 if i + 1 < count else 0
        point, s, r = poly[i], values[i] - level, values[j] - level
        if s <= 0:
            below.append(point)
            below_values.append(values[i])
        if s >= 0:
            above.append(point)
            above_values.append(values[i])
        if (s < 0 < r) or (r < 0 < s):
            k, other = s / (s - r), poly[j]
            crossing = (point[0] + k * (other[0] - point[0]), point[1] + k * (other[1] - point[1]))
            below.append(crossing)
            below_values.append(level)
            above.append(crossing)
            above_values.append(level)
    return below, below_values, above, above_values


def coin_at(poly, t: int) -> str:
    """部分の内点（頂点の平均）で、定義 x_t = 1{frac(Φ+tα) >= 1/2} をそのまま評価する。"""
    count = len(poly)
    alpha = sum((x for x, _ in poly), ZERO) / count
    phi = sum((y for _, y in poly), ZERO) / count
    position = phi + t * alpha
    return "1" if position - math.floor(position) >= HALF else "0"


def extend(pieces: list, t: int) -> list:
    """部分の一覧 [(列, 多角形)] に、時刻 t のコインを足す。

    部分を、その内側を通る直線 2(Φ+tα) = m（m は整数）だけで分け、分けた部分ごとに、内点でコインを決める。
    面積が0の部分は捨てる。
    """
    out = []
    for history, poly in pieces:
        values = [2 * (phi + t * alpha) for alpha, phi in poly]
        high = max(values)
        m = math.floor(min(values)) + 1
        while m < high:
            below, _, poly, values = _cut(poly, values, m)
            if _area2(below) > 0:
                out.append((history + coin_at(below, t), below))
            m += 1
        if _area2(poly) > 0:
            out.append((history + coin_at(poly, t), poly))
    return out


def enumerate_pieces(a: Fraction, b: Fraction, length: int) -> list:
    """長方形 [a,b]×[0,1] を、時刻 0..length-1 のコインで分けた部分の一覧。"""
    pieces = [("", [(a, ZERO), (b, ZERO), (b, ONE), (a, ONE)])]
    for t in range(length):
        pieces = extend(pieces, t)
    return pieces


def law_of(pieces: list, width: Fraction) -> dict:
    """列 → 確率（その列になる部分の面積の和を、b-a で割った値）。"""
    law = {}
    for history, poly in pieces:
        law[history] = law.get(history, ZERO) + _area2(poly) / (2 * width)
    return law


def marginal_laws(law: dict, length: int) -> list:
    """長さ length の列の法則から、長さ 0..length の先頭の法則を作る。"""
    laws = [None] * (length + 1)
    laws[length] = dict(law)
    for k in range(length - 1, -1, -1):
        shorter = {}
        for history, weight in laws[k + 1].items():
            shorter[history[:-1]] = shorter.get(history[:-1], ZERO) + weight
        laws[k] = shorter
    return laws


def history_risk(shorter: dict, longer: dict) -> Fraction:
    """R_H(k) = Σ P(h1)P(h0)/P(h)（和は長さ k の列 h）。"""
    total = ZERO
    for history, weight in shorter.items():
        up = longer.get(history + "1", ZERO)
        total += up * (weight - up) / weight
    return total


def separation_horizon(pieces: list, limit: int = HORIZON_LIMIT):
    """状態（長さ n の列）を分ける未来の長さ。

    全ての状態の組で、続く h 枚のコイン (x_n..x_{n+h-1}) の条件付き分布が違う最小の h（1 <= h <= limit）を返す。
    範囲に無ければ None。h を一つずつ伸ばし、ほかの全部の状態と分布が違うと分かった状態は、それ以上伸ばさない
    （長さ h で違う分布は、h+1 でも違う）。
    """
    n = len(pieces[0][0])
    parts, base = {}, {}
    for history, poly in pieces:
        parts.setdefault(history, []).append(("", poly))
        base[history] = base.get(history, ZERO) + _area2(poly)
    groups = [sorted(parts)] if len(parts) > 1 else []
    for h in range(1, limit + 1):
        tied = []
        for group in groups:
            by_law = {}
            for state in group:
                parts[state] = extend(parts[state], n + h - 1)
                law = {}
                for future, poly in parts[state]:
                    law[future] = law.get(future, ZERO) + _area2(poly)
                key = tuple(sorted((future, area / base[state]) for future, area in law.items()))
                by_law.setdefault(key, []).append(state)
            tied.extend(members for members in by_law.values() if len(members) > 1)
        if not tied:
            return h
        groups = tied
    return None


# ---------------------------------------------------------------------------
# 4. 特徴（使うのは、観測した列と、既知の a、b だけ）
# ---------------------------------------------------------------------------


def flip_counts(seq: str) -> list:
    """F_0..F_{n-1}。F_j は、先頭から j 個の切れ目までに起きた反転の数。"""
    counts = [0]
    for t in range(1, len(seq)):
        counts.append(counts[-1] + (seq[t] != seq[t - 1]))
    return counts


def cut_parts(seq: str, a: Fraction, b: Fraction) -> tuple:
    """傾きの範囲の端 (β_lo, β_hi) と、底と天井の支えの切れ目（S1、S2）。β_lo >= β_hi なら支えは空。"""
    counts = flip_counts(seq)
    n = len(counts)
    lo, hi = 2 * a, 2 * b
    # 切れ目 j から見た、二点ごとの傾き (F_i-F_j)/(i-j) の最大と最小（後ろの i と、前の i に分ける）
    # ponytail: 列ごとに O(n^2) 個の分数を比べる（n=34 の全域の族で数十秒）。n がずっと大きい条件が要るなら、凸包で O(n) にする
    after_max, after_min, before_max, before_min = [None] * n, [None] * n, [None] * n, [None] * n
    for i in range(n):
        for j in range(i + 1, n):
            rise, gap = counts[j] - counts[i], j - i
            slope = Fraction(rise, gap)
            lo = max(lo, Fraction(rise - 1, gap))
            hi = min(hi, Fraction(rise + 1, gap))
            if after_max[i] is None or slope > after_max[i]:
                after_max[i] = slope
            if after_min[i] is None or slope < after_min[i]:
                after_min[i] = slope
            if before_max[j] is None or slope > before_max[j]:
                before_max[j] = slope
            if before_min[j] is None or slope < before_min[j]:
                before_min[j] = slope
    floor, ceiling = [], []
    if lo < hi:
        for j in range(n):
            # 底: F_j - jβ が最大になる β の範囲は [after_max, before_min]。天井: [before_max, after_min]。
            for support, left, right in ((floor, after_max[j], before_min[j]), (ceiling, before_max[j], after_min[j])):
                start = lo if left is None or left < lo else left
                stop = hi if right is None or right > hi else right
                if start < stop:  # 一点で触れるだけの切れ目は入れない
                    support.append((j, counts[j]))
    return lo, hi, tuple(floor), tuple(ceiling)


def cut_feature(seq: str, a: Fraction, b: Fraction) -> tuple:
    """切れ目の特徴 C_n。族に入らない列（傾きの範囲が空）は、invalid という一つの値。"""
    lo, hi, floor, ceiling = cut_parts(seq, a, b)
    return ("valid", lo, hi, floor, ceiling) if lo < hi else ("invalid",)


def baseline_keys(seq: str) -> dict:
    """基準ごとの区分の鍵（P2、P3）。並びは comparisons の並び。"""
    n, last = len(seq), seq[-1]
    ones = seq.count("1")
    run = n - len(seq.rstrip(last))
    keys = {
        "none": "",
        "face": f"B={last}",
        "count": f"c={ones}",
        "count_face": f"c={ones}|B={last}",
        "run": f"B={last}|r={run}",
    }
    for k in MARKOV_ORDERS:
        if k <= n:
            keys[f"markov_{k}"] = seq[-k:]
    keys["BV"] = f"B={last}|c20={seq[0::2].count('1')}|c21={seq[1::2].count('1')}"
    return keys


def feature_keys(seq: str, a: Fraction, b: Fraction) -> dict:
    """基準と特徴の区分の鍵。BC は (B, C)、BVC は (B, V, C)、full_history は列そのもの。"""
    keys = baseline_keys(seq)
    cut = cut_feature(seq, a, b)
    keys["BC"] = (seq[-1], cut)
    keys["BVC"] = (keys["BV"], cut)
    keys["full_history"] = seq
    return keys


# ---------------------------------------------------------------------------
# 5. 方法F: 閉じた式と、多角形を使わない別の計算
# ---------------------------------------------------------------------------


def state_count_formula(a: Fraction, b: Fraction, n: int) -> int:
    """F1: N_{a,b}(n) = 2(n + Σ_{q=2}^{n-1} (n-q) φ_{a,b}(q))。"""
    total = n
    for q in range(2, n):
        first, last = math.floor(2 * a * q) + 1, math.ceil(2 * b * q) - 1  # 2a < p/q < 2b
        total += (n - q) * sum(1 for p in range(first, last + 1) if math.gcd(p, q) == 1)
    return 2 * total


def _triangle_integral(z: Fraction) -> Fraction:
    """∫_0^z g。g(z) は、z から最も近い偶数までの距離（周期2の三角波）。"""
    periods = math.floor(z / 2)
    r = z - 2 * periods
    return periods + (r * r / 2 if r <= 1 else 2 * r - r * r / 2 - 1)


def lag_formula(a: Fraction, b: Fraction, ell: int) -> Fraction:
    """F3: κ_ℓ = P(x_{t+ℓ} != x_t) = (1/(2(b-a)ℓ)) ∫_{2aℓ}^{2bℓ} g。"""
    return (_triangle_integral(2 * b * ell) - _triangle_integral(2 * a * ell)) / (2 * (b - a) * ell)


def farey(order: int):
    """位数 order の Farey 列（0/1 から 1/1 まで）を、隣の項の漸化式で作る。"""
    p0, q0, p1, q1 = 0, 1, 1, order
    yield Fraction(p0, q0)
    while p1 <= order:
        k = (order + q0) // q1
        p0, q0, p1, q1 = p1, q1, k * p1 - p0, k * q1 - q0
        yield Fraction(p0, q0)


def breakpoints_for(a: Fraction, b: Fraction, n: int) -> list:
    """Farey の分点: 分母が n 以下の分数のうち [2a, 2b] に入るものと、2a、2b を、昇順に並べたもの。"""
    lo, hi = 2 * a, 2 * b
    points = {lo, hi}
    points.update(point for point in farey(n) if lo <= point <= hi)
    return sorted(points)


def band_shape(counts: list, beta: Fraction) -> tuple:
    """傾き β での (w_+, clip(β-v, 0, w_+))。u、v は、反転の偏差 δ_j = jβ - F_j から作る。"""
    deltas = [j * beta - count for j, count in enumerate(counts)]
    u, v = deltas[-1] - min(deltas), max(deltas) - deltas[-1]
    w = max(ONE - u - v, ZERO)
    return w, min(max(beta - v, ZERO), w)


def trapezoid_integrals(seq: str, points: list, lo: Fraction = None, hi: Fraction = None) -> tuple:
    """F2: (∫w_+ dβ, ∫clip(β-v,0,w_+) dβ) を、分点の上の台形則で求める。

    lo と hi（列の傾きの範囲の端）を渡すと、その外の分点を飛ばす（外では被積分関数が0）。
    """
    counts = flip_counts(seq)
    if lo is not None:
        points = points[bisect_left(points, lo) : bisect_right(points, hi)]
    area = flip_area = ZERO
    previous = None
    for beta in points:
        w, clip = band_shape(counts, beta)
        if previous is not None:
            half_step = (beta - previous[0]) / 2
            area += (previous[1] + w) * half_step
            flip_area += (previous[2] + clip) * half_step
        previous = (beta, w, clip)
    return area, flip_area


# ---------------------------------------------------------------------------
# 6. 未知回転の一件
# ---------------------------------------------------------------------------


def _decimal(value: Fraction, digits: int = 10) -> str:
    """表示用の小数（四捨五入）。証拠にも照合にも使わない。"""
    scaled = str(math.floor(abs(value) * 10**digits + HALF)).rjust(digits + 1, "0")
    return ("-" if value < 0 else "") + scaled[:-digits] + "." + scaled[-digits:]


def _log_bits(cells) -> str:
    """表示用の log risk（bits）。cells は (重み, 次が表の確率) の組。浮動小数点で計算する。"""
    total = 0.0
    for weight, p in cells:
        if 0 < p < 1:
            q = float(p)
            total += float(weight) * -(q * math.log2(q) + (1 - q) * math.log2(1 - q))
    return f"{total:.6f}"


def unknown_result(case: dict, horizon_limit: int = HORIZON_LIMIT, closed_form_ab=None, breakpoints=None) -> tuple:
    """未知回転の一件を計算して、(出力の一件, 表示用の小数) を返す。

    closed_form_ab と breakpoints は、testが方法Fの側だけを取り替えるための引数である
    （check が形だけでないことを確かめる）。コマンドからは渡さない。
    """
    a, b, n = case["a"], case["b"], case["n"]
    fa, fb = closed_form_ab if closed_form_ab is not None else (a, b)
    full = a == 0 and b == HALF
    formula_full = fa == 0 and fb == HALF
    width = b - a

    # 方法E。長さ n と n+1 の列の法則。
    pieces = enumerate_pieces(a, b, n)
    law = law_of(pieces, width)
    law_next = law_of(extend(pieces, n), width)
    prefix = marginal_laws(law_next, n + 1)
    risk = [history_risk(prefix[k], prefix[k + 1]) for k in range(n + 1)]

    # 状態の表と、基準ごとの区分。
    rows, tables, all_valid = [], {}, True
    for history in sorted(law):
        weight, up = law[history], law_next.get(history + "1", ZERO)
        keys = feature_keys(history, a, b)
        cut = keys["BC"][1]
        if cut[0] == "valid":
            _, lo, hi, floor, ceiling = cut
        else:  # 起きないはず。行は省かない
            all_valid = False
            lo, hi = cut_parts(history, a, b)[:2]
            floor = ceiling = ()
        rows.append(
            {"B": int(history[-1]), "beta_hi": hi, "beta_lo": lo, "ceiling": ceiling, "floor": floor,
             "history": history, "p": up / weight, "w": weight}
        )
        for name, key in keys.items():
            cell = tables.setdefault(name, {}).setdefault(key, [ZERO, ZERO])
            cell[0] += weight
            cell[1] += up
    predictors, display = {}, {"brier": {}, "log_bits": {}}
    for name, table in tables.items():
        entry = {"brier": sum((up * (weight - up) / weight for weight, up in table.values()), ZERO), "classes": len(table)}
        if name not in ("BC", "BVC", "full_history"):
            entry["table"] = [{"key": key, "p": up / weight, "w": weight} for key, (weight, up) in sorted(table.items())]
        predictors[name] = entry
        display["brier"][name] = _decimal(entry["brier"])
        display["log_bits"][name] = _log_bits((weight, up / weight) for weight, up in table.values())
    reference = predictors["BC"]["brier"]
    comparisons = [
        {"baseline": name, "gap": predictors[name]["brier"] - reference, "strict": predictors[name]["brier"] > reference}
        for name in baseline_keys("0" * n)
    ]
    display["risk_by_length"] = [_decimal(value) for value in risk]
    display["ablation_brier"] = {
        "B_minus_BV": _decimal(predictors["face"]["brier"] - predictors["BV"]["brier"]),
        "B_minus_BC": _decimal(predictors["face"]["brier"] - reference),
        "BV_minus_BVC": _decimal(predictors["BV"]["brier"] - predictors["BVC"]["brier"]),
        "BC_minus_BVC": _decimal(reference - predictors["BVC"]["brier"]),
    }

    # 方法F。
    lag = [lag_formula(fa, fb, ell) for ell in range(1, n + 1)]
    closed = {"face": (fa + fb) * (1 - fa - fb), "lag": lag, "state_count": state_count_formula(fa, fb, n)}
    points = breakpoints if breakpoints is not None else breakpoints_for(fa, fb, n)
    probability_ok = flip_ok = point_ok = True
    point_total = ZERO
    for row in rows:
        history = row["history"]
        lo, hi = (row["beta_lo"], row["beta_hi"]) if (fa, fb) == (a, b) else cut_parts(history, fa, fb)[:2]
        area, flip_area = trapezoid_integrals(history, points, lo, hi)
        probability_ok = probability_ok and row["w"] == area / (4 * (fb - fa))
        flip = row["p"] if history[-1] == "0" else 1 - row["p"]
        flip_ok = flip_ok and area != 0 and flip == flip_area / area
        point = band_shape(flip_counts(history), fa + fb)[0] / 2  # 回転数が区間の中点の族での、列の確率
        point_total += point
        point_ok = point_ok and abs(row["w"] - point) <= (n - 1) * (fb - fa) / 2

    # 選択収束の二次のモーメント。
    selection, selection_ok = [], True
    for s in SELECTION_MODULI:
        for c in range(min(s, n)):
            count = len(range(c, n, s))
            mean = second = ZERO
            for history, weight in law.items():
                ones = history[c::s].count("1")
                mean += weight * ones
                second += weight * (ones - Fraction(count, 2)) ** 2
            formula = (count + 2 * sum(((count - d) * (1 - 2 * lag[s * d - 1]) for d in range(1, count)), ZERO)) / 4
            selection.append({"M": count, "c": c, "s": s, "second_moment": second})
            selection_ok = selection_ok and mean == Fraction(count, 2) and second == formula
            selection_ok = selection_ok and (not formula_full or second == Fraction(count, 4))

    # 状態を分ける未来の長さ。
    if n > HORIZON_N_LIMIT:
        horizon = "not_computed"
    else:
        found = separation_horizon(pieces, horizon_limit)
        horizon = "not_found" if found is None else found

    # checks。
    pieces_per_history = {}
    for history, _ in pieces:
        pieces_per_history[history] = pieces_per_history.get(history, 0) + 1
    flip_law = [sum((weight for history, weight in law_next.items() if history[0] != history[ell]), ZERO) for ell in range(1, n + 1)]
    brier = {name: entry["brier"] for name, entry in predictors.items()}
    checks = {
        "total_probability_is_one": sum(law.values(), ZERO) == 1,
        "one_convex_piece_per_history": all(count == 1 for count in pieces_per_history.values()),
        "complement_symmetry": all(law.get(history.translate(FLIP_ALL)) == weight for history, weight in law.items()),
        "state_count_matches": len(law) == closed["state_count"],
        "state_count_polynomial_bound": all(state_count_formula(fa, fb, m) <= m**3 for m in range(2, n + 2)),
        "history_probability_matches": probability_ok,
        "flip_formula_matches": flip_ok,
        "bc_bijective": all_valid and len(tables["BC"]) == len(law),
        "pair_law_closed_form": all(
            flip_law[i] == lag[i] and abs(1 - 2 * flip_law[i]) <= 1 / (4 * (fb - fa) * (i + 1)) for i in range(n)
        ),
        "lag_independence_matches_theorem": ((flip_law[0] == HALF) == (fa + fb == HALF))
        and (n < 2 or ((flip_law[0] == HALF and flip_law[1] == HALF) == formula_full)),
        "full_family_pairs_and_triples_uniform": NA,
        "full_family_four_not_independent": NA,
        "face_risk_closed_form": brier["face"] == closed["face"],
        "markov_risk_matches_shorter_history": all(brier[f"markov_{k}"] == risk[k] for k in MARKOV_ORDERS if k <= n),
        "full_family_baseline_values": NA,
        "full_history_risk_nonincreasing": all(risk[k + 1] <= risk[k] for k in range(n)),
        "full_history_risk_positive": all(value > 0 for value in risk),
        "strict_over_face_matches_theorem": (brier["full_history"] < brier["face"]) == (n >= 3 or (n == 2 and not formula_full)),
        "state_risk_equals_full_history": brier["BC"] == brier["BVC"] == brier["full_history"] == risk[n],
        "no_predictor_beats_full_history": all(value >= brier["full_history"] for value in brier.values()),
        "selection_second_moment_matches": selection_ok,
        "future_laws_separate_states": NA if horizon == "not_computed" else horizon != "not_found",
        "point_limit_law_bound": point_ok and point_total == 1,
    }
    if full:
        uniform = True
        short = prefix[min(n, UNIFORM_POSITIONS) + 1]  # x_0..x_K の法則
        for size in (2, 3):
            for positions in combinations(range(min(n, UNIFORM_POSITIONS) + 1), size):
                marginal = {}
                for history, weight in short.items():
                    pattern = "".join(history[t] for t in positions)
                    marginal[pattern] = marginal.get(pattern, ZERO) + weight
                uniform = uniform and len(marginal) == 2**size and all(value == Fraction(1, 2**size) for value in marginal.values())
        checks["full_family_pairs_and_triples_uniform"] = uniform
        checks["full_family_baseline_values"] = (
            brier["face"] == QUARTER and (n < 2 or brier["markov_2"] == QUARTER) and (n < 3 or brier["markov_3"] == Fraction(2, 9))
        )
        if n >= 3:
            alternating = all(prefix[k + 1].get(("01" * (k + 1))[: k + 1], ZERO) == Fraction(1, 4 * k) for k in range(1, n + 1))
            parity = sum((weight if history.count("1") % 2 == 0 else -weight for history, weight in prefix[4].items()), ZERO)
            checks["full_family_four_not_independent"] = alternating and parity == Fraction(1, 3)
    assert tuple(checks) == UNKNOWN_CHECKS

    result = {
        "family": case["family"], "label": case["label"], "split": case["split"], "a": a, "b": b, "n": n,
        "derived": {"full_family": full, "mean_beta": a + b},
        "enumeration": {"histories": len(law), "pieces": len(pieces), "total_probability": sum(law.values(), ZERO)},
        "state": {
            "count": len(tables["BC"]), "expected_count": closed["state_count"],
            "table": rows if n <= TABLE_INLINE_LIMIT else [], "table_inline": n <= TABLE_INLINE_LIMIT,
            "table_sha256": digest(rows),
        },
        "risk_by_length": risk,
        "predictors": predictors,
        "closed_forms": closed,
        "comparisons": comparisons,
        "selection": selection,
        "minimality": {"horizon": horizon},
        "checks": checks,
    }
    display["histories"] = str(len(law))
    display["horizon"] = str(horizon)
    return result, display


# ---------------------------------------------------------------------------
# 7. 負の対照（独立な公平コイン）
# ---------------------------------------------------------------------------


def iid_atoms(n: int):
    """長さ n の全ての列と、次の一回。2^(n+1) 個の同じ重みの原子。列は整数のビットで持ち、文字列にして渡す。"""
    for bits in range(1 << n):
        seq = format(bits, f"0{n}b")
        yield seq, 0
        yield seq, 1


def bucket_atoms(atoms, keys_of) -> tuple:
    """原子 (列, 次の一回) を、基準ごとの区分に数える。keys_of が受け取るのは、列だけである。

    返すのは ({基準: {鍵: [原子の数, 次が表の原子の数]}}, 数えた原子の数)。
    """
    buckets, count, seen, keys = {}, 0, None, None
    for seq, upcoming in atoms:
        count += 1
        if seq != seen:
            seen, keys = seq, keys_of(seq)
        for name, key in keys.items():
            cell = buckets.setdefault(name, {}).setdefault(key, [0, 0])
            cell[0] += 1
            cell[1] += upcoming
    return buckets, count


def iid_summary(buckets: dict, atoms: int) -> dict:
    """基準ごとに、全ての区分で次が表の原子がちょうど半分か（all_half）、Brier risk、区分の数。"""
    summary = {}
    for name, table in buckets.items():
        summary[name] = {
            "all_half": all(2 * up == total for total, up in table.values()),
            "brier": sum((Fraction(up * (total - up), total * atoms) for total, up in table.values()), ZERO),
            "classes": len(table),
        }
    return summary


def is_balanced(flips: list) -> bool:
    """同じ長さのどの二つの窓でも、1の数の差が1以下か。累積和から、窓の長さごとの最大と最小で調べる。"""
    prefix = [0]
    for flip in flips:
        prefix.append(prefix[-1] + flip)
    size = len(flips)
    for length in range(1, size + 1):
        sums = [prefix[i + length] - prefix[i] for i in range(size - length + 1)]
        if max(sums) - min(sums) > 1:
            return False
    return True


def iid_result(case: dict) -> dict:
    a, b, n = case["a"], case["b"], case["n"]
    valid = {}

    def keys_of(seq: str) -> dict:
        keys = feature_keys(seq, a, b)
        del keys["none"]
        valid[seq] = keys["BC"][1][0] == "valid"
        return keys

    buckets, atoms = bucket_atoms(iid_atoms(n), keys_of)
    predictors = iid_summary(buckets, atoms)
    invalid = sum(1 for flag in valid.values() if not flag)
    checks = {
        "all_prefixes_kept": atoms == 2 ** (n + 1),
        "every_bucket_exactly_half": all(entry["all_half"] for entry in predictors.values()),
        "every_risk_is_quarter": all(entry["brier"] == QUARTER for entry in predictors.values()),
        "invalid_count_matches_formula": invalid == 2**n - state_count_formula(a, b, n),
        "valid_iff_balanced": NA,
    }
    if a == 0 and b == HALF:
        checks["valid_iff_balanced"] = all(
            flag == is_balanced([int(seq[t] != seq[t - 1]) for t in range(1, n)]) for seq, flag in valid.items()
        )
    assert tuple(checks) == IID_CHECKS
    return {
        "family": case["family"], "label": case["label"], "split": case["split"], "a": a, "b": b, "n": n,
        "atoms": atoms, "invalid_prefixes": invalid, "predictors": predictors, "checks": checks,
    }


def compute_case(case: dict) -> tuple:
    """(出力の一件, 表示用の小数) を返す。"""
    if case["family"] == "unknown_rotation":
        return unknown_result(case)
    result = iid_result(case)
    return result, {"classes": {name: str(entry["classes"]) for name, entry in result["predictors"].items()}}


# ---------------------------------------------------------------------------
# 8. 封印の後の条件の選び方
# ---------------------------------------------------------------------------

_SEED = re.compile(r"[0-9a-f]{64}")
HOLDOUT_DENOMINATORS = (23, 29, 31, 37)


def case_label(prefix: str, a: Fraction, b: Fraction, n: int) -> str:
    def show(value: Fraction) -> str:
        return "0" if value == 0 else f"{value.numerator}/{value.denominator}"

    return f"{prefix}:a={show(a)}:b={show(b)}:n={n}"


def holdout_strata() -> list:
    """層の一覧 [(層の名前, family, 区間の一覧, n の一覧, 件数)]。並びは Design Contract 9.4節の表の順。

    unk-full の n は、採用案の「設計の変更」により 35..40 にする。
    """
    wide, mid, narrow, edge0, edgehalf, sym = [], [], [], [], [], []
    for d in HOLDOUT_DENOMINATORS:
        top = (d - 1) // 2
        for i in range(1, top + 1):
            for j in range(i + 1, top + 1):
                layer = wide if 4 * (j - i) >= d else mid if 8 * (j - i) >= d else narrow
                layer.append((Fraction(i, d), Fraction(j, d)))
            edge0.append((ZERO, Fraction(i, d)))
            edgehalf.append((Fraction(i, d), HALF))
            if 4 * i < d:
                sym.append((Fraction(i, d), HALF - Fraction(i, d)))
    everything = wide + mid + narrow + edge0 + edgehalf + sym
    full = [(ZERO, HALF)]
    return [
        ("unk-full", "unknown_rotation", full, range(35, 41), 2),
        ("unk-wide", "unknown_rotation", wide, range(13, 25), 3),
        ("unk-mid", "unknown_rotation", mid, range(13, 29), 3),
        ("unk-narrow", "unknown_rotation", narrow, range(13, 37), 3),
        ("unk-edge0", "unknown_rotation", edge0, range(13, 29), 2),
        ("unk-edgehalf", "unknown_rotation", edgehalf, range(13, 29), 2),
        ("unk-sym", "unknown_rotation", sym, range(13, 29), 2),
        ("unk-small", "unknown_rotation", everything, range(2, 13), 3),
        ("iid-unk", "iid_control", everything, range(6, 13), 1),
        ("iid-unk-full", "iid_control", full, (14, 15), 1),
    ]


def holdout_candidates(family: str, intervals: list, lengths) -> list:
    prefix = "unk" if family == "unknown_rotation" else "iid-unk"
    return [
        {"family": family, "label": case_label(prefix, a, b, n), "split": "holdout", "a": a, "b": b, "n": n}
        for a, b in intervals
        for n in lengths
    ]


def select_holdout(seed_hex: str) -> dict:
    """層ごとに、sha256(seed_hex + ":" + ラベル) の十六進が小さい順に、決めた件数をとる（L1〜L4）。"""
    if not isinstance(seed_hex, str) or not _SEED.fullmatch(seed_hex):
        raise InvalidInput("seed must be 64 lowercase hexadecimal digits")
    cases = []
    for _, family, intervals, lengths, count in holdout_strata():
        candidates = holdout_candidates(family, intervals, lengths)
        candidates.sort(key=lambda case: (hashlib.sha256(f"{seed_hex}:{case['label']}".encode("ascii")).hexdigest(), case["label"]))
        cases.extend(candidates[:count])
    return {"cases": cases, "schemaVersion": "1"}


# ---------------------------------------------------------------------------
# 9. コマンド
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


def run_request(text: str) -> tuple:
    """入力の全体を先に検査してから、条件ごとに計算する。返すのは (出力の文書, ラベルごとの表示用の小数)。"""
    cases = parse_request(text)
    computed = [compute_case(case) for case in cases]
    results = [result for result, _ in computed]
    document = {"results": results, "results_sha256": digest(results), "schemaVersion": "1"}
    return document, {case["label"]: display for case, (_, display) in zip(cases, computed)}


def build_meta(request: bytes, document: dict, displays: dict) -> dict:
    """artifact の meta。実装Aだけが書く部分で、二つの実装の照合の対象にしない。"""
    results = document["results"]
    tally = {}
    for result in results:
        key = f"{result['split']}/{result['family']}"
        tally[key] = tally.get(key, 0) + 1
    return {
        "title": "未知回転形ナッツ定理の厳密な検証（実装A）",
        "theorem": "research/unknown-rotation-nuts-theorem.md",
        "configuration": {
            "implementation": "experiments/unknown_rotation_nuts_theorem.py（Python 3 の標準ライブラリだけ）",
            "request_sha256": hashlib.sha256(request).hexdigest(),
            "cases": len(results),
            "cases_by_split_and_family": dict(sorted(tally.items())),
            "check_values": check_tally(results),
            "markov_orders": list(MARKOV_ORDERS),
            "selection_moduli": list(SELECTION_MODULI),
            "state_table_inline_limit_n": TABLE_INLINE_LIMIT,
            "horizon_search": f"n <= {HORIZON_N_LIMIT} のとき、h = 1, 2, ..., {HORIZON_LIMIT} の順に探す",
            "uniform_positions": f"全域の族で、位置 0..min(n, {UNIFORM_POSITIONS}) の二枚と三枚を調べる",
            "random_seed": "乱数は使わない（全列挙）",
        },
        "reproduce": "同じ入力（request_sha256 のファイル）に対して write-artifact を実行すると、同じ results と results_sha256 になる。"
        "check-artifact は、計算し直して results と results_sha256 を照合する。コマンドは research/unknown-rotation-nuts-theorem.md の8.3節にある。"
        "meta の display の log_bits は浮動小数点なので、環境によって末尾の桁が変わり得る。",
        "method": [
            "方法E（定義からの全列挙）と方法F（閉じた式と、多角形を使わない別の計算）を、同じ条件で厳密に照合する。出力するriskと表は方法Eの値である。",
            "方法E: (α, Φ) の長方形 [a,b]×[0,1] から始めて、列を一枚ずつ伸ばす。部分を、その内側を通る直線 2(Φ+tα)=m だけで分け、"
            "分けた部分ごとに、内点（頂点の平均）で定義 x_t = 1{frac(Φ+tα) >= 1/2} をそのまま評価して、コインを決める。",
            "方法F: 列の数の式（M2）。列ごとに、反転の偏差から u、v、w を作り、Farey の分点の上の台形則で ∫w_+ と ∫clip(β-v,0,w_+) を求める（M4）。"
            "κ_ℓ は三角波の原始関数の式（M5）。",
            "状態を分ける未来の長さ: h を一つずつ伸ばす。ほかの全部の状態と分布が違うと分かった状態は、それ以上伸ばさない。",
            "負の対照: 長さ n の全ての列と次の一回の、2^(n+1) 個の同じ重みの原子を数える。族に入らない列も捨てない。",
            "数は、整数と分数だけで持つ。浮動小数点は、この meta の display の log_bits（表示用）にだけ使う。",
            "特徴の関数は、観測した列と、既知の a、b だけを引数にとる。x_n、α、Φ を渡す引数は無い。",
        ],
        "not_shown": [
            "R_H(n) が減る速さと、狭義に減ること。個数、個数と現在の面、連の長さ、(B,V) の基準に対する一般の命題。",
            "状態の数を、到達可能な列の数より減らす圧縮。状態を分ける未来の長さの一般の式（探す範囲の96は見立てである）。",
            "回転数を知っている観測者との差の厳密な値。区間を縮める極限の、n について一様な収束。",
            "V と C の両方が必要な形。Necklace Splitting の定理の公平な分割から C を導くこと。",
            "端が無理数の区間、一様でない選び方、六値のサイコロ、未来の区間のrisk、現実の列、仮想収束点の一般形。",
            "選択収束の極限（計算で確かめるのは、二次のモーメントの式だけである）。",
            "列の全体を使う予測を上回ること、独立なコインの次の一回を1/2より良く当てること、独立なコインと区別できない族だということ、固有性と新規性。",
        ],
        "next_verification": [
            "実装B（experiments/unknown_rotation_nuts_theorem.mjs）の同じ入力に対する results_sha256 との照合（Commanderが行う）。",
            "実装、test、この artifact、定理の文書を封印した後に、封印から決まる種で選ぶ22件での再現"
            "（results/unknown_rotation_nuts_theorem_holdout_preregistration.json、results/unknown_rotation_nuts_theorem_holdout_result.json）。",
            "Reviewer 二名による評価。",
        ],
        "display": {
            "note": "表示用の小数。厳密な値は results にある。brier、risk_by_length、ablation_brier は厳密な値を小数10桁に四捨五入した文字列、"
            "log_bits は浮動小数点で計算した log risk（bits）で、証拠にも照合にも使わない。",
            "cases": displays,
        },
    }


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        raise InvalidInput(message)


def main(argv=None) -> int:
    parser = _Parser(prog="unknown_rotation_nuts_theorem.py", description="未知回転形ナッツ定理の厳密な検証（実装A）")
    commands = parser.add_subparsers(dest="command", required=True, parser_class=_Parser)
    commands.add_parser("run", allow_abbrev=False).add_argument("--request", required=True)
    commands.add_parser("select-holdout", allow_abbrev=False).add_argument("--seed", required=True)
    for name in ("write-artifact", "check-artifact"):
        command = commands.add_parser(name, allow_abbrev=False)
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
            except (ValueError, RecursionError):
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
        return 1 if failed else 0
    summary = {"cases": len(document["results"]), "check_values": check_tally(document["results"]),
               "false_checks": failed, "results_sha256": document["results_sha256"]}
    if args.command == "write-artifact":
        artifact = dict(document, meta=build_meta(request, document, displays))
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
