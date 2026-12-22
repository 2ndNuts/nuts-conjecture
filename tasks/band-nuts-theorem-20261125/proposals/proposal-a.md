# 提案A — 偏差帯形ナッツ定理の実装と検証の進め方

Date: 2026-11-25 ／ 役割: PROPOSER A ／ task: band-nuts-theorem-20261125

[Design Contract](../design-contract.md) を実現する、実装A（Python）、実装B（Node）、定理の文書、test、封印後のholdoutの進め方を一つにまとめる。語は[意味対象表](../../../referent-table-band-nuts-theorem-20261125.md)の第2版に従う。

- Design Contract の命題、出力の形、check の定義は変えない。3節は、設計が一つに決めていない所を一つに決めるだけである。設計を変える必要がある点は8節に分けた。
- 裏づけに使った計算（以下、試作）は、Projectの外の一時フォルダで行い、Projectには何も残していない。証拠には数えない。計算した範囲は7.4節に書く。validationの66件と、Design Contract 11.4節の候補は、一件も計算していない。
- 今回の定理は既存の定理の系である。固有性と新規性は主張しない。

## 1. 提案の要約

```yaml
proposal: >-
  二つの実装を、同じ出力の決まり（3節）と、同じ二件の計算例のバイト（4節）で縛る。
  計算の進め方は二つで変える。実装Aは、区切りを昇順に進んで一枚ずつ反転させる進め方と、
  枝を刈る深さ優先の数え上げを使う。実装Bは、区間ごとに中点で定義から列を作る進め方と、
  全ての組の素朴な列挙を使う。数は (p+q√d)/c の整数の三つ組で持つ。
referent: >-
  観測するのは x_0..x_{n-1} と、既知の量（α、または K と T）と n。
  予測するのは次の一回 x_n の条件付き確率。全未来の分布は、状態の十分性と最小性の命題だけで使う。
  未来の区間のrisk、累積統計、公平な切れ目の位置は計算しない。
assumptions:
  - 生成の法則（α、または K と T）を知っている。予測は真の法則のもとでの条件付き確率である
  - 回転コイン族の偶然は最初の位置だけにある。帯つき一様コイン族は、組を同時に一様に選ぶ
  - 厳密な計算は、有理数と二次の無理数の α に限る
mechanism: >-
  法則が全ての窓について保証する公平さが、見えない水位を区間 [u, K−v]（回転では [u, 1−v)）に絞る。
  区間の中の重み（回転では一様、帯では残りの歩みの数 N_r）が、次の一回の確率を決める。
  個数、現在の面、連の長さ、直近 k 個は、この区間の一部しか持たない。
baseline_delta: >-
  回転: 現在の面 B に切れ目の特徴 C を足す（V は足しても変わらない）。帯: 個数などの基準に (u,v) を足す。
  どちらも列の全体を使う予測と同じriskになり、それを上回らない。0.5 の固定値は比べる相手にしない。
evidence_for:
  - Design Contract 3節の命題と、literature/claims.md の定理（B、C、D、E の各節）
  - 試作で、11.1節の探索の範囲の回転870件と帯711件の全ての check が真（証拠には数えない）
  - 試作で、試算のメモの二つの表と、Design Contract の例の値（8.2節の1の二箇所を除く）を再現（証拠には数えない）
evidence_against:
  - 1/β が整数の族（周期ネックレスの族を含む）では、連の長さの基準に対する改善は0
  - 列の全体を使う予測との差は0。回転コイン族の状態は列と一対一で、圧縮ではない。V は冗長
  - 帯つき族は、K=1 で n が奇数のときと n=1 のとき、個数の基準と同点。r<K では最小と言えない
  - 独立な公平コインでは、どの特徴を足しても改善は0
test: >-
  登録した84件で、方法Eと方法Fの一致（checks）と、二つの実装の results_sha256 の一致を見る。
  4節の二件は、二つの実装のtestがバイトで再現する。封印の後は、11.4節の25件で同じことを見る。
  合否に使う狭義の比較は、R5 の5と6、U3 だけである。
failure_meaning: >-
  check が偽なら、その命題の式か実装のどちらかが誤りである。validationでは原因を記録して直し、
  holdoutでは不合格として記録する。二つの実装の不一致は、出力の決まりの読み違いを意味する。
  どの失敗も、ナッツ予想の存在公理の合否ではない。
risks:
  - 出力の細部の読み違いによるバイトの不一致（3節と4節で減らす）
  - 封印の前に一度も通らない分岐が、holdoutで初めて通ること（6.2節）
  - holdoutの候補の一部が、validationの条件と同じであること（8.1節）
  - 二人のCoderが同じ提案を読むので、提案の誤りは両方の実装に入ること（7.3節）
```

## 2. 実装の方針

### 2.1 二つの実装に共通

- ファイルは Design Contract のとおり、実装ごとに本体一つとtest一つ。本体の中は、Design Contract 12.1節の部品の順に並べる: 数 → 入力の検査 → 生成 → 特徴 → 表とrisk → 閉じた式 → checks → 正規のJSONとコマンド。型は数の型一つだけにし、ほかは関数と辞書で書く。
- 数: $\mathbb Q(\sqrt d)$ の元を整数の三つ組 $(p,q,c)$ で持つ（値は $(p+q\sqrt d)/c$、$c>0$、$\gcd(p,q,c)=1$）。この形は一意なので、等しさの判定と辞書のキーに使える。$d$ は条件ごとに一つで、有理数の $\alpha$ は $d=1$、$q=0$。帯つき族と負の対照は、整数と分数だけで計算する。
- 符号と床関数は Design Contract 10節の式のとおりに書く。大小は差の符号で決め、並べ替えにもこの比較だけを使う。
- 特徴の関数は `rotation_features(列, α)` と `band_features(列)` の二つ。$x_n$、$\Phi$、$a$、$K$ を受け取る引数を持たせない。負の対照も同じ関数を呼ぶ。
- 流れ: 全ての条件を検査する → 条件ごとに計算する → 一度に出力する。不正な条件が一つでもあれば、何も出力せずに終了コード2で終わる。

### 2.2 回転コイン族の全列挙（方法E）

1. 区切りを作る。$t=0..n$ について $\mathrm{frac}(-t\alpha)$ と $\mathrm{frac}(\frac12-t\alpha)$ を求め、値ごとに、その点で変わるコインをまとめる。$\Phi$ が増えて前者を越えると $x_t$ は1から0へ、後者を越えると0から1へ変わる。有理数の $\alpha$ では、一つの値に複数のコインが乗る。
2. 値を厳密な比較で昇順に並べる。最小の値は $t=0$ の0なので、区間は $[b_i,b_{i+1})$ と最後の $[b_{\max},1)$ になり、円周をまたぐ区間は出ない。
3. 区間ごとの列 $x_0..x_n$ を作る。実装Aは、最初の区間だけ中点で定義 $x_t=\mathbf 1\{\mathrm{frac}(\Phi+t\alpha)\ge\frac12\}$ から作り、以後は区切りを一つ越えるごとに、その点に乗るコインを反転させる。反転の前の値が期待どおりであることと、一周すると最初の列に戻ることを、実行のたびに確かめる。実装Bは、全ての区間で中点から定義どおりに作る。
4. 列を整数のビットで持つ（ビット $t$ が $x_t$）。下位 $n$ ビットが観測した列、ビット $n$ が次の一回である。観測した列ごとに、区間の長さと、次が表の区間の長さを足す。
5. 観測した列ごとに一回、特徴を列だけから計算する。基準ごとに `key` → (重み $w$、次が表の重み $w_1$) を足し込み、$p=w_1/w$、Brier risk $=\sum w_1(w-w_1)/w$ を求める。

厳密な比較の回数は、並べ替えで $O(n\log n)$、特徴で $O(n^2)$。holdoutの `rot-cyc` の上限 $n=796$ でも百万回ほどである。

### 2.3 状態を分ける未来の長さ（R4）

- 実装B（定義どおり）: $h=2,4,8,\dots$ の順に、未来の区切り（$n\le t<n+h$）を並べ、状態ごとに「内側に区切りがあるか。無ければどの弧に入るか」を調べる。区切りをまたがない状態のどの二つも同じ弧に入らなくなった最初の $h$ が `horizon`。
- 実装A（同じ値を与える別の進め方）: 状態の境界を $s_0<s_1<\dots$ と並べる。隣り合う二つの状態を合わせた開区間 $(s_i,s_{i+2})$（円周として数える）ごとに、未来の区切りが初めて入る時刻を記録する。$t$ を $n$ から進め、区切りを二分探索で位置づける。区切りが境界 $s_{i+1}$ にちょうど重なる場合は、$(s_i,s_{i+2})$ だけに入ったと数える。全ての開区間に入るまでに要った長さ以上の、最小の2の冪が `horizon`。
- 二つが同じ値になる理由: 区切りをまたがない二つの状態が同じ弧に入るなら、その間にある状態も同じ弧に入る。したがって隣どうしの組だけを見ればよく、隣どうしの組が同じ弧に入るのは、開区間 $(s_i,s_{i+2})$ に未来の区切りが無いとき、かつそのときに限る。実装Aのtestは、小さい条件で定義どおりの判定と照合する。
- 未来の分布の全列挙（`future_laws_brute_force_agrees`）: $t=0..n+h-1$ の区切りで2.2節と同じ全列挙を一回行い、(観測した列、未来の列) ごとに長さを足す。$h/2$ の分は、未来の列を最初の $h/2$ 個に切って集計し直す。状態ごとの分布は、(未来の列、確率) の集合として比べる。

### 2.4 帯つき一様コイン族

- $N_j(\ell)$ の表（$j=0..T$、$\ell=0..K$）を整数で作る。
- `prefix`: 長さ $n$ の列 $2^n$ 個を全て並べる。$W$ の最低点と最高点から $a$ の範囲 $[-\min W,\ K-\max W]$ を求め、重み $\sum_a N_r(a+W_n)$ と、次が表の重み $\sum_a N_{r-1}(a+W_n+1)$ を数える。重みが0の列は載せない。
- `omega`: 実装Aは、$a$ と歩みを深さ優先で伸ばし、水位が帯を出た枝をその場で捨てる。葉の一枚が一組で、$N_j$ は使わない。実装Bは、$(K+1)\cdot2^T$ 個の組を全て並べ、水位が帯を出た時点で次の組へ進む。
- `sequence_weight_is_K_plus_1_minus_range` は、二つをともに満たすことで判定する。(1) 見つかった列のそれぞれで、組の数が $K+1-$振れ幅 に等しい。(2) 見つかった列の数が、振れ幅が $K$ 以下である長さ $T$ の列の数に等しい。(2) の数は、実装Aは列だけを深さ優先で伸ばして数え、実装Bは全列挙の中で数える。
- 集計は整数の重みで行い、分数にするのは区分ごとに一度だけにする（試作では、分数のまま足すと時間の大半がそこに掛かった）。
- 状態ごとの未来の分布: 水位 $\ell=0..K$ ごとに、$\ell$ から始めて帯にとどまる長さ $r$ の歩みを全て並べる。状態 $(u,v)$ の分布は、$\ell\in[u,K-v]$ の歩みを合わせて総数で割ったものである。

### 2.5 二つの実装で変える所

| 部分 | 実装A（Python） | 実装B（Node） |
| --- | --- | --- |
| 回転の全列挙 | 区切りを昇順に進み、一枚ずつ反転させる | 区間ごとに、中点で定義から作る |
| 状態を分ける未来の長さ | 開区間に初めて入る時刻 | $h$ ごとに定義どおり |
| $R_H(k)$ の閉じた式 | 閾値を一つずつ挿入する | $k$ ごとに閾値を並べ直す |
| `omega` | 枝を刈る深さ優先 | 全ての組の列挙 |
| 分数 | `fractions.Fraction` | `BigInt` の組 |

出力の決まり（3節）は同じにする。進め方を変えるのは、同じ誤りが二つの実装に同時に入る場面を減らすためである。

### 2.6 時間の見通し

試作での実測（Python 3.12、数の型は上の三つ組、速くする工夫なし。Nodeは v24）。

| 条件 | 時間 |
| --- | --- |
| 登録した条件のうち、探索の18件 | 合わせて0.7秒 |
| 回転、$\alpha=(3-\sqrt5)/2$、$n=128$、$200$、$256$ | 0.2秒、0.4秒、0.7秒 |
| 回転、$\alpha=1/388$、$n=388$（登録した $n=384$ の代わり） | 0.8秒 |
| 未来の長さを65536まで探し切る場合（$n=144$ の大きさ） | 1.8秒。比較を整数だけで書けば0.34秒 |
| 未来の分布の全列挙、$n=21$、$h=1024$ | 0.05秒 |
| 帯、`prefix`、$(K,T,n)=(11,30,17)$ | 7.4秒（分数の足し算が大半） |
| 帯、`omega`、$(10,16,10)$（36万組） | 0.7秒 |
| Node、$K=1$、$T=25$ の $6.7\times10^7$ 組の素朴な列挙 | 0.27秒 |
| Node、`BigInt` の符号の判定200万回 | 0.1秒 |

- 登録した84件は、実装Aで1分前後、実装Bも同じ程度に収まる見込みである。10分の目安に対して、速くする工夫は要らない。これは大きさの近い条件からの見積もりで、validationの条件そのものは計算していない。
- 未来の長さの探索は、$n=144$ の5件が65536まで進んでも、合わせて10秒以内である。
- 実装Aが `omega` を素朴に列挙すると、holdoutの $K=1$ の層（$T\le25$）で約40秒掛かる。枝を刈れば一瞬で終わる。

## 3. 出力の曖昧さの解消

Design Contract 12.2〜12.5節で、注意深い二人が違うバイトを出し得る箇所と、その決め方。I1〜I4 は、12.3節の「不正な入力」の一覧に足す条件を含む。

| 番号 | 割れ得る点 | 決め方 |
| --- | --- | --- |
| I1 | 入力のキー | 全体は `cases` と `schemaVersion`（`"1"`）だけ。条件は、回転が `family, label, split, alpha, n`、帯が `family, label, split, K, T, n, method`、負の対照が `family, label, split, features, n`（`features` が `rotation` のときだけ `alpha` を足す）。余分なキー、欠けたキー、文字列でない値、`rotation` と `band` 以外の `features`、`features` が `band` のときの `alpha` は終了コード2 |
| I2 | 整数の文字列 | `0`、または、先頭が0でない数字の並びに、負のときだけ `-` を付けたもの。`+3`、`03`、`-0`、空白つきは終了コード2 |
| I3 | `split` と `label` | `split` は `exploration`、`validation`、`holdout` のどれか。`label` は空でないASCIIの文字列で、中身は解釈しない |
| I4 | 分数と `alpha` | 既約でなければ既約に直し、出力の `alpha` も既約の形で返す。`d` は1以上。$d=1$ は $b=0$ のときだけ、$d\ge2$ は平方因子が無く $b\ne0$ のときだけ受け付ける。$0<\alpha<\frac12$ は厳密な比較で調べる |
| I5 | 検査と出力の順 | 全ての条件を先に検査する。`results` の並びは `cases` の並び。大きさの上限は設けない |
| N1 | 正規のJSON | Pythonの `json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)` と同じバイト。Nodeは、キーを `Object.keys(o).sort()` の順に並べて自分で書く |
| N2 | 数の形 | 回転の一件の中の厳密な数は、$d=1$ でも `{"a":…,"b":…}` で、`b` を省かない。負の対照は、`features` が `rotation` でも分数。`alpha` だけが `{"a":…,"b":…,"d":…}` |
| N3 | 整数の文字列にする項目 | `n, K, T`、`derived.m`、`q_beta`、`histories`、`state.count`、`expected_count`、`interval_length_kinds`、`classes`、状態の表の `B, H`、`omega_size`、`max_count`、`s`、`cycle_length`、`cycle_ones` の要素、良い分母の `q, p, max_abs_2S_minus_q`、`horizon`、`distinct_future_laws`、`atoms`、`invalid_prefixes`、帯の `u, v` |
| N4 | 厳密な数にする項目 | `beta, theta, total_probability, brier, gap`、表の行の `p, w`、`closed_forms` の値、回転の `u, v` |
| N5 | ダイジェストの対象 | `table_sha256` は、全部の行を並べた配列の正規のJSON（改行なし）のSHA-256で、`table_inline` に依らない。`results_sha256` は配列 `results`。末尾の改行は出力の全体に一つで、ダイジェストには入れない |
| K1 | 一件のキー | Design Contract 12.5節の例に出るキーだけを、足さず、省かずに出す（4節の二件が全体を示す）。`derived` は `beta, irrational, m, q_beta, theta`。`enumeration` は、回転が `histories, total_probability`、帯が `histories, omega_size`。`state` は、回転が `count, expected_count, interval_length_kinds, table, table_inline, table_sha256`、帯が `count, max_count, table`。`minimality` は、回転が `horizon`、帯が `distinct_future_laws, horizon`。順序は N1 |
| R1 | 列の数と状態の数 | `enumeration.histories` は方法Eで出た列の種類の数。`state.count` は $(B,H)$ の種類の数。`state.expected_count` は $2\min(n,q_\beta)$。`state_count_matches` は `histories` と `expected_count` の一致、`bh_bijective` は `state.count` と `histories` の一致、`uv_bijective` は $(B,u,v)$ の種類の数と `histories` の一致 |
| R2 | 状態の表 | 列ごとに一行。行のキーは `B, H, history, p, u, v, w`。並びは $B$、$H$（どちらも整数として）、`history`（文字列として）の順。`p` は $P(x_n=1\mid\text{列})$。`interval_length_kinds` は行の `w` の種類の数 |
| R3 | `predictors` のキー | `none, face, count, count_face, run`、`markov_k`（$k\in\{1,2,3,5,8\}$ で $k\le n$）、`BV, BC, BVC, full_history`。最後の三つは `brier` と `classes` だけ。重みが0の区分は載せない。`classes` は区分の数 |
| R4 | `key` と行の並び | 数は十進で、0を詰めない。`markov_k` は $x_{n-k}..x_{n-1}$ を左から書く。行は `key` の文字列のバイトの昇順で、数としては並べない（`c=10` は `c=2` より前） |
| R5 | 連の長さ | 末尾から同じ面が続く個数。$x_{n-1}$ を含めて数える |
| R6 | `closed_forms` | キーは `face, full_history, run` と、`markov_k`（$k\le n$）。`"not_applicable"` になるのは `run` だけ（$n<m_\beta+2$）。`markov_k` の値は閉じた式の $R_H(k)$ |
| R7 | `comparisons` | `none, face, count, count_face, run`、`markov_k`（$k$ の昇順）、`BV` の順に、全部を載せる。要素のキーは `baseline, gap, strict`。`gap` は $R(\text{基準})-R(B,C)$、`strict` は `gap` が正であること。`BC, BVC, full_history` は載せない |
| R8 | $C_n$ が $\mathrm{valid}$ になる条件 | $u+v<1$ だけで決める。「全ての $e_j$ が0か1」では決めない。$\alpha=(3-\sqrt5)/2$、$n=8$ では、$e_j$ が全て0か1なのに $u+v\ge1$ になる列が22個ある（`10100100` など）。負の対照の `invalid_prefixes` と `BC` の `classes` が、これで変わる |
| R9 | `selection`（有理数） | $L=q_\alpha/\gcd(s,q_\alpha)$。`cycle_ones` は、最初の位置 $\theta\in[0,1)$ の全部にわたる $\#\{j<L:\ \mathrm{frac}(\theta+j\,s\alpha)\ge\frac12\}$ の種類を、整数として昇順に並べる |
| R10 | 良い分母 | $q=1..64$ のそれぞれで $p=\lfloor q\,s\alpha+\frac12\rfloor$ とし、$\gcd(p,q)=1$ かつ $q\,\lvert q\,s\alpha-p\rvert<1$ のものを載せる。$\gcd$ の条件を落とすと、余分な分母が載る（$\alpha=(3-\sqrt5)/2$、$s=2$、$q=2$、$p=2$ など）。$q=1$ は必ず載る。`max_abs_2S_minus_q` も $\theta\in[0,1)$ の全部で求める |
| R11 | `minimality.horizon` | 2.3節の値。$n=1$ では2。適用の外（無理数で $n>160$）は `"not_computed"` |
| R12 | `future_laws_brute_force_agrees` の適用 | $n\le21$ で、`horizon` が1024以下の整数のとき。`"not_found"` と `"not_computed"` のときは `"not_applicable"` |
| R13 | 周期ネックレスの check の適用 | `alpha` が $d=1$、$a=1/(4k)$ で、$n=4k$ のとき。ラベルでは決めない（`rot-rat:p=1:q=4k:n=4k` にも適用される） |
| R14 | `cyclic_fingerprint_correspondence` | 観測した一周期を円環にし、始まり $s=0..4k-1$、長さ $2k$ の窓のうち、表が $k$ 個のものを全て求める。全ての列で、$H$ が偶数、始まりがちょうど二つ、どちらも $2k$ で割った余りが $(k-H/2)\bmod2k$ であること |
| R15 | `cyclic_synergy_reproduction` | 区分を $(B,x_{k-1})$、$(B,(-H/2)\bmod k)$、その三つ組として、方法Eの重みから求めたriskで判定する |
| R16 | `checks` のキー | 回転24個、帯13個、負の対照3個を、いつも全部出す。適用しないものは `"not_applicable"`。適用の判定は、入力の量と `horizon` の値だけから決め、計算の成否では決めない |
| R17 | riskを比べる check | `no_predictor_beats_full_history` は `predictors` の全部が対象。`strict_over_…` は方法Eのriskどうしを比べる。`full_history_risk_nonincreasing` と `markov_risk_matches_shorter_history` が使う $R_H(k)$ は閉じた式の値 |
| B1 | 帯の `enumeration` | `omega_size` は、`omega` では並べた組の数、`prefix` では列ごとの重みの和。`prefix` でも省かない。`histories` は重みが正の列の数 |
| B2 | 帯の状態の表 | $(u,v)$ ごとに一行。行のキーは `histories, p, u, v, w`。整数として $u$、$v$ の順に昇順。`histories` はその状態になる列の数 |
| B3 | 帯の `predictors` と `comparisons` | `predictors` は `none, face, count, count_face, run`、`markov_k`、`uv, full_history`。`comparisons` は `uv` と `full_history` を除く全部で、`gap` は $R(\text{基準})-R(u,v)$ |
| B4 | 帯の `minimality` | $r\le16$ なら、`horizon` は $r$、`distinct_future_laws` は分布の種類の数。$r>16$ なら、両方 `"not_computed"` |
| B5 | `reflection_symmetry`、`wide_band_bound` | 前者は、$R(\mathrm{none})=\frac14$ と、$(u,v)$ と $(v,u)$ がともに到達可能な全ての組（$u=v$ を含む）で和が1であること。後者は、重みが正の全ての列が対象 |
| C1 | 負の対照のキー | `family, label, split, features, n, atoms, invalid_prefixes, predictors, checks`。`rotation` のときだけ `alpha`。`predictors` は Design Contract 9節の「対象」のとおりで、`none` は入れない。値のキーは `all_half, brier, classes` |
| C2 | 負の対照の区分 | `BC` は $(B,\mathrm{valid}(H))$ と $(B,\mathrm{invalid})$。$\mathrm{invalid}$ は $B$ ごとに一つの区分になる。`uv` は切り詰めない $(u,v)$ で、$K$ は使わない |
| S1 | `select-holdout` | 出力は `{"cases":[…],"schemaVersion":"1"}`。`alpha` は既約（`rot-irr` は $a=-\lfloor\sqrt d\rfloor/c$、$b=1/c$ を既約にする）。ハッシュの入力は `seed_hex + ":" + label` のASCII。同じハッシュなら `label` の昇順。種が小文字の十六進64桁でなければ終了コード2 |
| S2 | `write-artifact` | `{"meta":…,"results":…,"results_sha256":…,"schemaVersion":"1"}`。ファイルの全体を N1 の形で書く（日本語は `\u` の形になる） |
| S3 | 終了コード1のとき | 出力は全部書く。Nodeは `process.exit()` を呼ばず、`process.exitCode` を設定して終わる。この環境では、`process.exit()` を呼ぶと、パイプへの出力が65536バイトで切れた |

## 4. 小さい条件の計算例

二件とも、Design Contract の定義から手で計算し、試作の出力と照合した。下のJSONは、3節の決め方に従った `results` の一件ぶんの正規の形で、一行がそのままバイトである（末尾の改行なし）。Pythonで作った文字列をNodeで読み、キーを並べ直して書くと、同じバイトになることも確かめた。

### 4.1 `rot-cyc:k=1`（$\alpha=\frac14$、$n=4$）

$\beta=\frac12$、$q_\beta=2$、$m_\beta=2$、$\theta=0$。区切りは $0,\frac14,\frac12,\frac34$ の四つで、閾値は $\tau_1=\tau_3=\frac12$、$\tau_2=1$。

| $\Phi$ の区間 | $x_0..x_3$ | $x_4$ | 反転 $f_1..f_3$ | $\delta_0..\delta_3$ | $e_1..e_3$ | $H$ | $u$ | $v$ | $B$ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| $[0,\frac14)$ | 0011 | 0 | 0,1,0 | $0,\frac12,0,\frac12$ | 0,0,0 | 0 | $\frac12$ | 0 | 1 |
| $[\frac14,\frac12)$ | 0110 | 0 | 1,0,1 | $0,-\frac12,0,-\frac12$ | 1,0,1 | 2 | 0 | $\frac12$ | 0 |
| $[\frac12,\frac34)$ | 1100 | 1 | 0,1,0 | $0,\frac12,0,\frac12$ | 0,0,0 | 0 | $\frac12$ | 0 | 0 |
| $[\frac34,1)$ | 1001 | 1 | 1,0,1 | $0,-\frac12,0,-\frac12$ | 1,0,1 | 2 | 0 | $\frac12$ | 1 |

現在の面、個数、$(B,V)$ のriskは $\frac14$、連の長さと直近2個以上と列の全体のriskは0。未来の区切り（$t=4,5$）は状態の境界と同じ四点なので、`horizon` は2。規則の法 $s=4$ は $L=1$ で、一巡の表の数は0か1になる。

```json
{"alpha":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"},"d":"1"},"checks":{"bh_bijective":true,"cyclic_fingerprint_correspondence":true,"cyclic_reproduction":true,"cyclic_synergy_reproduction":"not_applicable","face_risk_closed_form":true,"flip_formula_matches":true,"full_history_risk_closed_form":true,"full_history_risk_nonincreasing":true,"future_laws_brute_force_agrees":true,"future_partition_separates_states":true,"history_probability_matches":true,"interval_length_kinds_at_most_three":true,"markov_risk_matches_shorter_history":true,"no_predictor_beats_full_history":true,"roundup_bits_are_binary":true,"run_risk_closed_form":true,"selection_certificate":"not_applicable","selection_cycle_balance":true,"state_count_matches":true,"state_risk_equals_full_history":true,"strict_over_face_matches_theorem":true,"strict_over_run_matches_theorem":true,"total_probability_is_one":true,"uv_bijective":true},"closed_forms":{"face":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"full_history":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"markov_1":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"markov_2":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"markov_3":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"run":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}}},"comparisons":[{"baseline":"none","gap":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"strict":true},{"baseline":"face","gap":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"strict":true},{"baseline":"count","gap":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"strict":true},{"baseline":"count_face","gap":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"strict":true},{"baseline":"run","gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"strict":false},{"baseline":"markov_1","gap":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"strict":true},{"baseline":"markov_2","gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"strict":false},{"baseline":"markov_3","gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"strict":false},{"baseline":"BV","gap":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"strict":true}],"derived":{"beta":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"irrational":false,"m":"2","q_beta":"2","theta":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}}},"enumeration":{"histories":"4","total_probability":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}}},"family":"rotation","label":"rot-cyc:k=1","minimality":{"horizon":"2"},"n":"4","predictors":{"BC":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"4"},"BV":{"brier":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"classes":"2","table":[{"key":"B=0|c20=1|c21=1","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=1|c20=1|c21=1","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}}]},"BVC":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"4"},"count":{"brier":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"classes":"1","table":[{"key":"c=2","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}}}]},"count_face":{"brier":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"classes":"2","table":[{"key":"c=2|B=0","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"c=2|B=1","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}}]},"face":{"brier":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"classes":"2","table":[{"key":"B=0","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=1","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}}]},"full_history":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"4"},"markov_1":{"brier":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"classes":"2","table":[{"key":"0","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"1","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}}]},"markov_2":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"4","table":[{"key":"00","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"01","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"10","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"11","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}}]},"markov_3":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"4","table":[{"key":"001","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"011","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"100","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"110","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}}]},"none":{"brier":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"classes":"1","table":[{"key":"","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}}}]},"run":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"4","table":[{"key":"B=0|r=1","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=0|r=2","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=1|r=1","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=1|r=2","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}}]}},"selection":[{"cycle_length":"4","cycle_ones":["2"],"good_denominators":[],"s":"1"},{"cycle_length":"2","cycle_ones":["1"],"good_denominators":[],"s":"2"},{"cycle_length":"4","cycle_ones":["2"],"good_denominators":[],"s":"3"},{"cycle_length":"1","cycle_ones":["0","1"],"good_denominators":[],"s":"4"}],"split":"exploration","state":{"count":"4","expected_count":"4","interval_length_kinds":"1","table":[{"B":"0","H":"0","history":"1100","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"u":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"v":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"B":"0","H":"2","history":"0110","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"u":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"v":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"B":"1","H":"0","history":"0011","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"u":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"v":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"B":"1","H":"2","history":"1001","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"u":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"v":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}}],"table_inline":true,"table_sha256":"0841f0cf3cc416698c25228ec6e478b452f09d594cf9cf1e6fc15debbb744f7d"}}
```

この文字列のSHA-256: `fad71c15cfae70540fcd477209642c5ebfef6237e75bb86954ec81d1adb41bd0`

### 4.2 `band:K=2:T=4:n=2:omega`

$N_1=(1,2,1)$、$N_2=(2,2,2)$、$N_4=(4,4,4)$ で、組は12個。$r=2$。

| 列 | $W_0..W_2$ | 両立する $a$ | $(u,v)$ | 重み $\sum N_2(\ell)$ | 次が表の重み $\sum N_1(\ell+1)$ | $p$ |
| --- | --- | --- | --- | --- | --- | --- |
| 11 | $0,1,2$ | 0 | $(2,0)$ | 2 | 0 | 0 |
| 10 | $0,1,0$ | 0, 1 | $(0,1)$ | 4 | 3 | $\frac34$ |
| 01 | $0,-1,0$ | 1, 2 | $(1,0)$ | 4 | 1 | $\frac14$ |
| 00 | $0,-1,-2$ | 2 | $(0,2)$ | 2 | 2 | 1 |

riskは、現在の面が $\frac5{36}$、個数が $\frac16$、個数と現在の面、連の長さ、直近2個、$(u,v)$、列の全体が $\frac18$。個数の基準との差は $\frac1{24}$ で正（U3）。未来の二回の分布は四つの状態で全て違う。

```json
{"K":"2","T":"4","checks":{"future_law_matches_brute_force":true,"minimality_when_horizon_ge_K":true,"no_predictor_beats_full_history":true,"omega_size_matches_transfer_count":true,"prefix_weights_match_brute_force":true,"reflection_symmetry":true,"sequence_weight_is_K_plus_1_minus_range":true,"state_count_within_bound":true,"strict_over_count_matches_theorem":true,"uv_closed_form_matches":true,"uv_prediction_equals_history_prediction":true,"uv_risk_equals_full_history":true,"wide_band_bound":"not_applicable"},"comparisons":[{"baseline":"none","gap":{"den":"8","num":"1"},"strict":true},{"baseline":"face","gap":{"den":"72","num":"1"},"strict":true},{"baseline":"count","gap":{"den":"24","num":"1"},"strict":true},{"baseline":"count_face","gap":{"den":"1","num":"0"},"strict":false},{"baseline":"run","gap":{"den":"1","num":"0"},"strict":false},{"baseline":"markov_1","gap":{"den":"72","num":"1"},"strict":true},{"baseline":"markov_2","gap":{"den":"1","num":"0"},"strict":false}],"enumeration":{"histories":"4","omega_size":"12"},"family":"band","label":"band:K=2:T=4:n=2:omega","method":"omega","minimality":{"distinct_future_laws":"4","horizon":"2"},"n":"2","predictors":{"count":{"brier":{"den":"6","num":"1"},"classes":"3","table":[{"key":"c=0","p":{"den":"1","num":"1"},"w":{"den":"6","num":"1"}},{"key":"c=1","p":{"den":"2","num":"1"},"w":{"den":"3","num":"2"}},{"key":"c=2","p":{"den":"1","num":"0"},"w":{"den":"6","num":"1"}}]},"count_face":{"brier":{"den":"8","num":"1"},"classes":"4","table":[{"key":"c=0|B=0","p":{"den":"1","num":"1"},"w":{"den":"6","num":"1"}},{"key":"c=1|B=0","p":{"den":"4","num":"3"},"w":{"den":"3","num":"1"}},{"key":"c=1|B=1","p":{"den":"4","num":"1"},"w":{"den":"3","num":"1"}},{"key":"c=2|B=1","p":{"den":"1","num":"0"},"w":{"den":"6","num":"1"}}]},"face":{"brier":{"den":"36","num":"5"},"classes":"2","table":[{"key":"B=0","p":{"den":"6","num":"5"},"w":{"den":"2","num":"1"}},{"key":"B=1","p":{"den":"6","num":"1"},"w":{"den":"2","num":"1"}}]},"full_history":{"brier":{"den":"8","num":"1"},"classes":"4"},"markov_1":{"brier":{"den":"36","num":"5"},"classes":"2","table":[{"key":"0","p":{"den":"6","num":"5"},"w":{"den":"2","num":"1"}},{"key":"1","p":{"den":"6","num":"1"},"w":{"den":"2","num":"1"}}]},"markov_2":{"brier":{"den":"8","num":"1"},"classes":"4","table":[{"key":"00","p":{"den":"1","num":"1"},"w":{"den":"6","num":"1"}},{"key":"01","p":{"den":"4","num":"1"},"w":{"den":"3","num":"1"}},{"key":"10","p":{"den":"4","num":"3"},"w":{"den":"3","num":"1"}},{"key":"11","p":{"den":"1","num":"0"},"w":{"den":"6","num":"1"}}]},"none":{"brier":{"den":"4","num":"1"},"classes":"1","table":[{"key":"","p":{"den":"2","num":"1"},"w":{"den":"1","num":"1"}}]},"run":{"brier":{"den":"8","num":"1"},"classes":"4","table":[{"key":"B=0|r=1","p":{"den":"4","num":"3"},"w":{"den":"3","num":"1"}},{"key":"B=0|r=2","p":{"den":"1","num":"1"},"w":{"den":"6","num":"1"}},{"key":"B=1|r=1","p":{"den":"4","num":"1"},"w":{"den":"3","num":"1"}},{"key":"B=1|r=2","p":{"den":"1","num":"0"},"w":{"den":"6","num":"1"}}]},"uv":{"brier":{"den":"8","num":"1"},"classes":"4"}},"split":"exploration","state":{"count":"4","max_count":"5","table":[{"histories":"1","p":{"den":"4","num":"3"},"u":"0","v":"1","w":{"den":"3","num":"1"}},{"histories":"1","p":{"den":"1","num":"1"},"u":"0","v":"2","w":{"den":"6","num":"1"}},{"histories":"1","p":{"den":"4","num":"1"},"u":"1","v":"0","w":{"den":"3","num":"1"}},{"histories":"1","p":{"den":"1","num":"0"},"u":"2","v":"0","w":{"den":"6","num":"1"}}]}}
```

この文字列のSHA-256: `5c2d6e34bfa96e14a63d989a2360aeba3f1713971704af035bcfb6198484d4d1`

### 4.3 値ではなく、決め方に依る項目

確率、risk、状態の数、`horizon` の値は、手計算と試作が一致しており、不確かな項目は無い。次の項目は、3節の決め方が変われば変わる。

- `closed_forms` のキーの集合（`markov_2` と `markov_3` を入れた。R6）。Design Contract の例は `markov_1` だけを示している。
- `state.table_sha256`（対象を行の配列とした。N5）。
- `comparisons` に `BV` を入れ、`full_history` を入れない点（R7、B3）。
- `selection` の $s=4$ の `cycle_ones` を `["0","1"]` とした点（最初の位置を連続に動かす読み。R9）。
- 帯の `enumeration.omega_size`（B1）と、`state.count` の意味（R1）。この二件では、どの読みでも値は同じになる。

## 5. 定理の文書（`research/band-nuts-theorem.md`）

### 5.1 構成

Design Contract 13節の九つの節を、その順で書く。加える決まりは次のとおり。

- 「結論」の最初の段落に、境界を五つ並べる（既存の定理の系である。固有性と新規性を主張しない。列の全体を使う予測との差は0。$V$ は冗長。回転コイン族は最初の位置を知れば未来が決まる）。定理の文は、その後に置く。
- 命題ごとに、仮定、結論、証明、土台の定理（対応表の節、ファイル、行、原典か再掲か）、確かめる check の名前、境界を、同じ順で書く。番号は Design Contract のまま。
- riskの表の厳密な値は `results/band_nuts_theorem_exact.json` から写す。小数には「表示用」と書く。
- 六項目の表は Design Contract 4節と同じ内容にし、項目2を「部分的」、項目3を「条件つき」と書く。「統合形を非周期の族で証明済み」とは書かない。$C$ は「法則が保証する公平さから導いた特徴」と書く。
- 定理の文書も封印の対象なので、holdoutの結果の値は書かない。結果のファイルの場所だけを書く。

### 5.2 証明で注意が要る箇所

| 箇所 | 書き方 |
| --- | --- |
| R0、R1 | 半開の向きを最初に固定する（表の領域は $[\frac12,1)$）。有理数で $L$ が奇数のとき、二つの値のどちらも、正の長さを持つ $\Phi$ の集合で起きることを書く |
| R1b | $p/q$ が既約であることを、$q$ 個の点が等分の区間に一つずつ入る所で使う。既約でないと成り立たない（$\gamma$ が小さく $p=0$ のとき、$q$ 個が全部表になり得る）。$2S-q$ は $q$ と偶奇が同じなので、結論は $\lvert2S-q\rvert\le3$ |
| R2 の4 | $H(\psi)=\#\{1\le j\le n-1:\ \tau_j\le\psi\}$ と書く。$(0,1)$ の中の閾値を一つ越えるごとに1以上増えるので、区間ごとに値が違う。$\tau_j=1$ の $j$ は数えない |
| R3 | $\psi\in[\frac{i}{2k},\frac{i+1}{2k})$ ごとに、$H=2i$ と、最初の反転の時刻 $t^*=2k-i$ を先に示す。$\psi$ が区間の左端に等しい場合を落とさない |
| R4 の補題 | 五段に分ける。(1) コイン $x_t$ は、$\Phi$ の半開の半円の指示関数で、未来の区切りの各点で少なくとも一枚が変わる。(2) 半開の半円をいくつ重ねても、共通部分は空か一つの弧である（長さ $\frac12$ 以下の弧と半円の共通部分が二つに割れるには、弧が半円の補集合を真に含む必要があり、長さから不可能）。(3) (1) と (2) から、弧と未来の列は一対一。(4) $h\ge2$ なら、$t=n,n+1$ の四つの区切りは相異なる（$0<\alpha<\frac12$）ので、弧は四つ以上。(5) 状態は一つの区間である（R2 の3）。区切りをまたぐ状態 $S$ と同じ弧の組に重みを持つ別の状態 $S'$ は、$S$ の中の区切りを通るか、$S$ の外側を回るしかない。前者は交わらないことに反する。後者なら、$S'$ は $S$ が触れない弧の全部を通るので、弧の組が同じになるには $S$ が全ての弧に重みを持つ必要がある。そのとき $S$ の補集合は高々二つの弧にしか触れず、$S'$ は四つ以上の弧に重みを持つことができない |
| R4 の3 | 有理数の場合は、$q_\alpha$ 個の連続した $t$ の区切りが格子の全ての点を覆うことから、直接示す（機械検証が計算する内容と同じ）。無理数の場合は、区切りが稠密なので、どの状態もいずれ区切りをまたぐ。有限の $h$ で分布が違えば、全未来の分布も違う |
| R5 の3、4 | 閾値が重なる場合（有理数）を先に片づける。増えないことは、定常性と P0 から |
| R5 の6 | $n$ を三つの範囲に分ける。(a) $n\le m_\beta+1$: 反転は $m_\beta$ 以上離れるので、観測した列の中の反転は高々一つで、列は（現在の面、連の長さ）と一対一。したがって等しい。(b) $m_\beta+2\le n\le2m_\beta$: 現在の水位の座標での区切り $\mathrm{frac}(i\beta)$（$i\le n-1$）は、$i\le m_\beta$ では $\beta$ の倍数、$i=m_\beta+j$（$1\le j\le m_\beta-1$）では $(j-\theta)\beta$ で、連の長さが $m_\beta$ の区分 $[(m_\beta-1)\beta,\ m_\beta\beta)$ の内側に入らない。したがって等しい。(c) $n\ge2m_\beta+1$: $i=2m_\beta$ の区切り $(m_\beta-\theta)\beta$ は、$\theta\ne0$ のとき、かつそのときに限り内側に入る。左の小区分の反転の確率は $\max(0,1-2\theta)/(1-\theta)$ で、$\theta\ne0$ なら区分の全体の $1-\theta$ と違うので、P0 から狭義。check は「いつも」適用なので、(a) を省かない |
| U1 | 事後分布の式は、組を同時に一様に選ぶことから出る。二段階の選び方では成り立たないことを一文で書く。二つ目の式は、和の打ち消しと $N_j(\ell)=N_j(K-\ell)$ から |
| U2 | $r\ge K$ を使う所を明示する。$r<K$ の例を一つ載せる（$(K,T,n)=(3,5,4)$ では、状態は9個、未来の分布は7種類） |
| U3 | 四つの場合（$n$ が偶数、$n$ が3以上の奇数で $K\ge2$、$K=1$ で $n$ が奇数、$n=1$）に分ける。前の二つでは、使う二つの列が法則のもとで出ることを確かめる（上下を交互に並べた列は $K\ge1$、$(u,v)=(1,1)$ になる列は $K\ge2$ が要る）。後の二つは、個数が列を決めることから、等しいと示す |
| U6 | 列の重みが $[K+1-T,\ K+1]$ に入ることと、次が表の続き方と裏の続き方が同数であることから、比 $(x-y)/(x+y)$ の最大をとる |

## 6. test と、封印後のholdout

### 6.1 test の構成

二つの実装で、同じ群の名前を使う。実装Bのtestは、実装Aの成果物を読まない。

| 群 | 内容 |
| --- | --- |
| 数 | 符号、比較、床関数、逆数。負の係数、$10^{30}$ を超える整数、$\lfloor-\frac72\rfloor=-4$。実装Bは、`BigInt` の割り算（0へ向けて切り捨てる）を床に直す関数と、整数の平方根 |
| 正規のJSON | キーの順（大文字、`_`、小文字の順）、空の `key`、末尾の改行、ダイジェスト |
| 計算例 | 4節の二件。正規のJSONのバイトとSHA-256 |
| 正常系 | 探索の条件の一部で、check が全て `true` か `"not_applicable"`。$k=1..8$ の周期ネックレス形の式 |
| 境界 | Design Contract 12.6節の九つ。加えて、無理数で $n>160$（`horizon` が `"not_computed"`）、`rot-rat` のラベルで $\alpha=\frac18$、$n=8$（周期ネックレスの check が適用される）、$r<K$ の $(3,5,4)$ |
| 不可能な入力 | Design Contract 12.3節の全部と、3節の I1〜I4。終了コードが2で、標準出力が空 |
| 決定性 | 同じ入力で二回実行し、バイトが同じ |
| 情報の締切 | 特徴の関数の引数が列（と $\alpha$）だけであること。同じ列に違う $x_n$ を続けても、特徴が同じであること |
| R4 の補題 | 小さい条件で、$h=2,4,\dots,64$ の全部について、補題の判定と、未来の分布の全列挙の判定が一致 |
| 進め方の照合 | 実装A: 一枚ずつ反転させる進め方と中点からの計算、開区間に初めて入る時刻と定義どおりの判定、枝を刈る数え上げと全ての組の列挙。実装B: 閉じた式との一致 |
| 負の対照 | Design Contract 9節。$\alpha=(3-\sqrt5)/2$、$n=8$ で `invalid_prefixes` が240 |
| `select-holdout` | 固定した種で二回実行してバイトが同じ。層ごとの件数（合わせて25）。候補の数（下の段落）。除く条件。出力がそのまま `run` の入力になること |
| コマンド | 終了コード0、1、2。実装Aは `check-artifact` |

候補の数（ラベルを並べて数えただけで、条件は計算していない）: `rot-irr` の $(d,c)$ は380組で、三つの層の候補は18240、36100、90820。`rot-cyc` は94。`rot-rat-even` は22305。`rot-rat-odd` は26583。`band-omega` は77。`band-prefix` は541。`band-K1-odd` は29、`band-K1-even` は23。`band-wide` は453。`iid-rot` は2660。`iid-band` は4。8.1節の異議を採る場合は、`rot-rat-even` の数が変わる。

### 6.2 封印後のholdoutで不合格になり得る箇所

| 箇所 | 起き方 | 見立て | 手当て |
| --- | --- | --- | --- |
| `select-holdout` のバイトの一致（合格条件2） | 候補の作り方、分数の既約化、ラベルの書式、除く条件の読み違い | 中 | 候補の数をtestに入れる。封印の前に、仮の種（0を64桁）で二つの実装の出力のバイトを比べる。選ばれた条件は計算しない |
| `results_sha256` の一致（合格条件4） | 登録した84件では通らない分岐と大きさが、holdoutで初めて通る。無理数で $n>160$（`rot-irr-large`）、`rot-rat` のラベルの周期ネックレスの条件（`rot-rat-even` に63件）、$T>16$ の `omega`（$K=1$ の層）、$n=18,19$ の `prefix` | 中 | 6.1節の「境界」の群で、候補の外の条件を使って先に通す。7.2節の1の照合を行う |
| `"not_applicable"` の条件（合格条件3） | 適用の判定を、計算の成否やラベルから決めてしまう | 中 | 適用の判定を、入力の量だけを引数にとる関数にまとめる |
| `future_partition_separates_states` | 未来の長さが65536までに見つからない | 低 | 下の段落 |
| 計算の時間 | 実装Aが `omega` を素朴に列挙し、$K=1$、$T=25$ が選ばれる | 低 | 2.4節の数え方 |
| 候補がvalidationと同じ条件になる | 8.1節 | 低（約0.04%） | 封印の前に、除く条件を足す |
| 標準出力が途中で切れる | Nodeで `process.exit()` を呼ぶ | 低 | 3節の S3 |

未来の長さについて。「状態を全部分けるのに要る、未来の区切りの最後の時刻」は、$n$ を増やしても早くならない。$n<n'$ とする。$n$ のときの隣り合う二つの状態を合わせた開区間に、時刻 $n..n'-1$ の区切りが入れば、そこで分かれる。入らなければ、その二つは $n'$ のときも隣り合う二つの状態なので、$n'$ のときに要る時刻までに分かれる。設計の下見と同じ $n=64$、$160$ を、11.4節の族の380組の全てについて厳密に計算し直したところ、要る未来の長さの最大は、$n=64$ で3323、$n=160$ で10165（$d=114$、$c=5$）だった。したがって、候補の $n\le159$ では、要る長さは $10165+144$ 以下で、`horizon` は16384以下になる。この計算は、設計が候補から除いた $n$ だけで行った。

## 7. トレードオフ、リスク、追加検証

### 7.1 採用の理由と、主要なトレードオフ

- 採用の理由: バイトの不一致の原因を、実装の前に38箇所の決め方と二件の計算例で潰す。二つの実装の進め方が違うので、一致が強い裏づけになる。型一つとファイル一つで済み、速くする工夫が要らない。封印の前に通らない分岐を、先に通す手当てがある。
- 出力の決まりを細かく固定する。バイトの不一致は減るが、固定した決め方が誤っていれば、二つの実装が同じ誤りを持つ。3節の各行は、Design Contract の定義から外れない範囲に限った。
- 二つの実装で進め方を変える。実装Bは定義に近いぶん遅い（未来の分布の全列挙は、条件ごとに最大で約220万回の判定になる）。試作の速さから見て、10分の目安には収まる見込みである。
- 実装Aの進め方（一枚ずつ反転、開区間に初めて入る時刻、枝を刈る数え上げ）は、定義そのものではない。それぞれ、定義どおりの計算との一致をtestに入れる。
- 速くする工夫（比較を整数だけで書く、など）は入れない。要る時間が1分前後なので、読みやすさを優先する。

### 7.2 必要な追加検証

1. 封印の前に、登録の外の照合用の入力を二つの実装に通し、`results_sha256` を比べる。入力は、6.2節の二行目の分岐を通す四件である: 回転の $\alpha=(3-\sqrt5)/2$・$n=200$、`rot-rat` のラベルの $\alpha=\frac18$・$n=8$、帯の `omega` の $(K,T,n)=(1,25,10)$、帯の `prefix` の $(11,34,18)$。どれも、登録した条件にも、11.4節の候補にも無い（最後の一件は、試作で約22秒）。入力の置き場所と、成果物に数えるかは、Commanderが決める。
2. Reviewerの一人が、4節の二件のどちらかを、この提案の表を見ずに Design Contract から導き直す。
3. 8.1節の異議の扱いを、封印の前に決める。
4. validationで `horizon` が `"not_found"` になった場合の扱いを先に決める。探す範囲を広げるのは設計の変更で、封印の前にだけ行える。
5. 定理の文書に載せる表示用の小数の作り方を決める。artifact の `meta`（照合の対象外）に入れる形を提案する。

### 7.3 想定リスク

- 二人のCoderが同じ提案を読む。4節のJSONに誤りがあれば、二つの実装が同じ誤りで一致する。追加検証の2は、このためのものである。
- 3節の行が多く、実装の途中で見落とす。testの「計算例」の群を最初に通すと、早く気づく。
- 定理の文書は封印の対象で、封印の後は誤記も直すことができない。封印の前にReviewerの確認を入れるかは、Commanderが決める。

### 7.4 裏づけの計算の範囲

- 4節の二件と、登録した条件のうち `split` が `exploration` の18件。
- 11.1節の探索の範囲。回転は、同節に名前のある有理数24個と無理数5個で $n=1..30$、$\alpha=(3-\sqrt5)/2$ の $n=128,200,256$。補題の照合は $n\le12$ と $h\le64$、未来の長さの二つの進め方の照合は $n\le25$、未来の長さだけの計算は $n\le100$。帯は、$K\le7$、$n\le8$、$T\le n+6$ と、$T\le8$ で $K\ge T$ の条件。
- 時間を見るための代わりの条件（登録にも、11.4節の候補にも無い）: 回転の $\alpha=\frac1{388}$・$n=388$ と $\alpha=(3-\sqrt5)/2$・$n=144$、帯の $(11,30,17)$、$(10,16,10)$、$(1,25,10)$。
- 下見のやり直し: 11.4節の族の380組で、$n=64$、$160$ の、状態を分けるのに要る未来の長さだけ。
- 11.4節の候補は、ラベルを並べて数えただけである。

### 7.5 もう一つの案と比べるときの要点

- 出力の決まりを何箇所まで固定したか。計算例をバイトで示しているか。
- 二つの実装の進め方を変えるか、同じにするか。
- 状態を分ける未来の長さの探し方と、65536まで進んだ場合の時間。`omega` の数え方と、$K=1$、$T=25$ の扱い。
- 登録した84件では通らない分岐を、封印の前にどう通すか。
- 設計への異議の有無と反例。validationの条件とholdoutの候補を、提案の段階で計算していないこと。

## 8. 設計への異議と、設計を変えない指摘

### 8.1 異議: `rot-rat-even` の候補に、validationと同じ条件がある

| 項目 | 内容 |
| --- | --- |
| 設計の判断と理由 | 11.4節: 回転の層と負の対照の層は、候補の範囲そのものが探索とvalidationの条件と重ならない。そのため、除く条件は帯の層にだけ置く |
| 確かめたこと | `rot-rat-even` の候補22305件を並べた。$p=1$ で、$q$ が4の倍数で、$n=q$ の候補が63件ある。これは $\alpha=1/(4k)$、$n=4k$（$k=13..75$）で、ラベルは違うが、周期ネックレスの条件そのものである。そのうち $k=16,24,48$ の三件は、今回のvalidationの `rot-cyc` と同じ条件である。$k=13..64$ と $67$、$71$ は、過去の二つの周期の定理が、validationと追跡用の条件に使ったものでもある |
| 変わること | 「重ならない」という前提が、三件について成り立たない。選ばれる確率は小さい（三件のどれかが入る確率は約0.04%、63件のどれかなら約0.8%）が、選ばれると、探索とvalidationで使っていない条件から選ぶ、というholdoutの定義に反する |
| 変わらないこと | 層の分け方、件数、種の決め方、合格条件、ほかの層の候補 |
| 直し方の案 | `rot-rat-even` の除く条件に「$p=1$ で、$q$ が4の倍数で、$n=q$」を足す（63件。この条件は `rot-cyc` の層が受け持つ）。最小の直し方は、三件だけを除くことである。どちらも11.4節の変更なので、採否はCommanderが封印の前に決める |

### 8.2 設計を変えない指摘

1. 12.5節の例の中の値は例示で、検査の期待値には使えない。回転の例の `{"q":"3",…,"max_abs_2S_minus_q":"2"}` は起きない（$2S-q$ は $q$ と偶奇が同じ。試作の値は1）。帯の例の `"histories":"12"` も、$(3,16,8)$ の値（状態ごとに1、15、18、1、14、24、15、24、18）には無い。
2. 12.1節の実装Aの標準ライブラリの一覧に、`sys`（終了コードと標準エラー）と `bisect` が無い。一覧を例示と読んで使うことを提案する。一覧のとおりに限る場合は、`SystemExit` と自前の二分探索で足りる。
3. $R(\mathrm{run})=\beta\theta(1-\theta)$ は、$n=m_\beta+1$ でも成り立つ（試作で確認。$n=m_\beta$ では、一般には成り立たない）。`run_risk_closed_form` の適用の条件は、設計のとおり $n\ge m_\beta+2$ のままにする。
4. `band-omega` と `band-prefix` の候補には、同じ $(K,T,n)$ が15組ある。両方が選ばれると、同じ条件を二つの方法で計算することになる。ラベルが違うので、手続きの上の問題は無い。
5. `band-K1` の二つの層は $T$ が25まであり、組の全体は $6.7\times10^7$ 個になる。2.4節の数え方で足りるので、設計は変えない。
