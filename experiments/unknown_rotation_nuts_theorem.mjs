#!/usr/bin/env node
// 未知回転形ナッツ定理の実装B（Node の標準だけ）。
// 正本: tasks/unknown-rotation-nuts-theorem-20261125/design-contract.md と adopted-proposal.md。
// 進め方は定義どおり: 方法Eは、全ての帯で切る（枝を刈らない）。分点は全部を作る。
// 傾きの範囲と支えの切れ目は、区切りの間の中点で調べる。
// 厳密な数は BigInt の既約分数だけ。浮動小数点は、証拠になる値にも並べ替えにも使わない。

import { createHash } from 'node:crypto'
import { readFileSync } from 'node:fs'
import { pathToFileURL } from 'node:url'

const NA = 'not_applicable'
const MARKOV = [1, 2, 3, 5, 8]
const SELECTION_MODULI = [1, 2, 3, 4]
const TABLE_INLINE_MAX_N = 8
const HORIZON_MAX_N = 12
const HORIZON_LIMIT = 96
const UNIFORM_MAX_POSITION = 12

// ---------- 数 ----------

const abs = (x) => (x < 0n ? -x : x)

export function gcd(a, b) {
  a = abs(a)
  b = abs(b)
  while (b) [a, b] = [b, a % b]
  return a
}

const lcm = (a, b) => (a / gcd(a, b)) * b

// BigInt の割り算は0へ向けて切り捨てるので、床と天井は自分で直す（b≠0）
export function floorDiv(a, b) {
  const q = a / b
  return a % b !== 0n && (a < 0n) !== (b < 0n) ? q - 1n : q
}

export const ceilDiv = (a, b) => -floorDiv(-a, b)

// 分数は {n,d}（既約、分母は正）。0 は {0,1}
export function Q(n, d = 1n) {
  if (d === 0n) throw new RangeError('分母が0の分数')
  if (d < 0n) [n, d] = [-n, -d]
  const g = gcd(n, d)
  return g === 1n ? { n, d } : { n: n / g, d: d / g }
}

export const add = (x, y) => Q(x.n * y.d + y.n * x.d, x.d * y.d)
export const sub = (x, y) => Q(x.n * y.d - y.n * x.d, x.d * y.d)
export const mul = (x, y) => Q(x.n * y.n, x.d * y.d)
export const div = (x, y) => Q(x.n * y.d, x.d * y.n)
export const eq = (x, y) => x.n === y.n && x.d === y.d
// 大小は、分母を払った整数の差の符号で決める
export const cmp = (x, y) => {
  const v = x.n * y.d - y.n * x.d
  return v > 0n ? 1 : v < 0n ? -1 : 0
}

const ZERO = Q(0n)
const ONE = Q(1n)
const TWO = Q(2n)
const HALF = Q(1n, 2n)
const QUARTER = Q(1n, 4n)

export const fracJson = (x) => ({ den: String(x.d), num: String(x.n) })
const qkey = (x) => `${x.n}/${x.d}`

// ---------- 正規のJSON ----------

// キーは符号位置の昇順、空白なし。値は文字列、真偽、配列、オブジェクトだけ（数値型と null は使わない）
export function canonical(v) {
  if (typeof v === 'string') return JSON.stringify(v)
  if (typeof v === 'boolean') return v ? 'true' : 'false'
  if (Array.isArray(v)) return `[${v.map(canonical).join(',')}]`
  if (v === null || typeof v !== 'object') throw new TypeError(`正規のJSONに書けない値: ${typeof v}`)
  return `{${Object.keys(v).sort().map((k) => `${JSON.stringify(k)}:${canonical(v[k])}`).join(',')}}`
}

export const sha256 = (text) => createHash('sha256').update(text, 'utf8').digest('hex')

// ---------- 入力の検査 ----------

export class InputError extends Error {}

const bad = (message) => {
  throw new InputError(message)
}

const isObject = (v) => v !== null && typeof v === 'object' && !Array.isArray(v)

function requireKeys(v, keys, where) {
  if (!isObject(v)) bad(`${where}: オブジェクトではない`)
  if (Object.keys(v).sort().join(',') !== [...keys].sort().join(',')) bad(`${where}: キーが ${keys.join(',')} と一致しない`)
}

function integer(v, where) {
  if (typeof v !== 'string' || !/^(0|-?[1-9][0-9]*)$/.test(v)) bad(`${where}: 整数の文字列ではない`)
  return BigInt(v)
}

function fraction(v, where) {
  requireKeys(v, ['den', 'num'], where)
  const den = integer(v.den, `${where}.den`)
  if (den < 1n) bad(`${where}.den: 1以上ではない`)
  return Q(integer(v.num, `${where}.num`), den)
}

// 入力の全体を先に検査し、既約に直した条件の並びを返す。不正なら InputError
export function parseRequest(text) {
  let doc
  try {
    doc = JSON.parse(text)
  } catch {
    bad('入力: JSONとして読めない')
  }
  requireKeys(doc, ['cases', 'schemaVersion'], '入力')
  if (doc.schemaVersion !== '1') bad('入力: schemaVersion が "1" ではない')
  if (!Array.isArray(doc.cases)) bad('入力: cases が配列ではない')
  const labels = new Set()
  return doc.cases.map((c, i) => {
    const where = `cases[${i}]`
    requireKeys(c, ['a', 'b', 'family', 'label', 'n', 'split'], where)
    if (c.family !== 'unknown_rotation' && c.family !== 'iid_control') bad(`${where}.family: 知らない族`)
    if (typeof c.label !== 'string' || !/^[\x20-\x7e]+$/.test(c.label)) bad(`${where}.label: 空でない印字できるASCIIではない`)
    if (labels.has(c.label)) bad(`${where}.label: 重複`)
    labels.add(c.label)
    if (!['exploration', 'validation', 'holdout'].includes(c.split)) bad(`${where}.split: 知らない値`)
    const a = fraction(c.a, `${where}.a`)
    const b = fraction(c.b, `${where}.b`)
    const n = integer(c.n, `${where}.n`)
    if (a.n < 0n || cmp(a, b) >= 0 || cmp(b, HALF) > 0) bad(`${where}: 0≤a<b≤1/2 ではない`)
    if (n < 1n) bad(`${where}.n: 1以上ではない`)
    return { family: c.family, label: c.label, split: c.split, a, b, n: Number(n) }
  })
}

const isFullFamily = (a, b) => a.n === 0n && eq(b, HALF)

// ---------- 方法E: 定義からの全列挙 ----------

// 点は同次座標 [X,Y,W]（α=X/W、Φ=Y/W、W>0、三つは互いに素）。多角形は頂点の列（反時計回り）

// 辺 P_i P_j と直線 s=0 の交点。s_i、s_j は二つの端での一次式の値（W を掛けたもの）で、符号が逆
function crossing(P, R, sP, sR) {
  let X = sP * R[0] - sR * P[0]
  let Y = sP * R[1] - sR * P[1]
  let W = sP * R[2] - sR * P[2]
  if (W < 0n) [X, Y, W] = [-X, -Y, -W]
  const g = gcd(gcd(X, Y), W)
  return [X / g, Y / g, W / g]
}

// 多角形を、半平面 Aα+BΦ+C≥0 で切る。面積が残らなければ null
function clip(poly, A, B, C) {
  const s = new Array(poly.length)
  let inside = false
  let outside = false
  for (let i = 0; i < poly.length; i++) {
    const P = poly[i]
    const v = A * P[0] + B * P[1] + C * P[2]
    s[i] = v
    if (v > 0n) inside = true
    else if (v < 0n) outside = true
  }
  if (!inside) return null
  if (!outside) return poly
  const out = []
  for (let i = 0; i < poly.length; i++) {
    const j = i + 1 === poly.length ? 0 : i + 1
    if (s[i] >= 0n) out.push(poly[i])
    if ((s[i] > 0n && s[j] < 0n) || (s[i] < 0n && s[j] > 0n)) out.push(crossing(poly[i], poly[j], s[i], s[j]))
  }
  return out
}

// 面積の2倍（頂点の座標から）
function twiceArea(poly) {
  let sum = ZERO
  for (let i = 0; i < poly.length; i++) {
    const P = poly[i]
    const R = poly[i + 1 === poly.length ? 0 : i + 1]
    sum = add(sum, Q(P[0] * R[1] - R[0] * P[1], P[2] * R[2]))
  }
  return sum
}

// (α,Φ) の長方形 [a,b]×[0,1] から始めて、列を一枚ずつ伸ばす。
// levels[k] は、長さ k の列 → {prob, pieces}（面積が正の部分を持つ列だけ）。extend() で一枚伸ばす
export function enumerate(a, b) {
  const twiceWidth = mul(TWO, sub(b, a))
  const rectangle = [
    [a.n, 0n, a.d],
    [b.n, 0n, b.d],
    [b.n, b.d, b.d],
    [a.n, a.d, a.d],
  ]
  const levels = [new Map([['', { prob: div(twiceArea(rectangle), twiceWidth), pieces: 1 }]])]
  let parts = new Map([['', [rectangle]]]) // 今の長さの列 → 面積が正の部分
  const extend = () => {
    const t = BigInt(levels.length - 1) // 次に決めるコインの時刻
    const next = new Map()
    const areas = new Map()
    for (const [history, list] of parts)
      for (const poly of list)
        for (const coin of [0n, 1n])
          // 時刻 t のコインが coin である部分: 帯 m≤2(Φ+tα)≤m+1（m は coin と偶奇が同じ、0≤m≤t+1）で切った部分の全部
          for (let m = coin; m <= t + 1n; m += 2n) {
            const above = clip(poly, 2n * t, 2n, -m)
            const piece = above && clip(above, -2n * t, -2n, m + 1n)
            if (!piece) continue
            const area = twiceArea(piece)
            if (area.n <= 0n) continue // 面積が0の部分は捨てる
            const key = history + coin
            if (next.has(key)) {
              next.get(key).push(piece)
              areas.set(key, add(areas.get(key), area))
            } else {
              next.set(key, [piece])
              areas.set(key, area)
            }
          }
    levels.push(new Map([...next].map(([history, list]) => [history, { prob: div(areas.get(history), twiceWidth), pieces: list.length }])))
    parts = next
  }
  return { levels, extend }
}

// 状態（長さ n の列）ごとの、続く h 枚のコインの条件付き分布の種類の数
export function distinctFutureLaws(levels, n, h) {
  const laws = new Map()
  for (const [history, { prob }] of levels[n + h]) {
    const state = history.slice(0, n)
    const entry = `${history.slice(n)}:${qkey(div(prob, levels[n].get(state).prob))}`
    const found = laws.get(state)
    if (found) found.push(entry)
    else laws.set(state, [entry])
  }
  return new Set([...laws.values()].map((entries) => entries.sort().join(','))).size
}

// 全ての状態の組で分布が違う最小の h（1≤h≤limit）。無ければ not_found
function findHorizon(E, n, limit) {
  for (let h = 1; h <= limit; h++) {
    while (E.levels.length <= n + h) E.extend()
    if (distinctFutureLaws(E.levels, n, h) === E.levels[n].size) return String(h)
  }
  return 'not_found'
}

// ---------- 分数の並び ----------

// 分母が maxDen 以下の分数 p/q（0≤p≤q）のうち、区間に入るものを、重複を除いて昇順に並べる。
// closed なら [lo,hi]、そうでなければ (lo,hi)
export function fractionsIn(lo, hi, maxDen, closed) {
  const seen = new Map()
  for (let q = 1n; q <= maxDen; q++)
    for (let p = 0n; p <= q; p++) {
      const x = Q(p, q)
      const low = cmp(x, lo)
      const high = cmp(x, hi)
      if (closed ? low >= 0 && high <= 0 : low > 0 && high < 0) seen.set(qkey(x), x)
    }
  return [...seen.values()].sort(cmp)
}

// Farey の分点: 分母が n 以下の分数のうち [2a,2b] に入るものと、2a、2b（重複を除いて昇順）
export function divisionPoints(a, b, n) {
  const lo = mul(TWO, a)
  const hi = mul(TWO, b)
  const all = new Map(fractionsIn(lo, hi, BigInt(n), true).map((x) => [qkey(x), x]))
  all.set(qkey(lo), lo)
  all.set(qkey(hi), hi)
  return [...all.values()].sort(cmp)
}

// ---------- 特徴（引数は、列と、既知の a、b だけ） ----------

// 反転の数 F_0..F_{n-1}（F_0=0）
export function flipCounts(history) {
  const F = [0]
  for (let j = 1; j < history.length; j++) F.push(F[j - 1] + (history[j] === history[j - 1] ? 0 : 1))
  return F
}

const gapTables = new Map()

// (2a,2b) を、内側の分母 n−1 以下の分数で区切った区切りの間。中点 N/D での F_j−jβ の D 倍は FD[F_j]−JN[j]
function gaps(a, b, n) {
  const key = `${qkey(a)}|${qkey(b)}|${n}`
  let out = gapTables.get(key)
  if (out) return out
  const lo = mul(TWO, a)
  const hi = mul(TWO, b)
  const cuts = [lo, ...fractionsIn(lo, hi, BigInt(n - 1), false), hi]
  out = []
  for (let i = 0; i + 1 < cuts.length; i++) {
    const mid = mul(add(cuts[i], cuts[i + 1]), HALF)
    out.push({
      lo: cuts[i],
      hi: cuts[i + 1],
      D: mid.d,
      FD: Array.from({ length: n }, (_, k) => BigInt(k) * mid.d),
      JN: Array.from({ length: n }, (_, j) => BigInt(j) * mid.n),
    })
  }
  gapTables.set(key, out)
  return out
}

// 傾きの範囲 I と、底と天井の支えの切れ目（定義どおり: 区切りの間の中点で、w>0 かどうかと、包みに触れている切れ目を調べる）
function cutFeature(F, a, b) {
  const n = F.length
  const floor = new Set()
  const ceiling = new Set()
  const v = new Array(n).fill(0n)
  let lo = null
  let hi = null
  let ended = false
  for (const gap of gaps(a, b, n)) {
    let max = 0n
    let min = 0n
    for (let j = 1; j < n; j++) {
      const x = gap.FD[F[j]] - gap.JN[j]
      v[j] = x
      if (x > max) max = x
      else if (x < min) min = x
    }
    // w(β)=U−L。L=max_j(F_j−jβ)、U=min_j(F_j+1−jβ)
    if (min + gap.D - max > 0n) {
      if (ended) throw new Error('傾きの範囲が一つの区間でない')
      if (lo === null) lo = gap.lo
      hi = gap.hi
      for (let j = 0; j < n; j++) {
        if (v[j] === max) floor.add(j)
        if (v[j] === min) ceiling.add(j)
      }
    } else if (lo !== null) ended = true
  }
  if (lo === null) return { valid: false, key: 'invalid' }
  const pairs = (set) => [...set].sort((x, y) => x - y).map((j) => [String(j), String(F[j])])
  const C = { valid: true, lo, hi, floor: pairs(floor), ceiling: pairs(ceiling) }
  C.key = `${qkey(lo)}|${qkey(hi)}|${C.floor.join(';')}|${C.ceiling.join(';')}`
  return C
}

// B（現在の面）、V（偶数・奇数の時刻の表の数）、C（切れ目の特徴）と、通常の基準が使う量
export function features(history, a, b) {
  const n = history.length
  const B = history[n - 1]
  let c20 = 0
  let c21 = 0
  for (let t = 0; t < n; t++) if (history[t] === '1') t % 2 === 0 ? c20++ : c21++
  let run = 1
  while (run < n && history[n - 1 - run] === B) run++
  const F = flipCounts(history)
  return { B, c20, c21, ones: c20 + c21, run, F, C: cutFeature(F, a, b) }
}

// 基準ごとの区分のキー。f は features(history, a, b) の値
export function predictorKeys(history, f) {
  const n = history.length
  const { B, c20, c21, ones, run, C } = f
  const keys = { none: '', face: `B=${B}`, count: `c=${ones}`, count_face: `c=${ones}|B=${B}`, run: `B=${B}|r=${run}` }
  for (const k of MARKOV) if (k <= n) keys[`markov_${k}`] = history.slice(n - k)
  keys.BV = `B=${B}|c20=${c20}|c21=${c21}`
  keys.BC = `${B}|${C.key}`
  keys.BVC = `${B}|${c20}|${c21}|${C.key}`
  keys.full_history = history
  return keys
}

// U15 の式の値。C_n が invalid の列が方法Eで出た場合（起きないはずである）の行にだけ使う
export function slopeRangeFormula(F, a, b) {
  let lo = mul(TWO, a)
  let hi = mul(TWO, b)
  for (let i = 0; i < F.length; i++)
    for (let j = i + 1; j < F.length; j++) {
      const below = Q(BigInt(F[j] - F[i] - 1), BigInt(j - i))
      const above = Q(BigInt(F[j] - F[i] + 1), BigInt(j - i))
      if (cmp(below, lo) > 0) lo = below
      if (cmp(above, hi) < 0) hi = above
    }
  return { lo, hi }
}

// ---------- 方法F: 閉じた式と、別の計算 ----------

// F1（証明の形）: (2a,2b) の内側の、分母 n−1 以下の既約分数 r_1<…<r_m で区切ると、列の数は 2((m+1)n−Σq_k)
export function stateCountFormula(a, b, n) {
  const inner = fractionsIn(mul(TWO, a), mul(TWO, b), BigInt(n - 1), false)
  let denominators = 0n
  for (const r of inner) denominators += r.d
  return 2n * (BigInt(inner.length + 1) * BigInt(n) - denominators)
}

// F2: 分点の上の台形則で、∫w_+ と ∫(U−max(L, F_{n-1}+1−nβ))_+（M4 の式の左辺）を求める。
// 分点の分母を払った整数で評価する。返すのは、反転の数 F から二つの積分への関数
export function closedIntegrals(points, n) {
  let D = 1n
  for (const x of points) D = lcm(D, x.d)
  const N = points.map((x) => x.n * (D / x.d)) // 分点は N[k]/D
  const FD = Array.from({ length: n + 1 }, (_, k) => BigInt(k) * D)
  const JN = N.map((x) => Array.from({ length: n + 1 }, (_, j) => BigInt(j) * x))
  return (F) => {
    let sumW = 0n
    let sumFlip = 0n
    let lastW = 0n
    let lastFlip = 0n
    for (let k = 0; k < N.length; k++) {
      const jn = JN[k]
      let max = 0n // L の D 倍
      let min = 0n
      for (let j = 1; j < n; j++) {
        const x = FD[F[j]] - jn[j]
        if (x > max) max = x
        else if (x < min) min = x
      }
      const U = min + D
      const w = U > max ? U - max : 0n
      const line = FD[F[n - 1] + 1] - jn[n] // F_{n-1}+1−nβ
      const lower = line > max ? line : max
      const flip = U > lower ? U - lower : 0n
      if (k > 0) {
        sumW += (N[k] - N[k - 1]) * (w + lastW)
        sumFlip += (N[k] - N[k - 1]) * (flip + lastFlip)
      }
      lastW = w
      lastFlip = flip
    }
    return { w: Q(sumW, 2n * D * D), flip: Q(sumFlip, 2n * D * D) }
  }
}

// g(z): z から最も近い偶数までの距離
function evenDistance(z) {
  const k = floorDiv(z.n, z.d)
  return k % 2n === 0n ? sub(z, Q(k)) : sub(Q(k + 1n), z)
}

// F3: κ_ℓ=(1/(2(b−a)ℓ))∫_{2aℓ}^{2bℓ} g。区間を整数の点で区切り、区間ごとの台形の面積を足す
export function lagClosedForm(a, b, lag) {
  const scale = Q(2n * BigInt(lag))
  const lo = mul(scale, a)
  const hi = mul(scale, b)
  const points = [lo]
  for (let k = floorDiv(lo.n, lo.d) + 1n; k < ceilDiv(hi.n, hi.d); k++) points.push(Q(k)) // lo<k<hi の整数
  points.push(hi)
  let area = ZERO
  for (let i = 0; i + 1 < points.length; i++)
    area = add(area, mul(mul(sub(points[i + 1], points[i]), add(evenDistance(points[i]), evenDistance(points[i + 1]))), HALF))
  return div(area, mul(scale, sub(b, a)))
}

// F5: 点の法則 (1/2)w_+(β0)。β0=a+b
function pointLaw(F, beta) {
  let max = 0n
  let min = 0n
  for (let j = 1; j < F.length; j++) {
    const x = BigInt(F[j]) * beta.d - BigInt(j) * beta.n
    if (x > max) max = x
    else if (x < min) min = x
  }
  const w = min + beta.d - max
  return w > 0n ? Q(w, 2n * beta.d) : ZERO
}

// ---------- 予測の表 ----------

// 区分ごとに、重み w と、次が表の重み w1 を足す
function tally(tables, keys, w, w1, plus) {
  for (const name in keys) {
    const table = (tables[name] ??= new Map())
    const e = table.get(keys[name])
    if (e) {
      e[0] = plus(e[0], w)
      e[1] = plus(e[1], w1)
    } else table.set(keys[name], [w, w1])
  }
}

// 区分の表（key → [w, w1]）から、key のバイトの昇順の行と、Brier risk Σ w·p(1−p) を作る
function predictor(buckets, withTable) {
  let risk = ZERO
  const table = [...buckets.keys()].sort().map((key) => {
    const [w, w1] = buckets.get(key)
    risk = add(risk, div(mul(w1, sub(w, w1)), w))
    return { key, p: fracJson(div(w1, w)), w: fracJson(w) }
  })
  const out = { brier: fracJson(risk), classes: String(table.length) }
  if (withTable) out.table = table
  return { risk, out }
}

const baselineOrder = (n) => ['none', 'face', 'count', 'count_face', 'run', ...MARKOV.filter((k) => k <= n).map((k) => `markov_${k}`), 'BV']

// ---------- 未知回転の一件 ----------

// 状態の表の一行。C_n が invalid の列（起きないはずである）も行を省かず、式の値と空の支えを書く
export function stateRow(history, f, p, w, a, b) {
  const range = f.C.valid ? f.C : slopeRangeFormula(f.F, a, b)
  return {
    B: f.B,
    beta_hi: fracJson(range.hi),
    beta_lo: fracJson(range.lo),
    ceiling: f.C.valid ? f.C.ceiling : [],
    floor: f.C.valid ? f.C.floor : [],
    history,
    p: fracJson(p),
    w: fracJson(w),
  }
}

const complement = (history) => history.replace(/[01]/g, (ch) => (ch === '0' ? '1' : '0'))

// options: horizonLimit（状態を分ける未来の長さを探す範囲）、closed（閉じた式に渡す {a,b}）、
// divisionPoints（方法F2の分点の作り方）。どれも test が、check が形だけでないことを見るために使う
export function unknownCase(c, options = {}) {
  const { a, b, n } = c
  const { a: ca, b: cb } = options.closed ?? c
  const full = isFullFamily(a, b)
  const E = enumerate(a, b)
  while (E.levels.length < n + 2) E.extend()
  const { levels } = E
  const law = levels[n]
  const longer = levels[n + 1]
  const histories = [...law.keys()].sort()

  // R_H(k)=Σ P(h1)P(h0)/P(h)（和は長さ k の列）
  const riskByLength = []
  for (let k = 0; k <= n; k++) {
    let risk = ZERO
    for (const [history, { prob }] of levels[k]) {
      const zero = levels[k + 1].get(`${history}0`)
      const one = levels[k + 1].get(`${history}1`)
      if (zero && one) risk = add(risk, div(mul(zero.prob, one.prob), prob))
    }
    riskByLength.push(risk)
  }

  // 列ごとの行、区分、方法Fとの照合
  const integrals = closedIntegrals((options.divisionPoints ?? divisionPoints)(ca, cb, n), n)
  const closedWidth = sub(cb, ca)
  const pointBound = mul(Q(BigInt(n - 1), 2n), closedWidth)
  const rules = []
  for (const s of SELECTION_MODULI)
    for (let start = 0; start < s && start < n; start++) {
      let M = 0 // t<n で選ばれる位置の数
      for (let t = start; t < n; t += s) M++
      rules.push({ s, c: start, M, sums: new Map() })
    }
  const rows = []
  const tables = {}
  const states = new Set()
  let total = ZERO
  let pieces = 0
  let pointTotal = ZERO
  let onePiece = true
  let symmetric = true
  let allValid = true
  let probabilityMatches = true
  let flipMatches = true
  let pointBounded = true
  for (const history of histories) {
    const { prob: w, pieces: count } = law.get(history)
    const w1 = longer.get(`${history}1`)?.prob ?? ZERO
    const p = div(w1, w)
    const f = features(history, a, b)
    total = add(total, w)
    pieces += count
    if (count !== 1) onePiece = false
    const mirror = law.get(complement(history))
    if (!mirror || !eq(mirror.prob, w)) symmetric = false
    if (!f.C.valid) allValid = false
    states.add(`${f.B}|${f.C.key}`)
    tally(tables, predictorKeys(history, f), w, w1, add)

    const formula = integrals(f.F)
    if (!eq(w, div(formula.w, mul(Q(4n), closedWidth)))) probabilityMatches = false
    const flip = f.B === '0' ? p : sub(ONE, p)
    if (formula.w.n === 0n || !eq(flip, div(formula.flip, formula.w))) flipMatches = false
    const point = pointLaw(f.F, add(ca, cb))
    pointTotal = add(pointTotal, point)
    const gap = sub(w, point)
    if (cmp(gap.n < 0n ? sub(ZERO, gap) : gap, pointBound) > 0) pointBounded = false

    for (const rule of rules) {
      let S = 0
      for (let t = rule.c; t < n; t += rule.s) if (history[t] === '1') S++
      rule.sums.set(S, add(rule.sums.get(S) ?? ZERO, w))
    }
    rows.push(stateRow(history, f, p, w, a, b))
  }

  const predictors = {}
  const risk = {}
  for (const name in tables) {
    const { risk: value, out } = predictor(tables[name], !['BC', 'BVC', 'full_history'].includes(name))
    predictors[name] = out
    risk[name] = value
  }
  const riskFull = riskByLength[n]

  // 閉じた式
  const expected = stateCountFormula(ca, cb, n)
  const faceClosed = mul(add(ca, cb), sub(ONE, add(ca, cb)))
  const lagClosed = []
  for (let l = 1; l <= n; l++) lagClosed.push(lagClosedForm(ca, cb, l))
  const rho = (l) => (l === 0 ? ONE : sub(ONE, mul(TWO, lagClosed[l - 1])))

  // 方法Eの P(x_0≠x_ℓ)（x_0..x_n の法則から）
  const lagE = Array.from({ length: n + 1 }, () => ZERO)
  for (const [history, { prob }] of longer) for (let l = 1; l <= n; l++) if (history[0] !== history[l]) lagE[l] = add(lagE[l], prob)
  let pairLaw = true
  for (let l = 1; l <= n; l++) {
    const r = sub(ONE, mul(TWO, lagE[l]))
    const bound = div(ONE, mul(Q(4n * BigInt(l)), closedWidth))
    if (!eq(lagE[l], lagClosed[l - 1]) || cmp(r.n < 0n ? sub(ZERO, r) : r, bound) > 0) pairLaw = false
  }
  const firstHalf = eq(lagE[1], HALF)
  const lagIndependence = firstHalf === eq(add(a, b), HALF) && (n < 2 || (firstHalf && eq(lagE[2], HALF)) === full)

  // 選択の二次のモーメント（M/2 のまわり）
  let selectionMatches = true
  const selection = rules.map(({ s, c: start, M, sums }) => {
    let mean = ZERO
    let second = ZERO
    for (const [S, w] of sums) {
      mean = add(mean, mul(w, Q(BigInt(S))))
      second = add(second, mul(w, Q(BigInt(2 * S - M) ** 2n, 4n)))
    }
    let formula = ZERO
    for (let i = 0; i < M; i++) for (let j = 0; j < M; j++) formula = add(formula, rho(s * Math.abs(i - j)))
    formula = mul(formula, QUARTER)
    if (!eq(mean, Q(BigInt(M), 2n)) || !eq(second, formula) || (full && !eq(second, Q(BigInt(M), 4n)))) selectionMatches = false
    return { M: String(M), c: String(start), s: String(s), second_moment: fracJson(second) }
  })

  // 全域の族だけの検査
  let uniform = NA
  let fourNotIndependent = NA
  let baselineValues = NA
  if (full) {
    const K = Math.min(n, UNIFORM_MAX_POSITION)
    const marginalsUniform = (positions, share) => {
      const sums = new Map()
      for (const [history, { prob }] of levels[K + 1]) {
        const pattern = positions.map((t) => history[t]).join('')
        sums.set(pattern, add(sums.get(pattern) ?? ZERO, prob))
      }
      return sums.size === 2 ** positions.length && [...sums.values()].every((x) => eq(x, share))
    }
    uniform = true
    for (let i = 0; i <= K; i++)
      for (let j = i + 1; j <= K; j++) {
        if (!marginalsUniform([i, j], QUARTER)) uniform = false
        for (let k = j + 1; k <= K; k++) if (!marginalsUniform([i, j, k], Q(1n, 8n))) uniform = false
      }
    if (n >= 3) {
      fourNotIndependent = true
      for (let k = 1; k <= n; k++) {
        let alternating = ''
        for (let t = 0; t <= k; t++) alternating += t % 2
        const found = levels[k + 1].get(alternating)
        if (!found || !eq(found.prob, Q(1n, 4n * BigInt(k)))) fourNotIndependent = false
      }
      let parity = ZERO
      for (const [history, { prob }] of levels[4]) {
        let ones = 0
        for (const ch of history) if (ch === '1') ones++
        parity = ones % 2 === 0 ? add(parity, prob) : sub(parity, prob)
      }
      if (!eq(parity, Q(1n, 3n))) fourNotIndependent = false
    }
    baselineValues = eq(risk.face, QUARTER) && (n < 2 || eq(risk.markov_2, QUARTER)) && (n < 3 || eq(risk.markov_3, Q(2n, 9n)))
  }

  let polynomialBound = true
  for (let m = 2; m <= n + 1; m++) if (stateCountFormula(ca, cb, m) > BigInt(m) ** 3n) polynomialBound = false
  let nonincreasing = true
  for (let k = 0; k < n; k++) if (cmp(riskByLength[k + 1], riskByLength[k]) > 0) nonincreasing = false

  const horizon = n <= HORIZON_MAX_N ? findHorizon(E, n, options.horizonLimit ?? HORIZON_LIMIT) : 'not_computed'

  const checks = {
    total_probability_is_one: eq(total, ONE),
    one_convex_piece_per_history: onePiece,
    complement_symmetry: symmetric,
    state_count_matches: BigInt(histories.length) === expected,
    state_count_polynomial_bound: polynomialBound,
    history_probability_matches: probabilityMatches,
    flip_formula_matches: flipMatches,
    bc_bijective: allValid && states.size === histories.length,
    pair_law_closed_form: pairLaw,
    lag_independence_matches_theorem: lagIndependence,
    full_family_pairs_and_triples_uniform: uniform,
    full_family_four_not_independent: fourNotIndependent,
    face_risk_closed_form: eq(risk.face, faceClosed),
    markov_risk_matches_shorter_history: MARKOV.filter((k) => k <= n).every((k) => eq(risk[`markov_${k}`], riskByLength[k])),
    full_family_baseline_values: baselineValues,
    full_history_risk_nonincreasing: nonincreasing,
    full_history_risk_positive: riskByLength.every((x) => x.n > 0n),
    strict_over_face_matches_theorem: (cmp(riskFull, risk.face) < 0) === (n >= 3 || (n === 2 && !full)),
    state_risk_equals_full_history: eq(risk.BC, riskFull) && eq(risk.BVC, riskFull) && eq(risk.full_history, riskFull),
    no_predictor_beats_full_history: Object.values(risk).every((x) => cmp(x, risk.full_history) >= 0),
    selection_second_moment_matches: selectionMatches,
    future_laws_separate_states: horizon === 'not_computed' ? NA : horizon !== 'not_found',
    point_limit_law_bound: pointBounded && eq(pointTotal, ONE),
  }

  return {
    family: c.family,
    label: c.label,
    split: c.split,
    a: fracJson(a),
    b: fracJson(b),
    n: String(n),
    derived: { full_family: full, mean_beta: fracJson(add(a, b)) },
    enumeration: { histories: String(histories.length), pieces: String(pieces), total_probability: fracJson(total) },
    state: {
      count: String(states.size),
      expected_count: String(expected),
      table: n <= TABLE_INLINE_MAX_N ? rows : [],
      table_inline: n <= TABLE_INLINE_MAX_N,
      table_sha256: sha256(canonical(rows)),
    },
    risk_by_length: riskByLength.map(fracJson),
    predictors,
    closed_forms: { face: fracJson(faceClosed), lag: lagClosed.map(fracJson), state_count: String(expected) },
    comparisons: baselineOrder(n).map((baseline) => {
      const gap = sub(risk[baseline], risk.BC)
      return { baseline, gap: fracJson(gap), strict: gap.n > 0n }
    }),
    selection,
    minimality: { horizon },
    checks,
  }
}

// ---------- 負の対照（独立な公平コイン） ----------

// 長さ n の全ての列と次の一回。2^{n+1} 個の同じ重みの原子
export function* iidAtoms(n) {
  for (let i = 0n; i < 2n ** BigInt(n); i++) {
    const history = i.toString(2).padStart(n, '0')
    yield [history, 0]
    yield [history, 1]
  }
}

// 原子を、列だけから作ったキーで数える。keysOf に渡すのは列 x_0..x_{n-1} だけで、x_n は渡さない
export function tallyAtoms(atoms, keysOf) {
  const tables = {}
  let count = 0n
  let last
  let keys
  for (const [history, next] of atoms) {
    count++
    if (history !== last) keys = keysOf((last = history)) // 特徴は列だけで決まるので、同じ列の二つの原子で使い回す
    tally(tables, keys, 1n, BigInt(next), (x, y) => x + y)
  }
  return { atoms: count, tables }
}

// 区分ごとに、次が表の原子がちょうど半分かを整数で確かめる
export function iidPredictors({ atoms, tables }) {
  const predictors = {}
  for (const name in tables) {
    let risk = ZERO
    let allHalf = true
    for (const [w, w1] of tables[name].values()) {
      risk = add(risk, Q(w1 * (w - w1), w * atoms))
      if (2n * w1 !== w) allHalf = false
    }
    predictors[name] = { all_half: allHalf, brier: fracJson(risk), classes: String(tables[name].size) }
  }
  return predictors
}

export function iidChecks(n, atoms, predictors) {
  const all = Object.values(predictors)
  return {
    all_prefixes_kept: atoms === 2n ** BigInt(n + 1),
    every_bucket_exactly_half: all.every((p) => p.all_half),
    every_risk_is_quarter: all.every((p) => p.brier.num === '1' && p.brier.den === '4'),
  }
}

// 反転の列 f_1..f_{n-1}
export const flipWord = (history) => {
  let word = ''
  for (let t = 1; t < history.length; t++) word += history[t] === history[t - 1] ? '0' : '1'
  return word
}

// balanced: 同じ長さのどの二つの窓でも、1の数の差が1以下。全ての窓の組を定義どおりに調べる
export function isBalanced(word) {
  for (let length = 1; length <= word.length; length++) {
    const counts = []
    for (let start = 0; start + length <= word.length; start++) {
      let ones = 0
      for (let t = start; t < start + length; t++) if (word[t] === '1') ones++
      counts.push(ones)
    }
    for (let i = 0; i < counts.length; i++) for (let j = i + 1; j < counts.length; j++) if (Math.abs(counts[i] - counts[j]) > 1) return false
  }
  return true
}

export function iidCase(c, options = {}) {
  const { a, b, n } = c
  const { a: ca, b: cb } = options.closed ?? c
  const full = isFullFamily(a, b)
  let balancedAgrees = true
  const counted = tallyAtoms(iidAtoms(n), (history) => {
    const { none, ...keys } = predictorKeys(history, features(history, a, b))
    if (full && keys.BC.endsWith('|invalid') === isBalanced(flipWord(history))) balancedAgrees = false
    return keys
  })
  const predictors = iidPredictors(counted)
  // C_n が invalid の列の数。列ごとに原子は二つ
  let invalidAtoms = 0n
  for (const [key, [w]] of counted.tables.BC) if (key.endsWith('|invalid')) invalidAtoms += w
  const invalid = invalidAtoms / 2n
  return {
    family: c.family,
    label: c.label,
    split: c.split,
    a: fracJson(a),
    b: fracJson(b),
    n: String(n),
    atoms: String(counted.atoms),
    invalid_prefixes: String(invalid),
    predictors,
    checks: {
      ...iidChecks(n, counted.atoms, predictors),
      invalid_count_matches_formula: invalid === 2n ** BigInt(n) - stateCountFormula(ca, cb, n),
      valid_iff_balanced: full ? balancedAgrees : NA,
    },
  }
}

// ---------- 封印の後に選ぶ条件（Design Contract 9.4節と、採用案の「設計の変更」） ----------

// 層ごとの [名前, 件数, 候補]。候補は入力と同じ形の条件
export function holdoutStrata() {
  const text = (x) => (x.n === 0n ? '0' : `${x.n}/${x.d}`)
  const make = (family, [a, b], n) => ({
    family,
    label: `${family === 'iid_control' ? 'iid-unk' : 'unk'}:a=${text(a)}:b=${text(b)}:n=${n}`,
    split: 'holdout',
    a: fracJson(a),
    b: fracJson(b),
    n: String(n),
  })
  const over = (family, intervals, from, to) => {
    const out = []
    for (const interval of intervals) for (let n = from; n <= to; n++) out.push(make(family, interval, n))
    return out
  }
  const wide = []
  const mid = []
  const narrow = []
  const edge0 = []
  const edgeHalf = []
  const sym = []
  for (const D of [23n, 29n, 31n, 37n]) {
    const m = (D - 1n) / 2n
    for (let i = 1n; i <= m; i++)
      for (let j = i + 1n; j <= m; j++) (4n * (j - i) >= D ? wide : 8n * (j - i) >= D ? mid : narrow).push([Q(i, D), Q(j, D)])
    for (let j = 1n; j <= m; j++) edge0.push([ZERO, Q(j, D)])
    for (let i = 1n; i <= m; i++) edgeHalf.push([Q(i, D), HALF])
    for (let i = 1n; 4n * i < D; i++) sym.push([Q(i, D), sub(HALF, Q(i, D))])
  }
  const all = [...wide, ...mid, ...narrow, ...edge0, ...edgeHalf, ...sym]
  const fullFamily = [[ZERO, HALF]]
  return [
    ['unk-full', 2, over('unknown_rotation', fullFamily, 35, 40)],
    ['unk-wide', 3, over('unknown_rotation', wide, 13, 24)],
    ['unk-mid', 3, over('unknown_rotation', mid, 13, 28)],
    ['unk-narrow', 3, over('unknown_rotation', narrow, 13, 36)],
    ['unk-edge0', 2, over('unknown_rotation', edge0, 13, 28)],
    ['unk-edgehalf', 2, over('unknown_rotation', edgeHalf, 13, 28)],
    ['unk-sym', 2, over('unknown_rotation', sym, 13, 28)],
    ['unk-small', 3, over('unknown_rotation', all, 2, 12)],
    ['iid-unk', 1, over('iid_control', all, 6, 12)],
    ['iid-unk-full', 1, over('iid_control', fullFamily, 14, 15)],
  ]
}

// 層ごとに、sha256(seed + ":" + ラベル) の小さい順に決めた件数をとる。同じハッシュならラベルの昇順
export function selectHoldout(seed) {
  const cases = []
  for (const [, count, candidates] of holdoutStrata()) {
    const ranked = candidates.map((c) => [sha256(`${seed}:${c.label}`), c.label, c])
    ranked.sort((x, y) => (x[0] < y[0] ? -1 : x[0] > y[0] ? 1 : x[1] < y[1] ? -1 : 1))
    for (const [, , c] of ranked.slice(0, count)) cases.push(c)
  }
  return `${canonical({ cases, schemaVersion: '1' })}\n`
}

// ---------- コマンド ----------

// 全ての条件を先に検査してから計算する。終了コードは、false の check があれば1、無ければ0
export function runRequest(text, options) {
  const results = parseRequest(text).map((c) => (c.family === 'unknown_rotation' ? unknownCase(c, options) : iidCase(c, options)))
  const failed = results.some((r) => Object.values(r.checks).includes(false))
  return { output: `${canonical({ results, results_sha256: sha256(canonical(results)), schemaVersion: '1' })}\n`, exitCode: failed ? 1 : 0 }
}

export function main([command, flag, value, ...rest], options) {
  try {
    if (command === 'run' && flag === '--request' && value !== undefined && rest.length === 0) {
      let text
      try {
        text = readFileSync(value, 'utf8')
      } catch {
        bad(`入力を読めない: ${JSON.stringify(value)}`)
      }
      const { output, exitCode } = runRequest(text, options)
      process.stdout.write(output)
      process.exitCode = exitCode // process.exit() は呼ばない（パイプへの出力が途中で切れる）
    } else if (command === 'select-holdout' && flag === '--seed' && rest.length === 0) {
      if (!/^[0-9a-f]{64}$/.test(value ?? '')) bad('種が小文字の十六進64桁ではない')
      process.stdout.write(selectHoldout(value))
    } else bad('使い方: run --request <path> | select-holdout --seed <64桁の十六進>')
  } catch (error) {
    if (!(error instanceof InputError)) throw error
    process.stderr.write(`unknown_rotation_nuts_theorem: ${error.message}\n`)
    process.exitCode = 2
  }
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) main(process.argv.slice(2))
