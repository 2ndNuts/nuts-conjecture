// ネックレス前提形ナッツ定理の実装B（experiments/necklace_premise_nuts_theorem.mjs）の test。
// 実行: node --test tests/necklace_premise_nuts_theorem_node.test.mjs
// 期待値は、採用案の照合点、Design Contract の14節、二つの提案が挙げた値と、この test の中の素朴な再計算である。
// 実装Aの成果物には依らない。validation の条件と、封印の後の候補は、計算しない。
// 封印の前の照合の条件は、提案Aの5.1節が名前を挙げた一件（mech-rat:p=1:q=4:n=7）だけを使う。

import assert from 'node:assert/strict'
import { spawnSync } from 'node:child_process'
import { readFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { before, describe, it } from 'node:test'
import { fileURLToPath } from 'node:url'
import {
  DESIGN_CANDIDATES,
  InputError,
  Q,
  add,
  balancedCount,
  balancedWords,
  baselineKeys,
  breakpoints,
  canonical,
  ceilLog2,
  cmp,
  coinComponents,
  coinLaw,
  countOnes,
  div,
  doublingHolds,
  enumerateFair,
  eq,
  farey,
  field,
  flipWord,
  floorDiv,
  gcd,
  historyRisk,
  holdoutStrata,
  iidAtoms,
  iidKeys,
  iidPredictors,
  isBalanced,
  isCentralFair,
  isEvenCountForm,
  isqrt,
  maxExtension,
  maxWindowDifference,
  mechanicalWord,
  mul,
  pairLaw,
  pairWords,
  parseRequest,
  premiseKey,
  rotationClosedForms,
  runRequest,
  selectHoldout,
  sha256,
  sigma,
  sub,
  tallyAtoms,
  trapezoidProbability,
  undeterminedCount,
  uniformClosedForms,
  uniformLaws,
  windowExtremes,
  wordProbability,
  wordsClosedForms,
} from '../experiments/necklace_premise_nuts_theorem.mjs'

const here = dirname(fileURLToPath(import.meta.url))
const SCRIPT = join(here, '../experiments/necklace_premise_nuts_theorem.mjs')
const CHECKS = join(here, '../tasks/necklace-premise-nuts-theorem-20261125/checks')
const NA = 'not_applicable'

// ---------- 入力と期待値を書く道具 ----------

const frac = (num, den = 1) => ({ den: String(den), num: String(num) })
const q = (n, d = 1) => Q(BigInt(n), BigInt(d))
const rat = (p, den) => ({ a: frac(p, den), b: frac(0), d: '1' })
const GOLD = { a: frac(3, 2), b: frac(-1, 2), d: '5' } // (3−√5)/2
const GOLD2 = { a: frac(3), b: frac(-1), d: '5' } // 3−√5
const ROOT2 = { a: frac(-1), b: frac(1), d: '2' } // √2−1
const iid = (n) => ({ family: 'iid_control', label: `iid-np:n=${n}`, n: String(n), split: 'exploration' })
const cf = (C, n, M) => ({ C: String(C), M: String(M), family: 'words', label: `cf:C=${C}:n=${n}:M=${M}`, n: String(n), split: 'exploration' })
const mech = (label, slope, n) => ({ family: 'rotation', label, n: String(n), slope, split: 'exploration' })
const mechRat = (p, den, n) => mech(`mech-rat:p=${p}:q=${den}:n=${n}`, rat(p, den), n)
const text = (x) => (x.den === '1' ? x.num : `${x.num}/${x.den}`)
const unif = (a, b, n) => ({ a, b, family: 'uniform_slope', label: `unif:a=${text(a)}:b=${text(b)}:n=${n}`, n: String(n), split: 'exploration' })
const request = (...cases) => JSON.stringify({ cases, schemaVersion: '1' })
const run = (cases, options) => {
  const { output, exitCode } = runRequest(request(...cases), options)
  return { ...JSON.parse(output), exitCode, output }
}
const one = (c, options) => run([c], options).results[0]
const falseChecks = (r) => Object.keys(r.checks).filter((k) => r.checks[k] === false)
const naChecks = (r) => Object.keys(r.checks).filter((k) => r.checks[k] === NA)
const el = (a, b = frac(0)) => ({ a, b })
const cli = (args, input) => spawnSync(process.execPath, [SCRIPT, ...args], { encoding: 'utf8', input, maxBuffer: 1 << 26 })

// ---------- 素朴な再計算（実装の部品を使わない） ----------

const allWords = (n) => (n === 0 ? [''] : Array.from({ length: 2 ** n }, (_, v) => v.toString(2).padStart(n, '0')))
const ones = (word, s, L) => [...word.slice(s, s + L)].filter((ch) => ch === '1').length
const delta = (word, s, L) => ones(word, s + L, L) - ones(word, s, L)
const everyInterval = (word, ok) => {
  for (let s = 0; s < word.length; s++) for (let L = 1; s + 2 * L <= word.length; L++) if (!ok(s, L)) return false
  return true
}
const naiveFair = (word, C = 1) => everyInterval(word, (s, L) => Math.abs(delta(word, s, L)) <= C)
const naiveEvenForm = (word) => everyInterval(word, (s, L) => ones(word, s, 2 * L) % 2 === 1 || delta(word, s, L) === 0)
const naiveDifference = (word) => {
  let worst = 0
  for (let L = 1; L <= word.length; L++) {
    const counts = []
    for (let s = 0; s + L <= word.length; s++) counts.push(ones(word, s, L))
    worst = Math.max(worst, Math.max(...counts) - Math.min(...counts))
  }
  return worst
}
const naiveBalanced = (word) => naiveDifference(word) <= 1
const reverse = (word) => [...word].reverse().join('')
const complement = (word) => word.replace(/[01]/g, (ch) => (ch === '0' ? '1' : '0'))
const prefixSums = (word) => [...word].reduce((S, ch) => [...S, S.at(-1) + Number(ch)], [0])

// この test だけの、小さい分数（BigInt の組 [分子, 分母]。分母は正）
const R = (n, d = 1n) => {
  const g = ((a, b) => {
    while (b) [a, b] = [b, a % b]
    return a < 0n ? -a : a
  })(n, d)
  return d < 0n ? [-n / g, -d / g] : [n / g, d / g]
}
const rAdd = (x, y) => R(x[0] * y[1] + y[0] * x[1], x[1] * y[1])
const rSub = (x, y) => R(x[0] * y[1] - y[0] * x[1], x[1] * y[1])
const rMul = (x, y) => R(x[0] * y[0], x[1] * y[1])
const rDiv = (x, y) => R(x[0] * y[1], x[1] * y[0])
const rLess = (x, y) => x[0] * y[1] < y[0] * x[1]
const rJson = (x) => ({ den: String(x[1]), num: String(x[0]) })

// 傾きが [a,b] の上で一様なときの、語の確率 (1/(b−a))∫w_+(γ)dγ。分母が語の長さ以下の分数の全部（総当たりで作る）と a,b を分点にした台形則
function naiveUniformProbability(word, a, b) {
  const N = word.length
  const S = prefixSums(word)
  let points = [a, b]
  for (let den = 1; den <= N; den++) for (let p = 0; p <= den; p++) if (rLess(a, R(BigInt(p), BigInt(den))) && rLess(R(BigInt(p), BigInt(den)), b)) points.push(R(BigInt(p), BigInt(den)))
  points = points.sort((x, y) => (rLess(x, y) ? -1 : rLess(y, x) ? 1 : 0)).filter((x, i, all) => i === 0 || rLess(all[i - 1], x))
  const height = (g) => {
    let top = null
    let bottom = null
    for (let j = 0; j <= N; j++) {
      const level = rSub(R(BigInt(S[j])), rMul(R(BigInt(j)), g))
      if (bottom === null || rLess(bottom, level)) bottom = level
      if (top === null || rLess(rAdd(level, R(1n)), top)) top = rAdd(level, R(1n))
    }
    return rLess(bottom, top) ? rSub(top, bottom) : R(0n)
  }
  let integral = R(0n)
  for (let i = 0; i + 1 < points.length; i++) integral = rAdd(integral, rMul(rSub(points[i + 1], points[i]), rAdd(height(points[i]), height(points[i + 1]))))
  return rDiv(integral, rMul(R(2n), rSub(b, a)))
}

// 傾き p/q の回転で作る列の法則。位相を (2j+1)/(2q)（j=0..q−1）に置く。⌊pt/q+(2j+1)/(2q)⌋ は整数の割り算
function naiveRationalLaw(p, den, len) {
  const law = new Map()
  for (let j = 0; j < den; j++) {
    const S = (t) => (2 * p * t + 2 * j + 1 - ((2 * p * t + 2 * j + 1) % (2 * den))) / (2 * den)
    const word = Array.from({ length: len }, (_, t) => S(t + 1) - S(t)).join('')
    law.set(word, (law.get(word) ?? 0) + 1)
  }
  return law // 語 → 位相の数（確率はこれを q で割る）
}

// 回転コイン x_t=1{frac(Φ+tα)≥1/2}（α=p/(2q)）の法則。Φ を (2i+1)/(4q)（i=0..2q−1）に置く
function naiveCoinLaw(p, den, len) {
  const law = new Map()
  for (let i = 0; i < 2 * den; i++) {
    const coins = Array.from({ length: len }, (_, t) => ((2 * i + 1 + 2 * t * p) % (4 * den) >= 2 * den ? '1' : '0')).join('')
    law.set(coins, (law.get(coins) ?? 0) + 1)
  }
  return law // 列 → Φ の数（確率はこれを 2q で割る）
}

// ---------- 探索の53件（登録した入力の exploration の行）。一度だけ計算して、いくつかの test で使う ----------

const exploration = JSON.parse(readFileSync(join(CHECKS, 'registered-request.json'), 'utf8')).cases.filter((c) => c.split === 'exploration')
let explored
const result = (label) => explored.results.find((r) => r.label === label)
before(() => {
  explored = run(exploration)
})

// 採用案が words の族に足した六つのキーを外した形（二つの提案が一致した値は、この形のもの）
const ADDED_CHECKS = ['short_extension_forces_balanced_prefix', 'stabilization_matches_formula', 'window_difference_within_short_bound']
const ADDED_CLOSED_FORMS = ['short_room', 'short_window_bound', 'stabilization']
const beforeAddition = (r) => {
  if (r.family !== 'words') return r
  const copy = JSON.parse(JSON.stringify(r))
  for (const k of ADDED_CHECKS) delete copy.checks[k]
  for (const k of ADDED_CLOSED_FORMS) delete copy.closed_forms[k]
  return copy
}

// ====================================================================

describe('数', () => {
  it('BigInt の割り算を床に直す。最大公約数。整数の平方根', () => {
    assert.equal(floorDiv(7n, 2n), 3n)
    assert.equal(floorDiv(-7n, 2n), -4n)
    assert.equal(floorDiv(7n, -2n), -4n)
    assert.equal(floorDiv(-8n, 2n), -4n)
    assert.equal(gcd(-12n, 18n), 6n)
    assert.equal(gcd(0n, 5n), 5n)
    for (let n = 0n; n < 2000n; n++) {
      const r = isqrt(n)
      assert.ok(r * r <= n && (r + 1n) * (r + 1n) > n)
    }
    assert.equal(isqrt(10n ** 80n), 10n ** 40n)
    assert.equal(isqrt(10n ** 80n - 1n), 10n ** 40n - 1n)
    assert.throws(() => isqrt(-1n), RangeError)
  })

  it('分数は既約で、分母は正。比較は差の符号で決める', () => {
    assert.deepEqual(Q(6n, -4n), { n: -3n, d: 2n })
    assert.deepEqual(Q(0n, 7n), { n: 0n, d: 1n })
    assert.throws(() => Q(1n, 0n), RangeError)
    assert.deepEqual(add(q(1, 3), q(1, 6)), q(1, 2))
    assert.deepEqual(sub(q(1, 3), q(1, 2)), q(-1, 6))
    assert.deepEqual(mul(q(2, 3), q(3, 4)), q(1, 2))
    assert.deepEqual(div(q(2, 3), q(-4, 9)), q(-3, 2))
    assert.equal(cmp(q(1, 3), q(2, 7)), 1)
    assert.equal(cmp(q(-1, 3), q(-2, 7)), -1)
    assert.equal(cmp(q(2, 4), q(1, 2)), 0)
    assert.ok(eq(q(2, 4), q(1, 2)))
  })

  it('Q(√d) の符号、床関数、逆数（偏差帯形の採用案の七つの値と、985√2−1393>0）', () => {
    const F2 = field(2n)
    const F5 = field(5n)
    assert.equal(F2.sign(F2.el(q(1393), q(-985))), -1)
    assert.equal(F2.sign(F2.el(q(3363), q(-2378))), 1)
    assert.equal(F2.sign(F2.el(q(-1393), q(985))), 1)
    assert.equal(F5.floor(F5.el(q(3, 2), q(-1, 2))), 0n)
    assert.equal(F2.floor(F2.el(q(0), q(-1))), -2n)
    assert.equal(F5.floor(F5.el(q(1, 2), q(-1, 2))), -1n)
    assert.equal(F2.floor(F2.scale(F2.el(q(-1), q(1)), Q(10n ** 40n, 7n))), 591733660532992926859555320299568683670n)
    assert.deepEqual(F5.inv(F5.el(q(3, 2), q(-1, 2))), F5.el(q(3, 2), q(1, 2)))
    assert.deepEqual(F5.mul(F5.el(q(3, 2), q(-1, 2)), F5.el(q(3, 2), q(1, 2))), F5.el(q(1)))
  })

  it('符号は、a と b の符号の組み合わせの全部で正しい。frac は [0,1) に入り、天井は床の裏返し', () => {
    const F = field(3n)
    assert.equal(F.sign(F.el(q(0), q(0))), 0)
    assert.equal(F.sign(F.el(q(2), q(0))), 1)
    assert.equal(F.sign(F.el(q(0), q(-1, 5))), -1)
    assert.equal(F.sign(F.el(q(1), q(1))), 1)
    assert.equal(F.sign(F.el(q(-1), q(-1))), -1)
    assert.equal(F.sign(F.el(q(7, 4), q(-1))), 1) // 1.75−1.732…
    assert.equal(F.sign(F.el(q(-7, 4), q(1))), -1)
    assert.equal(F.sign(F.el(q(17, 10), q(-1))), -1) // 1.7−1.732…
    assert.equal(F.cmp(F.el(q(0), q(1)), F.el(q(173, 100))), 1)
    for (const x of [F.el(q(-5, 2), q(1, 3)), F.el(q(7), q(-4)), F.el(q(1, 9), q(2, 7)), F.el(q(-3))]) {
      const part = F.frac(x)
      assert.ok(F.sign(part) >= 0 && F.cmp(part, F.el(q(1))) < 0)
      assert.equal(F.ceil(x), -F.floor(F.scale(x, q(-1))))
    }
    assert.equal(F.ceil(F.el(q(3))), 3n)
    assert.equal(F.floor(F.el(q(-3))), -3n)
    assert.equal(F.ceil(F.el(q(0), q(1))), 2n)
    // d=1 では、ただの分数
    const F1 = field(1n)
    assert.equal(F1.floor(F1.el(q(-7, 2))), -4n)
    assert.deepEqual(F1.div(F1.el(q(1, 2)), F1.el(q(3, 4))), F1.el(q(2, 3)))
  })

  it('Farey の列、Euler の関数から作る g(n) と r(n)、⌈log2⌉', () => {
    assert.deepEqual(farey(5).map(([p, den]) => `${p}/${den}`).join(' '), '0/1 1/5 1/4 1/3 2/5 1/2 3/5 2/3 3/4 4/5 1/1')
    assert.deepEqual([1, 2, 3, 4, 5, 6].map((n) => String(balancedCount(n))), ['2', '4', '8', '14', '24', '36'])
    assert.equal(balancedCount(12), 224n)
    assert.equal(balancedCount(16), 498n)
    assert.equal(balancedCount(48), 11926n)
    assert.deepEqual([4, 6, 12, 16].map((n) => String(undeterminedCount(n))), ['10', '18', '58', '96'])
    for (let n = 1; n <= 30; n++) assert.equal(balancedCount(n + 1) - balancedCount(n), undeterminedCount(n))
    assert.deepEqual([1n, 2n, 3n, 4n, 5n, 1024n, 1025n].map(ceilLog2), [0, 1, 2, 2, 3, 10, 11])
  })
})

describe('正規のJSON', () => {
  it('キーは符号位置の昇順で、空白を入れない', () => {
    assert.equal(canonical({ b: ['x', true, false], B: 'y', a: { z: '1', y: [] } }), '{"B":"y","a":{"y":[],"z":"1"},"b":["x",true,false]}')
  })

  it('数値と null を受け取ったら止まる', () => {
    assert.throws(() => canonical({ a: 1 }), TypeError)
    assert.throws(() => canonical([null]), TypeError)
    assert.throws(() => canonical({ a: 1n }), TypeError)
    assert.throws(() => canonical({ a: undefined }), TypeError)
  })

  it('標準出力は正規のJSONと改行一つで、ダイジェストは改行を入れない', () => {
    const { output, results, results_sha256: digest, schemaVersion } = run([iid(3), mechRat(1, 3, 2)])
    assert.equal(schemaVersion, '1')
    assert.equal(output, `${canonical({ results, results_sha256: digest, schemaVersion })}\n`)
    assert.equal(digest, sha256(canonical(results)))
    assert.deepEqual(results.map((r) => r.label), ['iid-np:n=3', 'mech-rat:p=1:q=3:n=2'])
    assert.ok(!/[^\x20-\x7e\n]/.test(output))
  })
})

describe('照合点', () => {
  // 採用案の1節。二つの提案が、互いを見ずに書いて一致した、一件ぶんの正規のJSON（末尾の改行なし）のバイト数と SHA-256
  const AGREED = [
    [iid(4), 1243, '75db098ab274cfe0243a9fbcf6c3c506892d2258f85c301405711f0a496cf3eb'],
    [mechRat(2, 5, 3), 1972, 'c0b43fb2bd1a157b617adfd53d248869c96fb59ae7ccb63836129ba6d1aace6c'],
    [mech('mech-cyc:k=1', rat(1, 2), 3), 1669, '49a54278484668706ff0a1acd75c0111ecabedfc47f3d30e93be53ec75b2fb68'],
    [unif(frac(0), frac(1), 2), 3467, 'b876589576604f346946746fca6437b2fdbd44d1acd8c0dd6cca1920aadfdc0d'],
  ]

  it('cf でない四件を、一件ずつバイトで再現する', () => {
    for (const [c, bytes, digest] of AGREED) {
      const line = canonical(one(c))
      assert.equal(Buffer.byteLength(line), bytes, c.label)
      assert.equal(sha256(line), digest, c.label)
    }
  })

  it('cf の二件は、足したキーを外した形が二つの提案の値に、足した形が提案Bの値に一致する', () => {
    const six = one(cf(1, 6, 8))
    const four = one(cf(2, 4, 6))
    assert.equal(Buffer.byteLength(canonical(beforeAddition(six))), 754)
    assert.equal(sha256(canonical(beforeAddition(six))), '2abfeb7089cc1aa0cba56c5dcf6ceb7d3bb601e088c4474034656e573b76cb88')
    assert.equal(Buffer.byteLength(canonical(beforeAddition(four))), 750)
    assert.equal(sha256(canonical(beforeAddition(four))), '7000c18537ba624846a80842f3be110f6bfd7c4c6e8c081ffba25cf96fa63972')
    // 片方の提案だけの値（参考）
    assert.equal(sha256(canonical(six)), '39f3f49b098b8226f17c245ad0e00764b15a4e1623f0ce3ad70b817acbdd0976')
    assert.equal(sha256(canonical(four)), '3b18e86954ca23b2ef28034dccbc5da962aab170976f15a2fdb8174f141b517d')
    assert.deepEqual(six.closed_forms, { balanced: '36', pair_words: NA, proved_room: '8', short_room: '8', short_window_bound: '1', stabilization: '8', window_bound: '1' })
    assert.deepEqual(four.closed_forms, { balanced: '14', pair_words: '10', proved_room: '4', short_room: '5', short_window_bound: '3', stabilization: NA, window_bound: '3' })
    assert.deepEqual(ADDED_CHECKS.map((k) => six.checks[k]), [true, true, true])
    assert.deepEqual(ADDED_CHECKS.map((k) => four.checks[k]), [NA, NA, true])
  })

  it('六件を並べた run の results_sha256（足したキーを外した形）', () => {
    const cases = [iid(4), cf(1, 6, 8), cf(2, 4, 6), mechRat(2, 5, 3), mech('mech-cyc:k=1', rat(1, 2), 3), unif(frac(0), frac(1), 2)]
    assert.equal(sha256(canonical(run(cases).results.map(beforeAddition))), '9ea64364528826f883fe11a5e11461eb8c1b8319f87ebd9d79806f6daa90b698')
  })

  it('無理数の小さい条件（提案Bの値。参考）', () => {
    const r = one(mech('mech-alg:d=5:a=3/2:b=-1/2:n=2', GOLD, 2))
    assert.equal(sha256(canonical(r)), '98441a0191c387a21d5762c7abab7f90bfc0be5b5c5904c9d0eeac3be913a0b5')
    assert.deepEqual(r.table.map((row) => row.word), ['00', '01', '10'])
    assert.deepEqual(r.predictors.full_history.brier, el(frac(-11, 2), frac(5, 2)))
  })

  // 提案Bの3.3節の一覧（探索の53件の、一件ぶんの SHA-256 の先頭16桁。順は登録の順）。cf の15件は、キーを足す前の形の値
  const LISTED = `iid-np:n=6 dfc35497a927436d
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
unif:a=2/5:b=3/5:n=8 26f3375d36677c8a`
    .split('\n')
    .map((line) => line.split(' '))

  it('探索の53件は、登録の順が一覧と同じで、全部の check が true か not_applicable', () => {
    assert.deepEqual(exploration.map((c) => c.label), LISTED.map(([label]) => label))
    assert.equal(explored.exitCode, 0)
    for (const r of explored.results) assert.deepEqual(falseChecks(r), [], r.label)
  })

  it('探索の53件の、一件ごとのダイジェスト（cf でない38件はそのまま、cf の15件は足したキーを外した形）', () => {
    explored.results.forEach((r, i) => assert.equal(sha256(canonical(beforeAddition(r))).slice(0, 16), LISTED[i][1], r.label))
  })

  it('探索の53件を並べた results_sha256（足したキーを外した形で、二つの提案の値）', () => {
    assert.equal(sha256(canonical(explored.results.map(beforeAddition))), '454ebdd5040e19abb7d4b31994b505de8b3b2e9e87d13ccaca8e712ad41ffc59')
    assert.equal(explored.results_sha256, sha256(canonical(explored.results)))
  })
})

describe('恒等式', () => {
  // どんな数の並び S(0..M) でも成り立つ（K0）。mu は長さ L の二つの窓を D だけずらしたときの差、D2 は中央のずれ
  const identities = (S, M) => {
    const D2 = (s, L) => S[s + 2 * L] - 2 * S[s + L] + S[s]
    const mu = (i, L, D) => S[i + L + D] - S[i + D] - S[i + L] + S[i]
    let checked = 0
    for (let i = 0; i <= M; i++)
      for (let L = 1; i + L <= M; L++)
        for (let D = 1; i + L + D <= M; D++) {
          const m = Math.min(L, D)
          const X = Math.max(L, D)
          const b = i + L + D
          assert.equal(mu(i, L, D), mu(i, D, L)) // K0 の1
          if (L === D) assert.equal(mu(i, L, D), D2(i, L)) // K0 の2
          if (L !== D && i + 2 * X <= M) assert.equal(2 * mu(i, L, D), D2(i, L) + D2(i, D) - D2(i + 2 * m, X - m)) // K0 の3
          if (L !== D && b - 2 * X >= 0) assert.equal(2 * mu(i, L, D), D2(b - 2 * L, L) + D2(b - 2 * D, D) - D2(b - 2 * X, X - m)) // K0 の4
          if (D >= L) assert.equal(D === L ? 0 : mu(i, 2 * L, D - L), 2 * mu(i, L, D) - D2(i, L) - D2(i + D - L, L)) // K0 の5（二倍の恒等式）
          if (L !== D && (L + D) % 2 === 0) assert.equal(mu(i, L, D), D2(i, (L + D) / 2) - D2(i + m, (X - m) / 2)) // 余地の要らない2本の形
          checked++
        }
    return checked
  }

  it('K0 の3、4、5 と2本の形: でたらめな整数の並び', () => {
    let seed = 20261125
    const next = () => (seed = (seed * 48271) % 2147483647)
    let checked = 0
    for (let round = 0; round < 40; round++) {
      const M = 6 + (next() % 20)
      checked += identities(Array.from({ length: M + 1 }, () => (next() % 2001) - 1000), M)
    }
    assert.ok(checked > 20000)
  })

  it('K0 の恒等式と |μ|≤min(L,D)、K1 の偶奇と帰納法の一歩: 長さ12以下の全ての二値の語', () => {
    for (let n = 1; n <= 12; n++)
      for (const word of allWords(n)) {
        const S = prefixSums(word)
        identities(S, n)
        for (let i = 0; i < n; i++)
          for (let L = 1; i + L <= n; L++)
            for (let D = 1; i + L + D <= n; D++) assert.ok(Math.abs(S[i + L + D] - S[i + D] - S[i + L] + S[i]) <= Math.min(L, D))
        for (let s = 0; s < n; s++)
          for (let L = 1; s + 2 * L <= n; L++) {
            const D2 = (t, K) => S[t + 2 * K] - 2 * S[t + K] + S[t]
            assert.equal(((D2(s, L) % 2) + 2) % 2, (S[s + 2 * L] - S[s]) % 2) // K1 の1
            if (L >= 2) assert.equal(D2(s + 1, L - 1), D2(s, L) + Number(word[s]) - Number(word[s + 2 * L - 1])) // K1 の帰納法の一歩
          }
      }
  })
})

describe('語の定義', () => {
  it('窓を一つずつずらして数える判定が、定義どおりに数え直した判定と同じ（長さ10以下の全ての語）', () => {
    for (let n = 0; n <= 10; n++)
      for (const word of allWords(n)) {
        for (const C of [1, 2, 3]) assert.equal(isCentralFair(word, C), naiveFair(word, C), word)
        assert.equal(isEvenCountForm(word), naiveEvenForm(word), word)
        assert.equal(maxWindowDifference(word), naiveDifference(word), word)
        assert.equal(isBalanced(word), naiveBalanced(word), word)
      }
    assert.equal(countOnes('0110100', 1, 4), 3)
    assert.deepEqual(windowExtremes('00110'), { max: [0, 1, 2, 2, 2, 2], min: [0, 0, 0, 1, 2, 2] })
  })

  it('001011 と 110100 は中央公平だが balanced でない。長さ6では、この二つだけ', () => {
    const odd = allWords(6).filter((word) => naiveFair(word) && !naiveBalanced(word))
    assert.deepEqual(odd, ['001011', '110100'])
    for (const word of odd) assert.ok(isCentralFair(word) && isEvenCountForm(word) && !isBalanced(word))
    assert.equal(premiseKey('001011'), 's=fair')
    assert.equal(premiseKey('0011'), 's=unfair')
    assert.equal(premiseKey('0001'), 's=balanced|next=0') // 00011 は 00 と 11 を含む
    assert.equal(premiseKey('1110'), 's=balanced|next=1')
    assert.equal(premiseKey('0101'), 's=balanced|next=both')
    assert.equal(premiseKey('0010'), 's=balanced|next=both')
  })

  it('K1: 中央公平と、偶数の区間だけの形は、長さ12以下の全ての語で同じ。K2 の4と5: 長さ5以下では balanced と同じで、balanced なら中央公平', () => {
    for (let n = 1; n <= 12; n++)
      for (const word of allWords(n)) {
        assert.equal(naiveFair(word), naiveEvenForm(word), word)
        if (naiveBalanced(word)) assert.ok(naiveFair(word), word)
        if (n <= 5) assert.equal(naiveFair(word), naiveBalanced(word), word)
      }
  })

  it('中央公平な語の数（長さ1から12）と、balanced な語の数、次が決まらない語の数', () => {
    const fair = []
    const balanced = []
    const undetermined = []
    for (let n = 1; n <= 12; n++) {
      const words = allWords(n)
      fair.push(words.filter((word) => naiveFair(word)).length)
      balanced.push(words.filter(naiveBalanced).length)
      undetermined.push(words.filter((word) => naiveBalanced(word) && naiveBalanced(`${word}0`) && naiveBalanced(`${word}1`)).length)
    }
    assert.deepEqual(fair, [2, 4, 8, 14, 24, 38, 58, 78, 108, 146, 194, 238])
    assert.deepEqual(balanced.map(BigInt), Array.from({ length: 12 }, (_, i) => balancedCount(i + 1)))
    assert.deepEqual(undetermined.map(BigInt), Array.from({ length: 12 }, (_, i) => undeterminedCount(i + 1)))
    assert.deepEqual(balancedWords(7).sort(), allWords(7).filter(naiveBalanced))
  })

  it('左へ一個ずつ伸ばして並べた語が、全ての語から定義どおりに選んだ語と同じ（C=1,2,3）', () => {
    for (const C of [1, 2, 3]) {
      const levels = []
      enumerateFair(C, 11, (m, level) => levels.push([...level].sort()))
      levels.forEach((level, m) => assert.deepEqual(level, allWords(m).filter((word) => naiveFair(word, C)), `C=${C} m=${m}`))
    }
    const counts = []
    enumerateFair(2, 10, (m, level) => counts.push(level.length))
    assert.deepEqual(counts.slice(6), [62, 120, 224, 418, 752])
  })

  it('中央公平な語の数は、長さ48で 12724（balanced は 11926）', () => {
    const counts = []
    let balanced
    enumerateFair(1, 48, (m, level) => {
      counts.push(level.length)
      if (m === 48) balanced = level.filter(isBalanced).length
    })
    assert.equal(counts[48], 12724)
    assert.equal(balanced, 11926)
    assert.deepEqual(counts.slice(0, 13), [1, 2, 4, 8, 14, 24, 38, 58, 78, 108, 146, 194, 238])
  })

  it('K3 の3（倍にする不等式）は、語の先頭から測った形で、定義どおりに調べる', () => {
    assert.ok(doublingHolds('', 1))
    assert.ok(doublingHolds('0101', 1))
    assert.ok(!doublingHolds('0011', 1)) // S(4)=2、S(2)=0
    assert.ok(doublingHolds('0011', 2))
    assert.ok(!doublingHolds('00001111', 3)) // S(8)−2S(4)=4>3
    assert.ok(doublingHolds('00001111', 4))
    for (const word of allWords(8)) {
      const S = prefixSums(word)
      const expected = [2, 4, 8].every((scale) => Math.abs(S[8] - scale * S[8 / scale]) <= scale - 1)
      assert.equal(doublingHolds(word, 1), expected, word)
      if (naiveFair(word)) assert.ok(expected, word)
    }
  })
})

describe('余地', () => {
  it('先頭 n 個の集合と、その数、窓の差を、全ての語からの素朴な再計算と比べる（C=1,2,3）', () => {
    for (const [C, n, M] of [
      [1, 6, 10],
      [1, 7, 9],
      [2, 5, 9],
      [3, 4, 8],
    ]) {
      const r = one(cf(C, n, M))
      const fair = Array.from({ length: M + 1 }, (_, m) => allWords(m).filter((word) => naiveFair(word, C)))
      const prefixes = fair.slice(n).map((level) => new Set(level.map((word) => word.slice(0, n))))
      assert.deepEqual(r.fair_counts, fair.map((level) => String(level.length)))
      assert.deepEqual(r.prefix_counts, prefixes.map((set) => String(set.size)))
      assert.equal(r.prefix_max_window_difference, String(Math.max(...[...prefixes.at(-1)].map(naiveDifference))))
      assert.equal(r.balanced, String(fair[n].filter(naiveBalanced).length))
      // 長さ m まで伸ばせる語は、長さ m の語の先頭に現れる語と同じ
      for (const u of fair[n]) assert.equal(maxExtension(u, C, M), n + prefixes.filter((set) => set.has(u)).length - 1, u)
      assert.deepEqual(falseChecks(r), [])
    }
  })

  it('そろい始める長さ σ(n)（n=1..16）を、定義から求める', () => {
    const expected = [1, 2, 3, 4, 5, 8, 9, 9, 12, 13, 14, 16, 17, 18, 20, 21]
    assert.deepEqual(expected.map((_, i) => sigma(i + 1)), expected)
    expected.forEach((value, i) => {
      const r = one(cf(1, i + 1, 22))
      assert.equal(r.stabilization, String(value))
      assert.equal(r.closed_forms.stabilization, String(value))
      assert.equal(r.checks.stabilization_matches_formula, true)
    })
  })

  it('M=n、not_found、余地の境目（M=2n−5 と 2n−4、M=n+⌊n/3⌋−1 と n+⌊n/3⌋）', () => {
    const same = one(cf(1, 7, 7))
    assert.deepEqual(same.prefix_counts, ['58'])
    assert.equal(same.stabilization, 'not_found')
    assert.equal(same.prefix_max_window_difference, '2')
    assert.deepEqual(naChecks(same), ['long_extension_forces_balanced_prefix', 'pair_process_risk_at_least_eighth', 'pair_words_are_fair', 'prefix_count_at_least_pair_bound', 'short_extension_forces_balanced_prefix', 'window_difference_within_bound', 'window_difference_within_short_bound'])
    assert.deepEqual(falseChecks(same), [])

    const short = one(cf(1, 10, 12)) // σ(10)=13
    assert.equal(short.stabilization, 'not_found')
    assert.equal(short.checks.stabilization_matches_formula, true)
    assert.equal(short.checks.short_extension_forces_balanced_prefix, NA)
    assert.equal(one(cf(1, 10, 13)).stabilization, '13')
    assert.equal(one(cf(1, 10, 13)).checks.short_extension_forces_balanced_prefix, true)

    const below = one(cf(1, 10, 15)) // 2n−5
    const at = one(cf(1, 10, 16)) // 2n−4
    assert.deepEqual([below.checks.long_extension_forces_balanced_prefix, below.checks.window_difference_within_bound], [NA, NA])
    assert.deepEqual([at.checks.long_extension_forces_balanced_prefix, at.checks.window_difference_within_bound], [true, true])
    assert.deepEqual([below.closed_forms.proved_room, below.closed_forms.short_room], ['16', '13'])

    const small = one(cf(1, 1, 3))
    assert.deepEqual([small.balanced, small.stabilization, small.prefix_max_window_difference, small.closed_forms.proved_room], ['2', '1', '0', '1'])
    assert.deepEqual(small.prefix_counts, ['2', '2', '2'])
    assert.deepEqual(falseChecks(small), [])
    const wide = one(cf(3, 1, 2))
    assert.deepEqual(wide.pair, { brier: frac(3, 16), words: '2' })
    assert.equal(wide.closed_forms.pair_words, '2')
    assert.deepEqual(falseChecks(wide), [])
  })

  it('閉じた式: 余地、窓の差の上界、組の語の数', () => {
    assert.deepEqual([1, 2, 3].map((C) => wordsClosedForms(C, 9).windowBound), [1, 3, 4])
    assert.deepEqual([1, 2, 3].map((C) => wordsClosedForms(C, 9).shortWindowBound), [1, 3, 5])
    assert.deepEqual([1, 2, 3, 4, 5, 9, 20].map((n) => wordsClosedForms(1, n).provedRoom), [1, 2, 3, 4, 6, 14, 36])
    assert.deepEqual([1, 2, 3, 5, 6, 20].map((n) => wordsClosedForms(1, n).shortRoom), [1, 2, 4, 6, 8, 26])
    assert.deepEqual([1, 2, 3, 4, 5, 6].map((n) => wordsClosedForms(2, n).pairWords), [2, 4, 6, 10, 14, 22])
  })

  // V_{L,z}=0^z 1 0^L 1 0^(L−1) 1 0^(L−2) 1 0^(L−1)（提案Bの2.2節。提案Aの W_g、1W_g、01W_g と同じ族）
  const V = (L, z) => `${'0'.repeat(z)}1${'0'.repeat(L)}1${'0'.repeat(L - 1)}1${'0'.repeat(L - 2)}1${'0'.repeat(L - 1)}`

  it('K2 の6: 極値の語の族は中央公平で、z=L−1 にするか、右に0を足すと中央公平でなくなる', () => {
    for (let L = 2; L <= 12; L++) {
      for (let z = 0; z <= L - 2; z++) {
        assert.ok(naiveFair(V(L, z)), `L=${L} z=${z}`)
        assert.ok(!naiveFair(`${V(L, z)}0`), `L=${L} z=${z}`)
      }
      assert.ok(!naiveFair(V(L, L - 1)), `L=${L}`)
    }
    assert.ok(!naiveFair('010010110'))
    assert.ok(naiveFair('10010110') && !naiveBalanced('10010110'))
  })

  it('K2 の6: どの n≥6（n≠8）にも、長さ n+⌊n/3⌋−1 の中央公平な語で、先頭 n 個が balanced でないものが在る', () => {
    for (let n = 6; n <= 36; n++) {
      if (n === 8) continue
      const L = (n - (n % 3)) / 3
      const word = n % 3 === 0 ? V(L, 0).slice(1) : V(L, (n % 3) - 1)
      assert.equal(word.length, n + L - 1)
      assert.equal(word.length, sigma(n) - 1)
      assert.ok(naiveFair(word), `n=${n}`)
      assert.ok(!naiveBalanced(word.slice(0, n)), `n=${n}`)
    }
  })

  it('K2 の7（提案Aの補題）: 長さ14以下の、中央公平で balanced でない語は、塊の形の部分を含む', () => {
    // 長さ g の塊 t+1 個（g≥2、t は2以上の偶数）で、1の数が κ−1,κ,…,κ,κ+1 か、その逆
    const hasBlockForm = (word) => {
      for (let g = 2; 3 * g <= word.length; g++)
        for (let t = 2; (t + 1) * g <= word.length; t += 2)
          for (let i = 0; i + (t + 1) * g <= word.length; i++) {
            const blocks = Array.from({ length: t + 1 }, (_, k) => ones(word, i + k * g, g))
            const kappa = blocks[1]
            if (blocks.slice(1, t).every((c) => c === kappa) && Math.abs(blocks[0] - kappa) === 1 && blocks[0] + blocks[t] === 2 * kappa) return true
          }
      return false
    }
    const found = []
    enumerateFair(1, 14, (m, level) => {
      let unbalanced = 0
      for (const word of level) {
        if (naiveBalanced(word)) assert.ok(!hasBlockForm(word), word)
        else {
          assert.ok(hasBlockForm(word), word)
          unbalanced++
        }
      }
      assert.equal(BigInt(level.length - unbalanced), balancedCount(m))
      found.push(unbalanced)
    })
    assert.deepEqual(found.slice(0, 13), [0, 0, 0, 0, 0, 0, 2, 4, 2, 4, 10, 16, 14]) // 中央公平な語の数から g(n) を引いた数
    assert.ok(found[13] > 0 && found[14] > 0)
  })

  it('K2 の3′の証明の段: |μ|≥2C なら、二倍の恒等式で替えた後も小さくならない（C=1 の長さ20、C=2 の長さ14）', () => {
    for (const [C, M] of [
      [1, 20],
      [2, 14],
    ]) {
      let used = 0
      enumerateFair(C, M, (m, level) => {
        if (m !== M) return
        for (const word of level) {
          const S = prefixSums(word)
          const mu = (i, L, D) => S[i + L + D] - S[i + D] - S[i + L] + S[i]
          for (let i = 0; i < M; i++)
            for (let L = 1; i + L < M; L++)
              for (let D = L + 1; i + L + D <= M; D++)
                if (Math.abs(mu(i, L, D)) >= 2 * C) {
                  assert.ok(Math.abs(mu(i, 2 * L, D - L)) >= Math.abs(mu(i, L, D)), word)
                  used++
                }
        }
      })
      assert.ok(used > 0, `C=${C}`)
    }
  })

  it('K2 の3′: 長さ M の語の先頭 n 個（n+⌊n/3⌋≤M）の窓の差は B_C 以下。K2 の3: n≤max で 2n−4≤M なら ⌊3C/2⌋ 以下', () => {
    for (const [C, M] of [
      [1, 14],
      [2, 13],
      [3, 12],
    ]) {
      const { shortWindowBound, windowBound } = wordsClosedForms(C, 1)
      enumerateFair(C, M, (m, level) => {
        if (m !== M) return
        for (let n = 1; n <= M; n++) {
          const worst = Math.max(...new Set(level.map((word) => naiveDifference(word.slice(0, n)))))
          if (n + (n - (n % 3)) / 3 <= M) assert.ok(worst <= shortWindowBound, `C=${C} n=${n}`)
          if (Math.max(n, 2 * n - 4) <= M) assert.ok(worst <= windowBound, `C=${C} n=${n}`)
        }
      })
    }
  })
})

describe('無限の列の有限の面', () => {
  it('K4 の3: 1000… と、0100 の後に 10 を繰り返す列は、先頭のどの長さ（60まで）でも中央公平で balanced。欠けはちょうど1個', () => {
    const first = `1${'0'.repeat(59)}`
    const second = `0100${'10'.repeat(28)}`
    for (const word of [first, second]) {
      assert.equal(word.length, 60)
      for (let m = 1; m <= 60; m++) assert.ok(isCentralFair(word.slice(0, m)) && isEvenCountForm(word.slice(0, m)) && isBalanced(word.slice(0, m)))
      assert.ok(naiveFair(word) && naiveBalanced(word))
    }
    // 欠け: 長さ q の区間の1の数が p でない、区間の始まりの位置（傾き 0/1 と 1/2）
    const defects = (word, p, den) => Array.from({ length: word.length - den + 1 }, (_, s) => s).filter((s) => ones(word, s, den) !== p)
    assert.deepEqual(defects(first, 0, 1), [0])
    assert.deepEqual(defects(second, 1, 2), [2])
    // どちらも、回転で作る列ではない（傾き0は全部0の列だけ。傾き1/2は周期2）
    assert.ok(first !== '0'.repeat(60) && second !== '01'.repeat(30) && second !== '10'.repeat(30))
  })

  it('K4 の2′: やがて周期的な列 u v v v …（|u|≤10、|v|≤6）のうち中央公平なものは490通りで、欠けは0個が70、1個が420（提案Bの2.3節の数）', () => {
    const tally = {}
    for (let a = 0; a <= 10; a++)
      for (let p = 1; p <= 6; p++)
        for (const u of allWords(a))
          for (const v of allWords(p)) {
            if (a > 0 && u[a - 1] === v[p - 1]) continue // u は最短にとる（書き方の重なりは、v の繰り返しと回し方だけ）
            const S = prefixSums((u + v.repeat(2 * a + 5 * p)).slice(0, 3 * a + 5 * p + 6))
            // S(n+p)−S(n) は n≥a で一定なので、s<a+p、L≤a+2p を調べれば、全部の偶数長の区間を調べたことになる
            let fair = true
            for (let s = 0; fair && s < a + p; s++) for (let L = 1; fair && L <= a + 2 * p; L++) if (Math.abs(S[s + 2 * L] - 2 * S[s + L] + S[s]) > 1) fair = false
            if (!fair) continue
            // 傾き p'/q'（既約）と、欠け（c(n,q')≠p' となる n）。n≥a+p は、一周期前と同じ窓になる
            const heads = S[a + p] - S[a]
            const g = Number(gcd(BigInt(heads), BigInt(p)))
            const defects = Array.from({ length: a + p }, (_, n) => n).filter((n) => S[n + p / g] - S[n] !== heads / g)
            assert.ok(defects.every((n) => n < a), `${u} (${v})`) // 欠けは、周期に入る前にしか無い
            const key = `${a === 0 ? 'periodic' : 'skew'}:${defects.length}`
            tally[key] = (tally[key] ?? 0) + 1
          }
    assert.deepEqual(tally, { 'periodic:0': 70, 'skew:1': 420 })
  })

  it('窓の差の上界は、C=2 と C=3 では周期の列でも届く', () => {
    for (const [C, period] of [
      [2, '000101110011'],
      [3, '00001011110011'],
    ]) {
      const word = period.repeat(9).slice(0, 96)
      assert.ok(naiveFair(word, C))
      assert.ok(!naiveFair(word, C - 1))
      assert.equal(naiveDifference(word), (3 * C - ((3 * C) % 2)) / 2)
      assert.ok(isCentralFair(word, C) && maxWindowDifference(word) === wordsClosedForms(C, 1).windowBound)
    }
  })
})

describe('組', () => {
  // 組（01 か 10）を並べた列を、s 個ずらして読んだ、長さ len の語の全部
  const fromPairs = (len, s) => {
    const pairs = (len + s + 1 - ((len + s + 1) % 2)) / 2
    const out = new Map()
    for (let v = 0; v < 2 ** pairs; v++) {
      const word = [...v.toString(2).padStart(pairs, '0')].map((ch) => (ch === '0' ? '01' : '10')).join('').slice(s, s + len)
      out.set(word, (out.get(word) ?? 0) + 1)
    }
    return { out, pairs }
  }

  it('組の語の数（長さ1から6）と、ずらし0と1の語を、組の並びから作った語と比べる', () => {
    assert.deepEqual([1, 2, 3, 4, 5, 6].map((n) => pairWords(n).length), [2, 4, 6, 10, 14, 22])
    for (let len = 1; len <= 9; len++) {
      const mine = pairWords(len)
      for (const s of [0, 1]) assert.deepEqual(mine.filter((w) => w.shifts[s]).map((w) => w.word), [...fromPairs(len, s).out.keys()].sort(), `len=${len} s=${s}`)
      assert.equal(mine.length, wordsClosedForms(2, len).pairWords)
      // 二つのずらしに共通の語は、交互の二つだけ（長さ2以上）
      if (len >= 2) assert.deepEqual(mine.filter((w) => w.shifts[0] && w.shifts[1]).map((w) => w.word), ['01', '10'].map((pair) => pair.repeat(len).slice(0, len)))
    }
  })

  it('組の過程の法則を、（ずらし、組）の同じ重みの原子から作った法則と比べる。定常である', () => {
    for (let len = 1; len <= 8; len++) {
      const law = pairLaw(len)
      const expected = new Map()
      for (const s of [0, 1]) {
        const { out, pairs } = fromPairs(len, s)
        for (const [word, count] of out) expected.set(word, add(expected.get(word) ?? q(0), Q(BigInt(count), 2n ** BigInt(pairs + 1))))
      }
      assert.deepEqual([...law].sort(), [...expected].sort(), `len=${len}`)
      assert.deepEqual([...law.values()].reduce(add), q(1))
      // 先頭の一個を除いた法則と、末尾の一個を除いた法則が同じ
      const cut = (from, to) => {
        const out = new Map()
        for (const [word, p] of law) out.set(word.slice(from, to), add(out.get(word.slice(from, to)) ?? q(0), p))
        return [...out].sort()
      }
      if (len >= 2) assert.deepEqual(cut(1, len), cut(0, len - 1), `len=${len}`)
      if (len >= 2) assert.deepEqual(cut(0, len - 1), [...pairLaw(len - 1)].sort(), `len=${len}`)
    }
  })

  it('組の過程の R_H(n)（n=1..6）は 3/16、1/6、5/32、7/48、9/64、13/96 で、1/8 より大きい', () => {
    const values = [1, 2, 3, 4, 5, 6].map((n) => historyRisk(pairLaw(n + 1), n))
    assert.deepEqual(values, [q(3, 16), q(1, 6), q(5, 32), q(7, 48), q(9, 64), q(13, 96)])
    for (let n = 0; n <= 10; n++) assert.ok(cmp(historyRisk(pairLaw(n + 1), n), q(1, 8)) > 0)
    assert.deepEqual(historyRisk(pairLaw(1), 0), q(1, 4))
  })

  it('組の語は、どれも、ずれ2までの中央公平。頻度が同じ 1/2 の回転の過程は、n≥1 で risk が0', () => {
    for (let len = 1; len <= 12; len++) for (const { word } of pairWords(len)) assert.ok(naiveFair(word, 2), word)
    assert.ok(pairWords(6).some(({ word }) => !naiveFair(word, 1)))
    assert.deepEqual(one(mechRat(1, 2, 2)).predictors.full_history.brier, el(frac(0)))
    const r = one(cf(2, 4, 6))
    assert.deepEqual(r.pair, { brier: frac(7, 48), words: '10' })
    assert.deepEqual([r.checks.pair_words_are_fair, r.checks.prefix_count_at_least_pair_bound, r.checks.pair_process_risk_at_least_eighth], [true, true, true])
  })
})

describe('回転とコイン', () => {
  it('有理数の傾きの表を、位相を (2j+1)/(2q) に置いた素朴な再計算と比べる（n<q−1、n=q−1、n≥q。分子が偶数と奇数）', () => {
    for (const [p, den] of [
      [2, 5],
      [3, 10],
      [5, 12],
      [7, 10],
      [3, 4],
      [1, 6],
      [4, 9],
      [2, 9],
    ])
      for (const n of [1, den - 3, den - 2, den - 1, den, den + 3].filter((v) => v >= 1)) {
        const r = one(mechRat(p, den, n))
        const law = naiveRationalLaw(p, den, n + 1)
        const rows = new Map()
        for (const [word, count] of law) {
          const row = rows.get(word.slice(0, n)) ?? [0, 0]
          rows.set(word.slice(0, n), [row[0] + count, row[1] + (word[n] === '1' ? count : 0)])
        }
        const expected = [...rows].sort().map(([word, [w, w1]]) => ({ p: el(fracJsonOf(q(w1, w))), w: el(fracJsonOf(q(w, den))), word }))
        assert.deepEqual(r.table, expected, r.label)
        assert.equal(r.enumeration.words, String(Math.min(n + 1, den)), r.label)
        assert.equal(r.enumeration.undetermined_words, n + 1 < den ? '1' : '0', r.label)
        assert.equal(r.checks.rational_phase_single_cycle, n >= den ? true : NA, r.label)
        assert.deepEqual(r.derived, { irrational: false, p_parity: p % 2 === 1 ? 'odd' : 'even', q: String(den) }, r.label)
        assert.deepEqual(falseChecks(r), [], r.label)
        // コイン
        const coins = naiveCoinLaw(p, den, n + 1)
        assert.equal(r.coin.words, String(coins.size), r.label)
        assert.equal(coins.size, 2 * rows.size, r.label)
        assert.deepEqual(
          [...coinLaw(field(1n), { a: q(p, den), b: q(0) }, n)].map(([sequence, weight]) => [sequence, weight.a]).sort(),
          [...coins].map(([sequence, count]) => [sequence, q(count, 2 * den)]).sort(),
          r.label,
        )
        assert.deepEqual(r.coin.components, p % 2 === 1 ? '1' : '2', r.label)
        assert.deepEqual(r.coin.heads_per_period, p % 2 === 1 ? [String(den)] : [String((den - 1) / 2), String((den + 1) / 2)], r.label)
      }
  })

  it('傾き 2/5、n=3 と、傾き 3−√5、n=5 と 7 の値（Design Contract の14節）', () => {
    const r = result('mech-rat:p=2:q=5:n=8')
    assert.equal(r.checks.rational_phase_single_cycle, true)
    const small = one(mechRat(2, 5, 3))
    assert.deepEqual([small.enumeration.words, small.enumeration.undetermined_words], ['4', '1'])
    assert.deepEqual(small.predictors.full_history.brier, el(frac(1, 10)))
    assert.deepEqual(small.predictors.none.brier, el(frac(6, 25)))
    const five = one(mech('mech-alg:d=5:a=3:b=-1:n=5', GOLD2, 5))
    assert.equal(five.enumeration.words, '6')
    assert.deepEqual(five.predictors.full_history.brier, el(frac(47), frac(-21)))
    assert.deepEqual(five.predictors.none.brier, el(frac(-11), frac(5)))
    assert.deepEqual(result('mech-alg:d=5:a=3:b=-1:n=7').predictors.full_history.brier, el(frac(47), frac(-21)))
    assert.deepEqual(five.derived, { irrational: true, p_parity: NA, q: 'infinite' })
    assert.deepEqual(five.coin, { components: NA, heads_per_period: [], words: '12' })
    assert.deepEqual(naChecks(five), ['coin_component_count_matches_parity', 'cyclic_family_recovered', 'rational_phase_single_cycle'])
  })

  it('回転で作る列の定義: 切り捨ての形と切り上げの形は、区切りの上でだけ違う', () => {
    const F = field(1n)
    const gamma = F.el(q(2, 5))
    assert.equal(mechanicalWord(F, gamma, F.el(q(0)), 10), '0010100101')
    assert.equal(mechanicalWord(F, gamma, F.el(q(0)), 10, F.ceil), '1010010100') // ⌈2t/5⌉ は 0,1,1,2,2,2,3,3,4,4,4
    assert.equal(mechanicalWord(F, gamma, F.el(q(1, 10)), 10), mechanicalWord(F, gamma, F.el(q(1, 10)), 10, F.ceil))
    assert.deepEqual(breakpoints(F, gamma, 7).map((x) => x.a), [q(0), q(1, 5), q(2, 5), q(3, 5), q(4, 5)])
    const G = field(5n)
    const gold = G.el(q(3, 2), q(-1, 2))
    assert.equal(breakpoints(G, gold, 20).length, 21)
    assert.equal(mechanicalWord(G, gold, G.el(q(0)), 13), '0010010100100')
    // K5: どの窓でも、1の数は ⌊γL⌋ か ⌈γL⌉
    const word = mechanicalWord(G, gold, G.el(q(1, 7)), 60)
    assert.ok(naiveFair(word) && naiveBalanced(word))
    for (let L = 1; L <= 60; L++) for (let s = 0; s + L <= 60; s++) assert.ok([G.floor(G.scale(gold, q(L))), G.ceil(G.scale(gold, q(L)))].includes(BigInt(ones(word, s, L))))
  })

  it('R_H(n) の閉じた式: 有理数では n+1≥q のとき、かつそのときに限り 0。式は ab/(a+b)', () => {
    const F = field(1n)
    for (const [p, den] of [
      [2, 5],
      [3, 7],
      [5, 12],
    ])
      for (let n = 1; n <= den + 2; n++) {
        const closed = rotationClosedForms(F, F.el(q(p, den)), n)
        assert.equal(closed.full.a.n === 0n, n + 1 >= den)
        assert.deepEqual([closed.words, closed.undetermined], [Math.min(n + 1, den), n + 1 < den ? 1 : 0])
        assert.deepEqual(closed.none, F.el(q(p * (den - p), den * den)))
      }
    // 傾き 2/5、n=3: 新しい点 frac(−8/5)=2/5 の前後は 1/5 ずつ
    assert.deepEqual(rotationClosedForms(F, F.el(q(2, 5)), 3).full, F.el(q(1, 10)))
    // 傾き 3/7、n=2: 点は 0,4/7,1/7 と新しい 5/7。前後は 1/7 と 2/7
    assert.deepEqual(rotationClosedForms(F, F.el(q(3, 7)), 2).full, F.el(q(2, 21)))
  })

  it('コイン: 反転の語、成分の数、一周期の表の数', () => {
    assert.equal(flipWord('0011010'), '010111')
    assert.deepEqual(coinComponents(1n, 2n), [2])
    assert.deepEqual(coinComponents(2n, 5n), [2, 3])
    assert.deepEqual(coinComponents(3n, 19n), [19])
    assert.deepEqual(coinComponents(6n, 19n), [9, 10])
    assert.deepEqual(coinComponents(4n, 21n), [10, 11])
    assert.deepEqual(one(mechRat(6, 19, 5)).coin.heads_per_period, ['9', '10'])
    for (const [p, den] of [
      [1, 3],
      [2, 3],
      [4, 7],
      [5, 8],
      [10, 21],
    ])
      assert.deepEqual(coinComponents(BigInt(p), BigInt(den)), p % 2 === 1 ? [den] : [(den - 1) / 2, (den + 1) / 2])
  })

  it('周期ネックレスの check は、ラベルではなく値で適用する（傾き 1/(2k) かつ n=4k−1）', () => {
    const named = one(mechRat(1, 4, 7))
    assert.equal(named.checks.cyclic_family_recovered, true)
    assert.equal(one(mechRat(1, 6, 11)).checks.cyclic_family_recovered, true)
    assert.equal(one(mechRat(1, 4, 6)).checks.cyclic_family_recovered, NA)
    assert.equal(one(mechRat(1, 4, 8)).checks.cyclic_family_recovered, NA)
    assert.equal(one(mechRat(1, 3, 5)).checks.cyclic_family_recovered, NA)
    assert.equal(one(mechRat(3, 4, 7)).checks.cyclic_family_recovered, NA)
    assert.equal(one(mech('mech-cyc:k=3', rat(2, 12), 11)).checks.cyclic_family_recovered, true) // 既約に直してから判定する
    for (let k = 1; k <= 7; k++) {
      const r = result(`mech-cyc:k=${k}`)
      assert.equal(r.checks.cyclic_family_recovered, true)
      assert.deepEqual([r.coin.words, r.coin.components, r.coin.heads_per_period], [String(4 * k), '1', [String(2 * k)]])
      assert.deepEqual(r.predictors.full_history.brier, el(frac(0)))
      assert.deepEqual(r.predictors.none.brier, el(frac(2 * k - 1, 4 * k * k)))
    }
    // 長さ 4k のコインの列は、0^{2k}1^{2k} の回転
    assert.deepEqual([...coinLaw(field(1n), { a: q(1, 4), b: q(0) }, 7).keys()].sort(), ['00001111', '00011110', '00111100', '01111000', '10000111', '11000011', '11100001', '11110000'])
  })

  it('語の法則は、逆順で変わらない。状態の表を出力に入れるのは n≤34', () => {
    for (const r of [result('mech-alg:d=5:a=3/2:b=-1/2:n=20'), result('mech-rat:p=3:q=8:n=13'), result('mech-alg:d=2:a=-1:b=1:n=13')]) {
      const law = new Map(r.table.map((row) => [row.word, canonical(row.w)]))
      for (const [word, w] of law) assert.equal(law.get(reverse(word)), w, `${r.label} ${word}`)
    }
    const inside = one(mech('mech-alg:d=2:a=-1:b=1:n=34', ROOT2, 34))
    const outside = one(mech('mech-alg:d=2:a=-1:b=1:n=35', ROOT2, 35))
    assert.deepEqual([inside.table_inline, inside.table.length, inside.table_sha256], [true, 35, sha256(canonical(inside.table))])
    assert.deepEqual([outside.table_inline, outside.table, outside.enumeration.words], [false, [], '36'])
    assert.match(outside.table_sha256, /^[0-9a-f]{64}$/)
    assert.deepEqual([falseChecks(inside), falseChecks(outside)], [[], []])
  })
})

describe('一様', () => {
  it('全域の R_H(n)（n=1..5、11）、個数の基準（n=2,3,4）、次が決まらない確率（n=3,7,11）', () => {
    assert.deepEqual(result('unif:a=0:b=1:n=7').risk_by_length.slice(0, 6), [frac(1, 4), frac(1, 4), frac(2, 9), frac(3, 16), frac(31, 200), frac(973, 7200)])
    assert.deepEqual(result('unif:a=0:b=1:n=11').predictors.full_history.brier, frac(10054769, 139708800))
    assert.deepEqual([2, 3, 4].map((n) => result(`unif:a=0:b=1:n=${n}`).predictors.count.brier), [frac(17, 72), frac(7, 32), frac(83, 400)])
    assert.deepEqual([3, 7, 11].map((n) => result(`unif:a=0:b=1:n=${n}`).enumeration.undetermined_probability), [frac(5, 6), frac(17, 28), frac(12979, 27720)])
    for (const n of [1, 2, 3, 4, 7, 8, 11]) {
      const r = result(`unif:a=0:b=1:n=${n}`)
      assert.deepEqual([r.enumeration.words, r.enumeration.undetermined_words], [String(balancedCount(n)), String(undeterminedCount(n))])
      assert.deepEqual(r.predictors.none.brier, frac(1, 4))
      assert.deepEqual(r.predictors.last.brier, frac(1, 4))
      if (n >= 2) assert.deepEqual(r.predictors.markov_2.brier, frac(2, 9))
      assert.equal(r.checks.full_family_baseline_values, true)
      assert.equal(r.risk_by_length.length, n + 1)
      assert.deepEqual(r.risk_by_length.at(-1), r.predictors.full_history.brier)
    }
  })

  it('区間の値: (2/5,4/5) と (1/5,1/4) の n=9', () => {
    const wide = result('unif:a=2/5:b=4/5:n=9')
    assert.deepEqual([wide.enumeration.words, wide.enumeration.undetermined_words, wide.predictors.full_history.brier], ['50', '13', frac(3453173, 43545600)])
    const narrow = result('unif:a=1/5:b=1/4:n=9')
    assert.deepEqual([narrow.enumeration.words, narrow.enumeration.undetermined_words, narrow.predictors.full_history.brier], ['11', '2', frac(1, 18)])
    assert.deepEqual([wide.table_inline, wide.table, wide.checks.full_family_baseline_values], [false, [], NA])
    assert.deepEqual(wide.derived, { full_family: false, mean_slope: frac(3, 5) })
    assert.deepEqual(wide.predictors.none.brier, frac(6, 25))
  })

  it('方法E（半平面を当て直す）と方法F（台形則）を、分点を総当たりで作った素朴な台形則と比べる', () => {
    for (const [a, b] of [
      [R(0n), R(1n)],
      [R(1n, 5n), R(9n, 20n)],
      [R(7n, 20n), R(9n, 25n)],
      [R(0n), R(1n, 9n)],
      [R(8n, 9n), R(1n)],
    ]) {
      const [A, B] = [Q(...a), Q(...b)]
      let total = R(0n)
      for (const word of allWords(6)) {
        const expected = naiveUniformProbability(word, a, b)
        assert.deepEqual(fracJsonOf(wordProbability(word, A, B)), rJson(expected), word)
        assert.deepEqual(fracJsonOf(trapezoidProbability(word, A, B)), rJson(expected), word)
        total = rAdd(total, expected)
      }
      assert.deepEqual(total, R(1n))
      const laws = uniformLaws(A, B, 6)
      assert.deepEqual([...laws[6].keys()].sort(), allWords(6).filter((word) => naiveUniformProbability(word, a, b)[0] > 0n))
      // 次の一個の確率
      for (const [word, p] of laws[5]) assert.deepEqual(fracJsonOf(div(laws[6].get(`${word}1`) ?? q(0), p)), rJson(rDiv(naiveUniformProbability(`${word}1`, a, b), naiveUniformProbability(word, a, b))), word)
    }
  })

  it('K11 の1の例: P(000)=1/6（全域）。語の種類は W_{a,b}(n)', () => {
    assert.deepEqual(wordProbability('000', q(0), q(1)), q(1, 6))
    assert.deepEqual(wordProbability('00', q(0), q(1)), q(1, 4))
    assert.deepEqual(wordProbability('', q(1, 3), q(1, 2)), q(1))
    assert.deepEqual(wordProbability('0011', q(0), q(1)), q(0))
    assert.deepEqual(trapezoidProbability('0011', q(0), q(1)), q(0))
    for (let n = 1; n <= 12; n++) {
      const closed = uniformClosedForms(q(0), q(1), n)
      assert.deepEqual([BigInt(closed.words), BigInt(closed.undetermined)], [balancedCount(n), undeterminedCount(n)])
    }
    // 端を含まない: (2/5,4/5) の φ(5) は 3/5 だけ
    assert.deepEqual([uniformClosedForms(q(2, 5), q(4, 5), 9).words, uniformClosedForms(q(2, 5), q(4, 5), 9).undetermined], [50, 13])
    assert.deepEqual(uniformClosedForms(q(1, 5), q(1, 4), 9).none, q(279, 1600))
  })

  it('鏡映: (a,b) と (1−b,1−a) で、0と1を入れ替えた語の確率が同じ。語を逆順にしても確率が同じ', () => {
    const left = uniformLaws(q(1, 5), q(1, 2), 7)
    const right = uniformLaws(q(1, 2), q(4, 5), 7)
    for (let m = 0; m <= 7; m++) {
      assert.equal(left[m].size, right[m].size)
      for (const [word, p] of left[m]) {
        assert.deepEqual(right[m].get(complement(word)), p, word)
        assert.deepEqual(left[m].get(reverse(word)), p, word)
      }
    }
    const [low, high] = [result('unif:a=0:b=1/2:n=9'), result('unif:a=1/2:b=1:n=9')]
    for (const name of ['none', 'last', 'count', 'count_last', 'run', 'markov_2', 'markov_4', 'markov_7', 'full_history']) assert.deepEqual(low.predictors[name].brier, high.predictors[name].brier, name)
    assert.deepEqual(low.risk_by_length, high.risk_by_length)
    const symmetric = result('unif:a=2/5:b=3/5:n=8')
    const law = new Map(symmetric.table.map((row) => [row.word, canonical(row.w)]))
    for (const [word, w] of law) assert.deepEqual([law.get(complement(word)), law.get(reverse(word))], [w, w], word)
  })

  it('境界: n=1 で全域でない区間、分母の小さい分数を含まない狭い区間、a=0、b=1', () => {
    const first = one(unif(frac(1, 4), frac(3, 4), 1))
    assert.deepEqual(first.predictors.full_history.brier, frac(3, 16))
    assert.deepEqual(first.predictors.none.brier, frac(1, 4))
    assert.deepEqual(first.comparisons, [
      { baseline: 'none', gap: frac(1, 16), strict: true },
      { baseline: 'last', gap: frac(0), strict: false },
      { baseline: 'count', gap: frac(0), strict: false },
      { baseline: 'count_last', gap: frac(0), strict: false },
      { baseline: 'run', gap: frac(0), strict: false },
    ])
    assert.equal(first.checks.strict_over_none_matches_theorem, true)
    const fullOne = result('unif:a=0:b=1:n=1')
    assert.deepEqual([fullOne.comparisons[0].strict, fullOne.checks.strict_over_none_matches_theorem], [false, true])
    assert.deepEqual(Object.keys(fullOne.predictors).sort(), ['count', 'count_last', 'full_history', 'last', 'none', 'run'])

    const narrow = one(unif(frac(7, 20), frac(9, 25), 6))
    assert.deepEqual([narrow.enumeration.words, narrow.enumeration.undetermined_words, narrow.closed_forms.words], ['7', '1', '7'])
    assert.deepEqual(falseChecks(narrow), [])
    for (const r of [one(unif(frac(0), frac(1, 9), 6)), one(unif(frac(8, 9), frac(1), 6)), first]) assert.deepEqual(falseChecks(r), [], r.label)
  })

  it('予測の表: 行は key のバイトの昇順（c=10 は c=2 より前）で、重みが0の区分は載せない', () => {
    const r = result('unif:a=0:b=1:n=11')
    assert.deepEqual(r.predictors.count.table.map((row) => row.key), ['c=0', 'c=1', 'c=10', 'c=11', 'c=2', 'c=3', 'c=4', 'c=5', 'c=6', 'c=7', 'c=8', 'c=9'])
    assert.deepEqual(r.comparisons.map((x) => x.baseline), ['none', 'last', 'count', 'count_last', 'run', 'markov_2', 'markov_4', 'markov_7'])
    for (const name of Object.keys(r.predictors).filter((k) => k !== 'full_history')) {
      const keys = r.predictors[name].table.map((row) => row.key)
      assert.deepEqual(keys, [...keys].sort(), name)
      assert.equal(r.predictors[name].classes, String(keys.length), name)
      assert.ok(r.predictors[name].table.every((row) => row.w.num !== '0'), name)
    }
    assert.deepEqual(Object.keys(r.predictors.full_history).sort(), ['brier', 'classes'])
    assert.ok(r.predictors.markov_7.table.every((row) => isBalanced(row.key)))
    assert.deepEqual(r.comparisons.map((x) => x.strict), [true, true, true, true, true, true, true, true])
    const two = result('unif:a=0:b=1:n=2')
    assert.deepEqual(two.predictors.run.table.map((row) => row.key), ['y=0|r=1', 'y=0|r=2', 'y=1|r=1', 'y=1|r=2'])
  })
})

describe('独立なコイン', () => {
  it('語の数（中央公平、balanced、次が決まらない）と、先頭 n 個が中央公平である確率', () => {
    const rows = [6, 12, 16].map((n) => result(`iid-np:n=${n}`))
    assert.deepEqual(rows.map((r) => [r.counts.central_fair, r.counts.balanced, r.counts.undetermined]), [
      ['38', '36', '18'],
      ['238', '224', '58'],
      ['536', '498', '96'],
    ])
    assert.deepEqual(rows.map((r) => r.p_central_fair), [frac(19, 32), frac(119, 2048), frac(67, 8192)])
    for (const r of rows) {
      assert.deepEqual([r.atoms, r.counts.words], [String(2 ** (Number(r.n) + 1)), String(2 ** Number(r.n))])
      assert.equal(r.counts.even_count_form, r.counts.central_fair)
      assert.deepEqual(naChecks(r), ['short_words_fair_equals_balanced'])
      for (const p of Object.values(r.predictors)) assert.deepEqual([p.all_half, p.brier], [true, frac(1, 4)])
    }
    assert.deepEqual(Object.keys(rows[1].predictors).sort(), ['count', 'count_last', 'full_history', 'last', 'markov_2', 'markov_4', 'markov_7', 'premise', 'run'])
    assert.equal(rows[0].predictors.premise.classes, '5') // 長さ6で初めて s=fair が出る
    assert.deepEqual([rows[1].predictors.count.classes, rows[1].predictors.count_last.classes, rows[1].predictors.run.classes, rows[1].predictors.markov_7.classes], ['13', '24', '24', '128'])
  })

  it('n が奇数、n≤5: 適用する check が、値で決まる', () => {
    const three = one(iid(3))
    assert.deepEqual([three.counts.central_fair, three.counts.balanced, three.counts.undetermined], ['8', '8', '6'])
    assert.deepEqual([three.checks.necklace_bisection_exists, three.checks.short_words_fair_equals_balanced], [NA, true])
    assert.deepEqual(Object.keys(three.predictors).sort(), ['count', 'count_last', 'full_history', 'last', 'markov_2', 'premise', 'run'])
    const two = one(iid(2))
    assert.deepEqual([two.checks.necklace_bisection_exists, two.checks.short_words_fair_equals_balanced, two.p_central_fair], [true, true, frac(1)])
    assert.deepEqual(falseChecks(three).concat(falseChecks(two)), [])
  })

  it('Necklace Splitting（二人・二色）: 1の数が偶数の語には、半分の窓のどれかが1をちょうど半分含む（長さ2から12の偶数）', () => {
    for (const n of [2, 4, 6, 8, 10, 12])
      for (const word of allWords(n)) {
        const total = ones(word, 0, n)
        if (total % 2 === 0) assert.ok(Array.from({ length: n / 2 }, (_, s) => ones(word, s, n / 2)).some((c) => 2 * c === total), word)
      }
  })

  it('区分に y_n を混ぜると、every_bucket_exactly_half が偽になる', () => {
    const honest = iidPredictors(tallyAtoms(iidAtoms(5), ([word]) => iidKeys(word)))
    assert.ok(Object.values(honest).every((p) => p.all_half && p.brier.num === '1' && p.brier.den === '4'))
    const leaky = iidPredictors(tallyAtoms(iidAtoms(5), ([word, next]) => ({ ...iidKeys(word), leak: `y=${word.at(-1)}|peek=${word.at(-1) === String(next)}` })))
    assert.equal(leaky.leak.all_half, false)
    assert.deepEqual(leaky.leak.brier, frac(0))
    assert.equal(leaky.last.all_half, true)
    assert.deepEqual([...iidAtoms(2)], [['00', 0], ['00', 1], ['01', 0], ['01', 1], ['10', 0], ['10', 1], ['11', 0], ['11', 1]])
  })
})

describe('K10 の補足', () => {
  it('長さ N の balanced な語の上の一様分布から作る予測は、どの balanced な語にも、条件付き確率の積 1/g(N) を与える', () => {
    for (let N = 2; N <= 10; N++) {
      const words = balancedWords(N)
      assert.equal(BigInt(words.length), balancedCount(N))
      const withPrefix = new Map()
      for (const word of words) for (let k = 0; k <= N; k++) withPrefix.set(word.slice(0, k), (withPrefix.get(word.slice(0, k)) ?? 0) + 1)
      for (const word of words) {
        let product = q(1)
        for (let k = 0; k < N; k++) product = mul(product, q(withPrefix.get(word.slice(0, k + 1)), withPrefix.get(word.slice(0, k))))
        assert.deepEqual(product, Q(1n, balancedCount(N)))
      }
      // g(N)≤N^3（N≥2）なので、累積の log loss は 3 log2 N 以下
      assert.ok(balancedCount(N) <= BigInt(N) ** 3n)
    }
  })
})

describe('正常系', () => {
  it('キーの集合と check の個数（iid_control 10、words 12、rotation 15、uniform_slope 14）', () => {
    const shapes = {
      iid_control: [10, ['atoms', 'checks', 'closed_forms', 'counts', 'family', 'label', 'n', 'p_central_fair', 'predictors', 'split']],
      words: [12, ['C', 'M', 'balanced', 'checks', 'closed_forms', 'fair_counts', 'family', 'label', 'n', 'pair', 'prefix_counts', 'prefix_max_window_difference', 'split', 'stabilization']],
      rotation: [15, ['checks', 'closed_forms', 'coin', 'derived', 'enumeration', 'family', 'label', 'n', 'predictors', 'slope', 'split', 'table', 'table_inline', 'table_sha256']],
      uniform_slope: [14, ['a', 'b', 'checks', 'closed_forms', 'comparisons', 'derived', 'enumeration', 'family', 'label', 'n', 'predictors', 'risk_by_length', 'split', 'table', 'table_inline', 'table_sha256']],
    }
    for (const r of explored.results) {
      assert.deepEqual(Object.keys(r).sort(), shapes[r.family][1], r.label)
      assert.equal(Object.keys(r.checks).length, shapes[r.family][0], r.label)
      assert.ok(Object.values(r.checks).every((v) => v === true || v === NA), r.label)
    }
  })

  it('not_applicable の集合が、値で決めたものと同じ', () => {
    exploration.forEach((c, i) => {
      const r = explored.results[i]
      const n = Number(c.n)
      let expected = []
      if (c.family === 'iid_control') expected = [n % 2 === 1 && 'necklace_bisection_exists', n >= 6 && 'short_words_fair_equals_balanced']
      if (c.family === 'words') {
        const [C, M] = [Number(c.C), Number(c.M)]
        const short = M >= n + (n - (n % 3)) / 3
        const long = M >= Math.max(n, 2 * n - 4)
        expected = [
          !(C === 1 && long) && 'long_extension_forces_balanced_prefix',
          C === 1 && 'pair_process_risk_at_least_eighth',
          C === 1 && 'pair_words_are_fair',
          C === 1 && 'prefix_count_at_least_pair_bound',
          !(C === 1 && short) && 'short_extension_forces_balanced_prefix',
          C !== 1 && 'stabilization_matches_formula',
          !long && 'window_difference_within_bound',
          !short && 'window_difference_within_short_bound',
        ]
        assert.equal(r.pair === NA, C === 1, r.label)
        assert.equal(r.stabilization === NA, C !== 1, r.label)
      }
      if (c.family === 'rotation') {
        const rational = c.slope.d === '1'
        const den = Number(c.slope.a.den)
        expected = [
          !rational && 'coin_component_count_matches_parity',
          !(rational && c.slope.a.num === '1' && den % 2 === 0 && n === 2 * den - 1) && 'cyclic_family_recovered',
          !(rational && n >= den) && 'rational_phase_single_cycle',
        ]
      }
      if (c.family === 'uniform_slope') expected = [!(c.a.num === '0' && c.b.num === '1' && c.b.den === '1') && 'full_family_baseline_values']
      assert.deepEqual(naChecks(r), expected.filter(Boolean), r.label)
    })
  })

  it('入力の写し: label と split はそのまま。分数は既約に直して返す', () => {
    const r = one({ ...unif(frac(2, 10), frac(6, 8), 2), label: 'x y', split: 'holdout' })
    assert.deepEqual([r.a, r.b, r.label, r.split], [frac(1, 5), frac(3, 4), 'x y', 'holdout'])
    const s = one(mech('m', { a: frac(6, 4), b: frac(-2, 4), d: '5' }, 2))
    assert.deepEqual(s.slope, GOLD)
    assert.deepEqual(one(mech('k', rat(4, 10), 3)).table, one(mechRat(2, 5, 3)).table)
  })
})

describe('check が形だけでないこと', () => {
  it('負の対照: 閉じた式に別の n を渡すと、数の check が偽になり、終了コードが1になる', () => {
    const wrong = run([iid(6)], { formulaN: 7 })
    assert.equal(wrong.exitCode, 1)
    assert.deepEqual(falseChecks(wrong.results[0]), ['balanced_count_matches_formula', 'undetermined_count_matches_formula'])
    assert.ok(wrong.output.endsWith('\n') && wrong.results.length === 1) // false があっても、出力は全部書く
    assert.equal(run([iid(6)]).exitCode, 0)
  })

  it('words: 別の n や C を渡すと、数、そろい始める長さ、窓の差の上界の check が偽になる', () => {
    assert.deepEqual(falseChecks(one(cf(1, 8, 12), { formulaN: 7 })), ['balanced_count_matches_formula'])
    assert.deepEqual(falseChecks(one(cf(1, 8, 12), { formulaN: 9 })), ['balanced_count_matches_formula', 'stabilization_matches_formula'])
    // C=2 の語を、C=1 の上界（窓の差1、balanced にそろう）で調べる
    const strict = one(cf(2, 8, 14), { formulaC: 1 })
    assert.equal(strict.checks.window_difference_within_bound, false)
    assert.equal(strict.checks.window_difference_within_short_bound, false)
    // 組の語の数の式に、別の n を渡す
    assert.equal(one(cf(2, 6, 10), { formulaN: 5 }).checks.prefix_count_at_least_pair_bound, false)
  })

  it('rotation: 閉じた式に別の傾きを渡すと、risk と語の数の check が偽になる', () => {
    const F = field(1n)
    const wrong = one(mechRat(2, 5, 3), { formulaSlope: F.el(q(3, 7)) })
    assert.deepEqual(falseChecks(wrong), ['full_history_risk_closed_form', 'none_risk_closed_form'])
    const longer = one(mechRat(2, 5, 8), { formulaSlope: F.el(q(3, 11)) })
    assert.deepEqual(falseChecks(longer), ['full_history_risk_closed_form', 'none_risk_closed_form', 'undetermined_count_matches', 'word_count_matches'])
    const G = field(5n)
    assert.deepEqual(falseChecks(one(mech('g', GOLD2, 5), { formulaSlope: G.el(q(3, 2), q(-1, 2)) })), ['full_history_risk_closed_form', 'none_risk_closed_form'])
  })

  it('uniform_slope: 閉じた式に別の区間を渡すと、語の数と risk の check が偽になる', () => {
    const wrong = one(unif(frac(2, 5), frac(4, 5), 6), { formulaInterval: { a: q(1, 5), b: q(4, 5) } })
    assert.deepEqual(falseChecks(wrong), ['none_risk_closed_form', 'undetermined_count_matches', 'word_count_matches'])
    assert.deepEqual(falseChecks(one(unif(frac(2, 5), frac(4, 5), 6))), [])
  })
})

describe('不正な入力', () => {
  const rejects = (cases, why) => assert.throws(() => parseRequest(typeof cases === 'string' ? cases : request(...cases)), InputError, why)

  it('入力の全体の形', () => {
    rejects('{', 'JSONでない')
    rejects('[]', '配列')
    rejects('null', 'null')
    rejects(JSON.stringify({ cases: [] }), 'schemaVersion が無い')
    rejects(JSON.stringify({ cases: [], schemaVersion: '2' }), '別の版')
    rejects(JSON.stringify({ cases: [], schemaVersion: 1 }), '数値の版')
    rejects(JSON.stringify({ cases: {}, schemaVersion: '1' }), 'cases が配列でない')
    rejects(JSON.stringify({ cases: [], extra: '1', schemaVersion: '1' }), '余分なキー')
    rejects(JSON.stringify({ cases: ['x'], schemaVersion: '1' }), '条件がオブジェクトでない')
    assert.deepEqual(parseRequest(request()), [])
    assert.equal(runRequest(request()).output, `{"results":[],"results_sha256":"${sha256('[]')}","schemaVersion":"1"}\n`)
  })

  it('共通: 知らない族、キーの過不足、label、split、整数の文字列、分数', () => {
    rejects([{ ...iid(4), family: 'band' }], '知らない族')
    rejects([{ ...iid(4), family: 'constructor' }], '知らない族')
    rejects([{ ...iid(4), family: '__proto__' }], '知らない族')
    rejects([{ ...iid(4), M: '4' }], '余分なキー')
    rejects([{ family: 'iid_control', label: 'x', n: '4' }], '欠けたキー')
    rejects([{ ...cf(1, 4, 6), slope: rat(1, 2) }], '余分なキー')
    rejects([{ ...iid(4), label: '' }], '空のラベル')
    rejects([{ ...iid(4), label: '玉' }], 'ASCIIでないラベル')
    rejects([{ ...iid(4), label: 'a\nb' }], '印字できない文字')
    rejects([{ ...iid(4), label: 7 }], '文字列でないラベル')
    rejects([iid(4), iid(4)], 'ラベルの重複')
    for (const split of ['test', 'conformance', 'Exploration', '', 7, null]) rejects([{ ...iid(4), split }], `知らない split ${JSON.stringify(split)}`)
    for (const n of [4, '04', '+4', ' 4', '4 ', '4.0', '-0', '', '4e0', null, ['4']]) rejects([{ ...iid(4), n }], `n=${JSON.stringify(n)}`)
    rejects([unif({ num: '1', den: '0' }, frac(1), 2)], '分母が0')
    rejects([unif({ num: '1', den: '-2' }, frac(1), 2)], '分母が負')
    rejects([unif({ num: '1' }, frac(1), 2)], '分母が無い')
    rejects([unif({ num: '1', den: '2', extra: '1' }, frac(1), 2)], '分数に余分なキー')
    rejects([unif('1/2', frac(1), 2)], '分数が文字列')
    for (const split of ['exploration', 'validation', 'holdout']) assert.equal(parseRequest(request({ ...iid(4), split }))[0].split, split)
  })

  it('iid_control: n<1、n>20', () => {
    rejects([iid(0)])
    rejects([iid(-3)])
    rejects([iid(21)])
    assert.equal(parseRequest(request(iid(20)))[0].n, 20)
    assert.equal(parseRequest(request(iid(1)))[0].n, 1)
  })

  it('words: C∉{1,2,3}、n<1、M<n、M が上限を超える', () => {
    rejects([cf(0, 4, 6)])
    rejects([cf(4, 4, 6)])
    rejects([cf(1, 0, 6)])
    rejects([cf(1, 7, 6)])
    rejects([cf(1, 4, 105)])
    rejects([cf(2, 4, 25)])
    rejects([cf(3, 4, 21)])
    assert.deepEqual(parseRequest(request(cf(1, 104, 104), cf(2, 3, 24), cf(3, 20, 20))).map((c) => [c.C, c.n, c.M]), [
      [1, 104, 104],
      [2, 3, 24],
      [3, 20, 20],
    ])
  })

  it('rotation: 傾きが (0,1) の外、d の条件、n<1、n>1200', () => {
    rejects([mech('x', rat(0, 1), 3)], '傾き0')
    rejects([mech('x', rat(1, 1), 3)], '傾き1')
    rejects([mech('x', rat(7, 5), 3)], '傾きが1より大きい')
    rejects([mech('x', rat(-1, 5), 3)], '傾きが負')
    rejects([mech('x', { a: frac(1), b: frac(1), d: '2' }, 3)], '1+√2')
    rejects([mech('x', { a: frac(1), b: frac(-1), d: '2' }, 3)], '1−√2 は負')
    rejects([mech('x', { a: frac(1393), b: frac(-985), d: '2' }, 12)], '1393−985√2 は負')
    assert.equal(parseRequest(request(mech('x', { a: frac(2), b: frac(-1), d: '2' }, 3))).length, 1) // 2−√2 は 0.58…
    assert.equal(parseRequest(request(mech('x', { a: frac(-1393), b: frac(985), d: '2' }, 12))).length, 1) // 985√2−1393 は 0.00036…
    rejects([mechRat(1, 2, 0)])
    rejects([mechRat(1, 2, 1201)])
    assert.equal(parseRequest(request(mechRat(1, 2, 1200)))[0].n, 1200)
  })

  it('rotation: d と b の組、平方因子、キーの過不足', () => {
    rejects([mech('x', { a: frac(1, 2), b: frac(0), d: '2' }, 3)], 'd≥2 で b=0')
    rejects([mech('x', { a: frac(0), b: frac(1, 4), d: '1' }, 3)], 'd=1 で b≠0')
    rejects([mech('x', { a: frac(0), b: frac(1, 4), d: '4' }, 3)], 'd=4')
    rejects([mech('x', { a: frac(0), b: frac(1, 4), d: '12' }, 3)], 'd=12')
    rejects([mech('x', { a: frac(0), b: frac(1, 4), d: '0' }, 3)], 'd=0')
    rejects([mech('x', { a: frac(0), b: frac(1, 4), d: '-3' }, 3)], 'd<0')
    rejects([mech('x', { a: frac(1, 2), b: frac(0) }, 3)], 'd が無い')
    rejects([mech('x', { ...rat(1, 2), e: '1' }, 3)], '余分なキー')
    rejects([mech('x', '1/2', 3)], '傾きが文字列')
    assert.equal(parseRequest(request(mech('x', { a: frac(0), b: frac(1, 4), d: '3' }, 3))).length, 1) // √3/4
  })

  it('uniform_slope: a<0、b>1、a≥b、n<1、n>40', () => {
    rejects([unif(frac(-1, 5), frac(1, 2), 3)])
    rejects([unif(frac(1, 5), frac(6, 5), 3)])
    rejects([unif(frac(1, 2), frac(1, 2), 3)])
    rejects([unif(frac(3, 5), frac(1, 2), 3)])
    rejects([unif(frac(0), frac(1), 0)])
    rejects([unif(frac(0), frac(1), 41)])
    assert.deepEqual(parseRequest(request(unif(frac(0), frac(1), 40)))[0].n, 40)
  })

  it('不正な条件が一つでもあれば、計算せず、何も出力しない', () => {
    assert.throws(() => runRequest(request(iid(4), iid(0))), InputError)
    assert.throws(() => runRequest(request(iid(21), iid(4))), InputError)
  })

  it('コマンド: 終了コード2では、標準出力に何も書かず、標準エラーに一行', () => {
    const good = cli(['run', '--request', '/dev/stdin'], request(iid(3), mechRat(1, 3, 2)))
    assert.deepEqual([good.status, good.stderr], [0, ''])
    assert.equal(good.stdout, runRequest(request(iid(3), mechRat(1, 3, 2))).output)
    for (const [args, input] of [
      [['run', '--request', '/dev/stdin'], request(iid(0))],
      [['run', '--request', '/dev/stdin'], request({ ...iid(3), split: 'conformance' })], // 知らない split
      [['run', '--request', '/dev/stdin'], 'not json'],
      [['run', '--request', join(here, 'no-such-file.json')], ''],
      [['run'], ''],
      [['run', '--request'], ''],
      [['run', '--request', '/dev/stdin', 'extra'], request()],
      [['write-artifact', '--request', '/dev/stdin'], request()],
      [['select-holdout', '--seed', 'F'.repeat(64)], ''],
      [['select-holdout', '--seed', '0'.repeat(63)], ''],
      [['select-holdout'], ''],
      [[], ''],
    ]) {
      const r = cli(args, input)
      assert.equal(r.status, 2, args.join(' '))
      assert.equal(r.stdout, '', args.join(' '))
      assert.match(r.stderr, /^necklace_premise_nuts_theorem: [^\n]+\n$/, args.join(' '))
    }
  })
})

describe('決定性', () => {
  it('同じ入力で、出力のバイトが同じ。結果の並びは、入力の並び', () => {
    const cases = [unif(frac(1, 3), frac(3, 4), 5), cf(2, 5, 9), mech('g', GOLD, 9), iid(4), mechRat(3, 10, 12)]
    const first = runRequest(request(...cases))
    assert.equal(runRequest(request(...cases)).output, first.output)
    assert.deepEqual(JSON.parse(first.output).results.map((r) => r.label), cases.map((c) => c.label))
    const reversed = JSON.parse(runRequest(request(...[...cases].reverse())).output).results.reverse()
    assert.equal(canonical(reversed), canonical(JSON.parse(first.output).results))
    assert.equal(first.exitCode, 0)
  })
})

describe('情報の締切', () => {
  it('区分の鍵の関数は、語だけを引数にとる。次の一個が違っても、区分は変わらない', () => {
    assert.deepEqual([baselineKeys.length, iidKeys.length, premiseKey.length], [1, 1, 1])
    assert.deepEqual(baselineKeys('0110111'), { count: 'c=5', count_last: 'c=5|y=1', last: 'y=1', markov_2: '11', markov_4: '0111', markov_7: '0110111', run: 'y=1|r=3' })
    assert.deepEqual(baselineKeys('0'), { count: 'c=0', count_last: 'c=0|y=0', last: 'y=0', run: 'y=0|r=1' })
    assert.deepEqual(Object.keys(iidKeys('0100')).sort(), ['count', 'count_last', 'full_history', 'last', 'markov_2', 'markov_4', 'premise', 'run'])
    const { tables } = tallyAtoms(iidAtoms(4), ([word]) => iidKeys(word))
    for (const table of tables.values()) for (const [atoms, heads] of table.values()) assert.equal(atoms, 2 * heads)
  })

  it('予測の表は、長さ n の語と、次の一個の確率だけから作る（一様な傾き、n=4）', () => {
    const r = result('unif:a=0:b=1:n=4')
    const laws = uniformLaws(q(0), q(1), 5)
    const buckets = new Map()
    for (const [word, w] of laws[4]) {
      const key = baselineKeys(word).count_last
      const [W, W1] = buckets.get(key) ?? [q(0), q(0)]
      buckets.set(key, [add(W, w), add(W1, laws[5].get(`${word}1`) ?? q(0))])
    }
    assert.deepEqual(r.predictors.count_last.table, [...buckets].sort().map(([key, [W, W1]]) => ({ key, p: fracJsonOf(div(W1, W)), w: fracJsonOf(W) })))
    assert.deepEqual(r.table, [...laws[4]].sort().map(([word, w]) => ({ p: fracJsonOf(div(laws[5].get(`${word}1`) ?? q(0), w)), w: fracJsonOf(w), word })))
    assert.deepEqual(r.risk_by_length.map((x) => canonical(x)), laws.slice(1).map((law, k) => canonical(fracJsonOf(historyRisk(law, k)))))
  })
})

describe('select-holdout', () => {
  const registered = new Set(['registered-request.json', 'conformance-request.json'].flatMap((name) => JSON.parse(readFileSync(join(CHECKS, name), 'utf8')).cases.map((c) => c.label)))

  it('層ごとの候補の数と件数（採用案の2.5節。合わせて282,041個、25件）', () => {
    const strata = holdoutStrata()
    assert.deepEqual(strata.map(([name, take, list]) => [name, take, list.length]), [
      ['np-cf1-proved', 2, 6],
      ['np-cf1-short', 2, 54],
      ['np-cf2', 2, 20],
      ['np-cf3', 1, 16],
      ['np-mech-irr-small', 2, 13794],
      ['np-mech-irr-medium', 2, 39930],
      ['np-mech-irr-large', 1, 90750],
      ['np-mech-rat-odd', 2, 30130],
      ['np-mech-rat-even', 2, 15065],
      ['np-mech-cyc', 1, 60],
      ['np-unif-full', 1, 3],
      ['np-unif-wide', 2, 26572],
      ['np-unif-narrow', 2, 30618],
      ['np-unif-small', 2, 35020],
      ['iid-np', 1, 3],
    ])
    const labels = strata.flatMap(([, , list]) => list.map((c) => c.label))
    assert.equal(labels.length, 282041)
    assert.equal(new Set(labels).size, labels.length)
    assert.ok(labels.every((label) => !registered.has(label))) // 登録した条件とも、封印の前の照合の条件とも重ならない
    assert.ok(!labels.some((label) => label.startsWith('mech-rat:p=1:q=368:')))
    assert.ok(labels.includes('cf:C=1:n=49:M=94') && labels.includes('cf:C=1:n=54:M=104') && labels.includes('cf:C=1:n=66:M=99') && !labels.includes('cf:C=1:n=48:M=92'))
    assert.ok(labels.includes('unif:a=0:b=1/43:n=2') && labels.includes('unif:a=52/53:b=1:n=32') && !labels.includes('unif:a=0:b=1:n=12'))
    assert.ok(labels.includes('mech-irr:d=201:c=1:n=3') && labels.includes('mech-irr:d=399:c=3:n=400') && !labels.some((label) => label.startsWith('mech-irr:d=200:')))
  })

  it('候補は、どれも入力として読める形で、split は holdout。傾きの書き方', () => {
    const strata = holdoutStrata()
    const pick = (label) => strata.flatMap(([, , list]) => list).find((c) => c.label === label)
    assert.deepEqual(pick('mech-irr:d=210:c=2:n=41'), { family: 'rotation', label: 'mech-irr:d=210:c=2:n=41', n: '41', slope: { a: frac(-7), b: frac(1, 2), d: '210' }, split: 'holdout' })
    assert.deepEqual(pick('mech-irr:d=399:c=3:n=151').slope, { a: frac(-19, 3), b: frac(1, 3), d: '399' })
    assert.deepEqual(pick('mech-cyc:k=201'), { family: 'rotation', label: 'mech-cyc:k=201', n: '803', slope: rat(1, 402), split: 'holdout' })
    assert.deepEqual(pick('mech-rat:p=2:q=335:n=111'), { family: 'rotation', label: 'mech-rat:p=2:q=335:n=111', n: '111', slope: rat(2, 335), split: 'holdout' })
    assert.deepEqual(pick('unif:a=0:b=42/47:n=10'), { a: frac(0), b: frac(42, 47), family: 'uniform_slope', label: 'unif:a=0:b=42/47:n=10', n: '10', split: 'holdout' })
    assert.deepEqual(pick('cf:C=3:n=12:M=20'), { C: '3', M: '20', family: 'words', label: 'cf:C=3:n=12:M=20', n: '12', split: 'holdout' })
    assert.deepEqual(pick('iid-np:n=19'), { family: 'iid_control', label: 'iid-np:n=19', n: '19', split: 'holdout' })
    // 層ごとに、端の候補を入力の検査に通す（上限を超えない）
    const edges = strata.flatMap(([, , list]) => [list[0], list.at(-1)])
    assert.equal(parseRequest(JSON.stringify({ cases: edges, schemaVersion: '1' })).length, edges.length)
    for (const [name, , list] of strata.filter(([layer]) => layer.startsWith('np-mech-rat'))) assert.ok(list.every((c) => (Number(c.slope.a.num) % 2 === 1) === (name === 'np-mech-rat-odd')))
  })

  it('選び方: 層の順で、層の中はハッシュの昇順。出力は正規のJSONと改行一つ', () => {
    for (const seed of ['0'.repeat(64), sha256('necklace')]) {
      const output = selectHoldout(seed)
      const doc = JSON.parse(output)
      assert.equal(output, `${canonical(doc)}\n`)
      assert.deepEqual(Object.keys(doc), ['cases', 'schemaVersion'])
      assert.equal(doc.cases.length, 25)
      assert.equal(parseRequest(output).length, 25)
      let at = 0
      for (const [, take, list] of holdoutStrata()) {
        const ranked = list.map((c) => [sha256(`${seed}:${c.label}`), c.label]).sort()
        assert.deepEqual(doc.cases.slice(at, at + take).map((c) => c.label), ranked.slice(0, take).map(([, label]) => label))
        at += take
      }
    }
    const viaCli = cli(['select-holdout', '--seed', 'a'.repeat(64)])
    assert.deepEqual([viaCli.status, viaCli.stdout], [0, selectHoldout('a'.repeat(64))])
  })

  it('設計のままの候補（282,054個）では、二つの提案が一致した SHA-256 になる（決め方の照合）', () => {
    const strata = holdoutStrata(DESIGN_CANDIDATES)
    assert.deepEqual(strata.map(([, , list]) => list.length), [10, 54, 20, 16, 13794, 39930, 90750, 30135, 15065, 60, 7, 26572, 30618, 35020, 3])
    assert.equal(strata.reduce((sum, [, , list]) => sum + list.length, 0), 282054)
    const zero = selectHoldout('0'.repeat(64), DESIGN_CANDIDATES)
    assert.equal(Buffer.byteLength(zero), 3306)
    assert.equal(sha256(zero), '961f0f56d81931f429f9c1c74bd6019055be428167f23f4bd4dcd70b751d0525')
    assert.deepEqual(JSON.parse(zero).cases.slice(0, 2).map((c) => c.label), ['cf:C=1:n=43:M=82', 'cf:C=1:n=50:M=96'])
    const high = selectHoldout('f'.repeat(64), DESIGN_CANDIDATES)
    assert.equal(Buffer.byteLength(high), 3315)
    assert.equal(sha256(high), '9c5137e37cb989f5acbb89038f7d7c0325f03c7cc69cd8d92765cb07960bdc7f')
  })
})

// 分数 {n,d} を、出力の形にする（test の中だけで使う）
function fracJsonOf(x) {
  return { den: String(x.d), num: String(x.n) }
}
