// 偏差帯形ナッツ定理の実装Bの test（node:test）。
// 実装Aの成果物には依らない。検査の相手は、閉じた式、この test の中に書いた定義からの全列挙、
// Design Contract の式、採用案の照合点である。
// 実行: node --test tests/band_nuts_theorem_node.test.mjs

import assert from 'node:assert/strict'
import { spawnSync } from 'node:child_process'
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { dirname, join } from 'node:path'
import { after, describe, test } from 'node:test'
import { fileURLToPath } from 'node:url'

import * as M from '../experiments/band_nuts_theorem.mjs'

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..')
const SCRIPT = join(ROOT, 'experiments', 'band_nuts_theorem.mjs')
const TASK = join(ROOT, 'tasks', 'band-nuts-theorem-20261125')
const NA = 'not_applicable'

// ---------- 入力を作る道具 ----------

const fr = (num, den = 1) => ({ num: String(num), den: String(den) })
const alg = (d, a, b) => ({ d: String(d), a: fr(...a), b: fr(...b) })
const rat = (p, q) => alg(1, [p, q], [0, 1])
const GOLD = alg(5, [3, 2], [-1, 2]) // (3−√5)/2
const SILVER = alg(2, [-1, 1], [1, 1]) // √2−1
const rot = (label, alpha, n) => ({ family: 'rotation', label, split: 'exploration', alpha, n: String(n) })
const band = (K, T, n, method) => ({ family: 'band', label: `band:K=${K}:T=${T}:n=${n}:${method}`, split: 'exploration', K: String(K), T: String(T), n: String(n), method })
const iid = (label, n, alpha) => ({ family: 'iid_control', label, split: 'exploration', features: alpha ? 'rotation' : 'band', ...(alpha ? { alpha } : {}), n: String(n) })
const request = (...cases) => JSON.stringify({ schemaVersion: '1', cases })
const run = (...cases) => {
  const { output, exitCode } = M.runRequest(request(...cases))
  return { ...JSON.parse(output), output, exitCode }
}
const one = (c) => run(c).results[0]
const passes = (r) => Object.values(r.checks).every((v) => v === true || v === NA)
const internalAlpha = (alpha) => M.parseRequest(request(rot('x', alpha, 1)))[0].alpha
const reduced = (num, den) => {
  const g = M.gcd(BigInt(num), BigInt(den))
  return { den: String(BigInt(den) / g), num: String(BigInt(num) / g) }
}
const q = (num, den = 1) => ({ a: reduced(num, den), b: reduced(0, 1) }) // 回転の一件の中の有理数

// 登録した探索の18件（Design Contract 11.2節）
const EXPLORATION = [
  rot('rot-alg:d=5:a=3/2:b=-1/2:n=13', GOLD, 13),
  rot('rot-alg:d=5:a=3/2:b=-1/2:n=34', GOLD, 34),
  rot('rot-alg:d=2:a=-1:b=1:n=34', SILVER, 34),
  rot('rot-irr:d=2:c=4:n=34', alg(2, [-1, 4], [1, 4]), 34),
  ...[1, 2, 3, 4, 5, 6, 7, 8].map((k) => rot(`rot-cyc:k=${k}`, rat(1, 4 * k), 4 * k)),
  band(3, 16, 8, 'omega'),
  band(4, 20, 10, 'prefix'),
  band(6, 24, 12, 'prefix'),
  band(12, 30, 12, 'prefix'),
  iid('iid-rot-alg:d=5:a=3/2:b=-1/2:n=8', 8, GOLD),
  iid('iid-band:n=8', 8),
]
const explored = run(...EXPLORATION)
const byLabel = Object.fromEntries(explored.results.map((r) => [r.label, r]))

// ---------- 数 ----------

describe('数', () => {
  const F2 = M.field(2n)
  const F5 = M.field(5n)
  const Q1 = M.field(1n)

  test('床に直す割り算と、整数の平方根', () => {
    assert.equal(M.floorDiv(-7n, 2n), -4n)
    assert.equal(M.floorDiv(7n, 2n), 3n)
    assert.equal(M.floorDiv(-8n, 2n), -4n)
    assert.equal(M.floorDiv(0n, 5n), 0n)
    for (const [n, root] of [[0n, 0n], [1n, 1n], [3n, 1n], [4n, 2n], [15n, 3n], [16n, 4n], [10n ** 60n, 10n ** 30n], [10n ** 60n - 1n, 10n ** 30n - 1n]]) assert.equal(M.isqrt(n), root)
    const big = 10n ** 40n + 7n
    assert.equal(M.isqrt(big * big + 1n), big)
    assert.equal(M.isqrt(big * big - 1n), big - 1n)
  })

  test('符号（負の係数と、近い値）', () => {
    assert.equal(F2.sign(F2.mk(1393n, -985n, 1n)), -1) // 1393 − 985√2 < 0
    assert.equal(F2.sign(F2.mk(3363n, -2378n, 1n)), 1) // 3363 − 2378√2 > 0
    assert.equal(F2.sign(F2.mk(-3363n, 2378n, 1n)), -1)
    assert.equal(F2.sign(F2.mk(0n, -1n, 3n)), -1)
    assert.equal(F2.sign(F2.mk(-2n, 0n, 3n)), -1)
    assert.equal(F2.sign(F2.mk(-1n, -1n, 1n)), -1)
    assert.equal(F2.sign(F2.zero), 0)
    const large = 10n ** 35n
    assert.equal(F2.sign(F2.mk(-large, large, 1n)), 1) // 10^35(√2 − 1) > 0
  })

  test('比較は差の符号で決まる', () => {
    assert.equal(F2.cmp(F2.mk(0n, 1n, 1n), F2.rat(3, 2)), -1) // √2 < 3/2
    assert.equal(F2.cmp(F2.mk(0n, 1n, 1n), F2.rat(7, 5)), 1) // √2 > 7/5
    assert.equal(F5.cmp(F5.mk(3n, -1n, 2n), F5.mk(-6n, 2n, -4n)), 0)
    assert.equal(Q1.cmp(Q1.rat(-1, 3), Q1.rat(-1, 2)), 1)
  })

  test('床関数', () => {
    assert.equal(F5.floor(F5.mk(3n, -1n, 2n)), 0n) // ⌊3/2 − √5/2⌋
    assert.equal(F2.floor(F2.mk(0n, -1n, 1n)), -2n) // ⌊−√2⌋
    assert.equal(F5.floor(F5.mk(1n, -1n, 2n)), -1n) // ⌊(1−√5)/2⌋
    assert.equal(F2.floor(F2.mk(-(10n ** 40n), 10n ** 40n, 7n)), 591733660532992926859555320299568683670n) // ⌊10^40(√2−1)/7⌋
    assert.equal(Q1.floor(Q1.rat(-7, 2)), -4n)
    assert.equal(Q1.floor(Q1.rat(7, 2)), 3n)
    assert.equal(Q1.floor(Q1.int(-3)), -3n)
    assert.deepEqual(Q1.frac(Q1.rat(-1, 3)), Q1.rat(2, 3))
  })

  test('逆数と、既約で分母が正の形', () => {
    assert.deepEqual(F5.inv(F5.mk(3n, -1n, 2n)), F5.mk(3n, 1n, 2n)) // (3/2 − √5/2)^{-1} = 3/2 + √5/2
    assert.deepEqual(F2.mul(F2.mk(-1n, 1n, 1n), F2.mk(1n, 1n, 1n)), F2.one) // (√2−1)(√2+1) = 1
    assert.deepEqual(F2.mk(2n, 4n, -6n), { p: -1n, q: -2n, c: 3n })
    assert.deepEqual(F2.json(F2.mk(2n, 4n, -6n)), { a: { den: '3', num: '-1' }, b: { den: '3', num: '-2' } })
    assert.deepEqual(Q1.json(Q1.zero), { a: { den: '1', num: '0' }, b: { den: '1', num: '0' } })
    const huge = 10n ** 31n + 1n
    assert.deepEqual(Q1.add(Q1.rat(1, huge), Q1.rat(-1, huge)), Q1.zero)
    assert.deepEqual(Q1.mul(Q1.rat(huge, 3), Q1.rat(3, huge)), Q1.one)
  })
})

// ---------- 正規のJSON ----------

describe('正規のJSON', () => {
  test('キーは大文字、_、小文字の順。空白なし。/ は逃がさない', () => {
    assert.equal(M.canonical({ b: '1', B: '2', _x: '3', a: [], K: true }), '{"B":"2","K":true,"_x":"3","a":[],"b":"1"}')
    assert.equal(M.canonical({ key: '', list: ['a=3/2', false, { z: 'q"\\' }] }), '{"key":"","list":["a=3/2",false,{"z":"q\\"\\\\"}]}')
  })

  test('ダイジェストと末尾の改行', () => {
    assert.equal(M.sha256(''), 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855')
    assert.ok(explored.output.endsWith('}\n') && !explored.output.endsWith('\n\n'))
    assert.equal(explored.output, `${M.canonical({ results: explored.results, results_sha256: explored.results_sha256, schemaVersion: '1' })}\n`)
    assert.equal(explored.results_sha256, M.sha256(M.canonical(explored.results)))
    assert.equal(explored.schemaVersion, '1')
    const state = byLabel['rot-cyc:k=2'].state
    assert.equal(state.table_sha256, M.sha256(M.canonical(state.table)))
  })

  test('空の key を持つ行と、数値型を使わないこと', () => {
    assert.equal(byLabel['rot-cyc:k=2'].predictors.none.table[0].key, '')
    assert.ok(!/[:,[]-?[0-9]/.test(explored.output), 'JSONの数値型が出力にある')
    assert.ok(!explored.output.includes('null'))
  })
})

// ---------- 計算例（採用案の照合点） ----------

describe('計算例', () => {
  // 提案Aの4.1節と4.2節。採用案が、バイトで再現すると定めた二件
  const points = [
    [rot('rot-cyc:k=1', rat(1, 4), 4), 'fad71c15cfae70540fcd477209642c5ebfef6237e75bb86954ec81d1adb41bd0', '{"alpha":{"a":{"den":"4"'],
    [band(2, 4, 2, 'omega'), '5c2d6e34bfa96e14a63d989a2360aeba3f1713971704af035bcfb6198484d4d1', '{"K":"2","T":"4"'],
  ]
  const proposal = readFileSync(join(TASK, 'proposals', 'proposal-a.md'), 'utf8').split('\n')
  for (const [c, digest, head] of points) {
    test(`${c.label} をバイトで再現する`, () => {
      const bytes = M.canonical(one(c))
      assert.equal(M.sha256(bytes), digest)
      const written = proposal.find((line) => line.startsWith(head))
      assert.equal(M.sha256(written), digest, '提案Aの本文のJSONが、採用案のSHA-256と合わない')
      assert.equal(bytes, written)
    })
  }

  test('手計算の表の値（rot-cyc:k=1）', () => {
    const r = one(rot('rot-cyc:k=1', rat(1, 4), 4))
    assert.deepEqual(r.state.table.map((x) => [x.history, x.B, x.H, x.u.a.num + '/' + x.u.a.den, x.v.a.num + '/' + x.v.a.den, x.p.a.num]), [
      ['1100', '0', '0', '1/2', '0/1', '1'],
      ['0110', '0', '2', '0/1', '1/2', '0'],
      ['0011', '1', '0', '1/2', '0/1', '0'],
      ['1001', '1', '2', '0/1', '1/2', '1'],
    ])
    assert.deepEqual(r.selection[3], { s: '4', cycle_length: '1', cycle_ones: ['0', '1'], good_denominators: [] })
    assert.equal(r.minimality.horizon, '2')
  })

  test('手計算の表の値（band:K=2:T=4:n=2）', () => {
    const r = one(band(2, 4, 2, 'omega'))
    assert.deepEqual(r.state.table, [
      { histories: '1', p: fr(3, 4), u: '0', v: '1', w: fr(1, 3) },
      { histories: '1', p: fr(1, 1), u: '0', v: '2', w: fr(1, 6) },
      { histories: '1', p: fr(1, 4), u: '1', v: '0', w: fr(1, 3) },
      { histories: '1', p: fr(0, 1), u: '2', v: '0', w: fr(1, 6) },
    ])
    assert.deepEqual([r.predictors.face.brier, r.predictors.count.brier, r.predictors.uv.brier, r.predictors.full_history.brier], [fr(5, 36), fr(1, 6), fr(1, 8), fr(1, 8)])
    assert.equal(r.enumeration.omega_size, '12')
  })

  // 提案Bの4.3節が挙げた、無理数の条件と負の対照の形の照合点
  test('無理数の一件と、負の対照の一件のダイジェスト', () => {
    assert.equal(M.sha256(M.canonical(byLabel['rot-alg:d=5:a=3/2:b=-1/2:n=13'])), 'eb5032ea789ef0f55e78d4752a34fa8d350fea8904b38bb04f3b63fe391a30c5')
    assert.equal(M.sha256(M.canonical(byLabel['iid-rot-alg:d=5:a=3/2:b=-1/2:n=8'])), 'be10483e53f7e14c00923f66c1fbdcbb39e5a1e7cc1cdc65c1ca909e88fab2de')
  })
})

// ---------- 正常系 ----------

describe('正常系', () => {
  test('登録した探索の18件で、check が全て true か not_applicable', () => {
    assert.equal(explored.results.length, 18)
    assert.equal(explored.exitCode, 0)
    for (const r of explored.results) assert.ok(passes(r), `${r.label}: ${JSON.stringify(r.checks)}`)
  })

  test('check のキーは、回転24個、帯13個、負の対照3個', () => {
    for (const r of explored.results) assert.equal(Object.keys(r.checks).length, { rotation: 24, band: 13, iid_control: 3 }[r.family], r.label)
  })

  test('証明済みの値: k=1..8 の周期ネックレス形の式', () => {
    for (let k = 1; k <= 8; k++) {
      const r = byLabel[`rot-cyc:k=${k}`]
      assert.equal(r.state.count, String(4 * k))
      assert.equal(r.enumeration.histories, String(4 * k))
      assert.deepEqual(r.predictors.face.brier, q(2 * k - 1, 4 * k * k)) // R(face) = (2k−1)/(4k²)
      assert.deepEqual(r.predictors.face.table.map((x) => [x.key, x.p, x.w]), [
        ['B=0', q(1, 2 * k), q(1, 2)],
        ['B=1', q(2 * k - 1, 2 * k), q(1, 2)],
      ])
      for (const name of ['run', 'BC', 'BVC', 'full_history']) assert.deepEqual(r.predictors[name].brier, q(0), name)
      assert.deepEqual(r.predictors.BV.brier, r.predictors.face.brier) // V は現在の面の後で何も足さない
      assert.equal(r.checks.cyclic_reproduction, true)
      assert.equal(r.checks.cyclic_fingerprint_correspondence, true)
      assert.equal(r.checks.cyclic_synergy_reproduction, k >= 2 ? true : NA)
      assert.equal(r.comparisons.find((x) => x.baseline === 'run').strict, false) // 連の長さの基準とは同点
    }
  })

  test('無理数の回転数: 状態 2n、良い分母、基準との比較', () => {
    const r = byLabel['rot-alg:d=5:a=3/2:b=-1/2:n=13']
    assert.equal(r.state.count, '26')
    assert.equal(r.minimality.horizon, '16')
    assert.deepEqual(r.derived, { beta: { a: fr(3), b: fr(-1) }, irrational: true, m: '1', q_beta: 'infinite', theta: { a: fr(-1, 4), b: fr(1, 4) } })
    assert.deepEqual(r.selection[0].good_denominators.map((g) => [g.q, g.max_abs_2S_minus_q]), [['1', '1'], ['2', '2'], ['3', '1'], ['5', '1'], ['8', '2'], ['13', '1'], ['21', '1'], ['34', '2'], ['55', '1']])
    assert.deepEqual(r.comparisons.map((x) => x.baseline), ['none', 'face', 'count', 'count_face', 'run', 'markov_1', 'markov_2', 'markov_3', 'markov_5', 'markov_8', 'BV'])
    assert.ok(r.comparisons.every((x) => x.strict))
    for (const name of ['BC', 'BVC']) assert.deepEqual(r.predictors[name], r.predictors.full_history)
    assert.equal(r.selection[0].cycle_length, NA)
  })

  test('帯つき族: (3,16,8) の組の数、列の数、状態ごとの列の数', () => {
    const r = byLabel['band:K=3:T=16:n=8:omega']
    assert.deepEqual(r.enumeration, { histories: '130', omega_size: '8362' })
    assert.deepEqual([r.state.count, r.state.max_count], ['9', '9'])
    assert.deepEqual(r.state.table.map((x) => x.histories), ['1', '15', '18', '1', '14', '24', '15', '24', '18'])
    assert.deepEqual(r.predictors.uv.brier, r.predictors.full_history.brier)
    assert.equal(r.comparisons.find((x) => x.baseline === 'count').strict, true)
    assert.deepEqual(r.comparisons.map((x) => x.baseline), ['none', 'face', 'count', 'count_face', 'run', 'markov_1', 'markov_2', 'markov_3', 'markov_5', 'markov_8'])
  })
})

// ---------- 境界 ----------

describe('境界', () => {
  const gap = (r, baseline) => r.comparisons.find((x) => x.baseline === baseline)

  test('n=1: 状態は二つ。列の全体は現在の面と同じで、狭義の改善は無い', () => {
    for (const alpha of [GOLD, rat(3, 10)]) {
      const r = one(rot('n1', alpha, 1))
      assert.ok(passes(r), JSON.stringify(r.checks))
      assert.deepEqual([r.state.count, r.state.expected_count, r.minimality.horizon], ['2', '2', '2'])
      assert.equal(gap(r, 'face').strict, false)
      assert.deepEqual(r.predictors.full_history.brier, r.closed_forms.face)
      assert.deepEqual(Object.keys(r.closed_forms).sort(), ['face', 'full_history', 'markov_1', 'run'])
      assert.equal(r.closed_forms.run, NA)
      assert.equal(r.checks.run_risk_closed_form, NA)
      assert.equal(r.checks.full_history_risk_nonincreasing, true)
    }
  })

  test('n=2: 現在の面の基準を狭義に上回る（R5 の5）', () => {
    for (const alpha of [GOLD, SILVER, rat(3, 10), rat(1, 4)]) {
      const r = one(rot('n2', alpha, 2))
      assert.ok(passes(r), JSON.stringify(r.checks))
      assert.equal(gap(r, 'face').strict, true)
      assert.equal(r.state.count, '4')
    }
  })

  test('β=1/2（α=1/4）: 状態は 2·min(n,2)', () => {
    for (let n = 1; n <= 6; n++) {
      const r = one(rot('quarter', rat(1, 4), n))
      assert.ok(passes(r), `n=${n} ${JSON.stringify(r.checks)}`)
      assert.equal(r.state.count, String(2 * Math.min(n, 2)))
      assert.deepEqual(r.derived, { beta: q(1, 2), irrational: false, m: '2', q_beta: '2', theta: q(0) })
    }
  })

  test('閾値が重なる有理数: n が q_β を超えると、状態は 2q_β のままで、列の全体のriskは0', () => {
    const r = one(rot('overlap', rat(3, 10), 7)) // β=3/5、q_β=5
    assert.ok(passes(r), JSON.stringify(r.checks))
    assert.deepEqual([r.derived.q_beta, r.state.count, r.state.expected_count], ['5', '10', '10'])
    assert.deepEqual(r.predictors.full_history.brier, q(0))
    assert.deepEqual(r.closed_forms.full_history, q(0))
  })

  test('n<m+2 では、連の長さの閉じた式を適用しない', () => {
    const short = one(rot('short', rat(1, 20), 5)) // β=1/10、m=10
    assert.ok(passes(short))
    assert.equal(short.closed_forms.run, NA)
    assert.equal(short.checks.run_risk_closed_form, NA)
    assert.equal(one(rot('before', rat(1, 20), 11)).closed_forms.run, NA) // n=m+1
    const edge = one(rot('edge', rat(1, 20), 12)) // n=m+2
    assert.ok(passes(edge))
    assert.deepEqual(edge.closed_forms.run, q(0)) // θ=0
    assert.equal(edge.checks.run_risk_closed_form, true)
    assert.equal(one(rot('gold2', GOLD, 2)).closed_forms.run, NA) // m=1、n=2<3
    assert.notEqual(one(rot('gold3', GOLD, 3)).closed_forms.run, NA)
  })

  test('連の長さの基準に狭義に勝つのは、θ≠0 かつ n≥2m+1 のときに限る（R5 の6）', () => {
    const slow = alg(2, [-1, 4], [1, 4]) // (√2−1)/4。m=4、θ≠0
    assert.equal(one(rot('slow8', slow, 8)).derived.m, '4')
    assert.equal(gap(one(rot('slow8', slow, 8)), 'run').strict, false)
    assert.equal(gap(one(rot('slow9', slow, 9)), 'run').strict, true)
    assert.equal(gap(one(rot('silver2', SILVER, 2)), 'run').strict, false) // m=1
    assert.equal(gap(one(rot('silver3', SILVER, 3)), 'run').strict, true)
    assert.equal(gap(one(rot('tenth', rat(1, 20), 40)), 'run').strict, false) // θ=0
  })

  test('無理数で n>160: 状態を分ける未来の長さは計算しない。状態の表は出力に入れない', () => {
    const r = one(rot('long', GOLD, 161))
    assert.ok(passes(r), JSON.stringify(r.checks))
    assert.equal(r.minimality.horizon, 'not_computed')
    assert.equal(r.checks.future_partition_separates_states, NA)
    assert.equal(r.checks.future_laws_brute_force_agrees, NA)
    assert.deepEqual([r.state.count, r.state.table_inline, r.state.table.length], ['322', false, 0])
    assert.match(r.state.table_sha256, /^[0-9a-f]{64}$/)
    const at160 = one(rot('n160', GOLD, 160)) // 境目の n=160 は計算する
    assert.match(at160.minimality.horizon, /^[0-9]+$/)
    assert.equal(at160.checks.future_partition_separates_states, true)
  })

  test('未来の分布の全列挙を適用するのは n≤21', () => {
    assert.equal(one(rot('n21', rat(3, 10), 21)).checks.future_laws_brute_force_agrees, true)
    assert.equal(one(rot('n22', rat(3, 10), 22)).checks.future_laws_brute_force_agrees, NA)
  })

  test('状態の表を出力に入れるのは n≤34', () => {
    assert.equal(one(rot('n34', SILVER, 34)).state.table.length, 68)
    const r = one(rot('n35', SILVER, 35))
    assert.deepEqual([r.state.table_inline, r.state.table.length, r.state.count], [false, 0, '70'])
  })

  test('周期ネックレスの check は、ラベルではなく値で適用する', () => {
    const named = one(rot('rot-rat:p=1:q=8:n=8', alg(1, [2, 16], [0, 5]), 8)) // 既約でない分数は既約に直す
    assert.deepEqual(named.alpha, { a: fr(1, 8), b: fr(0, 1), d: '1' })
    assert.deepEqual([named.checks.cyclic_reproduction, named.checks.cyclic_fingerprint_correspondence, named.checks.cyclic_synergy_reproduction], [true, true, true])
    assert.deepEqual({ ...named, label: 'rot-cyc:k=2' }, byLabel['rot-cyc:k=2'])
    const other = one(rot('rot-cyc:k=2', rat(1, 8), 9)) // n が 4k でなければ適用しない
    assert.deepEqual([other.checks.cyclic_reproduction, other.checks.cyclic_fingerprint_correspondence, other.checks.cyclic_synergy_reproduction], [NA, NA, NA])
  })

  test('有理数の選択収束: 一巡が偶数ならちょうど半分、奇数なら二つの値', () => {
    const r = one(rot('sel', rat(5, 12), 5))
    assert.deepEqual(r.selection.map((x) => [x.s, x.cycle_length, x.cycle_ones]), [['1', '12', ['6']], ['2', '6', ['3']], ['3', '4', ['2']], ['4', '3', ['1', '2']]])
    assert.equal(r.checks.selection_cycle_balance, true)
    assert.equal(r.checks.selection_certificate, NA)
  })

  test('帯: K=1 では、n が偶数のときだけ個数の基準を狭義に上回る', () => {
    const odd = one(band(1, 6, 3, 'omega'))
    const even = one(band(1, 6, 4, 'omega'))
    assert.ok(passes(odd) && passes(even))
    assert.deepEqual([gap(odd, 'count').strict, gap(even, 'count').strict], [false, true])
    assert.deepEqual(gap(odd, 'count').gap, fr(0, 1))
    assert.deepEqual([odd.enumeration.omega_size, odd.enumeration.histories], ['2', '2'])
  })

  test('帯: n=1 では個数の基準と等しく、K≥2 かつ n≥2 では狭義に上回る（U3）', () => {
    for (const K of [1, 2, 3]) assert.equal(gap(one(band(K, 5, 1, 'omega')), 'count').strict, false)
    for (const [K, n] of [[2, 2], [2, 3], [3, 3], [4, 5]]) assert.equal(gap(one(band(K, n + 2, n, 'prefix')), 'count').strict, true, `K=${K} n=${n}`)
  })

  test('帯: T=n+1（残りが一歩）', () => {
    for (const method of ['omega', 'prefix']) {
      const r = one(band(3, 6, 5, method))
      assert.ok(passes(r), JSON.stringify(r.checks))
      assert.equal(r.minimality.horizon, '1')
      assert.equal(r.checks.minimality_when_horizon_ge_K, NA) // r<K
    }
  })

  test('帯: r<K では、違う (u,v) が同じ未来の分布を持つことがある', () => {
    const r = one(band(3, 5, 4, 'omega'))
    assert.ok(passes(r), JSON.stringify(r.checks))
    assert.deepEqual([r.state.count, r.minimality.distinct_future_laws, r.minimality.horizon], ['9', '7', '1'])
    assert.equal(r.checks.minimality_when_horizon_ge_K, NA)
    const enough = one(band(3, 7, 4, 'omega')) // r=K
    assert.deepEqual([enough.state.count, enough.minimality.distinct_future_laws, enough.checks.minimality_when_horizon_ge_K], ['9', '9', true])
  })

  test('帯: K≥T では全ての列が出て、帯が広い極限の不等式を適用する', () => {
    const r = one(band(8, 6, 3, 'omega'))
    assert.ok(passes(r), JSON.stringify(r.checks))
    assert.equal(r.checks.wide_band_bound, true)
    assert.equal(r.enumeration.histories, '8')
    assert.equal(one(band(5, 6, 3, 'omega')).checks.wide_band_bound, NA)
    // U6 の不等式 |π − 1/2| ≤ T/(2(2K+2−T)) を、出力の状態の表から確かめ直す（π_H = π_{u,v}）
    for (const [K, T, n] of [[8, 6, 3], [6, 6, 5], [7, 7, 3], [10, 8, 7]]) {
      const wide = one(band(K, T, n, 'omega'))
      assert.equal(wide.checks.wide_band_bound, true)
      assert.equal(wide.enumeration.histories, String(2 ** n))
      for (const x of wide.state.table) {
        const excess = 2n * BigInt(x.p.num) - BigInt(x.p.den) // (π − 1/2)·2·den
        assert.ok((excess < 0n ? -excess : excess) * BigInt(2 * K + 2 - T) <= BigInt(T) * BigInt(x.p.den), `${K},${T},${n}: u=${x.u} v=${x.v}`)
      }
    }
  })

  test('帯: 未来の分布を計算するのは r≤16', () => {
    const at16 = one(band(2, 19, 3, 'prefix'))
    assert.deepEqual([at16.minimality.horizon, at16.checks.minimality_when_horizon_ge_K], ['16', true])
    assert.equal(at16.minimality.distinct_future_laws, at16.state.count)
    const at17 = one(band(2, 20, 3, 'prefix'))
    assert.deepEqual([at17.minimality, at17.checks.minimality_when_horizon_ge_K], [{ distinct_future_laws: 'not_computed', horizon: 'not_computed' }, NA])
  })

  test('帯: r>16 では未来の分布を計算しない。prefix では omega の check を適用しない', () => {
    const r = byLabel['band:K=12:T=30:n=12:prefix']
    assert.deepEqual(r.minimality, { distinct_future_laws: 'not_computed', horizon: 'not_computed' })
    for (const name of ['omega_size_matches_transfer_count', 'sequence_weight_is_K_plus_1_minus_range', 'prefix_weights_match_brute_force', 'future_law_matches_brute_force', 'minimality_when_horizon_ge_K', 'wide_band_bound']) assert.equal(r.checks[name], NA, name)
  })
})

// ---------- 定義と並び ----------

describe('定義', () => {
  test('C_n の invalid は u+v≥1 で決まる（e_j が全部0か1でも invalid になる列がある）', () => {
    const alpha = internalAlpha(rat(1, 5))
    const F = M.field(1n)
    const f = M.rotationFeatures('0010', alpha)
    assert.equal(f.binary, true)
    assert.equal(f.valid, false)
    assert.deepEqual(F.add(f.u, f.v), F.rat(6, 5))
    assert.equal(f.H, 2n)
    // 境目: u+v がちょうど1 の列も invalid（α=1/4 の列 010 は、e_j が 1,1 で、u=0、v=1）
    const edge = M.rotationFeatures('010', internalAlpha(rat(1, 4)))
    assert.deepEqual([edge.binary, edge.valid, edge.u, edge.v], [true, false, F.zero, F.one])
  })

  test('回転の特徴: B、H、u、v、V', () => {
    const f = M.rotationFeatures('0110', internalAlpha(rat(1, 4)))
    const F = M.field(1n)
    assert.deepEqual([f.B, f.H, f.u, f.v, f.valid, f.binary, f.c20, f.c21], ['0', 2n, F.zero, F.half, true, true, 1, 1])
    const single = M.rotationFeatures('1', internalAlpha(GOLD))
    assert.deepEqual([single.B, single.H, single.valid, single.c20, single.c21], ['1', 0n, true, 1, 0])
  })

  test('帯の特徴 (u,v) は切り詰めない', () => {
    assert.deepEqual(M.bandFeatures('1101'), { u: 2, v: 0 })
    assert.deepEqual(M.bandFeatures('10'), { u: 0, v: 1 })
    assert.deepEqual(M.bandFeatures('0000000'), { u: 0, v: 7 })
    assert.deepEqual(M.bandFeatures('1110'), { u: 2, v: 1 })
  })

  test('通常の基準のキー。連の長さは末尾から同じ面が続く個数', () => {
    assert.deepEqual(M.commonKeys('0110111'), { none: '', face: 'B=1', count: 'c=5', count_face: 'c=5|B=1', run: 'B=1|r=3', markov_1: '1', markov_2: '11', markov_3: '111', markov_5: '10111' })
    assert.equal(M.commonKeys('000').run, 'B=0|r=3')
    assert.equal(M.commonKeys('10110100').markov_8, '10110100')
  })

  test('N_j(ℓ) の漸化式', () => {
    assert.deepEqual(M.transfer(2, 4), [[1n, 1n, 1n], [1n, 2n, 1n], [2n, 2n, 2n], [2n, 4n, 2n], [4n, 4n, 4n]])
  })
})

describe('並び', () => {
  test('一巡の表の数は整数として昇順（9 が 10 より前）', () => {
    const r = one(rot('odd19', rat(3, 19), 5))
    for (const row of r.selection) assert.deepEqual([row.cycle_length, row.cycle_ones], ['19', ['9', '10']])
  })

  test('予測の表は key のバイトの昇順（c=10 が c=2 より前）', () => {
    const keys = byLabel['band:K=12:T=30:n=12:prefix'].predictors.count.table.map((x) => x.key)
    assert.deepEqual(keys.slice(0, 6), ['c=0', 'c=1', 'c=10', 'c=11', 'c=12', 'c=2'])
    for (const r of explored.results) for (const p of Object.values(r.predictors)) if (p.table) assert.deepEqual(p.table.map((x) => x.key), p.table.map((x) => x.key).sort(), r.label)
  })

  test('状態の表は (B,H)、(u,v) の整数としての昇順', () => {
    const rows = byLabel['rot-cyc:k=8'].state.table.map((x) => [Number(x.B), Number(x.H)])
    assert.ok(rows.some(([, H]) => H >= 10))
    assert.deepEqual(rows, [...rows].sort((x, y) => x[0] - y[0] || x[1] - y[1]))
    const uv = byLabel['band:K=12:T=30:n=12:prefix'].state.table.map((x) => [Number(x.u), Number(x.v)])
    assert.ok(uv.some(([u]) => u >= 10))
    assert.deepEqual(uv, [...uv].sort((x, y) => x[0] - y[0] || x[1] - y[1]))
  })
})

// ---------- 不可能な入力 ----------

describe('不可能な入力', () => {
  const ok = rot('ok', GOLD, 5)
  const bandOk = band(2, 6, 3, 'omega')
  const doc = (cases, extra = {}) => JSON.stringify({ schemaVersion: '1', cases, ...extra })
  const withAlpha = (alpha) => doc([{ ...ok, alpha }])
  const withN = (n) => doc([{ ...ok, n }])
  const cases = {
    'JSONとして読めない': '{',
    '最上位が配列': '[]',
    '最上位の余分なキー': doc([], { extra: '1' }),
    'schemaVersion が "1" でない': JSON.stringify({ schemaVersion: '2', cases: [] }),
    'schemaVersion が数値': JSON.stringify({ schemaVersion: 1, cases: [] }),
    'cases が無い': JSON.stringify({ schemaVersion: '1' }),
    'cases が配列でない': JSON.stringify({ schemaVersion: '1', cases: {} }),
    '条件がオブジェクトでない': doc(['rotation']),
    'α=1/2': withAlpha(rat(1, 2)),
    'α=0': withAlpha(rat(0, 1)),
    'α>1/2': withAlpha(rat(3, 5)),
    'α<0': withAlpha(rat(-1, 4)),
    '無理数の α≥1/2': withAlpha(alg(2, [0, 1], [1, 2])),
    '無理数の α≤0': withAlpha(alg(2, [1, 1], [-1, 1])),
    'd が平方因子を持つ（8）': withAlpha(alg(8, [0, 1], [1, 10])),
    'd が平方因子を持つ（4）': withAlpha(alg(4, [0, 1], [1, 10])),
    'd が平方因子を持つ（18）': withAlpha(alg(18, [0, 1], [1, 20])),
    'd=1 で b≠0': withAlpha(alg(1, [1, 8], [1, 8])),
    'd≥2 で b=0': withAlpha(alg(2, [1, 8], [0, 1])),
    'd=0': withAlpha(alg(0, [1, 8], [0, 1])),
    'd が負': withAlpha(alg(-2, [1, 8], [1, 8])),
    '分母が0': withAlpha({ d: '1', a: fr(1, 0), b: fr(0, 1) }),
    '分母が負': withAlpha({ d: '1', a: fr(-1, -8), b: fr(0, 1) }),
    'b の分母が0': withAlpha({ d: '1', a: fr(1, 8), b: fr(0, 0) }),
    'alpha の余分なキー': withAlpha({ ...GOLD, e: '1' }),
    'alpha の分数にキーが足りない': withAlpha({ d: '1', a: { num: '1' }, b: fr(0, 1) }),
    'alpha が文字列': withAlpha('1/8'),
    'n=0': withN('0'),
    'n が負': withN('-3'),
    'n がJSONの数値': withN(5),
    'n が真偽': withN(true),
    '整数の文字列: +3': withN('+3'),
    '整数の文字列: 03': withN('03'),
    '整数の文字列: -0': withN('-0'),
    '整数の文字列: 前の空白': withN(' 3'),
    '整数の文字列: 後ろの空白': withN('3 '),
    '整数の文字列: 空': withN(''),
    '整数の文字列: 1e2': withN('1e2'),
    '整数の文字列: 3.0': withN('3.0'),
    'K=0': doc([{ ...bandOk, K: '0' }]),
    'T=n': doc([{ ...bandOk, T: '3' }]),
    'T<n': doc([{ ...bandOk, T: '2' }]),
    '帯の n=0': doc([{ ...bandOk, n: '0' }]),
    'method が omega でも prefix でもない': doc([{ ...bandOk, method: 'both' }]),
    '帯に alpha がある': doc([{ ...bandOk, alpha: GOLD }]),
    '知らない family': doc([{ ...ok, family: 'dice' }]),
    'family が無い': doc([{ label: 'x', split: 'exploration', n: '3' }]),
    'label の重複': doc([ok, { ...bandOk, label: 'ok' }]),
    'label が空': doc([{ ...ok, label: '' }]),
    'label がASCIIでない': doc([{ ...ok, label: 'é' }]),
    'label に制御文字': doc([{ ...ok, label: 'a\tb' }]),
    'label が文字列でない': doc([{ ...ok, label: ['ok'] }]),
    'split が知らない値': doc([{ ...ok, split: 'test' }]),
    'split が無い': doc([{ family: 'rotation', label: 'x', alpha: GOLD, n: '5' }]),
    '回転の余分なキー': doc([{ ...ok, K: '2' }]),
    '負の対照: features が知らない値': doc([{ ...iid('i', 4), features: 'dice' }]),
    '負の対照: band に alpha がある': doc([{ ...iid('i', 4), alpha: GOLD }]),
    '負の対照: rotation に alpha が無い': doc([{ ...iid('i', 4), features: 'rotation' }]),
    '負の対照: n=0': doc([iid('i', 0)]),
  }
  for (const [name, text] of Object.entries(cases)) test(name, () => assert.throws(() => M.parseRequest(text), M.InputError))

  test('不正な条件が一つでもあれば、何も計算しない', () => {
    assert.throws(() => M.runRequest(doc([ok, { ...bandOk, K: '0' }])), M.InputError)
  })

  test('受け付ける入力: 空の cases、印字できるASCIIのラベル、境目の値', () => {
    assert.deepEqual(run().results, [])
    assert.equal(M.parseRequest(doc([{ ...ok, label: ' ~!"\\' }]))[0].label, ' ~!"\\')
    assert.equal(M.parseRequest(doc([{ ...bandOk, T: '4' }]))[0].T, 4) // T=n+1
    assert.equal(M.parseRequest(doc([{ ...bandOk, split: 'holdout' }]))[0].split, 'holdout')
    assert.deepEqual(M.parseRequest(withAlpha(alg(1, [6, 16], [0, 7])))[0].alpha, { d: 1n, p: 3n, q: 0n, c: 8n }) // 既約に直す
    assert.deepEqual(M.parseRequest(withAlpha(alg(30, [-5, 1], [2, 2])))[0].alpha, { d: 30n, p: -5n, q: 1n, c: 1n }) // √30−5
  })
})

// ---------- 決定性、情報の締切 ----------

describe('決定性', () => {
  test('同じ入力で二回実行して、出力のバイトが同じ', () => {
    assert.equal(run(...EXPLORATION).output, explored.output)
  })
})

describe('情報の締切', () => {
  test('特徴の関数の引数は、列（と既知の α）だけ', () => {
    assert.equal(M.rotationFeatures.length, 2)
    assert.equal(M.bandFeatures.length, 1)
    assert.equal(M.commonKeys.length, 1)
  })

  test('x_n だけが違う二つの原子で、特徴に渡るのは同じ長さ n の列', () => {
    const seen = []
    const { atoms } = M.tallyAtoms(M.iidAtoms(4), (history) => {
      seen.push(history)
      return M.commonKeys(history)
    })
    assert.equal(atoms, 32n)
    assert.ok(seen.every((history) => history.length === 4))
    for (let i = 0; i < seen.length; i += 2) assert.equal(seen[i], seen[i + 1])
    assert.equal(new Set(seen).size, 16)
  })

  test('回転コイン族の状態の表は、x_n が二通りある列でも一行（特徴は列だけで決まる）', () => {
    const r = byLabel['rot-alg:d=5:a=3/2:b=-1/2:n=13']
    const decided = (x) => x.p.b.num === '0' && x.p.a.den === '1' // p が0か1
    assert.ok(r.state.table.some((x) => !decided(x))) // 次が決まらない列がある
    assert.equal(new Set(r.state.table.map((x) => x.history)).size, r.state.table.length)
    const alpha = internalAlpha(GOLD)
    for (const x of r.state.table) assert.equal(String(M.rotationFeatures(x.history, alpha).H), x.H)
  })
})

// ---------- R4 の補題 ----------

describe('R4 の補題', () => {
  test('「分ける」の判定: 区切りをまたがない状態のどの二つも、同じ弧に入らない', () => {
    assert.equal(M.separates([-1, 0, 1, -1]), true)
    assert.equal(M.separates([0, -1, 0]), false)
    assert.equal(M.separates([]), true)
  })

  test('手で確かめられる例: α=1/8、n=8 の状態は、h=2 では分かれず、h=4 で分かれる', () => {
    const alpha = internalAlpha(rat(1, 8))
    const F = M.field(1n)
    const states = M.enumerate(F, alpha, 8, 1)
    assert.equal(states.length, 8)
    // 未来の区切り（t=8,9）は 0、3/8、1/2、7/8。弧は [0,3/8)、[3/8,1/2)、[1/2,7/8)、[7/8,1)
    assert.deepEqual(M.lemmaArcs(F, alpha, 8, 2, states), [0, 0, 0, 1, 2, 2, 2, 3])
    assert.equal(M.separates(M.lemmaArcs(F, alpha, 8, 4, states)), true)
  })

  const alphas = { '(3−√5)/2': GOLD, '√2−1': SILVER, '(√2−1)/4': alg(2, [-1, 4], [1, 4]), '1/8': rat(1, 8), '3/10': rat(3, 10), '5/12': rat(5, 12), '2/7': rat(2, 7) }
  for (const [name, given] of Object.entries(alphas))
    test(`α=${name}、n=1..10: h=2,4,…,64 の全部で、補題の判定と、未来の分布の全列挙の判定が一致する`, () => {
      const alpha = internalAlpha(given)
      const F = M.field(alpha.d)
      for (let n = 1; n <= 10; n++) {
        const states = M.enumerate(F, alpha, n, 1)
        let first = null
        for (let h = 2; h <= 64; h *= 2) {
          const arcs = M.lemmaArcs(F, alpha, n, h, states)
          const laws = M.futureLaws(F, alpha, n, h)
          assert.equal(laws.length, states.length)
          for (let i = 0; i < states.length; i++)
            for (let j = i + 1; j < states.length; j++)
              assert.equal(arcs[i] >= 0 && arcs[i] === arcs[j], laws[i] === laws[j], `n=${n} h=${h} ${states[i].history} ${states[j].history}`)
          assert.equal(M.separates(arcs), new Set(laws).size === states.length)
          if (first === null && M.separates(arcs)) first = h
        }
        // 出力の horizon は、補題が全部の状態を分ける最小の h
        const horizon = Number(one(rot('h', given, n)).minimality.horizon)
        if (first === null) assert.ok(horizon > 64, `n=${n}`)
        else assert.equal(horizon, first, `n=${n}`)
      }
    })
})

// ---------- 進め方の照合（定義からの独立の全列挙、閉じた式） ----------

describe('進め方の照合', () => {
  const F = M.field(1n)

  // 有理数 α=p/d の、定義からの独立の全列挙。Φ の区切りは全て格子 1/(2d) の上にあるので、
  // 区画 [i/(2d),(i+1)/(2d)) の中点 Φ=(2i+1)/(4d) で定義 x_t = 1{frac(Φ+tα) ≥ 1/2} を調べれば足りる。重みは 1/(2d) ずつ
  function latticeRows(p, d, n) {
    const rows = new Map()
    for (let i = 0; i < 2 * d; i++) {
      let x = ''
      for (let t = 0; t <= n; t++) x += (2 * i + 1 + 4 * t * p) % (4 * d) >= 2 * d ? '1' : '0'
      const e = rows.get(x.slice(0, n)) ?? [0, 0]
      e[0]++
      if (x[n] === '1') e[1]++
      rows.set(x.slice(0, n), e)
    }
    return rows
  }
  // 区分ごとの (区画の数, 次が表の区画の数) から Brier risk
  function latticeRisk(rows, d, keyOf) {
    const buckets = new Map()
    for (const [history, [cells, ones]] of rows) {
      const e = buckets.get(keyOf(history)) ?? [0, 0]
      buckets.set(keyOf(history), [e[0] + cells, e[1] + ones])
    }
    let risk = F.zero
    for (const [cells, ones] of buckets.values()) risk = F.add(risk, F.rat(ones * (cells - ones), cells * 2 * d))
    return F.json(risk)
  }

  for (const [p, d, n] of [[1, 8, 8], [1, 4, 3], [3, 10, 7], [5, 12, 9], [3, 8, 5], [1, 3, 4], [2, 5, 6], [2, 7, 9], [5, 14, 10], [3, 16, 20], [1, 7, 10], [1, 12, 30]])
    test(`回転 α=${p}/${d}、n=${n}: 格子の全列挙と、列ごとの重みと確率、閉じた式が一致する`, () => {
      const r = one(rot('lattice', rat(p, d), n))
      const rows = latticeRows(p, d, n)
      assert.ok(passes(r), JSON.stringify(r.checks))
      assert.equal(r.state.table.length, rows.size)
      for (const x of r.state.table) {
        const [cells, ones] = rows.get(x.history)
        assert.deepEqual(x.w, q(cells, 2 * d), x.history)
        assert.deepEqual(x.p, q(ones, cells), x.history)
      }
      const qBeta = d / Number(M.gcd(BigInt(2 * p), BigInt(d)))
      assert.equal(r.state.count, String(2 * Math.min(n, qBeta))) // R4 の1
      assert.deepEqual(r.predictors.face.brier, q(2 * p * (d - 2 * p), d * d)) // β(1−β)
      assert.deepEqual(r.predictors.face.brier, latticeRisk(rows, d, (h) => M.commonKeys(h).face))
      assert.deepEqual(r.predictors.count.brier, latticeRisk(rows, d, (h) => M.commonKeys(h).count))
      assert.deepEqual(r.predictors.full_history.brier, latticeRisk(rows, d, (h) => h))
      assert.deepEqual(r.closed_forms.full_history, r.predictors.full_history.brier) // ab/(a+b)
      const m = Math.floor(d / (2 * p))
      const rest = d % (2 * p) // θ = rest/(2p)
      assert.equal(r.derived.m, String(m))
      assert.deepEqual(r.derived.theta, q(rest, 2 * p))
      const run = latticeRisk(rows, d, (h) => M.commonKeys(h).run)
      assert.deepEqual(r.predictors.run.brier, run)
      if (n >= m + 2) assert.deepEqual(run, q(rest * (2 * p - rest), 2 * p * d)) // βθ(1−θ)
      const strict = (baseline) => r.comparisons.find((x) => x.baseline === baseline).strict
      assert.equal(strict('face'), n >= 2) // R5 の5
      assert.equal(strict('run'), rest !== 0 && n >= 2 * m + 1) // R5 の6
    })

  test('証明済みの相乗形と切断指紋（k=2..8）を、格子の全列挙から作り直す', () => {
    for (let k = 2; k <= 8; k++) {
      const N = 4 * k
      const rows = latticeRows(1, N, N)
      // 切り上げの数 H = Σ_j (F_j − ⌊jβ⌋)、β=1/(2k)
      const roundups = (h) => {
        let flips = 0
        let H = 0
        for (let j = 1; j < N; j++) {
          if (h[j] !== h[j - 1]) flips++
          H += flips - Math.floor(j / (2 * k))
        }
        return H
      }
      const table = byLabel[`rot-cyc:k=${k}`].state.table
      assert.equal(table.length, rows.size)
      for (const x of table) {
        const H = roundups(x.history)
        assert.equal(x.H, String(H))
        // R3: 公平な半分の窓（長さ 2k で表が k 個）の始まりは二つで、2k で割った余りは (k−H/2) mod 2k
        const starts = [...Array(N).keys()].filter((s) => [...Array(2 * k).keys()].filter((i) => x.history[(s + i) % N] === '1').length === k)
        assert.deepEqual(starts.map((s) => s % (2 * k)), Array(2).fill((((k - H / 2) % (2 * k)) + 2 * k) % (2 * k)), x.history)
      }
      const B = (h) => h[N - 1]
      const coarse = (h) => (((-roundups(h) / 2) % k) + k) % k // 粗切れ目 (−H/2) mod k
      assert.deepEqual(latticeRisk(rows, N, (h) => `${B(h)}|${h[k - 1]}`), q(k - 1, 2 * k * k))
      assert.deepEqual(latticeRisk(rows, N, (h) => `${B(h)}|${coarse(h)}`), q(1, 4 * k))
      assert.deepEqual(latticeRisk(rows, N, (h) => `${B(h)}|${h[k - 1]}|${coarse(h)}`), q(0))
      assert.deepEqual(latticeRisk(rows, N, B), q(2 * k - 1, 4 * k * k))
    }
  })

  test('中点から定義どおりに作った列は、有理数では格子の全列挙と同じ', () => {
    const alpha = internalAlpha(rat(3, 10))
    const states = M.enumerate(F, alpha, 6, 1)
    const rows = latticeRows(3, 10, 6)
    assert.deepEqual(states.map((s) => s.history).sort(), [...rows.keys()].sort())
    assert.equal(M.coinsAt(F, F.rat(1, 40), alpha, 7), [...Array(7).keys()].map((t) => ((1 + 12 * t) % 40 >= 20 ? '1' : '0')).join(''))
  })

  // 帯つき族の、定義からの独立の全列挙: 全ての組 (a,s) について、水位 ℓ_j が j=0..T の全部で [0,K] に入るかを調べる
  function bandBrute(K, T, n) {
    const states = new Map()
    let total = 0
    for (let a = 0; a <= K; a++)
      for (let i = 0; i < 2 ** T; i++) {
        const s = i.toString(2).padStart(T, '0')
        const levels = [a]
        for (const ch of s) levels.push(levels[levels.length - 1] + (ch === '1' ? 1 : -1))
        if (levels.some((l) => l < 0 || l > K)) continue
        const seen = levels.slice(0, n + 1)
        const key = `${seen[n] - Math.min(...seen)},${Math.max(...seen) - seen[n]}`
        const e = states.get(key) ?? [0, 0]
        states.set(key, [e[0] + 1, e[1] + (s[n] === '1' ? 1 : 0)])
        total++
      }
    return { states, total }
  }

  for (const [K, T, n] of [[2, 6, 3], [3, 8, 4], [1, 6, 3], [1, 7, 4], [4, 7, 6], [5, 5, 2], [3, 5, 4], [2, 9, 8]])
    test(`帯 K=${K}、T=${T}、n=${n}: 全ての組の列挙と、状態の表、U1 の式が一致する。omega と prefix は同じ表を出す`, () => {
      const { states, total } = bandBrute(K, T, n)
      const N = (j, l) => (l < 0 || l > K ? 0n : j === 0 ? 1n : N(j - 1, l - 1) + N(j - 1, l + 1))
      const [omega, prefix] = ['omega', 'prefix'].map((method) => one(band(K, T, n, method)))
      for (const r of [omega, prefix]) {
        assert.ok(passes(r), JSON.stringify(r.checks))
        assert.equal(r.enumeration.omega_size, String(total))
        assert.equal(r.state.table.length, states.size)
        for (const x of r.state.table) {
          const [w, w1] = states.get(`${x.u},${x.v}`)
          assert.deepEqual(x.w, reduced(w, total))
          assert.deepEqual(x.p, reduced(w1, w))
          let Z = 0n
          let up = 0n
          for (let l = Number(x.u); l <= K - Number(x.v); l++) {
            Z += N(T - n, l)
            up += N(T - n - 1, l + 1)
          }
          assert.deepEqual(x.p, reduced(up, Z)) // U1: π = Σ N_{r-1}(ℓ+1) / Σ N_r(ℓ)
        }
        assert.equal(r.comparisons.find((x) => x.baseline === 'count').strict, (K >= 2 && n >= 2) || (K === 1 && n % 2 === 0)) // U3
      }
      for (const part of ['enumeration', 'state', 'predictors', 'comparisons', 'minimality']) assert.deepEqual(omega[part], prefix[part], part)
    })
})

// ---------- check が形だけでないこと ----------

describe('check が形だけでないこと', () => {
  test('閉じた式に別の α を渡すと、flip_formula_matches と full_history_risk_closed_form が false になる', () => {
    const wrong = internalAlpha(alg(5, [-2, 1], [1, 1])) // √5−2
    const { output, exitCode } = M.runRequest(request(rot('rot-alg:d=5:a=3/2:b=-1/2:n=13', GOLD, 13)), wrong)
    const r = JSON.parse(output).results[0]
    assert.equal(r.checks.flip_formula_matches, false)
    assert.equal(r.checks.full_history_risk_closed_form, false)
    assert.equal(r.checks.face_risk_closed_form, false)
    assert.equal(exitCode, 1)
    // 方法Eの側の値は変わらない
    const right = byLabel['rot-alg:d=5:a=3/2:b=-1/2:n=13']
    for (const part of ['state', 'predictors', 'enumeration', 'comparisons']) assert.deepEqual(r[part], right[part], part)
  })
})

// ---------- 負の対照 ----------

describe('負の対照', () => {
  const half = (r) => {
    assert.deepEqual(r.checks, { all_prefixes_kept: true, every_bucket_exactly_half: true, every_risk_is_quarter: true })
    for (const [name, p] of Object.entries(r.predictors)) assert.deepEqual([p.all_half, p.brier], [true, fr(1, 4)], name)
  }

  test('回転の特徴: 原子は 2^{n+1} 個。どの特徴を足しても、次が表はちょうど半分', () => {
    const r = byLabel['iid-rot-alg:d=5:a=3/2:b=-1/2:n=8']
    half(r)
    assert.deepEqual([r.atoms, r.invalid_prefixes], ['512', '240'])
    assert.deepEqual(Object.keys(r.predictors).sort(), ['BC', 'BV', 'BVC', 'count', 'count_face', 'face', 'full_history', 'markov_1', 'markov_2', 'markov_3', 'markov_5', 'markov_8', 'run'])
    const classes = (name) => r.predictors[name].classes
    assert.deepEqual([classes('BC'), classes('BV'), classes('BVC'), classes('full_history'), classes('face'), classes('markov_8')], ['18', '40', '56', '256', '2', '256'])
    assert.deepEqual(r.alpha, GOLD)
  })

  test('invalid の区分にも原子が入っていて、そこでも次が表はちょうど半分', () => {
    const alpha = internalAlpha(GOLD)
    const { atoms, tables } = M.tallyAtoms(M.iidAtoms(8), (history) => {
      const f = M.rotationFeatures(history, alpha)
      return { BC: `${f.B}|${f.valid ? f.H : 'invalid'}` }
    })
    assert.equal(atoms, 512n)
    assert.equal(tables.BC.size, 18)
    assert.deepEqual(tables.BC.get('0|invalid'), [240n, 120n])
    assert.deepEqual(tables.BC.get('1|invalid'), [240n, 120n])
  })

  test('帯の特徴: alpha は無く、invalid は0。(u,v) は切り詰めない', () => {
    const r = byLabel['iid-band:n=8']
    half(r)
    assert.ok(!('alpha' in r))
    assert.deepEqual([r.atoms, r.invalid_prefixes, r.features], ['512', '0', 'band'])
    assert.deepEqual(Object.keys(r.predictors).sort(), ['count', 'count_face', 'face', 'full_history', 'markov_1', 'markov_2', 'markov_3', 'markov_5', 'markov_8', 'run', 'uv'])
    const kinds = new Set()
    for (const [history] of M.iidAtoms(8)) kinds.add(JSON.stringify(M.bandFeatures(history)))
    assert.equal(r.predictors.uv.classes, String(kinds.size))
    assert.ok(kinds.has('{"u":8,"v":0}') && kinds.has('{"u":0,"v":8}'))
  })

  test('有理数の α と、小さい n', () => {
    for (const c of [iid('a', 1, GOLD), iid('b', 5, rat(1, 8)), iid('c', 9, SILVER), iid('d', 1), iid('e', 5)]) {
      const r = one(c)
      half(r)
      assert.equal(r.atoms, String(2 ** (Number(r.n) + 1)))
    }
  })

  test('特徴に x_n を混ぜた版では、every_bucket_exactly_half が false になる', () => {
    const n = 5
    const honest = M.tallyAtoms(M.iidAtoms(n), M.commonKeys)
    assert.deepEqual(M.iidChecks(n, honest.atoms, M.iidPredictors(honest)), { all_prefixes_kept: true, every_bucket_exactly_half: true, every_risk_is_quarter: true })
    // 漏れのある版: 特徴の関数に、x_n を足した列を渡す
    const leaking = (function* () {
      for (const [history, next] of M.iidAtoms(n)) yield [history + next, next]
    })()
    const leaky = M.tallyAtoms(leaking, M.commonKeys)
    const predictors = M.iidPredictors(leaky)
    assert.deepEqual(M.iidChecks(n, leaky.atoms, predictors), { all_prefixes_kept: true, every_bucket_exactly_half: false, every_risk_is_quarter: false })
    assert.equal(predictors.face.all_half, false)
    assert.equal(predictors.none.all_half, true)
  })
})

// ---------- select-holdout ----------

describe('select-holdout', () => {
  const strata = M.holdoutStrata()
  const zero = '0'.repeat(64)
  const candidates = (name) => strata.find((s) => s[0] === name)[2]
  const numbers = (label) => (label.match(/[0-9]+/g) ?? []).map(Number)

  test('層ごとの件数（合わせて25）と、候補の数', () => {
    assert.deepEqual(strata.map(([name, count, list]) => [name, count, list.length]), [
      ['rot-irr-small', 2, 18240],
      ['rot-irr-medium', 2, 36100],
      ['rot-irr-large', 2, 90820],
      ['rot-cyc', 3, 94],
      ['rot-rat-even', 3, 22242], // 22305 から、周期ネックレスの条件そのものの63件を除く（採用案の「設計の変更」）
      ['rot-rat-odd', 2, 26583],
      ['band-omega', 2, 77],
      ['band-prefix', 3, 541],
      ['band-K1-odd', 1, 29],
      ['band-K1-even', 1, 23],
      ['band-wide', 2, 453],
      ['iid-rot', 1, 2660],
      ['iid-band', 1, 4],
    ])
    assert.equal(strata.reduce((sum, [, count]) => sum + count, 0), 25)
    const labels = strata.flatMap(([, , list]) => list.map((c) => c.label))
    assert.equal(new Set(labels).size, labels.length)
    assert.equal(new Set(candidates('rot-irr-small').map((c) => M.canonical(c.alpha))).size, 380)
    assert.ok(strata.every(([, , list]) => list.every((c) => c.split === 'holdout')))
  })

  test('除く条件', () => {
    // rot-rat-even: p=1、q が4の倍数、n=q は rot-cyc の層が受け持つ
    const even = candidates('rot-rat-even').map((c) => numbers(c.label))
    assert.ok(even.every(([p, d, n]) => !(p === 1 && d % 4 === 0 && n === d)))
    assert.ok(even.some(([p, d, n]) => p === 1 && d % 4 === 0 && n !== d))
    assert.ok(even.some(([p, d, n]) => p !== 1 && d % 4 === 0 && n === d))
    // rot-cyc: 過去のholdoutで使った k
    const ks = candidates('rot-cyc').map((c) => numbers(c.label)[0])
    assert.ok(ks.every((k) => k >= 100 && k <= 199 && ![104, 115, 119, 139, 161, 164].includes(k)))
    // rot-irr: 下見に使った n=64、160、400 は候補に無い
    const ns = new Set(['rot-irr-small', 'rot-irr-medium', 'rot-irr-large'].flatMap((name) => candidates(name).map((c) => Number(c.n))))
    assert.deepEqual([ns.has(64), ns.has(160), ns.has(400), Math.min(...ns), Math.max(...ns), ns.size], [false, false, false, 16, 399, 48 + 95 + 239])
    // 帯: 探索で全部を見た (K,n) と、名前のある18個の (K,T,n)
    const named = ['3,16,8', '4,20,10', '6,24,12', '12,30,12', '2,14,11', '3,15,12', '4,16,12', '8,16,12', '9,15,11', '1,13,11', '1,14,12', '16,14,11', '4,26,14', '6,28,16', '9,30,17', '3,30,15', '11,29,13', '30,15,12']
    for (const name of ['band-omega', 'band-prefix', 'band-K1-odd', 'band-K1-even', 'band-wide'])
      for (const c of candidates(name)) {
        assert.ok(!named.includes(`${c.K},${c.T},${c.n}`), c.label)
        assert.ok(!['5,11', '6,11', '6,12'].includes(`${c.K},${c.n}`), c.label)
        assert.ok(Number(c.T) > Number(c.n))
      }
  })

  test('候補は、登録した探索とvalidationの条件と重ならない', () => {
    const key = (c) => (c.family === 'band' ? `band|${c.K}|${c.T}|${c.n}` : `${c.family}|${c.features ?? ''}|${c.alpha ? M.canonical(c.alpha) : ''}|${c.n}`)
    const registered = JSON.parse(readFileSync(join(TASK, 'checks', 'registered-request.json'), 'utf8')).cases
    assert.equal(registered.length, 84)
    const used = new Set(registered.map(key))
    for (const [, , list] of strata) for (const c of list) assert.ok(!used.has(key(c)), c.label)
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

  test('出力は、そのまま run の入力になる（選ばれた条件は計算しない）', () => {
    const cases = M.parseRequest(M.selectHoldout(zero))
    assert.equal(cases.length, 25)
    assert.ok(cases.every((c) => c.split === 'holdout'))
    assert.deepEqual(cases.map((c) => c.family), [...Array(14).fill('rotation'), ...Array(9).fill('band'), 'iid_control', 'iid_control'])
    const irr = candidates('rot-irr-small').find((c) => c.label.startsWith('rot-irr:d=11:c=3:'))
    assert.deepEqual(irr.alpha, { d: '11', a: fr(-1, 1), b: fr(1, 3) }) // (√11−3)/3 を既約に直す
    assert.deepEqual(candidates('rot-cyc')[0], { family: 'rotation', label: 'rot-cyc:k=100', split: 'holdout', alpha: { d: '1', a: fr(1, 400), b: fr(0, 1) }, n: '400' })
    assert.deepEqual(candidates('band-K1-odd')[0], { family: 'band', label: 'band:K=1:T=12:n=11:omega', split: 'holdout', K: '1', T: '12', n: '11', method: 'omega' })
    assert.deepEqual(candidates('iid-band')[0], { family: 'iid_control', label: 'iid-band:n=6', split: 'holdout', features: 'band', n: '6' })
  })

  // 提案Bの6節の値。提案の時点の候補（rot-rat-even が22305件）で、二つの別々の計算が一致した。
  // 除いた63件はこの種では選ばれないので、設計の変更の後も同じバイトになる
  test('種が 0 を64個のときの出力', () => {
    const text = M.selectHoldout(zero)
    assert.equal(M.sha256(text.slice(0, -1)), '8855dddd2fb3d0efd590aacb2ca59f609ae6b560f12cc70b9ad38ae721ba5f00')
    const labels = JSON.parse(text).cases.map((c) => c.label)
    assert.deepEqual([labels[0], labels[24]], ['rot-irr:d=177:c=5:n=54', 'iid-band:n=7'])
  })
})

// ---------- コマンド ----------

describe('コマンド', () => {
  const dir = mkdtempSync(join(tmpdir(), 'band-nuts-theorem-')) // 一時ファイルは Project の外に置く
  after(() => rmSync(dir, { recursive: true }))
  const cli = (...args) => spawnSync(process.execPath, [SCRIPT, ...args], { encoding: 'utf8', maxBuffer: 256 * 1024 * 1024 })
  const file = (name, text) => {
    writeFileSync(join(dir, name), text)
    return join(dir, name)
  }

  test('run: 終了コード0。出力は関数と同じバイトで、二回実行しても同じ', () => {
    const text = request(rot('rot-cyc:k=1', rat(1, 4), 4), band(2, 4, 2, 'omega'), iid('iid-band:n=4', 4))
    const first = cli('run', '--request', file('ok.json', text))
    assert.deepEqual([first.status, first.stderr], [0, ''])
    assert.equal(first.stdout, M.runRequest(text).output)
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
      ['run', '--request', file('half.json', request(rot('x', rat(1, 2), 4)))],
      ['run', '--request', file('mixed.json', request(rot('ok', rat(1, 4), 4), band(0, 4, 2, 'omega')))],
      ['run', '--request', join(dir, 'missing.json')],
      ['run', '--request'],
      ['run', '--request', file('ok2.json', request()), 'extra'],
      ['run'],
      ['walk'],
      [],
      ['select-holdout'],
      ['select-holdout', '--seed', '0'.repeat(63)],
      ['select-holdout', '--seed', '0'.repeat(65)],
      ['select-holdout', '--seed', 'F'.repeat(64)],
      ['select-holdout', '--seed', 'g'.repeat(64)],
    ]
    for (const args of invalid) {
      const result = cli(...args)
      assert.equal(result.status, 2, args.join(' '))
      assert.equal(result.stdout, '', args.join(' '))
      assert.match(result.stderr, /^[^\n]+\n$/, args.join(' '))
    }
  })

  test('select-holdout: 終了コード0で、関数と同じバイト', () => {
    const seed = 'f'.repeat(64)
    const result = cli('select-holdout', '--seed', seed)
    assert.deepEqual([result.status, result.stderr], [0, ''])
    assert.equal(result.stdout, M.selectHoldout(seed))
  })

  test('false の check があるときは終了コード1で、出力は全部書く', () => {
    const { output, exitCode } = M.runRequest(request(rot('a', GOLD, 5), band(2, 4, 2, 'omega')), internalAlpha(alg(5, [-2, 1], [1, 1])))
    assert.equal(exitCode, 1)
    const doc = JSON.parse(output)
    assert.ok(output.endsWith('}\n'))
    assert.equal(doc.results.length, 2)
    assert.equal(doc.results_sha256, M.sha256(M.canonical(doc.results)))
    assert.ok(Object.values(doc.results[0].checks).includes(false))
    assert.ok(passes(doc.results[1]))
  })
})
