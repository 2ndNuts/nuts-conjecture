# 提案B：定義どおりの全列挙を最も単純な形で書き、速さは実測で確かめる

Date: 2026-11-25。入力: [Task Contract](../task-contract.md)、[Design Contract](../design-contract.md)、[意味対象表（第2版）](../../../referent-table-band-nuts-theorem-20261125.md)、[登録した条件](../checks/registered-request.json)、[試算のメモ](../feasibility-memo.md)、[既存研究の対応表](../literature/claims.md)

Design Contract の命題、出力の形、check の定義は変えない。設計の誤りと考える点は、7節に反例をつけて書く。今回の定理は既存の定理の系であり、固有性と新規性は主張しない。

この提案の数値は、Design Contract の定義から書いた試作で計算した。試作は Project の外の一時の場所に置き、Project には残していない。計算した条件は、Design Contract 11.1節の探索の条件と、下の「代理の条件」だけである。validation の条件と holdout の候補は、一件も計算していない。試作の結果は証拠に数えない。

要点:

- 実装は、速さの工夫なしで10分の目安に収まる見込みである（試作の実測。2.6節）。定義どおりの計算を、そのまま読める形で書く。
- 12.3〜12.5節で二人の実装者のバイトが分かれ得る箇所を30個挙げ、check を適用しない条件の表とあわせて、一つずつ決めた（3節）。
- 二件の小さい条件を手で計算し、正規のJSONの全体を照合点として示した（4節）。
- holdout で初めて現れる不一致の種を三つ特定した。`select-holdout` の出力、`cycle_ones` の9と10の並び、ラベルに依らない check の適用である（6節）。
- 設計への異議は四点ある。一点（holdout の候補に、validation と同じ条件が三つ入っている）は、封印の前に決める必要がある（7節）。

| この提案で足す語 | 指すもの |
| --- | --- |
| 試作 | この提案の数値を出すために書いた計算。成果物ではなく、実装Aと実装Bの担当者には渡さない |
| 代理の条件 | 登録した条件にも holdout の候補にも入らず、大きさ（$n$、状態の数、組の数）だけを近づけた条件。時間の見積もりと、check の定義の下見に使う |
| 値による適用 | check を適用するかどうかを、ラベルの文字列ではなく、入力の値（$\alpha$、$n$、$K$、$T$、`method`）だけで決めること |
| 照合点 | この提案に書いたJSONの全体と、そのダイジェスト。二つの実装が、互いの成果を見ずに、同じ値へ合わせるために使う |

## 1. 提案の要約（PROPOSER の必須出力）

```yaml
proposal: >-
  Design Contract の命題を、(1) 定義からの全列挙（方法E）を最も単純な形で書き、
  (2) 閉じた式（方法F）と実装の中で厳密に照合し、(3) 二つの実装がバイトで一致する出力を作る、
  という三段で実現する。数は分数の組のまま持ち、速さのための工夫は入れない
  （工夫なしで10分の目安に収まる見込みを、試作の実測で得た。2.6節）。
  出力の曖昧な箇所は3節で一つずつ決め、4節の二件のJSONを照合点にする。
referent: >-
  観測するものは、列 x_0..x_{n-1} と、既知の量（α、または K と T）と n。
  予測するものは、次の一回 x_n の条件付き確率。締切より後の全未来の分布は、
  状態の十分性と最小性の命題でだけ使う。未来の区間のrisk、累積統計、公平な切れ目の位置は対象にしない。
assumptions:
  - 生成の法則を知っている（回転は α と一様な Φ。帯は K、T と、組を一様に選ぶ選び方）
  - 予測は、その情報のもとでの真の条件付き確率である
  - 回転は n≥1、帯は 1≤n≤T−1。計算で確かめる α は、有理数と二次の無理数だけである
mechanism: >-
  法則が、見えない水位を幅 K の帯（回転では幅1）に閉じ込める。観測した偏差の最低点と最高点が、
  現在の水位の候補を [u, K−v] に絞る。区間の中の重みは、回転では一様で、帯では残りの歩みの数 N_r に比例する。
  次の一回の確率は、その区間のうち、反転（帯では上がる歩み）が起きる部分の割合である。
baseline_delta: >-
  現在の面、個数、個数と現在の面、連の長さ、直近 k 個の各基準が捨てた順序の情報のうち、
  (u,v)（回転では C と互いに決まる）が拾う分を足す。V は (B,C) の後では何も足さない。
  列の全体を使う予測との差は0である。
evidence_for:
  - 既存の定理（対応表 B〜E）。一様分布定理、balance と力学的な語の同値、三距離定理、Rote の定理、causal state の最小性。帯つき族は、歩みの数の漸化式だけを使う
  - Design Contract 17節の導き直し（証拠には数えない）
  - 試作（証拠には数えない）。試算のメモの二つの表の値を全部再現した。探索の条件（回転627件、帯792件）と代理の条件（183件）で、偽になる check は無かった
  - 試作（同上）。R4 の補題の判定と、未来の分布の全列挙の判定は、980通りの全部で一致した
evidence_against:
  - 独立な公平コインでは、どの特徴を足しても改善は0である（R7、U5）
  - 列の全体を使う予測には勝たない（R8、U4）。回転では状態が到達可能な列と一対一で、圧縮ではない
  - 連の長さの基準とは、1/β が整数の族（周期ネックレスの族を含む）と n≤2m_β で同点になる（R5 の6）
  - 個数の基準とは、K=1 で n が奇数のときと、n=1 のときに同点になる（U3）。帯が広いと差は0へ向かう（U6）
  - V は冗長である（R6）。帯つき族では選択収束が成り立たない
test: >-
  登録した84件で、二つの実装の results_sha256 が一致し、false の check が無いこと。
  封印の後に種から選ぶ25件で、Design Contract 11.5節の合格条件を満たすこと。
  狭義の改善の向きを合否に使うのは、R5 の5と6、U3 だけである。独立な公平コインの全列挙を負の対照にする。
failure_meaning:
  - 方法Eと方法Fが合わない。式か実装のどちらかが誤りである。4節の手計算の例で、定義からの全列挙を先に確かめる
  - 二つの実装が合わない。出力の決め方（3節）の読み違いか、片方の誤りである。命題は棄却されない
  - 負の対照で 1/2 からずれる。支持ではなく、特徴が x_n を見ている実装の誤りである
  - holdout で狭義の向きが定理と合わない。その命題の条件（R5 の5と6、U3）が誤りである。証明済みと書かず、LOOP へ戻す
  - horizon が not_found になる。探す範囲が足りず、その条件では最小性を確かめることができなかったと記録する
risks:
  - 情報の漏れ。特徴の関数の引数を列だけにして防ぐ
  - 事後の選び直し。封印の後に、条件、合格条件、封印したファイルを変えない
  - 複雑さ。速さの工夫を入れると、定義との対応が読みにくくなるので、入れない
  - 誤読。「状態が列と一対一」は圧縮ではない。「個数に勝つ」は Necklace ならではの優位ではない。定理の文書の最初に書く
```

## 2. 実装の方針

実装A（Python の標準ライブラリだけ）と実装B（Node の標準だけ）は、同じ部品の分け方にする。どちらも一つのファイルで、部品は関数のまとまりである。

### 2.1 部品

| 部品 | 中身 | 決まり |
| --- | --- | --- |
| 数 | 既約の分数（分母は正）と、分数の組 $(a,b)$ で持つ $\mathbb Q(\sqrt d)$ の元。和、差、積、逆数、符号、比較、床関数 | Aは `fractions.Fraction`、Bは `BigInt` の組。浮動小数点を使わない |
| 入力 | 12.3節の検査と、既約への直し | 不正なら標準出力に何も書かず、終了コード2 |
| 生成（方法E） | 回転は Φ の区切りと中点。帯は `omega` と `prefix`。負の対照は、列と次の一回の原子 | 法則の量（$\alpha$、$K$、$T$）だけを受け取る |
| 特徴 | 列から $B$、$H$、$u$、$v$、表の数、連の長さ、$c_{2,0}$、$c_{2,1}$ | 引数は、長さ $n$ の列の文字列と既知の量だけ。$x_n$、$\Phi$、$a$ を受け取る引数を持たない |
| 表とrisk | 区分のキーごとに、重みと、次が表の重みを足す。Brier risk は $\sum w\,p(1-p)$ | 三つの族で同じ関数を使う |
| 閉じた式（方法F） | 閾値 $\tau_j$、$R_H(k)$、$\beta(1-\beta)$、$\beta\theta(1-\theta)$、反転の確率、$N_j(\ell)$、$\pi_{u,v}$ | 生成の部品を呼ばない |
| 最小性と選択 | 補題による `horizon`、未来の分布の全列挙、一巡の表の数、良い分母 | — |
| checks、正規のJSON、コマンド | 12.2節、12.4節、12.5節 | checks は、方法Eの値と方法Fの値を受け取って比べるだけにする |

### 2.2 回転コイン族の全列挙

1. 区切り $\mathrm{frac}(-t\alpha)$ と $\mathrm{frac}(\tfrac12-t\alpha)$ を $t=0..n$ について作り、厳密な比較で昇順に並べ、等しい値を一つにまとめる（有理数の $\alpha$ では重なる）。0 は必ず入る。
2. 隣り合う区切りの間（最後は1まで）ごとに中点 $\Phi$ をとり、$t=0..n$ の全部で $x_t=\mathbf 1\{\mathrm{frac}(\Phi+t\alpha)\ge\frac12\}$ を定義どおりに計算する。重みは間の長さ。
3. $x_0..x_{n-1}$ が同じ間をまとめ、列ごとに、重みと、$x_n=1$ の重みを持つ（$t=n$ の区切りが、一つの列を二つの間に分ける）。
4. 特徴は、まとめた後の列の文字列から計算する。中点も、間の端も、特徴へ渡さない。
5. `horizon` は、状態の境界（$t=0..n-1$ の区切り）を先に並べ、$t=n$ から一つずつ進めて、未来の区切り二つを二分探索で境界の間に置く。区切りが状態の内側に落ちたら、その状態を含む二つの組（左隣との組と、右隣との組）に印を付け、境界の上に落ちたら、その境界をはさむ組にだけ印を付ける。全部の組に印が付いた時点の $t-n+1$ を、2のべきへ切り上げる。

区切りを一つ越えるごとに一枚だけ反転させる進め方は、主な全列挙では使わない。実測では不要で、定義との対応が読みにくくなる。使うのは、実装Aの「未来の分布の全列挙」（$h$ が1024まで）だけで、そのときも、状態ごとに一つの間で、定義どおりの計算と照合する。

### 2.3 $\mathbb Q(\sqrt d)$ の厳密な比較

- 等しさは成分ごとに比べる（$d$ が平方因子を持たないので、表現は一意である）。Python で集合や辞書のキーにするときは、ハッシュを成分の組から作る。
- 符号は Design Contract 10節の規則をそのまま書く。大小は差の符号で決める。並べ替えは比較関数だけで行い、近似値をキーにしない。
- 床関数は10節の式。$B<0$ の式 $-\mathrm{isqrt}(B^2d)-1$ は $B\ne0$ のときだけ正しい。$d=1$ では $b=0$ なので、$B\ge0$ の枝に入る。
- Node の $\mathrm{isqrt}$ は、`BigInt` の Newton 法で書く。`Number` へ直すと、$2^{53}$ を超える引数で壊れる。

### 2.4 帯つき一様コイン族の数え上げ

- $N_j(\ell)$ は、漸化式で $j=0..T$ の表にする（整数）。
- `omega` は、$a\in\{0..K\}$ と $s\in\{\pm1\}^T$ の全部を文字どおりに回し、水位が帯を出た所でその組を捨てる。残った組を、最初の $n$ 個、次の一個、残りの $r$ 個に分けて数える。
- `prefix` は、長さ0から一歩ずつ伸ばし、振れ幅が $K$ を超えた列を捨てる（両立する $a$ が無く、重みが0だから）。残った列ごとに、両立する $a\in[-\min_jW_j,\ K-\max_jW_j]$ について $N_r(a+W_n)$ と $N_{r-1}(a+W_n+1)$ を足す。
- 予測の表は整数の重みで足し、最後に総数で割る。`full_history` のriskは、（重み、次が表の重み）の組の種類ごとにまとめてから分数に直す。
- 状態ごとの未来の分布（$r\le16$）は、水位 $\ell$ ごとに、帯にとどまる長さ $r$ の歩みを全部並べ、状態 $(u,v)$ では $\ell=u..K-v$ の分を重ねる。分布どうしは、総数で割った分数で比べる。

### 2.5 実装Aと実装Bで変える所

- 未来の分布の全列挙（回転、$n\le21$）。実装Aは、区切りを昇順に進んで一枚ずつ反転させ、状態ごとに一つの間で定義と照合する。実装Bは、全部の間で定義どおりに計算する。
- `horizon`。実装Aは2.2節の5。実装Bは、同じでも、$h$ ごとに区切りを作り直して調べてもよい。
- それ以外は同じ方法にする。独立は、書く人、言語、数の持ち方の違いと、互いの成果を見ないことで保つ。

### 2.6 各実装10分以内の見通し

試作（Python、工夫なし）と、Node で重い部分だけを書いたものの実測である（Apple M2 Pro、Python 3.12、Node 24）。

| 代理の条件 | 大きさ | 試作（Python） | Node（重い部分だけ） |
| --- | --- | ---: | ---: |
| 登録した探索の18件の全部 | — | 1.2秒 | — |
| 回転、$\alpha=(3-\sqrt5)/2$、$n=144$ | 状態288 | 2.2秒。未来の長さを65536まで探し切らせると、さらに8.4秒 | 0.09秒。探し切りは0.35秒 |
| 回転、同じ $\alpha$、$n=399$ | 状態798 | 14.8秒 | 0.4秒 |
| 回転、$\alpha=1/388$（$k=97$）、$n=388$ | 状態388 | 5.9秒 | — |
| 回転、$\alpha=1/800$（$k=200$）、$n=800$ | 状態800 | 24.8秒 | — |
| 回転、$\alpha=7/302$、$n=305$ | 状態302 | 3.6秒 | — |
| 帯、$(K,T,n)=(10,16,10)$、`omega` | 組 362,250 | 0.9秒 | — |
| 帯、$(11,36,20)$、`prefix` | 列 1,028,078 | 28.4秒 | — |
| 帯、$K=1$、$T=25$ の組を文字どおり回す部分 | $2^{25}\times2$ 組 | 約17秒（$T=20$ の実測0.52秒から） | 0.39秒 |
| 負の対照、回転の特徴、$n=13$ | 原子 16,384 | 2.5秒 | — |

- 登録した84件で重いのは、$n=384$ の周期の族（代理で約6秒）と、$n=144$ の五件（一件2秒から11秒）である。全体は、実装Aで2分以内に収まる見込み。
- holdout の25件は、$n$ が796までの周期の族の三件（一件約25秒）、$n$ が399までの無理数の二件（一件約15秒）、$n$ が19までの `prefix` の三件（一件28秒以下）が上限で、実装Aで5分以内に収まる見込み。
- 実装Bは、重い部分の実測で、実装Aより一桁以上速い。実装の大きさは、試作で約520行（入力の検査とコマンドを除く）だった。

## 3. 出力の曖昧さの解消

Design Contract 12.3〜12.5節で、二人の実装者が違うバイトを出し得る箇所と、決め方の案である。番号は、ほかの節から引くために付ける。

| # | 箇所 | 決め方 |
| ---: | --- | --- |
| 1 | 整数の文字列 | `0` か、`-?[1-9][0-9]*` だけを受け付ける。JSONの数値、先頭の0、`+`、`-0` は終了コード2 |
| 2 | 12.3節に無い不正 | JSONとして読めない、キーの不足、余分なキー、型の違い、$d<1$、`schemaVersion` が `"1"` でない、`split` が `exploration`・`validation`・`holdout` でない、`features` が `rotation`・`band` でない、`band` の負の対照に `alpha` がある。全部、終了コード2 |
| 3 | `label` | 中身を解釈しない。空でないASCIIの印字できる文字であることと、重複が無いことだけを調べる。check の適用は値で決める（下の表） |
| 4 | 出力の `alpha`、`n`、`K`、`T` | 既約に直した値を、正規の形で書く |
| 5 | キーの順 | 全部の階層で、バイトの昇順。大文字が小文字より先に来る（`B`、`H`、`history`。`BC`、`BV`、`BVC`、`count`。`K`、`T`、`checks`） |
| 6 | 文字列 | ASCIIだけ。`/` は逃がさない（`a=3/2`） |
| 7 | 末尾 | 標準出力は、正規のJSONの後に改行を一つ。ダイジェストには改行を含めない |
| 8 | 数の形 | 回転の一件の中の厳密な数（確率、重み、risk、差、$u$、$v$、$\beta$、$\theta$、`total_probability`）は、全部 `{"a":分数,"b":分数}`。帯と負の対照は、全部 `{"den":…,"num":…}`。個数、長さ、$B$、$H$、$m$、$s$、$q$、$p$、`horizon`、帯の $u$ と $v$ は十進の文字列 |
| 9 | 最上位のキー | 回転は `alpha, checks, closed_forms, comparisons, derived, enumeration, family, label, minimality, n, predictors, selection, split, state`。帯は `K, T, checks, comparisons, enumeration, family, label, method, minimality, n, predictors, split, state`。負の対照は `atoms, checks, family, features, invalid_prefixes, label, n, predictors, split` と、`rotation` のときだけ `alpha` |
| 10 | `results` の並び | 入力の `cases` の順 |
| 11 | `enumeration.histories`、`state.count` | `histories` は、方法Eで重みが正の列の数。`state.count` は、その列の上での $(B,H)$（帯は $(u,v)$）の値の種類の数。`state_count_matches` は、`histories` と `expected_count`（$2\min(n,q_\beta)$）を比べる |
| 12 | `interval_length_kinds` | 列の重み $w$ の値の種類の数 |
| 13 | `enumeration.omega_size` | 方法Eの重みの総和。`omega` では残った組の数、`prefix` では列ごとの続き方の数の和。どちらの `method` でも出す |
| 14 | `predictors` のキー | 回転は `none, face, count, count_face, run, markov_<k>, BV, BC, BVC, full_history`。帯は `BV, BC, BVC` の代わりに `uv`。負の対照は `none` を入れない。`markov_<k>` は $k\in\{1,2,3,5,8\}$ のうち $k\le n$ の全部 |
| 15 | 予測の表 | 重みが正の区分だけを行にする。行のキーは `key, p, w`。`classes` は重みが正の区分の数（表を持たない基準でも同じ）。並びは `key` のバイトの昇順（`c=10` は `c=2` より先） |
| 16 | `markov_<k>` の `key` | 時刻の順（$x_{n-k}$ が先頭） |
| 17 | 状態の表の並び | 回転は $(B,H)$、帯は $(u,v)$ を、整数として昇順 |
| 18 | `table_sha256` | 行の配列の正規のJSONのダイジェスト。$n>34$ でも、全部の行で計算する |
| 19 | `closed_forms` のキー | `face, full_history, run` と、$k\le n$ の全部の `markov_<k>`。`"not_applicable"` になり得るのは `run` だけ |
| 20 | `comparisons` | `none, face, count, count_face, run`、$k$ の昇順の `markov_<k>`、`BV`（帯には無い）の全部。要素のキーは `baseline, gap, strict`。`strict` は `gap` が正のとき `true` |
| 21 | `selection` | $s=1,2,3,4$ の四つ。要素のキーは `cycle_length, cycle_ones, good_denominators, s`。`cycle_ones` は、$a=0$ で $\Phi$ の全部の位相にわたる $\sum_{j<L}x_{js}$ の値を、整数として昇順に並べる（`["9","10"]`） |
| 22 | 良い分母 | $q=1..64$ の全部を調べる。$p$ は $q\cdot s\alpha$ に最も近い整数。$\gcd(p,q)=1$ かつ $q\,\lvert q\cdot s\alpha-p\rvert<1$ のものを、$q$ の昇順に全部出す。$\gcd(0,1)=1$ なので、$q=1$ は必ず入る。要素のキーは `max_abs_2S_minus_q, p, q` |
| 23 | `max_abs_2S_minus_q` | $S(\theta)=\#\{0\le j<q:\ \mathrm{frac}(\theta+j\,s\alpha)\ge\frac12\}$ の、$\theta\in[0,1)$ の全部にわたる $\lvert2S-q\rvert$ の最大 |
| 24 | `minimality.horizon`（回転） | 状態を、$\Phi$ の円周の上の弧として並べる（境界は $t=0..n-1$ の区切り）。隣り合う二つの状態（最後と最初も隣り合う）ごとに、二つを合わせた弧の内側（合わせた弧の両端は除き、二つの間の境界は含む）に、$n\le t<n+h$ の区切りがあるかを調べる。全部の組にあるような最小の $h\in\{2,4,\dots,65536\}$ を書く。補題の条件と同じ内容である |
| 25 | `future_laws_brute_force_agrees` | 状態ごとの分布は、状態の重みで割った条件付き確率で比べる。`horizon` の $h$ で全部の組が違い、`horizon` が4以上なら $h/2$ で同じ分布の組が一つ以上あること |
| 26 | `minimality`（帯） | $r\le16$ なら、`horizon` は $r$ の文字列で、`distinct_future_laws` は分布の種類の数。$r>16$ は、両方 `"not_computed"` |
| 27 | $C_n$ の $\mathrm{invalid}$ | Design Contract 2.1節のとおり、$u+v\ge1$ で決める（7節の3） |
| 28 | 負の対照 | `classes` は空でない区分の数。`atoms` は数えた原子の数。`invalid_prefixes` は $C_n$ が $\mathrm{invalid}$ の列の数。`BC` と `BVC` は、$\mathrm{invalid}$ を $C$ の一つの値として区分を作る |
| 29 | `checks` のキー | 回転は24個、帯は13個、負の対照は3個を、いつも全部出す。適用しないものは `"not_applicable"` |
| 30 | 真偽が分かれ得る check | `reflection_symmetry` は、$u=v$ の状態も含める（$\pi=\frac12$）。`no_predictor_beats_full_history` は、`predictors` の全部を調べる。`selection_certificate` と `selection_cycle_balance` は、四つの $s$ の全部を調べる。`full_history_risk_nonincreasing` は、$n=1$ で `true` |

`"not_applicable"` になる条件（値による適用）:

| 対象 | 条件 |
| --- | --- |
| `run_risk_closed_form`、`closed_forms.run` | $n<m_\beta+2$ |
| `future_partition_separates_states`。このとき `horizon` は `"not_computed"` | $d\ge2$ かつ $n>160$ |
| `future_laws_brute_force_agrees` | $n>21$、または `horizon` が数でない、または1024より大きい |
| `selection_cycle_balance` と `cycle_length` / `selection_certificate` | $d\ge2$ / $d=1$ |
| `cyclic_reproduction`、`cyclic_fingerprint_correspondence` | 「$d=1$、$\alpha$ の分子が1、分母が4の倍数、$n$ が分母と同じ」でない。ラベルが `rot-rat` でも、この値なら適用する |
| `cyclic_synergy_reproduction` | 上の条件でない、または $n=4$ |
| `omega_size_matches_transfer_count`、`sequence_weight_is_K_plus_1_minus_range`、`prefix_weights_match_brute_force` | `method` が `prefix` |
| `minimality_when_horizon_ge_K` / `future_law_matches_brute_force` / `wide_band_bound` | $K\le r\le16$ でない / `method` が `prefix`、または $r>16$ / $K<T$ |

## 4. 小さい条件の計算例

二件とも、Design Contract の定義から手で計算し、試作の出力と、試作とは別に書いた計算の両方と照合した。値は全部一致した。JSONは、3節の決め方を全部採った場合の正規の形で、一行である。

### 4.1 `rot-cyc:k=1`（$\alpha=1/4$、$n=4$）

$\beta=\frac12$、$q_\beta=2$、$m_\beta=2$、$\theta=0$。$\Phi$ の区切りは $0,\frac14,\frac12,\frac34$ で、列は四つ、重みは $\frac14$ ずつである。

| $\Phi$ の間 | 列 | $x_4$ | 反転 $f_1f_2f_3$ | $\delta_0..\delta_3$ | $e_1e_2e_3$ | $H$ | $u$ | $v$ | $B$ |
| --- | --- | ---: | --- | --- | --- | ---: | ---: | ---: | ---: |
| $[0,\frac14)$ | `0011` | 0 | 0,1,0 | $0,\frac12,0,\frac12$ | 0,0,0 | 0 | $\frac12$ | 0 | 1 |
| $[\frac14,\frac12)$ | `0110` | 0 | 1,0,1 | $0,-\frac12,0,-\frac12$ | 1,0,1 | 2 | 0 | $\frac12$ | 0 |
| $[\frac12,\frac34)$ | `1100` | 1 | 0,1,0 | $0,\frac12,0,\frac12$ | 0,0,0 | 0 | $\frac12$ | 0 | 0 |
| $[\frac34,1)$ | `1001` | 1 | 1,0,1 | $0,-\frac12,0,-\frac12$ | 1,0,1 | 2 | 0 | $\frac12$ | 1 |

現在の面、個数、$V=(1,1)$ はどれも次を分けず、riskは $\frac14$。連の長さと直近2個は次を決め、riskは0。未来の区切りは $t=4,5$ で $0,\frac12,\frac34,\frac14$ の四点になり、$h=2$ で全部の状態が分かれる。公平な半分の窓の始まりは、$H=0$ の列で $\{1,3\}$、$H=2$ の列で $\{0,2\}$ で、$(k-H/2)\bmod2k$ と合う。

```json
{"alpha":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"},"d":"1"},"checks":{"bh_bijective":true,"cyclic_fingerprint_correspondence":true,"cyclic_reproduction":true,"cyclic_synergy_reproduction":"not_applicable","face_risk_closed_form":true,"flip_formula_matches":true,"full_history_risk_closed_form":true,"full_history_risk_nonincreasing":true,"future_laws_brute_force_agrees":true,"future_partition_separates_states":true,"history_probability_matches":true,"interval_length_kinds_at_most_three":true,"markov_risk_matches_shorter_history":true,"no_predictor_beats_full_history":true,"roundup_bits_are_binary":true,"run_risk_closed_form":true,"selection_certificate":"not_applicable","selection_cycle_balance":true,"state_count_matches":true,"state_risk_equals_full_history":true,"strict_over_face_matches_theorem":true,"strict_over_run_matches_theorem":true,"total_probability_is_one":true,"uv_bijective":true},"closed_forms":{"face":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"full_history":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"markov_1":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"markov_2":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"markov_3":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"run":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}}},"comparisons":[{"baseline":"none","gap":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"strict":true},{"baseline":"face","gap":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"strict":true},{"baseline":"count","gap":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"strict":true},{"baseline":"count_face","gap":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"strict":true},{"baseline":"run","gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"strict":false},{"baseline":"markov_1","gap":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"strict":true},{"baseline":"markov_2","gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"strict":false},{"baseline":"markov_3","gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"strict":false},{"baseline":"BV","gap":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"strict":true}],"derived":{"beta":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"irrational":false,"m":"2","q_beta":"2","theta":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}}},"enumeration":{"histories":"4","total_probability":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}}},"family":"rotation","label":"rot-cyc:k=1","minimality":{"horizon":"2"},"n":"4","predictors":{"BC":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"4"},"BV":{"brier":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"classes":"2","table":[{"key":"B=0|c20=1|c21=1","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=1|c20=1|c21=1","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}}]},"BVC":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"4"},"count":{"brier":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"classes":"1","table":[{"key":"c=2","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}}}]},"count_face":{"brier":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"classes":"2","table":[{"key":"c=2|B=0","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"c=2|B=1","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}}]},"face":{"brier":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"classes":"2","table":[{"key":"B=0","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=1","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}}]},"full_history":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"4"},"markov_1":{"brier":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"classes":"2","table":[{"key":"0","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"1","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}}]},"markov_2":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"4","table":[{"key":"00","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"01","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"10","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"11","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}}]},"markov_3":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"4","table":[{"key":"001","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"011","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"100","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"110","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}}]},"none":{"brier":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"classes":"1","table":[{"key":"","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}}}]},"run":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"4","table":[{"key":"B=0|r=1","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=0|r=2","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=1|r=1","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=1|r=2","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}}]}},"selection":[{"cycle_length":"4","cycle_ones":["2"],"good_denominators":[],"s":"1"},{"cycle_length":"2","cycle_ones":["1"],"good_denominators":[],"s":"2"},{"cycle_length":"4","cycle_ones":["2"],"good_denominators":[],"s":"3"},{"cycle_length":"1","cycle_ones":["0","1"],"good_denominators":[],"s":"4"}],"split":"exploration","state":{"count":"4","expected_count":"4","interval_length_kinds":"1","table":[{"B":"0","H":"0","history":"1100","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"u":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"v":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"B":"0","H":"2","history":"0110","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"u":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"v":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"B":"1","H":"0","history":"0011","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"u":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"v":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"B":"1","H":"2","history":"1001","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"u":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"v":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}}],"table_inline":true,"table_sha256":"0841f0cf3cc416698c25228ec6e478b452f09d594cf9cf1e6fc15debbb744f7d"}}
```

この一件の SHA-256: `fad71c15cfae70540fcd477209642c5ebfef6237e75bb86954ec81d1adb41bd0`

### 4.2 `band:K=2:T=4:n=2:omega`（`split` は `exploration`）

$N_1=(1,2,1)$、$N_2=(2,2,2)$、$N_4=(4,4,4)$ で、組の数は12。

| 列 | $W_0W_1W_2$ | $(u,v)$ | 両立する $a$ | 重み | 次が表の重み | $p$ |
| --- | --- | --- | --- | ---: | ---: | ---: |
| `11` | $0,1,2$ | $(2,0)$ | 0 | 2 | 0 | 0 |
| `10` | $0,1,0$ | $(0,1)$ | 0,1 | 4 | 3 | $\frac34$ |
| `01` | $0,-1,0$ | $(1,0)$ | 1,2 | 4 | 1 | $\frac14$ |
| `00` | $0,-1,-2$ | $(0,2)$ | 2 | 2 | 2 | 1 |

riskは、何も使わない $\frac14$、個数 $\frac16$、現在の面 $\frac5{36}$、$(u,v)$ と列の全体 $\frac18$。個数が1の区分の中で、`10` と `01` の予測が $\frac34$ と $\frac14$ に分かれる（U3 の証明に使う組）。

```json
{"K":"2","T":"4","checks":{"future_law_matches_brute_force":true,"minimality_when_horizon_ge_K":true,"no_predictor_beats_full_history":true,"omega_size_matches_transfer_count":true,"prefix_weights_match_brute_force":true,"reflection_symmetry":true,"sequence_weight_is_K_plus_1_minus_range":true,"state_count_within_bound":true,"strict_over_count_matches_theorem":true,"uv_closed_form_matches":true,"uv_prediction_equals_history_prediction":true,"uv_risk_equals_full_history":true,"wide_band_bound":"not_applicable"},"comparisons":[{"baseline":"none","gap":{"den":"8","num":"1"},"strict":true},{"baseline":"face","gap":{"den":"72","num":"1"},"strict":true},{"baseline":"count","gap":{"den":"24","num":"1"},"strict":true},{"baseline":"count_face","gap":{"den":"1","num":"0"},"strict":false},{"baseline":"run","gap":{"den":"1","num":"0"},"strict":false},{"baseline":"markov_1","gap":{"den":"72","num":"1"},"strict":true},{"baseline":"markov_2","gap":{"den":"1","num":"0"},"strict":false}],"enumeration":{"histories":"4","omega_size":"12"},"family":"band","label":"band:K=2:T=4:n=2:omega","method":"omega","minimality":{"distinct_future_laws":"4","horizon":"2"},"n":"2","predictors":{"count":{"brier":{"den":"6","num":"1"},"classes":"3","table":[{"key":"c=0","p":{"den":"1","num":"1"},"w":{"den":"6","num":"1"}},{"key":"c=1","p":{"den":"2","num":"1"},"w":{"den":"3","num":"2"}},{"key":"c=2","p":{"den":"1","num":"0"},"w":{"den":"6","num":"1"}}]},"count_face":{"brier":{"den":"8","num":"1"},"classes":"4","table":[{"key":"c=0|B=0","p":{"den":"1","num":"1"},"w":{"den":"6","num":"1"}},{"key":"c=1|B=0","p":{"den":"4","num":"3"},"w":{"den":"3","num":"1"}},{"key":"c=1|B=1","p":{"den":"4","num":"1"},"w":{"den":"3","num":"1"}},{"key":"c=2|B=1","p":{"den":"1","num":"0"},"w":{"den":"6","num":"1"}}]},"face":{"brier":{"den":"36","num":"5"},"classes":"2","table":[{"key":"B=0","p":{"den":"6","num":"5"},"w":{"den":"2","num":"1"}},{"key":"B=1","p":{"den":"6","num":"1"},"w":{"den":"2","num":"1"}}]},"full_history":{"brier":{"den":"8","num":"1"},"classes":"4"},"markov_1":{"brier":{"den":"36","num":"5"},"classes":"2","table":[{"key":"0","p":{"den":"6","num":"5"},"w":{"den":"2","num":"1"}},{"key":"1","p":{"den":"6","num":"1"},"w":{"den":"2","num":"1"}}]},"markov_2":{"brier":{"den":"8","num":"1"},"classes":"4","table":[{"key":"00","p":{"den":"1","num":"1"},"w":{"den":"6","num":"1"}},{"key":"01","p":{"den":"4","num":"1"},"w":{"den":"3","num":"1"}},{"key":"10","p":{"den":"4","num":"3"},"w":{"den":"3","num":"1"}},{"key":"11","p":{"den":"1","num":"0"},"w":{"den":"6","num":"1"}}]},"none":{"brier":{"den":"4","num":"1"},"classes":"1","table":[{"key":"","p":{"den":"2","num":"1"},"w":{"den":"1","num":"1"}}]},"run":{"brier":{"den":"8","num":"1"},"classes":"4","table":[{"key":"B=0|r=1","p":{"den":"4","num":"3"},"w":{"den":"3","num":"1"}},{"key":"B=0|r=2","p":{"den":"1","num":"1"},"w":{"den":"6","num":"1"}},{"key":"B=1|r=1","p":{"den":"4","num":"1"},"w":{"den":"3","num":"1"}},{"key":"B=1|r=2","p":{"den":"1","num":"0"},"w":{"den":"6","num":"1"}}]},"uv":{"brier":{"den":"8","num":"1"},"classes":"4"}},"split":"exploration","state":{"count":"4","max_count":"5","table":[{"histories":"1","p":{"den":"4","num":"3"},"u":"0","v":"1","w":{"den":"3","num":"1"}},{"histories":"1","p":{"den":"1","num":"1"},"u":"0","v":"2","w":{"den":"6","num":"1"}},{"histories":"1","p":{"den":"4","num":"1"},"u":"1","v":"0","w":{"den":"3","num":"1"}},{"histories":"1","p":{"den":"1","num":"0"},"u":"2","v":"0","w":{"den":"6","num":"1"}}]}}
```

この一件の SHA-256: `5c2d6e34bfa96e14a63d989a2360aeba3f1713971704af035bcfb6198484d4d1`

### 4.3 二件の確かさ

値（確率、重み、risk、状態の表、一巡の表の数、check の真偽）は、手計算と試作の出力が全部一致した。値について、自信の無い項目は無い。形（バイト）は、Design Contract の本文だけでは決まらず、3節の決め方に依る項目がある。次のとおりである。決め方を変える場合、二件のJSONとダイジェストは作り直す。

- `predictors`、`closed_forms`、`comparisons` に `markov_2` と `markov_3` を入れたこと（12.5節の例は `markov_1` だけを示す。3節の14、19、20）。
- `enumeration.total_probability` を $\mathbb Q(\sqrt d)$ の元の形で書いたこと（3節の8）。
- `selection` の $s=4$ の行。$L=1$ で、`cycle_ones` を `["0","1"]` とした（R1 の $L$ が奇数の場合の読み。3節の21）。
- `future_laws_brute_force_agrees` を `true` としたこと。$n=4\le21$、`horizon` が2なので適用し、$h/2$ の側は調べない（3節の25）。
- `run_risk_closed_form` を `true` としたこと。$n=4=m_\beta+2$ で、適用のちょうど境目である。
- 帯の `minimality`。$K=2\le r=2$ なので `minimality_when_horizon_ge_K` を適用した。`max_count` は5で、$(1,1)$ は $n\ge3$ でしか出ないので `count` は4である。

無理数の条件の形を確かめる照合点として、`rot-alg:d=5:a=3/2:b=-1/2:n=13` の一件の SHA-256 は `eb5032ea789ef0f55e78d4752a34fa8d350fea8904b38bb04f3b63fe391a30c5` だった（状態26、`horizon` は16、$s=1$ の良い分母は $q=1,2,3,5,8,13,21,34,55$）。負の対照の `iid-rot-alg:d=5:a=3/2:b=-1/2:n=8` は `be10483e53f7e14c00923f66c1fbdcbb39e5a1e7cc1cdc65c1ca909e88fab2de`（`BC`、`BV`、`BVC` の `classes` は 18、40、56）。

## 5. 定理の文書の構成と、証明の注意

`research/band-nuts-theorem.md` は、Design Contract 13節の九つを、次の順に置く。

1. 冒頭の行（意味対象表、実装A、実装B、登録した条件の結果、holdout の事前登録と結果へのリンク）と、結論。結論は境界から書く。
2. 土台にした既存の定理の表。列は、定理、使う命題、原文のファイルと行、原典か再掲か。取得できなかった原典の一覧を付ける。
3. 記号と二つの族。添字が0始まりであること、回転で帯に収まるのが反転の偏差であること、帯つき族が組を一様に選ぶ法則であることを、最初に書く。
4. 共通の道具（P0、L0）、回転コイン族（R0 から R8）、帯つき一様コイン族（U0 から U6）。命題ごとに、仮定、結論、証明、既存の定理、確かめ方（check の名前）、境界の六つを同じ順で書く。番号は変えない。
5. 統合形の六項目との対応（Design Contract 4節の表と同じ内容。項目2は「部分的」、項目3は「条件つき」）。
6. 基準ごとのrisk（厳密な値と、表示用の小数）。等しい基準と勝てない基準を省かない。除去比較の四つを並べる。
7. 負の対照、六つの停止理由との整合、機械検証、証明していないこと・主張しないこと。

この文書は封印の対象なので、封印の後には直すことができない。holdout と Reviewer の結果は、この文書には書かない。冒頭の状態の行は「解析の証明と、登録した条件での二つの実装の一致まで」とし、holdout については、手続きと結果のファイルの場所だけを書く。

証明で注意が要る箇所:

- **R4 の最小性の補題。** 三つに分けて書く。(a) 未来の列と弧の一対一。$x_t=1$ となる $\Phi$ は半開の半円で、半開の半円をいくつ重ねても、共通部分は空か一つの弧である（長さ $\frac12$ 以下の弧が、半円に入って、出て、もう一度入るには、補集合の半円をまるごと含む必要がある）。同じ列を与える弧の内側に区切りがあれば、そこで一枚が変わるので、弧は区切りの間の一つと一致する。(b) $h\ge2$ なら区切りは四点以上ある（$\alpha\ne0,\frac12$ を使う）。(c) 二つの違う状態が同じ分布を持つなら、重みを持つ弧の集合が同じである。それが二つ以上の弧なら、片方の状態は隣り合う弧の間の区切りを内側に含む。もう片方は、同じ区切りを通るか（状態が重なって矛盾）、反対回りに残りの弧を全部通るか、のどちらかである。後者なら、二つとも全部の弧に重みを持つ。ところが、全部の弧に触れる状態の補集合は、区切りを二つ含むとその間の弧に触れられなくなるので、高々二つの弧にしか触れない。もう片方はその補集合の中にあるので、四つ以上の弧に触れることと矛盾する。
- 補題の後の結論は、無理数と有理数で分ける。無理数は、未来の区切りが稠密なので、どの状態も、十分長い $h$ で内側に区切りを持つ。有理数は、$h$ を一周期にとると未来の区切りが位相の格子の全部になり、状態は格子の区画の和集合である。二つ以上の区画を含む状態は区切りを内側に持ち、一つの区画だけの状態どうしは、(a) により違う列を与える。
- 弧は円周の上で考える。0 をはさむ組は、半回転の対称性（状態も未来の区切りも $\Phi\mapsto\Phi+\frac12$ で不変）により、$\frac12$ をはさむ組と同時に分かれる。
- **R5 の連の長さの基準。** 現在の水位 $y=\psi_{n-1}$ の座標で書く。(a) $y$ は $[0,1)$ で一様で、$B$ と独立。(b) 連の長さが $r<n$ であることは $y\in[(r-1)\beta,\ r\beta)\cap[0,1)$ と同じで、$r=n$ は $y\ge(n-1)\beta$ と同じ。(c) 反転は $y\ge1-\beta=(m_\beta-1+\theta)\beta$。(d) 列が作る区分の境界は $\mathrm{frac}(i\beta)$（$0\le i\le n-1$）。閾値 $\tau_j$ が $\mathrm{frac}((n-1-j)\beta)$ へ、$\psi=0$ が $\mathrm{frac}((n-1)\beta)$ へ移ることから出す。(e) $i\le m_\beta$ の境界は $\beta$ の整数倍で、連の長さの区分の境界と同じ。$\theta\ne0$ のとき、$m_\beta+1\le i\le2m_\beta$ では $\mathrm{frac}(i\beta)=(i-m_\beta-\theta)\beta$ で、連の長さが $i-m_\beta$ の区分の内側に落ちる。反転するかどうかが決まらない区分は連の長さが $m_\beta$ のものだけなので、効くのは $i=2m_\beta$ が最初である。(f) 「$n\ge m_\beta+2$」は閉じた式 $\beta\theta(1-\theta)$ の条件で、「狭義に小さいのは $\theta\ne0$ かつ $n\ge2m_\beta+1$ のときに限る」は全部の $n$ についての主張である。$n\le m_\beta+1$ で連の長さが $n$ になる区分も、(e) と同じ理由で列の区分と一致することを書く。(g) $\theta=\frac12$ では、新しい境界が反転の境目と重なる。それでも二つに分かれた部分の予測は0と1で、狭義である。
- **U3。** 個数は $(u,v)$ の関数ではなく、逆も成り立たないので、P0 を「個数」と「列の全体」の組に使い、U4 で $R(u,v)=R_H$ に置き換える。差が正であることは、同じ個数の区分の中に、予測の違う二つの列があることから出す。二つの列がどちらも帯に収まること（振れ幅が1と2）、$n$ が奇数の組は $n\ge3$ と $K\ge2$ が要ること、$N_{r-1}(1)>0$ が $r=1$ でも成り立つこと（$N_0(1)=1$）を書く。等しい場合（$K=1$ で $n$ が奇数、$n=1$）は、個数が列を決めることから出す。
- **U1。** 組を同時に一様に選ぶ法則であることを、証明の最初の行に書く（二段階の選び方では成り立たない）。
- **R1、R1b。** 無理数の極限は引用した定理に依り、計算で確かめるのは R1b の有限の不等式だけである、と分けて書く。R1b は、$q=1$ も良い分母に入ること、$\lvert2S-q\rvert$ が $q$ と同じ偶奇を持つこと、上界の3に届く例があること（試作では $\alpha=(3-\sqrt5)/2$、$s=2$、$q=3$）を書く。
- **R2 の4。** $H$ は、閾値を重なりも含めて数える。区間の境界は必ずどれかの $\tau_j$ なので、$H$ は区間ごとに真に増える。$\tau_j=1$（$j\beta$ が整数）は数に入らない。
- **R3。** $i=0$（反転が周期の端に来る場合）と、窓を観測した一周期の上で巡回させることを、場合として書く。

## 6. testの構成と、holdout の見立て

test は、実装A、実装Bのそれぞれが、相手の成果物に依らずに実行する。

| 群 | 中身 |
| --- | --- |
| 数 | $\mathrm{sign}(1393-985\sqrt2)=-1$、$\mathrm{sign}(3363-2378\sqrt2)=+1$、$\lfloor\frac32-\frac12\sqrt5\rfloor=0$、$\lfloor-\sqrt2\rfloor=-2$、$\lfloor(1-\sqrt5)/2\rfloor=-1$、$\lfloor10^{40}(\sqrt2-1)/7\rfloor=591733660532992926859555320299568683670$、$(\frac32-\frac12\sqrt5)^{-1}=\frac32+\frac12\sqrt5$ |
| 照合点 | 4節の二件のJSONと、バイトで一致する |
| 定義 | 4節の二つの表の値。$\alpha=1/5$ の列 `0010` が、$e_j$ は全部0か1なのに、$u+v=\frac65$ で $\mathrm{invalid}$ になること |
| 正常系 | 登録した探索の18件で、check が全部 `true` か `"not_applicable"` |
| 境界 | $n=1$、$n=2$、$\alpha=1/4$、$n>q_\beta$ の有理数、$n<m_\beta+2$、$K=1$、$T=n+1$、$r<K$（$(K,T,n)=(3,5,4)$ は状態が9で、分布は7種類）、$K\ge T$ |
| 並び | $\alpha=3/19$ の `cycle_ones` が `["9","10"]`。`band:K=12:T=30:n=12:prefix` の `count` の表が `c=0`、`c=1`、`c=10`、`c=11`、`c=12`、`c=2` の順で始まること |
| 不可能な入力 | 12.3節の全部と、3節の1と2。終了コード2で、標準出力が空 |
| 決定性 | 同じ入力を二回実行して、出力のバイトが同じ |
| 情報の締切 | 特徴の関数の引数が長さ $n$ の列だけであること。$x_n$ だけが違う二つの原子で、特徴が同じであること |
| R4 の補題 | 探索の $\alpha$（無理数と有理数）と $n=1..14$ で、$h=2,4,\dots,128$ の全部について、補題の判定と、未来の分布の全列挙の判定が一致すること |
| 負の対照 | Design Contract 9節。加えて、特徴に $x_n$ を混ぜた版を test の中で作り、`every_bucket_exactly_half` が `false` になること |
| check が形だけでないこと | 方法Fに別の $\alpha$ を渡すと、`flip_formula_matches` と `full_history_risk_closed_form` が `false` になること |
| 証明済みの値 | $k=1..8$ で、状態 $4k$、$R(\mathrm{face})=(2k-1)/(4k^2)$、相乗形の三つのrisk |
| holdout の選び方 | 層ごとの候補の数（下）。選んだラベルに、重複と、除く条件が無いこと |

holdout の候補の数（Design Contract 11.4節の規則のまま数えた値）: `rot-irr` の $(d,c)$ は380組。`rot-irr-small` 18,240、`rot-irr-medium` 36,100、`rot-irr-large` 90,820、`rot-cyc` 94、`rot-rat-even` 22,305、`rot-rat-odd` 26,583、`band-omega` 77、`band-prefix` 541、`band-K1-odd` 29、`band-K1-even` 23、`band-wide` 453、`iid-rot` 2,660、`iid-band` 4。種が `0` を64個のとき、選ばれる25件の正規のJSON（改行なし）の SHA-256 は `8855dddd2fb3d0efd590aacb2ca59f609ae6b560f12cc70b9ad38ae721ba5f00` で、最初のラベルは `rot-irr:d=177:c=5:n=54`、最後は `iid-band:n=7` である（候補の数とこの値は、Python と Node で別々に書いた計算が一致した。選ばれた条件は計算していない）。

封印の後の holdout で、不合格になり得る箇所の見立て:

| 箇所 | 登録した条件で先に現れるか | 見立てと手当て |
| --- | --- | --- |
| `select-holdout` の出力が二つの実装で違う | 現れない（このコマンドは holdout で初めて使う） | 候補の集合、除く条件、$\alpha$ の正規の形のどれかの違いで起きる。上の候補の数と、種が `0` を64個の値を test に入れる。封印の前に、Commander が二つの実装の出力を、でたらめな種で突き合わせる |
| `cycle_ones` の並び | 現れない（探索と validation では、$L$ が奇数になる場合の二つの値が、どれも一桁どうし） | 9と10、99と100 が並ぶのは、`rot-rat-odd` の $q=57,199$、`rot-rat-even` の $q=76$、`rot-cyc:k=199`。3節の21と、$\alpha=3/19$ の test で防ぐ |
| ラベルが `rot-rat` で、値が $\alpha=1/(4k)$、$n=4k$ | 現れない（validation の `rot-rat` に $p=1$ が無い） | 候補は63件。片方だけがラベルで判断すると、`results_sha256` が合わない。3節の「値による適用」で防ぐ |
| `horizon` が `"not_found"` | 探索では現れなかった | 見込みは低い。設計の下見では $n=64,160$ で最大16384。候補の外の族（$d=200..399$、409組、$n$ は候補と同じ範囲の58,487通り。浮動小数点で、証拠ではない）では、最大が13,983で、どの $(d,c)$ でも、$n=64,160$ の値を超える $n$ は無かった。起きた場合は、条件を変えずに不合格として記録する |
| 狭義の改善の向き（R5 の5と6、U3） | 現れる | 探索と代理の条件では、全部が定理のとおりだった |
| 計算の時間 | 現れる | 2.6節。$K=1$、$T=25$ の `omega` は、実装Aで約17秒 |
| 大きい $n$ での数の形 | 現れる（$n=384$） | 分数を既約にし忘れると、ダイジェストだけが違う。数の部品の test で防ぐ |

## 7. 設計への異議

命題と check の定義には、試作と式の導き直しの範囲で、誤りは見つからなかった。見つけたのは、holdout の候補の決め方、例の値、語の言い換えについての四点である。設計の変更を求めるのは1だけで、2から4は、設計を変えずに、読み方と記録の仕方を決めるものである。

1. **`rot-rat-even` の候補に、validation と同じ条件が三つ入っている。** Design Contract 11.4節は、回転の層は候補の範囲そのものが探索と validation の条件と重ならない、と書く。しかし `rot-rat:p=1:q=64:n=64`、`rot-rat:p=1:q=96:n=96`、`rot-rat:p=1:q=192:n=192` は、validation の `rot-cyc:k=16`、`rot-cyc:k=24`、`rot-cyc:k=48` と、$\alpha$ も $n$ も同じである（ラベルだけが違う）。候補22,305件のうちの3件で、選ばれる見込みは小さいが、選ばれると未使用の条件にならない。案: この三つを11.4節の「除く条件」に足す（候補は22,302件になる。種が `0` を64個のときの選び方は変わらない）。$p=1$、$q$ が4の倍数、$n=q$ の63件を全部除く決め方もある。どれを採るかは、封印の前に Commander が決める。
2. **12.5節の例の `{"q":"3","p":"1","max_abs_2S_minus_q":"2"}` は、起こらない値である。** $\lvert2S-q\rvert$ は $q$ と同じ偶奇を持つので、$q=3$ では1か3になる。試作では、$\alpha=(3-\sqrt5)/2$、$s=1$ の良い分母は $q=1,2,3,5,8,13,21,34,55$ で、値は順に $1,2,1,1,2,1,1,2,1$ だった。例は形を示すものと読み、定義（3節の22と23）に従う。
3. **意味対象表の「切れ目の特徴」の言い換えは、Design Contract の定義より狭く読める。** 表は $\mathrm{invalid}$ を「取り分が切り捨てでも切り上げでもない切り方がある列」と書き、取り分の切り上げ $e_j$ を、先頭からの切り方で定義している。Design Contract 2.1節の定義は $u+v\ge1$ である。$\alpha=1/5$（$\beta=2/5$）の列 `0010` は、$e_1e_2e_3=0,1,1$ で全部0か1だが、$u+v=\frac65$ で、族に入らない（途中の連の長さが1）。実装は Design Contract の定義に従う。表の言い換えは、「途中から切る窓も含めた全部の切り方」と読めば、同じ内容になる。
4. **`band-omega` と `band-prefix` は、同じ $(K,T,n)$ を選び得る。** 二つの層の候補は、15組の $(K,T,n)$ で重なる（例: `band:K=2:T=13:n=11:omega` と `band:K=2:T=13:n=11:prefix`）。両方が選ばれても計算と合否に支障は無いが、25件のうち違う条件は24件になる。起きた場合は、そのとおりに記録する。

## 8. トレードオフ、リスク、追加の検証、比べるときの要点

| 選んだこと | 得るもの | 失うもの |
| --- | --- | --- |
| 数を分数の組のまま持ち、共通の分母や、一枚ずつ反転させる進め方を主な計算に入れない | 定義と式がそのまま読める。誤りの入る場所が減る | 実装Aは、最も重い条件で一件約25秒かかる（10分の目安には収まる） |
| 主な全列挙を、二つの実装とも、中点での定義どおりの計算にする | 方法Eが定義そのものになる | 二つの実装の方法が近くなる。独立は、書く人、言語、数の持ち方の違いに頼る |
| check の適用を値で決める | ラベルの書き方に依らず、同じ条件に同じ check が掛かる | `rot-rat` のラベルの条件に周期ネックレス形の check が付くことがあり、結果を読む人に説明が要る |
| 4節の二件を照合点にする | 互いの成果を見ずに、出力の形を先にそろえることができる | 例に誤りがあると、二つの実装が同じ誤りを持つ。値は手計算でも確かめたが、採用のときにもう一度確かめる必要がある |

想定リスク:

- 照合点に頼りすぎること。照合点は二件だけで、$\sqrt d$ を含む数、良い分母、`"not_computed"` の形は覆わない。そこは、二つの実装の登録した条件での一致で確かめる。
- 代理の条件を見たこと。代理の条件は holdout の候補の外だが、同じ形の族である。check の定義の下見に使ったことを、定理の文書の「機械検証」に書く。
- holdout の不一致の種（6節の表）と、定理の文書が封印の対象であること（5節）。

必要な追加の検証:

- 採用のときに、4節の二件の値を、Commander がもう一度確かめる。
- 封印の前に、二つの実装の `select-holdout` を、でたらめな種（`0` を64個、`f` を64個など）で突き合わせる。選ばれた条件は計算しない。
- 7節の1を、封印の前に決める。
- 無理数の $\alpha$ の選択収束の極限は、計算では確かめられない。引用した定理（対応表 C。講義録の再掲）に依ることを、定理の文書に書く。

もう一つの案と比べるときの要点:

1. 出力の決め方が、12.3〜12.5節の箇所を全部覆っているか。特に、holdout でしか現れない並び（9と10）と、値による適用。
2. 4節の二件のJSONが、もう一つの案の例と一致するか。違う場合は、どの決め方の違いかを、3節の番号で特定できる。
3. 速さの工夫を入れるか。この提案は入れない。根拠は2.6節の実測である。
4. 設計への異議があるか。7節の1は、封印の前に決める必要がある。
5. 提案の段階で、validation の条件と holdout の候補を計算したか。この提案は計算していない。
