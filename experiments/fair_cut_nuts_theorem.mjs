#!/usr/bin/env node
// 公平切断形ナッツ定理の実装B（Node の標準だけ。一つのファイルで閉じる）。
// 正本: tasks/fair-cut-nuts-theorem-20261125/design-contract.md と adopted-proposal.md（食い違う所は採用案）。
// 進め方は定義どおり: 全部の区画で中点から列を作り、窓ごとに表を数え、L ごとに状態が分かれるかを判定する。
// 厳密な数は BigInt だけで持つ（有理数と Q(√d) の元）。浮動小数点は、証拠になる値にも並べ替えにも使わない。
// JS の Number は、配列と文字列の添字（時刻 t、位置 s、長さ L）にだけ使う。

import { createHash } from 'node:crypto'
import { readFileSync } from 'node:fs'
import { pathToFileURL } from 'node:url'

const NA = 'not_applicable'
const MARKOV = [1, 2, 3, 5, 8]
const MAX_HORIZON = 65536

// ---------- 数 ----------

const abs = (x) => (x < 0n ? -x : x)

export function gcd(a, b) {
  a = abs(a)
  b = abs(b)
  while (b) [a, b] = [b, a % b]
  return a
}

// BigInt の割り算は0へ向けて切り捨てるので、床と天井は自分で直す（b≠0）
export function floorDiv(a, b) {
  const q = a / b
  return a % b !== 0n && (a < 0n) !== (b < 0n) ? q - 1n : q
}

export const ceilDiv = (a, b) => -floorDiv(-a, b)

// 整数の平方根 ⌊√n⌋（n≥0。Newton 法を上から始める）
export function isqrt(n) {
  if (n < 2n) return n
  let x = 1n << BigInt((n.toString(2).length + 1) >> 1)
  for (;;) {
    const y = (x + n / x) >> 1n
    if (y >= x) return x
    x = y
  }
}

const fracJson = (num, den) => {
  const g = gcd(num, den)
  return { den: String(den / g), num: String(num / g) }
}

const fields = new Map()

// Q(√d) の元を {p,q,c} で持つ（値は (p+q√d)/c、c>0、gcd(p,q,c)=1）。d=1 は有理数で、いつも q=0
export function field(d) {
  let F = fields.get(d)
  if (F) return F
  const mk = (p, q, c) => {
    if (c < 0n) [p, q, c] = [-p, -q, -c]
    const g = gcd(gcd(p, q), c)
    return g === 1n ? { p, q, c } : { p: p / g, q: q / g, c: c / g }
  }
  // p+q√d の符号（偏差帯形の Design Contract 10節）
  const signPQ = (p, q) => {
    const sp = p > 0n ? 1 : p < 0n ? -1 : 0
    const sq = q > 0n ? 1 : q < 0n ? -1 : 0
    if (sq === 0) return sp
    if (sp === 0 || sp === sq) return sq
    return p * p > d * q * q ? sp : sq
  }
  // ⌊q√d⌋
  const floorRoot = (q) => (q >= 0n ? isqrt(q * q * d) : -isqrt(q * q * d) - 1n)
  F = {
    d,
    mk,
    zero: { p: 0n, q: 0n, c: 1n },
    one: { p: 1n, q: 0n, c: 1n },
    half: { p: 1n, q: 0n, c: 2n },
    int: (n) => ({ p: BigInt(n), q: 0n, c: 1n }),
    add: (x, y) => mk(x.p * y.c + y.p * x.c, x.q * y.c + y.q * x.c, x.c * y.c),
    sub: (x, y) => mk(x.p * y.c - y.p * x.c, x.q * y.c - y.q * x.c, x.c * y.c),
    mul: (x, y) => mk(x.p * y.p + d * x.q * y.q, x.p * y.q + x.q * y.p, x.c * y.c),
    inv: (x) => mk(x.c * x.p, -x.c * x.q, x.p * x.p - d * x.q * x.q),
    div: (x, y) => F.mul(x, F.inv(y)),
    sign: (x) => signPQ(x.p, x.q),
    // 大小は差の符号で決める
    cmp: (x, y) => signPQ(x.p * y.c - y.p * x.c, x.q * y.c - y.q * x.c),
    eq: (x, y) => x.p === y.p && x.q === y.q && x.c === y.c,
    floor: (x) => floorDiv(x.p + floorRoot(x.q), x.c),
    frac: (x) => F.sub(x, F.int(F.floor(x))),
    key: (x) => `${x.p},${x.q},${x.c}`,
    json: (x) => ({ a: fracJson(x.p, x.c), b: fracJson(x.q, x.c) }),
  }
  fields.set(d, F)
  return F
}

const QQ = field(1n)

// ---------- 正規のJSON ----------

// Python の json.dumps(sort_keys=True, separators=(",", ":")) と同じバイト。
// 値は文字列、真偽、配列、オブジェクトだけ（数値と null を受け取ったら止まる）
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

function parseAlpha(v, where) {
  requireKeys(v, ['a', 'b', 'd'], where)
  const d = integer(v.d, `${where}.d`)
  if (d < 1n) bad(`${where}.d: 1以上ではない`)
  const part = (name) => {
    requireKeys(v[name], ['den', 'num'], `${where}.${name}`)
    const den = integer(v[name].den, `${where}.${name}.den`)
    if (den <= 0n) bad(`${where}.${name}.den: 正ではない`)
    return [integer(v[name].num, `${where}.${name}.num`), den]
  }
  const [an, ad] = part('a')
  const [bn, bd] = part('b')
  if (d === 1n) {
    if (bn !== 0n) bad(`${where}: d=1 で b が0ではない`)
  } else {
    if (bn === 0n) bad(`${where}: d≥2 で b が0`)
    // ponytail: 平方因子は試し割りで調べる（√d 回）。十数桁を超える d を受けるなら、素因数分解に替える
    for (let i = 2n; i * i <= d; i++) if (d % (i * i) === 0n) bad(`${where}.d: 平方因子を持つ`)
  }
  const F = field(d)
  const alpha = F.mk(an * bd, bn * ad, ad * bd)
  if (F.sign(alpha) <= 0 || F.cmp(alpha, F.half) >= 0) bad(`${where}: α が (0,1/2) に無い`)
  return { d, ...alpha }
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
    if (!isObject(c)) bad(`${where}: オブジェクトではない`)
    const out = { family: c.family, label: c.label, split: c.split }
    if (c.family === 'rotation') {
      requireKeys(c, ['family', 'label', 'split', 'alpha', 'n'], where)
      out.alpha = parseAlpha(c.alpha, `${where}.alpha`)
    } else if (c.family === 'iid_control') requireKeys(c, ['family', 'label', 'split', 'n'], where)
    else bad(`${where}.family: 知らない族`)
    const n = integer(c.n, `${where}.n`)
    if (n < 2n || n % 2n !== 0n) bad(`${where}.n: 2以上の偶数ではない`)
    out.n = Number(n) // 添字に使う。計算できる大きさなら、厳密に表せる
    if (typeof c.label !== 'string' || !/^[\x20-\x7e]+$/.test(c.label)) bad(`${where}.label: 空でない印字できるASCIIではない`)
    if (labels.has(c.label)) bad(`${where}.label: 重複`)
    labels.add(c.label)
    if (!['exploration', 'validation', 'holdout'].includes(c.split)) bad(`${where}.split: 知らない値`)
    return out
  })
}

// ---------- 特徴（引数は列だけ。α も x_n も Φ も受け取らない） ----------

// 列 x_0..x_{n-1}（n=2h）から、窓の偏りと、そこから作る特徴を、定義どおりに数える。どの二値列にも値を返す
export function features(history) {
  const n = history.length
  const h = n >> 1
  const x = Array.from(history, (ch) => (ch === '1' ? 1n : 0n))
  let T = 0n // 全体の表の数
  let c20 = 0n // 偶数の時刻の表の数
  let c21 = 0n // 奇数の時刻の表の数
  for (let t = 0; t < n; t++) {
    T += x[t]
    if (t % 2 === 0) c20 += x[t]
    else c21 += x[t]
  }
  // 窓の偏り d(s)=2c(s)−T（0≤s≤h）。c(s) は、窓 [s,s+h) の中の表を、窓ごとに数える
  const d = []
  for (let s = 0; s <= h; s++) {
    let c = 0n
    for (let t = s; t < s + h; t++) c += x[t]
    d.push(2n * c - T)
  }
  const D = d.slice(0, h) // 偏りの並び D_n。d(h) は入れない
  const e = [] // 向かい合う差 e_s=x_{s+h}−x_s
  for (let s = 0; s < h; s++) e.push(x[s + h] - x[s])
  const Z = [] // 偏りが1以下の切れ目の位置の集合 Z_n（s=h は入れない）
  for (let s = 0; s < h; s++) if (abs(D[s]) <= 1n) Z.push(s)
  let run = 1 // 末尾から同じ面が続く個数（x_{n-1} を含む）
  while (run < n && history[n - 1 - run] === history[n - 1]) run++
  return { B: history[n - 1], T, c20, c21, d, D, e, Z, sStar: Z.length ? Z[0] : -1, signs: D.map((v) => (v > 0n ? '+' : v < 0n ? '-' : '0')), run }
}

// 予測ごとの区分の鍵。表を持つ予測の鍵は、そのまま出力の key になる。
// 表を持たない予測の鍵は出力に出ない。座標の区切りは "|"、並びの要素の区切りは ","
export function predictorKeys(history, f = features(history)) {
  const n = history.length
  const { B } = f
  const D = f.D.join(',')
  const keys = { none: '', face: `B=${B}`, count: `c=${f.T}`, count_face: `c=${f.T}|B=${B}`, run: `B=${B}|r=${f.run}` }
  for (const k of MARKOV) if (k <= n) keys[`markov_${k}`] = history.slice(n - k)
  keys.BV = `B=${B}|c20=${f.c20}|c21=${f.c21}`
  keys.C = D
  keys.BC = `${B}|${D}`
  keys.BVC = `${B}|${f.c20}|${f.c21}|${D}`
  keys.BZ = `${B}|${f.Z.join(',')}`
  keys.BS = `${B}|${f.sStar}`
  keys.BG = `${B}|${f.signs.join(',')}`
  keys.full_history = history
  return keys
}

const WITH_TABLE = (name) => !['C', 'BC', 'BVC', 'BZ', 'BS', 'BG', 'full_history'].includes(name)
const comparisonOrder = (n) => ['none', 'face', 'count', 'count_face', 'run', ...MARKOV.filter((k) => k <= n).map((k) => `markov_${k}`), 'BV']

// 区分ごとに、重み w と、次が表の重み w1 を足す
export function tally(tables, keys, w, w1, add) {
  for (const name in keys) {
    const table = (tables[name] ??= new Map())
    const entry = table.get(keys[name])
    if (entry) {
      entry[0] = add(entry[0], w)
      entry[1] = add(entry[1], w1)
    } else table.set(keys[name], [w, w1])
  }
}

// 区分の表（鍵 → [w, w1]）から、Brier risk Σ w1(w−w1)/w と、鍵のバイトの昇順の行を作る
function predictor(F, buckets, json, withTable) {
  let risk = F.zero
  const table = [...buckets.keys()].sort().map((key) => {
    const [w, w1] = buckets.get(key)
    risk = F.add(risk, F.div(F.mul(w1, F.sub(w, w1)), w))
    return withTable ? { key, p: json(F.div(w1, w)), w: json(w) } : null
  })
  const out = { brier: json(risk), classes: String(table.length) }
  if (withTable) out.table = table
  return { risk, out }
}

// ---------- 回転コイン族: 方法E（定義からの全列挙） ----------

// 区切り frac(−tα) と frac(1/2−tα)（from≤t<to）を、厳密な比較で昇順に並べ、重なる点を一つにする
export function cuts(F, alpha, from, to) {
  const points = []
  for (let t = from; t < to; t++) {
    const turn = F.mul(F.int(t), alpha)
    points.push(F.frac(F.sub(F.zero, turn)), F.frac(F.sub(F.half, turn)))
  }
  points.sort(F.cmp)
  return points.filter((x, i) => i === 0 || !F.eq(x, points[i - 1]))
}

// 区切りの間の半開の区画 [lo,hi)。最後の区画は1まで
const intervals = (F, points) => points.map((lo, i) => ({ lo, hi: i + 1 < points.length ? points[i + 1] : F.one }))

// 定義 x_t = 1{frac(Φ+tα) ≥ 1/2} で x_0..x_{len-1} を作る
function coinsAt(F, phi, alpha, len) {
  let out = ''
  for (let t = 0; t < len; t++) out += F.cmp(F.frac(F.add(phi, F.mul(F.int(t), alpha))), F.half) >= 0 ? '1' : '0'
  return out
}

// P_len の全部の区画で、中点から定義どおりに x_0..x_{len-1} を作る
export function enumerate(F, alpha, len) {
  return intervals(F, cuts(F, alpha, 0, len)).map(({ lo, hi }) => {
    const mid = F.mul(F.add(lo, hi), F.half)
    return { lo, hi, mid, x: coinsAt(F, mid, alpha, len) }
  })
}

// 長さ L の未来の区切りが、状態（P_n の区画）を全部分けるか。
// 内側に区切りを持たない状態のどの二つも、未来の区切りが作る同じ弧に入らないとき、分ける（偏差帯形の定理の R4 の補題）
export function separates(F, alpha, n, L, states) {
  const points = cuts(F, alpha, n, n + L)
  const used = new Set()
  for (const { lo, hi } of states) {
    let a = 0 // lo 以下の区切りの数
    let b = points.length
    while (a < b) {
      const m = (a + b) >> 1
      if (F.cmp(points[m], lo) <= 0) a = m + 1
      else b = m
    }
    if (a < points.length && F.cmp(points[a], hi) < 0) continue // 内側に区切りがある
    const arc = (a + points.length - 1) % points.length // 最初の区切りより前は、円周をまたぐ最後の弧
    if (used.has(arc)) return false
    used.add(arc)
  }
  return true
}

// 状態ごとの、長さ L の未来 (x_n..x_{n+L-1}) の条件付き分布（全列挙）。同じ分布は同じ文字列になる
export function futureLaws(F, alpha, n, L) {
  const states = new Map()
  for (const { lo, hi, x } of enumerate(F, alpha, n + L)) {
    const history = x.slice(0, n)
    const future = x.slice(n)
    const w = F.sub(hi, lo)
    const s = states.get(history) ?? { w: F.zero, futures: new Map() }
    states.set(history, s)
    s.w = F.add(s.w, w)
    s.futures.set(future, F.add(s.futures.get(future) ?? F.zero, w))
  }
  return [...states.values()].map((s) => [...s.futures].map(([future, w]) => `${future}:${F.key(F.div(w, s.w))}`).sort().join(' '))
}

// ---------- 回転コイン族: 方法F（閉じた式と別の計算。α と n だけから作り、列挙の結果を使わない） ----------

// ω_h=frac(hα) と η_h=‖hα‖
function halfTurn(F, alpha, h) {
  const omega = F.frac(F.mul(F.int(h), alpha))
  return { omega, eta: F.cmp(omega, F.half) <= 0 ? omega : F.sub(F.one, omega) }
}

// 区切りの集合 P_h とすき間。二倍の円の点 frac(−tβ) を半分にした点と、それに 1/2 を足した点で作る
export function gapOf(alpha, h) {
  const F = field(alpha.d)
  const beta = F.mul(F.int(2), alpha)
  const { eta } = halfTurn(F, alpha, h)
  let doubled = []
  for (let t = 0; t < h; t++) doubled.push(F.frac(F.sub(F.zero, F.mul(F.int(t), beta))))
  doubled.sort(F.cmp)
  doubled = doubled.filter((y, i) => i === 0 || !F.eq(y, doubled[i - 1]))
  const points = [...doubled.map((y) => F.mul(y, F.half)), ...doubled.map((y) => F.add(F.mul(y, F.half), F.half))]
  let maxGap = F.zero
  let longGaps = 0n
  let zeroProbability = F.zero
  points.forEach((x, i) => {
    const g = F.sub(i + 1 < points.length ? points[i + 1] : F.one, x)
    if (F.cmp(g, maxGap) > 0) maxGap = g
    if (F.cmp(g, eta) > 0) {
      longGaps++
      zeroProbability = F.add(zeroProbability, F.sub(g, eta))
    }
  })
  return { points: BigInt(points.length), maxGap, longGaps, zeroProbability, condition: F.cmp(maxGap, eta) <= 0 }
}

// R_H(n) の閉じた式。二倍の円の閾値 τ_j=1−frac(jβ) で、偏差帯形の定理の R5 の3（ab/(a+b)）
function fullHistoryClosed(F, beta, n) {
  const tau = (j) => F.sub(F.one, F.frac(F.mul(F.int(j), beta)))
  const target = tau(n)
  if (F.eq(target, F.one)) return F.zero
  let below = F.zero
  let above = F.one
  for (let j = 1; j < n; j++) {
    const t = tau(j)
    const side = F.cmp(t, target)
    if (side === 0) return F.zero
    if (side < 0 && F.cmp(t, below) > 0) below = t
    if (side > 0 && F.cmp(t, above) < 0) above = t
  }
  const a = F.sub(target, below)
  const b = F.sub(above, target)
  return F.div(F.mul(a, b), F.add(a, b))
}

// 方法Fの全部。gapH は、check が形だけでないことを確かめる test だけが渡す
export function closedSide(alpha, n, gapH = n >> 1) {
  const F = field(alpha.d)
  const h = n >> 1
  const N = BigInt(n)
  const H = BigInt(h)
  const irrational = alpha.d !== 1n
  const beta = F.mul(F.int(2), alpha)
  const { omega, eta } = halfTurn(F, alpha, h)
  const gap = gapOf(alpha, gapH)
  const mu = gap.longGaps
  const histories = irrational || N < beta.c ? 2n * N : 2n * beta.c // 2min(n,q_β)
  const inverse = F.inv(beta)
  return {
    beta,
    omega,
    eta,
    irrational,
    qBeta: beta.c,
    gap,
    histories,
    classesC: histories - mu + (mu >= 1n ? 1n : 0n),
    classesBC: histories - mu + (mu >= 2n ? 2n : 0n),
    face: F.mul(beta, F.sub(F.one, beta)),
    fullHistory: fullHistoryClosed(F, beta, n),
    halfTurnIsInteger: F.sign(omega) === 0,
    // 最初の一周（F4 の4）。hα そのものを 1/2 と比べる
    firstTurnApplies: F.cmp(F.mul(F.int(H), alpha), F.half) <= 0,
    firstTurnShort: F.cmp(F.mul(F.int(2n * H - 1n), alpha), F.half) < 0,
    firstTurnZero: F.sub(F.one, F.mul(F.int(4n * H - 2n), alpha)),
    // 有理数で h≥q_β（F4 の5）
    fullPeriodApplies: !irrational && H >= beta.c,
    divides: !irrational && H % alpha.c === 0n,
    // 連の長さの基準に狭義に勝つ条件（F7 の3）
    runStrict: F.sign(F.frac(inverse)) !== 0 && N >= 2n * F.floor(inverse) + 1n,
    // 周期ネックレスの条件（値で決める）
    cyclic: !irrational && alpha.p === 1n && alpha.c % 4n === 0n && N === alpha.c,
  }
}

// 弧の規則（F2）。A+、A− を −sα だけ回して、Φ（区画の左端と中点）と比べる
function arcRuleHolds(F, alpha, h, cells, swap) {
  const { omega, eta } = halfTurn(F, alpha, h)
  const small = F.cmp(omega, F.half) <= 0
  let plus = small ? F.sub(F.half, eta) : F.zero // A+ の左端
  let minus = small ? F.sub(F.one, eta) : F.half // A− の左端
  if (swap) [plus, minus] = [minus, plus]
  const rotated = (start) =>
    Array.from({ length: h }, (_, s) => {
      const lo = F.frac(F.sub(start, F.mul(F.int(s), alpha)))
      const hi = F.add(lo, eta)
      const wraps = F.cmp(hi, F.one) > 0
      return { lo, hi: wraps ? F.sub(hi, F.one) : hi, wraps }
    })
  // 半開の弧 [lo,lo+η)（円周をまたぐことがある）
  const inside = (arc, phi) => (arc.wraps ? F.cmp(arc.lo, phi) <= 0 || F.cmp(phi, arc.hi) < 0 : F.cmp(arc.lo, phi) <= 0 && F.cmp(phi, arc.hi) < 0)
  const arcsPlus = rotated(plus)
  const arcsMinus = rotated(minus)
  for (const { lo, mid, x } of cells)
    for (const phi of [lo, mid])
      for (let s = 0; s < h; s++) {
        const predicted = inside(arcsPlus[s], phi) ? 1 : inside(arcsMinus[s], phi) ? -1 : 0
        if (predicted !== (x[s + h] === '1' ? 1 : 0) - (x[s] === '1' ? 1 : 0)) return false
      }
  return true
}

// F9 の対応（周期ネックレスの条件 n=4k の列について）。Z_n がちょうど一つの位置で、
// 観測した一周期を円環にして求めた公平な窓の始まり二つを 2k で割った余りに等しく、e_s=1−2x_s
export function fingerprintHolds(history, f = features(history)) {
  const n = history.length
  const h = n >> 1
  const k = BigInt(n) / 4n
  // 長さ 2k=h の窓で表が k 個のものの始まりを、窓ごとに数えて全部求める
  // ponytail: 一件で O(n³)（n=800 で5秒ほど）。n が数千になるなら、始まりを一つ進めるごとの差分の更新に替える
  const starts = []
  for (let u = 0; u < n; u++) {
    let ones = 0n
    for (let i = 0; i < h; i++) if (history[(u + i) % n] === '1') ones++
    if (ones === k) starts.push(u)
  }
  if (f.Z.length !== 1 || starts.length !== 2 || starts.some((u) => u % h !== f.Z[0])) return false
  for (let s = 0; s < h; s++) if (f.e[s] !== (history[s] === '1' ? -1n : 1n)) return false
  return true
}

// ---------- 回転コイン族の一件 ----------

// opt は test だけが渡す: maxHorizon（探す範囲）、closedAlpha（方法Fに渡す別の α。同じ d）、gapH、swapArcs
function rotationCase(c, opt = {}) {
  const { alpha, n } = c
  const h = n >> 1
  const k = BigInt(n) / 4n // 周期ネックレスの条件（n=4k）のときだけ使う
  const F = field(alpha.d)
  const json = F.json
  const irrational = alpha.d !== 1n
  const cf = closedSide(opt.closedAlpha ?? alpha, n, opt.gapH)
  const mu = cf.gap.longGaps

  // 方法E: 列ごとの重み w と、次が表の重み w1
  const cells = enumerate(F, alpha, n + 1)
  const rows = new Map()
  let total = F.zero
  for (const { lo, hi, x } of cells) {
    const history = x.slice(0, n)
    const w = F.sub(hi, lo)
    const r = rows.get(history) ?? { w: F.zero, w1: F.zero }
    rows.set(history, { w: F.add(r.w, w), w1: x[n] === '1' ? F.add(r.w1, w) : r.w1 })
    total = F.add(total, w)
  }

  const tables = {}
  const alone = {} // Z_n だけ、s* だけの区分（B を足さない）
  const tableRows = []
  const nonzero = new Set()
  let nonzeroCount = 0
  let zeroHistories = 0n
  let zeroProbability = F.zero
  let complementOk = true
  let biasOk = true
  let squaresOk = true
  let fingerprintOk = true
  for (const history of [...rows.keys()].sort()) {
    const { w, w1 } = rows.get(history)
    const f = features(history)
    const keys = predictorKeys(history, f)
    tally(tables, keys, w, w1, F.add)
    tally(alone, { Z: f.Z.join(','), S: String(f.sStar) }, w, w1, F.add)
    tableRows.push({ B: f.B, D: f.D.map(String), history, p: json(F.div(w1, w)), w: json(w) })

    const zero = f.D.every((v) => v === 0n)
    if (zero) {
      zeroHistories++
      zeroProbability = F.add(zeroProbability, w)
    } else {
      nonzeroCount++
      nonzero.add(keys.C)
    }
    if (zero !== (history.slice(0, h) === history.slice(h))) squaresOk = false

    const complement = rows.get(Array.from(history, (ch) => (ch === '1' ? '0' : '1')).join(''))
    if (!complement || !F.eq(complement.w, w)) complementOk = false

    // F1: d(h)=−d(0)、d(s+1)−d(s)=2e_s、e から作り直した d(s)、偶奇、Z_n が空でない
    let left = 0n // Σ_{j<s} e_j
    let right = f.e.reduce((sum, v) => sum + v, 0n) // Σ_{j≥s} e_j
    if (f.d[h] !== -f.d[0] || f.Z.length === 0) biasOk = false
    for (let s = 0; s < h; s++) {
      if (f.d[s + 1] - f.d[s] !== 2n * f.e[s] || left - right !== f.d[s]) biasOk = false
      left += f.e[s]
      right -= f.e[s]
    }
    if (f.d.some((v) => (v - f.T) % 2n !== 0n)) biasOk = false

    if (cf.cyclic && !fingerprintHolds(history, f)) fingerprintOk = false
  }

  const R = {}
  const predictors = {}
  for (const name in tables) {
    const { risk, out } = predictor(F, tables[name], json, WITH_TABLE(name))
    R[name] = risk
    predictors[name] = out
  }
  const RH = R.full_history
  const E = { histories: BigInt(rows.size), classesC: BigInt(tables.C.size), classesBC: BigInt(tables.BC.size) }
  const halves = (table) => [...table.values()].every(([w, w1]) => F.eq(F.add(w1, w1), w))
  const nonDecreasing = (...xs) => xs.every((x, i) => i === 0 || F.cmp(xs[i - 1], x) <= 0)
  const isZero = (x) => F.sign(x) === 0

  // 状態を分ける未来の長さ。L=2,4,8,… ごとに、定義どおりに判定する
  const states = intervals(F, cuts(F, alpha, 0, n))
  const horizonApplies = !irrational || n <= 160
  let horizon = null
  if (horizonApplies) for (let L = 2; L <= (opt.maxHorizon ?? MAX_HORIZON) && horizon === null; L *= 2) if (separates(F, alpha, n, L, states)) horizon = L
  const lawsApply = n <= 21 && horizon !== null && horizon <= 1024
  // L と L/2 を、別々に全列挙する
  const allLawsDiffer = (L) => {
    const laws = futureLaws(F, alpha, n, L)
    return new Set(laws).size === laws.length
  }

  const checks = {
    total_probability_is_one: F.eq(total, F.one),
    history_count_matches: E.histories === cf.histories,
    complement_symmetry: complementOk && halves(alone.Z) && halves(alone.S),
    bias_definition_consistent: biasOk,
    arc_rule_matches: arcRuleHolds(F, alpha, h, cells, opt.swapArcs),
    nonzero_bias_determines_history: nonzero.size === nonzeroCount,
    zero_histories_are_squares: squaresOk,
    zero_probability_closed_form: F.eq(zeroProbability, cf.gap.zeroProbability) && zeroHistories === mu && mu % 2n === 0n,
    class_counts_match: E.classesC === cf.classesC && E.classesBC === cf.classesBC,
    gap_condition_matches_bijection:
      [mu === 0n, zeroHistories === 0n, E.classesC === E.histories].every((v) => v === cf.gap.condition) && (E.classesBC === E.histories) === (mu <= 2n),
    first_turn_formula: cf.firstTurnApplies ? (cf.firstTurnShort ? mu === 2n && F.eq(cf.gap.zeroProbability, cf.firstTurnZero) : mu === 0n) : NA,
    rational_full_period_dichotomy: cf.fullPeriodApplies ? (mu === 0n) === !cf.divides && (!cf.divides || E.classesC === 1n) : NA,
    face_risk_closed_form: F.eq(R.face, cf.face),
    full_history_risk_closed_form: F.eq(RH, cf.fullHistory),
    state_risk_equals_full_history: mu <= 2n ? F.eq(R.BC, RH) && F.eq(R.BVC, RH) && (mu !== 0n || F.eq(R.C, RH)) : NA,
    strict_over_face_matches_theorem: (F.cmp(R.BC, R.face) < 0) === !cf.halfTurnIsInteger,
    strict_over_run_matches_theorem: mu <= 2n ? (F.cmp(R.BC, R.run) < 0) === cf.runStrict : NA,
    no_predictor_beats_full_history: Object.values(R).every((x) => F.cmp(x, RH) >= 0),
    coarse_chain_holds: nonDecreasing(RH, R.BC, R.BZ, R.BS, R.face) && nonDecreasing(R.BC, R.BG, R.face) && nonDecreasing(R.BVC, R.BC) && nonDecreasing(R.BVC, R.BV, R.face),
    future_partition_separates_states: horizonApplies ? horizon !== null : NA,
    future_laws_brute_force_agrees: lawsApply ? allLawsDiffer(horizon) && (horizon < 4 || !allLawsDiffer(horizon >> 1)) : NA,
    cyclic_reproduction: cf.cyclic
      ? E.histories === 4n * k && F.eq(R.face, F.mk(2n * k - 1n, 0n, 4n * k * k)) && [R.BZ, R.BS, R.C, R.BC, R.run, RH].every(isZero) && F.eq(R.BV, R.face)
      : NA,
    cyclic_fingerprint_correspondence: cf.cyclic ? fingerprintOk : NA,
  }

  const difference = (x, y) => {
    const gap = F.sub(x, y)
    return { gap: json(gap), strict: F.sign(gap) > 0 }
  }
  return {
    ablation: [
      ['C_after_B', R.face, R.BC],
      ['V_after_B', R.face, R.BV],
      ['C_after_BV', R.BV, R.BVC],
      ['V_after_BC', R.BC, R.BVC],
    ].map(([name, x, y]) => ({ name, ...difference(x, y) })),
    alpha: { ...json(alpha), d: String(alpha.d) },
    checks,
    closed_forms: { classes_BC: String(cf.classesBC), classes_C: String(cf.classesC), face: json(cf.face), full_history: json(cf.fullHistory), histories: String(cf.histories) },
    coarse: ['BZ', 'BS', 'BG'].map((feature) => {
      const overFace = F.sub(R.face, R[feature])
      const toFull = F.sub(R[feature], RH)
      return { equals_full: isZero(toFull), feature, gap_over_face: json(overFace), gap_to_full: json(toFull), strict_over_face: F.sign(overFace) > 0 }
    }),
    comparisons: comparisonOrder(n).map((baseline) => ({ baseline, ...difference(R[baseline], R.BC) })),
    derived: { beta: json(cf.beta), eta: json(cf.eta), h: String(h), irrational: cf.irrational, omega: json(cf.omega), q_beta: cf.irrational ? 'infinite' : String(cf.qBeta) },
    enumeration: {
      classes_BC: String(E.classesBC),
      classes_C: String(E.classesC),
      histories: String(E.histories),
      total_probability: json(total),
      zero_histories: String(zeroHistories),
      zero_probability: json(zeroProbability),
    },
    family: c.family,
    gap: {
      condition: cf.gap.condition,
      long_gaps: String(mu),
      max_gap: json(cf.gap.maxGap),
      points: String(cf.gap.points),
      zero_probability: json(cf.gap.zeroProbability),
    },
    label: c.label,
    minimality: { horizon: !horizonApplies ? 'not_computed' : horizon === null ? 'not_found' : String(horizon) },
    n: String(n),
    predictors,
    split: c.split,
    state: { table: n <= 34 ? tableRows : [], table_inline: n <= 34, table_sha256: sha256(canonical(tableRows)) },
  }
}

// ---------- 負の対照（独立な公平コイン） ----------

// 長さ n の全ての列（文字列）と次の一回2通りを、同じ重みの原子として数える。
// keysOf に渡すのは列 x_0..x_{n-1} だけで、x_n は渡さない
function iidTables(n, keysOf) {
  const tables = {}
  let atoms = 0n
  for (let i = 0; i < 2 ** n; i++) {
    const keys = keysOf(i.toString(2).padStart(n, '0'))
    for (const next of [0n, 1n]) {
      atoms++
      tally(tables, keys, 1n, next, (x, y) => x + y)
    }
  }
  return { atoms, tables }
}

// 区分ごとに、次が表の原子がちょうど半分かを整数で確かめる。risk は分数
export function iidPredictors({ atoms, tables }) {
  const predictors = {}
  for (const name in tables) {
    let risk = QQ.zero
    let allHalf = true
    for (const [w, w1] of tables[name].values()) {
      if (2n * w1 !== w) allHalf = false
      risk = QQ.add(risk, QQ.mk(w1 * (w - w1), 0n, w * atoms))
    }
    predictors[name] = { all_half: allHalf, brier: fracJson(risk.p, risk.c), classes: String(tables[name].size) }
  }
  return predictors
}

// 負の対照の五つの check。bisectionOk は、全ての二値列で調べた F1 の2
export function iidChecks(n, { atoms, tables }, predictors, bisectionOk) {
  const h = BigInt(n) / 2n
  const all = Object.values(predictors)
  return {
    all_prefixes_kept: atoms === 2n ** BigInt(n + 1),
    every_bucket_exactly_half: all.every((p) => p.all_half),
    every_risk_is_quarter: all.every((p) => p.brier.num === '1' && p.brier.den === '4'),
    iid_class_counts_match: BigInt(tables.C.size) === 3n ** h && BigInt(tables.BC.size) === 4n * 3n ** (h - 1n),
    necklace_bisection_exists: bisectionOk,
  }
}

function iidCase(c) {
  const { n } = c
  let bisectionOk = true
  const counted = iidTables(n, (history) => {
    const f = features(history)
    // F1 の2: Z_n が空でない。T が偶数なら d(s)=0 となる s（0≤s<h）がある
    if (f.Z.length === 0 || (f.T % 2n === 0n && !f.D.includes(0n))) bisectionOk = false
    const { none, ...keys } = predictorKeys(history, f)
    return keys
  })
  const predictors = iidPredictors(counted)
  return { atoms: String(counted.atoms), checks: iidChecks(n, counted, predictors, bisectionOk), family: c.family, label: c.label, n: String(n), predictors, split: c.split }
}

// ---------- 封印の後に選ぶ条件（Design Contract 9.4節と、採用案の「設計の変更」） ----------

// 採用案が候補から除いた八件: 偏差帯形の holdout と同じ三件と、validation の rot-cyc:k=48 と同じ回転数 (p,q)=(1,192) の五件
const EXCLUDED_LABELS = new Set(['rot-irr:d=95:c=4:n=42', 'rot-irr:d=34:c=5:n=78', 'rot-irr:d=149:c=3:n=314'])
const EXCLUDED_CYCLE_K = [104n, 115n, 116n, 119n, 130n, 139n, 161n, 164n, 184n] // 過去の holdout で使った k

// 層ごとの [名前, 件数, 候補]。候補は入力と同じ形の条件。層の不等式は整数だけで調べる
export function holdoutStrata() {
  const split = 'holdout'
  const rational = (num, den) => fracJson(num, den)
  const rotation = (label, alpha, n) => ({ alpha, family: 'rotation', label, n: String(n), split })
  const keep = (list) => list.filter((c) => !EXCLUDED_LABELS.has(c.label))

  // rot-irr の族: α=(√d−f)/c、f=⌊√d⌋、α≥1/20
  const family = []
  for (let d = 10n; d <= 199n; d++) {
    if (d === 14n) continue
    let squarefree = true
    for (let i = 2n; i * i <= d; i++) if (d % (i * i) === 0n) squarefree = false
    if (!squarefree) continue
    const f = isqrt(d)
    for (let c = 2n; c <= 5n; c++) if (400n * d >= (c + 20n * f) ** 2n) family.push({ d, c, f })
  }
  const irrational = (from, to, belongs) => {
    const out = []
    for (const { d, c, f } of family)
      for (let n = from; n <= to; n += 2n)
        if (belongs(d, c, f, n)) out.push(rotation(`rot-irr:d=${d}:c=${c}:n=${n}`, { a: rational(-f, c), b: rational(1n, c), d: String(d) }, n))
    return keep(out)
  }
  const halfTurnBelow = (d, c, f, n) => 4n * (n - 1n) ** 2n * d < (c + 2n * (n - 1n) * f) ** 2n // (n−1)α<1/2
  const halfTurnAbove = (d, c, f, n) => 4n * (n - 1n) ** 2n * d > (c + 2n * (n - 1n) * f) ** 2n // (n−1)α>1/2
  const fullTurnBelow = (d, c, f, n) => n ** 2n * d < (c + n * f) ** 2n // nα<1
  const fullTurnAbove = (d, c, f, n) => n ** 2n * d > (c + n * f) ** 2n // nα>1

  const cyclic = []
  for (let k = 100n; k <= 199n; k++) if (!EXCLUDED_CYCLE_K.includes(k)) cyclic.push(rotation(`rot-cyc:k=${k}`, { a: rational(1n, 4n * k), b: rational(0n, 1n), d: '1' }, 4n * k))

  // 有理数の層。nsEven と nsOdd は、分母が偶数・奇数のときの観測の数
  const rationals = (nsEven, nsOdd, drop = () => false) => {
    const out = []
    for (let q = 100n; q <= 300n; q++)
      for (let p = 1n; 2n * p < q; p++) {
        if (gcd(p, q) !== 1n || (p === 1n && q === 192n)) continue
        for (const n of q % 2n === 0n ? nsEven(q) : nsOdd(q)) if (!drop(p, q, n)) out.push(rotation(`rot-rat:p=${p}:q=${q}:n=${n}`, { a: rational(p, q), b: rational(0n, 1n), d: '1' }, n))
      }
    return out
  }
  const isCyclic = (p, q, n) => p === 1n && q % 4n === 0n && n === q // 周期ネックレスの条件は fc-cyc が受け持つ

  return [
    // n≥20 では nα≥1 なので、最初の二つの層は n≤18 にしか候補が無い
    ['fc-irr-first-false', 2, irrational(4n, 64n, halfTurnBelow)],
    ['fc-irr-first-true', 2, irrational(4n, 64n, (...a) => halfTurnAbove(...a) && fullTurnBelow(...a))],
    ['fc-irr-small', 3, irrational(4n, 64n, fullTurnAbove)],
    ['fc-irr-medium', 3, irrational(66n, 160n, () => true)],
    ['fc-irr-large', 2, irrational(162n, 400n, () => true)],
    ['fc-cyc', 2, cyclic],
    ['fc-rat-const', 2, rationals((q) => [2n * q], (q) => [2n * q, 4n * q])],
    ['fc-rat-full', 3, rationals((q) => [q, q + 2n, 2n * q + 2n], (q) => [2n * q + 2n, 2n * q + 4n], isCyclic)],
    ['fc-rat-short', 2, rationals((q) => [2n * (q / 8n), 2n * (q / 4n) - 2n], (q) => [q - 1n, 2n * q - 2n])],
    ['iid-fc', 1, [18, 20].map((n) => ({ family: 'iid_control', label: `iid-fc:n=${n}`, n: String(n), split }))],
  ]
}

// 層ごとに、sha256(seed + ":" + ラベル) の十六進の文字列が小さい順に、決めた件数をとる。同じハッシュならラベルの昇順
export function selectHoldout(seed) {
  const cases = []
  for (const [, count, candidates] of holdoutStrata()) {
    const ranked = candidates.map((c) => [sha256(`${seed}:${c.label}`), c.label, c])
    ranked.sort((x, y) => (x[0] < y[0] ? -1 : x[0] > y[0] ? 1 : x[1] < y[1] ? -1 : x[1] > y[1] ? 1 : 0))
    for (const [, , c] of ranked.slice(0, count)) cases.push(c)
  }
  return `${canonical({ cases, schemaVersion: '1' })}\n`
}

// ---------- コマンド ----------

// 全ての条件を先に検査してから計算する。終了コードは、false の check があれば1、無ければ0
export function runRequest(text, opt) {
  const results = parseRequest(text).map((c) => (c.family === 'rotation' ? rotationCase(c, opt) : iidCase(c)))
  const failed = results.some((r) => Object.values(r.checks).includes(false))
  return { output: `${canonical({ results, results_sha256: sha256(canonical(results)), schemaVersion: '1' })}\n`, exitCode: failed ? 1 : 0 }
}

// コマンドの引数から、標準出力、標準エラー、終了コードを作る。opt は test だけが渡す
export function cli([command, flag, value, ...rest], opt) {
  try {
    if (command === 'run' && flag === '--request' && value !== undefined && rest.length === 0) {
      let text
      try {
        text = readFileSync(value, 'utf8')
      } catch {
        bad(`入力を読めない: ${JSON.stringify(value)}`)
      }
      const { output, exitCode } = runRequest(text, opt)
      return { stdout: output, stderr: '', exitCode }
    }
    if (command === 'select-holdout' && flag === '--seed' && rest.length === 0) {
      if (!/^[0-9a-f]{64}$/.test(value ?? '')) bad('種が小文字の十六進64桁ではない')
      return { stdout: selectHoldout(value), stderr: '', exitCode: 0 }
    }
    bad('使い方: run --request <path> | select-holdout --seed <64桁の十六進>')
  } catch (error) {
    if (!(error instanceof InputError)) throw error
    return { stdout: '', stderr: `fair_cut_nuts_theorem: ${error.message}\n`, exitCode: 2 }
  }
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const { stdout, stderr, exitCode } = cli(process.argv.slice(2))
  process.stderr.write(stderr)
  process.stdout.write(stdout)
  process.exitCode = exitCode // process.exit() は呼ばない（パイプへの出力が途中で切れる）
}
