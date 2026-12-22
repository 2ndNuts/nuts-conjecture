#!/usr/bin/env node
// 偏差帯形ナッツ定理の実装B（Node の標準だけ）。
// 正本: tasks/band-nuts-theorem-20261125/design-contract.md と adopted-proposal.md。
// 進め方は定義どおり: 回転コイン族は全ての区間で中点から列を作り、帯つき族の omega は全ての組 (a,s) を並べる。
// 数は BigInt の組で厳密に持つ。浮動小数点は、証拠になる値にも並べ替えにも使わない。

import { createHash } from 'node:crypto'
import { readFileSync } from 'node:fs'
import { pathToFileURL } from 'node:url'

const NA = 'not_applicable'
const MARKOV = [1, 2, 3, 5, 8]

// ---------- 数 ----------

const abs = (x) => (x < 0n ? -x : x)

export function gcd(a, b) {
  a = abs(a)
  b = abs(b)
  while (b) [a, b] = [b, a % b]
  return a
}

// BigInt の割り算は0へ向けて切り捨てるので、床は自分で直す（b>0）
export function floorDiv(a, b) {
  const q = a / b
  return a % b < 0n ? q - 1n : q
}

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
    return { p: p / g, q: q / g, c: c / g }
  }
  // p+q√d の符号（Design Contract 10節）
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
    rat: (n, m) => mk(BigInt(n), 0n, BigInt(m)),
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
const ratJson = (x) => fracJson(x.p, x.c)

// ---------- 正規のJSON ----------

// キーは符号位置の昇順、空白なし。値は文字列、真偽、配列、オブジェクトだけ（数値型は使わない）
export function canonical(v) {
  if (typeof v === 'string') return JSON.stringify(v)
  if (typeof v === 'boolean') return v ? 'true' : 'false'
  if (Array.isArray(v)) return `[${v.map(canonical).join(',')}]`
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
  const have = Object.keys(v).sort().join(',')
  if (have !== [...keys].sort().join(',')) bad(`${where}: キーが ${keys.join(',')} と一致しない`)
}

function integer(v, where) {
  if (typeof v !== 'string' || !/^(0|-?[1-9][0-9]*)$/.test(v)) bad(`${where}: 整数の文字列ではない`)
  return BigInt(v)
}

function atLeastOne(v, where) {
  const x = integer(v, where)
  if (x < 1n) bad(`${where}: 1以上ではない`)
  return Number(x)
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
    const base = ['family', 'label', 'split']
    let out
    if (c.family === 'rotation') {
      requireKeys(c, [...base, 'alpha', 'n'], where)
      out = { alpha: parseAlpha(c.alpha, `${where}.alpha`), n: atLeastOne(c.n, `${where}.n`) }
    } else if (c.family === 'band') {
      requireKeys(c, [...base, 'K', 'T', 'n', 'method'], where)
      out = { K: atLeastOne(c.K, `${where}.K`), T: atLeastOne(c.T, `${where}.T`), n: atLeastOne(c.n, `${where}.n`), method: c.method }
      if (out.T <= out.n) bad(`${where}: T が n 以下`)
      if (c.method !== 'omega' && c.method !== 'prefix') bad(`${where}.method: omega でも prefix でもない`)
    } else if (c.family === 'iid_control') {
      if (c.features === 'rotation') {
        requireKeys(c, [...base, 'features', 'alpha', 'n'], where)
        out = { features: c.features, alpha: parseAlpha(c.alpha, `${where}.alpha`), n: atLeastOne(c.n, `${where}.n`) }
      } else if (c.features === 'band') {
        requireKeys(c, [...base, 'features', 'n'], where)
        out = { features: c.features, n: atLeastOne(c.n, `${where}.n`) }
      } else bad(`${where}.features: rotation でも band でもない`)
    } else bad(`${where}.family: 知らない族`)
    if (typeof c.label !== 'string' || !/^[\x20-\x7e]+$/.test(c.label)) bad(`${where}.label: 空でない印字できるASCIIではない`)
    if (labels.has(c.label)) bad(`${where}.label: 重複`)
    labels.add(c.label)
    if (!['exploration', 'validation', 'holdout'].includes(c.split)) bad(`${where}.split: 知らない値`)
    return { family: c.family, label: c.label, split: c.split, ...out }
  })
}

const alphaJson = (alpha) => ({ ...field(alpha.d).json(alpha), d: String(alpha.d) })

// ---------- 基準の区分と表（三つの族に共通） ----------

// 通常の基準の区分のキー。引数は列だけ
export function commonKeys(history) {
  const n = history.length
  const B = history[n - 1]
  let ones = 0
  for (const ch of history) if (ch === '1') ones++
  let run = 1
  while (run < n && history[n - 1 - run] === B) run++
  const keys = { none: '', face: `B=${B}`, count: `c=${ones}`, count_face: `c=${ones}|B=${B}`, run: `B=${B}|r=${run}` }
  for (const k of MARKOV) if (k <= n) keys[`markov_${k}`] = history.slice(n - k)
  return keys
}

const comparisonOrder = (n, last) => ['none', 'face', 'count', 'count_face', 'run', ...MARKOV.filter((k) => k <= n).map((k) => `markov_${k}`), ...last]

const addBig = (x, y) => x + y

// 区分ごとに、重み w と、次が表の重み w1 を足す
function tally(tables, keys, w, w1, add) {
  for (const name in keys) {
    const table = (tables[name] ??= new Map())
    const e = table.get(keys[name])
    if (e) {
      e[0] = add(e[0], w)
      e[1] = add(e[1], w1)
    } else table.set(keys[name], [w, w1])
  }
}

// 区分の表（key → [w, w1]、体 F の元）から、key のバイトの昇順の行と、Brier risk E[p(1−p)] を作る
function predictor(F, buckets, json, withTable) {
  let risk = F.zero
  const table = [...buckets.keys()].sort().map((key) => {
    const [w, w1] = buckets.get(key)
    risk = F.add(risk, F.div(F.mul(w1, F.sub(w, w1)), w))
    return { key, p: json(F.div(w1, w)), w: json(w) }
  })
  const out = { brier: json(risk), classes: String(table.length) }
  if (withTable) out.table = table
  return { risk, out }
}

// 整数の重みの表を、総数で割った分数の表に直す
const asFractions = (buckets, total) => new Map([...buckets].map(([key, [w, w1]]) => [key, [QQ.mk(w, 0n, total), QQ.mk(w1, 0n, total)]]))

// ---------- 回転コイン族: 生成（方法E） ----------

// 区切り frac(−tγ) と frac(1/2−tγ)（from≤t<to）を、厳密な比較で昇順に並べ、重なりを一つにする
function cuts(F, gamma, from, to) {
  const points = []
  for (let t = from; t < to; t++) {
    const turn = F.mul(F.int(t), gamma)
    points.push(F.frac(F.sub(F.zero, turn)), F.frac(F.sub(F.half, turn)))
  }
  points.sort(F.cmp)
  return points.filter((x, i) => i === 0 || !F.eq(x, points[i - 1]))
}

// 区切りの間 [lo,hi) と、その中点。最後の間は1まで
const intervals = (F, points) =>
  points.map((lo, i) => {
    const hi = i + 1 < points.length ? points[i + 1] : F.one
    return { lo, hi, mid: F.mul(F.add(lo, hi), F.half) }
  })

// 定義 x_t = 1{frac(Φ+tγ) ≥ 1/2} で x_0..x_{len-1} を作る
export function coinsAt(F, phi, gamma, len) {
  let out = ''
  for (let t = 0; t < len; t++) out += F.cmp(F.frac(F.add(phi, F.mul(F.int(t), gamma))), F.half) >= 0 ? '1' : '0'
  return out
}

// 全ての区間で、中点から定義どおりに x_0..x_{n+h-1} を作る。
// 返すのは Φ の昇順の「状態」（列 x_0..x_{n-1} が同じで隣り合う区間のまとまり）と、未来の列ごとの重み
export function enumerate(F, alpha, n, h) {
  const states = []
  for (const { lo, hi, mid } of intervals(F, cuts(F, alpha, 0, n + h))) {
    const x = coinsAt(F, mid, alpha, n + h)
    const history = x.slice(0, n)
    const future = x.slice(n)
    const w = F.sub(hi, lo)
    let s = states[states.length - 1]
    if (!s || s.history !== history) states.push((s = { history, lo, hi, w: F.zero, futures: new Map() }))
    s.hi = hi
    s.w = F.add(s.w, w)
    s.futures.set(future, F.add(s.futures.get(future) ?? F.zero, w))
  }
  return states
}

// 状態ごとの、長さ h の未来の分布（全列挙）。同じ分布は同じ文字列になる
export const futureLaws = (F, alpha, n, h) =>
  enumerate(F, alpha, n, h).map((s) => [...s.futures].map(([future, w]) => `${future}:${F.key(F.div(w, s.w))}`).sort().join(' '))

// R4 の補題の判定。長さ h の未来の区切りで円周を弧に分け、状態ごとに、
// 区切りをまたぐなら -1、またがないなら入る弧の番号を返す
export function lemmaArcs(F, alpha, n, h, states) {
  const points = cuts(F, alpha, n, n + h)
  return states.map(({ lo, hi }) => {
    let a = 0 // lo 以下の区切りの数
    let b = points.length
    while (a < b) {
      const mid = (a + b) >> 1
      if (F.cmp(points[mid], lo) <= 0) a = mid + 1
      else b = mid
    }
    if (a < points.length && F.cmp(points[a], hi) < 0) return -1
    return (a + points.length - 1) % points.length // 最初の区切りより前は、最後の弧（円周をまたぐ弧）
  })
}

// 区切りをまたがない状態のどの二つも、同じ弧に入らない
export const separates = (arcs) => {
  const inside = arcs.filter((a) => a >= 0)
  return new Set(inside).size === inside.length
}

// 最初の位置 θ∈[0,1) の全部にわたる、#{j<len: frac(θ+jγ) ≥ 1/2} の種類（整数の昇順）
function onesOverStarts(F, gamma, len) {
  const kinds = new Set()
  for (const { mid } of intervals(F, cuts(F, gamma, 0, len))) {
    let ones = 0
    for (const ch of coinsAt(F, mid, gamma, len)) if (ch === '1') ones++
    kinds.add(ones)
  }
  return [...kinds].sort((x, y) => x - y)
}

// ---------- 回転コイン族: 特徴 ----------

// 引数は列と既知の α だけ（x_n、Φ は受け取らない）。族に入らない列にも値を返す
export function rotationFeatures(history, alpha) {
  const F = field(alpha.d)
  const n = history.length
  const beta = F.mul(F.int(2), alpha)
  let flips = 0n
  let H = 0n
  let binary = true
  let delta = F.zero // 反転の偏差 δ_j = jβ − F_j
  let min = F.zero
  let max = F.zero
  for (let j = 1; j < n; j++) {
    if (history[j] !== history[j - 1]) flips++
    const share = F.mul(F.int(j), beta)
    const e = flips - F.floor(share) // 取り分の切り上げ e_j
    if (e !== 0n && e !== 1n) binary = false
    H += e
    delta = F.sub(share, F.int(flips))
    if (F.cmp(delta, min) < 0) min = delta
    if (F.cmp(delta, max) > 0) max = delta
  }
  const u = F.sub(delta, min)
  const v = F.sub(max, delta)
  let c20 = 0
  let c21 = 0
  for (let t = 0; t < n; t++) if (history[t] === '1') t % 2 ? c21++ : c20++
  return { B: history[n - 1], H, u, v, valid: F.cmp(F.add(u, v), F.one) < 0, binary, c20, c21 }
}

// 回転コイン族の全部の基準の区分のキー。C_n は valid(H) か invalid
function rotationKeys(history, alpha) {
  const f = rotationFeatures(history, alpha)
  const C = f.valid ? `H=${f.H}` : 'invalid'
  const keys = commonKeys(history)
  keys.BV = `B=${f.B}|c20=${f.c20}|c21=${f.c21}`
  keys.BC = `B=${f.B}|${C}`
  keys.BVC = `${keys.BV}|${C}`
  keys.full_history = history
  return { keys, f }
}

// ---------- 回転コイン族: 閉じた式（方法F。生成の部品を呼ばない） ----------

function closedForms(F, alpha, n) {
  const beta = F.mul(F.int(2), alpha)
  const theta = F.frac(F.inv(beta))
  const tau = [] // 閾値 τ_j = 1 − frac(jβ)（j=1..n）
  for (let j = 1; j <= n; j++) tau.push(F.sub(F.one, F.frac(F.mul(F.int(j), beta))))
  // R_H(k): k ごとに 0、1、τ_1..τ_{k-1} を並べ直し、τ_k の両隣までの距離 a,b から ab/(a+b)。重なれば0
  const RH = tau.map((t, i) => {
    const points = [F.zero, F.one, ...tau.slice(0, i)].sort(F.cmp)
    const above = points.findIndex((x) => F.cmp(x, t) >= 0)
    if (F.eq(points[above], t)) return F.zero
    const a = F.sub(t, points[above - 1])
    const b = F.sub(points[above], t)
    return F.div(F.mul(a, b), F.add(a, b))
  })
  return { beta, face: F.mul(beta, F.sub(F.one, beta)), run: F.mul(beta, F.mul(theta, F.sub(F.one, theta))), RH }
}

// 次に反転する確率（R5 の1）
const flipFormula = (F, u, v, beta) =>
  F.cmp(v, beta) >= 0 ? F.zero : F.cmp(u, F.sub(F.one, beta)) >= 0 ? F.one : F.div(F.sub(beta, v), F.sub(F.sub(F.one, u), v))

// ---------- 回転コイン族: 一件 ----------

// closedAlpha は閉じた式の側に渡す α。いつも c.alpha で、test だけが別の値を渡して check が偽になることを確かめる
function rotationCase(c, closedAlpha = c.alpha) {
  const { alpha, n } = c
  const F = field(alpha.d)
  const json = F.json
  const irrational = alpha.d !== 1n
  const beta = F.mul(F.int(2), alpha)
  const m = F.floor(F.inv(beta))
  const theta = F.frac(F.inv(beta))
  const expected = irrational || BigInt(n) < beta.c ? 2 * n : 2 * Number(beta.c)
  const cyclic = !irrational && alpha.p === 1n && alpha.c % 4n === 0n && BigInt(n) === alpha.c
  const k = n >> 2 // 周期ネックレスの条件（n=4k）のときだけ使う
  const cf = closedForms(F, closedAlpha, n)

  // 方法E: 列ごとの重み w と、次が表の重み w1
  const states = enumerate(F, alpha, n, 1)
  const rows = new Map()
  for (const s of states) {
    const r = rows.get(s.history) ?? { w: F.zero, w1: F.zero }
    rows.set(s.history, { w: F.add(r.w, s.w), w1: F.add(r.w1, s.futures.get('1') ?? F.zero) })
  }

  const tables = {}
  const synergy = {}
  const table = []
  let total = F.zero
  let binaryOk = true
  let probabilityOk = true
  let flipOk = true
  let fingerprintOk = true
  for (const [history, { w, w1 }] of rows) {
    const { keys, f } = rotationKeys(history, alpha)
    tally(tables, keys, w, w1, F.add)
    total = F.add(total, w)
    const p = F.div(w1, w)
    if (!f.binary || !f.valid) binaryOk = false
    if (!F.eq(w, F.mul(F.half, F.sub(F.sub(F.one, f.u), f.v)))) probabilityOk = false
    if (!F.eq(f.B === '0' ? p : F.sub(F.one, p), flipFormula(F, f.u, f.v, cf.beta))) flipOk = false
    if (cyclic) {
      // R3: 観測した一周期を円環にし、長さ 2k で表が k 個の窓の始まりを全て求める
      // ponytail: 窓ごとに数え直す（一件で O(n³)）。n が数千になるなら、始まりを一つ進めるごとの差分の更新に替える
      const starts = []
      for (let s = 0; s < n; s++) {
        let ones = 0
        for (let i = 0; i < 2 * k; i++) if (history[(s + i) % n] === '1') ones++
        if (ones === k) starts.push(s)
      }
      const mod = (x, y) => Number(((x % BigInt(y)) + BigInt(y)) % BigInt(y))
      const fingerprint = mod(BigInt(k) - f.H / 2n, 2 * k)
      if (f.H % 2n !== 0n || starts.length !== 2 || starts.some((s) => s % (2 * k) !== fingerprint)) fingerprintOk = false
      const coarse = mod(-f.H / 2n, k)
      const probe = history[k - 1]
      tally(synergy, { BV: `${f.B}|${probe}`, BC: `${f.B}|${coarse}`, BVC: `${f.B}|${probe}|${coarse}` }, w, w1, F.add)
    }
    table.push({ f, history, wKey: F.key(w), uvKey: `${f.B}|${F.key(f.u)}|${F.key(f.v)}`, row: { B: f.B, H: String(f.H), history, p: json(p), u: json(f.u), v: json(f.v), w: json(w) } })
  }
  // 状態の表は (B,H) の整数としての昇順
  const order = (x, y) => (x < y ? -1 : x > y ? 1 : 0)
  table.sort((x, y) => order(x.f.B, y.f.B) || order(x.f.H, y.f.H) || order(x.history, y.history))
  const tableRows = table.map((t) => t.row)
  const kinds = (pick) => new Set(table.map(pick)).size
  const stateCount = kinds((t) => `${t.f.B}|${t.f.H}`) // (B,H) の種類の数
  const lengthKinds = kinds((t) => t.wKey) // 区間の長さの種類の数

  const R = {}
  const predictors = {}
  for (const name in tables) {
    const { risk, out } = predictor(F, tables[name], json, !['BC', 'BVC', 'full_history'].includes(name))
    R[name] = risk
    predictors[name] = out
  }
  const RHn = R.full_history
  const ks = MARKOV.filter((x) => x <= n)
  const runApplies = BigInt(n) >= m + 2n

  // 選択収束（R1、R1b）。規則の法 s=1..4
  const selection = [1, 2, 3, 4].map((s) => {
    const gamma = F.mul(F.int(s), alpha)
    if (!irrational) {
      const L = Number(alpha.c / gcd(BigInt(s), alpha.c))
      return { s, L, ones: onesOverStarts(F, gamma, L), good: [] }
    }
    const good = []
    for (let q = 1; q <= 64; q++) {
      const x = F.mul(F.int(q), gamma)
      const p = F.floor(F.add(x, F.half)) // q·sα に最も近い整数
      const error = F.sub(x, F.int(p))
      const distance = F.sign(error) < 0 ? F.sub(F.zero, error) : error
      if (gcd(p, BigInt(q)) !== 1n || F.cmp(F.mul(F.int(q), distance), F.one) >= 0) continue
      good.push({ q, p, worst: Math.max(...onesOverStarts(F, gamma, q).map((S) => Math.abs(2 * S - q))) })
    }
    return { s, good }
  })

  // 状態を分ける未来の長さ（R4）。h=2,4,8,… ごとに、定義どおりに判定する
  const horizonApplies = !irrational || n <= 160
  let horizon = null
  if (horizonApplies) for (let h = 2; h <= 65536 && horizon === null; h *= 2) if (separates(lemmaArcs(F, alpha, n, h, states))) horizon = h
  const lawsApply = n <= 21 && horizon !== null && horizon <= 1024
  const distinctLaws = (h) => new Set(futureLaws(F, alpha, n, h)).size

  const checks = {
    total_probability_is_one: F.eq(total, F.one),
    state_count_matches: rows.size === expected,
    roundup_bits_are_binary: binaryOk,
    bh_bijective: stateCount === rows.size,
    uv_bijective: kinds((t) => t.uvKey) === rows.size,
    history_probability_matches: probabilityOk,
    flip_formula_matches: flipOk,
    face_risk_closed_form: F.eq(R.face, cf.face),
    full_history_risk_closed_form: F.eq(RHn, cf.RH[n - 1]),
    full_history_risk_nonincreasing: cf.RH.every((x, i) => i === 0 || F.cmp(x, cf.RH[i - 1]) <= 0),
    strict_over_face_matches_theorem: F.cmp(RHn, R.face) < 0 === n >= 2,
    run_risk_closed_form: runApplies ? F.eq(R.run, cf.run) : NA,
    strict_over_run_matches_theorem: F.cmp(RHn, R.run) < 0 === (F.sign(theta) !== 0 && BigInt(n) >= 2n * m + 1n),
    markov_risk_matches_shorter_history: ks.every((x) => F.eq(R[`markov_${x}`], cf.RH[x - 1])),
    state_risk_equals_full_history: F.eq(R.BC, RHn) && F.eq(R.BVC, RHn),
    no_predictor_beats_full_history: Object.values(R).every((x) => F.cmp(x, RHn) >= 0),
    interval_length_kinds_at_most_three: lengthKinds <= 3,
    future_partition_separates_states: horizonApplies ? horizon !== null : NA,
    future_laws_brute_force_agrees: lawsApply ? distinctLaws(horizon) === states.length && (horizon < 4 || distinctLaws(horizon / 2) < states.length) : NA,
    selection_cycle_balance: irrational ? NA : selection.every(({ L, ones }) => ones.join() === (L % 2 === 0 ? [L / 2] : [(L - 1) / 2, (L + 1) / 2]).join()),
    selection_certificate: irrational ? selection.every(({ good }) => good.every((g) => g.worst <= 3)) : NA,
    cyclic_reproduction: NA,
    cyclic_fingerprint_correspondence: cyclic ? fingerprintOk : NA,
    cyclic_synergy_reproduction: NA,
  }
  if (cyclic) {
    const r = F.rat(1, 2 * k)
    const face = (B, p) => {
      const e = tables.face.get(`B=${B}`)
      return e !== undefined && F.eq(e[0], F.half) && F.eq(F.div(e[1], e[0]), p)
    }
    checks.cyclic_reproduction =
      stateCount === 4 * k && F.eq(R.face, F.rat(2 * k - 1, 4 * k * k)) && face('0', r) && face('1', F.sub(F.one, r)) && F.sign(R.run) === 0 && F.sign(RHn) === 0 && F.eq(R.BV, R.face)
    if (k >= 2) {
      const risk = (name) => predictor(F, synergy[name], json, false).risk
      checks.cyclic_synergy_reproduction = F.eq(risk('BV'), F.rat(k - 1, 2 * k * k)) && F.eq(risk('BC'), F.rat(1, 4 * k)) && F.sign(risk('BVC')) === 0
    }
  }

  const closed = { face: json(cf.face), full_history: json(cf.RH[n - 1]), run: runApplies ? json(cf.run) : NA }
  for (const x of ks) closed[`markov_${x}`] = json(cf.RH[x - 1])
  return {
    family: c.family,
    label: c.label,
    split: c.split,
    alpha: alphaJson(alpha),
    n: String(n),
    derived: { beta: json(beta), irrational, q_beta: irrational ? 'infinite' : String(beta.c), m: String(m), theta: json(theta) },
    enumeration: { histories: String(rows.size), total_probability: json(total) },
    state: {
      count: String(stateCount),
      expected_count: String(expected),
      interval_length_kinds: String(lengthKinds),
      table_inline: n <= 34,
      table_sha256: sha256(canonical(tableRows)),
      table: n <= 34 ? tableRows : [],
    },
    predictors,
    closed_forms: closed,
    comparisons: comparisonOrder(n, ['BV']).map((baseline) => {
      const gap = F.sub(R[baseline], R.BC)
      return { baseline, gap: json(gap), strict: F.sign(gap) > 0 }
    }),
    selection: selection.map(({ s, L, ones, good }) => ({
      s: String(s),
      cycle_length: irrational ? NA : String(L),
      cycle_ones: irrational ? [] : ones.map(String),
      good_denominators: good.map((g) => ({ q: String(g.q), p: String(g.p), max_abs_2S_minus_q: String(g.worst) })),
    })),
    minimality: { horizon: !horizonApplies ? 'not_computed' : horizon === null ? 'not_found' : String(horizon) },
    checks,
  }
}

// ---------- 帯つき一様コイン族 ----------

// 特徴 (u,v)。引数は列だけ（K、a、x_n は受け取らない）。振れ幅が K を超える列も切り詰めない
export function bandFeatures(history) {
  let W = 0
  let min = 0
  let max = 0
  for (const ch of history) {
    W += ch === '1' ? 1 : -1
    if (W < min) min = W
    if (W > max) max = W
  }
  return { u: W - min, v: max - W }
}

// N_j(ℓ): 水位 ℓ から始めて [0,K] にとどまる長さ j の歩みの数（j=0..T）
export function transfer(K, T) {
  const N = [new Array(K + 1).fill(1n)]
  for (let j = 1; j <= T; j++) N.push(N[j - 1].map((_, l) => (l > 0 ? N[j - 1][l - 1] : 0n) + (l < K ? N[j - 1][l + 1] : 0n)))
  return N
}

// 方法E（prefix）: 長さ n の列を全て並べ、両立する a ごとに、続き方の数を N_r で数える。重みが0の列は出さない
function* prefixRows(K, n, r, N) {
  for (let i = 0; i < 2 ** n; i++) {
    const history = i.toString(2).padStart(n, '0')
    let W = 0
    let min = 0
    let max = 0
    for (const ch of history) {
      W += ch === '1' ? 1 : -1
      if (W < min) min = W
      if (W > max) max = W
    }
    let w = 0n
    let w1 = 0n
    for (let a = -min; a <= K - max; a++) {
      w += N[r][a + W]
      if (a + W + 1 <= K) w1 += N[r - 1][a + W + 1]
    }
    if (w > 0n) yield [history, w, w1]
  }
}

// 方法E（omega）: 全ての組 (a,s) を並べ、定義どおりに帯の条件を調べる（水位が帯を出たら次の組へ）。
// 列ごとの行 [列, 組の数, 次が表の組の数, 未来の列ごとの組の数] と、U0 の検査に使う数を返す
function omegaRows(K, T, n) {
  const s = new Int8Array(T).fill(-1) // 歩み。s[0] が最初で、辞書式の順に進める
  const text = (from, to) => Array.from(s.subarray(from, to), (x) => (x === 1 ? '1' : '0')).join('')
  const rows = []
  let size = 0n
  let found = 0n // 組が一つ以上ある列の数
  let inRange = 0n // 振れ幅が K 以下の列の数
  let weightOk = true
  let row = [text(0, n), 0n, 0n, new Map()]
  for (;;) {
    let W = 0
    let min = 0
    let max = 0
    for (let t = 0; t < T && max - min <= K; t++) {
      W += s[t]
      if (W < min) min = W
      if (W > max) max = W
    }
    if (max - min <= K) inRange++
    let tuples = 0
    for (let a = 0; a <= K; a++) {
      let level = a
      let t = 0
      for (; t < T; t++) {
        level += s[t]
        if (level < 0 || level > K) break
      }
      if (t === T) tuples++
    }
    if (tuples > 0) {
      found++
      if (tuples !== K + 1 - (max - min)) weightOk = false
      const count = BigInt(tuples)
      const future = text(n, T)
      size += count
      row[1] += count
      if (s[n] === 1) row[2] += count
      row[3].set(future, (row[3].get(future) ?? 0n) + count)
    }
    let t = T - 1
    while (t >= 0 && s[t] === 1) s[t--] = -1
    if (t >= 0) s[t] = 1
    if (t < n) {
      if (row[1] > 0n) rows.push(row)
      if (t < 0) break
      row = [text(0, n), 0n, 0n, new Map()]
    }
  }
  return { rows, size, sequenceWeightOk: weightOk && found === inRange }
}

function bandCase(c) {
  const { K, T, n, method } = c
  const r = T - n
  const N = transfer(K, T)
  const omega = method === 'omega' ? omegaRows(K, T, n) : null

  const tables = {}
  const states = new Map() // (u,v) → 状態
  const full = new Map() // (w,w1) が同じ列をまとめた、列の全体の区分
  let total = 0n
  let histories = 0
  let uvOk = true
  let wideOk = true
  for (const [history, w, w1, futures] of omega ? omega.rows : prefixRows(K, n, r, N)) {
    histories++
    total += w
    const { u, v } = bandFeatures(history)
    tally(tables, commonKeys(history), w, w1, addBig)
    let st = states.get(`${u},${v}`)
    if (!st) states.set(`${u},${v}`, (st = { u, v, histories: 0, w: 0n, w1: 0n, first: [w, w1], futures: new Map() }))
    st.histories++
    st.w += w
    st.w1 += w1
    // 状態の中の全ての列で π_H が同じなら、π_H = π_{u,v}
    if (w1 * st.first[0] !== st.first[1] * w) uvOk = false
    for (const [future, count] of futures ?? []) st.futures.set(future, (st.futures.get(future) ?? 0n) + count)
    tally({ full }, { full: `${w},${w1}` }, w, w1, addBig)
    // U6: |π_H − 1/2| ≤ T/(2(2K+2−T))
    if (K >= T && abs(2n * w1 - w) * BigInt(2 * K + 2 - T) > BigInt(T) * w) wideOk = false
  }

  const R = {}
  const predictors = {}
  for (const name in tables) {
    const { risk, out } = predictor(QQ, asFractions(tables[name], total), ratJson, true)
    R[name] = risk
    predictors[name] = out
  }
  const uvBuckets = new Map([...states].map(([key, st]) => [key, [st.w, st.w1]]))
  for (const [name, buckets, classes] of [['uv', uvBuckets, states.size], ['full_history', full, histories]]) {
    const { risk, out } = predictor(QQ, asFractions(buckets, total), ratJson, false)
    R[name] = risk
    predictors[name] = { ...out, classes: String(classes) }
  }

  const list = [...states.values()].sort((x, y) => x.u - y.u || x.v - y.v)
  // U1 の二つ目の式: π = 1/2 + (G_{r-1}(v) − G_{r-1}(u)) / (2Z)、Z = Σ_{ℓ=u..K−v} N_r(ℓ)
  const G = (x) => (x <= K ? N[r - 1][x] : 0n) + (x >= 1 ? N[r - 1][x - 1] : 0n)
  const closedOk = list.every((st) => {
    let Z = 0n
    for (let l = st.u; l <= K - st.v; l++) Z += N[r][l]
    return st.w1 * 2n * Z === st.w * (Z + G(st.v) - G(st.u))
  })
  const reflectionOk = list.every((st) => {
    const other = states.get(`${st.v},${st.u}`)
    return !other || st.w1 * other.w + other.w1 * st.w === st.w * other.w
  })

  // 状態ごとの未来の分布（r≤16）。水位 ℓ∈[u,K−v] から始まる歩みを全て並べて作る（U1 の事後分布）
  let distinct = null
  let futureOk = true
  if (r <= 16) {
    const stays = [] // stays[ℓ][f] = 1: 水位 ℓ から、未来の列 f（先頭の歩みが最上位のビット）で帯にとどまる
    for (let l = 0; l <= K; l++) {
      const row = new Uint8Array(2 ** r)
      for (let f = 0; f < 2 ** r; f++) {
        let level = l
        let i = 0
        for (; i < r; i++) {
          level += (f >> (r - 1 - i)) & 1 ? 1 : -1
          if (level < 0 || level > K) break
        }
        row[f] = i === r ? 1 : 0
      }
      stays.push(row)
    }
    const laws = new Set()
    for (const st of list) {
      const counts = new Array(2 ** r).fill(0)
      for (let l = st.u; l <= K - st.v; l++) for (let f = 0; f < 2 ** r; f++) counts[f] += stays[l][f]
      const walkTotal = BigInt(counts.reduce((x, y) => x + y, 0))
      const g = counts.reduce((x, y) => {
        while (y) [x, y] = [y, x % y]
        return x
      }, 0)
      laws.add(counts.map((x) => x / g).join(',')) // 比が同じ分布は、同じ文字列になる
      if (omega) {
        // 全ての組 (a,s) から直接作った分布と比べる
        for (let f = 0; f < 2 ** r; f++) {
          const direct = st.futures.get(f.toString(2).padStart(r, '0')) ?? 0n
          if (direct * walkTotal !== BigInt(counts[f]) * st.w) futureOk = false
        }
      }
    }
    distinct = laws.size
  }

  let prefixOk = true
  if (omega) {
    const direct = new Map(omega.rows.map(([history, w, w1]) => [history, `${w},${w1}`]))
    let seen = 0
    for (const [history, w, w1] of prefixRows(K, n, r, N)) {
      seen++
      if (direct.get(history) !== `${w},${w1}`) prefixOk = false
    }
    if (seen !== direct.size) prefixOk = false
  }

  const maxCount = ((K + 1) * (K + 2)) / 2 - 1
  const checks = {
    omega_size_matches_transfer_count: omega ? omega.size === N[T].reduce(addBig) : NA,
    sequence_weight_is_K_plus_1_minus_range: omega ? omega.sequenceWeightOk : NA,
    prefix_weights_match_brute_force: omega ? prefixOk : NA,
    reflection_symmetry: QQ.eq(R.none, QQ.rat(1, 4)) && reflectionOk,
    uv_prediction_equals_history_prediction: uvOk,
    uv_closed_form_matches: closedOk,
    uv_risk_equals_full_history: QQ.eq(R.uv, R.full_history),
    no_predictor_beats_full_history: Object.values(R).every((x) => QQ.cmp(x, R.full_history) >= 0),
    strict_over_count_matches_theorem: QQ.cmp(R.uv, R.count) < 0 === ((K >= 2 && n >= 2) || (K === 1 && n % 2 === 0)),
    state_count_within_bound: states.size <= maxCount,
    minimality_when_horizon_ge_K: K <= r && r <= 16 ? distinct === states.size : NA,
    future_law_matches_brute_force: omega && r <= 16 ? futureOk : NA,
    wide_band_bound: K >= T ? wideOk : NA,
  }
  return {
    family: c.family,
    label: c.label,
    split: c.split,
    K: String(K),
    T: String(T),
    n: String(n),
    method,
    enumeration: { omega_size: String(omega ? omega.size : total), histories: String(histories) },
    state: {
      count: String(states.size),
      max_count: String(maxCount),
      table: list.map((st) => ({ u: String(st.u), v: String(st.v), histories: String(st.histories), p: fracJson(st.w1, st.w), w: fracJson(st.w, total) })),
    },
    predictors,
    comparisons: comparisonOrder(n, []).map((baseline) => {
      const gap = QQ.sub(R[baseline], R.uv)
      return { baseline, gap: ratJson(gap), strict: QQ.sign(gap) > 0 }
    }),
    minimality: { horizon: r <= 16 ? String(r) : 'not_computed', distinct_future_laws: r <= 16 ? String(distinct) : 'not_computed' },
    checks,
  }
}

// ---------- 負の対照（独立な公平コイン） ----------

// 長さ n の全ての列と次の一回。2^{n+1} 個の同じ重みの原子
export function* iidAtoms(n) {
  for (let i = 0; i < 2 ** n; i++) {
    const history = i.toString(2).padStart(n, '0')
    yield [history, 0]
    yield [history, 1]
  }
}

// 原子を、列だけから作ったキーで数える。keysOf に渡すのは列 x_0..x_{n-1} だけで、x_n は渡さない
export function tallyAtoms(atoms, keysOf) {
  const tables = {}
  let count = 0n
  for (const [history, next] of atoms) {
    count++
    tally(tables, keysOf(history), 1n, BigInt(next), addBig)
  }
  return { atoms: count, tables }
}

// 区分ごとに、次が表の原子がちょうど半分かを整数で確かめる
export function iidPredictors({ atoms, tables }) {
  const predictors = {}
  for (const name in tables) {
    const { out } = predictor(QQ, asFractions(tables[name], atoms), ratJson, false)
    predictors[name] = { ...out, all_half: [...tables[name].values()].every(([w, w1]) => 2n * w1 === w) }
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

function iidCase(c) {
  const { n } = c
  const keysOf = (history) => {
    const { none, ...keys } = c.features === 'rotation' ? rotationKeys(history, c.alpha).keys : commonKeys(history)
    if (c.features === 'band') {
      const { u, v } = bandFeatures(history)
      keys.uv = `${u},${v}`
      keys.full_history = history
    }
    return keys
  }
  const counted = tallyAtoms(iidAtoms(n), keysOf)
  const predictors = iidPredictors(counted)
  // C_n が invalid の列の数。列ごとに原子は二つ
  let invalidAtoms = 0n
  for (const [key, [w]] of counted.tables.BC ?? []) if (key.endsWith('invalid')) invalidAtoms += w
  return {
    family: c.family,
    label: c.label,
    split: c.split,
    features: c.features,
    ...(c.features === 'rotation' ? { alpha: alphaJson(c.alpha) } : {}),
    n: String(n),
    atoms: String(counted.atoms),
    invalid_prefixes: String(invalidAtoms / 2n),
    predictors,
    checks: iidChecks(n, counted.atoms, predictors),
  }
}

// ---------- 封印の後に選ぶ条件（Design Contract 11.4節と、採用案の「設計の変更」） ----------

// 層ごとの [名前, 件数, 候補]。候補は入力と同じ形の条件
export function holdoutStrata() {
  const reduced = (num, den) => fracJson(BigInt(num), BigInt(den))
  const squarefree = (d) => {
    for (let i = 2; i * i <= d; i++) if (d % (i * i) === 0) return false
    return true
  }
  const coprime = (p, q) => gcd(BigInt(p), BigInt(q)) === 1n
  const split = 'holdout'
  const rotation = (label, alpha, n) => ({ family: 'rotation', label, split, alpha, n: String(n) })
  const band = (K, T, n, method) => ({ family: 'band', label: `band:K=${K}:T=${T}:n=${n}:${method}`, split, K: String(K), T: String(T), n: String(n), method })
  const rational = (p, q, n) => rotation(`rot-rat:p=${p}:q=${q}:n=${n}`, { d: '1', a: reduced(p, q), b: reduced(0, 1) }, n)

  // rot-irr の族: α = (√d − ⌊√d⌋)/c ≥ 1/20
  const irrational = []
  for (let d = 10; d <= 199; d++) {
    if (d === 14 || !squarefree(d)) continue
    const root = Number(isqrt(BigInt(d)))
    for (const c of [2, 3, 4, 5]) if (400 * d >= (c + 20 * root) ** 2) irrational.push({ d, c, alpha: { d: String(d), a: reduced(-root, c), b: reduced(1, c) } })
  }
  const irr = (from, to) => {
    const out = []
    for (const { d, c, alpha } of irrational) for (let n = from; n <= to; n++) out.push(rotation(`rot-irr:d=${d}:c=${c}:n=${n}`, alpha, n))
    return out
  }

  const cyc = []
  for (let k = 100; k <= 199; k++) if (![104, 115, 119, 139, 161, 164].includes(k)) cyc.push(rotation(`rot-cyc:k=${k}`, { d: '1', a: reduced(1, 4 * k), b: reduced(0, 1) }, 4 * k))

  // 周期ネックレスの条件そのもの（p=1、q が4の倍数、n=q）は rot-cyc の層が受け持つので除く
  const even = []
  for (let q = 50; q <= 300; q += 2)
    for (let p = 1; 2 * p < q; p++)
      if (coprime(p, q)) for (const n of [q >> 2, q / 2 - 1, q / 2, q, q + 3]) if (!(p === 1 && q % 4 === 0 && n === q)) even.push(rational(p, q, n))
  const odd = []
  for (let q = 51; q <= 299; q += 2) for (let p = 1; 2 * p < q; p++) if (coprime(p, q)) for (const n of [q - 1, q, q + 2]) odd.push(rational(p, q, n))

  // 帯の層で除く条件: 探索で全部を見た (K,n) と、11.2節に名前のある (K,T,n)
  const named = new Set(['3,16,8', '4,20,10', '6,24,12', '12,30,12', '2,14,11', '3,15,12', '4,16,12', '8,16,12', '9,15,11', '1,13,11', '1,14,12', '16,14,11', '4,26,14', '6,28,16', '9,30,17', '3,30,15', '11,29,13', '30,15,12'])
  const unused = (K, T, n) => !((K === 5 && n === 11) || (K === 6 && (n === 11 || n === 12))) && !named.has(`${K},${T},${n}`)
  const bands = (method, Ks, ns, Ts) => {
    const out = []
    for (const K of Ks) for (const n of ns) for (const T of Ts(K, n)) if (unused(K, T, n)) out.push(band(K, T, n, method))
    return out
  }
  const range = (from, to) => Array.from({ length: to - from + 1 }, (_, i) => from + i)
  const wide = []
  for (const T of range(12, 16)) for (const K of range(T, 3 * T)) for (const n of range(11, T - 1)) if (unused(K, T, n)) wide.push(band(K, T, n, 'prefix'))

  const iidRot = []
  for (const { d, c, alpha } of irrational) for (const n of range(6, 12)) iidRot.push({ family: 'iid_control', label: `iid-rot:d=${d}:c=${c}:n=${n}`, split, features: 'rotation', alpha, n: String(n) })

  return [
    ['rot-irr-small', 2, irr(16, 63)],
    ['rot-irr-medium', 2, irr(65, 159)],
    ['rot-irr-large', 2, irr(161, 399)],
    ['rot-cyc', 3, cyc],
    ['rot-rat-even', 3, even],
    ['rot-rat-odd', 2, odd],
    ['band-omega', 2, bands('omega', range(2, 9), range(11, 13), (K, n) => range(n + 1, 16))],
    ['band-prefix', 3, bands('prefix', range(2, 10), range(11, 19), (K, n) => range(n + K, n + K + 6))],
    ['band-K1-odd', 1, bands('omega', [1], [11, 13, 15, 17, 19], (K, n) => range(n + 1, n + 6))],
    ['band-K1-even', 1, bands('omega', [1], [12, 14, 16, 18], (K, n) => range(n + 1, n + 6))],
    ['band-wide', 2, wide],
    ['iid-rot', 1, iidRot],
    ['iid-band', 1, [6, 7, 10, 13].map((n) => ({ family: 'iid_control', label: `iid-band:n=${n}`, split, features: 'band', n: String(n) }))],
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

function computeCase(c, closedAlpha) {
  return c.family === 'rotation' ? rotationCase(c, closedAlpha) : c.family === 'band' ? bandCase(c) : iidCase(c)
}

// 全ての条件を先に検査してから計算する。終了コードは、false の check があれば1、無ければ0
export function runRequest(text, closedAlpha) {
  const results = parseRequest(text).map((c) => computeCase(c, closedAlpha))
  const failed = results.some((r) => Object.values(r.checks).includes(false))
  return { output: `${canonical({ results, results_sha256: sha256(canonical(results)), schemaVersion: '1' })}\n`, exitCode: failed ? 1 : 0 }
}

function main([command, flag, value, ...rest]) {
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
    process.stderr.write(`band_nuts_theorem: ${error.message}\n`)
    process.exitCode = 2
  }
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) main(process.argv.slice(2))
