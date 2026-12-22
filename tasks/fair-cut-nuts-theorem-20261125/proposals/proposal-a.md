# 提案A — 公平切断形ナッツ定理: 出力の決め方、照合点、検証の進め方

Date: 2026-11-25 ／ 役割: PROPOSER A ／ task: fair-cut-nuts-theorem-20261125

[Design Contract](../design-contract.md)（SHA-256 `f05089b10eb381b0951377490b0ac4a78af6024dad8bfcae7c1faec07658393d`）を実現するための、出力の決め方、バイトの照合点、封印の前の照合、test、時間の見込みを一つにまとめる。語は[意味対象表 v2](../../../referent-table-fair-cut-nuts-theorem-20261125.md)（`18dc8b64…`）に従う。[Task Contract](../task-contract.md)は、変更の記録を含む版（`6d2b5ffa…`）を読んだ。

- 命題、出力の形、check の定義は変えない。4節は、設計が一つに決めていない所を一つに決めるだけである。設計を変える必要がある点は、10節に「設計への異議」として分けた。
- 裏づけの計算（以下、試作）は、Projectの外の作業用フォルダで、分数と $\mathbb Q(\sqrt d)$ の厳密な数だけで行った。Projectに残したのは、この文書だけである。試作は証拠に数えない。計算した条件は12節に全部書く。**validationの60件と、9.4節の候補は、一件も計算していない**（試作は、validationと候補の回転数を、観測の数に関係なく拒む作りにした）。
- 今回の定理は既存の理論の系である。固有性と新規性は主張しない。存在公理は共有するが、この定式化が正しいとは仮定していない。

| 依頼の項目 | 節 |
| --- | --- |
| 1 PROPOSER の必須出力 | 1 |
| 2 設計の独立の点検 | 2 |
| 3 六項目の2と3の見立て | 3 |
| 4 出力の決め方 | 4 |
| 5 バイトの照合点 | 5 |
| 6 封印の前の照合に使う条件 | 6 |
| 7 候補の数の数え直しと、重なり | 7 |
| 8 二つの実装の進め方の分け方と時間 | 8 |
| 9 test の一覧、証明に注意が要る箇所 | 9 |
| 10 リスク、追加の検証、FAIL の意味 | 10（異議）、11 |
| 11 試作で計算した条件 | 12 |

## 0. 結論

1. **設計の命題 F0〜F10 と check の定義に、誤りは見つからなかった。** 命題を定義から導き直し（2.2節）、設計の探索の範囲の4992条件で、適用される check が全部真になること（未来の分布の全列挙だけは、$n\le20$ の条件で）、設計の15節の値と集計が全部再現することを、試作で確かめた。証明で補う箇所が八つある（2.3節。誤りではない）。
2. **設計への異議は一つ。** 9.4節の候補のうち3件は、偏差帯形の定理のholdoutで計算済みの条件と、回転数も観測の数も同じである（7.3節、10.1節）。封印の前に除くことを勧める。
3. **六項目の2は「条件つき」で、設計と同じ見立てである。** 分かれ目は三つの読み方で、どれか一つを厳しく読めば「部分的」になる。**項目3は、文言では満たさない。実質で読んでも、満たすのは「区分が最小の状態と一致する」までで、「低次元または有限記述」は満たさない。** 設計の「実質で読むなら満たす」は、この点で強い（3節）。
4. **出力の決め方は41箇所**（4.1節）と、check 23個の、真にする条件と適用しない条件（4.2節）。二通りに読める箇所で、登録した探索の31件では見分けがつかないものが一つある（`coarse` の `equals_full`。M3）。設計自身の集計値が、片方の読みでだけ再現するので、そちらに決めた。
5. **照合点四件のバイトは5節。** 四件を並べた `results_sha256` は `df7867ac6376b7f0a3ba6c8e9ebaa1bbc9d272158790345d0b4b2d30fa3d54e5`。四件とも手計算と照合し、進め方の違う二つの試作（Python と Node）でバイトが一致した。
6. **時間は問題にならない**（8.2節）。登録と候補の外の、同じかそれ以上の大きさの条件で、一件あたり最大でも Python で20秒、Node で5秒だった（負の対照の $n=22$ だけ Node で44秒）。

## 1. 提案の要約（PROPOSER の必須出力）

```yaml
proposal: >-
  二つの実装を、同じ出力の決まり（4節）と、四件の照合点のバイト（5節）で縛る。
  計算の進め方は二つで変える（8節）。封印の前に、登録にも候補にも無い16件と1件で、
  封印の後に初めて通る分岐を先に通す（6節）。偏差帯形のholdoutと同じ3件は、候補から除く（10.1節）。
referent: >-
  観測するのは x_0..x_{n-1}（n=2h）だけ。特徴は偏りの並び D_n で、回転数を使わずに計算する。
  予測するのは次の一回 x_n の条件付き確率。全未来の分布は、十分性と最小性の命題だけで使う。
  未来の区間のrisk、累積統計、未来の公平な切れ目の位置は計算しない。
assumptions:
  - 回転数 α は既知で、予測は真の法則のもとでの条件付き確率である。偶然は最初の位置だけにある
  - 観測の数は偶数。厳密な計算は、有理数と二次の無理数の α に限る
  - 十分性と最小性は、すき間の条件（現在の面を足すなら μ_h≤2）を満たす観測の数でだけ成り立つ
mechanism: >-
  h 枚離れた二枚の差 e_s は、回転の点が長さ η_h の二つの弧のどちらに入るかで決まる（F2）。
  e が一つでも0でなければ、最初の位置は η_h 未満の幅でしか動けず、その幅の中では列が変わらない（F3）。
  情報の出どころは回転という法則で、公平な分け方があることではない。
baseline_delta: >-
  現在の面 B に D_n を足す。hα が整数でない限り狭義に下がり、μ_h≤2 なら列の全体と同じriskになる。
  列の全体を使う予測は上回らない。0.5 の固定値は比べる相手にしない。
evidence_for:
  - Design Contract 3節の命題（定義から導き直し、誤りは見つからなかった。2節）
  - 試作で、設計の探索の範囲4992条件の check が全部真。設計15節の値と集計を全部再現（証拠には数えない）
  - 進め方の違う二つの試作が、照合点4件、探索31件、照合用の17件、時間を測るための条件で、バイトまで一致（証拠には数えない）
evidence_against:
  - hα が整数の条件では特徴が定数で、改善は0。すき間の条件を満たさない n がある
  - R(B,D_n) は n について単調でない（黄金比の回転で、n=10 と n=16 は n=8 より悪い）
  - 公平な切れ目の位置だけ（Z_n、s*）は、B なしではちょうど 1/4、B を足しても現在の面と同じriskになる条件がある
  - 状態は列と一対一で、圧縮ではない。D_n は h 個の数の組である。1/β が整数なら、連の長さの基準に対する改善は0
  - (B,V) の後で D_n が足す分は命題でない。足す分が0の条件がある（α=1/6、n=4 など）
  - 独立な公平コインでは改善は0
test: >-
  登録した91件で、方法Eと方法Fの一致（checks）と、二つの実装の results_sha256 の一致を見る。
  5節の四件は、二つの実装のtestがバイトで再現する。封印の後は22件で同じことを見る（合否は設計9.5節のとおり）。
  狭義の改善の向きで合否に使うのは、strict_over_face、strict_over_run、state_risk_equals_full_history だけで、
  個数、markov_k、BV、粗い特徴の値は記録するだけである。
failure_meaning: >-
  check が偽なら、その命題の式か条件の書き方、または実装が、その条件で誤りである。
  バイトの不一致は、出力の決まりの読み違いである。horizon が見つからないのは探す範囲の不足で、F0 の5の反証ではない。
  どの失敗も、ナッツ予想の存在公理の合否ではない（11.3節）。
risks:
  - 二人のCoderが同じ照合点を読むので、照合点の誤りは両方に入る
  - 登録した91件では通らない分岐が、holdoutで初めて通る（6節で先に通す）
  - 候補と、過去に計算した条件の重なり（7.3節）
  - F6、F5 の4、F1 の6、F4 の6 には check が無い（9.1節でtestに入れられるものは入れる）
```

## 2. 設計の独立の点検

### 2.1 確かめ方

- **解析.** F0〜F10 を、設計の「証明の方針」に頼らず、2節の定義から一段ずつ導き直した（方針は、設計を読んだときに先に目にしている。導き直しの後で、方針と突き合わせた）。
- **計算（試作）.** 定義からの全列挙（方法E）と閉じた式（方法F）を、Python で書いた。区切りを昇順に進んで一枚ずつ反転させる進め方と、区画ごとに中点から定義どおりに作る進め方の二つを持たせ、同じバイトになることを確かめた。別に、全部を定義どおりに書いた Node の試作を作り、同じ入力でバイトが一致することを確かめた。有理数の回転数では、整数だけの素朴な再計算（$\Phi$ を、間隔 $\frac1{2q_\alpha}$ の格子の中点に置く。上の二つとコードを共有しない）とも、列の数、全部0の列の数と確率、全ての予測のriskと区分の数が一致した（32条件）。
- **範囲.** 設計の9.1節の「全部の検査」と同じ4992条件（既約分数 $3\le q\le30$ の138個とメモの8個で $n=2..64$、五つの無理数で $n=2..128$）。状態を分ける未来の長さは4992条件の全部、未来の分布の全列挙は $n\le20$ の1510条件。条件の一覧は12節。

### 2.2 命題ごとの結果

| 命題 | 導き直しの結果 | 計算で見たこと |
| --- | --- | --- |
| F0 の1〜3 | 成り立つ。半開の半円の共通部分が空か一つの弧であることが要（2.3節の2） | `history_count_matches`、`complement_symmetry`、`face_risk_closed_form` が全条件で真 |
| F0 の4 | 成り立つ。$c$ と $c+\frac12$ が同じ区画に入らないのは、$0$ と $\frac12$ が $P_k$ の点で、区画の長さが $\frac12$ 以下だからである。二倍の円の式 $ab/(a+b)$（前の定理の R5 の3）と、距離を半分にして一致する | `full_history_risk_closed_form` が全条件で真 |
| F0 の5 | 成り立つ。有理数では、$L\ge q_\alpha$ なら未来の弧が格子の区画そのものになる。無理数では、状態の内側に未来の区切りが二つ入る有限の $L$ がある | 4992条件の全部で `horizon` が見つかった（最大は2048）。$n\le20$ で `horizon` が1024以下の1501条件で、補題の判定と未来の分布の全列挙が一致（`future_laws_brute_force_agrees`）。10条件では、$L=2,4,\dots,64$ の全部で一致 |
| F1 | 成り立つ（定義と、離散の中間値）。6 も成り立つ | `bias_definition_consistent` が全条件で真。全ての二値列（$n\le14$、21844本）で、5 と 6 を確かめた |
| F2（弧の端） | 成り立つ。四つの場合（$z_s<\frac12$ か、$\omega_h\le\frac12$ か）を全部書いた。$\omega_h=\frac12$ は $\omega_h\le\frac12$ の側の式で $A_+=[0,\frac12)$、$A_-=[\frac12,1)$ になり、$\eta_h=0$ は弧が空になる。弧は、どれも0をまたがない | `arc_rule_matches`（全ての区画の左端と中点）が全条件で真。有理数では、回転の点が弧の端にちょうど乗る場合を含む |
| F3 | 成り立つ。全ての実数の $\alpha\in(0,\frac12)$、全ての $\Phi,\Phi'$ で、確率0の例外は無い。$\eta_h=0$ のときは仮定（$D_n\not\equiv0$）が成り立つ $\Phi$ が無い | `nonzero_bias_determines_history` が全条件で真 |
| F4 の1〜3（点が重なる場合を含む） | 成り立つ。弧の付く向きは、$\omega_h\le\frac12$ なら点の手前 $[p-\eta_h,p)$、そうでなければ点の先 $[p,p+\eta_h)$。残る区間は半開で、長さが正か、空である。点が重なっても、同じ弧が二度出るだけである | `zero_histories_are_squares`、`zero_probability_closed_form`、`class_counts_match` が全条件で真。$\lvert P_h\rvert=2\min(h,q_\beta)$ を、$q\le30$、$h\le64$ の8832通りで確かめた |
| F4 の4 | 成り立つ。$h\alpha=\frac12$ と $(2h-1)\alpha=\frac12$ の境目は、どちらも $\mu_h=0$ の側に入る | `first_turn_formula` が、適用される全条件で真 |
| F4 の5 | 成り立つ。$q_\alpha$ が偶数のとき、$\frac12\equiv q_\beta\alpha$ なので、$h\ge q_\beta$ なら $P_h$ は $\frac1{q_\alpha}\mathbb Z$ の全部になる（$h<q_\alpha$ でも） | `rational_full_period_dichotomy` が、適用される全条件で真。$h\ge q_\beta$ の全部で、すき間が全て $\frac1{2q_\beta}$ |
| F4 の6 | 成り立つ | 8832通りで、$\mu_h=0$ なら $\eta_h\ge\frac1{2h}$ |
| F5 の1〜3 | 成り立つ。2 の「十分なら条件を満たす」は、違う分布を正の重みで混ぜたものが、もとのどれとも違うことによる（2.3節の6） | `gap_condition_matches_bijection`、`state_risk_equals_full_history` が全条件で真 |
| F5 の4 | 二つの文書の命題を並べただけで、導出に誤りは無い | 計算していない（設計のとおり） |
| F6 の1〜3 | 三つとも成り立つ。1 は Dirichlet の形の鳩の巣原理、2 は $\lVert u\rVert\le\frac14\Rightarrow\lVert2u\rVert=2\lVert u\rVert$、3 は差 $h'-h$ の下界 | 計算では確かめられない。五つの無理数で、条件を満たさない $h\le1500$ は、15、13、12、11、15個（設計の「11から15個」と同じ。黄金比の回転では、フィボナッチ数の $h$） |
| F7 の1（$h=1$、$h\alpha$ が整数） | 成り立つ。$h=1$ では $(B,D_2)=(x_1,\,x_0-x_1)$ が列と一対一。$h\alpha$ が整数なら特徴は定数。$h\ge2$ の議論は、弧のもう一方の端が $P_{2h}$ の点であることが要（2.3節の1） | `strict_over_face_matches_theorem` が全条件で真（$h\alpha$ が整数の217条件を含む） |
| F7 の2〜4 | 成り立つ | `state_risk_equals_full_history`、`strict_over_run_matches_theorem`、`no_predictor_beats_full_history` が全条件で真 |
| F8 | 成り立つ | `coarse_chain_holds` が全条件で真 |
| F9 | 成り立つ。$s\in[0,2k)$ の窓は巻きつかず、$u=k$ と $u=3k$ のうち一つだけが範囲に入る。$R(B,V)=R(\mathrm{face})$ は、$V$ が定数（偶数の時刻と奇数の時刻の表が $k$ 個ずつ）だからである | $k=1..7$ と $k=200$ で二つの check が真。ラベルが `rot-rat` でも、値で適用した |
| F10 | 成り立つ | $n=2,4,6,10,14,22$ と登録の $n=8,12$ で、五つの check が真 |
| 10.4節の適用の条件 | 表のとおりに実装でき、二つの試作で `"not_applicable"` の出方が一致した。読みが割れ得る所は4.2節 | — |
| 9.4節の層 | 層は互いに重ならず、登録した91件とも重ならない。候補の数は、全部の層で設計と同じ（7節） | 条件は計算していない |

### 2.3 証明で補う箇所（誤りではない）

設計の「証明の方針」は、どれも正しい向きである。定理の文書では、次を一行ずつ足す必要がある。

1. **F7 の1.** 「弧は、その点に接する $P_{2h}$ の区画を一つずつ含む」の理由が書かれていない。点 $p=\mathrm{frac}(u-s\alpha)\in P_h$ に付く弧のもう一方の端は、$\omega_h\le\frac12$ でも $\omega_h>\frac12$ でも $\mathrm{frac}(p-h\alpha)=\mathrm{frac}(u-(s+h)\alpha)$ で、$P_{2h}$ の点である。だから弧は $P_{2h}$ の区画の和集合で、$p$ に接する区画を含む。違う $p$ に接する区画は違う。
2. **F0 の1.** 「隣り合う区画は違う列を与える」の前に、「同じ列を与える $\Phi$ の集合は連結である」が要る。半開の約束が効いている所である（閉じた半円なら、共通部分が向かい合う二点になり得る）。
3. **F3 の一段目.** 二点の差 $\delta$ は、同じ弧（0をまたがない）の中の二つの実数の差としてとる。$\lvert\delta\rvert<\eta_h$ で、入れ替えて $\delta\ge0$ にする。結論は二点について対称なので、入れ替えてよい。三段目は $0<\delta<\eta_h\le\frac12$ を使う。
4. **F4 の2.** 「残った区間は $P_{2h}$ の区画そのもの」は、両向きに言う。列 $ww$ を与える $\Phi$ は、前半から $P_h$ のすき間が決まり、$D_n\equiv0$ から覆われない部分に入る。逆に、その部分の全部が $ww$ を与える。
5. **F4 の5.** $q_\alpha$ が偶数の場合は、$\frac12\equiv q_\beta\alpha\pmod1$（$p_\alpha$ が奇数）から、$P_h=\{\mathrm{frac}(-j\alpha):\ j\in[0,h)\cup[q_\beta,q_\beta+h)\}$ と書いて示す。
6. **F5 の2.** 全部0の区分に入る列は、どれも正の確率を持ち（F4 の1）、互いに違う未来の分布を持つ（F0 の5）。混ぜた分布は、もとのどれとも違う。
7. **F6 の1.** $K+1$ 個の点 $0,-q\alpha,\dots,-Kq\alpha$ は、同じ向きに $\lVert q\alpha\rVert$ ずつ進み、$K\lVert q\alpha\rVert\ge1$ なので、最後の点と最初の点の間も $\lVert q\alpha\rVert$ 以下である。$h>Kq$ で $P_h$ がこの点を全部含む。
8. **F9.** $T=2k$ はどの列でも同じで、$d(s)=0$ は $c(s)=k$ と同じである。

### 2.4 二通りに読める箇所

決め方は4節の番号で引く。

| 箇所 | 二つの読み | 決め方 |
| --- | --- | --- |
| `coarse` の `equals_full` | (i) riskが列の全体と等しい。(ii) 区分が列の全体と同じ | (i)。設計15節の集計（すき間の条件を満たす有理数3468条件のうち `BZ` が届いたのは2384）は、(i) でだけ再現する（(ii) なら2032）。二つの読みは4992条件のうち552条件で値が違うが、登録した探索の31件では一件も違わない（M3、6節の7番） |
| `arc_rule_matches` の「全ての区画」 | $P_{n+1}$ の区画か、$P_n$ の区画か | 方法Eが使う $P_{n+1}$ の区画。真偽は変わらない（C5） |
| `first_turn_formula`、`gap_condition_matches_bijection` が使う $\mu_h$ と確率 | 方法Eの値か、方法Fの値か | 方法Fの `gap` の値。方法Eとの一致は `zero_probability_closed_form` が受け持つ（C10、C11） |
| `complement_symmetry` の「$Z_n$ の区分」 | $B$ を足すか | 足さない。$Z_n$ だけ、$s^*$ だけの区分（C3） |
| `first_turn_formula` の適用の $h\alpha\le\frac12$ | 小数部分か、実数そのものか | 実数そのもの。$\mathrm{frac}$ をとらない（C11） |
| `long_gaps` | $g_i>\eta_h$ か $g_i\ge\eta_h$ か | 設計のとおり、等しいものは数えない。照合点の $\alpha=\frac16$、$n=4$ が見分ける（V2） |
| `horizon` の「分ける」 | 隣り合う二つの状態を合わせた弧の、端を含めるか | 含めない（開区間）。照合点の $\alpha=\frac16$、$n=4$ が見分ける（含めると2、正しくは4。H2） |
| `closed_forms` のキー | 前の採用案の R6（`run`、`markov_<k>`）を足すか | 足さない。設計の10.1節は R6 を引き継いでいない（K2） |

### 2.5 計算で見たこと（値の報告。命題ではない）

- **設計の集計の再現.** すき間の条件を満たす条件は、有理数（138個の掃引）4416のうち3468、無理数320のうち283。そのうち `BZ` が列の全体に届いたのは2384と183、`BS` は183と0。$h\ge2$ で $h\alpha$ が整数でない4061と315のうち、`BS` が `face` と同じなのは1572と28。$\mu_h\ge4$ の450と24のうち、`BVC` が `BC` より狭義に小さいのは321と20。$\mu_h\le2$ では、`BVC` は全部 `BC` に等しい。設計の15節と全部同じである。
- **設計に無い値**（有理数は138個の掃引の4416条件、無理数は五つの320条件。メモの8個の256条件は、最後の二つの行にだけ入れている）.
  - `BZ` が `face` と同じriskになるのは、同じ4061と315のうち58と8。
  - $(B,V)$ の後で $D_n$ が狭義に足すのは、有理数4416のうち2882、無理数320のうち304（すき間の条件を満たす283のうち281）。$(B,V)$ だけで列の全体に届く条件は、1299と14。
  - $\mu_h\ge4$ で、三つ組 $(B,V,D_n)$ が列の全体に届くのは、有理数450のうち64、無理数24のうち2。
  - `count` が $(B,D_n)$ より良い条件は無い。`run` が良いのは有理数323、無理数7。$(B,V)$ が良いのは194と2。
  - $D_n$ だけの予測が `face` より悪いのは、4992条件のうち493で、全部、すき間の条件を満たさない条件である。
  - `equals_full` の二つの読み（2.4節）で値が違うのは、4992条件のうち552。
- **単調でない.** 黄金比の回転（$\alpha=(3-\sqrt5)/2$）で、$R(B,D_8)=47-21\sqrt5$、$R(B,D_{10})=23-\frac{41}{4}\sqrt5$、$R(B,D_{16})=-\frac{1501}{71}+\frac{673}{71}\sqrt5$。$n=10$ と $n=16$ は、$n=8$ より狭義に大きい（厳密な比較）。観測が増えると、この特徴の予測が悪くなる $n$ がある。$h$ が $n$ に連動して変わり、$D_{n+2}$ が $D_n$ の細分にならないためである。設計は、すき間の条件を満たさない $n$ があることは書いているが、単調でないことは書いていない。
- **命題にしていない二つの観察.** 「偏りの符号の並びが $D_n$ と同じ区分を作る」と「$\mu_h\ge4$ なら $R(B,D_n)>R_H(n)$」は、4992条件に加えて、探索の外の3960条件（分母301から900の有理数260個、$d$ が201から399の無理数70個）でも、反例が無かった。証明は見つけていない。族の外では、符号の並びは $D_n$ を決めない（独立なコインの $n=6$ で、`BG` の区分は30、`BC` は36）。

## 3. 統合形の六項目の2と3についての独立の見立て

### 3.1 項目2（公平構造予測）: 条件つき

設計と同じ見立てである。満たすか満たさないかを分けるのは、次の三つの読み方で、互いに独立である。三つとも緩く読めば「満たす」、どれか一つを厳しく読めば「部分的」になる。

| 分かれ目 | 緩く読むと | 厳しく読むと | 材料 |
| --- | --- | --- | --- |
| (a)「公平分割構造」に、公平でない切り方の取り分の差（偏りの値）を含めるか | 含める。$D_n$ は、切れ目二つの全ての切り方の取り分の差で、二人・二色の定理が0を探す関数そのものである。導出は満たす | 含めない（公平な切れ目の存在、位置、数に限る）。$Z_n$ と $s^*$ は、$B$ なしではちょうど $\frac14$。$B$ を足しても、`BS` は無理数315条件のうち28、有理数4061のうち1572で、現在の面と同じriskである | F1、F8、2.5節 |
| (b)「適切な基準情報」は $B$ か、$(B,V)$ か | $B$。狭義に足す条件は、必要十分の形で定理になる（F7 の1） | $(B,V)$（正準定義の N2 の式）。命題が無い。足す分が0の条件がある（照合点の $\alpha=\frac16$、$n=4$ は、$(B,V)$ だけで列が決まる）。探索の範囲では、無理数320のうち304で正 | F7、2.5節 |
| (c)「定理拡張または系」は、族についての系でよいか | よい（周期ネックレス形の先例の読み方） | Necklace Splitting の定理そのものの系に限る。F3 は定理を使わないので、満たさない | 設計の4節 |

設計の材料への意見:

- **言い足りない点1.** 公平な切れ目の位置だけでは弱い、ということの大きさ。設計は「足りない条件がある」と書くが、上の数（28、1572、`BS` が無理数で列の全体に届いた条件は0）を、項目2の材料に並べたほうがよい。情報を運んでいるのは、公平な切れ目ではなく、公平でない切り方の偏りの大きさと向きである。
- **言い足りない点2.** $R(B,D_n)$ が $n$ について単調でないこと（2.5節）。特徴が、観測の数に合わせて作り直されるためで、「観測が増えるほど絞れる」とは書けない。
- **言い方に注意が要る点.** 設計の「前の定理が項目2で欠いていたのは、無理数の回転数での、半分の窓との対応であり、今回の命題はそこを扱う」は、対応の相手が変わっている。今回対応がつくのは「半分の窓の偏りの値の全体」で、証明済みの切断指紋（公平な位置）との一致は、今回も $\alpha=1/(4k)$ に限る（F9）。「欠けていた対応を埋めた」とは書かないほうがよい。
- **足せる材料（満たす側）.** 正準定義の N2 は、「どの存在・位置・切断数・配分が未来分布を制約するのか」を導くことを求めている。今回の答えは、「存在でも位置でもなく、全ての切り方の配分の差の並び」と言える。ただし、「配分」を公平な分割の配分に限って読むなら、当たらない。
- **言い過ぎは見つからなかった。** 満たさないと読める四つの材料は、上の (a)〜(c) に過不足なく対応している。

私の結論: 「条件つき」が、証拠に釣り合う。証明済みの周期ネックレス形の先例は、(c) を緩く読み、基準を現在の面に置いている。その読み方に立てば、残る分かれ目は (a) だけである。(a) は、今回初めて出てきた分かれ目で（先例の特徴は、公平な切れ目の位置そのものだった）、先例からは決まらない。正準定義の式（$(B,V)$ の後）まで求めるなら、(b) でも欠ける。満たすとも、満たさないとも、言い切る証拠は無い。

### 3.2 項目3（最小予測状態）: 文言では満たさない。実質でも、満たすのは区分の一致まで

- **文言.** 項目の二つ目の文「全履歴を一意に符号化するだけでは不合格とする」に当たる。すき間の条件のもとで、$D_n$ は、族の中で観測した列と一対一である。
- **実質.** この族では、違う列は違う未来の分布を持つ（F0 の5）。最小の状態は列そのもので、十分な統計量は、どれも列と一対一になるしかない。「最小」は、まとめられる列が一つも無い、という意味で成り立つ。証明の中身は、単射（F3、F4）と F0 の5 だけである。
- **しかし、正準定義の N3 は「低次元または有限記述の最小状態」を求めている。** $D_n$ は $h$ 個の数の組で、観測とともに長くなる。同じ区分を、前の定理は二つの数 $(B,H)$ で書く（F5 の4）。実質で読んでも、今回満たすのは「区分が最小の状態と一致する」ことまでで、「低次元」は満たさない。設計の「実質で読むなら『満たす』になる」は、この点で強い。
- **範囲.** 成り立つのは、すき間の条件（$D_n$ だけ）か、$\mu_h\le2$（$B$ を足す）を満たす $n$ である。密度は1だが、全部ではない。$\mu_h\ge4$ の $n$ では、項目の三つ組 $(B,V,C)$ でも、たいてい足りない（探索の範囲で、列の全体に届いたのは、無理数24条件のうち2、有理数450のうち64）。
- **$V$.** $\mu_h\le2$ では、$V$ は何も足さない。項目の「$(B_n,V_n,C_n)$」の $V$ は、十分性にも最小性にも働いていない。
- **満たす側の材料.** 任意の二値列の上では、$D_n$ は列を決めない（$3^h$ 種類。F10）。列を書き写しただけの特徴ではなく、一対一になるのは法則のおかげである。また、$D_n$ は回転数を使わずに計算できる（前の定理の $H$ は回転数が要る）。これは六項目には無い長所で、今回は主張しない。

私の結論: 設計の「条件つき（前の定理より不利な点が一つある）」は、向きは正しい。ただし、定理の文書には、「文言では満たさない。実質で読んでも、区分は最小の状態と一致するが、記述は低次元でない」と、二つを分けて書くことを勧める。前の二つの定理より一段不利である。確定は、Reviewerと本人の判断に残る。

## 4. 出力の決め方

### 4.1 割れ得る箇所と決め方

前の採用案が拘束した決め方のうち、設計の10.1節が引き継ぐもの（I1〜I5、N1〜N5、R3〜R5、R7、R11、R12、R16、R17、C1、S1〜S3）は、下の表に読み替えて入れてある。表にあるものは、表を正とする。

**入力**

| 番号 | 割れ得る点 | 決め方 |
| --- | --- | --- |
| I1 | 入力のキー | 全体は `cases` と `schemaVersion`（`"1"`）だけ。回転は `family, label, split, alpha, n`、負の対照は `family, label, split, n`。余分なキー（負の対照の `alpha` と `features` を含む）、欠けたキー、文字列でない値は、終了コード2 |
| I2 | `family` | `rotation` と `iid_control` だけ。`band` と `unknown_rotation` は、知らない `family` として終了コード2 |
| I3 | 整数の文字列 | `0` か、`-?[1-9][0-9]*`。JSONの数値、`+3`、`03`、`-0`、空白つきは終了コード2 |
| I4 | `split` と `label` | `split` は `exploration`、`validation`、`holdout` のどれか。`label` は、空でない、印字できるASCII（0x20〜0x7E）の文字列で、中身は解釈しない。重複は終了コード2 |
| I5 | `alpha` | キーは `a, b, d`、`a` と `b` のキーは `den, num` だけ。分母が0以下は終了コード2。既約でなければ既約に直し、出力も既約。`d` は1以上。$d=1$ は $b=0$ のときだけ、$d\ge2$ は平方因子が無く $b\ne0$ のときだけ受け付ける。$0<\alpha<\frac12$ は厳密な比較で調べる |
| I6 | `n` | 二つの族とも、2以上の偶数だけ。`0`、奇数、負は終了コード2。上限は設けない |
| I7 | 検査と出力の順 | 全ての条件を先に検査する。一つでも不正なら、標準出力には何も書かず、標準エラーに一行書いて、終了コード2。JSONとして読めない、ファイルが読めない、知らないコマンドや引数も同じ。`results` の並びは `cases` の並び |

**数とJSON**

| 番号 | 割れ得る点 | 決め方 |
| --- | --- | --- |
| N1 | 正規のJSON | Pythonの `json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)` と同じバイト。Nodeは、キーを `Object.keys(o).sort()` の順に並べて自分で書く。標準出力は、その後に改行を一つ |
| N2 | 数の形 | 回転の一件の中の厳密な数は、$d=1$ でも `{"a":分数,"b":分数}` で、`b` を省かない。負の対照は分数 `{"den":…,"num":…}`。`alpha` だけが `{"a":…,"b":…,"d":…}`。分数は既約、分母は正、0は `{"den":"1","num":"0"}` |
| N3 | 整数の文字列にする項目 | `n`、`derived.h`、`derived.q_beta`（無理数は `"infinite"`）、`gap.long_gaps`、`gap.points`、`enumeration` と `closed_forms` の `classes_BC, classes_C, histories`、`enumeration.zero_histories`、状態の表の `B` と `D` の要素（負は `"-2"`）、全ての `classes`、`minimality.horizon`（数のとき）、負の対照の `atoms` |
| N4 | 厳密な数にする項目 | `derived` の `beta, eta, omega`、`gap` の `max_gap, zero_probability`、`enumeration` の `total_probability, zero_probability`、表の行の `p, w`、全ての `brier`、`closed_forms` の `face, full_history`、`comparisons` と `ablation` の `gap`、`coarse` の `gap_over_face, gap_to_full` |
| N5 | 真偽にする項目 | `derived.irrational`、`gap.condition`、`state.table_inline`、`strict`、`equals_full`、`strict_over_face`、`all_half`、check の値（適用しないものは文字列 `"not_applicable"`）。`null` は使わない |
| N6 | ダイジェスト | `table_sha256` は、全部の行を並べた配列の正規のJSON（改行なし）のSHA-256で、`table_inline` に依らない。`results_sha256` は配列 `results` のダイジェスト。末尾の改行は入れない |

**キー**

| 番号 | 割れ得る点 | 決め方 |
| --- | --- | --- |
| K1 | 回転の一件のキー | 設計10.3節の例に出るキーだけを、足さず、省かずに出す。最上位は `ablation, alpha, checks, closed_forms, coarse, comparisons, derived, enumeration, family, gap, label, minimality, n, predictors, split, state` の16個。`derived` は `beta, eta, h, irrational, omega, q_beta`。`gap` は `condition, long_gaps, max_gap, points, zero_probability`。`enumeration` は `classes_BC, classes_C, histories, total_probability, zero_histories, zero_probability`。`state` は `table, table_inline, table_sha256`。`minimality` は `horizon` |
| K2 | `closed_forms` | `classes_BC, classes_C, face, full_history, histories` の五つだけ。`run` と `markov_<k>` は入れない |
| K3 | 負の対照の一件のキー | `atoms, checks, family, label, n, predictors, split`。`alpha`、`features`、`invalid_prefixes` は無い |

**`derived` と `gap`（方法F。$\alpha$ と $h$ だけから計算し、列挙の結果を使わない）**

| 番号 | 割れ得る点 | 決め方 |
| --- | --- | --- |
| V1 | `derived` | `beta` は $2\alpha$。`h` は $n/2$。`omega` は $\mathrm{frac}(h\alpha)\in[0,1)$。`eta` は、$\omega_h\le\frac12$ なら $\omega_h$、そうでなければ $1-\omega_h$。`irrational` は $d\ge2$。`q_beta` は、$\alpha$ の既約分母 $q_\alpha$ が偶数なら $q_\alpha/2$、奇数なら $q_\alpha$ |
| V2 | $P_h$ と `gap` | $P_h$ は、$0\le s<h$ の $\mathrm{frac}(-s\alpha)$ と $\mathrm{frac}(\frac12-s\alpha)$ の、値の集合。`points` は要素の数。すき間は、昇順に並べた隣どうしの差と、最大の点から1を回って最小の点（0）までの差。`max_gap` は最大。`long_gaps` は $g_i>\eta_h$ のすき間の数（等しいものは数えない）。`zero_probability` は、長いすき間についての $g_i-\eta_h$ の和（無ければ0）。`condition` は `max_gap` $\le\eta_h$ |

**`enumeration` と状態の表（方法E）**

| 番号 | 割れ得る点 | 決め方 |
| --- | --- | --- |
| E1 | 区画 | $P_{n+1}$（$0\le t\le n$）の点で区切る。区画は $[b_i,b_{i+1})$ で、最後は $[b_{\max},1)$（0は必ず点なので、円周をまたぐ区画は無い）。区画の列 $x_0..x_n$ は、中点での定義の値。同じ $x_0..x_{n-1}$ の区画をまとめ、重み $w$ と、$x_n=1$ の重み $w_1$ を足す |
| E2 | `enumeration` | `histories` は、重みが正の $x_0..x_{n-1}$ の種類の数。`total_probability` は重みの和。`zero_histories` と `zero_probability` は、$D_n$ が全部0の列の数と重みの和。`classes_C`、`classes_BC` は、$D_n$、$(B,D_n)$ の値の種類の数 |
| E3 | 特徴の細部 | $c(s)$ は $0\le s\le h$。$T$ は $n$ 枚の表の数。$d(s)=2c(s)-T$。$D_n$ は $s=0..h-1$。$Z_n$ は $0\le s<h$ のうち $\lvert d(s)\rvert\le1$ の位置（$s=h$ は入れない）。$s^*$ はその最小。$\Sigma_n$ は $d(0..h-1)$ の符号。$c_{2,0}$ は偶数の時刻（$t=0,2,\dots$）の表の数、$c_{2,1}$ は奇数の時刻。連の長さは、末尾から同じ面が続く個数で、$x_{n-1}$ を含めて数える |
| T1 | 状態の表 | 列ごとに一行。行のキーは `B, D, history, p, w`。並びは `history` の文字列の昇順。`history` は $x_0$ を先頭にした `0` と `1` の文字列。`B` は $x_{n-1}$。`D` は $d(0),\dots,d(h-1)$ の整数の文字列の配列。`p` は $w_1/w$。`table_inline` は $n\le34$ で `true`。$n>34$ では `table` を `[]` にする |

**`predictors`**

| 番号 | 割れ得る点 | 決め方 |
| --- | --- | --- |
| P1 | キー | `none, face, count, count_face, run`、`markov_<k>`（$k\in\{1,2,3,5,8\}$ のうち $k\le n$ の全部）、`BV` は、`brier, classes, table` を持つ。`C, BC, BVC, BZ, BS, BG, full_history` は、`brier` と `classes` だけ |
| P2 | 表と `key` | 行は `{"key":…,"p":…,"w":…}`。重みが正の区分だけ。`key` は、`none` が `""`、`face` が `B=<b>`、`count` が `c=<T>`、`count_face` が `c=<T>\|B=<b>`、`run` が `B=<b>\|r=<連の長さ>`、`markov_<k>` が $x_{n-k}..x_{n-1}$ を左から書いた文字列、`BV` が `B=<b>\|c20=<c_{2,0}>\|c21=<c_{2,1}>`（`\|` は縦棒の一文字）。数は十進で0を詰めない。行は `key` のバイトの昇順で、数としては並べない（`c=10` は `c=2` より前） |
| P3 | 表を持たない予測の区分 | `C` は $D_n$、`BC` は $(B,D_n)$、`BVC` は $(B,c_{2,0},c_{2,1},D_n)$、`BZ` は $(B,Z_n)$（集合として）、`BS` は $(B,s^*)$、`BG` は $(B,\Sigma_n)$、`full_history` は列。区分のキーの書き方は出力に出ないので、実装が決める。文字列をキーにする場合は、区切りを入れて、違う値が同じ文字列にならないようにする |
| P4 | `classes` と `brier` | `classes` は、重みが正の区分の数。`brier` は、区分ごとの $w_1(w-w_1)/w$ の和。どちらも方法Eの値 |

**`closed_forms`、`comparisons`、`ablation`、`coarse`**

| 番号 | 割れ得る点 | 決め方 |
| --- | --- | --- |
| F1 | `closed_forms` の値 | `face` は $\beta(1-\beta)$。`full_history` は F0 の4で $k=n$（$c=\mathrm{frac}(-n\alpha)$ が $P_n$ の点なら0。そうでなければ、$P_n$ の両隣までの距離 $a,b$ から $2ab/(a+b)$。両隣は円周として数える）。`histories` は、無理数なら $2n$、有理数なら $2\min(n,q_\beta)$。`classes_C` は `histories` $-\mu_h+\mathbf 1\{\mu_h\ge1\}$、`classes_BC` は `histories` $-\mu_h+2\cdot\mathbf 1\{\mu_h\ge2\}$。$\mu_h$ は `gap.long_gaps` |
| M1 | `comparisons` | `none, face, count, count_face, run`、`markov_<k>`（$k$ の昇順）、`BV` の順に、全部を載せる。要素のキーは `baseline, gap, strict`。`gap` は方法Eの $R(\text{基準})-R(B,D_n)$、`strict` は `gap` が正であること。`C, BC, BVC, BZ, BS, BG, full_history` は載せない |
| M2 | `ablation` | `C_after_B`、`V_after_B`、`C_after_BV`、`V_after_BC` の順。要素のキーは `gap, name, strict`。`gap` は設計10.3節の式、`strict` は `gap` が正であること |
| M3 | `coarse` | `BZ`、`BS`、`BG` の順。要素のキーは `equals_full, feature, gap_over_face, gap_to_full, strict_over_face`。`strict_over_face` は `gap_over_face` が正であること。**`equals_full` は `gap_to_full` が0であること（riskの一致）で、区分の数の一致ではない** |

**`minimality.horizon`**

| 番号 | 割れ得る点 | 決め方 |
| --- | --- | --- |
| H1 | 状態と未来の区切り | 状態は $P_n$ の区画（$0\le t<n$ の区切りで作る。列と一対一）。境界を $s_0=0<s_1<\dots<s_{m-1}$ と並べる（$m\ge4$）。長さ $L$ の未来の区切りは、$n\le t<n+L$ の $\mathrm{frac}(-t\alpha)$ と $\mathrm{frac}(\frac12-t\alpha)$ |
| H2 | 「分ける」の判定 | 隣り合う二つの状態の組（最後と最初も隣り合う）の全部で、開区間 $(s_i,s_{i+2})$（添字は $m$ を法とし、円周として数える）に、未来の区切りが一つ以上あること。両端は含めない。二つの状態の間の境界 $s_{i+1}$ にちょうど重なる区切りは、入っていると数える。前の定理の R4 の補題の条件と同じ内容である |
| H3 | 値 | $L\in\{2,4,8,\dots,65536\}$ のうち、H2 を満たす最小のものを、整数の文字列で書く。無ければ `"not_found"`。$d\ge2$ かつ $n>160$ のときは、探さずに `"not_computed"` |
| H4 | 未来の分布の全列挙 | $P_{n+L}$ の区画で方法Eと同じ全列挙を行い、状態ごとに、$(x_n,\dots,x_{n+L-1})$ の条件付き分布（未来の列と、状態の重みで割った確率の組の集合）を作る。二つの状態の分布が「同じ」とは、この集合が等しいこと |

**負の対照**

| 番号 | 割れ得る点 | 決め方 |
| --- | --- | --- |
| Z1 | 原子と予測 | 長さ $n$ の全ての二値列と、次の一回の2通りを並べる。`atoms` は数えた原子の数。`predictors` のキーは `face, count, count_face, run`、`markov_<k>`（$k\le n$）、`BV, C, BC, BVC, BZ, BS, BG, full_history`（`none` は入れない）。値のキーは `all_half, brier, classes`。区分の作り方は P2、P3 と同じで、特徴は列だけから計算する。`all_half` は、その予測の全ての区分で、次が表の原子がちょうど半分であること。`brier` は、区分ごとの $N_1(N-N_1)/N$ の和を `atoms` で割った分数 |
| Z2 | check | `all_prefixes_kept` は `atoms` $=2^{n+1}$。`every_bucket_exactly_half` は全ての予測の `all_half`。`every_risk_is_quarter` は全ての予測の `brier` が $\frac14$。`iid_class_counts_match` は `C` の `classes` が $3^h$、`BC` が $4\cdot3^{h-1}$。`necklace_bisection_exists` は、全ての列で $Z_n$ が空でなく、$T$ が偶数の列では $d(s)=0$ となる $0\le s<h$ があること。五つとも、いつも適用する |

**同点、`select-holdout`、コマンド**

| 番号 | 割れ得る点 | 決め方 |
| --- | --- | --- |
| S0 | 同点 | riskが等しければ `strict` は `false`。すき間が $\eta_h$ に等しければ長いすき間に数えない。区画と弧は左端を含み右端を含まない。厳密な数の等しさは、既約の形の一致で判定する。表の行の鍵（`key`、`history`）は重ならないので、並びに同点は無い |
| S1 | `select-holdout` | 種は小文字の十六進64桁（違えば終了コード2）。層ごとに、候補のラベルを全部作り、`sha256(seed_hex + ":" + label)`（ASCII）の十六進の文字列の昇順に並べ、決めた件数をとる。同じハッシュなら `label` の昇順。出力は `{"cases":[…],"schemaVersion":"1"}` の正規のJSONと改行で、`cases` は設計9.4節の表の層の順（`fc-irr-first-false`、`fc-irr-first-true`、`fc-irr-small`、`fc-irr-medium`、`fc-irr-large`、`fc-cyc`、`fc-rat-const`、`fc-rat-full`、`fc-rat-short`、`iid-fc`）、層の中はハッシュの昇順。出力は、そのまま `run` の入力になる |
| S2 | 候補の一件の形 | `split` は `holdout`。`rot-irr:d=<d>:c=<c>:n=<n>` の `alpha` は、$a=-\lfloor\sqrt d\rfloor/c$ を既約にした分数、$b=1/c$、`d`。`rot-cyc:k=<k>` は $a=1/(4k)$、$b=0$、`d` は1、`n` は $4k$。`rot-rat:p=<p>:q=<q>:n=<n>` は $a=p/q$。`iid-fc:n=<n>` は `family, label, n, split` だけ。層の不等式は整数の比較で調べる（7.1節） |
| S3 | `run`、`write-artifact`、`check-artifact` | `run` の標準出力は `{"results":[…],"results_sha256":"…","schemaVersion":"1"}` の正規のJSONと改行。`write-artifact` は、前の採用案の S2 と同じ（`{"meta":…,"results":…,"results_sha256":…,"schemaVersion":"1"}`。`meta` は実装Aだけが書き、照合の対象にしない） |
| S4 | 終了コード1のとき | 出力は全部書く。Nodeは `process.exit()` を呼ばず、`process.exitCode` を設定して終わる |

### 4.2 check ごとの、真にする条件と、適用しない条件

回転の check は23個、負の対照は5個（Z2）。いつも全部のキーを出す。適用の判定は、入力の量、方法Fの `gap`、`horizon` の値だけから決め、ラベルや計算の成否では決めない。「E」は方法Eの値、「F」は方法Fの値である。$R(\cdot)$ は `predictors` の `brier`（E）。

| 番号 | 名前 | 真にする条件 | `"not_applicable"` にする条件 |
| --- | --- | --- | --- |
| C1 | `total_probability_is_one` | `enumeration.total_probability` が1 | — |
| C2 | `history_count_matches` | `enumeration.histories` が `closed_forms.histories` に等しい | — |
| C3 | `complement_symmetry` | 全ての列で、補数の列が到達可能で、重みが等しい。かつ、$Z_n$ だけで作った区分と、$s^*$ だけで作った区分（$B$ を足さない）の全部で、$2w_1=w$ | — |
| C4 | `bias_definition_consistent` | 全ての列で、$d(h)=-d(0)$。$0\le s<h$ で $d(s+1)-d(s)=2e_s$ と $\sum_{j<s}e_j-\sum_{j\ge s}e_j=d(s)$。$0\le s\le h$ で $d(s)\equiv T\pmod2$。$Z_n$ が空でない | — |
| C5 | `arc_rule_matches` | 方法Eの全ての区画の、左端と中点の $\Phi$ について、$0\le s<h$ で、$z_s=\mathrm{frac}(\Phi+s\alpha)$ が $A_+$ にあれば $+1$、$A_-$ にあれば $-1$、どちらでもなければ0、という値が、その区画の列の $e_s$ に等しい | — |
| C6 | `nonzero_bias_determines_history` | $D_n$ が全部0でない列の $D_n$ が、互いに全部違う（そのような列が無ければ真） | — |
| C7 | `zero_histories_are_squares` | 全ての列で、「$D_n$ が全部0」の真偽が「$x_0..x_{h-1}$ と $x_h..x_{n-1}$ が同じ並び」の真偽と同じ | — |
| C8 | `zero_probability_closed_form` | `enumeration.zero_probability` が `gap.zero_probability` に等しく、`enumeration.zero_histories` が `gap.long_gaps` に等しく、`gap.long_gaps` が偶数 | — |
| C9 | `class_counts_match` | `enumeration` の `classes_C` と `classes_BC` が、`closed_forms` の同じ名前の値に等しい | — |
| C10 | `gap_condition_matches_bijection` | `gap.condition`（F）、「`gap.long_gaps` が0」（F）、「`zero_histories` が0」（E）、「`classes_C` が `histories` に等しい」（E）の真偽が全部同じ。かつ、「`classes_BC` が `histories` に等しい」（E）の真偽が「`gap.long_gaps` $\le2$」と同じ | — |
| C11 | `first_turn_formula` | $(2h-1)\alpha<\frac12$ なら、`gap.long_gaps` が2で、`gap.zero_probability` が $1-(4h-2)\alpha$。そうでなければ、`gap.long_gaps` が0 | $h\alpha>\frac12$（実数として比べる） |
| C12 | `rational_full_period_dichotomy` | 「`gap.long_gaps` が0」の真偽が「$q_\alpha\nmid h$」と同じ。$q_\alpha\mid h$ なら `enumeration.classes_C` が1 | $d\ge2$、または $h<q_\beta$ |
| C13 | `face_risk_closed_form` | $R(\mathrm{face})$ が `closed_forms.face` に等しい | — |
| C14 | `full_history_risk_closed_form` | $R(\mathrm{full\_history})$ が `closed_forms.full_history` に等しい | — |
| C15 | `state_risk_equals_full_history` | $R(\mathrm{BC})=R(\mathrm{BVC})=R(\mathrm{full\_history})$。`gap.long_gaps` が0なら $R(\mathrm{C})$ も等しい | `gap.long_gaps` が2より大きい |
| C16 | `strict_over_face_matches_theorem` | 「$R(\mathrm{face})-R(\mathrm{BC})>0$」の真偽が「$\eta_h\ne0$」と同じ | — |
| C17 | `strict_over_run_matches_theorem` | 「$R(\mathrm{run})-R(\mathrm{BC})>0$」の真偽が「$\mathrm{frac}(1/\beta)\ne0$ かつ $n\ge2\lfloor1/\beta\rfloor+1$」と同じ（$1/\beta$ は $\mathbb Q(\sqrt d)$ の逆数で厳密に） | `gap.long_gaps` が2より大きい |
| C18 | `no_predictor_beats_full_history` | `predictors` の全部（`none` を含む）で $R\ge R(\mathrm{full\_history})$ | — |
| C19 | `coarse_chain_holds` | $R_H\le R(\mathrm{BC})\le R(\mathrm{BZ})\le R(\mathrm{BS})\le R(\mathrm{face})$、$R(\mathrm{BC})\le R(\mathrm{BG})\le R(\mathrm{face})$、$R(\mathrm{BVC})\le R(\mathrm{BC})$、$R(\mathrm{BVC})\le R(\mathrm{BV})\le R(\mathrm{face})$（$R_H$ は $R(\mathrm{full\_history})$） | — |
| C20 | `future_partition_separates_states` | `horizon` が整数の文字列（`"not_found"` なら偽） | $d\ge2$ かつ $n>160$（このとき `horizon` は `"not_computed"`） |
| C21 | `future_laws_brute_force_agrees` | `horizon` の $L$ で、全ての状態の組の分布が違う（H4）。$L\ge4$ なら、$L/2$ で、分布が同じ組が一つ以上ある | $n>21$、または `horizon` が数でない、または1024より大きい |
| C22 | `cyclic_reproduction` | $k=n/4$ として、`enumeration.histories` が $4k$、$R(\mathrm{face})=\frac{2k-1}{4k^2}$、$R(\mathrm{BZ})=R(\mathrm{BS})=R(\mathrm{C})=R(\mathrm{BC})=R(\mathrm{run})=R(\mathrm{full\_history})=0$、$R(\mathrm{BV})=R(\mathrm{face})$ | 「$d=1$、$\alpha$ の分子が1、分母が4の倍数、$n$ が分母に等しい」でない。ラベルが `rot-rat` でも、この値なら適用する |
| C23 | `cyclic_fingerprint_correspondence` | 全ての列で、$Z_n$ がちょうど一つの位置。観測した $n$ 枚を円環にし、始まり $u=0..n-1$、長さ $2k$ の窓のうち表が $k$ 個のものがちょうど二つで、どちらも $2k$ で割った余りが $Z_n$ の位置に等しい。$0\le s<h$ で $e_s=1-2x_s$ | C22 と同じ |

終了コードは、`false` の check が一つでもあれば1、無ければ0。

## 5. バイトの照合点

四件とも、設計の定義から手で計算し、二つの試作の出力と照合した。下のJSONは、4節の決め方に従った `results` の一件ぶんの正規の形で、一行がそのままバイトである（末尾の改行なし）。`split` は四件とも `exploration`。

**四件をこの順に並べた入力に対する `run` の出力の `results_sha256`: `df7867ac6376b7f0a3ba6c8e9ebaa1bbc9d272158790345d0b4b2d30fa3d54e5`**

| 条件 | 一件ぶんのSHA-256 | `state.table_sha256` |
| --- | --- | --- |
| `rot-cyc:k=1` | `d7bf683302a542ac9b6dd0186231cf431f6f10153af579324e08d299ec1a15e4` | `7518658b5bc28789ac61e3273271a155b3bd57f0d48b3a368986ba2fbefda2c6` |
| `rot-rat:p=1:q=6:n=4` | `e8ef9e28c52d543de0ea6461bcfdaced6fded807f9b56124939cdf485aebecc5` | `11186c386c12d275ad8b9427534f5140878c51ef0a45ba707348fa6e34ffaa7b` |
| `rot-alg:d=5:a=3/2:b=-1/2:n=2` | `ac2d1f66f512892894a27a2f9d0eb8d86aa18796631f3d44eea92b2597c3a95b` | `914bfea21a9be61b0d0949c3c8cdf221c73ec5052b166be46f86356c5acb6a07` |
| `iid-fc:n=4` | `f420ab68043f3131740f19c923a083a5edcf53dea1f6c61053a8ddb88b98ab43` | — |

### 5.1 `rot-cyc:k=1`（$\alpha=\frac14$、$n=4$、$h=2$）

$\beta=\frac12$、$q_\beta=2$、$\omega_h=\eta_h=\frac12$。$P_2=P_4=\{0,\frac14,\frac12,\frac34\}$ で、すき間は全部 $\frac14$、$\mu_h=0$。未来の区切り（$t=4,5$）は同じ四点なので、`horizon` は2。

| $\Phi$ の区画 | $x_0..x_3$ | $x_4$ | $c(0),c(1),c(2)$ | $T$ | $D_4$ | $e_0,e_1$ | $Z_4$ | $B$ | $(c_{2,0},c_{2,1})$ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| $[0,\frac14)$ | 0011 | 0 | 0, 1, 2 | 2 | $(-2,0)$ | $1,1$ | $\{1\}$ | 1 | $(1,1)$ |
| $[\frac14,\frac12)$ | 0110 | 0 | 1, 2, 1 | 2 | $(0,2)$ | $1,-1$ | $\{0\}$ | 0 | $(1,1)$ |
| $[\frac12,\frac34)$ | 1100 | 1 | 2, 1, 0 | 2 | $(2,0)$ | $-1,-1$ | $\{1\}$ | 0 | $(1,1)$ |
| $[\frac34,1)$ | 1001 | 1 | 1, 0, 1 | 2 | $(0,-2)$ | $-1,1$ | $\{0\}$ | 1 | $(1,1)$ |

riskは、`none`、`face`、`count`、`count_face`、`markov_1`、`BV` が $\frac14$、ほかは0。23個の check は全部適用され、全部真（$h\alpha=\frac12$ なので C11 が、$h=q_\beta$ なので C12 が適用される）。`predictors` の `none`〜`BV`、`BC`、`BVC`、`full_history` と、`comparisons` は、前の採用案の照合点（同じ $\alpha$ と $n$）の同じ部分と、同じバイトである。

```json
{"ablation":[{"gap":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"name":"C_after_B","strict":true},{"gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"name":"V_after_B","strict":false},{"gap":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"name":"C_after_BV","strict":true},{"gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"name":"V_after_BC","strict":false}],"alpha":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"},"d":"1"},"checks":{"arc_rule_matches":true,"bias_definition_consistent":true,"class_counts_match":true,"coarse_chain_holds":true,"complement_symmetry":true,"cyclic_fingerprint_correspondence":true,"cyclic_reproduction":true,"face_risk_closed_form":true,"first_turn_formula":true,"full_history_risk_closed_form":true,"future_laws_brute_force_agrees":true,"future_partition_separates_states":true,"gap_condition_matches_bijection":true,"history_count_matches":true,"no_predictor_beats_full_history":true,"nonzero_bias_determines_history":true,"rational_full_period_dichotomy":true,"state_risk_equals_full_history":true,"strict_over_face_matches_theorem":true,"strict_over_run_matches_theorem":true,"total_probability_is_one":true,"zero_histories_are_squares":true,"zero_probability_closed_form":true},"closed_forms":{"classes_BC":"4","classes_C":"4","face":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"full_history":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"histories":"4"},"coarse":[{"equals_full":true,"feature":"BZ","gap_over_face":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"gap_to_full":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"strict_over_face":true},{"equals_full":true,"feature":"BS","gap_over_face":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"gap_to_full":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"strict_over_face":true},{"equals_full":true,"feature":"BG","gap_over_face":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"gap_to_full":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"strict_over_face":true}],"comparisons":[{"baseline":"none","gap":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"strict":true},{"baseline":"face","gap":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"strict":true},{"baseline":"count","gap":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"strict":true},{"baseline":"count_face","gap":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"strict":true},{"baseline":"run","gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"strict":false},{"baseline":"markov_1","gap":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"strict":true},{"baseline":"markov_2","gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"strict":false},{"baseline":"markov_3","gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"strict":false},{"baseline":"BV","gap":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"strict":true}],"derived":{"beta":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"eta":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"h":"2","irrational":false,"omega":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"q_beta":"2"},"enumeration":{"classes_BC":"4","classes_C":"4","histories":"4","total_probability":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"zero_histories":"0","zero_probability":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}}},"family":"rotation","gap":{"condition":true,"long_gaps":"0","max_gap":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"points":"4","zero_probability":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}}},"label":"rot-cyc:k=1","minimality":{"horizon":"2"},"n":"4","predictors":{"BC":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"4"},"BG":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"4"},"BS":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"4"},"BV":{"brier":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"classes":"2","table":[{"key":"B=0|c20=1|c21=1","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=1|c20=1|c21=1","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}}]},"BVC":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"4"},"BZ":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"4"},"C":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"4"},"count":{"brier":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"classes":"1","table":[{"key":"c=2","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}}}]},"count_face":{"brier":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"classes":"2","table":[{"key":"c=2|B=0","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"c=2|B=1","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}}]},"face":{"brier":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"classes":"2","table":[{"key":"B=0","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=1","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}}]},"full_history":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"4"},"markov_1":{"brier":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"classes":"2","table":[{"key":"0","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"1","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}}]},"markov_2":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"4","table":[{"key":"00","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"01","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"10","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"11","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}}]},"markov_3":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"4","table":[{"key":"001","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"011","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"100","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"110","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}}]},"none":{"brier":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"classes":"1","table":[{"key":"","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}}}]},"run":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"4","table":[{"key":"B=0|r=1","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=0|r=2","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=1|r=1","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=1|r=2","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}}]}},"split":"exploration","state":{"table":[{"B":"1","D":["-2","0"],"history":"0011","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"B":"0","D":["0","2"],"history":"0110","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"B":"1","D":["0","-2"],"history":"1001","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"B":"0","D":["2","0"],"history":"1100","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}}],"table_inline":true,"table_sha256":"7518658b5bc28789ac61e3273271a155b3bd57f0d48b3a368986ba2fbefda2c6"}}
```

SHA-256: `d7bf683302a542ac9b6dd0186231cf431f6f10153af579324e08d299ec1a15e4`

### 5.2 `rot-rat:p=1:q=6:n=4`（$\alpha=\frac16$、$n=4$、$h=2$。最初の一周の境目）

$\beta=\frac13$、$q_\beta=3$、$\omega_h=\eta_h=\frac13$。$P_2=\{0,\frac13,\frac12,\frac56\}$ で、すき間は $\frac13,\frac16,\frac13,\frac16$。最大のすき間が $\eta_h$ にちょうど等しいので、`long_gaps` は0、`condition` は `true`。$P_4=P_5$ は $\frac16$ きざみの六点。

| $\Phi$ の区画 | $x_0..x_3$ | $x_4$ | $T$ | $D_4$ | $Z_4$ | $s^*$ | $B$ | $(c_{2,0},c_{2,1})$ | 連 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| $[0,\frac16)$ | 0001 | 1 | 1 | $(-1,-1)$ | $\{0,1\}$ | 0 | 1 | $(0,1)$ | 1 |
| $[\frac16,\frac13)$ | 0011 | 1 | 2 | $(-2,0)$ | $\{1\}$ | 1 | 1 | $(1,1)$ | 2 |
| $[\frac13,\frac12)$ | 0111 | 0 | 3 | $(-1,1)$ | $\{0,1\}$ | 0 | 1 | $(1,2)$ | 3 |
| $[\frac12,\frac23)$ | 1110 | 0 | 3 | $(1,1)$ | $\{0,1\}$ | 0 | 0 | $(2,1)$ | 1 |
| $[\frac23,\frac56)$ | 1100 | 0 | 2 | $(2,0)$ | $\{1\}$ | 1 | 0 | $(1,1)$ | 2 |
| $[\frac56,1)$ | 1000 | 1 | 1 | $(1,-1)$ | $\{0,1\}$ | 0 | 0 | $(1,0)$ | 3 |

riskは、`none` $\frac14$、`face` と `markov_1` $\frac29$、`count` $\frac1{12}$、`markov_2`、`BZ`、`BS` $\frac16$、ほかは0（設計15節の値と同じ）。`horizon` は4: $L=2$ の未来の区切りは $\{\frac16,\frac13,\frac23,\frac56\}$ で、開区間 $(\frac13,\frac23)$ に一つも入らない（状態 0111 と 1110 は、次の二枚がどちらも 00）。$L=4$ で六点が全部そろう。適用しない check は、C12（$h<q_\beta$）、C22、C23 の三つ。$(2h-1)\alpha=\frac12$ なので、C11 は「そうでなければ」の側で真。

```json
{"ablation":[{"gap":{"a":{"den":"9","num":"2"},"b":{"den":"1","num":"0"}},"name":"C_after_B","strict":true},{"gap":{"a":{"den":"9","num":"2"},"b":{"den":"1","num":"0"}},"name":"V_after_B","strict":true},{"gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"name":"C_after_BV","strict":false},{"gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"name":"V_after_BC","strict":false}],"alpha":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"},"d":"1"},"checks":{"arc_rule_matches":true,"bias_definition_consistent":true,"class_counts_match":true,"coarse_chain_holds":true,"complement_symmetry":true,"cyclic_fingerprint_correspondence":"not_applicable","cyclic_reproduction":"not_applicable","face_risk_closed_form":true,"first_turn_formula":true,"full_history_risk_closed_form":true,"future_laws_brute_force_agrees":true,"future_partition_separates_states":true,"gap_condition_matches_bijection":true,"history_count_matches":true,"no_predictor_beats_full_history":true,"nonzero_bias_determines_history":true,"rational_full_period_dichotomy":"not_applicable","state_risk_equals_full_history":true,"strict_over_face_matches_theorem":true,"strict_over_run_matches_theorem":true,"total_probability_is_one":true,"zero_histories_are_squares":true,"zero_probability_closed_form":true},"closed_forms":{"classes_BC":"6","classes_C":"6","face":{"a":{"den":"9","num":"2"},"b":{"den":"1","num":"0"}},"full_history":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"histories":"6"},"coarse":[{"equals_full":false,"feature":"BZ","gap_over_face":{"a":{"den":"18","num":"1"},"b":{"den":"1","num":"0"}},"gap_to_full":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}},"strict_over_face":true},{"equals_full":false,"feature":"BS","gap_over_face":{"a":{"den":"18","num":"1"},"b":{"den":"1","num":"0"}},"gap_to_full":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}},"strict_over_face":true},{"equals_full":true,"feature":"BG","gap_over_face":{"a":{"den":"9","num":"2"},"b":{"den":"1","num":"0"}},"gap_to_full":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"strict_over_face":true}],"comparisons":[{"baseline":"none","gap":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"strict":true},{"baseline":"face","gap":{"a":{"den":"9","num":"2"},"b":{"den":"1","num":"0"}},"strict":true},{"baseline":"count","gap":{"a":{"den":"12","num":"1"},"b":{"den":"1","num":"0"}},"strict":true},{"baseline":"count_face","gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"strict":false},{"baseline":"run","gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"strict":false},{"baseline":"markov_1","gap":{"a":{"den":"9","num":"2"},"b":{"den":"1","num":"0"}},"strict":true},{"baseline":"markov_2","gap":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}},"strict":true},{"baseline":"markov_3","gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"strict":false},{"baseline":"BV","gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"strict":false}],"derived":{"beta":{"a":{"den":"3","num":"1"},"b":{"den":"1","num":"0"}},"eta":{"a":{"den":"3","num":"1"},"b":{"den":"1","num":"0"}},"h":"2","irrational":false,"omega":{"a":{"den":"3","num":"1"},"b":{"den":"1","num":"0"}},"q_beta":"3"},"enumeration":{"classes_BC":"6","classes_C":"6","histories":"6","total_probability":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"zero_histories":"0","zero_probability":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}}},"family":"rotation","gap":{"condition":true,"long_gaps":"0","max_gap":{"a":{"den":"3","num":"1"},"b":{"den":"1","num":"0"}},"points":"4","zero_probability":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}}},"label":"rot-rat:p=1:q=6:n=4","minimality":{"horizon":"4"},"n":"4","predictors":{"BC":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"6"},"BG":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"6"},"BS":{"brier":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}},"classes":"4"},"BV":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"6","table":[{"key":"B=0|c20=1|c21=0","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=0|c20=1|c21=1","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=0|c20=2|c21=1","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=1|c20=0|c21=1","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=1|c20=1|c21=1","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=1|c20=1|c21=2","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}}]},"BVC":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"6"},"BZ":{"brier":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}},"classes":"4"},"C":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"6"},"count":{"brier":{"a":{"den":"12","num":"1"},"b":{"den":"1","num":"0"}},"classes":"3","table":[{"key":"c=1","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"3","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"c=2","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"3","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"c=3","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"3","num":"1"},"b":{"den":"1","num":"0"}}}]},"count_face":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"6","table":[{"key":"c=1|B=0","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"c=1|B=1","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"c=2|B=0","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"c=2|B=1","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"c=3|B=0","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"c=3|B=1","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}}]},"face":{"brier":{"a":{"den":"9","num":"2"},"b":{"den":"1","num":"0"}},"classes":"2","table":[{"key":"B=0","p":{"a":{"den":"3","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=1","p":{"a":{"den":"3","num":"2"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}}]},"full_history":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"6"},"markov_1":{"brier":{"a":{"den":"9","num":"2"},"b":{"den":"1","num":"0"}},"classes":"2","table":[{"key":"0","p":{"a":{"den":"3","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"1","p":{"a":{"den":"3","num":"2"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}}]},"markov_2":{"brier":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}},"classes":"4","table":[{"key":"00","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"3","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"01","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"10","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"11","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"3","num":"1"},"b":{"den":"1","num":"0"}}}]},"markov_3":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"6","table":[{"key":"000","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"001","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"011","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"100","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"110","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"111","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}}]},"none":{"brier":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"classes":"1","table":[{"key":"","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}}}]},"run":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"6","table":[{"key":"B=0|r=1","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=0|r=2","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=0|r=3","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=1|r=1","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=1|r=2","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=1|r=3","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}}]}},"split":"exploration","state":{"table":[{"B":"1","D":["-1","-1"],"history":"0001","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"B":"1","D":["-2","0"],"history":"0011","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"B":"1","D":["-1","1"],"history":"0111","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"B":"0","D":["1","-1"],"history":"1000","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"B":"0","D":["2","0"],"history":"1100","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"B":"0","D":["1","1"],"history":"1110","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}}],"table_inline":true,"table_sha256":"11186c386c12d275ad8b9427534f5140878c51ef0a45ba707348fa6e34ffaa7b"}}
```

SHA-256: `e8ef9e28c52d543de0ea6461bcfdaced6fded807f9b56124939cdf485aebecc5`

### 5.3 `rot-alg:d=5:a=3/2:b=-1/2:n=2`（$\alpha=(3-\sqrt5)/2$、$n=2$、$h=1$）

$\beta=3-\sqrt5$、$\omega_h=\eta_h=\alpha$。$P_1=\{0,\frac12\}$ で、すき間は二つとも $\frac12>\eta_h$。`long_gaps` は2、`zero_probability` は $1-2\alpha=-2+\sqrt5$。$D_2=(x_0-x_1)$。$x_2$ が変わる $\Phi$ は $1-2\alpha$ と $\frac32-2\alpha$。

| $\Phi$ の区画 | 長さ $w$ | $x_0x_1$ | $P(x_2=1)$ | $D_2$ | $B$ |
| --- | --- | --- | --- | --- | --- |
| $[0,\frac12-\alpha)$ | $-1+\frac12\sqrt5$ | 00 | 1 | $(0)$ | 0 |
| $[\frac12-\alpha,\frac12)$ | $\frac32-\frac12\sqrt5$ | 01 | $-\frac14+\frac14\sqrt5$ | $(-1)$ | 1 |
| $[\frac12,1-\alpha)$ | $-1+\frac12\sqrt5$ | 11 | 0 | $(0)$ | 1 |
| $[1-\alpha,1)$ | $\frac32-\frac12\sqrt5$ | 10 | $\frac54-\frac14\sqrt5$ | $(1)$ | 0 |

riskは、`face`、`markov_1`、`BZ`、`BS` が $-11+5\sqrt5$、`count` が $\frac34-\frac14\sqrt5$、`C` が $-\frac{17}4+2\sqrt5$（`face` より大きい。設計15節の値と同じ）、列と一対一になる予測（`count_face`、`run`、`markov_2`、`BV`、`BC`、`BVC`、`BG`、`full_history`）が $-\frac{15}4+\frac74\sqrt5$。$Z_2$ はどの列でも $\{0\}$。`horizon` は2。適用しない check は C12、C22、C23。$\mu_h=2$ なので、C15 と C17 は適用される（C15 は $R(\mathrm C)$ を見ない。C17 は、$n=2<2\lfloor1/\beta\rfloor+1=3$ で、両辺とも偽）。

```json
{"ablation":[{"gap":{"a":{"den":"4","num":"-29"},"b":{"den":"4","num":"13"}},"name":"C_after_B","strict":true},{"gap":{"a":{"den":"4","num":"-29"},"b":{"den":"4","num":"13"}},"name":"V_after_B","strict":true},{"gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"name":"C_after_BV","strict":false},{"gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"name":"V_after_BC","strict":false}],"alpha":{"a":{"den":"2","num":"3"},"b":{"den":"2","num":"-1"},"d":"5"},"checks":{"arc_rule_matches":true,"bias_definition_consistent":true,"class_counts_match":true,"coarse_chain_holds":true,"complement_symmetry":true,"cyclic_fingerprint_correspondence":"not_applicable","cyclic_reproduction":"not_applicable","face_risk_closed_form":true,"first_turn_formula":true,"full_history_risk_closed_form":true,"future_laws_brute_force_agrees":true,"future_partition_separates_states":true,"gap_condition_matches_bijection":true,"history_count_matches":true,"no_predictor_beats_full_history":true,"nonzero_bias_determines_history":true,"rational_full_period_dichotomy":"not_applicable","state_risk_equals_full_history":true,"strict_over_face_matches_theorem":true,"strict_over_run_matches_theorem":true,"total_probability_is_one":true,"zero_histories_are_squares":true,"zero_probability_closed_form":true},"closed_forms":{"classes_BC":"4","classes_C":"3","face":{"a":{"den":"1","num":"-11"},"b":{"den":"1","num":"5"}},"full_history":{"a":{"den":"4","num":"-15"},"b":{"den":"4","num":"7"}},"histories":"4"},"coarse":[{"equals_full":false,"feature":"BZ","gap_over_face":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"gap_to_full":{"a":{"den":"4","num":"-29"},"b":{"den":"4","num":"13"}},"strict_over_face":false},{"equals_full":false,"feature":"BS","gap_over_face":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"gap_to_full":{"a":{"den":"4","num":"-29"},"b":{"den":"4","num":"13"}},"strict_over_face":false},{"equals_full":true,"feature":"BG","gap_over_face":{"a":{"den":"4","num":"-29"},"b":{"den":"4","num":"13"}},"gap_to_full":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"strict_over_face":true}],"comparisons":[{"baseline":"none","gap":{"a":{"den":"1","num":"4"},"b":{"den":"4","num":"-7"}},"strict":true},{"baseline":"face","gap":{"a":{"den":"4","num":"-29"},"b":{"den":"4","num":"13"}},"strict":true},{"baseline":"count","gap":{"a":{"den":"2","num":"9"},"b":{"den":"1","num":"-2"}},"strict":true},{"baseline":"count_face","gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"strict":false},{"baseline":"run","gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"strict":false},{"baseline":"markov_1","gap":{"a":{"den":"4","num":"-29"},"b":{"den":"4","num":"13"}},"strict":true},{"baseline":"markov_2","gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"strict":false},{"baseline":"BV","gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"strict":false}],"derived":{"beta":{"a":{"den":"1","num":"3"},"b":{"den":"1","num":"-1"}},"eta":{"a":{"den":"2","num":"3"},"b":{"den":"2","num":"-1"}},"h":"1","irrational":true,"omega":{"a":{"den":"2","num":"3"},"b":{"den":"2","num":"-1"}},"q_beta":"infinite"},"enumeration":{"classes_BC":"4","classes_C":"3","histories":"4","total_probability":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"zero_histories":"2","zero_probability":{"a":{"den":"1","num":"-2"},"b":{"den":"1","num":"1"}}},"family":"rotation","gap":{"condition":false,"long_gaps":"2","max_gap":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"points":"2","zero_probability":{"a":{"den":"1","num":"-2"},"b":{"den":"1","num":"1"}}},"label":"rot-alg:d=5:a=3/2:b=-1/2:n=2","minimality":{"horizon":"2"},"n":"2","predictors":{"BC":{"brier":{"a":{"den":"4","num":"-15"},"b":{"den":"4","num":"7"}},"classes":"4"},"BG":{"brier":{"a":{"den":"4","num":"-15"},"b":{"den":"4","num":"7"}},"classes":"4"},"BS":{"brier":{"a":{"den":"1","num":"-11"},"b":{"den":"1","num":"5"}},"classes":"2"},"BV":{"brier":{"a":{"den":"4","num":"-15"},"b":{"den":"4","num":"7"}},"classes":"4","table":[{"key":"B=0|c20=0|c21=0","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"1","num":"-1"},"b":{"den":"2","num":"1"}}},{"key":"B=0|c20=1|c21=0","p":{"a":{"den":"4","num":"5"},"b":{"den":"4","num":"-1"}},"w":{"a":{"den":"2","num":"3"},"b":{"den":"2","num":"-1"}}},{"key":"B=1|c20=0|c21=1","p":{"a":{"den":"4","num":"-1"},"b":{"den":"4","num":"1"}},"w":{"a":{"den":"2","num":"3"},"b":{"den":"2","num":"-1"}}},{"key":"B=1|c20=1|c21=1","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"1","num":"-1"},"b":{"den":"2","num":"1"}}}]},"BVC":{"brier":{"a":{"den":"4","num":"-15"},"b":{"den":"4","num":"7"}},"classes":"4"},"BZ":{"brier":{"a":{"den":"1","num":"-11"},"b":{"den":"1","num":"5"}},"classes":"2"},"C":{"brier":{"a":{"den":"4","num":"-17"},"b":{"den":"1","num":"2"}},"classes":"3"},"count":{"brier":{"a":{"den":"4","num":"3"},"b":{"den":"4","num":"-1"}},"classes":"3","table":[{"key":"c=0","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"1","num":"-1"},"b":{"den":"2","num":"1"}}},{"key":"c=1","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"1","num":"3"},"b":{"den":"1","num":"-1"}}},{"key":"c=2","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"1","num":"-1"},"b":{"den":"2","num":"1"}}}]},"count_face":{"brier":{"a":{"den":"4","num":"-15"},"b":{"den":"4","num":"7"}},"classes":"4","table":[{"key":"c=0|B=0","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"1","num":"-1"},"b":{"den":"2","num":"1"}}},{"key":"c=1|B=0","p":{"a":{"den":"4","num":"5"},"b":{"den":"4","num":"-1"}},"w":{"a":{"den":"2","num":"3"},"b":{"den":"2","num":"-1"}}},{"key":"c=1|B=1","p":{"a":{"den":"4","num":"-1"},"b":{"den":"4","num":"1"}},"w":{"a":{"den":"2","num":"3"},"b":{"den":"2","num":"-1"}}},{"key":"c=2|B=1","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"1","num":"-1"},"b":{"den":"2","num":"1"}}}]},"face":{"brier":{"a":{"den":"1","num":"-11"},"b":{"den":"1","num":"5"}},"classes":"2","table":[{"key":"B=0","p":{"a":{"den":"1","num":"3"},"b":{"den":"1","num":"-1"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=1","p":{"a":{"den":"1","num":"-2"},"b":{"den":"1","num":"1"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}}]},"full_history":{"brier":{"a":{"den":"4","num":"-15"},"b":{"den":"4","num":"7"}},"classes":"4"},"markov_1":{"brier":{"a":{"den":"1","num":"-11"},"b":{"den":"1","num":"5"}},"classes":"2","table":[{"key":"0","p":{"a":{"den":"1","num":"3"},"b":{"den":"1","num":"-1"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"1","p":{"a":{"den":"1","num":"-2"},"b":{"den":"1","num":"1"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}}]},"markov_2":{"brier":{"a":{"den":"4","num":"-15"},"b":{"den":"4","num":"7"}},"classes":"4","table":[{"key":"00","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"1","num":"-1"},"b":{"den":"2","num":"1"}}},{"key":"01","p":{"a":{"den":"4","num":"-1"},"b":{"den":"4","num":"1"}},"w":{"a":{"den":"2","num":"3"},"b":{"den":"2","num":"-1"}}},{"key":"10","p":{"a":{"den":"4","num":"5"},"b":{"den":"4","num":"-1"}},"w":{"a":{"den":"2","num":"3"},"b":{"den":"2","num":"-1"}}},{"key":"11","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"1","num":"-1"},"b":{"den":"2","num":"1"}}}]},"none":{"brier":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"classes":"1","table":[{"key":"","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}}}]},"run":{"brier":{"a":{"den":"4","num":"-15"},"b":{"den":"4","num":"7"}},"classes":"4","table":[{"key":"B=0|r=1","p":{"a":{"den":"4","num":"5"},"b":{"den":"4","num":"-1"}},"w":{"a":{"den":"2","num":"3"},"b":{"den":"2","num":"-1"}}},{"key":"B=0|r=2","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"1","num":"-1"},"b":{"den":"2","num":"1"}}},{"key":"B=1|r=1","p":{"a":{"den":"4","num":"-1"},"b":{"den":"4","num":"1"}},"w":{"a":{"den":"2","num":"3"},"b":{"den":"2","num":"-1"}}},{"key":"B=1|r=2","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"1","num":"-1"},"b":{"den":"2","num":"1"}}}]}},"split":"exploration","state":{"table":[{"B":"0","D":["0"],"history":"00","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"1","num":"-1"},"b":{"den":"2","num":"1"}}},{"B":"1","D":["-1"],"history":"01","p":{"a":{"den":"4","num":"-1"},"b":{"den":"4","num":"1"}},"w":{"a":{"den":"2","num":"3"},"b":{"den":"2","num":"-1"}}},{"B":"0","D":["1"],"history":"10","p":{"a":{"den":"4","num":"5"},"b":{"den":"4","num":"-1"}},"w":{"a":{"den":"2","num":"3"},"b":{"den":"2","num":"-1"}}},{"B":"1","D":["0"],"history":"11","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"1","num":"-1"},"b":{"den":"2","num":"1"}}}],"table_inline":true,"table_sha256":"914bfea21a9be61b0d0949c3c8cdf221c73ec5052b166be46f86356c5acb6a07"}}
```

SHA-256: `ac2d1f66f512892894a27a2f9d0eb8d86aa18796631f3d44eea92b2597c3a95b`

### 5.4 `iid-fc:n=4`

原子は32個。区分の数は、`face` 2、`count` 5、`count_face` 8、`run` 8、`markov_1` 2、`markov_2` 4、`markov_3` 8、`BV` 12、`C` 9（$=3^2$）、`BC` 12（$=4\cdot3$）、`BVC` 16、`BZ` 6、`BS` 4、`BG` 12、`full_history` 16。`BZ` の六つは、$(B,Z_4)$ が $(0,\{0,1\})$、$(1,\{0,1\})$、$(0,\{0\})$、$(1,\{0\})$、$(0,\{1\})$、$(1,\{1\})$。

```json
{"atoms":"32","checks":{"all_prefixes_kept":true,"every_bucket_exactly_half":true,"every_risk_is_quarter":true,"iid_class_counts_match":true,"necklace_bisection_exists":true},"family":"iid_control","label":"iid-fc:n=4","n":"4","predictors":{"BC":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"12"},"BG":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"12"},"BS":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"4"},"BV":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"12"},"BVC":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"16"},"BZ":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"6"},"C":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"9"},"count":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"5"},"count_face":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"8"},"face":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"2"},"full_history":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"16"},"markov_1":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"2"},"markov_2":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"4"},"markov_3":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"8"},"run":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"8"}},"split":"exploration"}
```

SHA-256: `f420ab68043f3131740f19c923a083a5edcf53dea1f6c61053a8ddb88b98ab43`

### 5.5 参考の値（片方の提案だけの値。二つの実装が食い違ったときの三つ目の値）

登録した入力のうち `split` が `exploration` の31件を、登録の順に並べた `run` の `results_sha256`: `e3ff8c3ded032f52b2fa15068e8780998866bd43924a282b9d2ad59715358bf4`。一件ごとの値は次のとおり（二つの試作で同じバイト）。

| 条件 | 一件ぶんのSHA-256 |
| --- | --- |
| `rot-alg:d=5:a=3/2:b=-1/2:n=2` | `ac2d1f66f512892894a27a2f9d0eb8d86aa18796631f3d44eea92b2597c3a95b` |
| `rot-alg:d=5:a=3/2:b=-1/2:n=8` | `6e002b2b6539f09860f8d4b0e9fc0c0347010166cbcbe55a844771f55ec43208` |
| `rot-alg:d=5:a=3/2:b=-1/2:n=10` | `e44868ac844528c61193d5129c6da6db0cc5484c989906fc08df4161995bbd35` |
| `rot-alg:d=5:a=3/2:b=-1/2:n=16` | `337a21b7216d4005124caf47cbbf3d1d79279c21981746ae9c093d992b07438f` |
| `rot-alg:d=5:a=3/2:b=-1/2:n=24` | `de0fb8f54317c150ff40451ba2f211e3dce9a8c04ef471e7fe910e3b13d47c5a` |
| `rot-alg:d=5:a=3/2:b=-1/2:n=64` | `8d72e27ab56e2db4e382d0d9a7af9f654df1c0dc13d7e778c161a382b9c3472c` |
| `rot-alg:d=2:a=-1:b=1:n=34` | `c6d7a188eee365079a45230f39852a7fdfaa8fc45abd57165561c27df71f9911` |
| `rot-alg:d=2:a=-1:b=1:n=40` | `f6024d53e8100ebe82e77a546f07a0973eb887a98738c4e49d4913c8d55df972` |
| `rot-alg:d=2:a=-1:b=1:n=58` | `7b79c8a4c263a32c084d1933edfbeebcd63901bc4ef0a4f7ba5685d3989b8499` |
| `rot-irr:d=2:c=4:n=18` | `8c1bdcada35a163937f27920d50f2cc70f697ce40019eb0b08c668f66028d045` |
| `rot-irr:d=2:c=4:n=30` | `a6297e79a4d9d010292bc8bfb613c7614078b7324bb54fe9b12278c93406c29c` |
| `rot-rat:p=144:q=377:n=8` | `926118e05fd52b4836d95f3167def926cee4ca648aa61c4588b591b1d2063b33` |
| `rot-rat:p=144:q=377:n=10` | `42333bac5bcfaeafa5b48315c34856dce37f7a95ae5e9b3a206f1e43c4252edc` |
| `rot-rat:p=144:q=377:n=16` | `80b83261b92ce3b83d9666a468657f2b329c628ead72739289582e56c5fa715f` |
| `rot-rat:p=144:q=377:n=24` | `f11673e1934d374a39e4f366035527602c728656be326791205921caa55849b9` |
| `rot-rat:p=144:q=377:n=64` | `7cc86cc9a23aba5635fe0ef9377e04b82c6640326e0c42215599cc14cf872db7` |
| `rot-cyc:k=1` | `d7bf683302a542ac9b6dd0186231cf431f6f10153af579324e08d299ec1a15e4` |
| `rot-cyc:k=2` | `ca2cf97ac2f5c65c6086a5112e6596bed0dfef77a6567ae7d23e3718f8e8ff77` |
| `rot-cyc:k=3` | `6fdd070a1ef04d2c8ef34b924761e6f9aec0a2e2eb58fa0166dfcd3c12ede63f` |
| `rot-cyc:k=4` | `cdcfcc4d58b37bc61f04fc0285f55698ba846f48e3c8b2e120a13b1960797621` |
| `rot-cyc:k=5` | `588c2401ad159de9c7ad424539cbb769c808efb52740442a1a76bea6599822a2` |
| `rot-cyc:k=6` | `55900886ef98494d62e558d8558f68e49c154e216054ca8be22a1622d13e2d41` |
| `rot-rat:p=1:q=3:n=6` | `017d4e86fb25906716b9c355eb7807e8a6dec72ec8ca711397012ca3144af445` |
| `rot-rat:p=1:q=4:n=8` | `b12c57ccf6e0382b7f59b887081fc4e13375e335f9a0790085fe63b48463a466` |
| `rot-rat:p=1:q=8:n=16` | `0b2f2a33558548e6a85c6d123fef5542323595eb6364e7c4803174c643765088` |
| `rot-rat:p=3:q=8:n=6` | `d11063f7170fb246e2afe7e25f4b7cfc8bd82286d62cdda4df43bc32dcfe9e0a` |
| `rot-rat:p=3:q=10:n=10` | `07f8a5f0285d8f6898564819fda3467778b507cfa9e1e6734e60bdde35d8daff` |
| `rot-rat:p=1:q=6:n=4` | `e8ef9e28c52d543de0ea6461bcfdaced6fded807f9b56124939cdf485aebecc5` |
| `rot-rat:p=311:q=1009:n=6` | `3f057c18b387dd18e101e57672736c7c18f0d67ab9852ef6718fda4c6397941a` |
| `iid-fc:n=8` | `f72b15ad0beec78238562b3bec9400d462cd3f3925afd4ba64736ba643a3f7fd` |
| `iid-fc:n=12` | `d07d08c4275b1d7d0e6b37e8ffd863039bc929e87a8fa22167eef9595c352002` |

### 5.6 値ではなく、決め方に依る項目

確率、risk、区分の数、`horizon` の値は、手計算と二つの試作が一致しており、不確かな項目は無い。次は、4節の決め方が変われば変わる。

- `closed_forms` のキーの集合（K2）。
- `coarse` の `equals_full`（M3）。四件では、二つの読みで値は同じである。
- `comparisons` に `BV` を入れ、表を持たない予測を入れない点（M1）。
- 負の対照に `none` を入れない点（Z1）。
- `state.table_sha256` の対象（N6）と、状態の表の並び（T1）。

## 6. 封印の前の照合に使う条件

Commanderが、二つの実装が登録した91件で一致した後、封印の前に行う（前の採用案と同じ手続き。証拠には数えない）。下の条件は、登録した91件にも、9.4節の候補にも無い。回転数そのものが、validationと候補のどの回転数とも違う。

**(1) `checks/conformance-request.json`（16件。終了コード0を期待する。出力のバイトを比べる）**

| # | 条件 | 通す分岐 | 封印の後に初めて通るか |
| ---: | --- | --- | --- |
| 1 | `rot-alg:d=5:a=3/2:b=-1/2:n=200` | 無理数で $n>160$。`horizon` が `"not_computed"`、C20 が適用されない。状態の表を出力に入れない | 初めて（`fc-irr-large`） |
| 2 | `rot-alg:d=5:a=3/2:b=-1/2:n=178` | 同じ大きさで、すき間の条件を満たさない（$\mu_h=144$）。C15、C17、C20、C21 が同時に適用されない | 初めて（`fc-irr-large`） |
| 3 | `rot-irr:d=282:c=3:n=160` | 三桁の $d$。`horizon` を探す最大の $n$ で、値が16384 | 大きさは初めて（`fc-irr-medium`）。登録の無理数は $d\le14$ |
| 4 | `rot-irr:d=203:c=3:n=4` | 最初の一周で $\mu_h=2$（`fc-irr-first-false` の形） | 登録にもある形（設計9.2節）。値の種類を増やす |
| 5 | `rot-irr:d=203:c=3:n=8` | 最初の一周で $\mu_h=0$（`fc-irr-first-true` の形） | 同上 |
| 6 | `rot-rat:p=1:q=28:n=28` | ラベルが `rot-rat` で、値が周期ネックレスの条件。C22、C23 を値で適用する | 登録にも候補にも無い形（候補は、この形を除いている）。決め方そのものの照合 |
| 7 | `rot-rat:p=1:q=5:n=8` | `BZ` のriskが列の全体と等しく（0）、区分の数は違う（8と10）。`equals_full` の二つの読みを見分ける | 登録の探索31件では見分けがつかない |
| 8 | `rot-rat:p=127:q=331:n=1324` | 分母が奇数で $n=4q$。特徴が定数（$\mu_h=662$）。候補のどれよりも大きい $n$ | 大きさは初めて（`fc-rat-const`） |
| 9 | `rot-rat:p=113:q=302:n=302` | 分母が偶数で $n=q$。$\eta_h=\frac12$ で、周期ネックレスでない | 大きさは初めて（`fc-rat-full`） |
| 10 | `rot-rat:p=113:q=302:n=74` | 分母が偶数で $n=2\lfloor q/8\rfloor$。$h<q_\beta$ | 大きさは初めて（`fc-rat-short`） |
| 11 | `rot-rat:p=1:q=1900:n=20` | $n\le21$ で `horizon` がちょうど1024。未来の分布の全列挙の、最大の大きさ | 起き得る（`fc-irr-*` の小さい $n$） |
| 12 | `rot-rat:p=2:q=4999:n=20` | $n\le21$ で `horizon` が2048。C21 が、`horizon` の大きさで適用されない | 起き得る |
| 13 | `rot-cyc:k=200` | $n=800$。候補のどれよりも大きい周期ネックレス | 大きさは初めて（`fc-cyc`） |
| 14 | `iid-fc:n=2` | 負の対照の最小。`markov_<k>` が二つだけ | 登録には無い形（登録は $n\ge8$） |
| 15 | `iid-fc:n=6` | `markov_8` が無い。`BG` の区分（30）が `BC`（36）と違う | 同上 |
| 16 | `iid-fc:n=14` | 登録と候補の外で、validationより小さい最大の大きさ | 大きさ |

試作では、16件とも `false` の check が無く、二つの試作のバイトが一致した。16件をこの順に並べた `results_sha256` は `c2c13c87817a084c148b54759c7e9e59c00b3a27f50a85936fec4590ac624eb5`（参考の値）。一件ごとの値は次のとおり。

| 条件 | 一件ぶんのSHA-256 |
| --- | --- |
| `rot-alg:d=5:a=3/2:b=-1/2:n=200` | `13e9cc8f779d2ddaecab84c21860e254855dd6ed9f5248bb62c960cf7c581b33` |
| `rot-alg:d=5:a=3/2:b=-1/2:n=178` | `1b48a001506b3059d2bbb029e6a122ace29c53b5394771a59fa9dfb42c548f78` |
| `rot-irr:d=282:c=3:n=160` | `d40f9a238ea8df441bbca28fd4dff23eb6a44ec2e5d022e7bc320940f47fd18e` |
| `rot-irr:d=203:c=3:n=4` | `17ffc418dd12dab8043822a97e48b400c26db1bd0a240f8c4bf5f5909dac9a09` |
| `rot-irr:d=203:c=3:n=8` | `fe54e8c34254ad1347646d5a47879dc8c018af5ef3f4a2e7faa1acaabbac5947` |
| `rot-rat:p=1:q=28:n=28` | `91df29f06f1268d6b91f01efd948a93752523b84cb7ff36975e431958668c807` |
| `rot-rat:p=1:q=5:n=8` | `de42ce64e643c58b9c70d1ef511a2cc3eb35c6fd6068cbac3f46f361274988f8` |
| `rot-rat:p=127:q=331:n=1324` | `d6ad11515389582aa89001c6291faeff58ec2fcff1a464028cceb61ffde6313f` |
| `rot-rat:p=113:q=302:n=302` | `7339025ce44827d2f03be395d2fde4acc214bebc657a91f043456dea30470a4b` |
| `rot-rat:p=113:q=302:n=74` | `13c98e55ccb95cae07c1ca22444c79b0fc427f92b5bf12731c889a625a2e0645` |
| `rot-rat:p=1:q=1900:n=20` | `523034eeda7d0fb48f7db3d583f6aee11416308609fd55fe417ca80a1f5b7b43` |
| `rot-rat:p=2:q=4999:n=20` | `c25694af4816909aa5d862b88dda1e1d6fa0073603566238ed6967f130326f61` |
| `rot-cyc:k=200` | `490c9ccd45f8f25dfce8499bf386d6065a254521050b6505f724ad41fcd0f652` |
| `iid-fc:n=2` | `2d4e7ca0bc0825ecef16d0e3523c6f2f3fee7476bf312cbcf1c4cc87ea38d195` |
| `iid-fc:n=6` | `5a3a86012af6fca3ecac050dd0d8ba30dec47c9cdd1b9875e7b36483895847c5` |
| `iid-fc:n=14` | `42ed5cdf347842a5470ea9db556fee72c003fd7366f451efe0f43be7aba5cb6d` |

**(2) `checks/conformance-notfound-request.json`（1件。終了コード1を期待する）**

`rot-alg:d=4295491601:a=-65540:b=1:n=4`（$\alpha=\sqrt{4295491601}-65540\approx7.6\times10^{-6}$。$4295491601=65540^2+1$ は平方因子を持たない）。状態は8個で、未来の区切りは、65536歩のうちには、$\alpha$ きざみで並んだ状態の間に戻って来ない。`horizon` が `"not_found"`、C20 が `false`、C21 が `"not_applicable"`、終了コード1で、出力が全部書かれ、バイトが同じであることを見る。試作の一件ぶんのSHA-256は `e7ff3a880307c2abe78f8524ad0ef510a78333b5af83bc3cf7a4f292598f8bd1`、`results_sha256` は `e1f83bcb42ce701bffbea5eb45cdac06f4e1b53dcdb1aed1517e5f6232647d8c`（参考の値）。十桁の $d$ の平方因子の検査と、大きい整数の平方根も通る。

**(3) `select-holdout` を、でたらめな種で実行する**

種が `0` を64個、`f` を64個の二通りで、二つの実装の標準出力のバイトを比べる。選ばれた条件は計算しない。試作の標準出力（末尾の改行を含む）のSHA-256は、`0` の種で `0ea8e5085062914015b8368bc43811b65c256e0f5769d073655f902c2eb1722e`、`f` の種で `33cd96ee9b0676a466dfa32d7e9403e8c019fb4d3a8eccac51474f63b5dffed0`（設計のままの候補での値。10.1節の異議を採ると変わる。参考の値）。

不一致があった場合の扱いは、前の採用案と同じである（Commanderが読み方を判定し、外れている側に、違う場所と自分の値だけを伝える）。

## 7. 9.4節の候補の数の数え直し

### 7.1 数え方

ラベルを全部作って数えた。条件は一件も計算していない。層を決める不等式は、整数の比較だけで調べた（$f=\lfloor\sqrt d\rfloor$ として、$(n-1)\alpha<\frac12$ は $4(n-1)^2d<(c+2(n-1)f)^2$、$n\alpha<1$ は $n^2d<(c+nf)^2$。両辺が等しくなることは無い）。

| 層 | 件数 | 候補の数（設計） | 数え直し | $n$ の範囲 |
| --- | ---: | ---: | ---: | --- |
| `fc-irr-first-false` | 2 | 301 | 301 | 4〜10 |
| `fc-irr-first-true` | 2 | 484 | 484 | 4〜18 |
| `fc-irr-small` | 3 | 10995 | 10995 | 4〜64 |
| `fc-irr-medium` | 3 | 18240 | 18240 | 66〜160 |
| `fc-irr-large` | 2 | 45600 | 45600 | 162〜400 |
| `fc-cyc` | 2 | 91 | 91 | 400〜796 |
| `fc-rat-const` | 2 | 20310 | 20310 | 200〜1196 |
| `fc-rat-full` | 3 | 28427 | 28427 | 100〜602 |
| `fc-rat-short` | 2 | 24394 | 24394 | 24〜596 |
| `iid-fc` | 1 | 2 | 2 | 18、20 |
| 合計 | 22 | 148844 | 148844 | — |

- $(d,c)$ は380組。$n=4,6,\dots,64$ の31通りは、最初の三つの層にちょうど一度ずつ入る（$380\times31=11780=301+484+10995$）。`fc-irr-medium` は $380\times48$、`fc-irr-large` は $380\times120$。
- `fc-irr-first-true` は、$n=2$ を満たさない（$\alpha<\frac12$）ので、「$n\ge4$」を書いても書かなくても同じである。最初の二つの層は、$\alpha\ge\frac1{20}$ から $n\le18$ にしか候補が無いので、$n$ をどこまで並べても、同じ集合になる。
- ラベルは148844個で、重複は無い。回転数と観測の数の組としても、重複は無い（層どうしは重ならない）。$n$ は全部偶数。
- 登録した91件とは、ラベルも、回転数と観測の数の組も、一つも重ならない。

### 7.2 ラベルとハッシュ

ラベルの書式は設計9.2節のとおり（十進で、余分な0を付けない）。ハッシュの入力は `seed_hex + ":" + label` のASCIIで、十六進の文字列として小さい順に並べる（S1、S2）。

### 7.3 過去に計算した条件との重なり

| 相手 | 回転数と観測の数が同じ候補 | 回転数だけが同じ候補 |
| --- | --- | --- |
| 今回の登録の91件 | 無し | 5件。validationの `rot-cyc:k=48`（$\alpha=\frac1{192}$）と同じ回転数の `rot-rat:p=1:q=192:n=<n>`（$n=48,94,194,384,386$） |
| 偏差帯形の `registered-request.json`（84件） | 無し | 上と同じ5件（偏差帯形のvalidationにも `rot-cyc:k=48` がある） |
| 偏差帯形の `holdout-request.json`（25件） | **3件**。`rot-irr:d=95:c=4:n=42`（`fc-irr-small`）、`rot-irr:d=34:c=5:n=78`（`fc-irr-medium`）、`rot-irr:d=149:c=3:n=314`（`fc-irr-large`） | 1209件（偏差帯形のholdoutの無理数の回転数6個と、分母が100以上の有理数3個の、ほかの $n$） |
| 偏差帯形の `conformance-request.json`（5件） | 無し | 無し |

- 上の3件は、偏差帯形の定理の開封のときに、二つの実装が計算している。状態の数、`face`、`run`、列の全体のrisk、状態を分ける未来の長さは、偏差帯形の `checks/holdout-summary.md` の表に載っている（例: `rot-irr:d=95:c=4:n=42` は、状態が84、未来の長さが128）。今回の出力のうち、`predictors` の `none`〜`BV` と `full_history`、`enumeration.histories`、`minimality.horizon` は、偏差帯形の出力の同じ部分と、同じ値になるはずである（同じ族、同じ定義）。「未使用の条件」とは言えない。10.1節で、除くことを勧める。
- 回転数だけが同じ候補では、`face` と `markov_<k>` の表が、回転数だけで決まる（定常性）ので、その部分の値は前もって分かっている。条件としては別なので、除くことは勧めない。開示にとどめる。
- 候補のうち $n=64$ と $n=160$ の各380件は、偏差帯形の提案の段階で、状態を分けるのに要る未来の長さだけが、厳密に計算されている（偏差帯形の提案Aの6.2節。文書にあるのは最大の値だけ）。偏差帯形の設計は、この $n$ を候補から除いていた。今回は除いていない。10.2節の2に書く。

## 8. 二つの実装の計算の進め方の分け方

### 8.1 分け方

出力の決まり（4節）は同じにし、計算の進め方を変える。同じ誤りが両方に入る場面を減らすためである。定義そのものではない進め方は、実装Aに寄せ、小さい条件で、定義どおりの計算と一致することをtestに入れる。定義どおりの進め方は、速い側（Node）が受け持つ。

| 部分 | 実装A（Python。Coder A） | 実装B（Node。Coder B） | 分ける理由 |
| --- | --- | --- | --- |
| 方法Eの全列挙 | 区切りを昇順に進み、越えた区切りに乗るコインだけを反転させる。最初の区画は中点で定義から作る。反転の前の値が期待どおりであることと、一周して最初の列に戻ることを、実行のたびに確かめる | 全ての区画で、中点から定義どおりに $x_0..x_n$ を作る | 半開の向きと、区切りに複数のコインが乗る場合の誤りが、別の形で出る |
| 窓の表の数 $c(s)$ | 累積和の差 | 窓ごとに、定義どおりに数える | 添字の一つずれが、別の形で出る |
| 方法Fの弧の判定 | $z_s$ を、$z\leftarrow\mathrm{frac}(z+\alpha)$ で進める | $\mathrm{frac}(\Phi+s\alpha)$ を、毎回定義から | — |
| $P_h$ のすき間 | 点を一つずつ挿入し、すき間の長さの多重集合を保つ | 全部の点を並べて、隣の差をとる | 重なる点の扱い |
| $R_H(n)$ の閉じた式 | 二分探索で、$c$ の両隣を求める | 全部の点を走査して、両隣を求める | 円周の端の扱い |
| 状態を分ける未来の長さ | 隣り合う二つの状態を合わせた開区間に、未来の区切りが初めて入る時刻から求める | $L=2,4,8,\dots$ ごとに、定義どおりに判定する | 境界にちょうど重なる区切りの扱い |
| 未来の分布の全列挙 | 反転で進める | 定義どおり | — |
| 円環の公平な窓（C23） | 窓の表の数を、始まりを一つ進めるごとに差分で更新する | 窓ごとに数える | — |
| 区分の数え方 | 整数の組をキーにした辞書 | 文字列をキーにした `Map` | キーの衝突 |
| 負の対照 | 列を整数のビットで持つ | 列を配列か文字列で持つ | — |
| 数 | $(p+q\sqrt d)/c$ の整数の三つ組 | 分数の組（`BigInt`） | 符号と床関数の誤り |

- 実装Aは、Commanderの道具から `python3 -I` で呼ばれる想定で、一つのファイルに収める。正規のJSONを書く関数は、整数、文字列、真偽、配列、辞書のほかの値（浮動小数点）を受け取ったら止まるようにする。
- 実装Bは、整数の計算を全部 `BigInt` で行う（割り算は0へ向けて切り捨てるので、床に直す関数を持つ）。
- `horizon` を探す範囲は、関数の引数にしておく（既定は65536。コマンドの引数は増やさない）。testで終了コード1の道を通すためである（9.1節）。
- 速くするためだけの工夫は入れない。下の実測で足りる。

### 8.2 時間の実測と見込み

試作での実測（一件あたりの秒。Python 3.12.15 は上の実装Aの進め方、Node v24.13.0 は実装Bの進め方で、全部を定義どおりに計算する）。条件は全部、登録した91件にも9.4節の候補にも無い。二つの試作の出力は、全部の条件でバイトが一致した。

| 条件 | 何の代わりか | Python | Node |
| --- | --- | ---: | ---: |
| $\alpha=(3-\sqrt5)/2$、$n=200$ | 無理数で $n>160$ | 0.44 | 0.27 |
| $\alpha=(3-\sqrt5)/2$、$n=400$ | `fc-irr-large` の最大の $n$ | 1.79 | 0.91 |
| $\alpha=(\sqrt{203}-14)/3$、$n=400$ | 同上（$d$ が三桁） | 1.61 | 1.34 |
| $\alpha=(\sqrt{203}-14)/3$、$n=160$（`horizon` は128） | `fc-irr-medium` の最大の $n$ | 0.26 | 0.21 |
| $\alpha=(\sqrt{282}-16)/3$、$n=160$（`horizon` は16384） | 未来の長さの探索が深い場合 | 0.52 | 0.57 |
| $\alpha=\sqrt{4295491601}-65540$、$n=4$（65536まで探して見つからない） | 探索を最後まで進めた場合 | 0.58 | 0.99 |
| $\alpha=\frac{127}{331}$、$n=1324$ | `fc-rat-const` の最大（$n=4q\le1196$） | 3.36 | 2.55 |
| $\alpha=\frac{127}{331}$、$n=666$ | `fc-rat-full`（分母が奇数、$n=2q+4$） | 2.33 | 1.69 |
| $\alpha=\frac{127}{331}$、$n=660$ | `fc-rat-short`（$n=2q-2$） | 2.24 | 1.76 |
| $\alpha=\frac{113}{302}$、$n=302$、$604$、$606$ | 分母が偶数の三つの形 | 0.50、0.55、1.11 | 0.34、0.45、0.76 |
| $\alpha=\frac1{800}$、$n=800$ | `fc-cyc` の最大（$n\le796$） | 20.1 | 3.26 |
| $\alpha=\frac1{1900}$、$n=20$（`horizon` は1024。未来の分布の全列挙） | C21 の最大の大きさ | 0.12（定義どおりなら4.65） | 4.57 |
| 負の対照、$n=14$ | — | 0.33 | 0.13 |
| 負の対照、$n=22$ | 候補の $n=18,20$ より大きい | 測っていない | 44.4（メモリは1.5GB） |
| 登録のうち探索の31件 | — | 合わせて0.5 | 合わせて0.4 |
| 6節の照合用の16件 | — | 合わせて26 | 合わせて13 |

- **登録した91件**は、各実装で1分以内に終わる見込みである。validationの条件そのものは計算していない。大きさの近い、登録と候補の外の条件からの見積もりである（最も重いのは `rot-cyc:k=96` の $n=384$ と、負の対照の $n=16$）。
- **9.4節の候補で最も重い条件**（$n=1196$ の有理数、$n=400$ の無理数、$n=796$ の周期ネックレス、未来の長さの探索）は、上の代わりの条件が、同じかそれ以上の大きさで、どれも20秒以内である。Pythonで20秒掛かるのは、円環の窓を定義どおりに数えた場合で、差分で更新すれば短くなる。22件の合計は、数分以内の見込みである。
- **未来の長さ.** 偏差帯形の提案Aが、候補と同じ380組について、$n=160$ で要る長さの最大を10165と報告している（今回の `horizon` と同じ定義）。候補の外の、同じ形の442組（$d$ が201から419）で、試作が $n=64$ と $160$ を計算したところ、最大は13983（$d=282$、$c=3$、$n=160$）で、`horizon` は16384だった。65536には、四倍の余裕がある。
- **負の対照の $n=20$** は、Nodeで、$n=22$ の四分の一ほど（約10秒、約400MB）の見込み。Pythonは、$n=14$ からの見積もりで30秒から1分。区分のキーを整数にまとめないと、メモリが大きくなる（`full_history` と `BVC` の区分が、それぞれ最大で $2^{20}$ 個）。

## 9. test と、証明に注意が要る箇所

### 9.1 test の一覧（二つの実装で、同じ群の名前を使う。実装Bのtestは、実装Aの成果物を読まない）

| 群 | 内容 |
| --- | --- |
| 数 | 前の採用案の単体testの七つ（$\mathrm{sign}(1393-985\sqrt2)=-1$ など）。加えて、$\omega_h>\frac12$ の側: $\alpha=(3-\sqrt5)/2$、$h=5$ で $\eta_h=-\frac{11}2+\frac52\sqrt5$。十桁の $d$: $0<\sqrt{4295491601}-65540<\frac1{131080}$。実装Bは、`BigInt` の割り算を床に直す関数と、整数の平方根 |
| 正規のJSON | キーの順（`B`、`D`、`history`。`BC`、`BG`、`BS`、`BV`、`BVC`、`BZ`、`C`、`count`）、負の整数の文字列、空の `key`、末尾の改行、ダイジェスト |
| 照合点 | 5節の四件のバイトとSHA-256、四件を並べた `results_sha256` |
| 定義 | 有理数の小さい条件（$\alpha=\frac16$ の $n=4$、$\frac38$ の $n=6$、$\frac3{10}$ の $n=10$）で、実装の部品を使わない素朴な再計算と、出力の表の全体を照合する。$\Phi$ を、間隔 $\frac1{2q_\alpha}$ の格子の中点 $(2j+1)/(4q_\alpha)$ に置き、$x_t=\mathbf 1\{((2j+1)+4tp_\alpha)\bmod4q_\alpha\ge2q_\alpha\}$ を整数だけで計算する |
| 正常系 | 探索の条件の一部で、check が全部 `true` か `"not_applicable"`。設計15節の値（2節で導き直した）: 黄金比の $n=10$ の五つのriskと $36-16\sqrt5$、$\alpha=\frac{311}{1009}$ の $n=6$、$\alpha=\frac{144}{377}$ の $n=16$ の区分の数（32、8、25、26） |
| 境界 | 設計10.5節の十個: $h=1$（5.3節）。$\eta_h=0$（$\alpha=\frac14$ の $n=8$、$\frac13$ の $n=6$）。$\eta_h=\frac12$（5.1節、$\frac3{10}$ の $n=10$）。点が重なる（$\frac14$ の $n=8$ は $h=4>q_\beta=2$）。最初の一周の境目（5.2節）。弧の端に乗る有理数（5.2節）。$\mu_h=2$（5.3節、$\frac38$ の $n=6$）。$\mu_h\ge4$（黄金比の $n=10$ は8、$\frac13$ の $n=6$ は6）。$T$ が奇数の列の $Z_n$（5.2節）。$n$ が奇数の入力。加えて: 無理数で $n>160$（`"not_computed"`）。ラベルが `rot-rat` の周期ネックレス（$\frac1{28}$ の $n=28$）。`equals_full`（$\frac15$ の $n=8$ で、`BZ` は `true`、区分は8と10）。$n=34$ と $n=36$（状態の表を入れる境目） |
| 不可能な入力 | 4.1節の I1〜I7 の全部。終了コードが2で、標準出力が空。$n$ が `"0"`、`"3"`、`"-2"`。負の対照の `alpha`。`family` が `band` |
| 決定性 | 同じ入力で二回実行し、バイトが同じ |
| 情報の締切 | 特徴の関数の引数が列だけであること（$\alpha$ も $x_n$ も受け取らない）。同じ列に違う $x_n$ を続けても、特徴が同じであること |
| F0 の5の補題 | 小さい条件（$n\le12$）で、$L=2,4,\dots,64$ の全部について、H2 の判定と、未来の分布の全列挙の判定（全ての組で分布が違うか）が一致する。$\alpha=\frac16$、$n=4$ で、$L=2$ は分かれず、$L=4$ で分かれる |
| 進め方の照合 | 実装A: 反転で進める全列挙と中点からの全列挙、初めて入る時刻と $L$ ごとの判定、累積和と定義どおりの窓、差分の円環の窓と定義どおりの窓。実装B: 閉じた式との一致 |
| 負の対照 | $n=2,4,6$ で、五つの check が真。区分の数: $n=6$ で `C` 27、`BC` 36、`BG` 30、`BZ` 14、`BS` 6、`BVC` 60。特徴に $x_n$ を混ぜた版を test の中で作ると、`every_bucket_exactly_half` が `false` になる |
| check が形だけでないこと | $\alpha=\frac16$、$n=4$ の出力に、閉じた式だけ $\alpha=\frac15$ で計算した値を渡すと、`face_risk_closed_form`（$\frac6{25}$ と $\frac29$）と `full_history_risk_closed_form`（$\frac1{10}$ と0）が `false` になる。`gap` を $h+1$ で計算すると、`zero_probability_closed_form` が `false` になる条件を一つ入れる（黄金比の $n=8$ に、$h=5$ の `gap`） |
| check の無い命題 | F1 の6: $n\le12$ の全ての二値列で $2s^*\ge\lvert d(0)\rvert-1$。F4 の6: 小さい条件で、$\mu_h=0$ なら $2h\,\eta_h\ge1$。F1 の5: 補数で $D_n$ の符号が変わり、$Z_n$ が変わらない |
| 並び | `count` の表が `c=10` を `c=2` より前に置く（$n\ge20$）。`BV` の `c20=10`。`D` の負の要素。状態の表が `history` の昇順 |
| `select-holdout` | 固定した種で二回実行してバイトが同じ。層ごとの候補の数（7.1節の表。異議を採る場合は10.1節の数）と件数（合わせて22）。$(d,c)$ が380組。出力がそのまま `run` の入力になること（選ばれた条件は計算しない。入力の検査だけを通す） |
| コマンド | 終了コード0、1、2。終了コード1は、`horizon` を探す範囲を2にして $\alpha=\frac16$、$n=4$ を計算し、`"not_found"`、C20 が `false`、C21 が `"not_applicable"`、出力が全部書かれることを見る。実装Aは `check-artifact` |

### 9.2 定理の文書で、証明に注意が要る箇所

2.3節の八つに加えて、次を守る。

| 箇所 | 書き方 |
| --- | --- |
| 記号 | 半開の向きを最初に固定する（表の領域は $[\frac12,1)$。弧と区画は左端を含む）。$P_k$ は集合で、重なる点は一つに数える |
| F0 の4 | $c$ が $P_k$ の点である場合（有理数で $k\ge q_\beta$ を含む）を先に片づける。$a$ と $b$ は、$c$ と $c+\frac12$ で同じになる（$P_k$ は半回転で変わらない） |
| F0 の5 | 前の定理の R4 の補題は、命題の番号で引く。有理数の場合は、$L\ge\max(q_\alpha,2)$ で弧が格子の区画になることを書く。「有限の $L$ で分布が違えば、全未来の分布も違う」を一文入れる |
| F2 | $\omega_h=\frac12$ と $\eta_h=0$ を、場合分けの中に明示する |
| F3 | 仮定に $\eta_h>0$ は要らない（$\eta_h=0$ なら $D_n\equiv0$ しか無い）。四段目の「長さ $\delta$ の半開の弧の二点の距離は $\delta$ より小さい」は、$\delta\le\frac12$ を使う |
| F4 の3 | 全部0の列は、補数どうしの組になり、組の二つは $B$ が違う。$\mu_h=2$ なら、全部0の列は互いに補数の二つだけである |
| F4 の4 | 点の並びは、$(h-1)\alpha<\frac12$ から出る。$h=1$ では、長さ $\alpha$ のすき間は無い |
| F5 の3 | $\mu_h\ge4$ なら、全部0の列が四つ以上で $B$ は二通りなので、同じ $(B,D_n)$ の列が二つある |
| F6 | 「観測の数」は $n=2h$ で、密度は $h$ について数える。満たさない $h$ が無限にあるかは、証明しないと書く |
| F7 の1 | $h\ge2$ では $\lvert P_h\rvert\ge4$（$q_\beta\ge2$ による）。次のコインが決まらない区画は高々2個。$h=1$ は別に書く |
| F7 の3 | 前の定理の R5 の6を、命題の番号で引く。$\mu_h\le2$ の仮定は、$R(B,D_n)=R_H(n)$ を言うためだけに使う |
| F9 | 証明済みの切断指紋との一致は、$\alpha=1/(4k)$、$n=4k$ に限ると書く |
| 境界 | $R(B,D_n)$ が $n$ について単調でないこと、$\mu_h\ge4$ では三つ組でもたいてい足りないこと、$(B,V)$ の後で足す分が0の条件があることを、「結論」の境界に入れる（2.5節の値。探索の条件での値として書く） |
| 六項目 | 4節の表と二つの小節を、設計と同じ内容で載せる。見込みは「条件つき」と書き、確定した判定は書かない。3節の意見を採るかは、Commanderが決める |
| 機械検証 | 設計9.1節の条件と、この提案の12節の条件を書く。holdoutとReviewerの結果は書かない |

## 10. 設計への異議と、設計を変えない指摘

### 10.1 異議: 候補の3件が、偏差帯形のholdoutで計算済みの条件と同じである

| 項目 | 内容 |
| --- | --- |
| 設計の判断と理由 | 9.4節: 候補の範囲そのものが、探索とvalidationの条件と重ならない。無理数の候補は $d\ge10$ で、今回の登録は $d\le14$（14は候補から除いてある） |
| 確かめたこと | 候補148844件を並べ、偏差帯形の三つの request のファイルの、回転数と観測の数の組と突き合わせた。`holdout-request.json` の `rot-irr:d=95:c=4:n=42`、`rot-irr:d=34:c=5:n=78`、`rot-irr:d=149:c=3:n=314` が、今回の候補にそのままある（7.3節）。$(d,c)$ の族が同じで、今回は $n$ を偶数の全部にしたためである |
| 変わること | 今回の登録とは重ならないので、設計の文は誤りではない。しかし、この3件は、同じ族の同じ条件として、偏差帯形の開封のときに計算され、基準のriskと未来の長さが、Projectの文書（偏差帯形の `checks/holdout-summary.md`）に載っている。Task Contract の「封印から決まる種で選んだ未使用の条件」に、この3件は当たらない。選ばれる確率は小さい（3件のどれかが入る確率は約0.05%） |
| 変わらないこと | 層の分け方、件数、種の決め方、合格条件、ほかの候補 |
| 直し方の案 | 二つの実装が、「除くラベル」として、この3件を同じ規則で持つ。候補の数は、`fc-irr-small` が10994、`fc-irr-medium` が18239、`fc-irr-large` が45599、合計が148841になる。設計の9.4節の変更なので、採否はCommanderが封印の前に決める |

### 10.2 設計を変えない指摘

1. **10.3節の例の `"horizon":"32"`.** 例の条件（黄金比の回転、$n=16$）の `horizon` は、試作では16である（$L=16$ で全ての組の分布が違い、$L=8$ では同じ分布の組がある）。設計のとおり、例の値は test の期待値に使わない。
2. **$n=64$ と $n=160$ の候補（各380件）.** 7.3節の最後の点。前もって分かっているのは `horizon` の上限だけで、設計9.5節の但し書き（check `future_partition_separates_states` は、未調整とは言い切れない）の範囲に入る。偏差帯形の設計に合わせて除くなら、`fc-irr-small` と `fc-irr-medium` が380件ずつ減る（10.1節と合わせて、10614と17859）。Commanderが決める。
3. **登録した91件のうち、偏差帯形の条件と同じ16件**（`rot-cyc` の10件、validationの無理数の $n=144$ の5件、`rot-alg:d=2:a=-1:b=1:n=34`）。出力のうち、`predictors` の `none`〜`BV` と `full_history`、`minimality.horizon` は、偏差帯形の結果のファイルの同じ部分と、同じバイトになるはずである。Commanderが突き合わせれば、二つの定理の実装をまたぐ回帰の検査になる（私は、偏差帯形の結果のファイルを読んでいない。5.1節で照合したのは、偏差帯形の採用案の照合点の文書だけである）。
4. **check の無い命題.** F1 の6、F4 の6、F5 の4、F6 には、check が無い。F1 の6と F4 の6は、test に入れられる（9.1節）。F5 の4と F6 は、解析の導出だけである、と定理の文書で分けて書く。
5. **Design Contract の冒頭のハッシュ.** `task_contract_sha256` と `semantic_source_sha256` は、変更の前の版の値である（Task Contract の変更の記録に書いてある）。封印の記録にも、一行書くことを勧める。
6. **holdoutの22件は、互いに独立な22個の確認ではない.** 同じ回転数が二つの層で選ばれると、`face` と `markov_<k>` の表は同じになる。`fc-rat-const` の2件は、`gap` と `C`、`BC` の値が、命題から前もって決まる（定数の特徴）。

## 11. リスク、追加の検証、FAIL の意味

### 11.1 リスクと対応

| リスク | 見立て | 対応 |
| --- | --- | --- |
| 照合点に誤りがあり、二つの実装が同じ誤りで一致する | 低 | 四件は手計算と照合し、進め方の違う二つの試作と、整数だけの素朴な再計算（有理数の二件）で一致した。もう一人の提案とバイトを比べる。Reviewerの一人に、`rot-rat:p=1:q=6:n=4` を、提案を見ずに設計から導き直してもらう |
| `select-holdout` のバイトが割れる | 中 | 候補の数を test に入れる。封印の前に、でたらめな種で比べる（6節の3） |
| 登録した91件で通らない分岐が、holdoutで初めて通る | 中 | 6節の16件と1件で、先に通す |
| `"not_applicable"` の出方が割れる | 中 | 適用の判定を、入力の量、`gap`、`horizon` だけを引数にとる関数にまとめる（4.2節）。開封の道具が、条件の値から検査する |
| `horizon` が65536までに見つからない | 低 | 8.2節の見立て。validationで起きた場合は、原因を記録し、設計を直すかを封印の前に決める。holdoutで起きた場合は、不合格として記録する |
| 二人のCoderが、同じ設計の読み違いをする | 中 | 二つの一致では見つからない。Reviewerの独立の導き直しが受け持つ（設計9.5節）。2.4節の読みの分かれ目を、Reviewerに渡す |
| 定理の文書が封印の対象で、封印の後に誤りが見つかる | 中 | Reviewerの評価は、holdoutの後に行う。直す場合は、古い結果を残して、新しい版として封印からやり直す。軽い読み方の訂正は、正誤表に記録する |
| 六項目の2と3が、定理の文書で、証拠より強く書かれる | 中 | 3節。見込みは「条件つき」のまま載せ、項目3は、文言と実質を分けて書く |

### 11.2 必要な追加の検証

1. 6節の照合（16件、1件、でたらめな種）を、封印の前に行う。
2. 10.1節の異議の採否を、封印の前に決める。
3. 10.2節の3の突き合わせ（偏差帯形の結果のファイルとの、共通の部分のバイト）。
4. Reviewerによる、照合点一件の、提案を見ない導き直し。
5. Reviewerによる、F3、F4 の1、F6、F7 の1 の、独立の導き直し。F6 は、計算で確かめる方法が無い。
6. validationで check が偽になった場合と、`horizon` が見つからなかった場合の扱いを、先に決めておく（設計9.2節のとおり、条件の入れ替えはしない）。

### 11.3 FAIL したときに、何が棄却され、何が棄却されないか

| 起きたこと | 棄却されるもの | 棄却されないもの |
| --- | --- | --- |
| C4〜C12 のどれかが偽 | その条件での、F1〜F5 の式か、適用の条件の書き方、または実装 | F3 の補題そのもの（C6 が真なら）。前の定理の命題 |
| C6（補題）が偽 | 補題 F3。今回の定理の中心で、設計に戻る | 前の定理（特徴が違う）。存在公理 |
| C15〜C17 が偽 | F7 の比較の条件の書き方（C17 は、前の定理の R5 の6 の読み方を含む） | すき間の条件と一対一の関係（C10 が真なら） |
| C20 が偽（`"not_found"`） | 探す範囲（65536）が足りるという見立て | F0 の5（ある有限の $L$ で分かれる、という命題で、範囲は主張していない） |
| C21 が偽 | 前の定理の R4 の補題の、今回の実装での使い方。または補題そのもの | — |
| C22、C23 が偽 | F9（証明済みの切断指紋との対応） | 証明済みの周期ネックレス形の定理そのもの |
| 設計9.5節の1（層ごとの `gap.condition`）が外れる | F4 の4か5、または層を決める不等式 | — |
| `results_sha256` の不一致 | 4節の決め方の、どちらかの読み。命題は棄却されない | 命題 |
| 負の対照の check が偽 | 特徴が $x_n$ を見ていない、という実装の主張。支持ではなく、情報漏れとして扱う | — |
| holdoutの不合格 | 「探索に使っていない条件で、同じ結論を再現した」という主張 | 解析の証明そのもの（誤りが見つかるまで）。存在公理。前の二つの定理 |

どの失敗も、ナッツ予想の存在公理の合否ではない。棄却されるのは、今回の定式化、命題の書き方、実装のどれかである。失敗と外れは消さず、条件、合格条件、封印したファイルを変えずに記録する。

## 12. 試作で計算した条件の一覧（証拠には数えない）

試作のコードと出力は、Projectの外の作業用フォルダにあり、成果物ではない。Coderには渡さない。厳密な数だけを使った（浮動小数点は、時間の表示と、候補の外の回転数を並べるときの粗いふるい分けにだけ使い、ふるい分けの後で厳密に検査した）。

| # | 条件 | 計算したもの |
| ---: | --- | --- |
| 1 | 照合点の四件（5節） | 全部の出力。二つの試作と手計算 |
| 2 | 登録のうち `exploration` の31件 | 全部の出力。二つの試作 |
| 3 | 設計9.1節の「全部の検査」と同じ4992条件（既約分数 $3\le q\le30$ の138個とメモの8個で $n=2,4,\dots,64$。$(3-\sqrt5)/2$、$\sqrt2-1$、$(\sqrt2-1)/4$、$(\sqrt3-1)/2$、$(\sqrt3-1)/5$ で $n=2,4,\dots,128$） | 全部の check（未来の分布の全列挙は $n\le20$ の1510条件。$n>20$ の `horizon` は、列挙と別に、状態の境界と未来の区切りだけから計算した）。2.5節の集計 |
| 3b | 上のうち10条件（$\frac16$ の $n=4$、$\frac14$ の $n=4$、$\frac38$ の $n=6$、$\frac3{10}$ の $n=10$、$\frac27$ の $n=12$、黄金比の $n=2,6,10$、$\sqrt2-1$ の $n=8$、$(\sqrt3-1)/5$ の $n=12$） | 補題の判定と、未来の分布の全列挙の判定を、$L=2,4,\dots,64$ の全部で照合（60通りで一致） |
| 4 | すき間だけ（閉じた式。列は作っていない） | 既約分数 $3\le q\le30$ で $h=1..64$（8832通り）。上の五つの無理数で $h=1..1500$。test の期待値のために、$\frac15$ の $n=4$ の `face` と `full_history` の閉じた式 |
| 5 | 観察の反例探し（3960条件） | 分母が301から900の有理数260個（乱択。周期ネックレスの候補の回転数は除く）で $n\le100$ から12個ずつ。$d$ が201から399の無理数70個（乱択）で $n\le128$ から12個ずつ。区分の数と、`BC`、列の全体のriskだけ |
| 6 | 6節の照合用の16件と1件 | 全部の出力。二つの試作 |
| 7 | 時間を測るための条件（8.2節の表。6節と重なるもののほか） | $(3-\sqrt5)/2$ の $n=400$。$(\sqrt{203}-14)/3$ の $n=160,400$。$(\sqrt{211}-14)/5$ の $n=64,160$。$(\sqrt{210}-14)/3$ の $n=160$。$(\sqrt{323}-17)/5$ の $n=64$。$\frac{127}{331}$ の $n=660,666$。$\frac{113}{302}$ の $n=604,606$。$\sqrt{810001}-900$ の $n=20$。負の対照の $n=22$（Nodeだけ）。全部の出力 |
| 8 | 未来の長さだけ | $d$ が201から419で、候補と同じ形（$c\in\{2,3,4,5\}$、$\alpha\ge\frac1{20}$）の442組で、$n=64$ と $160$ |
| 9 | 設計15節の値の確認 | $\frac{144}{377}$ の $n=2,4$（登録の外）。負の対照の $n=2,4,6,10,14$ |
| 10 | 全ての二値列（$n\le14$） | F1 の5と6だけ |
| 11 | 9.4節の候補 | **計算していない。** ラベルを並べて数え、でたらめな種二つで、選ばれるラベルを見ただけである |
| 12 | 登録のうち `validation` の60件 | **計算していない** |

- validationの回転数（五つの無理数、$\frac{13}{62}$、$\frac{25}{68}$、$\frac{19}{70}$、$\frac{31}{76}$、$\frac{20}{63}$、$\frac{29}{71}$、$\frac1{64}$、$\frac1{96}$、$\frac1{192}$、$\frac1{384}$）と、候補の回転数（380組の無理数、分母が100から300の有理数、$\frac1{4k}$ で $100\le k\le199$）は、観測の数に関係なく、一度も計算していない。負の対照は、$n=16,18,20$ を計算していない。
- 偏差帯形と未知回転形の実装、test、結果のJSONは、読んでいない。読んだのは、文書と、三つの request のファイル（条件の一覧）である。開封が済んでいることを確かめるために、偏差帯形の `checks/holdout-summary.md` の冒頭の表を読んだ。そこには、候補と同じ3件（7.3節）の、偏差帯形での基準のrisk（表示用の小数）と未来の長さが載っており、私はそれを見ている。今回の特徴の値は載っていない。
- もう一人の提案と、その作業用フォルダは、見ていない。
