#!/usr/bin/env node
// ネックレス前提形ナッツ定理の実装B（Node の標準だけ）。
// 正本: tasks/necklace-premise-nuts-theorem-20261125/design-contract.md と adopted-proposal.md。
// 進め方は、提案Bの4節の表の「実装B」の列（定義どおり）:
//   語は文字列で持ち、窓は一つずつずらして数える。ずれ C までの語は左へ一個ずつ伸ばし、先頭 n 個の集合は、
//   長さ n の語ごとに、伸ばせる長さの最大を深さ優先で求める。回転の語は、全部の区画で中点から定義を評価する。
//   一様な傾きは、候補の語ごとに半平面を長方形に当て直し、面積を三角形に分けて求める。
// 厳密な数は BigInt の既約分数と、その組（a+b√d）。浮動小数点は使わない。玉の数え上げと添字だけ、通常の整数。

import { createHash } from 'node:crypto'
import { readFileSync } from 'node:fs'
import { pathToFileURL } from 'node:url'

const NA = 'not_applicable'
const MARKOV = [2, 4, 7]
const SPLITS = ['exploration', 'validation', 'holdout']
const IID_MAX_N = 20
const WORDS_MAX_M = { 1: 104, 2: 24, 3: 20 }
const ROTATION_MAX_N = 1200
const UNIFORM_MAX_N = 40
const ROTATION_TABLE_MAX_N = 34
const UNIFORM_TABLE_MAX_N = 8

// ---------- 数 ----------

const abs = (x) => (x < 0n ? -x : x)

export function gcd(a, b) {
  a = abs(a)
  b = abs(b)
  while (b) {
    const t = a % b
    a = b
    b = t
  }
  return a
}

// BigInt の割り算は0へ向けて切り捨てるので、床は自分で直す（b≠0）
export function floorDiv(a, b) {
  const q = a / b
  return a % b !== 0n && (a < 0n) !== (b < 0n) ? q - 1n : q
}

// 整数の平方根（切り捨て）。上から Newton 法で下りる
export function isqrt(n) {
  if (n < 0n) throw new RangeError('負の数の平方根')
  if (n < 2n) return n
  let x = 1n << BigInt((n.toString(2).length + 1) >> 1)
  for (;;) {
    const y = (x + n / x) >> 1n
    if (y >= x) return x
    x = y
  }
}

// 分数は {n,d}（既約、分母は正）。0 は {0,1}
export function Q(n, d = 1n) {
  if (d === 0n) throw new RangeError('分母が0の分数')
  if (d < 0n) {
    n = -n
    d = -d
  }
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

const int = (k) => Q(BigInt(k))
// 玉の数え上げに使う、負でない通常の整数の、切り捨ての割り算
const quotient = (a, b) => (a - (a % b)) / b
const ZERO = Q(0n)
const ONE = Q(1n)
const HALF = Q(1n, 2n)
const QUARTER = Q(1n, 4n)

export const fracJson = (x) => ({ den: String(x.d), num: String(x.n) })

// Q(√d) の元は {a,b}（値は a+b√d。a,b は分数）。d=1 のときは、いつも b=0
export function field(d) {
  const D = Q(d)
  const el = (a, b = ZERO) => ({ a, b })
  const sign = (x) => {
    const sa = x.a.n > 0n ? 1 : x.a.n < 0n ? -1 : 0
    const sb = x.b.n > 0n ? 1 : x.b.n < 0n ? -1 : 0
    if (sb === 0) return sa
    if (sa === 0 || sa === sb) return sb
    // 符号が違うときは、a² と d·b² を比べる
    return (x.a.n * x.b.d) ** 2n > d * (x.b.n * x.a.d) ** 2n ? sa : sb
  }
  // 通分して (A+B√d)/C とし、⌊B√d⌋ を整数の平方根で求める
  const floor = (x) => {
    const C = (x.a.d / gcd(x.a.d, x.b.d)) * x.b.d
    const A = x.a.n * (C / x.a.d)
    const B = x.b.n * (C / x.b.d)
    const root = B === 0n ? 0n : B > 0n ? isqrt(B * B * d) : -isqrt(B * B * d) - 1n
    return floorDiv(A + root, C)
  }
  const F = {
    d,
    el,
    sign,
    floor,
    add: (x, y) => el(add(x.a, y.a), add(x.b, y.b)),
    sub: (x, y) => el(sub(x.a, y.a), sub(x.b, y.b)),
    scale: (x, k) => el(mul(x.a, k), mul(x.b, k)),
    mul: (x, y) => el(add(mul(x.a, y.a), mul(D, mul(x.b, y.b))), add(mul(x.a, y.b), mul(x.b, y.a))),
    inv: (x) => {
      const norm = sub(mul(x.a, x.a), mul(D, mul(x.b, x.b)))
      return el(div(x.a, norm), div(sub(ZERO, x.b), norm))
    },
    div: (x, y) => F.mul(x, F.inv(y)),
    cmp: (x, y) => sign(F.sub(x, y)),
    eq: (x, y) => eq(x.a, y.a) && eq(x.b, y.b),
    ceil: (x) => -floor(F.scale(x, int(-1))),
    frac: (x) => F.sub(x, el(Q(floor(x)))),
    json: (x) => ({ a: fracJson(x.a), b: fracJson(x.b) }),
  }
  return F
}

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

const byKey = (x, y) => (x[0] < y[0] ? -1 : x[0] > y[0] ? 1 : 0)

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

// 1 から max までの整数を、通常の整数で返す
function count(v, max, where) {
  const k = integer(v, where)
  if (k < 1n || k > BigInt(max)) bad(`${where}: 1以上${max}以下ではない`)
  return Number(k)
}

function squarefree(d) {
  for (let i = 2n; i * i <= d; i++) if (d % (i * i) === 0n) return false
  return true
}

const CASE_KEYS = new Map([
  ['iid_control', ['n']],
  ['words', ['C', 'n', 'M']],
  ['rotation', ['slope', 'n']],
  ['uniform_slope', ['a', 'b', 'n']],
])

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
    if (!CASE_KEYS.has(c.family)) bad(`${where}.family: 知らない族`)
    requireKeys(c, ['family', 'label', 'split', ...CASE_KEYS.get(c.family)], where)
    if (typeof c.label !== 'string' || !/^[\x20-\x7e]+$/.test(c.label)) bad(`${where}.label: 空でない印字できるASCIIではない`)
    if (labels.has(c.label)) bad(`${where}.label: 重複`)
    labels.add(c.label)
    if (!SPLITS.includes(c.split)) bad(`${where}.split: 知らない値`)
    const base = { family: c.family, label: c.label, split: c.split }
    if (c.family === 'iid_control') return { ...base, n: count(c.n, IID_MAX_N, `${where}.n`) }
    if (c.family === 'words') {
      const C = integer(c.C, `${where}.C`)
      if (C < 1n || C > 3n) bad(`${where}.C: 1、2、3 のどれでもない`)
      const M = count(c.M, WORDS_MAX_M[Number(C)], `${where}.M`)
      return { ...base, C: Number(C), n: count(c.n, M, `${where}.n`), M }
    }
    if (c.family === 'rotation') {
      requireKeys(c.slope, ['a', 'b', 'd'], `${where}.slope`)
      const d = integer(c.slope.d, `${where}.slope.d`)
      const gamma = { a: fraction(c.slope.a, `${where}.slope.a`), b: fraction(c.slope.b, `${where}.slope.b`) }
      if (d < 1n) bad(`${where}.slope.d: 1以上ではない`)
      if (d === 1n ? gamma.b.n !== 0n : gamma.b.n === 0n || !squarefree(d)) bad(`${where}.slope: d=1 かつ b=0、または、d≥2 が平方因子を持たず b≠0、ではない`)
      const F = field(d)
      if (F.sign(gamma) <= 0 || F.cmp(gamma, F.el(ONE)) >= 0) bad(`${where}.slope: 0<傾き<1 ではない`)
      return { ...base, d, gamma, n: count(c.n, ROTATION_MAX_N, `${where}.n`) }
    }
    const a = fraction(c.a, `${where}.a`)
    const b = fraction(c.b, `${where}.b`)
    if (a.n < 0n || cmp(a, b) >= 0 || cmp(b, ONE) > 0) bad(`${where}: 0≤a<b≤1 ではない`)
    return { ...base, a, b, n: count(c.n, UNIFORM_MAX_N, `${where}.n`) }
  })
}

// ---------- 語（0 と 1 の文字列。左端が y_0）と、窓 ----------

const one = (word, i) => word.charCodeAt(i) - 48

// 窓 [s,s+L) の1の数 c(s,L) を、定義どおりに数える
export function countOnes(word, s, L) {
  let c = 0
  for (let i = s; i < s + L; i++) c += one(word, i)
  return c
}

// 全ての偶数長の区間 [s,s+2L) を、L ごとに一つずつずらして、(中央のずれ Δ(s,L)、区間の1の数) を調べる
function everyEvenInterval(word, ok) {
  const n = word.length
  for (let L = 1; 2 * L <= n; L++) {
    let first = countOnes(word, 0, L)
    let second = countOnes(word, L, L)
    for (let s = 0; ; s++) {
      if (!ok(second - first, first + second)) return false
      if (s + 2 * L === n) break
      first += one(word, s + L) - one(word, s)
      second += one(word, s + 2 * L) - one(word, s + L)
    }
  }
  return true
}

// ずれ C までの中央公平: 全ての偶数長の区間で |Δ|≤C
export const isCentralFair = (word, C = 1) => everyEvenInterval(word, (delta) => delta <= C && -delta <= C)

// 偶数の区間だけの形: 1の数が偶数の全ての偶数長の区間で Δ=0
export const isEvenCountForm = (word) => everyEvenInterval(word, (delta, total) => total % 2 !== 0 || delta === 0)

// 長さ L=1..n の窓の1の数の、最小と最大（窓を一つずつずらして数える）
export function windowExtremes(word) {
  const n = word.length
  const min = [0]
  const max = [0]
  for (let L = 1; L <= n; L++) {
    let c = countOnes(word, 0, L)
    let lo = c
    let hi = c
    for (let s = 0; s + L < n; s++) {
      c += one(word, s + L) - one(word, s)
      if (c < lo) lo = c
      if (c > hi) hi = c
    }
    min.push(lo)
    max.push(hi)
  }
  return { min, max }
}

// 窓の差: 同じ長さの二つの窓の、1の数の差の最大
export function maxWindowDifference(word) {
  const { min, max } = windowExtremes(word)
  let worst = 0
  for (let L = 1; L <= word.length; L++) if (max[L] - min[L] > worst) worst = max[L] - min[L]
  return worst
}

export const isBalanced = (word) => maxWindowDifference(word) <= 1

// ---------- 閉じた式（方法F）の部品 ----------

// 分母 N 以下の既約分数 p/q（0≤p/q≤1）を、中間数で作って昇順に並べる。[p,q] は通常の整数
export function farey(N) {
  const out = [[0, 1]]
  const between = (lp, lq, rp, rq) => {
    if (lq + rq > N) return
    between(lp, lq, lp + rp, lq + rq)
    out.push([lp + rp, lq + rq])
    between(lp + rp, lq + rq, rp, rq)
  }
  between(0, 1, 1, 1)
  out.push([1, 1])
  return out
}

// Euler の関数 φ(1..N)（φ(1)=1）。(0,1] に入る、分母がちょうど q の既約分数を数える
let phiTable = [0, 1]
function phi(N) {
  if (phiTable.length <= N) {
    phiTable = new Array(N + 1).fill(0)
    for (const [p, q] of farey(N)) if (p > 0) phiTable[q]++
  }
  return phiTable
}

// g(n)=1+Σ_{i=1}^{n}(n+1−i)φ(i): 長さ n の balanced な語の数
export function balancedCount(n) {
  const table = phi(n)
  let total = 1n
  for (let i = 1; i <= n; i++) total += BigInt((n + 1 - i) * table[i])
  return total
}

// r(n)=Σ_{i=1}^{n+1}φ(i): 次が決まらない balanced な語の数
export function undeterminedCount(n) {
  const table = phi(n + 1)
  let total = 0n
  for (let i = 1; i <= n + 1; i++) total += BigInt(table[i])
  return total
}

// ⌈log2 x⌉: 2^j≥x となる最小の整数 j（x≥1）
export function ceilLog2(x) {
  let j = 0
  while (1n << BigInt(j) < x) j++
  return j
}

// そろい始める長さ σ(n)（K2 の6）
export const sigma = (n) => (n <= 5 ? n : n === 8 ? 9 : n + quotient(n, 3))

// ---------- 予測の区分 ----------

// 基準の区分の鍵。語だけを引数にとる（次の一個 y_n は渡さない）
export function baselineKeys(word) {
  const n = word.length
  const last = word[n - 1]
  const ones = countOnes(word, 0, n)
  let run = 1
  while (run < n && word[n - 1 - run] === last) run++
  const keys = { last: `y=${last}`, count: `c=${ones}`, count_last: `c=${ones}|y=${last}`, run: `y=${last}|r=${run}` }
  for (const k of MARKOV) if (k <= n) keys[`markov_${k}`] = word.slice(n - k)
  return keys
}

const baselineOrder = (n) => ['none', 'last', 'count', 'count_last', 'run', ...MARKOV.filter((k) => k <= n).map((k) => `markov_${k}`)]

// ---------- 負の対照（独立な公平コイン） ----------

// 語の区分（仮定の側から見た分類）。balanced な延長になる玉を next に書く
export function premiseKey(word) {
  if (!isCentralFair(word, 1)) return 's=unfair'
  if (!isBalanced(word)) return 's=fair'
  const zero = isBalanced(`${word}0`)
  const oneMore = isBalanced(`${word}1`)
  return `s=balanced|next=${zero && oneMore ? 'both' : zero ? '0' : oneMore ? '1' : 'none'}`
}

export const iidKeys = (word) => ({ ...baselineKeys(word), premise: premiseKey(word), full_history: word })

// 長さ n の全ての語と次の一個 (w, y_n) の、同じ重みの原子 2^(n+1) 個
export function* iidAtoms(n) {
  for (let v = 0; v < 2 ** n; v++) {
    const word = v.toString(2).padStart(n, '0')
    yield [word, 0]
    yield [word, 1]
  }
}

// 原子を区分に入れて数える。keysOf は原子を受け取る（正しい区分は、語だけを見る）
export function tallyAtoms(atoms, keysOf) {
  const tables = new Map()
  let total = 0
  for (const atom of atoms) {
    total++
    for (const [name, key] of Object.entries(keysOf(atom))) {
      if (!tables.has(name)) tables.set(name, new Map())
      const bucket = tables.get(name).get(key) ?? [0, 0]
      bucket[0]++
      bucket[1] += atom[1]
      tables.get(name).set(key, bucket)
    }
  }
  return { tables, total }
}

export function iidPredictors({ tables, total }) {
  const out = {}
  for (const [name, table] of tables) {
    let risk = ZERO
    let allHalf = true
    for (const [atoms, ones] of table.values()) {
      if (2 * ones !== atoms) allHalf = false
      risk = add(risk, Q(BigInt(ones * (atoms - ones)), BigInt(atoms)))
    }
    out[name] = { all_half: allHalf, brier: fracJson(div(risk, int(total))), classes: String(table.size) }
  }
  return out
}

export function iidCase(c, options = {}) {
  const n = c.n
  const formulaN = options.formulaN ?? n
  let fair = 0
  let evenForm = 0
  let balanced = 0
  let undetermined = 0
  let formsAgree = true
  let balancedAreFair = true
  let balancedExtend = true
  let bisection = true
  for (let v = 0; v < 2 ** n; v++) {
    const word = v.toString(2).padStart(n, '0')
    const isFair = isCentralFair(word, 1)
    const isEven = isEvenCountForm(word)
    const isBal = isBalanced(word)
    if (isFair) fair++
    if (isEven) evenForm++
    if (isFair !== isEven) formsAgree = false
    if (isBal) {
      balanced++
      if (!isFair) balancedAreFair = false
      const extensions = [isBalanced(`${word}0`), isBalanced(`${word}1`)].filter(Boolean).length
      if (extensions === 0) balancedExtend = false
      if (extensions === 2) undetermined++
    }
    // 二人・二色の Necklace Splitting: 1の数が偶数なら、前半の窓を s だけずらした窓のどれかが、1をちょうど半分含む
    const ones = countOnes(word, 0, n)
    if (n % 2 === 0 && ones % 2 === 0) {
      const half = quotient(n, 2)
      let found = false
      for (let s = 0; s < half; s++) if (2 * countOnes(word, s, half) === ones) found = true
      if (!found) bisection = false
    }
  }
  const counted = tallyAtoms(iidAtoms(n), ([word]) => iidKeys(word))
  const predictors = iidPredictors(counted)
  const closed = { balanced: balancedCount(formulaN), undetermined: undeterminedCount(formulaN) }
  return {
    atoms: String(counted.total),
    checks: {
      all_prefixes_kept: counted.total === 2 ** (n + 1) && counted.tables.get('full_history').size === 2 ** n,
      balanced_count_matches_formula: BigInt(balanced) === closed.balanced,
      balanced_implies_central_fair: balancedAreFair,
      even_count_form_equals_central_fair: formsAgree,
      every_balanced_word_extends: balancedExtend,
      every_bucket_exactly_half: Object.values(predictors).every((p) => p.all_half),
      every_risk_is_quarter: Object.values(predictors).every((p) => p.brier.num === '1' && p.brier.den === '4'),
      necklace_bisection_exists: n % 2 === 0 ? bisection : NA,
      short_words_fair_equals_balanced: n <= 5 ? fair === balanced : NA,
      undetermined_count_matches_formula: BigInt(undetermined) === closed.undetermined,
    },
    closed_forms: { balanced: String(closed.balanced), undetermined: String(closed.undetermined) },
    counts: {
      balanced: String(balanced),
      central_fair: String(fair),
      even_count_form: String(evenForm),
      undetermined: String(undetermined),
      words: String(counted.tables.get('full_history').size),
    },
    family: c.family,
    label: c.label,
    n: String(n),
    p_central_fair: fracJson(Q(BigInt(fair), 2n ** BigInt(n))),
    predictors,
    split: c.split,
  }
}

// ---------- ずれ C までの中央公平な語 ----------

// 先頭の偶数長の区間 [0,2L) を、前半と後半を数え直して調べる
const leadingFair = (word, C) => {
  for (let L = 1; 2 * L <= word.length; L++) if (Math.abs(countOnes(word, L, L) - countOnes(word, 0, L)) > C) return false
  return true
}

// 末尾の偶数長の区間 [m−2L,m) を、前半と後半を数え直して調べる
const trailingFair = (word, C) => {
  const m = word.length
  for (let L = 1; 2 * L <= m; L++) if (Math.abs(countOnes(word, m - L, L) - countOnes(word, m - 2 * L, L)) > C) return false
  return true
}

// ずれ C までの中央公平な語を、左へ一個ずつ伸ばして、長さ 0..M の全部を並べる。長さごとに visit(m, 語の一覧) を呼ぶ
export function enumerateFair(C, M, visit) {
  let level = ['']
  visit(0, level)
  for (let m = 1; m <= M; m++) {
    const next = []
    for (const word of level)
      for (const ch of '01') {
        const longer = ch + word
        if (leadingFair(longer, C)) next.push(longer)
      }
    level = next
    visit(m, level)
  }
}

// 語 u を、右へ一個ずつ伸ばして届く長さの最大（M まで）。深さ優先で、M に届いたら止める
export function maxExtension(u, C, M) {
  let best = u.length
  const extend = (word) => {
    if (word.length > best) best = word.length
    for (const ch of '01') if (best < M && trailingFair(word + ch, C)) extend(word + ch)
  }
  extend(u)
  return best
}

// K3 の3の、語の先頭から測った形: 2^k | m となる全ての k≥1 で |S(m)−2^k S(m/2^k)|≤C(2^k−1)
export function doublingHolds(word, C) {
  const m = word.length
  const total = countOnes(word, 0, m)
  for (let scale = 2; m > 0 && m % scale === 0; scale *= 2) if (Math.abs(total - scale * countOnes(word, 0, quotient(m, scale))) > C * (scale - 1)) return false
  return true
}

// 長さ len の組の語を、全ての語から、条件 y_{2i+s}≠y_{2i+1+s}（s はずらし）で選ぶ
export function pairWords(len) {
  const masks = [0, 1].map((s) => {
    let mask = 0
    for (let i = s; i + 1 < len; i += 2) mask |= 1 << (len - 2 - i)
    return mask
  })
  const out = []
  for (let v = 0; v < 2 ** len; v++) {
    const differs = v ^ (v >>> 1) // 下から k 番目のビットは、y_{len−2−k}≠y_{len−1−k}
    const shifts = masks.map((mask) => (differs & mask) === mask)
    if (shifts[0] || shifts[1]) out.push({ word: v.toString(2).padStart(len, '0'), shifts })
  }
  return out
}

// 組の過程の、長さ len の語の法則。ずらし（公平）ごとに、確率 2^(−かかる組の数) を足す
export function pairLaw(len) {
  const pairs = [quotient(len + 1, 2), 1 + quotient(len, 2)]
  const law = new Map()
  for (const { word, shifts } of pairWords(len)) {
    let p = ZERO
    shifts.forEach((inside, s) => {
      if (inside) p = add(p, Q(1n, 2n ** BigInt(pairs[s] + 1)))
    })
    law.set(word, p)
  }
  return law
}

// 長さ n+1 の語の法則から、列の全体を使う予測のBrier risk R_H(n) を求める
export function historyRisk(law, n) {
  const rows = new Map()
  for (const [word, p] of law) {
    const row = rows.get(word.slice(0, n)) ?? [ZERO, ZERO]
    rows.set(word.slice(0, n), word[n] === '1' ? [add(row[0], p), add(row[1], p)] : [add(row[0], p), row[1]])
  }
  let risk = ZERO
  for (const [w, w1] of rows.values()) risk = add(risk, div(mul(w1, sub(w, w1)), w))
  return risk
}

export function wordsClosedForms(C, n) {
  return {
    balanced: balancedCount(n),
    // 組の語の数 2^⌈n/2⌉+2^(1+⌈(n−1)/2⌉)−2（C≥2 のときだけ。そのとき n≤24）
    pairWords: C >= 2 ? 2 ** quotient(n + 1, 2) + 2 ** (1 + quotient(n, 2)) - 2 : NA,
    provedRoom: Math.max(n, 2 * n - 4),
    shortRoom: n + quotient(n, 3),
    shortWindowBound: Math.max(quotient(3 * C, 2), 2 * C - 1),
    stabilization: sigma(n),
    windowBound: quotient(3 * C, 2),
  }
}

export function wordsCase(c, options = {}) {
  const { C, n, M } = c
  const closed = wordsClosedForms(options.formulaC ?? C, options.formulaN ?? n)
  const fairCounts = []
  let levelN
  let levelM
  let doubling = true
  enumerateFair(C, M, (m, level) => {
    fairCounts.push(level.length)
    if (m === n) levelN = level
    if (m === M) levelM = level
    if (!level.every((word) => doublingHolds(word, C))) doubling = false
  })
  // 先頭 n 個の集合: 長さ n の語が、長さ m の語の先頭に現れるのは、長さ m まで伸ばせるとき
  const reach = levelN.map((u) => maxExtension(u, C, M))
  const balanced = levelN.map(isBalanced)
  const balancedTotal = balanced.filter(Boolean).length
  const prefixCounts = []
  for (let m = n; m <= M; m++) prefixCounts.push(reach.filter((r) => r >= m).length)
  const prefixesAtM = levelN.filter((u, i) => reach[i] === M)
  const prefixDifference = prefixesAtM.reduce((worst, u) => Math.max(worst, maxWindowDifference(u)), 0)
  const prefixesAreBalanced = levelN.every((u, i) => (reach[i] === M) === balanced[i])
  const stable = prefixCounts.indexOf(balancedTotal)
  const stabilization = C === 1 ? (stable < 0 ? 'not_found' : String(n + stable)) : NA
  let pair = NA
  let pairChecks = { fair: NA, bound: NA, risk: NA }
  if (C >= 2) {
    const fairAtM = new Set(levelM)
    const count = pairWords(n).length
    const risk = historyRisk(pairLaw(n + 1), n)
    pair = { brier: fracJson(risk), words: String(count) }
    pairChecks = {
      fair: pairWords(M).every(({ word }) => isCentralFair(word, C) && fairAtM.has(word)),
      bound: prefixCounts.at(-1) >= count && count === closed.pairWords,
      risk: cmp(risk, Q(1n, 8n)) >= 0,
    }
  }
  return {
    C: String(C),
    M: String(M),
    balanced: String(balancedTotal),
    checks: {
      balanced_count_matches_formula: BigInt(balancedTotal) === closed.balanced,
      doubling_inequality_holds: doubling,
      long_extension_forces_balanced_prefix: C === 1 && M >= closed.provedRoom ? prefixesAreBalanced : NA,
      pair_process_risk_at_least_eighth: pairChecks.risk,
      pair_words_are_fair: pairChecks.fair,
      prefix_count_at_least_pair_bound: pairChecks.bound,
      prefix_counts_nonincreasing: prefixCounts.every((v, i) => i === 0 || v <= prefixCounts[i - 1]),
      prefix_sets_contain_balanced: levelN.every((u, i) => !balanced[i] || reach[i] === M),
      short_extension_forces_balanced_prefix: C === 1 && M >= closed.shortRoom ? prefixesAreBalanced : NA,
      stabilization_matches_formula: C === 1 ? stabilization === (M >= closed.stabilization ? String(closed.stabilization) : 'not_found') : NA,
      window_difference_within_bound: M >= closed.provedRoom ? prefixDifference <= closed.windowBound : NA,
      window_difference_within_short_bound: M >= closed.shortRoom ? prefixDifference <= closed.shortWindowBound : NA,
    },
    closed_forms: {
      balanced: String(closed.balanced),
      pair_words: C >= 2 ? String(closed.pairWords) : NA,
      proved_room: String(closed.provedRoom),
      short_room: String(closed.shortRoom),
      short_window_bound: String(closed.shortWindowBound),
      stabilization: C === 1 ? String(closed.stabilization) : NA,
      window_bound: String(closed.windowBound),
    },
    fair_counts: fairCounts.map(String),
    family: c.family,
    label: c.label,
    n: String(n),
    pair,
    prefix_counts: prefixCounts.map(String),
    prefix_max_window_difference: String(prefixDifference),
    split: c.split,
    stabilization,
  }
}

// ---------- 法則（語 → 確率）の道具 ----------

function marginal(law, cut, plus, zero) {
  const out = new Map()
  for (const [word, p] of law) out.set(cut(word), plus(out.get(cut(word)) ?? zero, p))
  return out
}

const sameLaw = (x, y, same) => x.size === y.size && [...x].every(([word, p]) => y.has(word) && same(p, y.get(word)))

// 先頭の一個を除いた法則と、末尾の一個を除いた法則が同じ（定常性の有限の面）
const stationary = (law, len, plus, zero, same) =>
  sameLaw(marginal(law, (word) => word.slice(1), plus, zero), marginal(law, (word) => word.slice(0, len - 1), plus, zero), same)

// ---------- 回転で作る列（傾きが既知） ----------

// 位相の区切り frac(−tγ)（0≤t≤T）の相異なるものを、昇順に並べる
export function breakpoints(F, gamma, T) {
  const points = []
  for (let t = 0; t <= T; t++) points.push(F.frac(F.scale(gamma, int(-t))))
  return distinct(F, points)
}

const distinct = (F, points) => points.sort(F.cmp).filter((x, i) => i === 0 || !F.eq(points[i - 1], x))

// 区画 [lo,hi)（最後は hi=1）と、その中点
const cellsOf = (F, points) =>
  points.map((lo, i) => {
    const hi = points[i + 1] ?? F.el(ONE)
    return { lo, hi, mid: F.scale(F.add(lo, hi), HALF) }
  })

// 回転で作る列の先頭 len 個。切り捨ての形 ℓ(t)=⌊γ(t+1)+ρ⌋−⌊γt+ρ⌋（round に F.ceil を渡すと、切り上げの形）
export function mechanicalWord(F, gamma, rho, len, round = F.floor) {
  let word = ''
  let previous = round(rho)
  for (let t = 1; t <= len; t++) {
    const current = round(F.add(F.scale(gamma, int(t)), rho))
    word += String(current - previous)
    previous = current
  }
  return word
}

// 方法F。γ と n だけから計算する
export function rotationClosedForms(F, gamma, n) {
  const q = F.d === 1n ? gamma.a.d : null // 既約分母。無理数は null
  const short = q === null || BigInt(n + 1) < q
  // R_H(n): t≤n+1 の区切りを並べ直し、新しい点 frac(−(n+1)γ) の前後の二つの区画の長さ a,b から ab/(a+b)。前からある点に重なれば 0
  const fresh = F.frac(F.scale(gamma, int(-(n + 1))))
  let full = F.el(ZERO)
  if (!breakpoints(F, gamma, n).some((x) => F.eq(x, fresh))) {
    const points = breakpoints(F, gamma, n + 1)
    const i = points.findIndex((x) => F.eq(x, fresh))
    const before = F.sub(fresh, points[i - 1])
    const after = F.sub(points[i + 1] ?? F.el(ONE), fresh)
    full = F.div(F.mul(before, after), F.add(before, after))
  }
  return { words: short ? n + 1 : Number(q), undetermined: short ? 1 : 0, none: F.mul(gamma, F.sub(F.el(ONE), gamma)), full }
}

// 定義 x_t=1{frac(Φ+tα)≥1/2}（α=γ/2、0≤t≤n）から作る、長さ n+1 のコインの列の法則。
// Φ の区切りは、二倍の円の点 frac(−tγ) を半分にした点と、それに 1/2 を足した点
export function coinLaw(F, gamma, n) {
  const alpha = F.scale(gamma, HALF)
  const points = []
  for (let t = 0; t <= n; t++) {
    const half = F.scale(F.frac(F.scale(gamma, int(-t))), HALF)
    points.push(half, F.add(half, F.el(HALF)))
  }
  const law = new Map()
  for (const { lo, hi, mid } of cellsOf(F, distinct(F, points))) {
    let coins = ''
    for (let t = 0; t <= n; t++) coins += F.cmp(F.frac(F.add(mid, F.scale(alpha, int(t)))), F.el(HALF)) >= 0 ? '1' : '0'
    law.set(coins, F.add(law.get(coins) ?? F.el(ZERO), F.sub(hi, lo)))
  }
  return law
}

// 反転の語 y_t=1{x_{t+1}≠x_t}
export const flipWord = (coins) => Array.from({ length: coins.length - 1 }, (_, t) => (coins[t] === coins[t + 1] ? '0' : '1')).join('')

// 状態 (j,x)（j∈Z_q、x∈{0,1}）を (j,x)↦(j+1, x⊕W_j) で進めた巡回を、併合で数える。巡回ごとの x=1 の状態の数を、昇順に返す
export function coinComponents(p, q) {
  const size = Number(q)
  const parent = Array.from({ length: 2 * size }, (_, i) => i)
  const find = (i) => {
    while (parent[i] !== i) {
      parent[i] = parent[parent[i]]
      i = parent[i]
    }
    return i
  }
  for (let j = 0; j < size; j++) {
    const W = Number((BigInt(j + 1) * p) / q - (BigInt(j) * p) / q)
    for (const x of [0, 1]) parent[find(2 * j + x)] = find(2 * ((j + 1) % size) + (x ^ W))
  }
  const heads = new Map()
  for (let i = 0; i < 2 * size; i++) heads.set(find(i), (heads.get(find(i)) ?? 0) + (i % 2))
  return [...heads.values()].sort((x, y) => x - y)
}

export function rotationCase(c, options = {}) {
  const { d, gamma, n } = c
  const F = field(d)
  const zero = F.el(ZERO)
  const rational = d === 1n
  const q = rational ? gamma.a.d : null
  const closed = rotationClosedForms(F, options.formulaSlope ?? gamma, n)

  // 方法E: 区画ごとに、中点から長さ n+1 の語を作る
  const floors = []
  const ceils = []
  for (let L = 0; L <= n + 1; L++) {
    floors.push(Number(F.floor(F.scale(gamma, int(L)))))
    ceils.push(Number(F.ceil(F.scale(gamma, int(L)))))
  }
  const law = new Map()
  let formsAgree = true
  let wordsFair = true
  let windowsFit = true
  for (const { lo, hi, mid } of cellsOf(F, breakpoints(F, gamma, n + 1))) {
    const word = mechanicalWord(F, gamma, mid, n + 1)
    if (word !== mechanicalWord(F, gamma, lo, n + 1) || word !== mechanicalWord(F, gamma, mid, n + 1, F.ceil) || word !== mechanicalWord(F, gamma, hi, n + 1, F.ceil)) formsAgree = false
    if (!isCentralFair(word, 1) || !isEvenCountForm(word)) wordsFair = false
    const { min, max } = windowExtremes(word)
    for (let L = 1; L <= n + 1; L++) {
      if (max[L] - min[L] > 1) wordsFair = false
      if (min[L] < floors[L] || max[L] > ceils[L]) windowsFit = false
    }
    law.set(word, F.add(law.get(word) ?? zero, F.sub(hi, lo)))
  }

  // 長さ n の語ごとに、確率 w と、次が1の確率の重み w1
  const rows = new Map()
  for (const [word, p] of law) {
    const row = rows.get(word.slice(0, n)) ?? { w: zero, w1: zero }
    rows.set(word.slice(0, n), { w: F.add(row.w, p), w1: word[n] === '1' ? F.add(row.w1, p) : row.w1 })
  }
  let total = zero
  let nextOne = zero
  let full = zero
  let undetermined = 0
  for (const { w, w1 } of rows.values()) {
    total = F.add(total, w)
    nextOne = F.add(nextOne, w1)
    full = F.add(full, F.div(F.mul(w1, F.sub(w, w1)), w))
    if (F.sign(w1) > 0 && F.cmp(w1, w) < 0) undetermined++
  }
  const none = F.mul(nextOne, F.sub(F.el(ONE), nextOne))
  const table = [...rows].sort(byKey).map(([word, { w, w1 }]) => ({ p: F.json(F.div(w1, w)), w: F.json(w), word }))

  // 有理数で n≥q: 語は q 個で確率は 1/q ずつ。「先頭の一個を除いて、決まっている次の一個を足す」写像が一巡になる
  let singleCycle = NA
  if (rational && BigInt(n) >= q) {
    const step = (word) => {
      const { w, w1 } = rows.get(word)
      return F.eq(w1, zero) ? `${word.slice(1)}0` : F.eq(w1, w) ? `${word.slice(1)}1` : null
    }
    const start = rows.keys().next().value
    const seen = new Set()
    let word = start
    while (word !== null && rows.has(word) && !seen.has(word)) {
      seen.add(word)
      word = step(word)
    }
    singleCycle = BigInt(rows.size) === q && [...rows.values()].every(({ w }) => F.eq(w, F.el(Q(1n, q)))) && seen.size === rows.size && word === start
  }

  // コイン
  const coins = coinLaw(F, gamma, n)
  const lift =
    coins.size === 2 * rows.size &&
    [...coins].every(([sequence, p]) => rows.has(flipWord(sequence)) && F.eq(F.scale(p, int(2)), rows.get(flipWord(sequence)).w))
  const heads = rational ? coinComponents(gamma.a.n, q) : []
  const expectedHeads = rational ? (gamma.a.n % 2n === 1n ? [q] : [(q - 1n) / 2n, (q + 1n) / 2n]) : []
  // 周期ネックレスの条件: 傾きが 1/(2k) かつ n=4k−1（ラベルではなく値で決める）
  const k = rational && gamma.a.n === 1n && gamma.a.d % 2n === 0n && BigInt(n + 1) === 2n * gamma.a.d ? quotient(n + 1, 4) : null
  const period = k === null ? '' : '0'.repeat(2 * k) + '1'.repeat(2 * k)

  return {
    checks: {
      coin_component_count_matches_parity: rational ? heads.length === expectedHeads.length && heads.every((h, i) => BigInt(h) === expectedHeads[i]) : NA,
      coin_lift_matches_rotation_coin: lift,
      cyclic_family_recovered:
        k === null
          ? NA
          : coins.size === 4 * k &&
            Array.from({ length: 4 * k }, (_, s) => period.slice(s) + period.slice(0, s)).every((turn) => coins.has(turn) && F.eq(coins.get(turn), F.el(Q(1n, BigInt(4 * k))))),
      floor_and_ceiling_forms_agree: formsAgree,
      full_history_risk_closed_form: F.eq(full, closed.full),
      no_predictor_beats_full_history: F.cmp(none, full) >= 0,
      none_risk_closed_form: F.eq(none, closed.none),
      rational_phase_single_cycle: singleCycle,
      risk_within_entropy_bound: F.cmp(F.scale(full, int(4 * (n + 1))), F.el(int(ceilLog2(balancedCount(n + 1))))) <= 0,
      stationary_marginals_match: stationary(law, n + 1, F.add, zero, F.eq),
      total_probability_is_one: F.eq(total, F.el(ONE)),
      undetermined_count_matches: undetermined === closed.undetermined,
      window_counts_floor_or_ceiling: windowsFit,
      word_count_matches: rows.size === closed.words,
      words_are_central_fair: wordsFair,
    },
    closed_forms: { full_history: F.json(closed.full), none: F.json(closed.none), undetermined_words: String(closed.undetermined), words: String(closed.words) },
    coin: { components: rational ? String(heads.length) : NA, heads_per_period: heads.map(String), words: String(coins.size) },
    derived: { irrational: !rational, p_parity: rational ? (gamma.a.n % 2n === 1n ? 'odd' : 'even') : NA, q: rational ? String(q) : 'infinite' },
    enumeration: { total_probability: F.json(total), undetermined_words: String(undetermined), words: String(rows.size) },
    family: c.family,
    label: c.label,
    n: String(n),
    predictors: { full_history: { brier: F.json(full), classes: String(rows.size) }, none: { brier: F.json(none), classes: '1' } },
    slope: { a: fracJson(gamma.a), b: fracJson(gamma.b), d: String(d) },
    split: c.split,
    table: n <= ROTATION_TABLE_MAX_N ? table : [],
    table_inline: n <= ROTATION_TABLE_MAX_N,
    table_sha256: sha256(canonical(table)),
  }
}

// ---------- 傾きが (a,b) の上で一様 ----------

// 凸な多角形を、半平面 A·γ+B·ρ+C≥0 で切る。頂点は同次座標 [x,y,z]（γ=x/z、ρ=y/z、z>0）
function clip(polygon, A, B, C) {
  const side = polygon.map(([x, y, z]) => A * x + B * y + C * z)
  const out = []
  polygon.forEach((P, i) => {
    const k = (i + 1) % polygon.length
    const R = polygon[k]
    if (side[i] >= 0n) out.push(P)
    if ((side[i] > 0n && side[k] < 0n) || (side[i] < 0n && side[k] > 0n)) {
      // 辺と直線の交点
      let cross = [0, 1, 2].map((j) => side[i] * R[j] - side[k] * P[j])
      if (cross[2] < 0n) cross = cross.map((v) => -v)
      const g = gcd(gcd(cross[0], cross[1]), cross[2])
      out.push(cross.map((v) => v / g))
    }
  })
  return out
}

// 面積の2倍。最初の頂点から三角形に分けて足す
function twiceArea(polygon) {
  const [x0, y0, z0] = polygon[0]
  let total = ZERO
  for (let i = 1; i + 1 < polygon.length; i++) {
    const [x1, y1, z1] = polygon[i]
    const [x2, y2, z2] = polygon[i + 1]
    const cross = (x1 * z0 - x0 * z1) * (y2 * z0 - y0 * z2) - (x2 * z0 - x0 * z2) * (y1 * z0 - y0 * z1)
    total = add(total, Q(abs(cross), z0 * z0 * z1 * z2))
  }
  return total
}

// 方法E。語の確率は、長方形 (a,b)×[0,1) に、半平面 S_j≤ρ+jγ≤S_j+1（j=1..長さ）を順に当てた部分の面積を、b−a で割った値
export function wordProbability(word, a, b) {
  let polygon = [
    [a.n, 0n, a.d],
    [b.n, 0n, b.d],
    [b.n, b.d, b.d],
    [a.n, a.d, a.d],
  ]
  let S = 0n
  for (let j = 1; j <= word.length; j++) {
    S += BigInt(one(word, j - 1))
    polygon = clip(clip(polygon, BigInt(j), 1n, -S), BigInt(-j), -1n, S + 1n)
    if (polygon.length < 3) return ZERO
  }
  return div(twiceArea(polygon), mul(int(2), sub(b, a)))
}

// 長さ 0..len の語の法則（確率が正の語だけ）。確率が正の語を一個伸ばした候補ごとに、領域を作り直す
export function uniformLaws(a, b, len) {
  const laws = [new Map([['', wordProbability('', a, b)]])]
  for (let m = 1; m <= len; m++) {
    const law = new Map()
    for (const [word, whole] of laws[m - 1]) {
      const parts = [wordProbability(`${word}0`, a, b), wordProbability(`${word}1`, a, b)]
      if (!eq(add(parts[0], parts[1]), whole)) throw new Error(`方法Eの内部の照合に失敗: ${JSON.stringify(word)} の確率が、延長の確率の和と違う`)
      if (parts[0].n > 0n) law.set(`${word}0`, parts[0])
      if (parts[1].n > 0n) law.set(`${word}1`, parts[1])
    }
    laws.push(law)
  }
  return laws
}

const fareyLists = new Map()
// 分母 N 以下の分数（0 から 1 まで）を、分数の形で昇順に並べたもの
function fareyFractions(N) {
  if (!fareyLists.has(N)) fareyLists.set(N, farey(N).map(([p, q]) => Q(BigInt(p), BigInt(q))))
  return fareyLists.get(N)
}

// 方法F（K11 の1）。語の確率 (1/(b−a))∫w_+(γ)dγ を、分母が語の長さ以下の分数の上の台形則で求める。
// 分点は、その語の確率が正になる傾きの範囲（全ての i<j で (S_j−S_i−1)/(j−i)<γ<(S_j−S_i+1)/(j−i)）のものだけを使う
export function trapezoidProbability(word, a, b) {
  const N = word.length
  const S = [0]
  for (let i = 0; i < N; i++) S.push(S[i] + one(word, i))
  let low = [-1, 1]
  let high = [2, 1]
  for (let i = 0; i < N; i++)
    for (let j = i + 1; j <= N; j++) {
      const rise = S[j] - S[i]
      if ((rise - 1) * low[1] > low[0] * (j - i)) low = [rise - 1, j - i]
      if ((rise + 1) * high[1] < high[0] * (j - i)) high = [rise + 1, j - i]
    }
  const lowest = Q(BigInt(low[0]), BigInt(low[1]))
  const highest = Q(BigInt(high[0]), BigInt(high[1]))
  const lo = cmp(lowest, a) > 0 ? lowest : a
  const hi = cmp(highest, b) < 0 ? highest : b
  if (cmp(lo, hi) >= 0) return ZERO
  // w_+(γ)=(min_j(S_j+1−jγ)−max_j(S_j−jγ))_+
  const height = ({ n: gn, d: gd }) => {
    let top = BigInt(S[0] + 1) * gd
    let bottom = BigInt(S[0]) * gd
    for (let j = 1; j <= N; j++) {
      const level = BigInt(S[j]) * gd - BigInt(j) * gn
      if (level > bottom) bottom = level
      if (level + gd < top) top = level + gd
    }
    return top > bottom ? Q(top - bottom, gd) : ZERO
  }
  const points = [lo, ...fareyFractions(N).filter((x) => cmp(lo, x) < 0 && cmp(x, hi) < 0), hi]
  let integral = ZERO
  for (let i = 0; i + 1 < points.length; i++) integral = add(integral, mul(sub(points[i + 1], points[i]), add(height(points[i]), height(points[i + 1]))))
  return div(integral, mul(int(2), sub(b, a)))
}

// 長さ n の balanced な語を、一個ずつ伸ばして、定義どおりに調べて並べる
export function balancedWords(n) {
  let level = ['']
  for (let m = 1; m <= n; m++) level = level.flatMap((word) => [`${word}0`, `${word}1`].filter(isBalanced))
  return level
}

export function uniformClosedForms(a, b, n) {
  // φ_{a,b}(q)=#{p: gcd(p,q)=1, a<p/q<b}（端を含まない）
  const inside = new Array(n + 2).fill(0)
  for (const [p, q] of farey(n + 1)) if (cmp(a, Q(BigInt(p), BigInt(q))) < 0 && cmp(Q(BigInt(p), BigInt(q)), b) < 0) inside[q]++
  let words = n + 1
  let undetermined = 1
  for (let q = 2; q <= n; q++) words += (n + 1 - q) * inside[q]
  for (let q = 2; q <= n + 1; q++) undetermined += inside[q]
  const mean = div(add(a, b), int(2))
  return { words, undetermined, none: mul(mean, sub(ONE, mean)) }
}

// 区分ごとの重み w と、次が1の重み w1 から、予測の表とBrier risk
function predictor(buckets, withTable) {
  let risk = ZERO
  for (const { w, w1 } of buckets.values()) risk = add(risk, div(mul(w1, sub(w, w1)), w))
  const out = { risk, json: { brier: fracJson(risk), classes: String(buckets.size) } }
  if (withTable) out.json.table = [...buckets].sort(byKey).map(([key, { w, w1 }]) => ({ key, p: fracJson(div(w1, w)), w: fracJson(w) }))
  return out
}

export function uniformCase(c, options = {}) {
  const { a, b, n } = c
  const full = a.n === 0n && eq(b, ONE)
  const formula = options.formulaInterval ?? { a, b }
  const closed = uniformClosedForms(formula.a, formula.b, n)

  // 方法E
  const laws = uniformLaws(a, b, n + 1)
  const riskByLength = laws.slice(1).map((law, k) => historyRisk(law, k))
  const nextOne = (word) => laws[n + 1].get(`${word}1`) ?? ZERO
  const words = [...laws[n].keys()].sort()
  let total = ZERO
  let undetermined = 0
  let undeterminedProbability = ZERO
  const tables = new Map(['none', ...Object.keys(baselineKeys(words[0])), 'full_history'].map((name) => [name, new Map()]))
  for (const word of words) {
    const w = laws[n].get(word)
    const w1 = nextOne(word)
    total = add(total, w)
    if (w1.n > 0n && cmp(w1, w) < 0) {
      undetermined++
      undeterminedProbability = add(undeterminedProbability, w)
    }
    for (const [name, key] of Object.entries({ none: '', ...baselineKeys(word), full_history: word })) {
      const bucket = tables.get(name).get(key) ?? { w: ZERO, w1: ZERO }
      tables.get(name).set(key, { w: add(bucket.w, w), w1: add(bucket.w1, w1) })
    }
  }
  const order = baselineOrder(n)
  const predictors = new Map([...order, 'full_history'].map((name) => [name, predictor(tables.get(name), name !== 'full_history')]))
  const risk = (name) => predictors.get(name).risk
  const history = risk('full_history')
  const table = words.map((word) => ({ p: fracJson(div(nextOne(word), laws[n].get(word))), w: fracJson(laws[n].get(word)), word }))

  // 方法F: 台形則
  const historyMatches = words.every((word) => eq(laws[n].get(word), trapezoidProbability(word, a, b)))
  const nextMatches = words.every((word) => {
    const parts = [trapezoidProbability(`${word}0`, a, b), trapezoidProbability(`${word}1`, a, b)]
    return add(parts[0], parts[1]).n > 0n && eq(div(nextOne(word), laws[n].get(word)), div(parts[1], add(parts[0], parts[1])))
  })

  return {
    a: fracJson(a),
    b: fracJson(b),
    checks: {
      full_family_baseline_values: full ? eq(risk('none'), QUARTER) && eq(risk('last'), QUARTER) && (n < 2 || eq(risk('markov_2'), Q(2n, 9n))) : NA,
      full_history_risk_nonincreasing: riskByLength.every((R, k) => k === 0 || cmp(R, riskByLength[k - 1]) <= 0),
      history_probability_matches: historyMatches,
      markov_risk_matches_shorter_history: order.every((name) => (name === 'last' ? eq(risk(name), riskByLength[1]) : !name.startsWith('markov_') || eq(risk(name), riskByLength[Number(name.slice(7))]))),
      next_probability_matches: nextMatches,
      no_predictor_beats_full_history: order.every((name) => cmp(risk(name), history) >= 0),
      none_risk_closed_form: eq(risk('none'), closed.none),
      risk_within_entropy_bound: riskByLength.every((R, k) => cmp(mul(int(4 * (k + 1)), R), int(ceilLog2(balancedCount(k + 1)))) <= 0),
      stationary_marginals_match: stationary(laws[n + 1], n + 1, add, ZERO, eq),
      strict_over_none_matches_theorem: (cmp(history, risk('none')) < 0) === (n >= 2 || (n === 1 && !full)),
      support_is_balanced_words: words.every(isBalanced) && (!full || balancedWords(n).sort().join(' ') === words.join(' ')),
      total_probability_is_one: eq(total, ONE),
      undetermined_count_matches: undetermined === closed.undetermined,
      word_count_matches: words.length === closed.words,
    },
    closed_forms: { none: fracJson(closed.none), undetermined_words: String(closed.undetermined), words: String(closed.words) },
    comparisons: order.map((name) => ({ baseline: name, gap: fracJson(sub(risk(name), history)), strict: cmp(risk(name), history) > 0 })),
    derived: { full_family: full, mean_slope: fracJson(div(add(a, b), int(2))) },
    enumeration: {
      total_probability: fracJson(total),
      undetermined_probability: fracJson(undeterminedProbability),
      undetermined_words: String(undetermined),
      words: String(words.length),
    },
    family: c.family,
    label: c.label,
    n: String(n),
    predictors: Object.fromEntries([...predictors].map(([name, p]) => [name, p.json])),
    risk_by_length: riskByLength.map(fracJson),
    split: c.split,
    table: n <= UNIFORM_TABLE_MAX_N ? table : [],
    table_inline: n <= UNIFORM_TABLE_MAX_N,
    table_sha256: sha256(canonical(table)),
  }
}

// ---------- 封印の後に選ぶ条件（Design Contract 8.4節を、採用案の2.5節で直したもの） ----------

const ADOPTED_CANDIDATES = { proved: [49, 54], short: [49, 66], excludedRational: ['1/368'], full: [37, 38, 39] }
// 設計のままの候補（282,054個）。二つの提案が一致した、でたらめな種での選び方を、test で確かめるためだけに使う
export const DESIGN_CANDIDATES = { proved: [43, 52], short: [43, 60], excludedRational: [], full: [30, 31, 32, 35, 37, 38, 39] }

const range = (from, to) => Array.from({ length: to - from + 1 }, (_, i) => from + i)

// 層ごとの [名前, 件数, 候補]。候補は入力と同じ形の条件
export function holdoutStrata(candidates = ADOPTED_CANDIDATES) {
  const split = 'holdout'
  const text = (x) => (x.d === 1n ? String(x.n) : `${x.n}/${x.d}`)
  const words = (C, n, M) => ({ family: 'words', label: `cf:C=${C}:n=${n}:M=${M}`, split, C: String(C), n: String(n), M: String(M) })
  const rotation = (label, d, a, b, n) => ({ family: 'rotation', label, split, slope: { d: String(d), a: fracJson(a), b: fracJson(b) }, n: String(n) })
  const uniform = ([a, b], n) => ({ family: 'uniform_slope', label: `unif:a=${text(a)}:b=${text(b)}:n=${n}`, split, a: fracJson(a), b: fracJson(b), n: String(n) })
  const over = (intervals, from, to) => intervals.flatMap((interval) => range(from, to).map((n) => uniform(interval, n)))
  const third = (n) => quotient(n, 3)

  // 傾き (√d−⌊√d⌋)/c。d は200以上399以下の、平方因子を持たない整数
  const irrational = (from, to) =>
    range(200, 399)
      .filter((d) => squarefree(BigInt(d)))
      .flatMap((d) => [1, 2, 3].flatMap((c) => range(from, to).map((n) => rotation(`mech-irr:d=${d}:c=${c}:n=${n}`, d, Q(-isqrt(BigInt(d)), BigInt(c)), Q(1n, BigInt(c)), n))))
  const rational = (parity) =>
    range(335, 376).flatMap((q) =>
      range(1, q - 1)
        .filter((p) => p % 2 === parity && gcd(BigInt(p), BigInt(q)) === 1n && !candidates.excludedRational.includes(`${p}/${q}`))
        .flatMap((p) => [third(q), q - 2, q - 1, q, q + 5].map((n) => rotation(`mech-rat:p=${p}:q=${q}:n=${n}`, 1, Q(BigInt(p), BigInt(q)), ZERO, n))),
    )
  const wide = []
  const narrow = []
  for (const D of [43, 47, 53])
    for (let i = 0; i < D; i++)
      for (let j = i + 1; j <= D; j++) if (i > 0 || j < D) (4 * (j - i) >= D ? wide : narrow).push([Q(BigInt(i), BigInt(D)), Q(BigInt(j), BigInt(D))])

  return [
    ['np-cf1-proved', 2, range(...candidates.proved).map((n) => words(1, n, 2 * n - 4))],
    ['np-cf1-short', 2, range(...candidates.short).flatMap((n) => [n + third(n) - 1, n + third(n), n + quotient(n, 2)].map((M) => words(1, n, M)))],
    ['np-cf2', 2, [23, 24].flatMap((M) => range(5, 14).map((n) => words(2, n, M)))],
    ['np-cf3', 1, [19, 20].flatMap((M) => range(5, 12).map((n) => words(3, n, M)))],
    ['np-mech-irr-small', 2, irrational(3, 40)],
    ['np-mech-irr-medium', 2, irrational(41, 150)],
    ['np-mech-irr-large', 1, irrational(151, 400)],
    ['np-mech-rat-odd', 2, rational(1)],
    ['np-mech-rat-even', 2, rational(0)],
    ['np-mech-cyc', 1, range(201, 260).map((k) => rotation(`mech-cyc:k=${k}`, 1, Q(1n, BigInt(2 * k)), ZERO, 4 * k - 1))],
    ['np-unif-full', 1, candidates.full.map((n) => uniform([ZERO, ONE], n))],
    ['np-unif-wide', 2, over(wide, 12, 24)],
    ['np-unif-narrow', 2, over(narrow, 12, 32)],
    ['np-unif-small', 2, over([...wide, ...narrow], 2, 11)],
    ['iid-np', 1, [18, 19, 20].map((n) => ({ family: 'iid_control', label: `iid-np:n=${n}`, split, n: String(n) }))],
  ]
}

// 層ごとに、sha256(seed + ":" + ラベル) の小さい順に決めた件数をとる。同じハッシュならラベルの昇順
export function selectHoldout(seed, candidates) {
  const cases = []
  for (const [, take, stratum] of holdoutStrata(candidates)) {
    const ranked = stratum.map((c) => [sha256(`${seed}:${c.label}`), c.label, c])
    ranked.sort((x, y) => (x[0] < y[0] ? -1 : x[0] > y[0] ? 1 : x[1] < y[1] ? -1 : 1))
    for (const [, , c] of ranked.slice(0, take)) cases.push(c)
  }
  return `${canonical({ cases, schemaVersion: '1' })}\n`
}

// ---------- コマンド ----------

const FAMILIES = { iid_control: iidCase, words: wordsCase, rotation: rotationCase, uniform_slope: uniformCase }

// 全ての条件を先に検査してから計算する。終了コードは、false の check があれば1、無ければ0
export function runRequest(text, options) {
  const results = parseRequest(text).map((c) => FAMILIES[c.family](c, options))
  const failed = results.some((r) => Object.values(r.checks).includes(false))
  return { output: `${canonical({ results, results_sha256: sha256(canonical(results)), schemaVersion: '1' })}\n`, exitCode: failed ? 1 : 0 }
}

export function main([command, flag, value, ...rest]) {
  try {
    if (command === 'run' && flag === '--request' && value !== undefined && rest.length === 0) {
      let text
      try {
        text = readFileSync(value, 'utf8')
      } catch {
        bad(`入力を読めない: ${JSON.stringify(value)}`)
      }
      const { output, exitCode } = runRequest(text)
      process.stdout.write(output)
      process.exitCode = exitCode // process.exit() は呼ばない（パイプへの出力が途中で切れる）
    } else if (command === 'select-holdout' && flag === '--seed' && rest.length === 0) {
      if (!/^[0-9a-f]{64}$/.test(value ?? '')) bad('種が小文字の十六進64桁ではない')
      process.stdout.write(selectHoldout(value))
    } else bad('使い方: run --request <path> | select-holdout --seed <64桁の十六進>')
  } catch (error) {
    if (!(error instanceof InputError)) throw error
    process.stderr.write(`necklace_premise_nuts_theorem: ${error.message}\n`)
    process.exitCode = 2
  }
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) main(process.argv.slice(2))
