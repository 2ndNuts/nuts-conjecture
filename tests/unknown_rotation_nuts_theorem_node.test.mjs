// 未知回転形ナッツ定理の実装Bの test（node:test）。
// 実装Aの成果物には依らない。検査の相手は、採用案の照合点、Design Contract の式、
// この test の中に書いた素朴な再計算、二つの提案が挙げた値（この実装で導き直したもの）である。
// validation の条件、封印の後に選ぶ候補、封印の前の照合の条件は、ここでは一件も計算しない。
// 実行: node --test tests/unknown_rotation_nuts_theorem_node.test.mjs

import assert from 'node:assert/strict'
import { spawnSync } from 'node:child_process'
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { dirname, join } from 'node:path'
import { after, describe, test } from 'node:test'
import { fileURLToPath, pathToFileURL } from 'node:url'

import * as M from '../experiments/unknown_rotation_nuts_theorem.mjs'

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..')
const SCRIPT = join(ROOT, 'experiments', 'unknown_rotation_nuts_theorem.mjs')
const TASK = join(ROOT, 'tasks', 'unknown-rotation-nuts-theorem-20261125')
const NA = 'not_applicable'

// ---------- 入力を作る道具 ----------

const fr = (num, den = 1) => ({ num: String(num), den: String(den) })
const name = ([p, q]) => (p === 0 ? '0' : `${p}/${q}`)
const condition = (family, head) => (a, b, n) => ({ family, label: `${head}:a=${name(a)}:b=${name(b)}:n=${n}`, split: 'exploration', a: fr(...a), b: fr(...b), n: String(n) })
const unk = condition('unknown_rotation', 'unk')
const iid = condition('iid_control', 'iid-unk')
const request = (...cases) => JSON.stringify({ schemaVersion: '1', cases })
const run = (cases, options) => {
  const { output, exitCode } = M.runRequest(request(...cases), options)
  return { ...JSON.parse(output), output, exitCode }
}
const one = (c, options) => run([c], options).results[0]
const passes = (r) => Object.values(r.checks).every((v) => v === true || v === NA)
const falseChecks = (r) => Object.keys(r.checks).filter((k) => r.checks[k] === false)
const brier = (r, predictor) => r.predictors[predictor].brier
const q = (num, den = 1) => M.Q(BigInt(num), BigInt(den))
const internal = (c) => M.parseRequest(request(c))[0]

const ZERO = [0, 1]
const HALF = [1, 2]

// 登録した入力のうち、探索の17件だけを計算する（validation の27件は、ここでは計算しない）
const REGISTERED = JSON.parse(readFileSync(join(TASK, 'checks', 'registered-request.json'), 'utf8')).cases
const EXPLORATION = REGISTERED.filter((c) => c.split === 'exploration')
const explored = run(EXPLORATION)
const byLabel = Object.fromEntries(explored.results.map((r) => [r.label, r]))
const full = (n) => byLabel[`unk:a=0:b=1/2:n=${n}`]

const UNK_CHECKS = [
  'bc_bijective',
  'complement_symmetry',
  'face_risk_closed_form',
  'flip_formula_matches',
  'full_family_baseline_values',
  'full_family_four_not_independent',
  'full_family_pairs_and_triples_uniform',
  'full_history_risk_nonincreasing',
  'full_history_risk_positive',
  'future_laws_separate_states',
  'history_probability_matches',
  'lag_independence_matches_theorem',
  'markov_risk_matches_shorter_history',
  'no_predictor_beats_full_history',
  'one_convex_piece_per_history',
  'pair_law_closed_form',
  'point_limit_law_bound',
  'selection_second_moment_matches',
  'state_count_matches',
  'state_count_polynomial_bound',
  'state_risk_equals_full_history',
  'strict_over_face_matches_theorem',
  'total_probability_is_one',
]
const IID_CHECKS = ['all_prefixes_kept', 'every_bucket_exactly_half', 'every_risk_is_quarter', 'invalid_count_matches_formula', 'valid_iff_balanced']

// ---------- test の中の分数と、素朴な再計算（実装の部品を使わない） ----------

const G = (x, y) => {
  x = x < 0n ? -x : x
  y = y < 0n ? -y : y
  while (y) [x, y] = [y, x % y]
  return x
}
const R = (num, den = 1n) => {
  if (den < 0n) [num, den] = [-num, -den]
  const g = G(num, den)
  return [num / g, den / g]
}
const big = ([p, d]) => R(BigInt(p), BigInt(d))
const plus = ([a, b], [c, d]) => R(a * d + c * b, b * d)
const minus = ([a, b], [c, d]) => R(a * d - c * b, b * d)
const times = ([a, b], [c, d]) => R(a * c, b * d)
const over = ([a, b], [c, d]) => R(a * d, b * c)
const less = ([a, b], [c, d]) => a * d < c * b
const same = ([a, b], [c, d]) => a === c && b === d
const J = ([num, den]) => ({ den: String(den), num: String(num) })
const words = (length) => Array.from({ length: 2 ** length }, (_, i) => i.toString(2).padStart(length, '0').slice(0, length))
const flipsOf = (history) => {
  const F = [0]
  for (let j = 1; j < history.length; j++) F.push(F[j - 1] + (history[j] === history[j - 1] ? 0 : 1))
  return F
}

// 列の法則と、次が表の確率を、多角形も Farey の分点も使わずに求める。
// β を、全ての折れ点が乗る等間隔の格子（幅 1/grid）に取り、δ_j=jβ−F_j から u、v、w を作って、
// w_+ と clip(β−v,0,w_+) を台形則で足す。返すのは、出る列 → {w, p}
function naiveLaw(a, b, n) {
  const [a2, b2] = [times([2n, 1n], big(a)), times([2n, 1n], big(b))]
  let grid = a2[1] * (b2[1] / G(a2[1], b2[1]))
  for (let k = 1n; k <= BigInt(n); k++) grid = grid * (k / G(grid, k))
  const from = (a2[0] * grid) / a2[1]
  const to = (b2[0] * grid) / b2[1]
  const law = new Map()
  for (const history of words(n)) {
    const F = flipsOf(history).map(BigInt)
    let areaW = 0n
    let areaClip = 0n
    let lastW = 0n
    let lastClip = 0n
    for (let x = from; x <= to; x++) {
      // β=x/grid。δ_j の grid 倍
      const delta = F.map((Fj, j) => BigInt(j) * x - Fj * grid)
      const lowest = delta.reduce((m, d) => (d < m ? d : m))
      const highest = delta.reduce((m, d) => (d > m ? d : m))
      const u = delta[n - 1] - lowest
      const v = highest - delta[n - 1]
      const w = grid - u - v
      const wPlus = w > 0n ? w : 0n
      let clip = x - v
      if (clip < 0n) clip = 0n
      if (clip > wPlus) clip = wPlus
      if (x > from) {
        areaW += wPlus + lastW
        areaClip += clip + lastClip
      }
      lastW = wPlus
      lastClip = clip
    }
    if (areaW === 0n) continue
    // ∫w_+=areaW/(2·grid²)。列の確率は、その 1/(4(b−a)) 倍
    const w = over(R(areaW, 2n * grid * grid), times([4n, 1n], minus(big(b), big(a))))
    const flip = R(areaClip, areaW)
    law.set(history, { w: J(w), p: J(history[n - 1] === '0' ? flip : minus([1n, 1n], flip)) })
  }
  return law
}

// 傾きの範囲と支えの切れ目を、二点ごとの傾きの式（提案の S1、S2）で求める。実装は、区切りの間の中点で定義どおりに調べる
function cutFeatureByFormula(history, a, b) {
  const F = flipsOf(history)
  const n = F.length
  const slope = (i, j, shift) => R(BigInt(F[j] - F[i] + shift), BigInt(j - i))
  let lo = times([2n, 1n], big(a))
  let hi = times([2n, 1n], big(b))
  for (let i = 0; i < n; i++)
    for (let j = i + 1; j < n; j++) {
      if (less(lo, slope(i, j, -1))) lo = slope(i, j, -1)
      if (less(slope(i, j, 1), hi)) hi = slope(i, j, 1)
    }
  if (!less(lo, hi)) return { valid: false }
  // 切れ目 j の直線が包みに触れる傾きの範囲 [from,to] が、(lo,hi) と正の長さで重なるか
  const touches = (j, fromSide, toSide) => {
    let from = lo
    let to = hi
    for (const i of fromSide) {
      const s = slope(Math.min(i, j), Math.max(i, j), 0)
      if (less(from, s)) from = s
    }
    for (const i of toSide) {
      const s = slope(Math.min(i, j), Math.max(i, j), 0)
      if (less(s, to)) to = s
    }
    return less(from, to)
  }
  const before = (j) => Array.from({ length: j }, (_, i) => i)
  const after_ = (j) => Array.from({ length: n - 1 - j }, (_, i) => j + 1 + i)
  const pairs = (keep) => F.map((Fj, j) => [String(j), String(Fj)]).filter((_, j) => keep(j))
  return {
    valid: true,
    lo: J(lo),
    hi: J(hi),
    floor: pairs((j) => touches(j, after_(j), before(j))),
    ceiling: pairs((j) => touches(j, before(j), after_(j))),
  }
}

// M2 の式（φ_{a,b}(q) を数える形）。実装は、証明の形（区切りの間の数）で求める
function stateCountByTotient(a, b, n) {
  let sum = BigInt(n)
  for (let d = 2; d <= n - 1; d++) {
    let count = 0n
    for (let p = 1; p < d; p++) if (G(BigInt(p), BigInt(d)) === 1n && less(times([2n, 1n], big(a)), R(BigInt(p), BigInt(d))) && less(R(BigInt(p), BigInt(d)), times([2n, 1n], big(b)))) count++
    sum += BigInt(n - d) * count
  }
  return 2n * sum
}

// κ_ℓ を、三角波の原始関数で求める。実装は、整数の点で区切った台形の面積を足す
function lagByAntiderivative(a, b, lag) {
  // ∫_0^z g。z=2k+r（0≤r<2）なら k+（r≤1 のとき r²/2、そうでなければ 1−(2−r)²/2）
  const primitive = (z) => {
    const k = z[0] / (2n * z[1])
    const r = minus(z, [2n * k, 1n])
    const tail = less([1n, 1n], r) ? minus([1n, 1n], over(times(minus([2n, 1n], r), minus([2n, 1n], r)), [2n, 1n])) : over(times(r, r), [2n, 1n])
    return plus([k, 1n], tail)
  }
  const scale = [2n * BigInt(lag), 1n]
  return over(minus(primitive(times(scale, big(b))), primitive(times(scale, big(a)))), times(scale, minus(big(b), big(a))))
}

// ---------- 1. 数 ----------

describe('数', () => {
  test('床と天井に直す割り算（BigInt の割り算は0へ向けて切り捨てる）', () => {
    assert.equal(-7n / 2n, -3n)
    assert.deepEqual([M.floorDiv(-7n, 2n), M.ceilDiv(-7n, 2n)], [-4n, -3n])
    assert.deepEqual([M.floorDiv(7n, 2n), M.ceilDiv(7n, 2n)], [3n, 4n])
    assert.deepEqual([M.floorDiv(-8n, 2n), M.ceilDiv(-8n, 2n)], [-4n, -4n])
    assert.deepEqual([M.floorDiv(0n, 5n), M.ceilDiv(0n, 5n)], [0n, 0n])
    assert.deepEqual([M.floorDiv(7n, -2n), M.ceilDiv(7n, -2n)], [-4n, -3n])
    assert.deepEqual([M.floorDiv(-1n, 3n), M.ceilDiv(1n, 3n)], [-1n, 1n])
  })

  test('分数は既約で、分母は正。0 は 0/1', () => {
    assert.deepEqual(M.Q(6n, -4n), { n: -3n, d: 2n })
    assert.deepEqual(M.Q(0n, -5n), { n: 0n, d: 1n })
    assert.deepEqual(M.Q(-2n, 10n), { n: -1n, d: 5n })
    assert.deepEqual(M.fracJson(M.Q(4n, 10n)), { den: '5', num: '2' })
    assert.deepEqual(M.fracJson(M.Q(-3n, 9n)), { den: '3', num: '-1' })
    assert.throws(() => M.Q(1n, 0n), RangeError)
    assert.throws(() => M.div(M.Q(1n), M.Q(0n)), RangeError)
    assert.equal(M.gcd(-12n, 18n), 6n)
  })

  test('四則と比較（負の数を含む）', () => {
    assert.deepEqual(M.add(q(1, 6), q(1, 3)), q(1, 2))
    assert.deepEqual(M.sub(q(1, 6), q(1, 3)), q(-1, 6))
    assert.deepEqual(M.mul(q(-2, 3), q(9, 4)), q(-3, 2))
    assert.deepEqual(M.div(q(-2, 3), q(-4, 9)), q(3, 2))
    assert.deepEqual([M.cmp(q(1, 3), q(2, 7)), M.cmp(q(-1, 3), q(-2, 7)), M.cmp(q(2, 4), q(1, 2))], [1, -1, 0])
    assert.ok(M.eq(q(2, 4), q(1, 2)) && !M.eq(q(1, 3), q(1, 2)))
  })

  test('桁の多い整数（入力の分母に上限は無い）', () => {
    const huge = 10n ** 40n
    assert.deepEqual(M.Q(5n * huge, 2n * huge), { n: 5n, d: 2n })
    assert.deepEqual(M.add(M.Q(1n, huge), M.Q(1n, huge)), { n: 1n, d: huge / 2n })
    assert.equal(M.floorDiv(-huge - 1n, huge), -2n)
    // 分母が 2^53 を超える区間でも、列の数と確率の和が厳密に合う
    const c = { family: 'unknown_rotation', label: 'huge', split: 'exploration', a: fr(1, '10000000000000000000001'), b: fr(1, 3), n: '4' }
    const r = one(c)
    assert.ok(passes(r))
    assert.deepEqual(r.enumeration.total_probability, fr(1))
    assert.equal(r.a.den, '10000000000000000000001')
  })
})

// ---------- 2. 正規のJSON ----------

describe('正規のJSON', () => {
  test('キーは符号位置の昇順（大文字、_、小文字）。空白なし', () => {
    assert.equal(M.canonical({ w: 'w', p: 'p', history: 'h', floor: [], ceiling: [], beta_lo: 'l', beta_hi: 'h', B: 'B' }), '{"B":"B","beta_hi":"h","beta_lo":"l","ceiling":[],"floor":[],"history":"h","p":"p","w":"w"}')
    assert.equal(M.canonical({ count: '', BVC: '', BV: '', BC: '' }), '{"BC":"","BV":"","BVC":"","count":""}')
    assert.equal(M.canonical({ second_moment: '', s: '', c: '', M: '' }), '{"M":"","c":"","s":"","second_moment":""}')
    assert.equal(M.canonical({ b: [true, false, 'not_applicable'], a: { den: '1', num: '0' } }), '{"a":{"den":"1","num":"0"},"b":[true,false,"not_applicable"]}')
    assert.deepEqual(Object.keys(full(3).state.table[0]).sort(), ['B', 'beta_hi', 'beta_lo', 'ceiling', 'floor', 'history', 'p', 'w'])
  })

  test('数値型と null は書かない（整数は文字列、厳密な数は分数）', () => {
    for (const value of [1, 1.5, 1n, null, undefined]) assert.throws(() => M.canonical({ x: value }), TypeError)
    assert.doesNotMatch(explored.output, /[:[,](-?[0-9]|null)/)
  })

  test('空の key と、label の中の " と \\', () => {
    assert.deepEqual(full(3).predictors.none.table, [{ key: '', p: fr(1, 2), w: fr(1) }])
    const label = 'a "b" \\ c/d'
    const { output } = M.runRequest(request({ ...unk(ZERO, HALF, 1), label }))
    assert.ok(output.includes('"label":"a \\"b\\" \\\\ c/d"'))
    assert.equal(JSON.parse(output).results[0].label, label)
  })

  test('ダイジェストと末尾の改行', () => {
    assert.ok(explored.output.endsWith('}\n') && !explored.output.endsWith('\n\n'))
    assert.equal(explored.output, `${M.canonical({ results: explored.results, results_sha256: explored.results_sha256, schemaVersion: '1' })}\n`)
    assert.equal(explored.results_sha256, M.sha256(M.canonical(explored.results)))
    assert.equal(M.sha256(''), 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855')
  })
})

// ---------- 3. 照合点（採用案） ----------

describe('照合点', () => {
  const proposals = ['proposal-a.md', 'proposal-b.md'].map((file) => readFileSync(join(TASK, 'proposals', file), 'utf8').split('\n'))
  const three = [unk(ZERO, HALF, 3), unk([1, 5], [2, 5], 3), iid(ZERO, HALF, 3)]
  const result = run(three)
  const CHECKPOINTS = ['7e993cb95f9774aa2d307d697f53c66c28e7fc0ba17158c034bdbf69e1adc2e2', '8dc3d52bd1ed2406e9300b36b276b2b12275ae044e7027234b6bae4aa7dd889c', '15e85a4937fab1236e1c1df1cb34807f13f7462df8c0ac583cbdc09e287dfaa7']

  three.forEach((c, i) => {
    test(`${c.label} をバイトで再現する`, () => {
      const mine = M.canonical(result.results[i])
      assert.equal(M.sha256(mine), CHECKPOINTS[i])
      // 二つの提案に書かれたバイトそのものとも比べる
      for (const lines of proposals) {
        const written = lines.find((line) => M.sha256(line) === CHECKPOINTS[i])
        assert.ok(written !== undefined)
        assert.equal(mine, written)
      }
    })
  })

  test('三件を並べた run の results_sha256 と、標準出力の全体', () => {
    assert.equal(result.exitCode, 0)
    assert.equal(result.results_sha256, '078ae7d1d77b67209c67b1ba5de5eb046ea6b75bfd57b8f08239b6c03942bfcf')
    assert.equal(Buffer.byteLength(result.output), 17125)
    assert.equal(M.sha256(result.output), 'a0827677456eff7d261c8b463a9ba0d9a0c071907f479dd90bafe6912462165b')
    // 提案に書かれた入力の一行からも、同じ出力になる
    const written = proposals[0].find((line) => line.startsWith('{"cases":[{"a":{"den":"1","num":"0"},"b":{"den":"2","num":"1"},"family":"unknown_rotation","label":"unk:a=0:b=1/2:n=3"'))
    assert.equal(M.runRequest(written).output, result.output)
  })

  test('table_sha256 は、全部の行を並べた配列のダイジェスト', () => {
    assert.equal(result.results[0].state.table_sha256, 'abf3c7efc9a7c70e435a1a35008e57b5998a3c3ae812566dbfbd59f0a87d303d')
    assert.equal(result.results[1].state.table_sha256, '7202f9d6b5e019d8baf835169d91a8bfe7b0751fafdfc74113e6d7620b793205')
    for (const r of result.results.slice(0, 2)) assert.equal(r.state.table_sha256, M.sha256(M.canonical(r.state.table)))
  })

  test('登録した探索の17件を、登録の順に並べた run の results_sha256', () => {
    assert.equal(REGISTERED.length, 44)
    assert.equal(EXPLORATION.length, 17)
    assert.deepEqual(REGISTERED.slice(0, 17), EXPLORATION)
    assert.equal(explored.exitCode, 0)
    assert.equal(explored.results_sha256, '6d12ed04751c1ac9424ba4ad02af88fe8cd1087d039dd805851e7da7196ef159')
  })

  test('探索の17件の一件ごとのダイジェスト（提案Bの4.6節）', () => {
    assert.deepEqual(
      explored.results.map((r) => [r.label, M.sha256(M.canonical(r))]),
      [
        ['unk:a=0:b=1/2:n=1', 'f1ace650e4c79e265928ca0614ee526b5e712cf8d0366f296b8d54abeef56997'],
        ['unk:a=0:b=1/2:n=2', '1cc098fb19a0a35a41495477a85792b9b0f66f68a56d93e215f3237fba01361c'],
        ['unk:a=0:b=1/2:n=3', '7e993cb95f9774aa2d307d697f53c66c28e7fc0ba17158c034bdbf69e1adc2e2'],
        ['unk:a=0:b=1/2:n=4', '6e277616c301d6d468f1c78bdbd4127f17fa046141714d130883f7588c267e9e'],
        ['unk:a=0:b=1/2:n=5', '1d9d00d889c7230116bd310757ee266cf3459777c7d889e523dda5224621e94d'],
        ['unk:a=0:b=1/2:n=6', '52ce971b0326ef5cf9bce7dd5aa8bc88a18aa4bd44c569ea12f1eb9b28afaa17'],
        ['unk:a=0:b=1/2:n=7', '4e449e8ce5013cd864f28d08d0f61b6f5ca371d5026a5ae2e2ba2dc57a91f9ea'],
        ['unk:a=0:b=1/2:n=8', '1c9be27466580b25752bc7249dbe46470e57dc800da8ab9eb9aaa73acd7e45ee'],
        ['unk:a=0:b=1/2:n=12', 'f786bbff8dec51ae33add2d3d1b976957504edb0e3f8b0a835ca31c8654d8443'],
        ['unk:a=0:b=1/2:n=16', 'deef15719ce77d87e4ccd12dcdeebb59b9078a9f83719d5632dd70d4fd93c517'],
        ['unk:a=1/5:b=2/5:n=10', '6f31c26e6b0568b83e29053ae032f87c681389913b313664a20f176768245988'],
        ['unk:a=1/10:b=1/8:n=10', '94de10d04ef5abef11b4f0e1a7f36e22231998907666414d145982bb83e66e25'],
        ['unk:a=0:b=1/4:n=10', 'c1efb11c58f57415d9c715fe3a3fbbbb6919d885372fc4f1201eab53522b958d'],
        ['unk:a=1/4:b=1/2:n=10', '5f45861cc7c12d42e490d6c92198a9da99f9d8592815aab94818ffcf6c40d0a9'],
        ['unk:a=1/5:b=3/10:n=9', '08a9523cbf0e1f5235ba91a47032a77b3a61e2d3285fbe2fa91bfb497c43fd45'],
        ['iid-unk:a=0:b=1/2:n=8', '72187d0a263822208482b5dd17a57ba8b5b650741a4ab1aa5745f835ba356e7f'],
        ['iid-unk:a=1/5:b=2/5:n=8', '949279367b8d3d74aaed9fbb57df8eaee6c30d3326f1d53413d82b0b9ddd31a8'],
      ],
    )
  })
})

// ---------- 4. 正常系 ----------

describe('正常系', () => {
  test('探索の17件で、check が全て true か not_applicable', () => {
    for (const r of explored.results) assert.deepEqual(falseChecks(r), [], r.label)
    assert.equal(explored.exitCode, 0)
  })

  test('check のキーは、未知回転23個、負の対照5個。適用は値で決まる', () => {
    for (const r of explored.results) assert.deepEqual(Object.keys(r.checks).sort(), r.family === 'iid_control' ? IID_CHECKS : UNK_CHECKS, r.label)
    const notApplicable = (r) => Object.keys(r.checks).filter((k) => r.checks[k] === NA)
    assert.deepEqual(notApplicable(full(3)), [])
    assert.deepEqual(notApplicable(full(2)), ['full_family_four_not_independent'])
    assert.deepEqual(notApplicable(full(1)), ['full_family_four_not_independent'])
    assert.deepEqual(notApplicable(full(16)), ['future_laws_separate_states'])
    assert.deepEqual(notApplicable(byLabel['unk:a=1/5:b=2/5:n=10']), ['full_family_baseline_values', 'full_family_four_not_independent', 'full_family_pairs_and_triples_uniform'])
    assert.deepEqual(notApplicable(byLabel['iid-unk:a=0:b=1/2:n=8']), [])
    assert.deepEqual(notApplicable(byLabel['iid-unk:a=1/5:b=2/5:n=8']), ['valid_iff_balanced'])
    // 既約でない 1/2（2/4）でも全域の族。ラベルは見ない
    const r = one({ ...unk(ZERO, [2, 4], 3), label: 'unk:a=1/5:b=2/5:n=3' })
    assert.equal(M.canonical({ ...r, label: 'unk:a=0:b=1/2:n=3' }), M.canonical(full(3)))
  })

  test('一件のキー（未知回転16個、負の対照10個）', () => {
    assert.deepEqual(Object.keys(full(3)).sort(), ['a', 'b', 'checks', 'closed_forms', 'comparisons', 'derived', 'enumeration', 'family', 'label', 'minimality', 'n', 'predictors', 'risk_by_length', 'selection', 'split', 'state'])
    assert.deepEqual(Object.keys(full(3).derived).sort(), ['full_family', 'mean_beta'])
    assert.deepEqual(Object.keys(full(3).enumeration).sort(), ['histories', 'pieces', 'total_probability'])
    assert.deepEqual(Object.keys(full(3).state).sort(), ['count', 'expected_count', 'table', 'table_inline', 'table_sha256'])
    assert.deepEqual(Object.keys(full(3).closed_forms).sort(), ['face', 'lag', 'state_count'])
    assert.deepEqual(Object.keys(full(3).minimality), ['horizon'])
    assert.deepEqual(Object.keys(byLabel['iid-unk:a=0:b=1/2:n=8']).sort(), ['a', 'atoms', 'b', 'checks', 'family', 'invalid_prefixes', 'label', 'n', 'predictors', 'split'])
    assert.deepEqual(Object.keys(full(8).predictors).sort(), ['BC', 'BV', 'BVC', 'count', 'count_face', 'face', 'full_history', 'markov_1', 'markov_2', 'markov_3', 'markov_5', 'markov_8', 'none', 'run'])
    assert.deepEqual(Object.keys(full(4).predictors).sort(), ['BC', 'BV', 'BVC', 'count', 'count_face', 'face', 'full_history', 'markov_1', 'markov_2', 'markov_3', 'none', 'run'])
    for (const key of ['BC', 'BVC', 'full_history']) assert.deepEqual(Object.keys(full(4).predictors[key]).sort(), ['brier', 'classes'])
    for (const key of ['none', 'face', 'count', 'count_face', 'run', 'markov_3', 'BV']) assert.deepEqual(Object.keys(full(4).predictors[key]).sort(), ['brier', 'classes', 'table'])
    assert.deepEqual(full(8).comparisons.map((x) => x.baseline), ['none', 'face', 'count', 'count_face', 'run', 'markov_1', 'markov_2', 'markov_3', 'markov_5', 'markov_8', 'BV'])
  })

  test('全域の族: 列の数、R_H(n)、状態を分ける未来の長さ（Design Contract 15節と、二つの提案の値）', () => {
    const more = run([unk(ZERO, HALF, 9), unk(ZERO, HALF, 10)]).results
    const all = [1, 2, 3, 4, 5, 6, 7, 8].map(full).concat(more, [full(12), full(16)])
    assert.deepEqual(all.map((r) => r.enumeration.histories), ['2', '4', '8', '16', '28', '48', '72', '108', '152', '208', '356', '836'])
    assert.deepEqual(all.map((r) => r.minimality.horizon), ['3', '3', '3', '2', '2', '3', '4', '5', '6', '7', '9', 'not_computed'])
    assert.deepEqual(full(16).risk_by_length.slice(0, 9), [fr(1, 4), fr(1, 4), fr(1, 4), fr(2, 9), fr(3, 16), fr(31, 200), fr(973, 7200), fr(1301, 11025), fr(24223, 235200)])
    assert.deepEqual(full(16).risk_by_length[12], fr(10054769, 139708800))
    assert.deepEqual(full(16).risk_by_length[16], fr('9480489479', '173145772800'))
    // 短い列の R_H は、長い条件の先頭と同じ値
    for (const r of all) assert.deepEqual(r.risk_by_length, full(16).risk_by_length.slice(0, Number(r.n) + 1), r.label)
    assert.deepEqual(['face', 'count', 'run', 'markov_2', 'BV', 'full_history'].map((k) => brier(full(3), k)), [fr(1, 4), fr(2, 9), fr(17, 72), fr(1, 4), fr(2, 9), fr(2, 9)])
    assert.deepEqual(['count', 'count_face', 'run', 'BV'].map((k) => brier(full(4), k)), [fr(7, 32), fr(5, 24), fr(67, 288), fr(3, 16)])
    for (const n of [3, 4, 5, 6, 7, 8, 12, 16]) assert.deepEqual(brier(full(n), 'markov_3'), fr(2, 9))
  })

  test('全域の族: 長さ5の列の法則（交換可能でない。Design Contract 13節）', () => {
    const law = Object.fromEntries(full(5).state.table.map((row) => [row.history, row.w]))
    assert.deepEqual([law['01010'], law['00011'], law['00010']], [fr(1, 16), fr(1, 24), undefined])
  })

  test('区間を狭めた族: 列の数、R_H、基準のrisk', () => {
    const small = run([1, 2, 3, 4, 5, 6].map((n) => unk([1, 5], [2, 5], n))).results
    const ten = byLabel['unk:a=1/5:b=2/5:n=10']
    assert.deepEqual(small.map((r) => r.enumeration.histories).concat(ten.enumeration.histories), ['2', '4', '8', '14', '22', '32', '100'])
    assert.deepEqual(small.map((r) => r.minimality.horizon).concat(ten.minimality.horizon), ['1', '1', '1', '2', '3', '4', '5'])
    assert.deepEqual(ten.risk_by_length.slice(0, 5), [fr(1, 4), fr(6, 25), fr(21, 128), fr(131, 810), fr(3079613, 19918080)])
    assert.deepEqual(ten.risk_by_length[10], fr(3453173, 43545600))
    assert.deepEqual(small.slice(2).map((r) => brier(r, 'run')), Array(4).fill(fr(787, 4800)))
    assert.deepEqual(['count', 'count_face'].map((k) => brier(small[2], k)), [fr(779, 3510), fr(2363, 10800)])
    // n=3 の列 000 は確率 1/80 で、次は必ず表
    assert.deepEqual(small[2].state.table[0], { B: '0', beta_hi: fr(1, 2), beta_lo: fr(2, 5), ceiling: [['2', '0']], floor: [['0', '0']], history: '000', p: fr(1), w: fr(1, 80) })

    const narrow = one(unk([1, 10], [1, 8], 12))
    assert.ok(passes(narrow))
    assert.deepEqual(narrow.risk_by_length.slice(1, 6), [fr(279, 1600), fr(99, 620), fr(117, 880), fr(9, 130), fr(1, 18)])
    for (let k = 5; k <= 12; k++) assert.deepEqual(narrow.risk_by_length[k], fr(1, 18)) // 狭義には減らない
    const narrowTen = byLabel['unk:a=1/10:b=1/8:n=10']
    assert.deepEqual([narrowTen.enumeration.histories, narrowTen.minimality.horizon, brier(narrowTen, 'run'), brier(narrowTen, 'full_history')], ['22', '7', fr(1, 18), fr(1, 18)])
    assert.deepEqual(narrowTen.comparisons.find((x) => x.baseline === 'run'), { baseline: 'run', gap: fr(0), strict: false }) // 連の長さの基準と同点

    const low = byLabel['unk:a=0:b=1/4:n=10']
    const high = byLabel['unk:a=1/4:b=1/2:n=10']
    assert.deepEqual([low, high].map((r) => [r.enumeration.histories, r.minimality.horizon, brier(r, 'full_history')]), Array(2).fill(['106', '7', fr(32104571, 381024000)]))
    assert.deepEqual(brier(low, 'count'), fr(1188839, 5392800))
    const sym = byLabel['unk:a=1/5:b=3/10:n=9']
    assert.deepEqual([sym.enumeration.histories, sym.minimality.horizon, brier(sym, 'full_history')], ['40', '5', fr(97, 1323)])
  })

  test('M7 の3: 4(k+1)R_H(k) ≤ ⌊log2 N(k+1)⌋（対数を使わない十分条件。全域の族の k=1,2 では等号）', () => {
    const floorLog2 = (N) => BigInt(N.toString(2).length - 1)
    let pairs = 0
    for (const c of EXPLORATION.filter((x) => x.family === 'unknown_rotation')) {
      const { a, b, n } = internal(c)
      const risks = byLabel[c.label].risk_by_length
      for (let k = 1; k <= n; k++) {
        // 4(k+1)·num/den ≤ L  ⇔  4(k+1)·num ≤ L·den
        const left = 4n * BigInt(k + 1) * BigInt(risks[k].num)
        const right = floorLog2(M.stateCountFormula(a, b, k + 1)) * BigInt(risks[k].den)
        assert.ok(left <= right, `${c.label} k=${k}`)
        if (c.label === 'unk:a=0:b=1/2:n=16' && k <= 2) assert.equal(left, right)
        pairs++
      }
    }
    assert.equal(pairs, 1 + 2 + 3 + 4 + 5 + 6 + 7 + 8 + 12 + 16 + 10 * 4 + 9)
  })
})

// ---------- 5. 境界 ----------

describe('境界', () => {
  test('n=1: I=(2a,2b)。支えは切れ目0だけ。selection は4個。現在の面の基準と同点', () => {
    for (const [a, b] of [[ZERO, HALF], [[1, 5], [2, 5]], [ZERO, [1, 4]], [[1, 4], HALF]]) {
      const r = one(unk(a, b, 1))
      assert.ok(passes(r), r.label)
      assert.equal(r.enumeration.histories, '2')
      for (const row of r.state.table) {
        assert.deepEqual([row.beta_lo, row.beta_hi], [M.fracJson(q(2 * a[0], a[1])), M.fracJson(q(2 * b[0], b[1]))])
        assert.deepEqual([row.floor, row.ceiling], [[['0', '0']], [['0', '0']]])
      }
      assert.deepEqual(r.selection.map((x) => [x.s, x.c, x.M]), [['1', '0', '1'], ['2', '0', '1'], ['3', '0', '1'], ['4', '0', '1']])
      assert.deepEqual(r.comparisons.find((x) => x.baseline === 'face'), { baseline: 'face', gap: fr(0), strict: false })
      assert.deepEqual(Object.keys(r.predictors).sort(), ['BC', 'BV', 'BVC', 'count', 'count_face', 'face', 'full_history', 'markov_1', 'none', 'run'])
      assert.equal(r.closed_forms.lag.length, 1)
      assert.equal(r.risk_by_length.length, 2)
    }
  })

  test('n=2: 全域の族では現在の面と同点。全域でなければ狭義に勝つ（M7 の4）', () => {
    assert.deepEqual(full(2).risk_by_length, [fr(1, 4), fr(1, 4), fr(1, 4)])
    assert.deepEqual(full(2).comparisons.find((x) => x.baseline === 'face').strict, false)
    assert.deepEqual(full(2).selection.map((x) => `${x.s},${x.c},${x.M}`), ['1,0,2', '2,0,1', '2,1,1', '3,0,1', '3,1,1', '4,0,1', '4,1,1'])
    // a+b=1/2 で全域でない: face は 1/4 のまま。P(f_1=f_2=1)=E[(2β−1)_+]=1/20 なので、R_H(2)=(1/10)(9/10)=9/100
    const sym = one(unk([1, 5], [3, 10], 2))
    assert.ok(passes(sym))
    assert.deepEqual([brier(sym, 'face'), sym.risk_by_length[2], sym.closed_forms.lag], [fr(1, 4), fr(9, 100), [fr(1, 2), fr(9, 10)]])
    assert.deepEqual(sym.comparisons.find((x) => x.baseline === 'face'), { baseline: 'face', gap: fr(4, 25), strict: true })
    assert.deepEqual(Object.keys(sym.predictors).filter((k) => k.startsWith('markov')), ['markov_1', 'markov_2'])
    // 差がごく小さい厳密な比較: (1/41,39/82) では R_H(2)=2·(1/2)(37/82)(45/82)=1665/6724<1/4、κ_2=45/82
    const close = one(unk([1, 41], [39, 82], 2))
    assert.ok(passes(close))
    assert.deepEqual([brier(close, 'face'), close.risk_by_length[2], close.closed_forms.lag[1], close.minimality.horizon], [fr(1, 4), fr(1665, 6724), fr(45, 82), '2'])
    assert.equal(close.comparisons.find((x) => x.baseline === 'face').strict, true)
    // a+b≠1/2
    const other = one(unk([1, 5], [2, 5], 2))
    assert.deepEqual([brier(other, 'face'), other.risk_by_length[2]], [fr(6, 25), fr(21, 128)])
  })

  test('n=3: 全域の族で初めて、現在の面と直近2個の基準を狭義に上回る', () => {
    assert.deepEqual(full(3).comparisons.filter((x) => ['face', 'markov_2', 'markov_3'].includes(x.baseline)), [
      { baseline: 'face', gap: fr(1, 36), strict: true },
      { baseline: 'markov_2', gap: fr(1, 36), strict: true },
      { baseline: 'markov_3', gap: fr(0), strict: false },
    ])
    assert.equal(full(3).selection.length, 9)
    assert.equal(full(4).selection.length, 10)
  })

  test('a=0、b=1/2、全域の族、a+b=1/2 で全域でない区間', () => {
    for (const label of ['unk:a=0:b=1/4:n=10', 'unk:a=1/4:b=1/2:n=10', 'unk:a=0:b=1/2:n=12', 'unk:a=1/5:b=3/10:n=9']) assert.ok(passes(byLabel[label]), label)
    const sym = byLabel['unk:a=1/5:b=3/10:n=9']
    assert.deepEqual([sym.derived, brier(sym, 'face'), sym.closed_forms.lag[0]], [{ full_family: false, mean_beta: fr(1, 2) }, fr(1, 4), fr(1, 2)])
    assert.notDeepEqual(sym.closed_forms.lag[1], fr(1, 2)) // 二枚ずつ独立ではない
    assert.deepEqual([full(12).derived, full(12).closed_forms.lag], [{ full_family: true, mean_beta: fr(1, 2) }, Array(12).fill(fr(1, 2))])
    assert.deepEqual(byLabel['unk:a=0:b=1/4:n=10'].derived, { full_family: false, mean_beta: fr(1, 4) })
  })

  test('分母が n 未満の分数を内側に一つも含まない狭い区間: 列の数は 2n で、どの列も I=(2a,2b)', () => {
    const r = one(unk([1, 43], [2, 43], 5))
    assert.ok(passes(r))
    assert.deepEqual([r.enumeration.histories, r.state.expected_count, r.enumeration.pieces], ['10', '10', '10'])
    for (const row of r.state.table) assert.deepEqual([row.beta_lo, row.beta_hi], [fr(2, 43), fr(4, 43)])
    assert.deepEqual(r.state.table.map((row) => row.history), ['00000', '00001', '00011', '00111', '01111', '10000', '11000', '11100', '11110', '11111'])
  })

  test('端が分母の小さい分数に重なる区間（2a=1/3）: 端の分数は数えない', () => {
    const [five, nine] = run([unk([1, 6], [1, 3], 5), unk([1, 6], [1, 3], 9)]).results
    assert.ok(passes(five) && passes(nine))
    assert.deepEqual([five.enumeration.histories, nine.enumeration.histories], ['16', '60'])
    assert.deepEqual([five.state.count, nine.state.expected_count], ['16', '60'])
  })

  test('支えが I の端の一点で触れるだけの切れ目は入れない（(1/4,1/2)、n=3）', () => {
    const r = one(unk([1, 4], HALF, 3))
    assert.ok(passes(r))
    const row = (history, floor, ceiling, p, w) => ({ B: history[2], beta_hi: fr(1), beta_lo: fr(1, 2), ceiling, floor, history, p, w })
    assert.deepEqual(r.state.table, [
      row('001', [['0', '0']], [['1', '0']], fr(1, 3), fr(1, 8)),
      row('010', [['2', '2']], [['0', '0']], fr(2, 3), fr(1, 4)),
      row('011', [['1', '1']], [['2', '1']], fr(0), fr(1, 8)),
      row('100', [['1', '1']], [['2', '1']], fr(1), fr(1, 8)),
      row('101', [['2', '2']], [['0', '0']], fr(1, 3), fr(1, 4)),
      row('110', [['0', '0']], [['1', '0']], fr(2, 3), fr(1, 8)),
    ])
    assert.deepEqual([r.minimality.horizon, r.risk_by_length], ['2', [fr(1, 4), fr(3, 16), fr(1, 6), fr(1, 6)]])
    // 全域の族では、同じ列 001 の底の支えに切れ目2が入る（Design Contract 2節の例）
    assert.deepEqual(full(3).state.table[1], { B: '1', beta_hi: fr(1), beta_lo: fr(0), ceiling: [['1', '0']], floor: [['0', '0'], ['2', '1']], history: '001', p: fr(2, 3), w: fr(1, 8) })
    // 採用案が参考に挙げた一件ぶんのダイジェスト
    assert.equal(M.sha256(M.canonical(r)), '51d898cb4aa212bbda6e4ad81c3a4184ae3fb02647d8f7ebad4eb9a0c28c967e')
  })

  test('状態の表を出力に入れるのは n≤8。table_sha256 は、いつも全部の行', () => {
    const rows = (c) => {
      const { a, b, n } = internal(c)
      const E = M.enumerate(a, b)
      while (E.levels.length < n + 2) E.extend()
      return [...E.levels[n].keys()].sort().map((history) => {
        const w = E.levels[n].get(history).prob
        const w1 = E.levels[n + 1].get(`${history}1`)?.prob ?? M.Q(0n)
        return M.stateRow(history, M.features(history, a, b), M.div(w1, w), w, a, b)
      })
    }
    assert.deepEqual([full(8).state.table_inline, full(8).state.table.length], [true, 108])
    assert.deepEqual(full(8).state.table, rows(EXPLORATION[7]))
    assert.equal(full(8).state.table_sha256, M.sha256(M.canonical(full(8).state.table)))
    for (const c of EXPLORATION.filter((x) => x.family === 'unknown_rotation' && Number(x.n) > 8)) {
      const r = byLabel[c.label]
      assert.deepEqual([r.state.table_inline, r.state.table], [false, []], c.label)
      const all = rows(c)
      assert.equal(String(all.length), r.enumeration.histories)
      assert.equal(r.state.table_sha256, M.sha256(M.canonical(all)), c.label)
    }
  })

  test('n>12 では、状態を分ける未来の長さを計算しない', () => {
    assert.deepEqual([full(16).minimality.horizon, full(16).checks.future_laws_separate_states], ['not_computed', NA])
    assert.deepEqual([full(12).minimality.horizon, full(12).checks.future_laws_separate_states], ['9', true])
    // 境目は 12 と 13 の間
    const [twelve, thirteen] = run([unk([1, 10], [1, 8], 12), unk([1, 10], [1, 8], 13)]).results
    assert.ok(passes(twelve) && passes(thirteen))
    assert.match(twelve.minimality.horizon, /^[1-9][0-9]*$/)
    assert.deepEqual([twelve.checks.future_laws_separate_states, thirteen.minimality.horizon, thirteen.checks.future_laws_separate_states], [true, 'not_computed', NA])
  })

  test('C_n が invalid の列の行（起きないはずである）: 式の値と、空の支え', () => {
    const [a, b] = [q(0), q(1, 2)]
    const f = M.features('01000', a, b) // 反転の列 1100 は balanced でない
    assert.deepEqual(f.C, { valid: false, key: 'invalid' })
    assert.deepEqual(M.stateRow('01000', f, q(1, 2), q(1, 32), a, b), { B: '0', beta_hi: fr(1, 2), beta_lo: fr(1, 2), ceiling: [], floor: [], history: '01000', p: fr(1, 2), w: fr(1, 32) })
  })
})

// ---------- 6. 不可能な入力 ----------

describe('不可能な入力', () => {
  const ok = unk([1, 5], [2, 5], 2)
  const rejected = (text) => assert.throws(() => M.runRequest(text), M.InputError)

  test('範囲の外: a<0、b>1/2、a=b、a>b、n<1', () => {
    for (const [a, b, n] of [
      [fr(-1, 5), fr(2, 5), '2'],
      [fr(1, 5), fr(3, 5), '2'],
      [fr(1, 5), fr(51, 100), '2'],
      [fr(1, 5), fr(1, 5), '2'],
      [fr(2, 10), fr(1, 5), '2'],
      [fr(2, 5), fr(1, 5), '2'],
      [fr(1, 5), fr(2, 5), '0'],
      [fr(1, 5), fr(2, 5), '-1'],
    ])
      rejected(request({ ...ok, a, b, n }))
  })

  test('整数の文字列でないもの: 03、+3、-0、空白つき、空、JSONの数値', () => {
    for (const n of ['03', '+3', '-0', ' 3', '3 ', '3\n', '', '3.0', '1e1', 3, null, true, ['3']]) rejected(request({ ...ok, n }))
    for (const den of ['0', '-2', '05', 5, '']) rejected(request({ ...ok, a: { num: '1', den } }))
    for (const num of ['01', 1, '1/5', '']) rejected(request({ ...ok, b: { num, den: '5' } }))
  })

  test('キーの過不足と、型の違い', () => {
    rejected(request({ ...ok, features: 'rotation' }))
    rejected(request({ ...ok, alpha: fr(1, 5) }))
    for (const key of ['family', 'label', 'split', 'a', 'b', 'n']) {
      const { [key]: _, ...rest } = ok
      rejected(request(rest))
    }
    rejected(request({ ...ok, a: { num: '1', den: '5', extra: '0' } }))
    rejected(request({ ...ok, a: { num: '1' } }))
    rejected(request({ ...ok, a: '1/5' }))
    rejected(request({ ...ok, b: ['2', '5'] }))
    rejected(request('x'))
    rejected(request(null))
    rejected(request([ok]))
  })

  test('family、split、label', () => {
    for (const family of ['rotation', 'band', 'unknown-rotation', '', 1]) rejected(request({ ...ok, family }))
    for (const split of ['test', 'Exploration', '', null]) rejected(request({ ...ok, split }))
    for (const label of ['', 'ラベル', 'a\tb', 'a\nb', '\u007f', 7]) rejected(request({ ...ok, label }))
    rejected(request(ok, ok)) // label の重複
    rejected(request(ok, { ...iid(ZERO, HALF, 2), label: ok.label }))
  })

  test('入力の全体の形', () => {
    for (const text of ['', '{', 'null', '[]', '"x"', '{"cases":[]}', '{"schemaVersion":"1"}', '{"cases":[],"schemaVersion":"2"}', '{"cases":[],"schemaVersion":1}', '{"cases":{},"schemaVersion":"1"}', '{"cases":[],"schemaVersion":"1","extra":"1"}'])
      rejected(text)
  })

  test('不正な条件が一つでもあれば、何も計算しない', () => {
    rejected(request(unk(ZERO, HALF, 3), { ...ok, n: '0' }))
  })

  test('受け付ける入力: 空の cases、既約でない分数、境目の値、印字できるASCIIのラベル', () => {
    assert.deepEqual(run([]), { results: [], results_sha256: M.sha256('[]'), schemaVersion: '1', output: `{"results":[],"results_sha256":"${M.sha256('[]')}","schemaVersion":"1"}\n`, exitCode: 0 })
    const reduced = one(unk([1, 5], [2, 5], 3))
    const r = one({ ...unk([2, 10], [4, 10], 3), label: reduced.label })
    assert.deepEqual([r.a, r.b], [fr(1, 5), fr(2, 5)])
    assert.equal(M.canonical(r), M.canonical(reduced))
    assert.deepEqual(one({ ...unk([0, 7], [3, 6], 3), label: full(3).label }), full(3)) // 0/7 と 3/6 は、0 と 1/2
    const odd = one({ ...unk(ZERO, HALF, 1), label: ' ~!"#$%&\'()*+,-./:;<=>?@[\\]^_`{|}', split: 'holdout' })
    assert.deepEqual([odd.label, odd.split], [' ~!"#$%&\'()*+,-./:;<=>?@[\\]^_`{|}', 'holdout'])
    // label は解釈しない。値と食い違っていても、値で計算する
    assert.equal(one({ ...unk([1, 5], [2, 5], 3), label: 'unk:a=0:b=1/2:n=99' }).enumeration.histories, '8')
  })
})

// ---------- 7. 決定性 ----------

describe('決定性', () => {
  test('同じ入力で二回実行して、出力のバイトが同じ', () => {
    assert.equal(run(EXPLORATION).output, explored.output)
    const cases = [unk([1, 6], [1, 3], 7), iid([1, 6], [1, 3], 7)]
    assert.equal(run(cases).output, run(cases).output)
  })

  test('条件の並びを変えても、一件ごとの出力は同じ', () => {
    const reversed = run([...EXPLORATION].reverse()).results.reverse()
    assert.deepEqual(reversed, explored.results)
  })
})

// ---------- 8. 情報の締切 ----------

describe('情報の締切', () => {
  const [a, b] = [q(1, 5), q(2, 5)]

  test('特徴の関数の引数は、列と、既知の a、b だけ', () => {
    assert.equal(M.features.length, 3)
    assert.equal(M.flipCounts.length, 1)
    assert.deepEqual(M.features('0110', a, b), {
      B: '0',
      c20: 1,
      c21: 1,
      ones: 2,
      run: 1,
      F: [0, 1, 1, 2],
      C: { valid: true, lo: q(2, 5), hi: q(4, 5), floor: [['1', '1'], ['3', '2']], ceiling: [['0', '0'], ['2', '1']], key: '2/5|4/5|1,1;3,2|0,0;2,1' },
    })
  })

  test('x_n だけが違う二つの原子で、特徴に渡るのは同じ長さ n の列', () => {
    const n = 6
    const seen = []
    const { atoms } = M.tallyAtoms(M.iidAtoms(n), (history) => {
      seen.push(history)
      return { face: `B=${history[n - 1]}` }
    })
    assert.equal(atoms, 128n)
    assert.ok(seen.every((history) => history.length === n))
    assert.equal(new Set(seen).size, 64)
    assert.deepEqual([...M.iidAtoms(2)], [['00', 0], ['00', 1], ['01', 0], ['01', 1], ['10', 0], ['10', 1], ['11', 0], ['11', 1]])
  })

  test('状態の表は、x_n が二通りある列でも一行（特徴は列だけで決まる）', () => {
    const r = full(5)
    const histories = r.state.table.map((row) => row.history)
    assert.equal(new Set(histories).size, histories.length)
    assert.ok(r.state.table.some((row) => row.p.num !== '0' && row.p.num !== row.p.den))
    const E = M.enumerate(q(0), q(1, 2))
    while (E.levels.length < 7) E.extend()
    for (const row of r.state.table) {
      const f = M.features(row.history, q(0), q(1, 2))
      for (const next of ['0', '1']) if (E.levels[6].has(row.history + next)) assert.deepEqual(M.features((row.history + next).slice(0, 5), q(0), q(1, 2)), f)
      assert.deepEqual([row.floor, row.ceiling, row.beta_lo, row.beta_hi], [f.C.floor, f.C.ceiling, M.fracJson(f.C.lo), M.fracJson(f.C.hi)])
    }
  })
})

// ---------- 9. 方法Eと方法Fの素朴な再計算 ----------

describe('方法Eと方法Fの素朴な再計算', () => {
  const FAMILIES = [
    [ZERO, HALF],
    [[1, 5], [2, 5]],
    [[1, 10], [1, 8]],
    [ZERO, [1, 4]],
    [[1, 4], HALF],
    [[1, 6], [1, 3]],
    [[1, 5], [3, 10]],
    [[1, 43], [2, 43]],
  ]

  for (const [a, b] of FAMILIES)
    test(`(${name(a)},${name(b)})、n=1..6: 格子の上の台形則と、列の確率、次が表の確率が一致する`, () => {
      for (let n = 1; n <= 6; n++) {
        const r = one(unk(a, b, n))
        assert.ok(passes(r), r.label)
        const naive = naiveLaw(a, b, n)
        assert.deepEqual(r.state.table.map((row) => row.history), [...naive.keys()].sort(), r.label)
        for (const row of r.state.table) assert.deepEqual({ w: row.w, p: row.p }, naive.get(row.history), `${r.label} ${row.history}`)
      }
    })

  test('手計算の値（(1/5,2/5)、n=3）: 素朴な再計算も同じ', () => {
    const naive = naiveLaw([1, 5], [2, 5], 3)
    assert.deepEqual(naive.get('001'), { w: fr(3, 16), p: fr(26, 45) })
    assert.deepEqual(naive.get('010'), { w: fr(9, 80), p: fr(8, 27) })
    assert.deepEqual(naive.get('011'), { w: fr(3, 16), p: fr(1, 15) })
    assert.deepEqual(naive.get('000'), { w: fr(1, 80), p: fr(1) })
  })

  test('分点の分母を n−1 までにすると、flip_formula_matches が偽になる', () => {
    const c = internal(unk([1, 5], [2, 5], 3))
    const upTo = (maxDen, ends) => (a, b) => {
      const [lo, hi] = [M.mul(q(2), a), M.mul(q(2), b)]
      return ends ? [lo, ...M.fractionsIn(lo, hi, BigInt(maxDen), false), hi] : M.fractionsIn(lo, hi, BigInt(maxDen), false)
    }
    assert.deepEqual(falseChecks(M.unknownCase(c)), [])
    assert.deepEqual(falseChecks(M.unknownCase(c, { divisionPoints: upTo(3, true) })), [])
    assert.deepEqual(falseChecks(M.unknownCase(c, { divisionPoints: upTo(2, true) })), ['flip_formula_matches'])
    // 2a と 2b を分点から外すと、列の確率の式も合わなくなる
    assert.deepEqual(falseChecks(M.unknownCase(c, { divisionPoints: upTo(3, false) })), ['history_probability_matches', 'flip_formula_matches'])
    // 全域の族では、0 と 1 がもともと分点なので、外しても変わらない
    const fullCase = internal(unk(ZERO, HALF, 3))
    assert.deepEqual(falseChecks(M.unknownCase(fullCase, { divisionPoints: (a, b, n) => M.fractionsIn(q(0), q(1), BigInt(n), true) })), [])
    assert.deepEqual(M.divisionPoints(q(1, 5), q(2, 5), 3).map(M.fracJson), [fr(2, 5), fr(1, 2), fr(2, 3), fr(4, 5)])
    assert.deepEqual(M.divisionPoints(q(1, 6), q(1, 3), 4).map(M.fracJson), [fr(1, 3), fr(1, 2), fr(2, 3)])
  })
})

// ---------- 10. 鏡映 ----------

describe('鏡映', () => {
  // 奇数の時刻のコインを反転すると、(1/2−b, 1/2−a) の族になる（M0 の3）
  const PAIRS = [
    [byLabel['unk:a=0:b=1/4:n=10'], byLabel['unk:a=1/4:b=1/2:n=10']],
    [byLabel['unk:a=1/10:b=1/8:n=10'], one(unk([3, 8], [2, 5], 10))],
    [one(unk([1, 5], [2, 5], 6)), one(unk([1, 10], [3, 10], 6))],
    [one(unk([1, 6], [1, 3], 7)), one(unk([1, 6], [1, 3], 7))],
  ]

  test('列の数、face、markov_k、BV、列の全体のrisk、risk_by_length、horizon が同じ', () => {
    for (const [x, y] of PAIRS) {
      assert.ok(passes(x) && passes(y), y.label)
      assert.deepEqual([y.enumeration.histories, y.state.count, y.risk_by_length, y.minimality.horizon], [x.enumeration.histories, x.state.count, x.risk_by_length, x.minimality.horizon], y.label)
      for (const key of Object.keys(x.predictors).filter((k) => /^(none|face|markov_\d|BV|BC|BVC|full_history)$/.test(k))) assert.deepEqual([key, brier(y, key), y.predictors[key].classes], [key, brier(x, key), x.predictors[key].classes], y.label)
    }
  })

  test('lag は、偶数のずれで同じ、奇数のずれで足して1', () => {
    for (const [x, y] of PAIRS)
      x.closed_forms.lag.forEach((value, i) => {
        const other = y.closed_forms.lag[i]
        if ((i + 1) % 2 === 0) assert.deepEqual(other, value, `${y.label} lag ${i + 1}`)
        else assert.deepEqual(M.fracJson(M.add(q(value.num, value.den), q(other.num, other.den))), fr(1), `${y.label} lag ${i + 1}`)
      })
  })

  test('count、count_face、run は違う（(0,1/4) と (1/4,1/2)、n=10）', () => {
    const [x, y] = PAIRS[0]
    for (const key of ['count', 'count_face', 'run']) assert.notDeepEqual(brier(x, key), brier(y, key), key)
  })

  test('列ごとの対応: 奇数の時刻を反転した列が、同じ確率で出る', () => {
    const [x, y] = [one(unk([1, 5], [2, 5], 6)), one(unk([1, 10], [3, 10], 6))]
    const flipOdd = (history) => [...history].map((ch, t) => (t % 2 === 1 ? String(1 - Number(ch)) : ch)).join('')
    const law = Object.fromEntries(y.state.table.map((row) => [row.history, row.w]))
    for (const row of x.state.table) assert.deepEqual(law[flipOdd(row.history)], row.w, row.history)
  })
})

// ---------- 11. 負の対照 ----------

describe('負の対照', () => {
  const half = (r) => {
    assert.deepEqual(falseChecks(r), [], r.label)
    for (const [key, p] of Object.entries(r.predictors)) assert.deepEqual([p.all_half, p.brier], [true, fr(1, 4)], `${r.label} ${key}`)
    assert.equal(r.atoms, String(2n ** BigInt(Number(r.n) + 1)))
  }
  const classes = (r, ...keys) => keys.map((k) => r.predictors[k].classes)

  test('探索の二件: 原子は 2^{n+1} 個。どの特徴を足しても、次が表はちょうど半分', () => {
    const fullEight = byLabel['iid-unk:a=0:b=1/2:n=8']
    const partEight = byLabel['iid-unk:a=1/5:b=2/5:n=8']
    half(fullEight)
    half(partEight)
    assert.deepEqual([fullEight.atoms, fullEight.invalid_prefixes, ...classes(fullEight, 'BC', 'BVC', 'full_history', 'face', 'markov_8')], ['512', '148', '110', '140', '256', '2', '256'])
    assert.deepEqual([partEight.atoms, partEight.invalid_prefixes, ...classes(partEight, 'BV', 'BC', 'BVC')], ['512', '198', '40', '60', '98'])
    assert.deepEqual(Object.keys(fullEight.predictors).sort(), ['BC', 'BV', 'BVC', 'count', 'count_face', 'face', 'full_history', 'markov_1', 'markov_2', 'markov_3', 'markov_5', 'markov_8', 'run'])
    assert.deepEqual([fullEight.checks.valid_iff_balanced, partEight.checks.valid_iff_balanced], [true, NA])
    // invalid の列の数は 2^n−N(n)。valid の列の数は、未知回転の一件の列の数と同じ
    assert.equal(256 - 148, Number(full(8).enumeration.histories))
  })

  test('全域の族、n=1..7,9,10,11: invalid の数と、BC・BVC の区分の数（提案Aの8.2節）', () => {
    const ns = [1, 2, 3, 4, 5, 6, 7, 9, 10, 11]
    const results = run(ns.map((n) => iid(ZERO, HALF, n))).results
    results.forEach(half)
    assert.deepEqual(results.map((r) => r.invalid_prefixes), ['0', '0', '0', '0', '4', '16', '56', '360', '816', '1776'])
    assert.deepEqual(results.map((r) => r.predictors.BC.classes), ['2', '4', '8', '16', '30', '50', '74', '154', '210', '274'])
    assert.deepEqual(results.map((r) => r.predictors.BVC.classes), ['2', '4', '8', '16', '30', '56', '96', '194', '260', '336'])
    assert.ok(results.every((r) => r.checks.valid_iff_balanced === true))
    assert.deepEqual(Object.keys(results[6].predictors).sort(), ['BC', 'BV', 'BVC', 'count', 'count_face', 'face', 'full_history', 'markov_1', 'markov_2', 'markov_3', 'markov_5', 'run']) // n=7: markov_8 も none も無い
  })

  test('invalid の区分にも原子が入っていて、そこでも次が表はちょうど半分', () => {
    const [a, b] = [q(0), q(1, 2)]
    const { atoms, tables } = M.tallyAtoms(M.iidAtoms(8), (history) => ({ BC: M.predictorKeys(history, M.features(history, a, b)).BC }))
    assert.equal(atoms, 512n)
    assert.equal(tables.BC.size, 110)
    assert.deepEqual([tables.BC.get('0|invalid'), tables.BC.get('1|invalid')], [[148n, 74n], [148n, 74n]])
  })

  test('balanced の定義: 同じ長さのどの二つの窓でも、1の数の差が1以下', () => {
    for (const word of ['', '0', '1', '01', '11', '0110', '010010', '1011011', '0000000', '1111']) assert.equal(M.isBalanced(word), true, word)
    for (const word of ['1100', '0011', '1010001', '11011011100']) assert.equal(M.isBalanced(word), false, word) // 11 と 00、101 と 000
    assert.deepEqual([M.flipWord('01000'), M.flipWord('0'), M.flipWord('0011')], ['1100', '', '010'])
    // balanced な語の数は 1+Σ(m−i+1)φ(i)（長さ m=0..7）
    assert.deepEqual([0, 1, 2, 3, 4, 5, 6, 7].map((m) => words(m).filter(M.isBalanced).length), [1, 2, 4, 8, 14, 24, 36, 54])
  })

  test('特徴に x_n を混ぜた版では、every_bucket_exactly_half が false になる', () => {
    const n = 5
    const [a, b] = [q(0), q(1, 2)]
    const keysOf = (history) => {
      const { none, ...keys } = M.predictorKeys(history, M.features(history, a, b))
      return keys
    }
    const honest = M.tallyAtoms(M.iidAtoms(n), keysOf)
    assert.deepEqual(M.iidChecks(n, honest.atoms, M.iidPredictors(honest)), { all_prefixes_kept: true, every_bucket_exactly_half: true, every_risk_is_quarter: true })
    // 漏れのある版: 特徴の関数に、x_n を足した列を渡す
    const leaking = (function* () {
      for (const [history, next] of M.iidAtoms(n)) yield [history + next, next]
    })()
    const leaky = M.tallyAtoms(leaking, keysOf)
    const predictors = M.iidPredictors(leaky)
    assert.deepEqual(M.iidChecks(n, leaky.atoms, predictors), { all_prefixes_kept: true, every_bucket_exactly_half: false, every_risk_is_quarter: false })
    assert.deepEqual([predictors.face.all_half, predictors.BC.all_half, predictors.full_history.brier], [false, false, fr(0)])
  })

  test('列を一つでも捨てると、all_prefixes_kept が false になる', () => {
    const dropped = (function* () {
      for (const atom of M.iidAtoms(4)) if (atom[0] !== '0110') yield atom
    })()
    const counted = M.tallyAtoms(dropped, (history) => ({ face: `B=${history[3]}` }))
    assert.equal(M.iidChecks(4, counted.atoms, M.iidPredictors(counted)).all_prefixes_kept, false)
    // 次が表の原子を一つだけ捨てると、半分より少ない区分ができる
    const oneAtom = (function* () {
      for (const atom of M.iidAtoms(4)) if (!(atom[0] === '0110' && atom[1] === 1)) yield atom
    })()
    const short = M.tallyAtoms(oneAtom, (history) => ({ face: `B=${history[3]}` }))
    assert.deepEqual(short.tables.face.get('B=0'), [15n, 7n])
    assert.deepEqual(M.iidChecks(4, short.atoms, M.iidPredictors(short)), { all_prefixes_kept: false, every_bucket_exactly_half: false, every_risk_is_quarter: false })
  })
})

// ---------- 12. check が形だけでないこと ----------

describe('check が形だけでないこと', () => {
  test('閉じた式に別の (a,b) を渡すと、式と比べる check が false になる', () => {
    const c = internal(unk([1, 5], [2, 5], 5))
    assert.deepEqual(falseChecks(M.unknownCase(c)), [])
    const wrong = M.unknownCase(c, { closed: { a: q(1, 6), b: q(1, 3) } })
    for (const key of ['state_count_matches', 'history_probability_matches', 'flip_formula_matches', 'face_risk_closed_form', 'pair_law_closed_form']) assert.equal(wrong.checks[key], false, key)
    // 方法Eの値どうしを比べる check は変わらない
    for (const key of ['total_probability_is_one', 'one_convex_piece_per_history', 'complement_symmetry', 'bc_bijective', 'markov_risk_matches_shorter_history', 'state_risk_equals_full_history', 'no_predictor_beats_full_history', 'full_history_risk_nonincreasing']) assert.equal(wrong.checks[key], true, key)
    const { exitCode } = M.runRequest(request(unk([1, 5], [2, 5], 5)), { closed: { a: q(1, 6), b: q(1, 3) } })
    assert.equal(exitCode, 1)
  })

  test('全域の族の閉じた式を、区間を狭めた族に渡した場合', () => {
    const wrong = M.unknownCase(internal(unk(ZERO, [1, 4], 4)), { closed: { a: q(0), b: q(1, 2) } })
    assert.deepEqual(falseChecks(wrong), ['state_count_matches', 'history_probability_matches', 'flip_formula_matches', 'pair_law_closed_form', 'face_risk_closed_form', 'selection_second_moment_matches'])
  })

  test('負の対照: 列の数の式に別の (a,b) を渡すと、invalid_count_matches_formula が false になる', () => {
    const c = internal(iid([1, 5], [2, 5], 6))
    assert.deepEqual(falseChecks(M.iidCase(c)), [])
    assert.deepEqual(falseChecks(M.iidCase(c, { closed: { a: q(0), b: q(1, 2) } })), ['invalid_count_matches_formula'])
  })
})

// ---------- 13. select-holdout ----------

describe('select-holdout', () => {
  const strata = M.holdoutStrata()
  const zero = '0'.repeat(64)
  const candidates = (stratum) => strata.find((s) => s[0] === stratum)[2]
  const interval = (c) => `${c.a.num}/${c.a.den},${c.b.num}/${c.b.den}`

  test('層ごとの件数（合わせて22）と、候補の数（合わせて19,488）', () => {
    assert.deepEqual(strata.map(([stratum, count, list]) => [stratum, count, list.length]), [
      ['unk-full', 2, 6], // 採用案の「設計の変更」: n は 35..40
      ['unk-wide', 3, 1200],
      ['unk-mid', 3, 2368],
      ['unk-narrow', 3, 3744],
      ['unk-edge0', 2, 928],
      ['unk-edgehalf', 2, 928],
      ['unk-sym', 2, 448],
      ['unk-small', 3, 6028],
      ['iid-unk', 1, 3836],
      ['iid-unk-full', 1, 2],
    ])
    assert.equal(strata.reduce((sum, [, count]) => sum + count, 0), 22)
    const labels = strata.flatMap(([, , list]) => list.map((c) => c.label))
    assert.equal(labels.length, 19488)
    assert.equal(new Set(labels).size, labels.length)
    assert.ok(strata.every(([, , list]) => list.every((c) => c.split === 'holdout')))
  })

  test('区間は548個で相異なる。層ごとの区間の数と、n の範囲', () => {
    const intervals = (stratum) => new Set(candidates(stratum).map(interval))
    const ns = (stratum) => [...new Set(candidates(stratum).map((c) => Number(c.n)))].sort((x, y) => x - y)
    assert.deepEqual(['unk-wide', 'unk-mid', 'unk-narrow', 'unk-edge0', 'unk-edgehalf', 'unk-sym'].map((s) => intervals(s).size), [100, 148, 156, 58, 58, 28])
    const six = ['unk-wide', 'unk-mid', 'unk-narrow', 'unk-edge0', 'unk-edgehalf', 'unk-sym'].flatMap((s) => [...intervals(s)])
    assert.equal(new Set(six).size, 548)
    assert.deepEqual([...intervals('unk-small')].sort(), [...six].sort())
    assert.deepEqual([...intervals('iid-unk')].sort(), [...six].sort())
    assert.deepEqual(ns('unk-full'), [35, 36, 37, 38, 39, 40])
    assert.deepEqual(ns('iid-unk-full'), [14, 15])
    const range = (stratum) => [ns(stratum)[0], ns(stratum).at(-1), ns(stratum).length]
    assert.deepEqual(['unk-wide', 'unk-mid', 'unk-narrow', 'unk-edge0', 'unk-edgehalf', 'unk-sym', 'unk-small', 'iid-unk'].map(range), [[13, 24, 12], [13, 28, 16], [13, 36, 24], [13, 28, 16], [13, 28, 16], [13, 28, 16], [2, 12, 11], [6, 12, 7]])
    assert.ok([...intervals('unk-full'), ...intervals('iid-unk-full')].every((x) => x === '0/1,1/2'))
  })

  test('層の分け方: 幅で三つ、端が0、端が1/2、1/4 について対称', () => {
    const value = (x) => q(x.num, x.den)
    for (const c of [...candidates('unk-wide'), ...candidates('unk-mid'), ...candidates('unk-narrow')]) {
      const D = BigInt(c.a.den)
      assert.ok([23n, 29n, 31n, 37n].includes(D) && c.b.den === c.a.den, c.label)
      const d = BigInt(c.b.num) - BigInt(c.a.num)
      const stratum = 4n * d >= D ? 'unk-wide' : 8n * d >= D ? 'unk-mid' : 'unk-narrow'
      assert.ok(BigInt(c.a.num) >= 1n && d >= 1n && 2n * BigInt(c.b.num) <= D - 1n, c.label)
      assert.ok(candidates(stratum).includes(c), c.label)
    }
    assert.ok(candidates('unk-edge0').every((c) => c.a.num === '0' && c.a.den === '1' && 2 * Number(c.b.num) < Number(c.b.den)))
    assert.ok(candidates('unk-edgehalf').every((c) => c.b.num === '1' && c.b.den === '2' && c.a.num !== '0'))
    assert.ok(candidates('unk-sym').every((c) => M.eq(M.add(value(c.a), value(c.b)), q(1, 2)) && 4 * Number(c.a.num) < Number(c.a.den)))
    assert.deepEqual(candidates('unk-sym').find((c) => c.label === 'unk:a=2/37:b=33/74:n=28'), { family: 'unknown_rotation', label: 'unk:a=2/37:b=33/74:n=28', split: 'holdout', a: fr(2, 37), b: fr(33, 74), n: '28' })
    assert.deepEqual(candidates('unk-full')[0], { family: 'unknown_rotation', label: 'unk:a=0:b=1/2:n=35', split: 'holdout', a: fr(0), b: fr(1, 2), n: '35' })
    assert.deepEqual(candidates('iid-unk-full')[1], { family: 'iid_control', label: 'iid-unk:a=0:b=1/2:n=15', split: 'holdout', a: fr(0), b: fr(1, 2), n: '15' })
    assert.ok(candidates('iid-unk').every((c) => c.family === 'iid_control' && c.label.startsWith('iid-unk:a=')))
    assert.ok(strata.slice(0, 8).every(([, , list]) => list.every((c) => c.family === 'unknown_rotation' && c.label.startsWith('unk:a='))))
  })

  test('候補は、登録した44件と、ラベルも区間も重ならない', () => {
    const labels = new Set(REGISTERED.map((c) => c.label))
    const reduced = (c) => interval({ a: M.fracJson(q(c.a.num, c.a.den)), b: M.fracJson(q(c.b.num, c.b.den)) })
    const used = new Set(REGISTERED.map(reduced))
    for (const [stratum, , list] of strata)
      for (const c of list) {
        assert.ok(!labels.has(c.label), c.label)
        if (!stratum.endsWith('-full')) assert.ok(!used.has(interval(c)), c.label)
      }
    // 全域の族の候補は、登録した n と重ならない
    const registeredFull = (family) => REGISTERED.filter((c) => c.family === family && reduced(c) === '0/1,1/2').map((c) => Number(c.n))
    assert.deepEqual(registeredFull('unknown_rotation'), [1, 2, 3, 4, 5, 6, 7, 8, 12, 16, 30, 34])
    assert.deepEqual(registeredFull('iid_control'), [8, 12, 13])
  })

  test('固定した種で二回実行してバイトが同じ。層の順に、ハッシュの小さい順でとる', () => {
    for (const seed of [zero, 'f'.repeat(64), '0123456789abcdef'.repeat(4)]) {
      const text = M.selectHoldout(seed)
      assert.equal(text, M.selectHoldout(seed))
      assert.ok(text.endsWith('}\n'))
      const doc = JSON.parse(text)
      assert.equal(text, `${M.canonical(doc)}\n`)
      assert.deepEqual(Object.keys(doc).sort(), ['cases', 'schemaVersion'])
      const expected = strata.flatMap(([, count, list]) =>
        list
          .map((c) => [M.sha256(`${seed}:${c.label}`), c.label])
          .sort((x, y) => (x[0] < y[0] ? -1 : x[0] > y[0] ? 1 : x[1] < y[1] ? -1 : 1))
          .slice(0, count)
          .map(([, label]) => label),
      )
      assert.deepEqual(doc.cases.map((c) => c.label), expected)
    }
    assert.notEqual(M.selectHoldout(zero), M.selectHoldout('f'.repeat(64)))
  })

  test('出力は、そのまま run の入力の検査を通る（選ばれた条件は計算しない）', () => {
    const cases = M.parseRequest(M.selectHoldout(zero))
    assert.equal(cases.length, 22)
    assert.ok(cases.every((c) => c.split === 'holdout'))
    assert.deepEqual(cases.map((c) => c.family), [...Array(20).fill('unknown_rotation'), 'iid_control', 'iid_control'])
    assert.deepEqual(Object.keys(JSON.parse(M.selectHoldout(zero)).cases[0]).sort(), ['a', 'b', 'family', 'label', 'n', 'split'])
  })

  test('でたらめな種での標準出力のダイジェスト（採用案の「設計の変更」）', () => {
    assert.equal(M.sha256(M.selectHoldout(zero)), 'b663b34ec845cc6872ad74b16897c675d16c9009d82389462a619728a5f028c9')
    assert.equal(M.sha256(M.selectHoldout('f'.repeat(64))), '59307599fb5d643f22c9250bfc06108b056a25da04bba64467b72c69646cfd31')
    const labels = JSON.parse(M.selectHoldout(zero)).cases.map((c) => c.label)
    assert.deepEqual([labels[0], labels[2], labels[21]], ['unk:a=0:b=1/2:n=36', 'unk:a=1/31:b=13/31:n=13', 'iid-unk:a=0:b=1/2:n=15'])
  })
})

// ---------- 14. コマンド ----------

describe('コマンド', () => {
  const dir = mkdtempSync(join(tmpdir(), 'unknown-rotation-nuts-theorem-')) // 一時ファイルは Project の外に置く
  after(() => rmSync(dir, { recursive: true }))
  const spawn = (args) => spawnSync(process.execPath, args, { encoding: 'utf8', maxBuffer: 256 * 1024 * 1024 })
  const cli = (...args) => spawn([SCRIPT, ...args])
  const file = (base, text) => {
    writeFileSync(join(dir, base), text)
    return join(dir, base)
  }

  test('run: 終了コード0。出力は関数と同じバイトで、二回実行しても同じ', () => {
    const text = request(unk(ZERO, HALF, 3), unk([1, 5], [2, 5], 3), iid(ZERO, HALF, 3))
    const first = cli('run', '--request', file('ok.json', text))
    assert.deepEqual([first.status, first.stderr], [0, ''])
    assert.equal(first.stdout, M.runRequest(text).output)
    assert.equal(M.sha256(first.stdout), 'a0827677456eff7d261c8b463a9ba0d9a0c071907f479dd90bafe6912462165b')
    assert.equal(cli('run', '--request', file('ok.json', text)).stdout, first.stdout)
  })

  test('run: 65536バイトを超える出力も、パイプで途中で切れない', () => {
    const result = cli('run', '--request', file('exploration.json', request(...EXPLORATION)))
    assert.equal(result.status, 0)
    assert.ok(result.stdout.length > 65536)
    assert.equal(result.stdout, explored.output)
  })

  test('不正な入力は終了コード2。標準出力は空で、標準エラーに一行', () => {
    const invalid = [
      ['run', '--request', file('broken.json', '{')],
      ['run', '--request', file('range.json', request(unk([1, 5], [3, 5], 4)))],
      ['run', '--request', file('mixed.json', request(unk(ZERO, HALF, 3), { ...unk(ZERO, HALF, 4), n: '0' }))],
      ['run', '--request', file('duplicate.json', request(unk(ZERO, HALF, 3), unk(ZERO, HALF, 3)))],
      ['run', '--request', join(dir, 'missing.json')],
      ['run', '--request'],
      ['run', '--request', file('empty.json', request()), 'extra'],
      ['run', '--input', file('empty2.json', request())],
      ['run'],
      ['write-artifact', '--request', file('empty3.json', request())],
      ['walk'],
      [],
      ['select-holdout'],
      ['select-holdout', '--seed'],
      ['select-holdout', '--seed', '0'.repeat(63)],
      ['select-holdout', '--seed', '0'.repeat(65)],
      ['select-holdout', '--seed', 'F'.repeat(64)],
      ['select-holdout', '--seed', 'g'.repeat(64)],
      ['select-holdout', '--seed', '0'.repeat(64), 'extra'],
    ]
    for (const args of invalid) {
      const result = cli(...args)
      assert.equal(result.status, 2, args.join(' '))
      assert.equal(result.stdout, '', args.join(' '))
      assert.match(result.stderr, /^[^\n]+\n$/, args.join(' '))
    }
  })

  test('空の cases は終了コード0', () => {
    const result = cli('run', '--request', file('none.json', request()))
    assert.deepEqual([result.status, result.stdout], [0, `{"results":[],"results_sha256":"${M.sha256('[]')}","schemaVersion":"1"}\n`])
  })

  test('select-holdout: 終了コード0で、関数と同じバイト', () => {
    const seed = 'f'.repeat(64)
    const result = cli('select-holdout', '--seed', seed)
    assert.deepEqual([result.status, result.stderr], [0, ''])
    assert.equal(result.stdout, M.selectHoldout(seed))
  })

  // 採用案の「test」: horizon を探す範囲を関数の引数にして、範囲を2にする（コマンドの引数は増やさない）
  test('終了コード1: 状態を分ける未来の長さが範囲の中に無いとき。出力は全部書く', () => {
    const text = request(unk(ZERO, HALF, 1), unk([1, 5], [2, 5], 3))
    const { output, exitCode } = M.runRequest(text, { horizonLimit: 2 })
    assert.equal(exitCode, 1)
    assert.ok(output.endsWith('}\n'))
    const doc = JSON.parse(output)
    assert.equal(doc.results.length, 2)
    assert.equal(doc.results_sha256, M.sha256(M.canonical(doc.results)))
    assert.deepEqual([doc.results[0].minimality.horizon, falseChecks(doc.results[0])], ['not_found', ['future_laws_separate_states']])
    assert.deepEqual([doc.results[1].minimality.horizon, falseChecks(doc.results[1])], ['1', []])
    // ほかの値は、範囲を変えても同じ
    assert.deepEqual({ ...doc.results[0], minimality: full(1).minimality, checks: full(1).checks }, full(1))
    // 範囲が3なら見つかる
    assert.equal(M.runRequest(text, { horizonLimit: 3 }).exitCode, 0)
    // コマンドとして実行しても、終了コード1で、同じバイトが全部書かれる
    const script = `import { main } from ${JSON.stringify(pathToFileURL(SCRIPT).href)}; main(['run', '--request', ${JSON.stringify(file('limit.json', text))}], { horizonLimit: 2 })`
    const result = spawn(['--input-type=module', '-e', script])
    assert.deepEqual([result.status, result.stderr], [1, ''])
    assert.equal(result.stdout, output)
  })

  test('終了コード1でも、65536バイトを超える出力が切れない', () => {
    const text = request(...EXPLORATION)
    const script = `import { main } from ${JSON.stringify(pathToFileURL(SCRIPT).href)}; main(['run', '--request', ${JSON.stringify(file('limit-large.json', text))}], { horizonLimit: 2 })`
    const result = spawn(['--input-type=module', '-e', script])
    assert.equal(result.status, 1)
    assert.ok(result.stdout.length > 65536 && result.stdout.endsWith('}\n'))
    assert.equal(result.stdout, M.runRequest(text, { horizonLimit: 2 }).output)
  })
})

// ---------- 15. 進め方の照合 ----------

describe('進め方の照合', () => {
  const FAMILIES = [
    [ZERO, HALF],
    [[1, 5], [2, 5]],
    [[1, 10], [1, 8]],
    [ZERO, [1, 4]],
    [[1, 4], HALF],
    [[1, 5], [3, 10]],
    [[1, 6], [1, 3]],
    [[1, 6], [1, 4]],
    [[1, 3], HALF],
    [[1, 43], [2, 43]],
  ]

  test('支えの切れ目: 区切りの間の中点で調べた値と、二点ごとの傾きの式（S1、S2）が、n≤8 の全ての二値列で一致する', () => {
    let valid = 0n
    let expected = 0n
    for (const [a, b] of FAMILIES)
      for (let n = 1; n <= 8; n++) {
        expected += M.stateCountFormula(q(...a), q(...b), n)
        for (const history of words(n)) {
          const C = M.features(history, q(...a), q(...b)).C
          const byFormula = cutFeatureByFormula(history, a, b)
          const mine = C.valid ? { valid: true, lo: M.fracJson(C.lo), hi: M.fracJson(C.hi), floor: C.floor, ceiling: C.ceiling } : { valid: false }
          assert.deepEqual(mine, byFormula, `(${name(a)},${name(b)}) ${history}`)
          if (C.valid) valid++
          // U15 の式の値（invalid の行に書く値）も同じ式
          const range = M.slopeRangeFormula(M.flipCounts(history), q(...a), q(...b))
          assert.equal(M.cmp(range.lo, range.hi) < 0, C.valid)
          if (C.valid) assert.deepEqual([range.lo, range.hi], [C.lo, C.hi])
        }
      }
    assert.deepEqual([valid, valid > 1000n], [expected, true]) // valid な列の数は、列の数の式の値
  })

  test('列の数: 証明の形（区切りの間の数）と、M2 の式（φ_{a,b}(q) を数える形）と、valid な二値列の数', () => {
    for (const [a, b] of FAMILIES)
      for (let n = 1; n <= 16; n++) {
        const formula = M.stateCountFormula(q(...a), q(...b), n)
        assert.equal(formula, stateCountByTotient(a, b, n), `(${name(a)},${name(b)}) n=${n}`)
        if (n <= 9) assert.equal(formula, BigInt(words(n).filter((history) => M.features(history, q(...a), q(...b)).C.valid).length))
      }
    // 全域の族: 2(1+Σ(n−i)φ(i))
    assert.deepEqual([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 16].map((n) => M.stateCountFormula(q(0), q(1, 2), n)), [2n, 4n, 8n, 16n, 28n, 48n, 72n, 108n, 152n, 208n, 356n, 836n])
    assert.deepEqual([1, 2, 3, 4, 5, 6, 10].map((n) => M.stateCountFormula(q(1, 5), q(2, 5), n)), [2n, 4n, 8n, 14n, 22n, 32n, 100n])
    // 端の分数は数えない: (1/4,1/2) の n=3 では、(1/2,1) の内側に分母2以下の分数は無い
    assert.equal(M.stateCountFormula(q(1, 4), q(1, 2), 3), 6n)
  })

  test('κ_ℓ: 整数の点で区切った台形の和と、三角波の原始関数の式', () => {
    for (const [a, b] of FAMILIES) for (let lag = 1; lag <= 24; lag++) assert.deepEqual(M.fracJson(M.lagClosedForm(q(...a), q(...b), lag)), J(lagByAntiderivative(a, b, lag)), `(${name(a)},${name(b)}) ℓ=${lag}`)
    assert.deepEqual([1, 2, 3].map((lag) => M.fracJson(M.lagClosedForm(q(1, 5), q(2, 5), lag))), [fr(3, 5), fr(3, 4), fr(1, 3)])
    // κ_1=a+b
    for (const [a, b] of FAMILIES) assert.deepEqual(M.lagClosedForm(q(...a), q(...b), 1), M.add(q(...a), q(...b)))
  })

  test('分点: 分母ごとに作って並べた分数と、Farey 列の隣の項の漸化式', () => {
    const farey = (order) => {
      const out = [[0n, 1n]]
      let [p, d, r, s] = [0n, 1n, 1n, BigInt(order)]
      while (r <= s) {
        const k = (BigInt(order) + d) / s
        ;[p, d, r, s] = [r, s, k * r - p, k * s - d]
        out.push([p, d])
      }
      return out
    }
    assert.deepEqual(farey(5).map(([p, d]) => `${p}/${d}`), ['0/1', '1/5', '1/4', '1/3', '2/5', '1/2', '3/5', '2/3', '3/4', '4/5', '1/1'])
    for (const [a, b] of FAMILIES)
      for (const n of [1, 2, 3, 7, 12, 20]) {
        const [lo, hi] = [times([2n, 1n], big(a)), times([2n, 1n], big(b))]
        const inside = farey(n).filter((x) => !less(x, lo) && !less(hi, x))
        const expected = [...(inside.some((x) => same(x, lo)) ? [] : [lo]), ...inside, ...(inside.some((x) => same(x, hi)) ? [] : [hi])]
        assert.deepEqual(M.divisionPoints(q(...a), q(...b), n).map(M.fracJson), expected.map(J), `(${name(a)},${name(b)}) n=${n}`)
      }
  })

  test('方法E: どの列も、面積が正の部分はちょうど一つ。途中の長さの部分は pieces に数えない', () => {
    const E = M.enumerate(q(0), q(1, 2))
    for (let k = 0; k < 6; k++) E.extend()
    assert.deepEqual(E.levels.map((level) => level.size), [1, 2, 4, 8, 16, 28, 48])
    for (const level of E.levels) {
      assert.ok([...level.values()].every((x) => x.pieces === 1))
      assert.deepEqual([...level.values()].reduce((sum, x) => M.add(sum, x.prob), q(0)), q(1))
    }
    assert.deepEqual([full(3).enumeration.pieces, full(3).enumeration.histories], ['8', '8']) // 途中の長さの分を足すと 14 になる
    // 長さ k の列の確率は、続き方の確率の和
    for (let k = 0; k < 6; k++)
      for (const [history, { prob }] of E.levels[k]) {
        const next = ['0', '1'].map((x) => E.levels[k + 1].get(history + x)?.prob ?? q(0))
        assert.deepEqual(M.add(next[0], next[1]), prob, history)
      }
  })
})

// ---------- 16. 未来の長さ ----------

describe('未来の長さ', () => {
  const levelsOf = (a, b, length) => {
    const E = M.enumerate(q(...a), q(...b))
    while (E.levels.length <= length) E.extend()
    return E.levels
  }

  test('全域の族の n=3: 分布の種類は h=1,2,3 の順に 2、6、8', () => {
    const levels = levelsOf(ZERO, HALF, 6)
    assert.deepEqual([1, 2, 3].map((h) => M.distinctFutureLaws(levels, 3, h)), [2, 6, 8])
    assert.equal(full(3).minimality.horizon, '3')
    // h=2 では、001 と 100、011 と 110 が同じ分布
    const lawOf = (state) => JSON.stringify([...levels[5]].filter(([history]) => history.startsWith(state)).map(([history, { prob }]) => [history.slice(3), M.fracJson(M.div(prob, levels[3].get(state).prob))]).sort())
    assert.equal(lawOf('001'), lawOf('100'))
    assert.equal(lawOf('011'), lawOf('110'))
    assert.notEqual(lawOf('000'), lawOf('111'))
  })

  test('horizon の読み: コインの条件付き分布を、全ての状態の組で比べる', () => {
    // 全域の族の n=1: 二つの状態は、h=1,2 では分布が同じ（二枚ずつ独立、三枚も独立）。h=3 で分かれる
    const levels = levelsOf(ZERO, HALF, 4)
    assert.deepEqual([1, 2, 3].map((h) => M.distinctFutureLaws(levels, 1, h)), [1, 1, 2])
    assert.equal(full(1).minimality.horizon, '3')
    assert.equal(one(unk([1, 5], [2, 5], 3)).minimality.horizon, '1')
    assert.equal(byLabel['unk:a=1/10:b=1/8:n=10'].minimality.horizon, '7')
  })

  test('状態の確率で割らずに比べると、別の値になる（(1/10,1/8)、n=10 で 4）', () => {
    const n = 10
    const levels = levelsOf([1, 10], [1, 8], n + 7)
    const unnormalized = (h) => {
      const laws = new Map()
      for (const [history, { prob }] of levels[n + h]) laws.set(history.slice(0, n), [...(laws.get(history.slice(0, n)) ?? []), `${history.slice(n)}:${prob.n}/${prob.d}`])
      return new Set([...laws.values()].map((x) => x.sort().join(','))).size
    }
    const states = levels[n].size
    assert.equal(states, 22)
    assert.equal([1, 2, 3, 4, 5, 6, 7].find((h) => unnormalized(h) === states), 4)
    assert.equal([1, 2, 3, 4, 5, 6, 7].find((h) => M.distinctFutureLaws(levels, n, h) === states), 7)
  })

  test('h で全部が違えば、h+1 でも全部が違う（探し方に依らない）', () => {
    for (const [a, b, n] of [[ZERO, HALF, 4], [[1, 5], [2, 5], 5], [[1, 10], [1, 8], 6]]) {
      const levels = levelsOf(a, b, n + 12)
      const counts = Array.from({ length: 12 }, (_, i) => M.distinctFutureLaws(levels, n, i + 1))
      counts.forEach((count, i) => i > 0 && assert.ok(count >= counts[i - 1]))
      assert.equal(counts.at(-1), levels[n].size)
    }
  })
})
