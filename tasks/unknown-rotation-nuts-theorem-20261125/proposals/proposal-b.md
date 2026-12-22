# 提案B — 未知回転形ナッツ定理の出力の決め方、照合点、検証の進め方

Date: 2026-11-25 ／ 役割: PROPOSER B ／ task: unknown-rotation-nuts-theorem-20261125

[Design Contract](../design-contract.md)（以下、設計）を実現するための、出力の決め方、バイトの照合点、二つの実装の進め方、test、封印の前後の手当てを一つにまとめる。語は[今回の意味対象表](../../../referent-table-unknown-rotation-nuts-theorem-20261125.md)の v2 と[偏差帯形の意味対象表](../../../referent-table-band-nuts-theorem-20261125.md)に従う。「前の設計」「前の採用案」は、設計と同じものを指す。

## 結論

- 命題 M0〜M12 を定義から導き直した。**命題、式、check の定義に、誤りは見つからなかった。** 確かめた範囲と、確かめていない範囲は2節に書く。
- 設計を変えずに、一つに決めることが要る箇所を32個にまとめた（3節）。引き継ぐ決め方のうち一つ（前の採用案の R17 の後半）は、今回はそのままでは当てはめられないので、読み替えを決めた。
- 設計への異議は一つである。`unk-full` の候補のうち $n=31,32,33$ は、validation の `unk:a=0:b=1/2:n=34` が封印の前に計算する範囲に含まれる（2.3節）。
- 設計が「計算では確かめない」とした M7 の3 の不等式は、対数を使わない十分条件で、厳密に確かめられる。check は足さず、test に入れることを提案する（2.2節の4）。
- 照合点三件の正規のJSONとSHA-256は4節にある。
- 9.4節の候補の数は、設計の値と全て一致した（548区間、19,491件）。ラベルは層どうしで重ならない（6節）。
- 時間は問題にならない。候補で最も重い大きさ（全域に近い族の $n=40$）で、Pythonの試作が58秒、定義どおりに進めるNodeの試作が、方法Eと方法Fを合わせて4秒だった（7節）。
- 9.2節の validation の27件と、9.4節の候補は、一件も計算していない。計算した条件は10節に全部書いた。試作のコードと出力はProjectの外にあり、証拠には数えない。
- 今回の定理は既存の定理の系である。固有性と新規性は主張しない。

読んだ文書は、依頼で指定されたものと、前の設計の全文、前の提案Aの1節から6節の途中まで（3節のほかは、書式の参考にした）、`checks/commander_tools.py` である（check を適用する条件の読みが、3.3節の表と同じであることを確かめた。出力の決め方には使っていない）。偏差帯形の実装とtestのコード、今回のもう一人の提案は読んでいない。

## 1. 提案の要約（PROPOSER の必須出力）

```yaml
proposal: >-
  二つの実装を、同じ出力の決め方（3節の U1〜U32 と check の表）と、三件の計算例のバイト（4節）で縛る。
  計算の進め方は二つで変える。実装Bは定義どおりに、全ての帯で切り、全ての分点で積分する。
  実装Aは、多角形を通る直線で切って内点で定義を評価し、傾きの範囲の外の分点を飛ばす（7節）。
referent: >-
  観測するのは x_0..x_{n-1} と、既知の a、b、n。予測するのは次の一回 x_n の条件付き確率。
  全未来の分布は、十分性と最小性の命題（M3）だけで使う。
  未来の区間のrisk、累積統計、公平な切れ目の位置、回転数の推定の誤差は扱わない。
assumptions:
  - 族の法則（a と b、傾きと最初の位置の一様な選び方）を知っている。予測は真の法則のもとでの条件付き確率である
  - 偶然は傾きと最初の位置だけにある。改善は全て、過去が未知のパラメータを教えることによる。過去が未来を変える効果は無い
  - 区間の端は有理数である。厳密な計算は分数だけで足りる
mechanism: >-
  観測した列は、（傾き、水位）の組を凸な多角形 Π に絞る。事後分布は Π の上で一様で、次の一回の確率は、
  Π を直線 ψ+nβ=F_{n-1}+1 で切った面積の比になる。
  現在の面、個数、連の長さ、直近 k 個は、Π の一部しか持たない。
baseline_delta: >-
  現在の面 B に、切れ目の特徴 C（Π を、傾きの範囲と支えの切れ目で書いたもの）を足す。V は足しても変わらない（M9）。
  (B,C) のriskは、列の全体を使う予測と同じで、それを上回らない（M11）。0.5 の固定値は比べる相手にしない。
evidence_for:
  - 設計の3節の命題を定義から導き直して、誤りを見つけなかった（2節）
  - 試作で、登録した探索の17件と、候補の外の条件（10節）の全ての check が真だった（証拠には数えない）
  - 試作で、設計の15節の値と、試算のメモの二つの表を再現した（証拠には数えない）
evidence_against:
  - 列の全体を使う予測との差は0。状態は到達可能な列と一対一で、圧縮ではない。V は冗長である
  - 全域の族では n≤2 で、現在の面の基準と同点。(1/10,1/8)・n=10 では、連の長さの基準と同点（どちらも 1/18）
  - 全域の族でも、四枚以上を見れば独立なコインと区別できる。独立な公平コインでは、どの特徴を足しても改善は0
  - 既存の定理の系であり、固有性と新規性は無い
test: >-
  登録した44件で、方法Eと方法Fの一致（checks）と、二つの実装の results_sha256 の一致を見る。
  4節の三件は、二つの実装のtestがバイトで再現する。封印の後は、9.4節の22件で同じことを見る。
  合否に使う狭義の比較は、M7 の4（strict_over_face_matches_theorem）だけである。
failure_meaning: >-
  check が偽なら、その命題の式か実装のどちらかが誤りである（9.2節の表）。
  二つの実装の不一致は、出力の決め方の読み違いを意味する。
  check の対象でない命題（M3 の2、M7 の3、M8 の1、M12 の2と3）は、check の合否では確かめられず、棄却もされない。
  どの失敗も、ナッツ予想の存在公理の合否ではない。
risks:
  - 出力の細部の読み違いによるバイトの不一致（3節と4節で減らす）
  - 封印の前に一度も通らない分岐が、holdoutで初めて通ること（5節）
  - 二人のCoderが同じ照合点を読むので、照合点の誤りは両方の実装に入ること（9.1節）
  - unk-full の候補の一部が、validation の出力に含まれること（2.3節）
  - Pythonの分数の計算に浮動小数点が紛れ込むこと（試作で一度起きた。8.1節）
```

## 2. 設計の独立の点検

### 2.1 命題ごとの結果

設計の「証明の方針」を見ずに、定義から導いた。「計算」は、試作での厳密な計算（分数だけ）である。使った条件は10節にある。

| 命題 | 導き直しの要点 | 計算で確かめた範囲 | 結果 |
| --- | --- | --- | --- |
| P0 | 条件付き期待値の入れ子から $E[(x_n-\pi_G)^2]-E[(x_n-\pi_{G'})^2]=E[(\pi_{G'}-\pi_G)^2]$ | 全ての条件で、どの基準のriskも列の全体のrisk以上 | 誤りなし |
| M0 | $\mathrm{frac}(y)\ge\frac12$ は $\lfloor2y\rfloor$ が奇数であることと同値。$2\Phi=x_0+\psi$ と分ける。回転は一様分布を保つ。鏡映は、$\psi+j\beta$ が整数でないとき $\lfloor(1-\psi)+j(1-\beta)\rfloor=j-\lfloor\psi+j\beta\rfloor$ | 確率の和、全反転の対称性。鏡映は三組: $(0,\frac14)$ と $(\frac14,\frac12)$、$(\frac1{10},\frac18)$ と $(\frac38,\frac25)$、$(0,\frac1{82})$ と $(\frac{20}{41},\frac12)$ | 誤りなし |
| M1 | $F_j=\lfloor\psi+j\beta\rfloor$ は $F_j\le\psi+j\beta<F_j+1$。$w=U-L$ は折れ線で上に凸なので、$\{w>0\}$ は空か一つの開区間。確率は $\frac1{4(b-a)}\int w_+$ | 一つの列に一つの部分、$(B,C)$ が一対一、valid と balanced の一致（全域の族、$n\le11$ の全ての二値列） | 誤りなし |
| M2 | 傾きを決めると、列が変わる水位は $\mathrm{frac}(-j\beta)$ の $n$ 点。既約分数 $p/q$（$q\le n-1$）をまたいで続く列は $q$ 種類。$\varphi_{a,b}(1)=0$ なので和は $q=2$ から | 69個の区間（下の2.2節の1）で、$n=1..10$ の全ての二値列を数え、690件とも式と一致 | 誤りなし |
| M3 | 未来から $x_n$、$\beta$（反転の頻度）、$\psi_n=\sup_i(D_i-(i-1)\beta)$ が戻る。$(B,\beta,\psi_{n-1})$ から $(x_0,\beta,\psi)$ が一意に戻るので、違う列の集合は交わらない | 3 だけ。計算した全ての条件（$n\le12$）で `horizon` が見つかった。最大は40 | 誤りなし。2 は解析だけ |
| M4 | 次の反転は $\psi_{n-1}\ge1-\beta$。$[u,1-v)$ のうち反転する部分の長さは $\bigl((1-v)-\max(u,1-\beta)\bigr)_+=\mathrm{clip}(\beta-v,0,w_+)$。折れ点は $\beta=\frac{F_{n-1}-F_j}{n-j}$ と $\frac{1+F_{n-1}-F_j}{n-j}$ を含むので、分母は $n$ まで要る | 全ての条件で、方法E（多角形）と方法F（台形則）が全ての列で一致 | 誤りなし |
| M5 | $P(\lfloor\psi+z\rfloor\text{ が奇数})=g(z)$。$\kappa_1=a+b$。$a+b=\frac12$ なら $\kappa_2=\frac{1+4a}2$。三枚は、符号の積の期待値が全反転で符号を変えることから0 | 二枚の法則（$\ell\le n$）、二枚と三枚の一様性、$\frac1{4k}$、$\frac13$。$a+b=\frac12$ で全域でない区間は六つ | 誤りなし |
| M6 | $B$ は $(\beta,\psi_{n-1})$ と独立で、反転の確率は $E[\beta]=a+b$。2 は定常性 | 全ての条件 | 誤りなし |
| M7 | 1 は定常性と P0。3 は連鎖律、単調さ、$H\le\log_2N$、$\pi(1-\pi)\le\frac14h_2(\pi)$。4 は $E[(2\beta-1)_+]$ と $(a+b)^2$ の比較で、$D(a,b)$ は $a$ について $[0,\frac b3]$ で増え、その先で減る | 1、2、4（69個の区間の $n=1,2,3$ を含む）。3 の一つ目の不等式は、対数を使わない十分条件の形で、44件の条件の全ての $k$（359組）で成り立った（2.2節の4） | 誤りなし |
| M8 | 共分散は $\frac14\rho_\ell$。$\int(1-2g)$ の原始関数は $[-\frac14,\frac14]$ に収まるので $\lvert\rho_\ell\rvert\le\frac1{4(b-a)\ell}$。1 は $M=k^2$ に沿った Chebyshev と Borel–Cantelli | 2（法4までの全ての規則）と、$\rho_\ell$ の上界 | 誤りなし。1 は解析だけ |
| M9、M11 | P0 と M1 の4 | 全ての条件 | 誤りなし |
| M10 | 列だけの関数は、次の一回と独立 | 負の対照の18の条件（全域の族は $n\le11$ の全部） | 誤りなし |
| M12 | $w$ の傾きは $[-(n-1),n-1]$ に入る | 1（中点）。2と3は解析だけ | 誤りなし（下の2.2節の6） |

### 2.2 依頼で名指しされた箇所

1. **M2 の式と、区間の端.** 端の分数は、開区間 $(2a,2b)$ に入らないので数えない、という読みで合っている。分母12以下の全ての区間 $(\frac iD,\frac jD)$ から、validation の三つ（$(\frac17,\frac37)$、$(\frac29,\frac49)$、$(0,\frac3{11})$）を除いた69個で確かめた。この中には、$2a$ か $2b$ が分母 $n-1$ 以下の分数になる区間（$(\frac16,\frac13)$、$(\frac16,\frac14)$、$(\frac13,\frac12)$、$(\frac14,\frac12)$ など）が多数ある。端のすぐ内側では、二つの区切りが離れ始めるので、幅が0へ向かう細い領域が正の面積で現れる。式はこれを数えている。
2. **M3 の2と3.** 2 の「違う列に対応する $(B,\beta,\psi_{n-1})$ の集合は交わらない」は正しいが、理由が一行要る。現在の座標への写し方（$\psi\mapsto\psi+\delta_{n-1}$）は列ごとに違うので、もとの平面で交わらないことだけからは出ない。$(B,\beta,\psi_{n-1})$ から $\psi=\mathrm{frac}(\psi_{n-1}-(n-1)\beta)$、$F_{n-1}$、$x_0$ が一意に戻ることを使う。3 は、状態が有限個であることから出る。
3. **M5 の4.** $\kappa_2=\frac{1+4a}2$ の式は、$4a\le1\le4b$ を使う（$a+b=\frac12$ から出る）。誤りは無い。
4. **M7 の3と4.** 3 は $n\ge1$ で成り立つ（$N_{a,b}(n+1)\le(n+1)^3$ は $n+1\ge2$ で使う）。全域の族の $n=1$ では $R_H(1)=\frac14=\frac{\log_24}{8}$ で、等号になる。4 の「端で最小」は、$a\in(0,\frac14)$、$b=\frac12$ でも狭義に正である（$a\le\frac16$ では $D(a,\frac12)>D(0,\frac12)=0$、$a\ge\frac16$ では $D(a,\frac12)>D(\frac14,\frac12)>0$）。定理の文書では、この狭義の部分を書く。設計は、3 の不等式を「対数を含むので、計算では確かめない」としているが、対数を使わずに確かめる方法がある。$4(n+1)R_H(n)\le\lfloor\log_2N_{a,b}(n+1)\rfloor$ は分数と整数の比較で（右辺は整数の二進の桁の数から1を引いた値）、成り立てば一つ目の不等式が出る。成り立たない場合に不等式が偽とは限らない、十分条件である。試作で計算した44件の条件の、全ての $k\le n$（359組）で成り立った。二つ目の不等式は `state_count_polynomial_bound` そのものである。check は足さず、test に入れることを提案する（8.1節）。
5. **M8.** 式と上界に誤りは無い。
6. **M12 の1.** 設計の上界は正しいが、2倍ゆるい。$u$ の傾きは $[0,n-1]$、$v$ の傾きは $[-(n-1),0]$ で、$w=1-u-v$ の傾きは $[-(n-1),n-1]$ に入る。Lipschitz の定数は $n-1$ まで下がり、中点では $\frac14(n-1)(b-a)$ が成り立つ。命題と check は変えない（試作では、69個の区間の $n=2..8$ で、差は設計の上界の $\frac5{12}$ 以下だった）。
7. **10.4節の適用の条件.** 値だけで決まる（3.3節の表）。$n=1$ の全域の族でも、二枚と三枚の check は適用する（二枚は一組、三枚は空）。適用する check が、定理が正しいのに偽になる条件は、見つからなかった。
8. **9.4節の層どうしの重なり.** ラベルは重ならない（6節）。ただし、値の入れ子がある。同じ区間が `unk-small` と $n\ge13$ の層の両方で選ばれると、小さいほうの `risk_by_length` は、大きいほうの先頭の部分と同じ値になる。`unk-full` の二件も同じである。22件は、22個の互いに独立な確認ではない。validation との入れ子は、2.3節に分けて書く。

### 2.3 設計への異議（一つ）

**`unk-full` の候補のうち $n=31,32,33$ は、封印の前に計算される範囲に含まれる。**

- 根拠: validation の `unk:a=0:b=1/2:n=34` は、長さ35までの列の法則を計算し、`risk_by_length` として $R_H(0),\dots,R_H(34)$ を出力する。この出力は、封印する `results/unknown_rotation_nuts_theorem_exact.json` に入る。候補の $n=31,32,33$ の $R_H(n)$、`markov_k`、`face` のriskは、この中にある。
- 設計の9.4節は、`unk-full` を「列の法則を計算したことの無い長さ」と説明している。封印の時点でこれが当たるのは、$n\ge35$ の六件だけである。
- $n=31,32,33$ で新しく計算されるのは、その長さでの状態の表、支えの切れ目、方法Fとの照合、個数・連の長さ・$(B,V)$ の基準、選び方の二次のモーメントである。
- 対応の案（Commanderが、封印の前に決める）: (a) 候補を $n\in\{35,36,37,38,39,40\}$ の六件にする。(b) 候補は変えず、事前登録と定理の文書に、上の事実を書く。提案は (a) である。規則が一つ減るだけで、件数（2件）は変わらない。

### 2.4 決めること、書き足すことが要る点（誤りではない）

| 点 | 内容 | 扱い |
| --- | --- | --- |
| 引き継ぐ R17 の後半 | 前の採用案では、`full_history_risk_nonincreasing` と `markov_risk_matches_shorter_history` が使う $R_H(k)$ は「閉じた式の値」だった。今回は $R_H(k)$ の閉じた式が無い | 方法Eの `risk_by_length[k]` を使う（3.2節） |
| 分点の分母 | 列の数の式（M2）は分母 $n-1$ までだが、次の反転の積分（M4）は分母 $n$ まで要る。台形則が厳密になるのは、$2a$ と $2b$ を分点に入れたときだけである | 設計のとおり。test に入れる（8.1節） |
| `pieces` の数え方 | 「面積が正の部分の総数」は、途中の長さの分を足すとも読める | 長さ $n$ の分だけ（U12）。設計の例（$n=3$ で8）と合う |
| 鏡映の test | 設計の10.5節は、列の数、`face`、`markov_k`、`full_history` を挙げる | `BV`、`risk_by_length`、`horizon` も同じ値になる。違うのは `count`、`count_face`、`run` と、奇数のずれの $\kappa_\ell$（$1-\kappa_\ell$ になる）。test に足す |
| 負の対照の出力 | 出力（invalid の数、区分の数）は、valid な列の集合だけで決まる。区間が違っても、分母 $n-1$ 以下の分数の入り方が同じなら、同じ数になる（例: 反転が高々一回の列だけが valid になる狭い区間は、どれも同じ数を出す） | 設計の変更は求めない。`iid-unk` の層は、情報の漏れの検査として働くが、「初めて見る数」にはなりにくい、と報告に書く。封印の前の照合には、全域の族と valid の集合が同じになる族を使わない（5節） |
| 確かめていないこと | 引用した原文の行（対応表）は読み直していない。M3 の2、M8 の1、M12 の2と3は、計算で確かめる方法が無い（極限と、有理数にならない量である）。Task Contract の acceptance の「証明の各段を、解析の導出と、厳密な計算の両方で確かめる」は、この三つには当てはめられない | Reviewerの独立の導き直しに残す。報告では、この三つを「解析だけ」と分けて書く |

## 3. 出力の決め方

設計の10.2〜10.4節で、注意深い二人が違うバイトを出し得る箇所と、その決め方である。前の採用案から引き継ぐ決め方（I1〜I5、N1、N3〜N5、R3〜R5、R7、R16、R17、C1、C2、S1〜S3）は、今回の形に読み替えて、この表に書き直した。

### 3.1 入力、正規の形、未知回転の一件、負の対照の一件、コマンド

| 番号 | 割れ得る点 | 決め方 |
| --- | --- | --- |
| U1 | 入力のキー | 全体は `cases`（配列）と `schemaVersion`（`"1"`）だけ。条件は、二つの族とも `family, label, split, a, b, n` の六つ（前の `features` と `alpha` は無い）。`a` と `b` は `num` と `den` の二つのキーだけ。余分なキー、欠けたキー、文字列でない値は終了コード2 |
| U2 | 整数の文字列 | `0`、または、先頭が0でない数字の並びに、負のときだけ `-` を付けたもの。`n`、`num`、`den` に使う。`+3`、`03`、`-0`、空白つき、JSONの数値は終了コード2。`den` は1以上。`num` が負の分数は、形としては読み、範囲の検査（U3）で終了コード2になる |
| U3 | 範囲と既約化 | 既約に直してから、$0\le a<b\le\frac12$ と $n\ge1$ を、整数の比較で調べる。$a=0$ と $b=\frac12$ は有効。既約でない入力（`2/10`）は受け付け、出力の `a`、`b` は既約の形（0は `{"den":"1","num":"0"}`） |
| U4 | `family`、`split`、`label` | `family` は `unknown_rotation` か `iid_control`。`split` は `exploration`、`validation`、`holdout` のどれか。`label` は空でない、印字できるASCII（0x20〜0x7E）の文字列で、重複は終了コード2。中身は解釈しない（値と食い違うラベルでも、値で計算する）。`family`、`label`、`split` は、入力のまま出力に返す |
| U5 | 検査と出力の順 | 全ての条件を先に検査する。不正が一つでもあれば、何も出力しない。`results` の並びは `cases` の並び。`cases` が空なら `results` は `[]` で、終了コード0。大きさの上限は設けない |
| U6 | 終了コード | 0（全ての check が `true` か `"not_applicable"`）、1（`false` の check がある。出力は全部書く）、2（U1〜U4 の不正、JSONとして読めない、ファイルが読めない、知らないコマンドや引数、`select-holdout` の種の形が違う。標準出力は空で、標準エラーに理由を書く。標準エラーの中身は照合しない）。Nodeは `process.exit()` を呼ばず、`process.exitCode` を設定して終わる |
| U7 | 正規のJSON | Pythonの `json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)` と同じバイト。Nodeは、全ての階層でキーを `Object.keys(o).sort()` の順に並べて書く。標準出力は、この文字列の後に改行を一つ |
| U8 | 値の型 | **整数の文字列**: `n`、`histories`、`pieces`、`state.count`、`expected_count`、`closed_forms.state_count`、`classes`、状態の表の `B`、`floor` と `ceiling` の中の $j$ と $F_j$、`selection` の `s, c, M`、`horizon`（数のとき）、`atoms`、`invalid_prefixes`。**分数** `{"den":…,"num":…}`: `a, b`、`mean_beta`、`total_probability`、`risk_by_length` の要素、`brier`、`gap`、表の行の `p, w`、`beta_lo, beta_hi`、`closed_forms.face`、`lag` の要素、`second_moment`。**真偽**: `full_family`、`table_inline`、`strict`、`all_half`、check（適用しない check は文字列 `"not_applicable"`）。負の分数は `num` に符号を付ける。`null` とJSONの数値は使わない |
| U9 | ダイジェスト | 対象を正規のJSONにした文字列（改行なし）のSHA-256（十六進、小文字）。`table_sha256` は、全部の行を並べた配列が対象で、`table_inline` に依らない。`results_sha256` は配列 `results` が対象 |
| U10 | 未知回転の一件のキー | `a, b, checks, closed_forms, comparisons, derived, enumeration, family, label, minimality, n, predictors, risk_by_length, selection, split, state` の16個。足さず、省かない |
| U11 | `derived` | キーは `full_family, mean_beta`。`full_family` は、既約に直した $a=0$ かつ $b=\frac12$。`mean_beta` は $a+b$ |
| U12 | `enumeration` | キーは `histories, pieces, total_probability`。どれも方法Eの、長さ $n$ での値。`histories` は、面積が正の部分を持つ列の数。`pieces` は、面積が正の部分の数（時刻ごとに帯を一つ選んだ組 $(m_0,\dots,m_{n-1})$ のうち、共通部分の面積が正のものの数。途中の長さの分は足さない）。`total_probability` は列の確率の和 |
| U13 | `state` | キーは `count, expected_count, table, table_inline, table_sha256`。`count` は、方法Eで出た列の上での $(B,C_n)$ の値の種類の数（$\mathrm{invalid}$ も一つの値として数える）。`expected_count` は M2 の式の値。`table_inline` は $n\le8$。$n>8$ では `table` は `[]` |
| U14 | 状態の表の行 | 方法Eで出た列ごとに一行。`history` の文字列の昇順。キーは `B, beta_hi, beta_lo, ceiling, floor, history, p, w`。`B` は `"0"` か `"1"`。`w` は列の確率、`p` は $P(x_n=1\mid\text{列})$（どちらも方法E）。$C_n$ が $\mathrm{invalid}$ の列が出た場合（起きないはずである）も行を省かず、`beta_lo` と `beta_hi` に U15 の式の値を書き、`floor` と `ceiling` を `[]` にする |
| U15 | `beta_lo`、`beta_hi` | $\beta_{lo}=\max\bigl(2a,\ \max_{j<k}\frac{F_k-F_j-1}{k-j}\bigr)$、$\beta_{hi}=\min\bigl(2b,\ \min_{j<k}\frac{F_k-F_j+1}{k-j}\bigr)$（$0\le j<k\le n-1$。$n=1$ では $2a$ と $2b$）。$\beta_{lo}<\beta_{hi}$ のとき、かつそのときに限り valid |
| U16 | `floor`、`ceiling` | $j$ が底の支えであるのは、区間 $\bigl[\max_{k>j}\frac{F_k-F_j}{k-j},\ \min_{k<j}\frac{F_j-F_k}{j-k}\bigr]$ と $(\beta_{lo},\beta_{hi})$ の共通部分が、正の長さを持つとき。天井の支えは、区間 $\bigl[\max_{k<j}\frac{F_j-F_k}{j-k},\ \min_{k>j}\frac{F_k-F_j}{k-j}\bigr]$ で同じように決める（相手の $k$ が無い側は、制限なし）。一点で触れるだけの $j$ は入れない。要素は `["<j>","<F_j>"]` で、$j$ の昇順。$n=1$ では、どちらも `[["0","0"]]` |
| U17 | `risk_by_length` | 長さ $n+1$ の配列で、$k$ 番目は方法Eの $R_H(k)$。0番目も方法Eから求める（$\frac14$ になる）。$n$ 番目は `predictors.full_history.brier` と同じ値 |
| U18 | `predictors` | キーは `none, face, count, count_face, run`、`markov_k`（$k\in\{1,2,3,5,8\}$ で $k\le n$）、`BV, BC, BVC, full_history`。値のキーは `brier, classes, table`。`BC`、`BVC`、`full_history` は `brier` と `classes` だけ。区分は、方法Eで出た列から作り、重みが0の区分は無い。`classes` は区分の数 |
| U19 | 表の行と `key` | 行のキーは `key, p, w`。`w` は区分の確率、`p` は $P(x_n=1\mid\text{区分})$。`key` は、`none` が `""`、`face` が `B=<x_{n-1}>`、`count` が `c=<表の数>`、`count_face` が `c=<表の数>\|B=<x_{n-1}>`、`run` が `B=<x_{n-1}>\|r=<連の長さ>`、`markov_k` が $x_{n-k}..x_{n-1}$ を左から書いた文字列、`BV` が `B=<x_{n-1}>\|c20=<c_{2,0}>\|c21=<c_{2,1}>`（`\|` は縦棒の一文字）。数は十進で、0を詰めない。行は `key` のバイトの昇順（`c=10` は `c=2` より前）。連の長さは、末尾から同じ面が続く個数で、$x_{n-1}$ を含めて数える |
| U20 | `closed_forms` | キーは `face, lag, state_count` の三つだけ。`face` は $(a+b)(1-a-b)$。`lag` は長さ $n$ の配列で、$\ell$ 番目（1始まり）が $\kappa_\ell$ の式の値。`state_count` は M2 の式の値（`expected_count` と同じ） |
| U21 | `comparisons` | `none, face, count, count_face, run`、`markov_k`（$k$ の昇順）、`BV` の順に、全部を載せる。要素のキーは `baseline, gap, strict`。`gap` は `predictors` の基準の `brier` から `BC` の `brier` を引いた値。`strict` は `gap` が正であること。`BC, BVC, full_history` は載せない |
| U22 | `selection` | $(s,c)$（$1\le s\le4$、$0\le c<s$、$c<n$）を、$s$、$c$ の順に整数として昇順。要素のキーは `M, c, s, second_moment`。`M` は $\#\{t<n:\ t\equiv c\ (\mathrm{mod}\ s)\}$。`second_moment` は、方法Eの列の確率で求めた $E[(S_M-\frac M2)^2]$（$\frac M2$ のまわりの値。標本の平均のまわりではない） |
| U23 | `minimality.horizon` | $n>12$ なら `"not_computed"`。$n\le12$ なら、$h=1,2,\dots,96$ の順に、方法Eで出た長さ $n$ の列（状態）のそれぞれについて、続く $h$ 枚のコイン $(x_n,\dots,x_{n+h-1})$ の条件付き分布（長さ $n+h$ の列の確率を、状態の確率で割った値。確率が正の続き方だけ）を作る。全ての状態の組（全反転で写り合う組も含む）で分布が違う最初の $h$ を、十進の文字列で返す。96まで無ければ `"not_found"`。比べるのはコインの分布で、反転の分布ではない（$n=1$ の二つの状態は、反転の分布が同じである） |
| U24 | `checks` | 3.2節の23個を、いつも全部出す。適用は、3.3節の表のとおり、入力の値だけで決める。計算の成否では決めない（式の分母が0になる場合などは `false`） |
| U25 | 負の対照の一件のキー | `a, atoms, b, checks, family, invalid_prefixes, label, n, predictors, split` の10個。`atoms` は数えた原子の数。`invalid_prefixes` は $C_n$ が $\mathrm{invalid}$ の列の数 |
| U26 | 負の対照の `predictors` | キーは `face, count, count_face, run`、`markov_k`（$k\le n$）、`BV, BC, BVC, full_history`。`none` は入れない。値のキーは `all_half, brier, classes`。`all_half` は、その基準の全ての区分で、次が表の原子がちょうど半分であること。`brier` は、区分の重み（原子の数の割合）で求めた値 |
| U27 | 負の対照の区分 | 長さ $n$ の全ての列 $2^n$ 個に、未知回転の一件と同じ特徴の関数を使う。`BC` は $(B,C_n)$ で、$\mathrm{invalid}$ は $B$ ごとに一つの区分。`BVC` は $(B,V_n,C_n)$ で、$\mathrm{invalid}$ は $(B,V_n)$ ごとに一つの区分。`classes` は空でない区分の数 |
| U28 | 負の対照の `checks` | 3.2節の5個 |
| U29 | `run` の出力 | `{"results":[…],"results_sha256":"…","schemaVersion":"1"}` |
| U30 | `select-holdout` | 出力は `{"cases":[…],"schemaVersion":"1"}` で、そのまま `run` の入力になる。条件のキーは U1 の六つで、`split` は `holdout`、分数は既約。並びは、9.4節の表の層の順（`unk-full`、`unk-wide`、`unk-mid`、`unk-narrow`、`unk-edge0`、`unk-edgehalf`、`unk-sym`、`unk-small`、`iid-unk`、`iid-unk-full`）で、層の中はハッシュの昇順。ハッシュは、`seed_hex + ":" + label` のASCIIのSHA-256の十六進（小文字）で、文字列として比べる。種が `^[0-9a-f]{64}$` でなければ終了コード2。候補とラベルの作り方は6.1節 |
| U31 | `write-artifact`、`check-artifact`（実装A） | `write-artifact` は `{"meta":…,"results":…,"results_sha256":…,"schemaVersion":"1"}` を、U7 の形で書く（日本語は `\u` の形になる）。`check-artifact` は、計算し直した `results` と `results_sha256` がファイルと同じで、`false` の check が無ければ終了コード0、そうでなければ1、読めなければ2 |
| U32 | 同点 | `select-holdout` でハッシュが同じなら `label` の昇順。`strict` は、差が0なら `false`。支えの切れ目は、U16 のとおり、正の長さで触れるものだけ。`horizon` は最小の $h$。大小と等しさは全て、分数の厳密な比較で決める |

### 3.2 check ごとの読み

「E」は方法Eの値、「式」は方法Fの値である。「列」は、方法Eで出た長さ $n$ の列を指す。$w_h$ は列 $h$ の確率、$p_h$ は $P(x_n=1\mid h)$。長さ $n+1$ の列の法則（$x_0..x_n$）も方法Eの値である。

| 名前 | 真になる条件 |
| --- | --- |
| `total_probability_is_one` | $\sum_hw_h=1$ |
| `one_convex_piece_per_history` | どの列も、面積が正の部分がちょうど一つ（`pieces` が `histories` と同じ） |
| `complement_symmetry` | どの列についても、全反転した列が出ていて、確率が同じ |
| `state_count_matches` | `histories` が `expected_count` と同じ |
| `state_count_polynomial_bound` | $m=2,\dots,n+1$ の全てで、M2 の式の値が $m^3$ 以下 |
| `history_probability_matches` | どの列でも $w_h=\frac1{4(b-a)}\int_{2a}^{2b}w_+$（式は F2） |
| `flip_formula_matches` | どの列でも、E の次の反転の確率（$B=0$ なら $p_h$、$B=1$ なら $1-p_h$）が、$\int\mathrm{clip}(\beta-v,0,w_+)\big/\int w_+$（F2）と同じ |
| `bc_bijective` | どの列の $C_n$ も valid で、`state.count` が `histories` と同じ |
| `pair_law_closed_form` | $\ell=1,\dots,n$ の全てで、E の $P(x_0\ne x_\ell)$ が `lag` の $\ell$ 番目と同じで、$\lvert1-2\kappa_\ell\rvert\le\frac1{4(b-a)\ell}$ |
| `lag_independence_matches_theorem` | E の値で、「$P(x_0\ne x_1)=\frac12$」の真偽が「$a+b=\frac12$」と同じ。$n\ge2$ なら、「$P(x_0\ne x_1)=P(x_0\ne x_2)=\frac12$」の真偽が `full_family` と同じ |
| `full_family_pairs_and_triples_uniform` | 位置 $0,\dots,\min(n,12)$（$n\le12$ では $x_n$ まで。長さ $n+1$ の列の法則を使う）から選んだどの二つでも、四通りの確率が全て $\frac14$。どの三つでも、八通りが全て $\frac18$ |
| `full_family_four_not_independent` | $k=1,\dots,n$ の全てで、$x_0..x_k$ が `0101…`（0で始まる）になる確率が $\frac1{4k}$。かつ $E[(-1)^{x_0+x_1+x_2+x_3}]=\frac13$ |
| `face_risk_closed_form` | `predictors.face.brier` が `closed_forms.face` と同じ |
| `markov_risk_matches_shorter_history` | $k\in\{1,2,3,5,8\}$、$k\le n$ の全てで、`predictors.markov_k.brier` が `risk_by_length[k]` と同じ |
| `full_family_baseline_values` | `face` の `brier` が $\frac14$。$n\ge2$ なら `markov_2` も $\frac14$。$n\ge3$ なら `markov_3` が $\frac29$ |
| `full_history_risk_nonincreasing` | $k=0,\dots,n-1$ の全てで `risk_by_length[k+1]` $\le$ `risk_by_length[k]` |
| `full_history_risk_positive` | `risk_by_length` の全ての要素が正 |
| `strict_over_face_matches_theorem` | 「`full_history` の `brier` が `face` の `brier` より小さい」の真偽が、「$n\ge3$、または、$n=2$ で `full_family` でない」と同じ |
| `state_risk_equals_full_history` | `BC`、`BVC`、`full_history` の `brier` が同じで、`risk_by_length[n]` とも同じ |
| `no_predictor_beats_full_history` | `predictors` の全部で、`brier` が `full_history` の `brier` 以上 |
| `selection_second_moment_matches` | `selection` の全ての規則で、E の $E[S_M]$ が $\frac M2$、`second_moment` が $\frac14\sum_{i,j=0}^{M-1}\rho_{s\lvert i-j\rvert}$（$\rho_0=1$、$\rho_\ell=1-2\kappa_\ell$ で、$\kappa_\ell$ は `lag` の値） |
| `future_laws_separate_states` | `horizon` が数である（`"not_found"` なら `false`） |
| `point_limit_law_bound` | どの列でも $\lvert w_h-\frac12w_+(a+b)\rvert\le\frac12(n-1)(b-a)$（$w_+$ はその列のもの）。かつ、列にわたる $\frac12w_+(a+b)$ の和が1 |

負の対照の5個:

| 名前 | 真になる条件 |
| --- | --- |
| `all_prefixes_kept` | `atoms` が $2^{n+1}$ |
| `every_bucket_exactly_half` | 全ての基準で `all_half` が真 |
| `every_risk_is_quarter` | 全ての基準で `brier` が $\frac14$ |
| `invalid_count_matches_formula` | `invalid_prefixes` が $2^n-N_{a,b}(n)$（M2 の式） |
| `valid_iff_balanced` | $2^n$ 個の列の全部で、「$C_n$ が valid」の真偽が、「反転の列 $f_1..f_{n-1}$ が balanced」の真偽と同じ。balanced は、同じ長さの全ての窓の組で、1の数の差が1以下であることを、定義どおりに調べる（長さ0と1の語は balanced） |

### 3.3 `"not_applicable"` になる条件（値による適用）

| check | `"not_applicable"` になる条件 |
| --- | --- |
| `full_family_pairs_and_triples_uniform`、`full_family_baseline_values` | `full_family` でない |
| `full_family_four_not_independent` | `full_family` でない、または $n\le2$ |
| `future_laws_separate_states` | $n>12$（このとき `horizon` は `"not_computed"`） |
| `valid_iff_balanced`（負の対照） | 全域の族でない |
| ほかの19個と、負の対照の4個 | ならない |

## 4. バイトの照合点

三件とも、設計の定義と3節の決め方だけから作った。下のJSONは、`results` の一件ぶんの正規の形で、一行がそのままバイトである（末尾の改行なし）。状態の表の値（列の確率と、次が表の確率）は、三通りの計算が一致した: 多角形を切る方法E、Farey の分点の上の台形則（方法F）、等間隔の格子の上の素朴な台形則（多角形も Farey の分点も使わない、別に書いた数行の計算）。一部は手計算でも確かめた（4.4節）。Pythonで作った文字列をNodeで読み、キーを並べ直して書くと、同じバイトになることも確かめた。

### 4.1 `unk:a=0:b=1/2:n=3`（split は `exploration`）

8列とも確率 $\frac18$。次に反転する確率は、反転の列 `00`、`01`、`10`、`11` の順に $\frac13,\frac13,\frac23,\frac23$。$R_H(0..3)=\frac14,\frac14,\frac14,\frac29$。`horizon` は3。

```json
{"a":{"den":"1","num":"0"},"b":{"den":"2","num":"1"},"checks":{"bc_bijective":true,"complement_symmetry":true,"face_risk_closed_form":true,"flip_formula_matches":true,"full_family_baseline_values":true,"full_family_four_not_independent":true,"full_family_pairs_and_triples_uniform":true,"full_history_risk_nonincreasing":true,"full_history_risk_positive":true,"future_laws_separate_states":true,"history_probability_matches":true,"lag_independence_matches_theorem":true,"markov_risk_matches_shorter_history":true,"no_predictor_beats_full_history":true,"one_convex_piece_per_history":true,"pair_law_closed_form":true,"point_limit_law_bound":true,"selection_second_moment_matches":true,"state_count_matches":true,"state_count_polynomial_bound":true,"state_risk_equals_full_history":true,"strict_over_face_matches_theorem":true,"total_probability_is_one":true},"closed_forms":{"face":{"den":"4","num":"1"},"lag":[{"den":"2","num":"1"},{"den":"2","num":"1"},{"den":"2","num":"1"}],"state_count":"8"},"comparisons":[{"baseline":"none","gap":{"den":"36","num":"1"},"strict":true},{"baseline":"face","gap":{"den":"36","num":"1"},"strict":true},{"baseline":"count","gap":{"den":"1","num":"0"},"strict":false},{"baseline":"count_face","gap":{"den":"1","num":"0"},"strict":false},{"baseline":"run","gap":{"den":"72","num":"1"},"strict":true},{"baseline":"markov_1","gap":{"den":"36","num":"1"},"strict":true},{"baseline":"markov_2","gap":{"den":"36","num":"1"},"strict":true},{"baseline":"markov_3","gap":{"den":"1","num":"0"},"strict":false},{"baseline":"BV","gap":{"den":"1","num":"0"},"strict":false}],"derived":{"full_family":true,"mean_beta":{"den":"2","num":"1"}},"enumeration":{"histories":"8","pieces":"8","total_probability":{"den":"1","num":"1"}},"family":"unknown_rotation","label":"unk:a=0:b=1/2:n=3","minimality":{"horizon":"3"},"n":"3","predictors":{"BC":{"brier":{"den":"9","num":"2"},"classes":"8"},"BV":{"brier":{"den":"9","num":"2"},"classes":"8","table":[{"key":"B=0|c20=0|c21=0","p":{"den":"3","num":"1"},"w":{"den":"8","num":"1"}},{"key":"B=0|c20=0|c21=1","p":{"den":"3","num":"2"},"w":{"den":"8","num":"1"}},{"key":"B=0|c20=1|c21=0","p":{"den":"3","num":"2"},"w":{"den":"8","num":"1"}},{"key":"B=0|c20=1|c21=1","p":{"den":"3","num":"1"},"w":{"den":"8","num":"1"}},{"key":"B=1|c20=1|c21=0","p":{"den":"3","num":"2"},"w":{"den":"8","num":"1"}},{"key":"B=1|c20=1|c21=1","p":{"den":"3","num":"1"},"w":{"den":"8","num":"1"}},{"key":"B=1|c20=2|c21=0","p":{"den":"3","num":"1"},"w":{"den":"8","num":"1"}},{"key":"B=1|c20=2|c21=1","p":{"den":"3","num":"2"},"w":{"den":"8","num":"1"}}]},"BVC":{"brier":{"den":"9","num":"2"},"classes":"8"},"count":{"brier":{"den":"9","num":"2"},"classes":"4","table":[{"key":"c=0","p":{"den":"3","num":"1"},"w":{"den":"8","num":"1"}},{"key":"c=1","p":{"den":"3","num":"2"},"w":{"den":"8","num":"3"}},{"key":"c=2","p":{"den":"3","num":"1"},"w":{"den":"8","num":"3"}},{"key":"c=3","p":{"den":"3","num":"2"},"w":{"den":"8","num":"1"}}]},"count_face":{"brier":{"den":"9","num":"2"},"classes":"6","table":[{"key":"c=0|B=0","p":{"den":"3","num":"1"},"w":{"den":"8","num":"1"}},{"key":"c=1|B=0","p":{"den":"3","num":"2"},"w":{"den":"4","num":"1"}},{"key":"c=1|B=1","p":{"den":"3","num":"2"},"w":{"den":"8","num":"1"}},{"key":"c=2|B=0","p":{"den":"3","num":"1"},"w":{"den":"8","num":"1"}},{"key":"c=2|B=1","p":{"den":"3","num":"1"},"w":{"den":"4","num":"1"}},{"key":"c=3|B=1","p":{"den":"3","num":"2"},"w":{"den":"8","num":"1"}}]},"face":{"brier":{"den":"4","num":"1"},"classes":"2","table":[{"key":"B=0","p":{"den":"2","num":"1"},"w":{"den":"2","num":"1"}},{"key":"B=1","p":{"den":"2","num":"1"},"w":{"den":"2","num":"1"}}]},"full_history":{"brier":{"den":"9","num":"2"},"classes":"8"},"markov_1":{"brier":{"den":"4","num":"1"},"classes":"2","table":[{"key":"0","p":{"den":"2","num":"1"},"w":{"den":"2","num":"1"}},{"key":"1","p":{"den":"2","num":"1"},"w":{"den":"2","num":"1"}}]},"markov_2":{"brier":{"den":"4","num":"1"},"classes":"4","table":[{"key":"00","p":{"den":"2","num":"1"},"w":{"den":"4","num":"1"}},{"key":"01","p":{"den":"2","num":"1"},"w":{"den":"4","num":"1"}},{"key":"10","p":{"den":"2","num":"1"},"w":{"den":"4","num":"1"}},{"key":"11","p":{"den":"2","num":"1"},"w":{"den":"4","num":"1"}}]},"markov_3":{"brier":{"den":"9","num":"2"},"classes":"8","table":[{"key":"000","p":{"den":"3","num":"1"},"w":{"den":"8","num":"1"}},{"key":"001","p":{"den":"3","num":"2"},"w":{"den":"8","num":"1"}},{"key":"010","p":{"den":"3","num":"2"},"w":{"den":"8","num":"1"}},{"key":"011","p":{"den":"3","num":"1"},"w":{"den":"8","num":"1"}},{"key":"100","p":{"den":"3","num":"2"},"w":{"den":"8","num":"1"}},{"key":"101","p":{"den":"3","num":"1"},"w":{"den":"8","num":"1"}},{"key":"110","p":{"den":"3","num":"1"},"w":{"den":"8","num":"1"}},{"key":"111","p":{"den":"3","num":"2"},"w":{"den":"8","num":"1"}}]},"none":{"brier":{"den":"4","num":"1"},"classes":"1","table":[{"key":"","p":{"den":"2","num":"1"},"w":{"den":"1","num":"1"}}]},"run":{"brier":{"den":"72","num":"17"},"classes":"6","table":[{"key":"B=0|r=1","p":{"den":"2","num":"1"},"w":{"den":"4","num":"1"}},{"key":"B=0|r=2","p":{"den":"3","num":"2"},"w":{"den":"8","num":"1"}},{"key":"B=0|r=3","p":{"den":"3","num":"1"},"w":{"den":"8","num":"1"}},{"key":"B=1|r=1","p":{"den":"2","num":"1"},"w":{"den":"4","num":"1"}},{"key":"B=1|r=2","p":{"den":"3","num":"1"},"w":{"den":"8","num":"1"}},{"key":"B=1|r=3","p":{"den":"3","num":"2"},"w":{"den":"8","num":"1"}}]}},"risk_by_length":[{"den":"4","num":"1"},{"den":"4","num":"1"},{"den":"4","num":"1"},{"den":"9","num":"2"}],"selection":[{"M":"3","c":"0","s":"1","second_moment":{"den":"4","num":"3"}},{"M":"2","c":"0","s":"2","second_moment":{"den":"2","num":"1"}},{"M":"1","c":"1","s":"2","second_moment":{"den":"4","num":"1"}},{"M":"1","c":"0","s":"3","second_moment":{"den":"4","num":"1"}},{"M":"1","c":"1","s":"3","second_moment":{"den":"4","num":"1"}},{"M":"1","c":"2","s":"3","second_moment":{"den":"4","num":"1"}},{"M":"1","c":"0","s":"4","second_moment":{"den":"4","num":"1"}},{"M":"1","c":"1","s":"4","second_moment":{"den":"4","num":"1"}},{"M":"1","c":"2","s":"4","second_moment":{"den":"4","num":"1"}}],"split":"exploration","state":{"count":"8","expected_count":"8","table":[{"B":"0","beta_hi":{"den":"2","num":"1"},"beta_lo":{"den":"1","num":"0"},"ceiling":[["2","0"]],"floor":[["0","0"]],"history":"000","p":{"den":"3","num":"1"},"w":{"den":"8","num":"1"}},{"B":"1","beta_hi":{"den":"1","num":"1"},"beta_lo":{"den":"1","num":"0"},"ceiling":[["1","0"]],"floor":[["0","0"],["2","1"]],"history":"001","p":{"den":"3","num":"2"},"w":{"den":"8","num":"1"}},{"B":"0","beta_hi":{"den":"1","num":"1"},"beta_lo":{"den":"2","num":"1"},"ceiling":[["0","0"]],"floor":[["2","2"]],"history":"010","p":{"den":"3","num":"2"},"w":{"den":"8","num":"1"}},{"B":"1","beta_hi":{"den":"1","num":"1"},"beta_lo":{"den":"1","num":"0"},"ceiling":[["0","0"],["2","1"]],"floor":[["1","1"]],"history":"011","p":{"den":"3","num":"1"},"w":{"den":"8","num":"1"}},{"B":"0","beta_hi":{"den":"1","num":"1"},"beta_lo":{"den":"1","num":"0"},"ceiling":[["0","0"],["2","1"]],"floor":[["1","1"]],"history":"100","p":{"den":"3","num":"2"},"w":{"den":"8","num":"1"}},{"B":"1","beta_hi":{"den":"1","num":"1"},"beta_lo":{"den":"2","num":"1"},"ceiling":[["0","0"]],"floor":[["2","2"]],"history":"101","p":{"den":"3","num":"1"},"w":{"den":"8","num":"1"}},{"B":"0","beta_hi":{"den":"1","num":"1"},"beta_lo":{"den":"1","num":"0"},"ceiling":[["1","0"]],"floor":[["0","0"],["2","1"]],"history":"110","p":{"den":"3","num":"1"},"w":{"den":"8","num":"1"}},{"B":"1","beta_hi":{"den":"2","num":"1"},"beta_lo":{"den":"1","num":"0"},"ceiling":[["2","0"]],"floor":[["0","0"]],"history":"111","p":{"den":"3","num":"2"},"w":{"den":"8","num":"1"}}],"table_inline":true,"table_sha256":"abf3c7efc9a7c70e435a1a35008e57b5998a3c3ae812566dbfbd59f0a87d303d"}}
```

この文字列のSHA-256: `7e993cb95f9774aa2d307d697f53c66c28e7fc0ba17158c034bdbf69e1adc2e2`

### 4.2 `unk:a=1/5:b=2/5:n=3`（split は `exploration`）

$\beta\in(\frac25,\frac45)$。列の数は8。`000` と `111` は確率 $\frac1{80}$ で、傾きの範囲は $(\frac25,\frac12)$、次は必ず反対の面になる。$R_H(0..3)=\frac14,\frac6{25},\frac{21}{128},\frac{131}{810}$。$\kappa_1,\kappa_2,\kappa_3=\frac35,\frac34,\frac13$。八つの状態で $P(x_3=1)$ が全て違うので、`horizon` は1。

```json
{"a":{"den":"5","num":"1"},"b":{"den":"5","num":"2"},"checks":{"bc_bijective":true,"complement_symmetry":true,"face_risk_closed_form":true,"flip_formula_matches":true,"full_family_baseline_values":"not_applicable","full_family_four_not_independent":"not_applicable","full_family_pairs_and_triples_uniform":"not_applicable","full_history_risk_nonincreasing":true,"full_history_risk_positive":true,"future_laws_separate_states":true,"history_probability_matches":true,"lag_independence_matches_theorem":true,"markov_risk_matches_shorter_history":true,"no_predictor_beats_full_history":true,"one_convex_piece_per_history":true,"pair_law_closed_form":true,"point_limit_law_bound":true,"selection_second_moment_matches":true,"state_count_matches":true,"state_count_polynomial_bound":true,"state_risk_equals_full_history":true,"strict_over_face_matches_theorem":true,"total_probability_is_one":true},"closed_forms":{"face":{"den":"25","num":"6"},"lag":[{"den":"5","num":"3"},{"den":"4","num":"3"},{"den":"3","num":"1"}],"state_count":"8"},"comparisons":[{"baseline":"none","gap":{"den":"1620","num":"143"},"strict":true},{"baseline":"face","gap":{"den":"4050","num":"317"},"strict":true},{"baseline":"count","gap":{"den":"5265","num":"317"},"strict":true},{"baseline":"count_face","gap":{"den":"32400","num":"1849"},"strict":true},{"baseline":"run","gap":{"den":"129600","num":"289"},"strict":true},{"baseline":"markov_1","gap":{"den":"4050","num":"317"},"strict":true},{"baseline":"markov_2","gap":{"den":"51840","num":"121"},"strict":true},{"baseline":"markov_3","gap":{"den":"1","num":"0"},"strict":false},{"baseline":"BV","gap":{"den":"1","num":"0"},"strict":false}],"derived":{"full_family":false,"mean_beta":{"den":"5","num":"3"}},"enumeration":{"histories":"8","pieces":"8","total_probability":{"den":"1","num":"1"}},"family":"unknown_rotation","label":"unk:a=1/5:b=2/5:n=3","minimality":{"horizon":"1"},"n":"3","predictors":{"BC":{"brier":{"den":"810","num":"131"},"classes":"8"},"BV":{"brier":{"den":"810","num":"131"},"classes":"8","table":[{"key":"B=0|c20=0|c21=0","p":{"den":"1","num":"1"},"w":{"den":"80","num":"1"}},{"key":"B=0|c20=0|c21=1","p":{"den":"27","num":"8"},"w":{"den":"80","num":"9"}},{"key":"B=0|c20=1|c21=0","p":{"den":"15","num":"14"},"w":{"den":"16","num":"3"}},{"key":"B=0|c20=1|c21=1","p":{"den":"45","num":"19"},"w":{"den":"16","num":"3"}},{"key":"B=1|c20=1|c21=0","p":{"den":"45","num":"26"},"w":{"den":"16","num":"3"}},{"key":"B=1|c20=1|c21=1","p":{"den":"15","num":"1"},"w":{"den":"16","num":"3"}},{"key":"B=1|c20=2|c21=0","p":{"den":"27","num":"19"},"w":{"den":"80","num":"9"}},{"key":"B=1|c20=2|c21=1","p":{"den":"1","num":"0"},"w":{"den":"80","num":"1"}}]},"BVC":{"brier":{"den":"810","num":"131"},"classes":"8"},"count":{"brier":{"den":"3510","num":"779"},"classes":"4","table":[{"key":"c=0","p":{"den":"1","num":"1"},"w":{"den":"80","num":"1"}},{"key":"c=1","p":{"den":"117","num":"76"},"w":{"den":"80","num":"39"}},{"key":"c=2","p":{"den":"117","num":"41"},"w":{"den":"80","num":"39"}},{"key":"c=3","p":{"den":"1","num":"0"},"w":{"den":"80","num":"1"}}]},"count_face":{"brier":{"den":"10800","num":"2363"},"classes":"6","table":[{"key":"c=0|B=0","p":{"den":"1","num":"1"},"w":{"den":"80","num":"1"}},{"key":"c=1|B=0","p":{"den":"36","num":"25"},"w":{"den":"10","num":"3"}},{"key":"c=1|B=1","p":{"den":"45","num":"26"},"w":{"den":"16","num":"3"}},{"key":"c=2|B=0","p":{"den":"45","num":"19"},"w":{"den":"16","num":"3"}},{"key":"c=2|B=1","p":{"den":"36","num":"11"},"w":{"den":"10","num":"3"}},{"key":"c=3|B=1","p":{"den":"1","num":"0"},"w":{"den":"80","num":"1"}}]},"face":{"brier":{"den":"25","num":"6"},"classes":"2","table":[{"key":"B=0","p":{"den":"5","num":"3"},"w":{"den":"2","num":"1"}},{"key":"B=1","p":{"den":"5","num":"2"},"w":{"den":"2","num":"1"}}]},"full_history":{"brier":{"den":"810","num":"131"},"classes":"8"},"markov_1":{"brier":{"den":"25","num":"6"},"classes":"2","table":[{"key":"0","p":{"den":"5","num":"3"},"w":{"den":"2","num":"1"}},{"key":"1","p":{"den":"5","num":"2"},"w":{"den":"2","num":"1"}}]},"markov_2":{"brier":{"den":"128","num":"21"},"classes":"4","table":[{"key":"00","p":{"den":"16","num":"15"},"w":{"den":"5","num":"1"}},{"key":"01","p":{"den":"8","num":"5"},"w":{"den":"10","num":"3"}},{"key":"10","p":{"den":"8","num":"3"},"w":{"den":"10","num":"3"}},{"key":"11","p":{"den":"16","num":"1"},"w":{"den":"5","num":"1"}}]},"markov_3":{"brier":{"den":"810","num":"131"},"classes":"8","table":[{"key":"000","p":{"den":"1","num":"1"},"w":{"den":"80","num":"1"}},{"key":"001","p":{"den":"45","num":"26"},"w":{"den":"16","num":"3"}},{"key":"010","p":{"den":"27","num":"8"},"w":{"den":"80","num":"9"}},{"key":"011","p":{"den":"15","num":"1"},"w":{"den":"16","num":"3"}},{"key":"100","p":{"den":"15","num":"14"},"w":{"den":"16","num":"3"}},{"key":"101","p":{"den":"27","num":"19"},"w":{"den":"80","num":"9"}},{"key":"110","p":{"den":"45","num":"19"},"w":{"den":"16","num":"3"}},{"key":"111","p":{"den":"1","num":"0"},"w":{"den":"80","num":"1"}}]},"none":{"brier":{"den":"4","num":"1"},"classes":"1","table":[{"key":"","p":{"den":"2","num":"1"},"w":{"den":"1","num":"1"}}]},"run":{"brier":{"den":"4800","num":"787"},"classes":"6","table":[{"key":"B=0|r=1","p":{"den":"8","num":"3"},"w":{"den":"10","num":"3"}},{"key":"B=0|r=2","p":{"den":"15","num":"14"},"w":{"den":"16","num":"3"}},{"key":"B=0|r=3","p":{"den":"1","num":"1"},"w":{"den":"80","num":"1"}},{"key":"B=1|r=1","p":{"den":"8","num":"5"},"w":{"den":"10","num":"3"}},{"key":"B=1|r=2","p":{"den":"15","num":"1"},"w":{"den":"16","num":"3"}},{"key":"B=1|r=3","p":{"den":"1","num":"0"},"w":{"den":"80","num":"1"}}]}},"risk_by_length":[{"den":"4","num":"1"},{"den":"25","num":"6"},{"den":"128","num":"21"},{"den":"810","num":"131"}],"selection":[{"M":"3","c":"0","s":"1","second_moment":{"den":"10","num":"3"}},{"M":"2","c":"0","s":"2","second_moment":{"den":"4","num":"1"}},{"M":"1","c":"1","s":"2","second_moment":{"den":"4","num":"1"}},{"M":"1","c":"0","s":"3","second_moment":{"den":"4","num":"1"}},{"M":"1","c":"1","s":"3","second_moment":{"den":"4","num":"1"}},{"M":"1","c":"2","s":"3","second_moment":{"den":"4","num":"1"}},{"M":"1","c":"0","s":"4","second_moment":{"den":"4","num":"1"}},{"M":"1","c":"1","s":"4","second_moment":{"den":"4","num":"1"}},{"M":"1","c":"2","s":"4","second_moment":{"den":"4","num":"1"}}],"split":"exploration","state":{"count":"8","expected_count":"8","table":[{"B":"0","beta_hi":{"den":"2","num":"1"},"beta_lo":{"den":"5","num":"2"},"ceiling":[["2","0"]],"floor":[["0","0"]],"history":"000","p":{"den":"1","num":"1"},"w":{"den":"80","num":"1"}},{"B":"1","beta_hi":{"den":"5","num":"4"},"beta_lo":{"den":"5","num":"2"},"ceiling":[["1","0"]],"floor":[["0","0"],["2","1"]],"history":"001","p":{"den":"45","num":"26"},"w":{"den":"16","num":"3"}},{"B":"0","beta_hi":{"den":"5","num":"4"},"beta_lo":{"den":"2","num":"1"},"ceiling":[["0","0"]],"floor":[["2","2"]],"history":"010","p":{"den":"27","num":"8"},"w":{"den":"80","num":"9"}},{"B":"1","beta_hi":{"den":"5","num":"4"},"beta_lo":{"den":"5","num":"2"},"ceiling":[["0","0"],["2","1"]],"floor":[["1","1"]],"history":"011","p":{"den":"15","num":"1"},"w":{"den":"16","num":"3"}},{"B":"0","beta_hi":{"den":"5","num":"4"},"beta_lo":{"den":"5","num":"2"},"ceiling":[["0","0"],["2","1"]],"floor":[["1","1"]],"history":"100","p":{"den":"15","num":"14"},"w":{"den":"16","num":"3"}},{"B":"1","beta_hi":{"den":"5","num":"4"},"beta_lo":{"den":"2","num":"1"},"ceiling":[["0","0"]],"floor":[["2","2"]],"history":"101","p":{"den":"27","num":"19"},"w":{"den":"80","num":"9"}},{"B":"0","beta_hi":{"den":"5","num":"4"},"beta_lo":{"den":"5","num":"2"},"ceiling":[["1","0"]],"floor":[["0","0"],["2","1"]],"history":"110","p":{"den":"45","num":"19"},"w":{"den":"16","num":"3"}},{"B":"1","beta_hi":{"den":"2","num":"1"},"beta_lo":{"den":"5","num":"2"},"ceiling":[["2","0"]],"floor":[["0","0"]],"history":"111","p":{"den":"1","num":"0"},"w":{"den":"80","num":"1"}}],"table_inline":true,"table_sha256":"7202f9d6b5e019d8baf835169d91a8bfe7b0751fafdfc74113e6d7620b793205"}}
```

この文字列のSHA-256: `8dc3d52bd1ed2406e9300b36b276b2b12275ae044e7027234b6bae4aa7dd889c`

### 4.3 `iid-unk:a=0:b=1/2:n=3`（split は `exploration`）

長さ3の列は8個とも valid（反転の列が長さ2で、どれも balanced）。原子は16個。

```json
{"a":{"den":"1","num":"0"},"atoms":"16","b":{"den":"2","num":"1"},"checks":{"all_prefixes_kept":true,"every_bucket_exactly_half":true,"every_risk_is_quarter":true,"invalid_count_matches_formula":true,"valid_iff_balanced":true},"family":"iid_control","invalid_prefixes":"0","label":"iid-unk:a=0:b=1/2:n=3","n":"3","predictors":{"BC":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"8"},"BV":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"8"},"BVC":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"8"},"count":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"4"},"count_face":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"6"},"face":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"2"},"full_history":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"8"},"markov_1":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"2"},"markov_2":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"4"},"markov_3":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"8"},"run":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"6"}},"split":"exploration"}
```

この文字列のSHA-256: `15e85a4937fab1236e1c1df1cb34807f13f7462df8c0ac583cbdc09e287dfaa7`

### 4.4 三件をこの順に並べた入力に対する `run` の出力

`results_sha256`: `078ae7d1d77b67209c67b1ba5de5eb046ea6b75bfd57b8f08239b6c03942bfcf`

（配列 `results` の正規のJSONのSHA-256である。標準出力の全体は、`{"results":[…],"results_sha256":"…","schemaVersion":"1"}` に改行を一つ足した 17,125 バイトになる。）

手計算で確かめた値（4.2節）: `001` は $w(\beta)=\min(\beta,1-\beta)$ で、面積 $\frac3{20}$、確率 $\frac3{16}$。次に反転する部分の面積は $\int_{1/2}^{2/3}(2\beta-1)+\int_{2/3}^{4/5}(1-\beta)=\frac{19}{300}$ で、$p=1-\frac{19}{45}=\frac{26}{45}$。`010` は面積 $\frac9{100}$、反転の部分 $\frac2{75}$、$p=\frac8{27}$。`011` は反転の部分 $\frac7{50}$、$p=\frac1{15}$。`count` の `c=1` は、重み $\frac{39}{80}$、$p=\frac{76}{117}$。$s=1$ の二次のモーメントは $\frac14(3+4\rho_1+2\rho_2)=\frac3{10}$。

### 4.5 値ではなく、決め方に依る項目

確率、risk、状態の数、`horizon` の値に、不確かな項目は無い。次の項目は、3節の決め方が変われば変わる。

- `closed_forms` のキーが三つだけであること（U20）。前の定理では `markov_k` も入っていた。
- `selection` が9要素であること（$c<n$ なので $(4,3)$ が無い。U22）。
- `pieces` を、長さ $n$ の分だけ数えること（U12）。途中の長さの分も足す読みでは、4.1節と4.2節の `"8"` が `"14"` になる。
- `horizon` を、コインの条件付き分布で、全ての状態の組について比べること（U23）。反転の分布で比べる読みでは、全反転で写り合う二つの状態が分かれないので、値が変わる。
- `comparisons` に `none` と `BV` を入れ、`BC`、`BVC`、`full_history` を入れないこと（U21）。
- 負の対照に `none` を入れないこと、`all_half` を基準ごとに出すこと（U26）。

### 4.6 参考のダイジェスト（採用案が3節と同じ決め方を採った場合だけ使える）

登録した探索の17件の、`results` の一件ぶんのSHA-256（試作の値。test の期待値に使ってよいのは、採用案が確かめた後である）。

| ラベル | SHA-256 | 列の数 | `horizon` |
| --- | --- | ---: | --- |
| `unk:a=0:b=1/2:n=1` | `f1ace650e4c79e265928ca0614ee526b5e712cf8d0366f296b8d54abeef56997` | 2 | 3 |
| `unk:a=0:b=1/2:n=2` | `1cc098fb19a0a35a41495477a85792b9b0f66f68a56d93e215f3237fba01361c` | 4 | 3 |
| `unk:a=0:b=1/2:n=3` | `7e993cb95f9774aa2d307d697f53c66c28e7fc0ba17158c034bdbf69e1adc2e2` | 8 | 3 |
| `unk:a=0:b=1/2:n=4` | `6e277616c301d6d468f1c78bdbd4127f17fa046141714d130883f7588c267e9e` | 16 | 2 |
| `unk:a=0:b=1/2:n=5` | `1d9d00d889c7230116bd310757ee266cf3459777c7d889e523dda5224621e94d` | 28 | 2 |
| `unk:a=0:b=1/2:n=6` | `52ce971b0326ef5cf9bce7dd5aa8bc88a18aa4bd44c569ea12f1eb9b28afaa17` | 48 | 3 |
| `unk:a=0:b=1/2:n=7` | `4e449e8ce5013cd864f28d08d0f61b6f5ca371d5026a5ae2e2ba2dc57a91f9ea` | 72 | 4 |
| `unk:a=0:b=1/2:n=8` | `1c9be27466580b25752bc7249dbe46470e57dc800da8ab9eb9aaa73acd7e45ee` | 108 | 5 |
| `unk:a=0:b=1/2:n=12` | `f786bbff8dec51ae33add2d3d1b976957504edb0e3f8b0a835ca31c8654d8443` | 356 | 9 |
| `unk:a=0:b=1/2:n=16` | `deef15719ce77d87e4ccd12dcdeebb59b9078a9f83719d5632dd70d4fd93c517` | 836 | `"not_computed"` |
| `unk:a=1/5:b=2/5:n=10` | `6f31c26e6b0568b83e29053ae032f87c681389913b313664a20f176768245988` | 100 | 5 |
| `unk:a=1/10:b=1/8:n=10` | `94de10d04ef5abef11b4f0e1a7f36e22231998907666414d145982bb83e66e25` | 22 | 7 |
| `unk:a=0:b=1/4:n=10` | `c1efb11c58f57415d9c715fe3a3fbbbb6919d885372fc4f1201eab53522b958d` | 106 | 7 |
| `unk:a=1/4:b=1/2:n=10` | `5f45861cc7c12d42e490d6c92198a9da99f9d8592815aab94818ffcf6c40d0a9` | 106 | 7 |
| `unk:a=1/5:b=3/10:n=9` | `08a9523cbf0e1f5235ba91a47032a77b3a61e2d3285fbe2fa91bfb497c43fd45` | 40 | 5 |
| `iid-unk:a=0:b=1/2:n=8` | `72187d0a263822208482b5dd17a57ba8b5b650741a4ab1aa5745f835ba356e7f` | — | — |
| `iid-unk:a=1/5:b=2/5:n=8` | `949279367b8d3d74aaed9fbb57df8eaee6c30d3326f1d53413d82b0b9ddd31a8` | — | — |

17件をこの順に並べた入力の `results_sha256` は `6d12ed04751c1ac9424ba4ad02af88fe8cd1087d039dd805851e7da7196ef159`。

## 5. 封印の前の照合に使う条件

七件を提案する。どれも、登録した44件にも、9.4節の候補にも無い（分母は8、25、41、50、82）。`split` は `exploration` と書く。分岐を通すのは 1、2、3、4、6 の五件で、5 と 7 は、最も大きい大きさを通すためのものである。全部で、Pythonの試作が63秒だった（ほとんどが五件目）。

| # | ラベル | 封印の後に初めて通る分岐 | 試作の値 |
| ---: | --- | --- | --- |
| 1 | `unk:a=1/8:b=3/8:n=2` | 全域でない族の $n=2$（`unk-small`）。$a+b=\frac12$ なので `face` のriskは $\frac14$ だが、$n=2$ で狭義に勝つ（M7 の4 の境目）。$\kappa_1=\frac12$ で $\kappa_2\ne\frac12$。`markov_k` は $k\le2$ だけ。登録した全域でない族は、全て $n\ge6$ である | 列の数4、$R_H(2)=\frac3{16}$、`horizon` 2 |
| 2 | `unk:a=1/41:b=2/41:n=9` | 分母が $n-1$ 以下の分数を内側に一つも含まない狭い区間（`unk-small`、`unk-narrow`）。列の数が $2n$ になる。登録した条件には、$n\ge4$ でこの形が無い | 列の数18、`horizon` 9 |
| 3 | `unk:a=20/41:b=1/2:n=12` | $b=\frac12$ の端で、候補のどれよりも狭い区間（幅 $\frac1{82}$。候補の最も狭い幅は $\frac1{74}$）。`horizon` が二桁で、候補で見込まれる最大より大きい | 列の数24、`horizon` 40 |
| 4 | `unk:a=10/41:b=21/82:n=5` | `unk-sym` の形（$b$ の分母が $2D$）。状態の表を出力に入れる大きさ（$n\le8$）で、`horizon` が大きい | 列の数16、`horizon` 40 |
| 5 | `unk:a=1/50:b=12/25:n=40` | 登録した最大（$n=34$、$n=36$）を超える大きさ（`unk-full` の $n\ge35$）。列の数は12,500で、全域の族の $n=40$（式の値は12,980）に近い。分数の桁が最も大きくなり、Nodeで整数の桁あふれが起きないことを見る | 列の数12,500、Pythonで57秒 |
| 6 | `iid-unk:a=1/41:b=2/41:n=7` | 負の対照で $n<8$（`markov_8` が無い。`iid-unk` の $n=6,7$）。登録した負の対照は、全て $n\ge8$ である | invalid 114、`BC` 16、`BVC` 42 |
| 7 | `iid-unk:a=1/8:b=3/8:n=15` | 負の対照の最大の大きさ（原子 $2^{16}$ 個。`iid-unk-full` の $n=15$） | invalid 32,400、`BC` 370、`BVC` 496、Pythonで7秒 |

- 5 と 7 に、設計が時間の計測に使った族 $(\frac1{1000},\frac{499}{1000})$ を使わない理由: この族は、分母が $n$ 以下の分数を全て内側に含むので、到達可能な列の集合が全域の族と同じになる。負の対照の出力は valid な列の集合だけで決まるので、この族の $n=15$ の出力は、候補 `iid-unk:a=0:b=1/2:n=15` が出すはずの数と同じになる。封印の前に、候補と同じ数を二つの実装で突き合わせることになるので、避けた（2.4節、10節）。
- 七件の一件ぶんのSHA-256（試作の値。二つの実装が食い違ったときに、Commanderが三つ目の値として使える）:

| ラベル | SHA-256 |
| --- | --- |
| `unk:a=1/8:b=3/8:n=2` | `7598b6ef7936412b99e5a8d1aec6f5b4759931ba43870aa8b73cea39e9089550` |
| `unk:a=1/41:b=2/41:n=9` | `e6f8586f9645eaf69f70971f0e91a768bb6bcf997e54a3051baf17dea22ad567` |
| `unk:a=20/41:b=1/2:n=12` | `1e188ad27f36f721e9289c0537d7dc03011187e7407e786c91ede6ceefcfa648` |
| `unk:a=10/41:b=21/82:n=5` | `41dc28b3020e7f98559cf639e29d644730b3a5b5719cabf4a68c84b0d563a9ff` |
| `unk:a=1/50:b=12/25:n=40` | `ac3722a38fab2d3b48ecfef5da3147163a1b67e8db652edb9f3d3436aed4ff1c` |
| `iid-unk:a=1/41:b=2/41:n=7` | `4231412be554c2288d7946cffd28cf351e5e440475c6fdf5468b756e787012a0` |
| `iid-unk:a=1/8:b=3/8:n=15` | `70ff025dcfef3d16363a916c122b6b1713e5329d5038ca9a61c5ce74c4c6efa2` |

- 七件をこの順に並べた入力の `results_sha256` は `3e11b2e0c9cd959ed7eaab4ceabf77ab761a59fab58598208578f0605df0699d`。
- `"not_found"` の分岐は、封印の前の照合では通せない（check が偽になり、終了コードが1になる）。test で通す（8.1節の「終了コード1」）。
- でたらめな種での `select-holdout` の出力（6.2節）も、前の採用案と同じ手続きで比べる。選ばれた条件は計算しない。

## 6. 9.4節の候補の数の数え直し

ラベルを並べて数えただけで、条件は一件も計算していない。

### 6.1 候補とラベルの作り方

- $D\in\{23,29,31,37\}$、$T=\frac{D-1}2$ とする。$1\le i<j\le T$ の組を、$d=j-i$ で三つに分ける: $4d\ge D$ なら `unk-wide`、$8d\ge D$ かつ $4d<D$ なら `unk-mid`、$8d<D$ なら `unk-narrow`。区間は $(\frac iD,\frac jD)$。
- `unk-edge0` は $(0,\frac jD)$（$1\le j\le T$）。`unk-edgehalf` は $(\frac iD,\frac12)$（$1\le i\le T$）。`unk-sym` は $(\frac iD,\frac{D-2i}{2D})$（$i\ge1$、$4i<D$）。$D$ は奇数の素数なので、どの分数もこのままで既約である。
- ラベルは `unk:a=<a>:b=<b>:n=<n>`、負の対照は `iid-unk:a=<a>:b=<b>:n=<n>`。0は `0`、$\frac12$ は `1/2` と書く。`unk-sym` の $b$ は分母が $2D$ になる（例: `unk:a=2/37:b=33/74:n=28`）。
- `unk-full` は $(0,\frac12)$ で $n\in\{31,32,33,35,36,37,38,39,40\}$（2.3節の異議の (a) を採る場合は $\{35,\dots,40\}$）。`unk-small` と `iid-unk` は、上の548個の区間の全部。`iid-unk-full` は $(0,\frac12)$ で $n\in\{14,15\}$。`family` は、`iid-unk` と `iid-unk-full` が `iid_control`、ほかは `unknown_rotation`。
- 候補を作る順は、結果に影響しない（ハッシュで並べ直す）。

| $D$ | $T$ | wide | mid | narrow | edge0 | edgehalf | sym |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 23 | 11 | 15 | 21 | 19 | 11 | 11 | 5 |
| 29 | 14 | 21 | 34 | 36 | 14 | 14 | 7 |
| 31 | 15 | 28 | 38 | 39 | 15 | 15 | 7 |
| 37 | 18 | 36 | 55 | 62 | 18 | 18 | 9 |
| 計 | | 100 | 148 | 156 | 58 | 58 | 28 |

区間は合わせて548個で、全て相異なる（設計の値と同じ）。

| 層 | 区間の数 | $n$ | 候補の数 | 件数 | 設計の値 |
| --- | ---: | --- | ---: | ---: | ---: |
| `unk-full` | 1 | 9通り | 9 | 2 | 9 |
| `unk-wide` | 100 | 13〜24 | 1,200 | 3 | 1200 |
| `unk-mid` | 148 | 13〜28 | 2,368 | 3 | 2368 |
| `unk-narrow` | 156 | 13〜36 | 3,744 | 3 | 3744 |
| `unk-edge0` | 58 | 13〜28 | 928 | 2 | 928 |
| `unk-edgehalf` | 58 | 13〜28 | 928 | 2 | 928 |
| `unk-sym` | 28 | 13〜28 | 448 | 2 | 448 |
| `unk-small` | 548 | 2〜12 | 6,028 | 3 | 6028 |
| `iid-unk` | 548 | 6〜12 | 3,836 | 1 | 3836 |
| `iid-unk-full` | 1 | 14、15 | 2 | 1 | 2 |
| 計 | | | 19,491 | 22 | |

### 6.2 重なりと、でたらめな種での出力

- 19,491個のラベルは全て相異なる。層どうしで重ならない理由: `unk-small` は $n\le12$、ほかの `unk` の層は $n\ge13$。三つの幅の層は $d$ で分かれる。`unk-edge0` は $a=0$、`unk-edgehalf` は $b=\frac12$、`unk-sym` は $b$ の分母が $2D$。負の対照は頭が `iid-unk:`。全域の族は、548個の区間に入らない。
- 登録した44件のラベルとも、区間とも、重ならない（機械で確かめた）。
- 鏡映（M0 の3）で写り合う組も、候補の中には無い（$(\frac iD,\frac jD)$ の鏡映は分母が $2D$ になる。`unk-sym` は自分自身に写る）。
- 値の入れ子はある（2.2節の8、2.3節）。
- でたらめな種での `select-holdout` の標準出力（改行を含む）のSHA-256（試作の値。U30 の決め方に依る）:
  - 種が `0` を64個: `eae3d4f439bdfcddb44db478108a6d60634fcfa9a38350a800133bd35eb39683`（3192バイト）。選ばれるラベルは順に `unk:a=0:b=1/2:n=36`、`unk:a=0:b=1/2:n=32`、`unk:a=1/31:b=13/31:n=13`、`unk:a=1/31:b=15/31:n=23`、`unk:a=4/37:b=14/37:n=18`、`unk:a=3/37:b=10/37:n=16`、`unk:a=6/23:b=10/23:n=21`、`unk:a=10/29:b=14/29:n=21`、`unk:a=6/23:b=8/23:n=29`、`unk:a=11/37:b=12/37:n=25`、`unk:a=7/31:b=10/31:n=17`、`unk:a=0:b=13/31:n=15`、`unk:a=0:b=10/37:n=25`、`unk:a=3/23:b=1/2:n=27`、`unk:a=11/23:b=1/2:n=27`、`unk:a=2/37:b=33/74:n=28`、`unk:a=2/37:b=33/74:n=27`、`unk:a=18/37:b=1/2:n=8`、`unk:a=5/31:b=1/2:n=5`、`unk:a=1/29:b=12/29:n=5`、`iid-unk:a=4/37:b=16/37:n=8`、`iid-unk:a=0:b=1/2:n=15`。
  - 種が `f` を64個: `59307599fb5d643f22c9250bfc06108b056a25da04bba64467b72c69646cfd31`（3188バイト）。
  - これらの条件は計算していない。

## 7. 二つの実装の計算の進め方

### 7.1 分け方

実装Bは、設計の文のとおりに進める。実装Aは、同じ値を与える別の進め方を使い、小さい条件で定義どおりの進め方と一致することを test に入れる。同じ誤りが両方に入りにくいように、帯の偶奇の規則、分点の作り方、被積分関数の形を、二つで変える。

| 部分 | 実装A（Python） | 実装B（Node） |
| --- | --- | --- |
| 方法E: 一枚伸ばす | 多角形の内側を通る直線 $2(\Phi+t\alpha)=m$ だけで切る。切れた部分ごとに、内点（頂点の平均）で定義 $x_t=\mathbf 1\{\mathrm{frac}(\Phi+t\alpha)\ge\frac12\}$ を評価して、コインを決める。帯の偶奇の規則は使わない | 設計の8節の文のとおり、$c\in\{0,1\}$ ごとに、$c$ と偶奇が同じ全ての $m$（$0\le m\le t+1$）の帯で切る。枝を刈らない。点での評価は使わない |
| 方法E: 数 | `fractions.Fraction` の座標 | `BigInt` の同次座標 $(X,Y,W)$。符号は $AX+BY+CW$、交点は $s_iP_j-s_jP_i$ で、割り算は約分だけ |
| 方法F2: 分点 | Farey 列の隣の項の漸化式で作る。傾きの範囲 $[\beta_{lo},\beta_{hi}]$ の外の分点は飛ばす（設計が許している） | $q\le n$ の全ての $p/q$ を作り、重複を除いて並べる。飛ばさない |
| 方法F2: 被積分関数 | M4 の式の右辺。$\delta_j$ から $u,v,w$ を作り、$\mathrm{clip}(\beta-v,0,w_+)$ | M4 の式の左辺。$\bigl(U-\max(L,\ F_{n-1}+1-n\beta)\bigr)_+$ を、分母を払った整数で評価する |
| F1: $\varphi_{a,b}(q)$ | $p$ の範囲を切り上げと切り捨てで求めて数える | $p=0,\dots,q$ を全部調べる |
| F3: $\kappa_\ell$ | 三角波の原始関数 | 単位区間ごとの台形の面積の和 |
| $I$ と支えの切れ目 | U15 と U16 の式（二点ごとの傾き） | 定義どおり。$(2a,2b)$ を分母 $n-1$ 以下の分数で区切り、区切りの間の中点で、$w>0$ かどうかと、包みに触れている $j$ を調べる（$I$ の端と支えの両方が出る） |
| 状態を分ける未来の長さ | 一度分かれた状態は、それ以上伸ばさない（分布は、長くしても同じにならない） | $h$ ごとに、全ての状態の分布を作って比べる |
| 負の対照 | 列を整数のビットで持つ。balanced は累積和から、窓の長さごとの最大と最小 | 列を文字列で持つ。balanced は全ての窓の組を定義どおり |

試作で確かめたこと（証拠には数えない）:

- 「直線で切って内点で評価する」進め方と、「帯で切る」進め方（枝を刈るものと刈らないもの）は、探索の17件で、出力のバイトが同じだった。
- 「分かれた状態を伸ばさない」進め方も、同じバイトだった。
- U15 と U16 の式と、定義どおりに求めた $I$ と支えの切れ目は、探索の族の全ての二値列（$n\le9$、1,534個）で一致した。
- M4 の式の左辺と右辺は、探索の六つの族の全ての二値列（$n\le8$）の全ての分点で一致した。Farey 列の漸化式は、位数40まで総当たりと一致した。
- Nodeの試作（定義どおりの方法E、整数だけの方法F2）と、Pythonの試作の列の法則（列、確率、次が表の確率を並べたもののSHA-256）は、六つの条件で一致した（全域に近い族の $n=40$ の12,980列を含む）。

### 7.2 測った時間

機械は一台（Python 3.12.15、Node v24.13.0）。Pythonの試作は、帯を多角形に掛かるものだけに絞る進め方と、`fractions.Fraction` を使い、速くする工夫は入れていない。Nodeの試作は、方法Eと方法F2だけを作った（表、特徴、check は無い）。登録した validation と候補の条件は計算せず、同じ大きさの、どちらにも無い条件で測った。

| 条件 | 何の代わりか | 列の数 | Python（全部） | Node（方法E＋F2、定義どおり） |
| --- | --- | ---: | ---: | ---: |
| 登録した探索の17件 | そのもの | — | 3.3秒 | — |
| `unk:a=1/1000:b=499/1000:n=24` | `unk-wide` の最大（$n=24$） | 2,812 | 6.0秒 | 0.4秒 |
| 同、$n=28$ | `unk-edge0`、`unk-edgehalf`、`unk-sym` の最大 | 4,456 | 11.0秒 | — |
| 同、$n=30$ | validation の全域の $n=30$ | 5,480 | 15.3秒 | — |
| 同、$n=32$ | — | 6,652 | 20.9秒 | 1.4秒 |
| 同、$n=34$ | validation の全域の $n=34$ | 7,988 | 27.7秒 | 1.9秒 |
| 同、$n=40$ | **候補で最も重い**（`unk-full` の $n=40$） | 12,980 | 57.8秒 | 4.1秒 |
| `unk:a=1/50:b=12/25:n=40` | 同じ大きさで、到達可能な列の集合が全域の族と違う族（5節の5） | 12,500 | 57.4秒 | 3.5秒 |
| `unk:a=1/12:b=3/20:n=36` | validation の $(\frac1{11},\frac2{13})$、$n=36$ | 1,318 | 4.8秒 | 0.2秒 |
| `unk:a=1/8:b=6/25:n=36` | `unk-narrow` の最大（幅が $\frac18$ 近く、$n=36$） | 2,322 | 8.5秒 | 0.3秒 |
| `unk:a=1/8:b=3/8:n=28` | `unk-mid` の最大 | 2,260 | 5.5秒 | — |
| `unk:a=1/5:b=11/40:n=28` | validation の $(\frac3{14},\frac27)$、$n=28$ | 674 | 1.7秒 | — |
| `unk:a=3/20:b=9/20:n=22`、`unk:a=1/8:b=3/8:n=24` | validation の $n=20$〜$24$ の区間 | 1,370、1,436 | 2.4秒、2.8秒 | — |
| `unk:a=10/41:b=21/82:n=12` | `horizon` が最も大きくなる形（40） | 44 | 0.3秒（刈らないと4.6秒） | — |
| `iid-unk:a=1/8:b=3/8:n=13`、`n=15` | 負の対照の最大（validation の $n=13$、候補の $n=15$ の大きさ） | — | 1.4秒、7.3秒 | — |

- Pythonの内訳（$n=40$）: 方法E 9.6秒、特徴と方法F 45.2秒、表と check 2.9秒。特徴と方法Fは、二点ごとの分数を作る所が大半で、整数の比較に直せば縮む。直さなくても足りる。
- Pythonで帯を刈らず、分点も飛ばさないと、$n=24$ で48.6秒（6.0秒の8倍）掛かった。$n=40$ では10分を超える見込みなので、定義どおりの進め方はNodeが受け持つ。
- 見込み: 登録した44件は、Pythonで約1分半、Nodeで10秒以内。封印の後の22件は、最も重い選ばれ方（`unk-full` が $n=39,40$）でも、Pythonで5分以内。前の設計の目安（各実装10分以内）に収まる。これは大きさの近い条件からの見積もりで、validation と候補の条件そのものは計算していない。
- `horizon` を探す範囲（96）に達する見込みは低い。測った範囲では、$\frac1{2(b-a)}-1$ 以下だった。幅 $\frac1{82}$ の三つの区間（端が0、端が $\frac12$、$\frac14$ について対称）で40、$(0,\frac1{41})$ で19、幅 $\frac1{41}$ のほかの三つの区間で9から12。候補の最も狭い幅 $\frac1{74}$ では、36前後が上限の見込みである。

## 8. test と、定理の文書

### 8.1 test の一覧（二つの実装で、同じ群の名前を使う。実装Bは、実装Aの成果物を読まない）

| 群 | 内容 |
| --- | --- |
| 数 | 分数の既約化、負の数、大きい整数。実装Bは、`BigInt` の割り算（0へ向けて切り捨てる）を床に直す関数。実装Aは、**出力に浮動小数点が一つも無いこと**（正規のJSONを書く関数が、整数と分数のほかを受け取ったら止まる）。試作では `max(分数, 0) / 2` が、分数が負のとき `0 / 2 = 0.0` になり、和が浮動小数点になって check が一つ偽になった |
| 正規のJSON | キーの順（大文字、`_`、小文字）、空の `key`、`label` の中の `"` と `\`、末尾の改行、ダイジェスト |
| 照合点 | 4節の三件のバイトとSHA-256、三件を並べた `results_sha256` |
| 正常系 | 探索の条件で、check が全て `true` か `"not_applicable"`。期待値（試作で導き直した値）: 全域の族の $n=1..8,12,16$ の列の数 $2,4,8,16,28,48,72,108,356,836$。$R_H(1..8)$ は設計の15節の値、$R_H(12)=\frac{10054769}{139708800}$、$R_H(16)=\frac{9480489479}{173145772800}$。`horizon` は $n=1..8$ で $3,3,3,2,2,3,4,5$、$n=12$ で9。$n=10$ の四つの区間（$(\frac15,\frac25)$、$(\frac1{10},\frac18)$、$(0,\frac14)$、$(\frac14,\frac12)$）は、列の数 $100,22,106,106$、$R_H=\frac{3453173}{43545600},\frac1{18},\frac{32104571}{381024000}$（後の二つは同じ）、`horizon` $5,7,7,7$。$(\frac15,\frac3{10})$、$n=9$ は $40$、$\frac{97}{1323}$、5 |
| 境界 | $n=1,2,3$。$a=0$。$b=\frac12$。全域の族。$a+b=\frac12$ で全域でない区間の $n=2$（`unk:a=1/8:b=3/8:n=2`。`strict_over_face_matches_theorem` の右辺が真になる）。内側に分母 $n-1$ 以下の分数が無い狭い区間（`unk:a=1/41:b=2/41:n=9` で列の数18）。端が分母の小さい分数に重なる区間（`unk:a=1/6:b=1/3` の $n=5$ で列の数16、$n=9$ で60）。$n>12$（`horizon` が `"not_computed"`）。$n=9$（`table_inline` が偽で、`table_sha256` は全部の行から作る） |
| 特徴 | 設計の例（全域の族、`001`）の $I$、底の支え、天井の支え。U15 と U16 の式と、定義どおりの計算の一致（$n\le8$ の全ての二値列）。一点で触れるだけの $j$ が入らないこと。特徴の関数の引数が、列と $a$、$b$ だけであること |
| 方法Eと方法F | 小さい条件で、実装の部品を使わない素朴な再計算とも照合する。$\beta$ を、$\mathrm{lcm}(1,\dots,n)$ と $2a$、$2b$ の分母の公倍数を分母にした等間隔の点に取り、$w_+$ と $\mathrm{clip}$ を定義から評価して台形則で足す（全ての折れ点が格子に乗るので、厳密になる）。`unk:a=1/5:b=2/5:n=3` で、分点の分母を $n-1$ までにすると `flip_formula_matches` が偽になること、$2a$ と $2b$ を分点から外すと `history_probability_matches` も偽になることを見る（全域の族では、0と1がもともと分点なので、後者は偽にならない） |
| check が形だけでないこと | 閉じた式に別の $(a,b)$ を渡すと、`history_probability_matches`、`flip_formula_matches`、`face_risk_closed_form`、`pair_law_closed_form`、`state_count_matches` が偽になる |
| M7 の3 | 探索の条件の全ての $k\le n$ で、$4(k+1)R_H(k)\le\lfloor\log_2N_{a,b}(k+1)\rfloor$（分数と整数の比較。全域の族の $k=1,2$ では等号） |
| `horizon` | 全域の族の $n=1$ で3（$h=1,2$ では二つの状態の分布が同じ）。$(\frac15,\frac25)$、$n=3$ で1。$(\frac1{10},\frac18)$、$n=10$ で7（状態の確率で割らずに比べると4になる。反転の分布で比べると、どの条件でも見つからない） |
| 終了コード1 | `horizon` を探す範囲を、関数の引数にしておく（既定は96）。test で範囲を2にして全域の族の $n=1$ を計算し、`"not_found"`、`future_laws_separate_states` が `false`、終了コード1、出力が全部書かれることを確かめる。コマンドの引数は増やさない |
| 鏡映 | $(a,b)$ と $(\frac12-b,\frac12-a)$ で、列の数、`face`、`markov_k`、`BV`、`full_history` のrisk、`risk_by_length`、`horizon` が同じ。`lag` は、偶数のずれで同じ、奇数のずれで足して1 |
| 負の対照 | `invalid_prefixes` が、全域の族の $n=8$ で148、$(\frac15,\frac25)$ の $n=8$ で198。区分の数は、前者が `BC` 110、`BVC` 140、後者が `BC` 60、`BVC` 98。全列挙の関数に基準の一覧を引数で渡せるようにし、特徴に $x_n$ を混ぜた基準を test の中で作ると、`every_bucket_exactly_half` が偽になること |
| 不可能な入力 | 設計の10.2節の全部と、U1〜U4。終了コードが2で、標準出力が空 |
| 決定性 | 同じ入力で二回実行して、バイトが同じ |
| 進め方の照合（実装A） | 直線で切る進め方と、全ての帯で切る進め方。分かれた状態を伸ばさない進め方と、全部を伸ばす進め方。分点を飛ばす計算と、飛ばさない計算。どれも小さい条件で一致 |
| `select-holdout` | 層ごとの候補の数（6.1節の表）と件数（22）。区間が548個で相異なること。同じ種で二回実行してバイトが同じ。出力がそのまま `run` の入力の検査を通ること（計算はしない）。種の形が違えば終了コード2 |
| コマンド | 終了コード0、2。実装Aは `write-artifact` と `check-artifact` |

実装Aについての注意が二つある。Commanderの道具は、実装Aを `python3 -I` で呼ぶ。この形では、スクリプトのあるフォルダが読み込みの経路に入らないので、実装は一つのファイルに収める。test は、実装を場所で指定して読み込む。

### 8.2 定理の文書で、証明に注意が要る箇所

構成は設計の11節のとおり。命題ごとに、仮定、結論、証明、土台の定理、check の名前、境界を、同じ順で書く。

| 箇所 | 書き方 |
| --- | --- |
| M0 | 半開の向きを最初に固定する（表は $\mathrm{frac}\ge\frac12$、水位は $[0,1)$）。鏡映は、$\psi+j\beta$ が整数になる確率0の場合を除いて成り立つ、と書く |
| M1 の3 | $w$ が連続で上に凸であることから、$I$ が空か一つの開区間であること、確率が正であることと $I\ne\emptyset$ の同値を出す。全域の部分は二段に分ける。balanced な有限の語は、ある Sturm 列の部分語である（引用）。部分語は、切片をずらすと先頭になる。無理数の傾きでは等号の制約が高々一つなので、水位を少し上げると内点になる |
| M2 | 三つを分けて書く。(1) 区切りの間では、$n$ 個の弧が $n$ 種類の列を与える（弧をまたぐと、どれかの $F_j$ が変わる）。(2) 一つの列の領域は凸なので、現れる区切りの間は連続する。(3) $p/q$ をまたいで続く列は $q$ 種類（$q\le n-1$ なので $\min(n,q)=q$）。端の分数と、$\varphi_{a,b}(1)=0$ に触れる |
| M3 の2 | $\beta$ が無理数である場合（確率1）に限る。$\sup$ は達成されなくてよい。交わらないことの理由（$(B,\beta,\psi_{n-1})$ から $(x_0,\beta,\psi)$ が一意に戻る）を書く（2.2節の2）。帰結は「状態は列と一対一で、圧縮ではない」である |
| M4 | $w\le0$ の $\beta$ では $\mathrm{clip}$ が0になることを先に書く。折れ点の分母が $n$ になる項（$j=0$）を示す |
| M5 | 2 は、二枚ずつの独立と全反転の対称性の二つだけを使う。3 は面積の式をそのまま書く。4 の $\kappa_2$ は、$a+b=\frac12$ のもとでの式であると断る |
| M7 の3 | 四つの段（連鎖律、単調さ、種類の数、$\pi(1-\pi)\le\frac14h_2(\pi)$）に番号を付ける。check には無いこと、test の十分条件で確かめた範囲を書く |
| M7 の4 | $a<\frac14<b$ の場合に、$D(a,b)$ の増減（$a=\frac b3$ で向きが変わる）と、$b=\frac12$ での狭義を書く（2.2節の4） |
| M8 | 2 を先に示し、1 を2から出す。$M=k^2$ の間を埋める一行（表の数は一つずつしか変わらない）を落とさない。強い形（全ての $\Phi$ で収束）は注にとどめる |
| M12 | 収束は $n$ を固定したものである。定数は、設計の $2(n-1)$ のままでよい（$n-1$ に下がることを注に書いてよい） |
| 六項目の表 | 設計の4節と同じ内容。項目2は「部分的」、項目3は「条件つき」。冒頭に、定理の名前が統合形の合格を意味しないことを書く |
| 機械検証の節 | 設計と二つの提案の段階で計算した条件（設計の9.1節と、この文書の10節）を書く。holdoutとReviewerの結果は書かない |

## 9. リスクと、必要な追加の検証

### 9.1 リスクと対応

| リスク | 対応 |
| --- | --- |
| 二人のCoderが同じ照合点を読むので、照合点に誤りがあれば両方に入る | 照合点は、二人の提案者が互いを見ずに作る。Reviewerの一人に、三件のうち一件を、提案を見ずに導き直してもらう |
| check の対象でない命題（M3 の2、M7 の3、M8 の1、M12 の2と3）は、二つの実装の一致でも holdout でも確かめられない | Reviewerの独立の導き直しが受け持つ（設計の9.5節と同じ扱い）。M7 の3 は、test の十分条件でも見る |
| `unk-full` の候補の一部が、封印の前の計算に含まれる | 2.3節。Commanderが封印の前に決める |
| `horizon` が96までに見つからない | 見込みは低い（7.2節）。validationで起きたら原因を記録し、設計を直すかを封印の前に決める。holdoutで起きたら不合格として記録する |
| Nodeの整数の桁あふれ | 入力の分母に上限が無いので、方法Fの整数の評価も `BigInt` で書くか、`Number.isSafeInteger` で守る。封印の前の照合の五件目で、最も大きい条件を通す |
| Pythonの分数の計算に浮動小数点が紛れ込む | 8.1節の「数」の test。正規のJSONを書く関数で止める |
| 定理の文書が封印の対象で、封印の後に誤りが見つかる | Reviewerの評価は holdout の後に行う。直す場合は、古い結果を残したまま、新しい版として封印からやり直す |

### 9.2 FAIL したときに、何が棄却され、何が棄却されないか

| 偽になった check | 棄却されるもの（実装の誤りでない場合） | 棄却されないもの |
| --- | --- | --- |
| `one_convex_piece_per_history`、`bc_bijective` | M1 の1と4（一つの列に一つの凸な領域） | M5〜M8 の式 |
| `state_count_matches`、`invalid_count_matches_formula`、`valid_iff_balanced` | M2 の式、M1 の3 | 次の一回の確率の式 |
| `history_probability_matches`、`flip_formula_matches` | M1 の2、M4 の式（または分点の取り方） | 列の数の式 |
| `pair_law_closed_form`、`lag_independence_matches_theorem`、`full_family_…` の三つ | M5、M6 の3 | M1〜M4 |
| `face_risk_closed_form`、`markov_risk_matches_shorter_history` | M6 の1と2、M0 の2（定常性） | — |
| `full_history_risk_nonincreasing`、`full_history_risk_positive`、`strict_over_face_matches_theorem` | M7 の1、2、4 | M7 の3（check の対象でない） |
| `selection_second_moment_matches` | M8 の2 | M8 の1（極限は計算の対象でない） |
| `future_laws_separate_states` | 探す範囲（96）の見立て | M3 の2（解析の命題。有限の範囲で見つからないことは、反例ではない） |
| `point_limit_law_bound` | M12 の1 | — |
| `state_risk_equals_full_history`、`no_predictor_beats_full_history`、負の対照の三つ | 命題ではなく実装（P0 の帰結なので、偽なら情報の漏れか、集計の誤りである） | — |
| 二つの実装の不一致（check は全て真） | 出力の決め方の読み。どちらかが3節と違う | 命題 |

どの場合も、ナッツ予想の存在公理、証明済みの周期ネックレス形の二つの定理、偏差帯形の定理は、棄却の対象ではない。validation で偽になった場合は、原因を記録して実装か設計を直し、条件の入れ替えはしない。holdout で偽になった場合は、不合格として記録し、何も変えない。

### 9.3 必要な追加の検証

1. 二つの提案の照合点（三件のバイトと `results_sha256`）の突き合わせ。違った場合は、4.5節の項目から先に見る。
2. 2.3節の異議についての、Commanderの決定。
3. 5節の七件と、でたらめな種での `select-holdout` の、封印の前の照合。
4. Reviewerによる、M3 の2、M7 の3、M8 の1 の独立の導き直しと、照合点一件の再計算。
5. 対応表の原文の行（Lothaireの章の七つの行）の読み直し。この提案では行っていない。

## 10. 試作で計算した条件（証拠には数えない）

試作のコードと出力は、Projectの外の一時の場所（`unk-proposer-b`）にあり、Projectには、この文書のほかに何も書いていない。数は分数だけで、浮動小数点は時間の計測にだけ使った。**9.2節の validation の27件と、9.4節の候補は、一件も計算していない。**

| 種類 | 条件 |
| --- | --- |
| 登録した探索の17件（全部の出力） | 9.2節の exploration の行のとおり |
| 照合点（全部の出力） | `unk:a=0:b=1/2:n=3`、`unk:a=1/5:b=2/5:n=3`、`iid-unk:a=0:b=1/2:n=3`。前の二件は、状態の表を素朴な台形則でも求め直した |
| 候補にも登録にも無い条件（全部の出力） | 全域の族の $n=9,10,11$。$(\frac15,\frac25)$ の $n=1,2,4,5,6$。$(\frac18,\frac38)$ の $n=2,3,9,24,28$。$(\frac16,\frac13)$ の $n=2,5,9$。$(\frac16,\frac14)$、$(\frac13,\frac12)$ の $n=8$。$(\frac38,\frac25)$ の $n=10$。$(\frac1{41},\frac2{41})$ の $n=9,12$。$(\frac{20}{41},\frac12)$ と $(0,\frac1{82})$ の $n=2,12$。$(\frac{10}{41},\frac{21}{82})$ の $n=5,12$。$(0,\frac1{41})$、$(\frac9{41},\frac{10}{41})$、$(\frac{19}{41},\frac{20}{41})$ の $n=12$。$(\frac1{1000},\frac{499}{1000})$ の $n=24,28,30,32,34,40$。$(\frac1{50},\frac{12}{25})$ の $n=40$。$(\frac1{12},\frac3{20})$ と $(\frac18,\frac6{25})$ の $n=36$。$(\frac15,\frac{11}{40})$ の $n=28$。$(\frac3{20},\frac9{20})$ の $n=22$ |
| 負の対照（全部の出力） | 全域の族の $n=1,2,4,5,6,7,9,10,11$。$(\frac1{41},\frac2{41})$ の $n=7$。$(\frac18,\frac38)$ の $n=9,13,15$。$(\frac1{1000},\frac{499}{1000})$ の $n=13,15$ |
| 区間の掃引 | 分母12以下の全ての区間 $(\frac iD,\frac jD)$ から validation の三つを除いた69個。$n=1..10$ で valid な列の数と M2 の式（690件）。$n=1..7$ で全部の check（483件。全て真） |
| 列の法則だけ（NodeとPythonの照合） | 全域の族の $n=8$。$(\frac15,\frac25)$ と $(\frac1{10},\frac18)$ の $n=10$。$(\frac1{1000},\frac{499}{1000})$ の $n=16,24,40$。Nodeだけでは、同じ族の $n=32,34$ と、$(\frac1{50},\frac{12}{25})$ の $n=40$、$(\frac1{12},\frac3{20})$ と $(\frac18,\frac6{25})$ の $n=36$ も（方法Eと方法F2） |
| 式と部品だけ | 支えの切れ目の二通りの計算（探索の条件のうち $n\le9$ のものの、全ての二値列）。M4 の式の両辺（探索の六つの族、$n\le8$ の全ての二値列）。位数40までの Farey 列。分点を減らした場合の check（全域の族と $(\frac15,\frac25)$ の $n=3$、$(\frac15,\frac25)$ と $(\frac1{10},\frac18)$ の $n=10$）。`horizon` の三通りの読み（全域の族の $n=1,4,5,6$、$(\frac15,\frac25)$ の $n=3,4$、$(\frac1{10},\frac18)$ の $n=10$）。M7 の3 の十分条件（探索の15件、照合の候補、上の行の小さい条件を合わせた44件の、全ての $k$。359組）。M12 の差と上界の比（69個の区間、$n=2..8$） |
| ラベルを並べただけ | 9.4節の候補の19,491個と、でたらめな二つの種で選ばれる44個（計算していない） |

開示が二つある。

1. **全域に近い族.** $(\frac1{1000},\frac{499}{1000})$ は、設計が時間の計測に使った族で、ここでも同じ目的で使った。分母が $n$ 以下の分数を全て内側に含むので、到達可能な列の集合は全域の族と同じになり、列の数は M2 の式の値（全域の族の閉じた式）と一致する。確率とriskは、全域の族とは違う数である。ただし、負の対照の出力は valid な列の集合だけで決まるので、この族の $n=13$ と $n=15$ の出力（invalid が 7,744 と 32,076）は、validation の `iid-unk:a=0:b=1/2:n=13` と、候補の `iid-unk:a=0:b=1/2:n=15` が出すはずの数と同じになる（M1 の3と M2 が正しければ）。二つは validation と候補そのものではなく、`valid_iff_balanced` も適用されないが、数としては見たことになる。
2. **balanced の判定.** 負の対照の時間を測るために、長さ15の全ての二値列について、反転の列が balanced かどうかの判定（族の法則を使わない、組合せだけの計算）を一度実行し、balanced な列が692個であるという数が出力に出た。これは M2 の式の値（$N_{0,1/2}(15)$）と同じで、設計が「閉じた式だけ」として扱っている種類の量である。

どちらの場合も、全域の族そのものの特徴（$C_n$）、区分、check は、$n\ge12$ では計算していない。
