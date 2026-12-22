// 公平切断形ナッツ定理の実装B（experiments/fair_cut_nuts_theorem.mjs）の test。
// 実行: node --test tests/fair_cut_nuts_theorem_node.test.mjs
// 期待値は、採用案の照合点、Design Contract の15節、二つの提案が挙げた値と、この test の中の素朴な再計算である。
// 実装Aの成果物には依らない。validation の条件、封印の後の候補、封印の前の照合の条件と、それらの回転数は使わない。

import assert from 'node:assert/strict'
import { spawnSync } from 'node:child_process'
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { dirname, join } from 'node:path'
import { after, describe, it } from 'node:test'
import { fileURLToPath } from 'node:url'
import {
  InputError,
  canonical,
  ceilDiv,
  cli,
  closedSide,
  cuts,
  enumerate,
  features,
  field,
  fingerprintHolds,
  floorDiv,
  futureLaws,
  gapOf,
  gcd,
  holdoutStrata,
  iidChecks,
  iidPredictors,
  isqrt,
  parseRequest,
  predictorKeys,
  runRequest,
  selectHoldout,
  separates,
  sha256,
  tally,
} from '../experiments/fair_cut_nuts_theorem.mjs'

const here = dirname(fileURLToPath(import.meta.url))
const SCRIPT = join(here, '../experiments/fair_cut_nuts_theorem.mjs')
const REGISTERED = join(here, '../tasks/fair-cut-nuts-theorem-20261125/checks/registered-request.json')
const NA = 'not_applicable'

// ---------- 入力と期待値を書く道具 ----------

const frac = (num, den = 1) => ({ den: String(den), num: String(num) })
const rat = (p, q) => ({ a: frac(p, q), b: frac(0), d: '1' })
const GOLD = { a: frac(3, 2), b: frac(-1, 2), d: '5' } // (3−√5)/2
const ROOT2 = { a: frac(-1), b: frac(1), d: '2' } // √2−1
const rotation = (label, alpha, n, split = 'exploration') => ({ alpha, family: 'rotation', label, n: String(n), split })
const iid = (n) => ({ family: 'iid_control', label: `iid-fc:n=${n}`, n: String(n), split: 'exploration' })
const request = (...cases) => JSON.stringify({ cases, schemaVersion: '1' })
const run = (cases, opt) => {
  const { output, exitCode } = runRequest(request(...cases), opt)
  return { ...JSON.parse(output), output, exitCode }
}
const one = (c, opt) => run([c], opt).results[0]
// 出力の厳密な数 a+b√d
const num = (an, ad = 1, bn = 0, bd = 1) => ({ a: frac(an, ad), b: frac(bn, bd) })
// 入力の α を、実装の体の元に直す
const element = (alpha, n = 2) => parseRequest(request(rotation('x', alpha, n)))[0].alpha
const digest = (result) => sha256(canonical(result))
const states = (F, alpha, n) => cuts(F, alpha, 0, n).map((lo, i, points) => ({ lo, hi: points[i + 1] ?? F.one }))
const histories = (n) => Array.from({ length: 2 ** n }, (_, i) => i.toString(2).padStart(n, '0'))
const complement = (history) => Array.from(history, (ch) => (ch === '1' ? '0' : '1')).join('')

const registered = JSON.parse(readFileSync(REGISTERED, 'utf8'))
const exploration = registered.cases.filter((c) => c.split === 'exploration')
let explorationRun
const explored = () => (explorationRun ??= run(exploration))
const exploredCase = (label) => explored().results[exploration.findIndex((c) => c.label === label)]

const ROTATION_KEYS = ['ablation', 'alpha', 'checks', 'closed_forms', 'coarse', 'comparisons', 'derived', 'enumeration', 'family', 'gap', 'label', 'minimality', 'n', 'predictors', 'split', 'state']
const ROTATION_CHECKS = [
  'arc_rule_matches',
  'bias_definition_consistent',
  'class_counts_match',
  'coarse_chain_holds',
  'complement_symmetry',
  'cyclic_fingerprint_correspondence',
  'cyclic_reproduction',
  'face_risk_closed_form',
  'first_turn_formula',
  'full_history_risk_closed_form',
  'future_laws_brute_force_agrees',
  'future_partition_separates_states',
  'gap_condition_matches_bijection',
  'history_count_matches',
  'no_predictor_beats_full_history',
  'nonzero_bias_determines_history',
  'rational_full_period_dichotomy',
  'state_risk_equals_full_history',
  'strict_over_face_matches_theorem',
  'strict_over_run_matches_theorem',
  'total_probability_is_one',
  'zero_histories_are_squares',
  'zero_probability_closed_form',
]
const IID_KEYS = ['atoms', 'checks', 'family', 'label', 'n', 'predictors', 'split']
const IID_CHECKS = ['all_prefixes_kept', 'every_bucket_exactly_half', 'every_risk_is_quarter', 'iid_class_counts_match', 'necklace_bisection_exists']
const notApplicable = (r) => Object.keys(r.checks).filter((k) => r.checks[k] === NA)
const falseChecks = (r) => Object.keys(r.checks).filter((k) => r.checks[k] === false)

// ---------- 数 ----------

describe('数', () => {
  it('BigInt の割り算を、床と天井に直す', () => {
    assert.equal(7n / 2n, 3n)
    assert.equal(-7n / 2n, -3n) // 0へ向けて切り捨てる
    assert.deepEqual([floorDiv(7n, 2n), floorDiv(-7n, 2n), floorDiv(7n, -2n), floorDiv(-7n, -2n), floorDiv(-8n, 2n), floorDiv(0n, 5n)], [3n, -4n, -4n, 3n, -4n, 0n])
    assert.deepEqual([ceilDiv(7n, 2n), ceilDiv(-7n, 2n), ceilDiv(8n, 2n), ceilDiv(-8n, 2n), ceilDiv(0n, 5n)], [4n, -3n, 4n, -4n, 0n])
    assert.deepEqual([gcd(12n, -18n), gcd(0n, 5n), gcd(0n, 0n)], [6n, 5n, 0n])
  })

  it('整数の平方根', () => {
    assert.deepEqual([0n, 1n, 2n, 3n, 4n, 8n, 9n, 99n, 100n].map(isqrt), [0n, 1n, 1n, 1n, 2n, 2n, 3n, 9n, 10n])
    const big = 10n ** 20n
    assert.equal(isqrt(big * big), big)
    assert.equal(isqrt((big + 1n) ** 2n - 1n), big)
    assert.equal(isqrt(4294967297n), 65536n)
  })

  it('Q(√d) の符号、床関数、逆数（偏差帯形の採用案の七つの値）', () => {
    const F2 = field(2n)
    const F5 = field(5n)
    assert.equal(F2.sign(F2.mk(1393n, -985n, 1n)), -1)
    assert.equal(F2.sign(F2.mk(3363n, -2378n, 1n)), 1)
    assert.equal(F5.floor(F5.mk(3n, -1n, 2n)), 0n)
    assert.equal(F2.floor(F2.mk(0n, -1n, 1n)), -2n)
    assert.equal(F5.floor(F5.mk(1n, -1n, 2n)), -1n)
    assert.equal(F2.floor(F2.mk(-(10n ** 40n), 10n ** 40n, 7n)), 591733660532992926859555320299568683670n)
    assert.deepEqual(F5.inv(F5.mk(3n, -1n, 2n)), F5.mk(3n, 1n, 2n))
  })

  it('既約に直し、分母を正にする。比較は差の符号で決める', () => {
    const F5 = field(5n)
    assert.deepEqual(F5.mk(6n, -4n, -2n), { p: -3n, q: 2n, c: 1n })
    assert.deepEqual(F5.mk(0n, 0n, 7n), F5.zero)
    assert.equal(F5.cmp(F5.mk(9n, 0n, 4n), F5.mk(0n, 1n, 1n)), 1) // 9/4 > √5
    assert.equal(F5.cmp(F5.mk(11n, 0n, 5n), F5.mk(0n, 1n, 1n)), -1) // 11/5 < √5
    assert.equal(F5.cmp(F5.mk(1n, 1n, 2n), F5.mk(2n, 2n, 4n)), 0)
    assert.deepEqual(F5.json(F5.mk(-17n, 8n, 4n)), num(-17, 4, 2))
  })

  it('frac は [0,1) に入り、1/β の床と小数部分が合う', () => {
    const F5 = field(5n)
    for (const x of [F5.mk(-7n, 3n, 2n), F5.mk(7n, -3n, 2n), F5.mk(-9n, 0n, 4n), F5.mk(5n, 0n, 1n), F5.mk(0n, -100n, 3n)]) {
      const y = F5.frac(x)
      assert.ok(F5.sign(y) >= 0 && F5.cmp(y, F5.one) < 0)
      assert.equal(F5.sub(x, y).q, 0n)
      assert.equal(F5.sub(x, y).c, 1n)
    }
    const inverse = F5.inv(F5.mk(3n, -1n, 1n)) // β=3−√5
    assert.equal(F5.floor(inverse), 1n)
    assert.deepEqual(F5.json(F5.frac(inverse)), num(-1, 4, 1, 4))
  })

  it('ω_h>1/2 の側の η_h と、十桁の d', () => {
    assert.deepEqual(one(rotation('eta', GOLD, 10)).derived.eta, num(-11, 2, 5, 2)) // h=5
    const d = 4294967297n // 2^32+1=641×6700417
    const F = field(d)
    const x = F.mk(-65536n, 1n, 1n) // √d−65536
    assert.equal(F.sign(x), 1)
    assert.equal(F.cmp(x, F.mk(1n, 0n, 131072n)), -1)
    assert.equal(F.floor(F.mk(0n, 1n, 1n)), 65536n)
    assert.equal(F.floor(F.mk(0n, -1n, 1n)), -65537n)
  })

  it('弧の端に等しい点を、等しいと判定する', () => {
    const Q = field(1n)
    const sixth = Q.mk(1n, 0n, 6n)
    assert.equal(Q.cmp(Q.frac(Q.add(sixth, Q.mul(Q.int(2), sixth))), Q.half), 0)
    assert.deepEqual(Q.frac(Q.sub(Q.zero, Q.mul(Q.int(6), sixth))), Q.zero)
  })
})

// ---------- 正規のJSON ----------

describe('正規のJSON', () => {
  it('キーは符号位置の昇順で、空白を入れない', () => {
    assert.equal(canonical({ history: '01', D: ['-2', '0'], B: '1' }), '{"B":"1","D":["-2","0"],"history":"01"}')
    assert.equal(canonical({ count: '', C: '', BZ: '', BVC: '', BV: '', BS: '', BG: '', BC: '' }), '{"BC":"","BG":"","BS":"","BV":"","BVC":"","BZ":"","C":"","count":""}')
    assert.equal(canonical({ key: '', ok: true, no: false, list: [] }), '{"key":"","list":[],"no":false,"ok":true}')
    assert.equal(canonical('a"b\\c|d'), '"a\\"b\\\\c|d"')
  })

  it('数値と null を受け取ったら止まる', () => {
    assert.throws(() => canonical({ a: 1 }), TypeError)
    assert.throws(() => canonical({ a: null }), TypeError)
    assert.throws(() => canonical([1n]), TypeError)
    assert.throws(() => canonical({ a: undefined }), TypeError)
  })

  it('標準出力は正規のJSONと改行一つで、ダイジェストは改行を入れない', () => {
    const { output, results, results_sha256 } = run([])
    assert.equal(output, '{"results":[],"results_sha256":"4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945","schemaVersion":"1"}\n')
    assert.equal(results_sha256, sha256('[]'))
    assert.deepEqual(results, [])
    const r = run([iid(4)])
    assert.equal(r.output, `${canonical({ results: r.results, results_sha256: digest(r.results), schemaVersion: '1' })}\n`)
  })
})

// ---------- 照合点 ----------

const POINTS = [
  [rotation('rot-cyc:k=1', rat(1, 4), 4), 'd7bf683302a542ac9b6dd0186231cf431f6f10153af579324e08d299ec1a15e4', '7518658b5bc28789ac61e3273271a155b3bd57f0d48b3a368986ba2fbefda2c6'],
  [rotation('rot-rat:p=1:q=6:n=4', rat(1, 6), 4), 'e8ef9e28c52d543de0ea6461bcfdaced6fded807f9b56124939cdf485aebecc5', '11186c386c12d275ad8b9427534f5140878c51ef0a45ba707348fa6e34ffaa7b'],
  [rotation('rot-alg:d=5:a=3/2:b=-1/2:n=2', GOLD, 2), 'ac2d1f66f512892894a27a2f9d0eb8d86aa18796631f3d44eea92b2597c3a95b', '914bfea21a9be61b0d0949c3c8cdf221c73ec5052b166be46f86356c5acb6a07'],
  [iid(4), 'f420ab68043f3131740f19c923a083a5edcf53dea1f6c61053a8ddb88b98ab43'],
]
const POINTS_STDOUT_SHA256 = '9b2d269a2b31b0123e445172cd81ee1e52bbdb2d64ad3abbaccb01e209fcff8a'

// 登録した探索の31件の、一件ぶんのダイジェスト（提案Aの5.5節と提案Bの5.7節で同じ値）
const EXPLORATION_DIGESTS = {
  'rot-alg:d=5:a=3/2:b=-1/2:n=2': 'ac2d1f66f512892894a27a2f9d0eb8d86aa18796631f3d44eea92b2597c3a95b',
  'rot-alg:d=5:a=3/2:b=-1/2:n=8': '6e002b2b6539f09860f8d4b0e9fc0c0347010166cbcbe55a844771f55ec43208',
  'rot-alg:d=5:a=3/2:b=-1/2:n=10': 'e44868ac844528c61193d5129c6da6db0cc5484c989906fc08df4161995bbd35',
  'rot-alg:d=5:a=3/2:b=-1/2:n=16': '337a21b7216d4005124caf47cbbf3d1d79279c21981746ae9c093d992b07438f',
  'rot-alg:d=5:a=3/2:b=-1/2:n=24': 'de0fb8f54317c150ff40451ba2f211e3dce9a8c04ef471e7fe910e3b13d47c5a',
  'rot-alg:d=5:a=3/2:b=-1/2:n=64': '8d72e27ab56e2db4e382d0d9a7af9f654df1c0dc13d7e778c161a382b9c3472c',
  'rot-alg:d=2:a=-1:b=1:n=34': 'c6d7a188eee365079a45230f39852a7fdfaa8fc45abd57165561c27df71f9911',
  'rot-alg:d=2:a=-1:b=1:n=40': 'f6024d53e8100ebe82e77a546f07a0973eb887a98738c4e49d4913c8d55df972',
  'rot-alg:d=2:a=-1:b=1:n=58': '7b79c8a4c263a32c084d1933edfbeebcd63901bc4ef0a4f7ba5685d3989b8499',
  'rot-irr:d=2:c=4:n=18': '8c1bdcada35a163937f27920d50f2cc70f697ce40019eb0b08c668f66028d045',
  'rot-irr:d=2:c=4:n=30': 'a6297e79a4d9d010292bc8bfb613c7614078b7324bb54fe9b12278c93406c29c',
  'rot-rat:p=144:q=377:n=8': '926118e05fd52b4836d95f3167def926cee4ca648aa61c4588b591b1d2063b33',
  'rot-rat:p=144:q=377:n=10': '42333bac5bcfaeafa5b48315c34856dce37f7a95ae5e9b3a206f1e43c4252edc',
  'rot-rat:p=144:q=377:n=16': '80b83261b92ce3b83d9666a468657f2b329c628ead72739289582e56c5fa715f',
  'rot-rat:p=144:q=377:n=24': 'f11673e1934d374a39e4f366035527602c728656be326791205921caa55849b9',
  'rot-rat:p=144:q=377:n=64': '7cc86cc9a23aba5635fe0ef9377e04b82c6640326e0c42215599cc14cf872db7',
  'rot-cyc:k=1': 'd7bf683302a542ac9b6dd0186231cf431f6f10153af579324e08d299ec1a15e4',
  'rot-cyc:k=2': 'ca2cf97ac2f5c65c6086a5112e6596bed0dfef77a6567ae7d23e3718f8e8ff77',
  'rot-cyc:k=3': '6fdd070a1ef04d2c8ef34b924761e6f9aec0a2e2eb58fa0166dfcd3c12ede63f',
  'rot-cyc:k=4': 'cdcfcc4d58b37bc61f04fc0285f55698ba846f48e3c8b2e120a13b1960797621',
  'rot-cyc:k=5': '588c2401ad159de9c7ad424539cbb769c808efb52740442a1a76bea6599822a2',
  'rot-cyc:k=6': '55900886ef98494d62e558d8558f68e49c154e216054ca8be22a1622d13e2d41',
  'rot-rat:p=1:q=3:n=6': '017d4e86fb25906716b9c355eb7807e8a6dec72ec8ca711397012ca3144af445',
  'rot-rat:p=1:q=4:n=8': 'b12c57ccf6e0382b7f59b887081fc4e13375e335f9a0790085fe63b48463a466',
  'rot-rat:p=1:q=8:n=16': '0b2f2a33558548e6a85c6d123fef5542323595eb6364e7c4803174c643765088',
  'rot-rat:p=3:q=8:n=6': 'd11063f7170fb246e2afe7e25f4b7cfc8bd82286d62cdda4df43bc32dcfe9e0a',
  'rot-rat:p=3:q=10:n=10': '07f8a5f0285d8f6898564819fda3467778b507cfa9e1e6734e60bdde35d8daff',
  'rot-rat:p=1:q=6:n=4': 'e8ef9e28c52d543de0ea6461bcfdaced6fded807f9b56124939cdf485aebecc5',
  'rot-rat:p=311:q=1009:n=6': '3f057c18b387dd18e101e57672736c7c18f0d67ab9852ef6718fda4c6397941a',
  'iid-fc:n=8': 'f72b15ad0beec78238562b3bec9400d462cd3f3925afd4ba64736ba643a3f7fd',
  'iid-fc:n=12': 'd07d08c4275b1d7d0e6b37e8ffd863039bc929e87a8fa22167eef9595c352002',
}

describe('照合点', () => {
  it('採用案の四件を、一件ずつバイトで再現する', () => {
    for (const [c, expected, table] of POINTS) {
      const r = one(c)
      assert.equal(digest(r), expected, c.label)
      if (table) assert.equal(r.state.table_sha256, table, c.label)
    }
  })

  it('四件を並べた run の results_sha256 と、標準出力の全体', () => {
    const r = run(POINTS.map(([c]) => c))
    assert.equal(r.results_sha256, 'df7867ac6376b7f0a3ba6c8e9ebaa1bbc9d272158790345d0b4b2d30fa3d54e5')
    assert.equal(sha256(r.output), POINTS_STDOUT_SHA256)
    assert.equal(r.exitCode, 0)
  })

  it('登録した探索の31件の results_sha256 と、一件ごとのダイジェスト', () => {
    assert.equal(exploration.length, 31)
    assert.deepEqual(exploration.map((c) => c.label), Object.keys(EXPLORATION_DIGESTS))
    explored().results.forEach((r) => assert.equal(digest(r), EXPLORATION_DIGESTS[r.label], r.label))
    assert.equal(explored().results_sha256, 'e3ff8c3ded032f52b2fa15068e8780998866bd43924a282b9d2ad59715358bf4')
    assert.equal(explored().exitCode, 0)
  })
})

// ---------- 定義（実装の部品を使わない素朴な再計算） ----------

// 有理数 p/q。Φ を、間隔 1/(2q) の格子の区画の中点 (2j+1)/(4q) に置き、
// x_t = 1{((2j+1)+4tp) mod 4q ≥ 2q} を整数だけで計算して、出力の表の全体を作り直す
function naive(p, q, n) {
  const h = n / 2
  const cells = 2 * q
  const reduce = ([a, b]) => {
    const g = ((x, y) => {
      while (y) [x, y] = [y, x % y]
      return x < 0n ? -x : x
    })(a, b)
    return [a / g, b / g]
  }
  const ratio = (a, b) => {
    const [x, y] = reduce([BigInt(a), BigInt(b)])
    return num(x, y)
  }
  const counted = new Map() // 列 → [区画の数, 次が表の区画の数]
  for (let j = 0; j < cells; j++) {
    let x = ''
    for (let t = 0; t <= n; t++) x += (2 * j + 1 + 4 * t * p) % (4 * q) >= 2 * q ? '1' : '0'
    const entry = counted.get(x.slice(0, n)) ?? [0, 0]
    counted.set(x.slice(0, n), entry)
    entry[0]++
    if (x[n] === '1') entry[1]++
  }
  const tables = {}
  const rows = []
  let zeroHistories = 0
  let zeroCells = 0
  for (const history of [...counted.keys()].sort()) {
    const [w, w1] = counted.get(history)
    const x = [...history].map(Number)
    const sum = (list) => list.reduce((a, b) => a + b, 0)
    const T = sum(x)
    const D = Array.from({ length: h }, (_, s) => 2 * sum(x.slice(s, s + h)) - T)
    const Z = D.flatMap((v, s) => (Math.abs(v) <= 1 ? [s] : []))
    const B = x[n - 1]
    let runLength = 0
    for (let t = n - 1; t >= 0 && x[t] === B; t--) runLength++
    const c20 = sum(x.filter((_, t) => t % 2 === 0))
    const keys = {
      none: '',
      face: `B=${B}`,
      count: `c=${T}`,
      count_face: `c=${T}|B=${B}`,
      run: `B=${B}|r=${runLength}`,
      BV: `B=${B}|c20=${c20}|c21=${T - c20}`,
      C: JSON.stringify(D),
      BC: JSON.stringify([B, D]),
      BVC: JSON.stringify([B, c20, T - c20, D]),
      BZ: JSON.stringify([B, Z]),
      BS: JSON.stringify([B, Z[0]]),
      BG: JSON.stringify([B, D.map(Math.sign)]),
      full_history: history,
    }
    for (const k of [1, 2, 3, 5, 8]) if (k <= n) keys[`markov_${k}`] = history.slice(n - k)
    for (const name in keys) {
      const table = (tables[name] ??= new Map())
      const entry = table.get(keys[name]) ?? [0, 0]
      table.set(keys[name], [entry[0] + w, entry[1] + w1])
    }
    if (D.every((v) => v === 0)) {
      zeroHistories++
      zeroCells += w
    }
    rows.push({ B: String(B), D: D.map(String), history, p: ratio(w1, w), w: ratio(w, cells) })
  }
  const predictors = {}
  for (const name in tables) {
    let risk = [0n, 1n] // Σ w1(w−w1)/(w·cells)
    const table = [...tables[name].keys()].sort().map((key) => {
      const [w, w1] = tables[name].get(key)
      risk = reduce([risk[0] * BigInt(w * cells) + BigInt(w1 * (w - w1)) * risk[1], risk[1] * BigInt(w * cells)])
      return { key, p: ratio(w1, w), w: ratio(w, cells) }
    })
    predictors[name] = { brier: num(risk[0], risk[1]), classes: String(table.length) }
    if (!['C', 'BC', 'BVC', 'BZ', 'BS', 'BG', 'full_history'].includes(name)) predictors[name].table = table
  }
  return {
    predictors,
    rows,
    enumeration: {
      classes_BC: predictors.BC.classes,
      classes_C: predictors.C.classes,
      histories: String(rows.length),
      total_probability: num(1),
      zero_histories: String(zeroHistories),
      zero_probability: ratio(zeroCells, cells),
    },
  }
}

describe('定義（素朴な再計算）', () => {
  for (const [p, q, n] of [
    [1, 6, 4],
    [3, 8, 6],
    [3, 10, 10],
    [2, 7, 12],
  ])
    it(`α=${p}/${q}、n=${n} の出力の表の全体が、素朴な再計算と一致する`, () => {
      const r = one(rotation('naive', rat(p, q), n))
      const expected = naive(p, q, n)
      assert.deepEqual(r.predictors, expected.predictors)
      assert.deepEqual(r.state.table, expected.rows)
      assert.deepEqual(r.enumeration, expected.enumeration)
      assert.deepEqual(falseChecks(r), [])
    })

  it('特徴を定義どおりに数える（T が奇数の列の Z_n を含む）', () => {
    const f = features('0001') // 設計の照合点 α=1/6、n=4 の最初の列
    assert.deepEqual([f.T, f.d, f.D, f.e, f.Z, f.sStar], [1n, [-1n, -1n, 1n], [-1n, -1n], [0n, 1n], [0, 1], 0])
    const g = features('0011')
    assert.deepEqual([g.T, g.d, g.Z, g.sStar, g.signs, g.c20, g.c21, g.run, g.B], [2n, [-2n, 0n, 2n], [1], 1, ['-', '0'], 1n, 1n, 2, '1'])
    assert.deepEqual(features('10').D, [1n])
    assert.deepEqual(predictorKeys('0111'), {
      none: '',
      face: 'B=1',
      count: 'c=3',
      count_face: 'c=3|B=1',
      run: 'B=1|r=3',
      markov_1: '1',
      markov_2: '11',
      markov_3: '111',
      BV: 'B=1|c20=1|c21=2',
      C: '-1,1',
      BC: '1|-1,1',
      BVC: '1|1|2|-1,1',
      BZ: '1|0,1',
      BS: '1|0',
      BG: '1|-,+',
      full_history: '0111',
    })
  })

  it('区分の鍵は、違う値を同じ文字列にしない（-1,1 と -11）', () => {
    const seen = new Map()
    for (const history of histories(8)) {
      const f = features(history)
      const key = predictorKeys(history, f).BVC
      const value = JSON.stringify([f.B, String(f.c20), String(f.c21), f.D.map(String)])
      assert.equal(seen.get(key) ?? value, value)
      seen.set(key, value)
    }
  })
})

// ---------- 正常系 ----------

// 提案Bの4.3節の表（値による適用）を、test の側で書き直したもの
function expectedNotApplicable(c, r) {
  const d = BigInt(c.alpha.d)
  const F = field(d)
  const alpha = element(c.alpha)
  const n = BigInt(c.n)
  const h = n / 2n
  const na = []
  const cyclic = d === 1n && alpha.p === 1n && alpha.c % 4n === 0n && n === alpha.c
  const qBeta = alpha.c % 2n === 0n ? alpha.c / 2n : alpha.c
  const horizon = r.minimality.horizon
  if (!cyclic) na.push('cyclic_fingerprint_correspondence', 'cyclic_reproduction')
  if (F.cmp(F.mul(F.int(h), alpha), F.half) > 0) na.push('first_turn_formula')
  if (n > 21n || !/^[0-9]+$/.test(horizon) || BigInt(horizon) > 1024n) na.push('future_laws_brute_force_agrees')
  if (d >= 2n && n > 160n) na.push('future_partition_separates_states')
  if (d >= 2n || h < qBeta) na.push('rational_full_period_dichotomy')
  if (BigInt(r.gap.long_gaps) > 2n) na.push('state_risk_equals_full_history', 'strict_over_run_matches_theorem')
  return na
}

describe('正常系', () => {
  it('登録した探索の31件で、全部の check が true か not_applicable', () => {
    for (const r of explored().results) assert.ok(Object.values(r.checks).every((v) => v === true || v === NA), r.label)
  })

  it('キーの集合と check の個数（回転は16個と23個、負の対照は7個と5個）', () => {
    for (const r of explored().results) {
      const rotationCase = r.family === 'rotation'
      assert.deepEqual(Object.keys(r).sort(), rotationCase ? ROTATION_KEYS : IID_KEYS, r.label)
      assert.deepEqual(Object.keys(r.checks).sort(), rotationCase ? ROTATION_CHECKS : IID_CHECKS, r.label)
    }
    const r = exploredCase('rot-alg:d=5:a=3/2:b=-1/2:n=16')
    assert.deepEqual(Object.keys(r.derived).sort(), ['beta', 'eta', 'h', 'irrational', 'omega', 'q_beta'])
    assert.deepEqual(Object.keys(r.gap).sort(), ['condition', 'long_gaps', 'max_gap', 'points', 'zero_probability'])
    assert.deepEqual(Object.keys(r.enumeration).sort(), ['classes_BC', 'classes_C', 'histories', 'total_probability', 'zero_histories', 'zero_probability'])
    assert.deepEqual(Object.keys(r.state).sort(), ['table', 'table_inline', 'table_sha256'])
    assert.deepEqual(Object.keys(r.closed_forms).sort(), ['classes_BC', 'classes_C', 'face', 'full_history', 'histories'])
    assert.deepEqual(Object.keys(r.minimality), ['horizon'])
    assert.deepEqual(Object.keys(r.predictors).sort(), ['BC', 'BG', 'BS', 'BV', 'BVC', 'BZ', 'C', 'count', 'count_face', 'face', 'full_history', 'markov_1', 'markov_2', 'markov_3', 'markov_5', 'markov_8', 'none', 'run'])
    for (const name of ['C', 'BC', 'BVC', 'BZ', 'BS', 'BG', 'full_history']) assert.deepEqual(Object.keys(r.predictors[name]).sort(), ['brier', 'classes'])
    for (const name of ['none', 'face', 'count', 'count_face', 'run', 'markov_8', 'BV']) assert.deepEqual(Object.keys(r.predictors[name]).sort(), ['brier', 'classes', 'table'])
    assert.deepEqual(r.comparisons.map((x) => x.baseline), ['none', 'face', 'count', 'count_face', 'run', 'markov_1', 'markov_2', 'markov_3', 'markov_5', 'markov_8', 'BV'])
    assert.deepEqual(r.ablation.map((x) => x.name), ['C_after_B', 'V_after_B', 'C_after_BV', 'V_after_BC'])
    assert.deepEqual(r.coarse.map((x) => x.feature), ['BZ', 'BS', 'BG'])
    assert.deepEqual(Object.keys(exploredCase('iid-fc:n=8').predictors).sort(), ['BC', 'BG', 'BS', 'BV', 'BVC', 'BZ', 'C', 'count', 'count_face', 'face', 'full_history', 'markov_1', 'markov_2', 'markov_3', 'markov_5', 'markov_8', 'run'])
  })

  it('not_applicable の集合が、値で決めたものと同じ', () => {
    exploration.forEach((c, i) => {
      if (c.family === 'rotation') assert.deepEqual(notApplicable(explored().results[i]), expectedNotApplicable(c, explored().results[i]), c.label)
    })
  })

  it('比較と除去比較の gap は、方法Eのriskどうしの差', () => {
    for (const r of explored().results.filter((x) => x.family === 'rotation')) {
      const F = field(BigInt(r.alpha.d))
      const value = (x) => F.mk(BigInt(x.a.num) * BigInt(x.b.den), BigInt(x.b.num) * BigInt(x.a.den), BigInt(x.a.den) * BigInt(x.b.den))
      const R = (name) => value(r.predictors[name].brier)
      const same = (entry, x, y) => {
        assert.deepEqual(entry.gap, F.json(F.sub(x, y)), r.label)
        assert.equal(entry.strict, F.cmp(x, y) > 0, r.label)
      }
      for (const entry of r.comparisons) same(entry, R(entry.baseline), R('BC'))
      const [cb, vb, cbv, vbc] = r.ablation
      same(cb, R('face'), R('BC'))
      same(vb, R('face'), R('BV'))
      same(cbv, R('BV'), R('BVC'))
      same(vbc, R('BC'), R('BVC'))
      for (const entry of r.coarse) {
        assert.deepEqual(entry.gap_over_face, F.json(F.sub(R('face'), R(entry.feature))), r.label)
        assert.deepEqual(entry.gap_to_full, F.json(F.sub(R(entry.feature), R('full_history'))), r.label)
        assert.equal(entry.strict_over_face, F.cmp(R('face'), R(entry.feature)) > 0, r.label)
        assert.equal(entry.equals_full, F.cmp(R(entry.feature), R('full_history')) === 0, r.label)
      }
    }
  })
})

// ---------- 境界 ----------

describe('境界', () => {
  it('h=1（n=2）', () => {
    const r = exploredCase('rot-alg:d=5:a=3/2:b=-1/2:n=2')
    assert.equal(r.derived.h, '1')
    assert.deepEqual([r.gap.points, r.gap.long_gaps, r.enumeration.classes_C, r.enumeration.classes_BC], ['2', '2', '3', '4'])
    assert.deepEqual(r.gap.max_gap, num(1, 2))
    assert.deepEqual(r.state.table.map((row) => row.D), [['0'], ['-1'], ['1'], ['0']])
  })

  it('η_h=0（hα が整数）では、特徴は定数で、改善は0', () => {
    for (const [label, points] of [
      ['rot-rat:p=1:q=4:n=8', '4'],
      ['rot-rat:p=1:q=3:n=6', '6'],
      ['rot-rat:p=1:q=8:n=16', '8'],
    ]) {
      const r = exploredCase(label)
      assert.deepEqual([r.derived.eta, r.derived.omega], [num(0), num(0)], label)
      assert.deepEqual([r.gap.points, r.gap.long_gaps, r.gap.condition], [points, points, false], label)
      assert.deepEqual(r.gap.zero_probability, num(1), label)
      assert.deepEqual([r.enumeration.classes_C, r.enumeration.classes_BC], ['1', '2'], label)
      assert.deepEqual(r.predictors.BC.brier, r.predictors.face.brier, label)
      assert.deepEqual(r.ablation[0], { gap: num(0), name: 'C_after_B', strict: false }, label)
      assert.equal(r.checks.strict_over_face_matches_theorem, true, label)
      assert.equal(r.checks.rational_full_period_dichotomy, true, label)
    }
  })

  it('η_h=1/2 では、向かい合う二枚は必ず逆の面', () => {
    const r = exploredCase('rot-rat:p=3:q=10:n=10')
    assert.deepEqual([r.derived.eta, r.derived.omega], [num(1, 2), num(1, 2)])
    assert.deepEqual([r.gap.long_gaps, r.gap.condition, r.checks.cyclic_reproduction], ['0', true, NA])
    for (const { history } of r.state.table) assert.deepEqual(features(history).e, Array.from(history.slice(0, 5), (ch) => (ch === '1' ? -1n : 1n)))
  })

  it('点が重なる条件（h>q_β）では、P_h を集合として数える', () => {
    const r = exploredCase('rot-rat:p=1:q=4:n=8') // h=4、q_β=2
    assert.deepEqual([r.derived.q_beta, r.gap.points, r.enumeration.histories, r.closed_forms.histories], ['2', '4', '4', '4'])
  })

  it('最初の一周の境目（(2h−1)α=1/2）では、すき間が η_h に等しく、長いすき間に数えない', () => {
    const r = exploredCase('rot-rat:p=1:q=6:n=4')
    assert.deepEqual([r.gap.max_gap, r.derived.eta], [num(1, 3), num(1, 3)])
    assert.deepEqual([r.gap.long_gaps, r.gap.condition, r.checks.first_turn_formula, r.checks.arc_rule_matches], ['0', true, true, true])
    assert.equal(r.checks.rational_full_period_dichotomy, NA) // h=2<q_β=3
  })

  it('μ_h=2 では、D_n では列が決まらず、(B,D_n) で決まる', () => {
    const r = exploredCase('rot-rat:p=3:q=8:n=6')
    assert.deepEqual([r.gap.long_gaps, r.enumeration.histories, r.enumeration.classes_C, r.enumeration.classes_BC], ['2', '8', '7', '8'])
    assert.deepEqual([r.checks.state_risk_equals_full_history, r.checks.strict_over_run_matches_theorem], [true, true])
    assert.notDeepEqual(r.predictors.C.brier, r.predictors.full_history.brier)
  })

  it('μ_h≥4 では、(B,D_n) でも列が決まらず、二つの check を適用しない', () => {
    for (const [label, mu, classes, all] of [
      ['rot-alg:d=5:a=3/2:b=-1/2:n=10', '8', '14', '20'],
      ['rot-rat:p=1:q=3:n=6', '6', '2', '6'],
    ]) {
      const r = exploredCase(label)
      assert.deepEqual([r.gap.long_gaps, r.enumeration.classes_BC, r.enumeration.histories], [mu, classes, all], label)
      assert.deepEqual([r.checks.state_risk_equals_full_history, r.checks.strict_over_run_matches_theorem], [NA, NA], label)
    }
  })

  it('1/β が整数なら、n≥2⌊1/β⌋+1 でも、連の長さの基準に対する改善は0', () => {
    const r = one(rotation('inverse-integer', rat(1, 4), 6)) // β=1/2、⌊1/β⌋=2、n=6≥5
    assert.deepEqual([r.gap.long_gaps, r.checks.strict_over_run_matches_theorem], ['0', true])
    assert.deepEqual(r.comparisons[4], { baseline: 'run', gap: num(0), strict: false })
    const strict = exploredCase('rot-alg:d=5:a=3/2:b=-1/2:n=8') // frac(1/β)≠0、n=8≥3
    assert.deepEqual([strict.comparisons[4].baseline, strict.comparisons[4].strict, strict.checks.strict_over_run_matches_theorem], ['run', true, true])
    assert.deepEqual(falseChecks(r), [])
  })

  it('無理数で n>160 では、未来の長さを探さない', () => {
    const r = one(rotation('irrational-162', GOLD, 162))
    assert.equal(r.minimality.horizon, 'not_computed')
    assert.deepEqual([r.checks.future_partition_separates_states, r.checks.future_laws_brute_force_agrees], [NA, NA])
    assert.deepEqual(falseChecks(r), [])
    assert.equal(one(rotation('irrational-160', ROOT2, 160)).checks.future_partition_separates_states, true)
  })

  it('未来の分布の全列挙は、horizon が1024以下のときだけ適用する', () => {
    const at = one(rotation('horizon-1024', rat(1, 1501), 4))
    assert.deepEqual([at.minimality.horizon, at.checks.future_laws_brute_force_agrees, at.checks.future_partition_separates_states], ['1024', true, true])
    const over = one(rotation('horizon-2048', rat(1, 3001), 4))
    assert.deepEqual([over.minimality.horizon, over.checks.future_laws_brute_force_agrees, over.checks.future_partition_separates_states], ['2048', NA, true])
    assert.deepEqual(falseChecks(over), [])
  })

  it('周期ネックレスの check は、ラベルではなく値で適用する', () => {
    const byValue = one(rotation('rot-rat:p=1:q=8:n=8', rat(1, 8), 8))
    assert.deepEqual([byValue.checks.cyclic_reproduction, byValue.checks.cyclic_fingerprint_correspondence], [true, true])
    assert.deepEqual({ ...byValue, label: 'rot-cyc:k=2' }, exploredCase('rot-cyc:k=2'))
    // p=1、n=q でも、q が4の倍数でなければ適用しない。回転数が同じでも、n が違えば適用しない。分子が1でなければ適用しない
    assert.equal(one(rotation('not-cyclic', rat(1, 6), 6)).checks.cyclic_reproduction, NA)
    assert.equal(exploredCase('rot-rat:p=1:q=8:n=16').checks.cyclic_reproduction, NA)
    const numerator = one(rotation('numerator-3', rat(3, 8), 8))
    assert.deepEqual([numerator.checks.cyclic_reproduction, numerator.checks.cyclic_fingerprint_correspondence], [NA, NA])
  })

  it('equals_full は、riskの一致で決める（区分の数の一致ではない）', () => {
    const r = one(rotation('equals-full', rat(3, 10), 8))
    assert.deepEqual([r.predictors.BZ.classes, r.enumeration.histories], ['8', '10'])
    assert.deepEqual(r.coarse[0], { equals_full: true, feature: 'BZ', gap_over_face: num(6, 25), gap_to_full: num(0), strict_over_face: true })
    assert.equal(r.coarse[1].equals_full, false)
  })

  it('状態の表を出力に入れるのは n≤34', () => {
    const inline = exploredCase('rot-alg:d=2:a=-1:b=1:n=34')
    assert.deepEqual([inline.state.table_inline, inline.state.table.length], [true, 68])
    assert.equal(inline.state.table_sha256, digest(inline.state.table))
    const hidden = one(rotation('table-36', ROOT2, 36))
    assert.deepEqual([hidden.state.table_inline, hidden.state.table, hidden.enumeration.histories], [false, [], '72'])
    assert.match(hidden.state.table_sha256, /^[0-9a-f]{64}$/)
    assert.notEqual(hidden.state.table_sha256, sha256('[]'))
  })

  it('markov_k は k≤n のものだけ', () => {
    assert.deepEqual(Object.keys(exploredCase('rot-rat:p=311:q=1009:n=6').predictors).filter((k) => k.startsWith('markov')).sort(), ['markov_1', 'markov_2', 'markov_3', 'markov_5'])
    assert.deepEqual(Object.keys(exploredCase('rot-alg:d=5:a=3/2:b=-1/2:n=2').predictors).filter((k) => k.startsWith('markov')).sort(), ['markov_1', 'markov_2'])
  })
})

// ---------- 不可能な入力 ----------

describe('不可能な入力', () => {
  const good = rotation('ok', rat(1, 6), 4)
  const withN = (n) => ({ ...good, n })
  const withAlpha = (alpha) => ({ ...good, alpha })
  const invalid = {
    'n が奇数': request(withN('3')),
    'n が0': request(withN('0')),
    'n が負': request(withN('-2')),
    'n がJSONの数値': request(withN(4)),
    'n の先頭に0': request(withN('04')),
    'n に符号': request(withN('+4')),
    'n に空白': request(withN(' 4')),
    'n が -0': request(withN('-0')),
    '負の対照の n が奇数': request({ ...iid(4), n: '5' }),
    'α が0': request(withAlpha(rat(0, 1))),
    'α が 1/2': request(withAlpha(rat(1, 2))),
    'α が 1/2 より大きい': request(withAlpha(rat(2, 3))),
    'α が負': request(withAlpha(rat(-1, 6))),
    '無理数の α が 1/2 より大きい': request(withAlpha({ a: frac(0), b: frac(1, 2), d: '2' })),
    'd=1 で b が0でない': request(withAlpha({ a: frac(1, 6), b: frac(1, 100), d: '1' })),
    'd=4': request(withAlpha({ a: frac(-3, 4), b: frac(1, 2), d: '4' })),
    'd=12': request(withAlpha({ a: frac(-3), b: frac(1), d: '12' })),
    'd=2 で b が0': request(withAlpha({ a: frac(1, 6), b: frac(0), d: '2' })),
    'd=0': request(withAlpha({ a: frac(1, 6), b: frac(0), d: '0' })),
    '分母が0': request(withAlpha({ a: frac(1, 0), b: frac(0), d: '1' })),
    '分母が負': request(withAlpha({ a: frac(-1, -6), b: frac(0), d: '1' })),
    '分数に余分なキー': request(withAlpha({ a: { den: '6', num: '1', extra: '0' }, b: frac(0), d: '1' })),
    'alpha に余分なキー': request(withAlpha({ ...rat(1, 6), c: '1' })),
    'family が band': request({ ...good, family: 'band' }),
    'family が unknown_rotation': request({ ...good, family: 'unknown_rotation' }),
    'features つき': request({ ...iid(4), features: 'rotation' }),
    '負の対照に alpha': request({ ...iid(4), alpha: rat(1, 6) }),
    '回転に alpha が無い': request({ family: 'rotation', label: 'x', n: '4', split: 'exploration' }),
    'split が無い': request({ alpha: rat(1, 6), family: 'rotation', label: 'x', n: '4' }),
    'split が知らない値': request({ ...good, split: 'test' }),
    'label の重複': request(good, good),
    'label が空': request({ ...good, label: '' }),
    'label がASCIIでない': request({ ...good, label: 'あ' }),
    'label に制御文字': request({ ...good, label: 'a\tb' }),
    'label が文字列でない': request({ ...good, label: ['x'] }),
    'schemaVersion が "2"': JSON.stringify({ cases: [good], schemaVersion: '2' }),
    'schemaVersion が無い': JSON.stringify({ cases: [good] }),
    '全体に余分なキー': JSON.stringify({ cases: [good], schemaVersion: '1', meta: {} }),
    'cases が配列でない': JSON.stringify({ cases: { 0: good }, schemaVersion: '1' }),
    '条件がオブジェクトでない': JSON.stringify({ cases: ['x'], schemaVersion: '1' }),
    'JSONとして読めない': '{"cases":[',
    '全体が配列': '[]',
  }

  for (const [name, text] of Object.entries(invalid)) it(`${name} は InputError`, () => assert.throws(() => runRequest(text), InputError))

  it('不正な条件が一つでもあれば、計算せず、何も出力しない', () => {
    assert.throws(() => runRequest(request(good, withN('3'))), InputError)
  })

  it('既約でない分数は受け付け、出力の alpha は既約', () => {
    const r = one(rotation('rot-rat:p=1:q=6:n=4', { a: frac(2, 12), b: frac(0, 5), d: '1' }, 4))
    assert.deepEqual(r.alpha, { a: frac(1, 6), b: frac(0), d: '1' })
    assert.equal(digest(r), POINTS[1][1])
    const g = one(rotation('rot-alg:d=5:a=3/2:b=-1/2:n=2', { a: frac(6, 4), b: frac(-3, 6), d: '5' }, 2))
    assert.equal(digest(g), POINTS[2][1])
  })

  it('空の cases は受け付ける', () => {
    assert.deepEqual([run([]).exitCode, run([]).results], [0, []])
  })
})

// ---------- 決定性 ----------

describe('決定性', () => {
  it('同じ入力で、出力のバイトが同じ', () => {
    const cases = [...POINTS.map(([c]) => c), rotation('again', GOLD, 10), iid(8)]
    assert.equal(run(cases).output, run(cases).output)
    const seed = '0123456789abcdef'.repeat(4)
    assert.equal(selectHoldout(seed), selectHoldout(seed))
  })
})

// ---------- 情報の締切 ----------

describe('情報の締切', () => {
  it('特徴の関数は列だけを、すき間の計算は α と h だけを引数にとる', () => {
    assert.equal(features.length, 1)
    assert.equal(predictorKeys.length, 1)
    assert.equal(gapOf.length, 2)
    assert.equal(closedSide.length, 2)
  })

  it('x_n が違っても、特徴は変わらない', () => {
    const F = field(5n)
    const alpha = element(GOLD)
    const seen = new Map()
    let undecided = 0
    for (const { x } of enumerate(F, alpha, 11)) {
      const history = x.slice(0, 10)
      const keys = JSON.stringify(predictorKeys(history))
      const first = seen.get(history)
      if (!first) seen.set(history, { keys, next: x[10] })
      else {
        assert.equal(keys, first.keys)
        if (first.next !== x[10]) undecided++
      }
    }
    assert.equal(seen.size, 20)
    assert.ok(undecided > 0) // 次のコインが決まらない列がある
  })

  it('すき間は、列挙の結果を使わずに、定義どおりの P_h と一致する', () => {
    for (const [alphaJson, h] of [
      [GOLD, 5],
      [GOLD, 8],
      [rat(1, 6), 2],
      [rat(1, 4), 4],
      [rat(3, 8), 3],
      [rat(144, 377), 8],
      [ROOT2, 12],
    ]) {
      const alpha = element(alphaJson)
      const F = field(alpha.d)
      const omega = F.frac(F.mul(F.int(h), alpha))
      const eta = F.cmp(omega, F.half) <= 0 ? omega : F.sub(F.one, omega)
      const gaps = states(F, alpha, h).map(({ lo, hi }) => F.sub(hi, lo)) // 定義どおり、t<h の二点ずつ
      const long = gaps.filter((g) => F.cmp(g, eta) > 0)
      const g = gapOf(alpha, h)
      assert.equal(g.points, BigInt(gaps.length))
      assert.equal(g.longGaps, BigInt(long.length))
      assert.deepEqual(g.maxGap, gaps.reduce((a, b) => (F.cmp(a, b) >= 0 ? a : b)))
      assert.deepEqual(g.zeroProbability, long.reduce((sum, x) => F.add(sum, F.sub(x, eta)), F.zero))
      assert.equal(g.condition, long.length === 0)
    }
  })
})

// ---------- F0 の5の補題 ----------

describe('F0 の5の補題（未来の長さ）', () => {
  const conditions = [
    ['1/6', rat(1, 6), 4],
    ['1/4', rat(1, 4), 4],
    ['3/8', rat(3, 8), 6],
    ['3/10', rat(3, 10), 10],
    ['2/7', rat(2, 7), 12],
    ['(3−√5)/2', GOLD, 2],
    ['(3−√5)/2', GOLD, 6],
    ['(3−√5)/2', GOLD, 10],
    ['√2−1', ROOT2, 8],
  ]
  for (const [name, alphaJson, n] of conditions)
    it(`α=${name}、n=${n}: L=2,4,…,64 の全部で、補題の判定と、未来の分布の全列挙の判定が一致する`, () => {
      const alpha = element(alphaJson)
      const F = field(alpha.d)
      const partition = states(F, alpha, n)
      for (let L = 2; L <= 64; L *= 2) {
        const laws = futureLaws(F, alpha, n, L)
        assert.equal(laws.length, partition.length)
        assert.equal(separates(F, alpha, n, L, partition), new Set(laws).size === laws.length, `L=${L}`)
      }
    })

  it('α=1/6、n=4 は、L=2 では分かれず、L=4 で分かれる', () => {
    const alpha = element(rat(1, 6))
    const F = field(1n)
    const partition = states(F, alpha, 4)
    assert.equal(separates(F, alpha, 4, 2, partition), false)
    assert.equal(separates(F, alpha, 4, 4, partition), true)
    // 状態 0111 と 1110 は、次の二枚がどちらも 00
    assert.deepEqual(futureLaws(F, alpha, 4, 2).filter((law) => law === '00:1,0,1').length, 2)
  })

  it('horizon の値（提案の値）', () => {
    const horizon = (label) => exploredCase(label).minimality.horizon
    assert.deepEqual(['rot-cyc:k=1', 'rot-rat:p=1:q=6:n=4'].map(horizon), ['2', '4'])
    assert.deepEqual([2, 8, 10, 16].map((n) => horizon(`rot-alg:d=5:a=3/2:b=-1/2:n=${n}`)), ['2', '4', '16', '16'])
  })
})

// ---------- 進め方の照合（実装Bは、閉じた式との一致） ----------

describe('進め方の照合（閉じた式との一致）', () => {
  it('R_H(n) の二倍の円の式が、もとの円の F0 の4（2ab/(a+b)）と、方法Eの値に一致する', () => {
    for (const [alphaJson, n] of [
      [GOLD, 2],
      [GOLD, 10],
      [GOLD, 24],
      [ROOT2, 8],
      [rat(1, 6), 4],
      [rat(3, 8), 6],
      [rat(311, 1009), 6],
      [rat(144, 377), 16],
      [rat(2, 7), 4],
    ]) {
      const alpha = element(alphaJson)
      const F = field(alpha.d)
      const c = F.frac(F.sub(F.zero, F.mul(F.int(n), alpha)))
      const points = cuts(F, alpha, 0, n)
      let expected = F.zero
      if (!points.some((x) => F.eq(x, c))) {
        const below = points.filter((x) => F.cmp(x, c) < 0).at(-1)
        const above = points.find((x) => F.cmp(x, c) > 0) ?? F.one
        const a = F.sub(c, below)
        const b = F.sub(above, c)
        expected = F.div(F.mul(F.mul(F.int(2), a), b), F.add(a, b))
      }
      assert.deepEqual(closedSide(alpha, n).fullHistory, expected)
      assert.deepEqual(one(rotation('closed', alphaJson, n)).predictors.full_history.brier, F.json(expected))
    }
  })

  it('窓ごとに数えた偏りが、累積和の差から作った偏りと一致する', () => {
    for (const history of histories(8)) {
      const x = [...history].map(Number)
      const prefix = [0]
      for (const v of x) prefix.push(prefix.at(-1) + v)
      assert.deepEqual(features(history).d, [0, 1, 2, 3, 4].map((s) => BigInt(2 * (prefix[s + 4] - prefix[s]) - prefix[8])))
    }
  })

  it('全部の区画で中点から作った列が、区画の左端から作った列と同じ', () => {
    for (const [alphaJson, len] of [
      [GOLD, 11],
      [rat(1, 6), 5],
      [rat(3, 10), 11],
    ]) {
      const alpha = element(alphaJson)
      const F = field(alpha.d)
      const cells = enumerate(F, alpha, len)
      assert.deepEqual(cells.reduce((sum, c) => F.add(sum, F.sub(c.hi, c.lo)), F.zero), F.one)
      for (const { lo, mid, hi, x } of cells) {
        assert.ok(F.cmp(lo, mid) < 0 && F.cmp(mid, hi) < 0)
        let atLeft = ''
        for (let t = 0; t < len; t++) atLeft += F.cmp(F.frac(F.add(lo, F.mul(F.int(t), alpha))), F.half) >= 0 ? '1' : '0'
        assert.equal(x, atLeft)
      }
    }
  })
})

// ---------- 負の対照 ----------

describe('負の対照', () => {
  it('n=4 の区分の数（提案の値）と、五つの check', () => {
    const r = one(iid(4))
    assert.equal(r.atoms, '32')
    const classes = Object.fromEntries(Object.entries(r.predictors).map(([name, p]) => [name, p.classes]))
    assert.deepEqual(classes, { face: '2', count: '5', count_face: '8', run: '8', markov_1: '2', markov_2: '4', markov_3: '8', BV: '12', C: '9', BC: '12', BVC: '16', BZ: '6', BS: '4', BG: '12', full_history: '16' })
    assert.deepEqual(r.checks, { all_prefixes_kept: true, every_bucket_exactly_half: true, every_risk_is_quarter: true, iid_class_counts_match: true, necklace_bisection_exists: true })
    for (const p of Object.values(r.predictors)) assert.deepEqual([p.all_half, p.brier], [true, frac(1, 4)])
  })

  it('C の区分は 3^h、BC は 4·3^(h−1)（n=4,8,10,12）', () => {
    const expected = { 4: ['9', '12'], 8: ['81', '108'], 10: ['243', '324'], 12: ['729', '972'] }
    for (const n of [4, 8, 10, 12]) {
      const r = n === 8 || n === 12 ? exploredCase(`iid-fc:n=${n}`) : one(iid(n))
      assert.deepEqual([r.predictors.C.classes, r.predictors.BC.classes], expected[n], `n=${n}`)
      assert.equal(r.atoms, String(2 ** (n + 1)))
      assert.deepEqual(falseChecks(r), [])
    }
  })

  it('特徴に x_n を混ぜると、every_bucket_exactly_half が false になる', () => {
    const n = 4
    const count = (keysOf) => {
      const tables = {}
      let atoms = 0n
      for (const history of histories(n))
        for (const next of [0n, 1n]) {
          atoms++
          tally(tables, keysOf(history, next), 1n, next, (x, y) => x + y)
        }
      return { atoms, tables }
    }
    const withoutNone = ({ none, ...keys }) => keys
    const clean = count((history) => withoutNone(predictorKeys(history)))
    assert.deepEqual(iidPredictors(clean), one(iid(n)).predictors)
    assert.equal(iidChecks(n, clean, iidPredictors(clean), true).every_bucket_exactly_half, true)
    // x_1..x_n の特徴（x_n を見ている）
    const leaky = count((history, next) => withoutNone(predictorKeys(history.slice(1) + String(next))))
    const checks = iidChecks(n, leaky, iidPredictors(leaky), true)
    assert.equal(checks.every_bucket_exactly_half, false)
    assert.equal(checks.every_risk_is_quarter, false)
    assert.equal(checks.all_prefixes_kept, true)
  })

  it('全ての二値列で Z_n は空でなく、T が偶数なら公平な切れ目がある（n=4,8,10）', () => {
    for (const n of [4, 8, 10])
      for (const history of histories(n)) {
        const f = features(history)
        assert.ok(f.Z.length > 0)
        if (f.T % 2n === 0n) assert.ok(f.D.includes(0n))
        else assert.ok(f.D.every((v) => v % 2n !== 0n))
      }
  })
})

// ---------- 証明済みの値 ----------

describe('証明済みの値', () => {
  for (let k = 1; k <= 6; k++)
    it(`周期ネックレス k=${k}: riskの式と、公平な切れ目の位置が切断指紋 (k−φ) mod 2k に一致する`, () => {
      const r = exploredCase(`rot-cyc:k=${k}`)
      assert.deepEqual([r.checks.cyclic_reproduction, r.checks.cyclic_fingerprint_correspondence], [true, true])
      assert.equal(r.enumeration.histories, String(4 * k))
      assert.equal(gcd(BigInt(2 * k - 1), BigInt(4 * k * k)), 1n)
      assert.deepEqual(r.predictors.face.brier, num(2 * k - 1, 4 * k * k))
      for (const name of ['BZ', 'BS', 'C', 'BC', 'run', 'full_history']) assert.deepEqual(r.predictors[name].brier, num(0), name)
      assert.deepEqual(r.predictors.BV.brier, r.predictors.face.brier)
      assert.deepEqual([r.derived.eta, r.gap.condition], [num(1, 2), true])
      const F = field(1n)
      const alpha = element(rat(1, 4 * k))
      const positions = new Set()
      for (const { lo, x } of enumerate(F, alpha, 4 * k)) {
        const phi = Number(F.floor(F.mul(F.int(4 * k), lo))) // φ=⌊4kΦ⌋
        const f = features(x)
        assert.deepEqual(f.Z, [(((k - phi) % (2 * k)) + 2 * k) % (2 * k)])
        assert.equal(f.T, BigInt(2 * k))
        positions.add(`${x.at(-1)}|${f.sStar}`)
      }
      assert.equal(positions.size, 4 * k) // 現在の面と公平な切れ目の位置で、列が決まる
    })
})

// ---------- check が形だけでないこと ----------

describe('check が形だけでないこと', () => {
  it('閉じた式に別の α を渡すと、四つの check が false になる', () => {
    // α=3/8、n=6 に、α=2/7 の閉じた式。face は 12/49（もとは 3/16）、列の全体は 1/14（もとは 0）、
    // 長いすき間は 4（もとは 2）、全部0の確率は 2/7（もとは 1/4）
    const other = closedSide(element(rat(2, 7)), 6)
    assert.deepEqual([other.face, other.fullHistory, other.gap.longGaps, other.gap.zeroProbability, other.classesC], [
      { p: 12n, q: 0n, c: 49n },
      { p: 1n, q: 0n, c: 14n },
      4n,
      { p: 2n, q: 0n, c: 7n },
      9n,
    ])
    const r = one(rotation('tampered', rat(3, 8), 6), { closedAlpha: element(rat(2, 7)) })
    for (const name of ['face_risk_closed_form', 'full_history_risk_closed_form', 'zero_probability_closed_form', 'class_counts_match']) assert.equal(r.checks[name], false, name)
    for (const name of ['arc_rule_matches', 'nonzero_bias_determines_history', 'bias_definition_consistent', 'total_probability_is_one']) assert.equal(r.checks[name], true, name)
    assert.deepEqual(falseChecks(one(rotation('tampered', rat(3, 8), 6))), [])
  })

  it('gap を h+1 で計算すると、zero_probability_closed_form が false になる', () => {
    const r = one(rotation('gap', GOLD, 8), { gapH: 5 })
    assert.deepEqual([r.gap.long_gaps, r.gap.zero_probability], ['8', num(36, 1, -16)])
    assert.equal(r.checks.zero_probability_closed_form, false)
    assert.equal(r.checks.gap_condition_matches_bijection, false)
    assert.equal(exploredCase('rot-alg:d=5:a=3/2:b=-1/2:n=8').checks.zero_probability_closed_form, true)
  })

  it('弧の規則に、A+ と A− を入れ替えて渡すと、arc_rule_matches が false になる', () => {
    for (const c of [rotation('swap', rat(1, 6), 4), rotation('swap', GOLD, 10), rotation('swap', rat(3, 10), 10)]) {
      assert.equal(one(c, { swapArcs: true }).checks.arc_rule_matches, false)
      assert.equal(one(c).checks.arc_rule_matches, true)
    }
    // η_h=0 では弧が空で、入れ替えても同じ
    assert.equal(one(rotation('swap', rat(1, 4), 8), { swapArcs: true }).checks.arc_rule_matches, true)
  })

  it('探す範囲が足りないと、future_partition_separates_states が false になる', () => {
    const r = one(rotation('short', rat(1, 6), 4), { maxHorizon: 2 })
    assert.deepEqual([r.minimality.horizon, r.checks.future_partition_separates_states, r.checks.future_laws_brute_force_agrees], ['not_found', false, NA])
  })
})

// ---------- check の無い命題 ----------

// F9 の対応を、実装の部品を使わずに、一つの列について調べる
function fingerprintNaive(history) {
  const n = history.length
  const k = n / 4
  const x = [...history].map(Number)
  const ones = (start, wrap) => Array.from({ length: 2 * k }, (_, i) => x[wrap ? (start + i) % n : start + i]).reduce((a, b) => a + b, 0)
  const T = ones(0, false) + ones(2 * k, false)
  const Z = Array.from({ length: 2 * k }, (_, s) => s).filter((s) => Math.abs(2 * ones(s, false) - T) <= 1)
  const starts = Array.from({ length: n }, (_, u) => u).filter((u) => ones(u, true) === k)
  return Z.length === 1 && starts.length === 2 && starts.every((u) => u % (2 * k) === Z[0]) && x.slice(0, 2 * k).every((v, s) => x[s + 2 * k] - v === 1 - 2 * v)
}

describe('check の無い命題', () => {
  it('F1 の6: 全ての二値列で 2s*≥|d(0)|−1（n=4,8,10,12）', () => {
    for (const n of [4, 8, 10, 12])
      for (const history of histories(n)) {
        const f = features(history)
        const d0 = f.D[0] < 0n ? -f.D[0] : f.D[0]
        assert.ok(2n * BigInt(f.sStar) >= d0 - 1n, history)
      }
  })

  it('F9 の対応の判定は、全ての二値列（n=4,8）で素朴な判定と同じで、族の外の列を通さない', () => {
    for (const n of [4, 8]) {
      const passing = histories(n).filter((history) => {
        assert.equal(fingerprintHolds(history), fingerprintNaive(history), history)
        return fingerprintHolds(history)
      })
      // 通るのは、0^{2k}1^{2k} を回した 4k 個の列だけ
      assert.deepEqual(passing, Array.from({ length: n }, (_, i) => ('0'.repeat(n / 2) + '1'.repeat(n / 2)).repeat(2).slice(i, i + n)).sort())
    }
    assert.equal(fingerprintHolds('0101'), false) // Z_n が二つの位置
    // Z_n は一つの位置（s=2）で、円環の公平な窓も二つで位置が合うが、向かい合う二枚が逆の面でない
    assert.deepEqual([features('00010111').Z, fingerprintHolds('00010111')], [[2], false])
  })

  it('F1 の5: 全てのコインを反転すると、D_n は符号が変わり、Z_n と s* は変わらない', () => {
    for (const history of histories(10)) {
      const f = features(history)
      const g = features(complement(history))
      assert.deepEqual(g.D, f.D.map((v) => -v))
      assert.deepEqual([g.Z, g.sStar], [f.Z, f.sStar])
    }
  })

  it('F4 の6: μ_h=0 なら η_h≥1/(2h)', () => {
    const alphas = [GOLD, ROOT2, rat(1, 6), rat(3, 8), rat(3, 10), rat(2, 7), rat(1, 3), rat(1, 4), rat(144, 377)]
    let satisfied = 0
    for (const alphaJson of alphas) {
      const alpha = element(alphaJson)
      const F = field(alpha.d)
      for (let h = 1; h <= 32; h++) {
        const side = closedSide(alpha, 2 * h)
        if (side.gap.longGaps !== 0n) continue
        satisfied++
        assert.ok(F.cmp(F.mul(F.int(2 * h), side.eta), F.one) >= 0)
      }
    }
    assert.ok(satisfied > 100)
  })
})

// ---------- 導き直した値（Design Contract の15節と、二つの提案の値） ----------

describe('導き直した値', () => {
  const brier = (r, name) => r.predictors[name].brier

  it('α=(3−√5)/2、n=10', () => {
    const r = exploredCase('rot-alg:d=5:a=3/2:b=-1/2:n=10')
    assert.deepEqual([r.enumeration.histories, r.enumeration.zero_histories, r.enumeration.classes_C, r.enumeration.classes_BC, r.gap.long_gaps], ['20', '8', '13', '14', '8'])
    assert.deepEqual(r.enumeration.zero_probability, num(36, 1, -16))
    assert.deepEqual(brier(r, 'face'), num(-11, 1, 5))
    assert.deepEqual(brier(r, 'BV'), num(3, 2, -3, 5))
    assert.deepEqual(brier(r, 'BC'), num(23, 1, -41, 4))
    assert.deepEqual(brier(r, 'BVC'), num(83, 4, -37, 4))
    assert.deepEqual(brier(r, 'full_history'), num(65, 4, -29, 4))
    assert.deepEqual(r.ablation[3], { gap: num(9, 4, -1), name: 'V_after_BC', strict: true }) // μ_h≥4 では、V が (B,D_n) の後でも足す
  })

  it('α=(3−√5)/2: n=2 では D_n だけの予測が現在の面より悪い。R(B,D_n) は n について単調でない', () => {
    const r2 = exploredCase('rot-alg:d=5:a=3/2:b=-1/2:n=2')
    assert.deepEqual(brier(r2, 'C'), num(-17, 4, 2))
    const F = field(5n)
    assert.equal(F.cmp(F.mk(-17n, 8n, 4n), F.mk(-11n, 5n, 1n)), 1)
    assert.deepEqual(brier(exploredCase('rot-alg:d=5:a=3/2:b=-1/2:n=8'), 'BC'), num(47, 1, -21))
    assert.deepEqual(brier(exploredCase('rot-alg:d=5:a=3/2:b=-1/2:n=16'), 'BC'), num(-1501, 71, 673, 71))
    assert.equal(F.cmp(F.mk(92n, -41n, 4n), F.mk(47n, -21n, 1n)), 1) // n=10 は n=8 より大きい
    assert.equal(F.cmp(F.mk(-1501n, 673n, 71n), F.mk(47n, -21n, 1n)), 1) // n=16 も n=8 より大きい
  })

  it('α=(3−√5)/2 と √2−1 で、すき間の条件を満たさない h（h≤64）', () => {
    const failing = (alphaJson) => {
      const alpha = element(alphaJson)
      const out = []
      for (let h = 1; h <= 64; h++) {
        const g = gapOf(alpha, h)
        if (!g.condition) out.push([h, Number(g.longGaps)])
      }
      return out
    }
    assert.deepEqual(failing(GOLD), [[1, 2], [2, 2], [3, 2], [5, 8], [8, 8], [13, 8], [21, 34], [34, 34], [55, 34]])
    assert.deepEqual(failing(ROOT2).map(([h]) => h), [1, 2, 3, 5, 12, 17, 29])
  })

  it('α=3/8、n=6', () => {
    const r = exploredCase('rot-rat:p=3:q=8:n=6')
    assert.deepEqual(r.state.table.map((row) => row.w), Array(8).fill(num(1, 8)))
    for (const { history } of r.state.table) assert.deepEqual(features(history).Z, [0, 1, 2])
    for (const name of ['face', 'BZ', 'BS']) assert.deepEqual(brier(r, name), num(3, 16), name)
    assert.deepEqual(brier(r, 'C'), num(1, 16))
    for (const name of ['BC', 'BV', 'full_history']) assert.deepEqual(brier(r, name), num(0), name)
    assert.deepEqual(r.ablation[2], { gap: num(0), name: 'C_after_BV', strict: false }) // (B,V) の後で C が足す分は0
  })

  it('α=311/1009、n=6', () => {
    const r = exploredCase('rot-rat:p=311:q=1009:n=6')
    assert.equal(r.gap.long_gaps, '6')
    for (const name of ['face', 'BZ', 'BS']) assert.deepEqual(brier(r, name), num(240714, 1018081), name)
    assert.deepEqual(brier(r, 'BC'), num(74730, 557977))
    assert.deepEqual(brier(r, 'C'), num(553, 4036))
    assert.deepEqual(brier(r, 'full_history'), num(12616, 237115))
    assert.deepEqual(r.coarse.map((x) => x.strict_over_face), [false, false, true])
  })

  it('α=144/377: n=2、4、16', () => {
    const r2 = one(rotation('144/377:2', rat(144, 377), 2))
    assert.deepEqual([brier(r2, 'BC'), brier(r2, 'C')], [num(17711, 108576), num(24119, 108576)])
    const r4 = one(rotation('144/377:4', rat(144, 377), 4))
    assert.deepEqual([brier(r4, 'BC'), brier(r4, 'BZ')], [num(1869, 41470), num(17711, 108576)])
    const r16 = exploredCase('rot-rat:p=144:q=377:n=16')
    assert.deepEqual([r16.enumeration.histories, r16.enumeration.zero_histories, r16.enumeration.classes_C, r16.enumeration.classes_BC], ['32', '8', '25', '26'])
  })

  it('α=1/6、n=4（最初の一周の境目）', () => {
    const r = exploredCase('rot-rat:p=1:q=6:n=4')
    assert.deepEqual([r.gap.long_gaps, r.enumeration.histories], ['0', '6'])
    assert.deepEqual([brier(r, 'BC'), brier(r, 'full_history'), brier(r, 'BZ'), brier(r, 'face')], [num(0), num(0), num(1, 6), num(2, 9)])
    assert.deepEqual(r.ablation[2], { gap: num(0), name: 'C_after_BV', strict: false })
  })

  it('α=1/4、n=8 と α=1/8、n=16 では、D_n は定数で、BC は face に等しく、run と列の全体は0', () => {
    for (const [label, face] of [
      ['rot-rat:p=1:q=4:n=8', num(1, 4)],
      ['rot-rat:p=1:q=8:n=16', num(3, 16)],
    ]) {
      const r = exploredCase(label)
      assert.deepEqual([brier(r, 'BC'), brier(r, 'face'), brier(r, 'run'), brier(r, 'full_history')], [face, face, num(0), num(0)], label)
      assert.equal(r.enumeration.classes_C, '1', label)
    }
  })

  it('α=1/3、n=6 では、(B,V) と連の長さの基準が (B,D_n) より良い', () => {
    const r = exploredCase('rot-rat:p=1:q=3:n=6')
    assert.deepEqual([brier(r, 'BC'), brier(r, 'BV'), brier(r, 'run'), brier(r, 'full_history')], [num(2, 9), num(1, 6), num(1, 6), num(0)])
    const byName = Object.fromEntries(r.comparisons.map((x) => [x.baseline, x]))
    assert.deepEqual([byName.run, byName.BV], [{ baseline: 'run', gap: num(-1, 18), strict: false }, { baseline: 'BV', gap: num(-1, 18), strict: false }])
  })
})

// ---------- 並び ----------

describe('並び', () => {
  const r = () => one(rotation('order', rat(1, 99), 20))

  it('表の行は key のバイトの昇順で、数としては並べない', () => {
    const table = (name) => r().predictors[name].table.map((row) => row.key)
    assert.deepEqual(table('count'), ['c=0', 'c=1', 'c=10', 'c=11', 'c=12', 'c=13', 'c=14', 'c=15', 'c=16', 'c=17', 'c=18', 'c=19', 'c=2', 'c=20', 'c=3', 'c=4', 'c=5', 'c=6', 'c=7', 'c=8', 'c=9'])
    assert.deepEqual(table('run').slice(0, 4), ['B=0|r=1', 'B=0|r=10', 'B=0|r=11', 'B=0|r=12'])
    assert.deepEqual(table('run').slice(11, 14), ['B=0|r=2', 'B=0|r=20', 'B=0|r=3'])
    assert.deepEqual(table('BV').slice(0, 3), ['B=0|c20=0|c21=0', 'B=0|c20=10|c21=9', 'B=0|c20=1|c21=0'])
    for (const name of ['count', 'count_face', 'run', 'markov_8', 'BV']) assert.deepEqual(table(name), [...table(name)].sort(), name)
  })

  it('状態の表は history の昇順で、D の負の要素は "-1" と書く', () => {
    const table = r().state.table
    assert.deepEqual(table.map((row) => row.history), table.map((row) => row.history).sort())
    assert.equal(table[0].history, '0'.repeat(20))
    assert.deepEqual(table[1], { B: '1', D: Array(10).fill('-1'), history: `${'0'.repeat(19)}1`, p: table[1].p, w: num(1, 99) })
    assert.deepEqual(Object.keys(table[1]), ['B', 'D', 'history', 'p', 'w'])
  })
})

// ---------- select-holdout ----------

describe('select-holdout', () => {
  const strata = holdoutStrata()
  const ZERO = '0'.repeat(64)

  it('層の順、件数、候補の数（採用案の「設計の変更」の後の数）', () => {
    assert.deepEqual(strata.map(([name, count, candidates]) => [name, count, candidates.length]), [
      ['fc-irr-first-false', 2, 301],
      ['fc-irr-first-true', 2, 484],
      ['fc-irr-small', 3, 10994],
      ['fc-irr-medium', 3, 18239],
      ['fc-irr-large', 2, 45599],
      ['fc-cyc', 2, 91],
      ['fc-rat-const', 2, 20309],
      ['fc-rat-full', 3, 28425],
      ['fc-rat-short', 2, 24392],
      ['iid-fc', 1, 2],
    ])
    assert.equal(strata.reduce((sum, [, count]) => sum + count, 0), 22)
  })

  it('ラベルは148,836個とも違い、登録した91件と重ならず、除いた八件を含まない', () => {
    const all = strata.flatMap(([, , candidates]) => candidates)
    const labels = new Set(all.map((c) => c.label))
    assert.equal(all.length, 148836)
    assert.equal(labels.size, 148836)
    assert.equal(registered.cases.length, 91)
    for (const c of registered.cases) assert.ok(!labels.has(c.label), c.label)
    const conditions = new Set(all.map((c) => canonical({ alpha: c.alpha ?? {}, n: c.n })))
    assert.equal(conditions.size, 148836)
    for (const c of registered.cases) assert.ok(!conditions.has(canonical({ alpha: c.alpha ?? {}, n: c.n })), c.label)
    for (const label of ['rot-irr:d=95:c=4:n=42', 'rot-irr:d=34:c=5:n=78', 'rot-irr:d=149:c=3:n=314', 'rot-rat:p=1:q=192:n=48', 'rot-rat:p=1:q=192:n=94', 'rot-rat:p=1:q=192:n=194', 'rot-rat:p=1:q=192:n=384', 'rot-rat:p=1:q=192:n=386'])
      assert.ok(!labels.has(label), label)
    for (const label of ['rot-irr:d=95:c=4:n=44', 'rot-rat:p=1:q=188:n=190', 'rot-rat:p=5:q=192:n=384', 'rot-cyc:k=100', 'rot-cyc:k=199', 'iid-fc:n=18', 'iid-fc:n=20']) assert.ok(labels.has(label), label)
    for (const label of ['rot-cyc:k=104', 'rot-cyc:k=116', 'rot-cyc:k=184', 'rot-rat:p=1:q=188:n=188', 'rot-rat:p=1:q=100:n=100', 'rot-irr:d=14:c=2:n=20', 'rot-irr:d=12:c=2:n=20', 'rot-irr:d=10:c=2:n=21'])
      assert.ok(!labels.has(label), label)
  })

  it('(d,c) の族は380組で、観測の数は層の範囲に入る偶数（条件は計算しない。ラベルだけを見る）', () => {
    const pairs = (index) => new Set(strata[index][2].map((c) => c.label.replace(/:n=.*/, '')))
    const ns = (index) => [...new Set(strata[index][2].map((c) => Number(c.n)))].sort((a, b) => a - b)
    const evens = (from, to) => Array.from({ length: (to - from) / 2 + 1 }, (_, i) => from + 2 * i)
    assert.equal(pairs(3).size, 380)
    assert.equal(pairs(4).size, 380)
    assert.deepEqual(ns(0), evens(4, 10)) // α≥1/20 なので、(n−1)α<1/2 は n≤10
    assert.deepEqual(ns(1), evens(4, 18)) // nα<1 は n≤18
    assert.deepEqual([ns(2)[0], ns(2).at(-1)], [4, 64])
    assert.deepEqual(ns(3), evens(66, 160))
    assert.deepEqual(ns(4), evens(162, 400))
    // n=4..64 の偶数31通りは、最初の三つの層に、ちょうど一度ずつ入る（除いた一件を足して 380×31）
    assert.equal(strata[0][2].length + strata[1][2].length + strata[2][2].length + 1, 380 * 31)
    assert.equal(new Set([0, 1, 2].flatMap((index) => strata[index][2].map((c) => c.label))).size + 1, 380 * 31)
  })

  it('有理数の層の観測の数', () => {
    const ns = (index, p, q) => strata[index][2].filter((c) => c.label.startsWith(`rot-rat:p=${p}:q=${q}:`)).map((c) => Number(c.n))
    assert.deepEqual([ns(6, 3, 100), ns(7, 3, 100), ns(8, 3, 100)], [[200], [100, 102, 202], [24, 48]])
    assert.deepEqual([ns(6, 2, 101), ns(7, 2, 101), ns(8, 2, 101)], [[202, 404], [204, 206], [100, 200]])
    assert.deepEqual(ns(7, 1, 100), [102, 202]) // 「p=1、q が4の倍数、n=q」は周期ネックレスの条件なので除く
    assert.deepEqual(ns(7, 1, 102), [102, 104, 206])
    assert.deepEqual([ns(6, 1, 192), ns(7, 1, 192), ns(8, 1, 192)], [[], [], []])
    assert.deepEqual(strata[5][2].find((c) => c.label === 'rot-cyc:k=150'), { alpha: rat(1, 600), family: 'rotation', label: 'rot-cyc:k=150', n: '600', split: 'holdout' })
    assert.deepEqual(strata[0][2][0].alpha, { a: frac(-3, 2), b: frac(1, 2), d: '10' })
  })

  it('でたらめな種二つでの標準出力（採用案の値）', () => {
    assert.equal(sha256(selectHoldout(ZERO)), '0ea8e5085062914015b8368bc43811b65c256e0f5769d073655f902c2eb1722e')
    assert.equal(sha256(selectHoldout('f'.repeat(64))), '33cd96ee9b0676a466dfa32d7e9403e8c019fb4d3a8eccac51474f63b5dffed0')
  })

  it('出力は22件で、層の中はハッシュの昇順。そのまま run の入力になる（選ばれた条件は計算しない）', () => {
    const output = selectHoldout(ZERO)
    assert.ok(output.endsWith('}\n') && !output.endsWith('\n\n'))
    const doc = JSON.parse(output)
    assert.deepEqual(Object.keys(doc), ['cases', 'schemaVersion'])
    assert.equal(doc.cases.length, 22)
    assert.equal(parseRequest(output).length, 22)
    let offset = 0
    for (const [name, count, candidates] of strata) {
      const picked = doc.cases.slice(offset, offset + count)
      offset += count
      const hashes = picked.map((c) => sha256(`${ZERO}:${c.label}`))
      assert.deepEqual(hashes, [...hashes].sort(), name)
      const labels = new Set(candidates.map((c) => c.label))
      const smallest = candidates.map((c) => sha256(`${ZERO}:${c.label}`)).sort()
      assert.deepEqual(hashes, smallest.slice(0, count), name)
      for (const c of picked) {
        assert.ok(labels.has(c.label), name)
        assert.equal(c.split, 'holdout')
        assert.deepEqual(Object.keys(c), c.family === 'rotation' ? ['alpha', 'family', 'label', 'n', 'split'] : ['family', 'label', 'n', 'split'])
      }
    }
  })
})

// ---------- コマンド ----------

describe('コマンド', () => {
  const dir = mkdtempSync(join(tmpdir(), 'fair-cut-nuts-theorem-'))
  after(() => rmSync(dir, { recursive: true, force: true }))
  const file = (name, text) => {
    const path = join(dir, name)
    writeFileSync(path, text)
    return path
  }
  const node = (...args) => spawnSync(process.execPath, [SCRIPT, ...args], { encoding: 'utf8', maxBuffer: 1 << 28 })
  const pointsPath = file('points.json', request(...POINTS.map(([c]) => c)))
  const badPath = file('bad.json', request(rotation('odd', rat(1, 6), 3)))

  it('run は、終了コード0で、正規のJSONと改行一つを標準出力へ書く', () => {
    const r = node('run', '--request', pointsPath)
    assert.deepEqual([r.status, r.stderr], [0, ''])
    assert.equal(sha256(r.stdout), POINTS_STDOUT_SHA256)
    assert.deepEqual(cli(['run', '--request', pointsPath]), { stdout: r.stdout, stderr: '', exitCode: 0 })
  })

  it('不正な入力は、終了コード2で、標準出力に何も書かず、標準エラーに一行', () => {
    const cases = [
      ['run', '--request', badPath],
      ['run', '--request', join(dir, 'missing.json')],
      ['run', '--request', file('broken.json', '{"cases":[')],
      ['run', '--request', pointsPath, 'extra'],
      ['run', '--input', pointsPath],
      ['run'],
      ['check-artifact', '--request', pointsPath],
      [],
      ['select-holdout', '--seed', 'F'.repeat(64)],
      ['select-holdout', '--seed', '0'.repeat(63)],
      ['select-holdout', '--seed'],
      ['select-holdout', '--seed', '0'.repeat(64), 'extra'],
    ]
    for (const args of cases) {
      const r = node(...args)
      assert.deepEqual([r.status, r.stdout], [2, ''], args.join(' '))
      assert.match(r.stderr, /^fair_cut_nuts_theorem: [^\n]+\n$/, args.join(' '))
      assert.deepEqual(cli(args), { stdout: '', stderr: r.stderr, exitCode: 2 })
    }
  })

  it('終了コード1: false の check があれば、出力を全部書いて1を返す（探す範囲を2にした α=1/6、n=4）', () => {
    const path = file('sixth.json', request(POINTS[1][0], POINTS[0][0]))
    const r = cli(['run', '--request', path], { maxHorizon: 2 })
    assert.deepEqual([r.exitCode, r.stderr], [1, ''])
    const doc = JSON.parse(r.stdout)
    assert.equal(r.stdout, `${canonical(doc)}\n`)
    assert.equal(doc.results_sha256, digest(doc.results))
    assert.equal(doc.results.length, 2)
    const [sixth, cyclic] = doc.results
    assert.deepEqual([sixth.minimality.horizon, sixth.checks.future_partition_separates_states, sixth.checks.future_laws_brute_force_agrees], ['not_found', false, NA])
    assert.deepEqual(falseChecks(sixth), ['future_partition_separates_states'])
    assert.deepEqual({ ...sixth, minimality: { horizon: '4' }, checks: { ...sixth.checks, future_partition_separates_states: true, future_laws_brute_force_agrees: true } }, one(POINTS[1][0]))
    assert.equal(digest(cyclic), POINTS[0][1]) // horizon が2の条件は、範囲が2でも見つかる
  })

  it('終了コード1: 既定の範囲（65536）で見つからない条件は、コマンドでも1を返す', () => {
    // 回転が遅く、未来の区切りが、隣り合う細い状態の組に届かない（登録にも候補にも照合にも無い回転数）
    const path = file('slow.json', request(rotation('slow', rat(1, 150001), 4)))
    const r = node('run', '--request', path)
    assert.deepEqual([r.status, r.stderr], [1, ''])
    const doc = JSON.parse(r.stdout)
    assert.equal(doc.results_sha256, digest(doc.results))
    assert.deepEqual(falseChecks(doc.results[0]), ['future_partition_separates_states'])
    assert.deepEqual([doc.results[0].minimality.horizon, doc.results[0].checks.future_laws_brute_force_agrees], ['not_found', NA])
  })

  it('select-holdout は、終了コード0で、選んだ条件を標準出力へ書く', () => {
    const r = node('select-holdout', '--seed', '0'.repeat(64))
    assert.deepEqual([r.status, r.stderr], [0, ''])
    assert.equal(sha256(r.stdout), '0ea8e5085062914015b8368bc43811b65c256e0f5769d073655f902c2eb1722e')
  })
})
