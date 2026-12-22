# 未知回転形ナッツ定理

状態: 解析の証明と、登録した条件での二つの実装の一致まで（二つの実装の一致は、8.3節の手順で Commander が照合する）  
意味対象表: [`referent-table-unknown-rotation-nuts-theorem-20261125.md`](../referent-table-unknown-rotation-nuts-theorem-20261125.md)（v2）、[`referent-table-band-nuts-theorem-20261125.md`](../referent-table-band-nuts-theorem-20261125.md)（第3版）  
契約: [Task Contract](../tasks/unknown-rotation-nuts-theorem-20261125/task-contract.md)、[Design Contract](../tasks/unknown-rotation-nuts-theorem-20261125/design-contract.md)、[採用案](../tasks/unknown-rotation-nuts-theorem-20261125/adopted-proposal.md)  
実装A: [`experiments/unknown_rotation_nuts_theorem.py`](../experiments/unknown_rotation_nuts_theorem.py)、[`tests/test_unknown_rotation_nuts_theorem.py`](../tests/test_unknown_rotation_nuts_theorem.py)  
実装B: `experiments/unknown_rotation_nuts_theorem.mjs`、`tests/unknown_rotation_nuts_theorem_node.test.mjs`  
登録した条件: [`registered-request.json`](../tasks/unknown-rotation-nuts-theorem-20261125/checks/registered-request.json)  
登録した条件の結果: [`results/unknown_rotation_nuts_theorem_exact.json`](../results/unknown_rotation_nuts_theorem_exact.json)  
未調整holdoutの事前登録と結果: `results/unknown_rotation_nuts_theorem_holdout_preregistration.json`、`results/unknown_rotation_nuts_theorem_holdout_result.json`  
既存研究との対応: [今回足した対応表](../tasks/unknown-rotation-nuts-theorem-20261125/literature/claims.md)、[偏差帯形の対応表](../tasks/band-nuts-theorem-20261125/literature/claims.md)  
前の定理: [偏差帯形ナッツ定理](band-nuts-theorem.md)（回転数を知っている観測者についての定理）、その[正誤表](band-nuts-theorem-errata.md)

この文書は、封印するファイルの一つである。封印の後に行う未調整holdoutと、Reviewerの評価の結果は、この文書には書かない。

**名前の読み方.** 「未知回転形ナッツ定理」という名前は、ナッツ予想の統合形の合格を意味しない。統合形（選択収束、公平構造による予測、最小の予測状態、基準を上回る未来情報が同時に成り立つ形）が証明済みである族は、周期ネックレスの族のままである。この定理が示すのは、回転数が未知の回転コイン族で、観測した列から作る特徴が、情報を落とした基準を上回ることである。この定理を引く別の文書は、ここに示した範囲より強いことを書かない。

## 1. 結論

最初に、この定理の境界を六つ書く。

1. この定理は、既存の定理（力学的な語の理論、balanced な語の数え上げ、入れ子の情報と proper score）の系である。
2. 固有性と新規性を主張しない。Necklaceならではの優位も主張しない。
3. 特徴を足した予測と、列の全体を使う予測との差は0である。改善は、現在の面や直近の数個のような、情報を落とした基準に対するものだけである。
4. 選び方の特徴 $V$ は冗長である。$V$ は選択収束を担うが、$(B,C)$ の後では予測に何も足さない。
5. 偶然は、傾き（回転数の2倍）と最初の位置だけにある。この二つを知れば未来は決まる。予測の改善は全て、過去が未知のパラメータを教えることによる。過去が未来を変える効果は無い。
6. 全域の族は、どの二枚も、どの三枚も、独立な公平コインと同じ分布を持つ。それでも、四枚以上を合わせて見れば、独立なコインと区別できる。独立なコインと区別できない族だ、とは書かない。

そのうえで、次を証明する。観測者は区間の端 $a$、$b$ と、傾きと最初の位置の選び方（一様）を知っていて、傾きと最初の位置そのものは知らない。予測は、この法則のもとでの条件付き確率である。

> **未知回転形ナッツ定理（回転数が未知の回転コイン族 $\mathcal M_{a,b}$）**
> 有理数 $0\le a<b\le\frac12$ とし、$\alpha\sim\mathrm{Unif}(a,b)$ と $\Phi\sim\mathrm{Unif}[0,1)$ を独立に選んで $x_t=\mathbf 1\{\mathrm{frac}(\Phi+t\alpha)\ge\frac12\}$ とする。$x_0,\dots,x_{n-1}$ を観測した直後に、次が成り立つ。
>
> 1. 観測した列と矛盾しない（傾き、水位）の組の全体 $\Pi$ は凸な多角形で、事後分布はその上の一様分布になる。列の確率は $\lvert\Pi\rvert/(4(b-a))$ である。現在の面 $B$ と切れ目の特徴 $C$（$\Pi$ を、傾きの範囲と支えの切れ目で書いたもの）の組は、到達可能な列と一対一に対応する（M1）。
> 2. 到達可能な列の数は $N_{a,b}(n)=2\bigl(n+\sum_{q=2}^{n-1}(n-q)\varphi_{a,b}(q)\bigr)$ で、$n\ge2$ なら $n^3$ 以下である。全域の族では、長さ $n-1$ の balanced な語の数の2倍になる。$(B,C)$ は全未来の分布に十分で、違う状態は、重なりの無い集合に乗る未来の分布を与える（M2、M3）。
> 3. 次に反転する確率は、$\Pi$ のうち直線 $\psi+n\beta=F_{n-1}+1$ より上の部分の面積の割合である。現在の面だけの基準のBrier riskは $(a+b)(1-a-b)$、直近 $k$ 個の基準のriskは $R_H(k)$、$(B,C)$ のriskは $R_H(n)$（列の全体を使う予測のrisk）である。$R_H(n)$ は $n$ について増えず、正で、$n\ge1$ なら $\frac{3\log_2(n+1)}{4(n+1)}$ 以下である。$R_H(n)$ が現在の面の基準より狭義に小さいのは、$n\ge3$ のとき、または、$n=2$ で全域の族でないとき、かつそのときに限る（M4、M6、M7）。
> 4. 全域の族（$a=0$、$b=\frac12$）では、どの二枚も、どの三枚も、独立な公平コインと同じ分布を持つ。現在の面の基準と直近2個の基準のriskは厳密に $\frac14$、直近3個の基準のriskは $\frac29$ である。続く四枚は独立でない（$x_0..x_3$ が `0101` になる確率は $\frac1{12}$）。二枚ずつ独立になる族は、全域の族だけである（M5、M6）。
> 5. 時刻だけで決まる等差数列の規則で選んだ部分列の表の頻度は、確率1で、全ての規則で同時に $\frac12$ に収束する（M8）。
> 6. $n$ を固定して区間 $(a,b)$ を一点 $\alpha_0$ に縮めると、長さ $n+1$ までの列の法則は、回転数 $\alpha_0$ を知っている族の法則に近づく（M12）。

独立な公平コインを負の対照にする。独立な公平コインでは、同じ特徴を足しても、次の一回の確率は $\frac12$ のままで、改善は0である（M10）。

仕組みは一つである。観測した列は、見えない傾きと水位の組を、一つの凸な多角形に絞る。次の一回の確率は、その多角形のうち、次に反転が起きる部分の面積の割合で決まる。現在の面、個数、連の長さ、直近 $k$ 個は、この多角形の一部しか持たない。

`harness/EVALUATION.md` の「統合形を証明済みとする合格条件」の六項目との対応は、4節に書く。項目2は部分的、項目3は条件つきであり、この文書は、統合形の全体についての判定を下さない。

## 2. 土台にした既存の定理

原文のファイルと行は、[今回足した対応表](../tasks/unknown-rotation-nuts-theorem-20261125/literature/claims.md)と[偏差帯形の対応表](../tasks/band-nuts-theorem-20261125/literature/claims.md)から引く。「今回」のファイルは `tasks/band-nuts-theorem-20261125/literature/sources/` の下、「前回」のファイルは `tasks/nuts-close-reverification-20261124/imozuru/sources/` の下にある。「再掲」は、定理を述べ直している別の文献で確かめたことを表し、原典で確かめたことにはならない。`lothaire-acw-ch2-sturmian-words.txt` は、取得のときに文字の一部が欠けている。

| 既存の定理 | 使う命題 | 対応表 | ファイル | 行 | 種類 |
| --- | --- | --- | --- | --- | --- |
| 入れ子の情報と proper score（log lossとBrier lossの情報価値） | P0 | — | `research/strong-nuts-information-theorem.md`（定理1、定理2。`harness/MEMORY.md` の M-009） | — | Projectの中の証明（有限の確率空間） |
| 力学的な語の定義 $s_{\alpha,\rho}(n)=\lfloor\alpha(n+1)+\rho\rfloor-\lfloor\alpha n+\rho\rfloor$（上側の語は切り上げで定義する） | M0、M1 の3 | 偏差帯形の表の D 節 | 今回 `lothaire-acw-ch2-sturmian-words.txt` | 311-318 | 再掲（教科書の章） |
| 傾きを決めると、$n$ 番目の文字が1であることは、回転の点が区間 $[1-\alpha,1)$ に入ることと同じ（式 2.1.10） | M4 | 今回の表 | 同上 | 482-496 | 再掲（教科書の章） |
| 傾きを決めると、語 $w$ が現れることは、回転の点が一つの区間 $I_w$ に入ることと同じ（式 2.1.11） | M1、M4 | 今回の表 | 同上 | 501-507 | 再掲（教科書の章） |
| 区間 $I_w$ が空でないことは、$w$ が部分語であることと同じで、最初の位置に依らない | M1 | 今回の表 | 同上 | 508-510 | 再掲（教科書の章） |
| Sturm列、balanced で周期的でない列、無理数の傾きの力学的な語の同値（Theorem 2.1.13） | M1 の3 | 偏差帯形の表の D 節 | 同上 | 516-519 | 再掲（証明つき） |
| 力学的な語は balanced である（Lemma 2.1.14） | M1 の3 | 今回の表 | 同上 | 523-525 | 再掲（証明つき） |
| 有限の語が Sturm 列の部分語であることと、balanced であることは同じ（Proposition 2.1.17） | M1 の3 | 今回の表 | 同上 | 606-607 | 再掲（証明つき） |
| 長さ $m$ の balanced な語の数は $1+\sum_{i=1}^{m}(m+1-i)\varphi(i)$（Theorem 2.2.36） | M2 | 今回の表 | 同上 | 1396-1401 | 再掲（証明つき） |
| この式には別の証明がいくつもある（章の注） | M2 | 今回の表 | 同上 | 2481-2483 | 再掲（章の注） |
| causal state は十分統計量であり、最小である（Shalizi–Crutchfield） | M3（背景） | 偏差帯形の表の E 節 | 前回 `arxiv-cond-mat9907176-computational-mechanics.txt` | 908-910、1048-1054 | 原典 |
| 無理数の傾きを持つ一次の列は、どの等差数列の上でも一様に分布する（Weylの一様分布定理） | M8 の注（命題には使わない） | 偏差帯形の表の C 節 | 今回 `tao-254b-notes1-equidistribution.md` | 50、96、102 | 再掲（講義録。証明は載っていない） |
| 偏差帯形ナッツ定理の R0、R2 の1から3、R5 の1 | M0、M1、M4、M12 | — | `research/band-nuts-theorem.md` | — | Projectの中の証明。封印する文書どうしの依存を作らないために、使う部分は、この文書の中で証明し直す |

既存の記述にあるのは、傾きを決めたときの、並びと水位の区間の対応である（式 2.1.10 と 2.1.11）。傾きも未知として、傾きと水位の組の領域の上で事後分布が一様になること、次の一回の確率、基準予測との比較は、今回足す部分である。この部分を述べた既存の記述があるかは、探していない。足した部分も、上の記述と、初等的な積分と、P0 から出る系であり、新規性は主張しない。

予測の根拠に使わない定理: 色ごとの個数が人数で割り切れるネックレスには公平な分割がある（Alon。偏差帯形の対応表の D 節、原典）。公平な分割の存在は、未来の候補を除かない。この文書が使うのは、生成の法則が全ての窓について保証する公平さだけである。

取得していない原典: De Luca と Mignosi（1994）、Mignosi（1991）、Berstel と Pocchiola（1993）、Koplowitz・Lindenbaum・Bruckstein（1990）。Morse–Hedlund（1940）と Coven–Hedlund（1973）。Weyl（1916）。定理の文は、上の再掲で確かめた。

## 3. 記号、命題と証明

### 3.1 記号

添字は全て0始まり。$\mathrm{frac}(y)=y-\lfloor y\rfloor$。情報 $G$ を使う予測を $\pi_G=P(x_n=1\mid G)$、Brier risk を $R(G)=E[\pi_G(1-\pi_G)]$、log risk を $R_{\log}(G)=E[h_2(\pi_G)]$（底2、bits。$h_2(\pi)=-\pi\log_2\pi-(1-\pi)\log_2(1-\pi)$）と書く。$R_H(n)$ は、長さ $n$ の列の全体を使う予測のBrier riskで、$R_H(0)=\frac14$ とする。$a$ と $b$ は区間の端だけに使い、選び方の規則の最初の位置は $c$ と書く。

**回転数が未知の回転コイン族 $\mathcal M_{a,b}$.** 有理数 $a$、$b$（$0\le a<b\le\frac12$）は既知。$\alpha\sim\mathrm{Unif}(a,b)$ と $\Phi\sim\mathrm{Unif}[0,1)$ は独立で、どちらも未知。$x_t=\mathbf 1\{\mathrm{frac}(\Phi+t\alpha)\ge\frac12\}$（$t=0,1,2,\dots$）。表の領域は、半開の半円 $[\frac12,1)$ である。全域の族は $a=0$、$b=\frac12$。回転数を知っている族 $\mathcal R_{\alpha}$ は、$\alpha$ が既知の定数である場合で、前の定理が扱った。

| 記号 | 定義 |
| --- | --- |
| $\beta$、$x_0$、$\psi$ | $\beta=2\alpha\in(2a,2b)\subseteq(0,1)$（傾き）。$x_0=\lfloor2\Phi\rfloor$、$\psi=\mathrm{frac}(2\Phi)\in[0,1)$（水位） |
| $f_t$、$F_j$ | $f_t=\mathbf 1\{x_t\ne x_{t-1}\}$（$t\ge1$。反転の列）。$F_0=0$、$F_j=f_1+\dots+f_j$ |
| 反転の偏差 $\delta_j(\beta)$ | $\delta_j(\beta)=j\beta-F_j$。傾き $\beta$ の一次式である |
| 水位 $\psi_j$ | $\psi_j=\mathrm{frac}(\psi+j\beta)$。M0 により $\psi_j=\psi+\delta_j(\beta)$ |
| 縁 $L(\beta)$、$U(\beta)$ | $L=\max_{0\le j\le n-1}(F_j-j\beta)$、$U=\min_{0\le j\le n-1}(F_j+1-j\beta)$ |
| $u(\beta)$、$v(\beta)$、$w(\beta)$ | $u=\delta_{n-1}-\min_j\delta_j$（底からの高さ）、$v=\max_j\delta_j-\delta_{n-1}$（天井からの深さ）、$w=1-u-v=U-L$。$w_+=\max(w,0)$ |
| 候補の領域 $\Pi$ | $\{(\beta,\psi):\ 2a<\beta<2b,\ L(\beta)\le\psi<U(\beta)\}$。面積は $\lvert\Pi\rvert=\int_{2a}^{2b}w_+(\beta)\,d\beta$ |
| 傾きの範囲 $I$ | $\{\beta\in(2a,2b):\ w(\beta)>0\}$。空か、一つの開区間 $(\beta_{lo},\beta_{hi})$（M1） |
| 支えの切れ目 | 底の支え $S^\downarrow$: $F_j-j\beta=L(\beta)$ が、$I$ の正の長さの部分で成り立つ $j$。天井の支え $S^\uparrow$: $F_j+1-j\beta=U(\beta)$ が、$I$ の正の長さの部分で成り立つ $j$ |
| 切れ目の特徴 $C_n$ | $I$ が空なら $\mathrm{invalid}$。そうでなければ $\mathrm{valid}\bigl(\beta_{lo},\beta_{hi},\{(j,F_j)\}_{j\in S^\downarrow},\{(j,F_j)\}_{j\in S^\uparrow}\bigr)$ |
| $B$、$V_n$ | $B=x_{n-1}$（現在の面）。$V_n=(c_{2,0},c_{2,1})$（偶数の時刻、奇数の時刻の表の数） |
| $\kappa_\ell$、$\rho_\ell$ | $\kappa_\ell=P(x_{t+\ell}\ne x_t)$、$\rho_\ell=1-2\kappa_\ell$、$\rho_0=1$ |
| $g(z)$ | $z$ から最も近い偶数までの距離（周期2の三角波。$[0,1]$ で $z$、$[1,2]$ で $2-z$） |
| $\varphi_{a,b}(q)$ | $\#\{p\in\mathbb Z:\ \gcd(p,q)=1,\ 2a<p/q<2b\}$。全域の族では、$q\ge2$ のとき Euler の関数 $\varphi(q)$ |
| $N_{a,b}(n)$ | 到達可能な（確率が正の）長さ $n$ の列の数 |
| Farey の分点 | 分母が $n$ 以下の分数のうち $[2a,2b]$ に入るものと、$2a$、$2b$ を、昇順に並べたもの |
| balanced な語 | 同じ長さのどの二つの窓でも、1の数の差が1以下である有限の語 |

$f_t,F_j,\delta_j,L,U,u,v,w,I,S^\downarrow,S^\uparrow,C_n,V_n$ は、族に入らない列も含めて、任意の二値列 $x_0..x_{n-1}$ に対して値が決まる。使うのは、列と、既知の $a$、$b$ だけである。前の定理の特徴（切り上げの数 $H$）は、傾きを知らない観測者には計算できないので、使わない。傾きの候補ごとの $u(\beta)$ と $v(\beta)$ を束ねたものが、現在の水位の座標で見た $\Pi$ である。偏差から作る $(u,v)$ と $C$ は、同じ制約の二つの書き方で、別々の手がかりとして数えない。

例（全域の族、列 `001`）。$F=(0,0,1)$、$L=\max(0,\,1-2\beta)$、$U=1-\beta$、$I=(0,1)$、底の支え $\{(0,0),(2,1)\}$、天井の支え $\{(1,0)\}$。面積は $\frac14$、列の確率は $\frac18$。

**基準予測.** どの基準も、その基準が使う情報のもとでの真の条件付き確率である。$\frac12$ の固定値を比べる相手にしない。

| 名前 | 使う情報 | 扱い |
| --- | --- | --- |
| `none` | 何も使わない | 目盛り。いつも $\frac14$ |
| `face` | 現在の面 $x_{n-1}$ | 主張する（M6 の1、M7 の4） |
| `count`、`count_face`、`run` | 表の数、表の数と現在の面、現在の面と末尾の連の長さ（末尾から同じ面が続く個数。$x_{n-1}$ を含めて数える） | 値を報告するだけ |
| `markov_k` | 直近 $k$ 個（$k=1,2,3,5,8$ のうち $n$ 以下のもの） | 主張する（M6 の2と3、M7 の5） |
| `BV` | $(B,V)$ | 値を報告するだけ |
| `full_history` | 列の全体 | 主張する（M9、M11。差は0） |
| 回転数を知っている観測者 | 列の全体と $\alpha$ | 不等式だけを主張する（M12 の3）。値は有理数にならないので、出力しない |

**命題の一覧.** 番号は、JSONの `checks` と test の名前で同じものを使う。

| 番号 | 内容 | 成り立つ範囲 | 対応 |
| --- | --- | --- | --- |
| P0 | 入れ子の情報とrisk | — | 道具 |
| M0 | 二倍の円への書き換え、定常性、対称性 | 全ての $(a,b)$ | 道具 |
| M1 | 候補の領域は凸な多角形で、事後分布はその上で一様 | 全ての $(a,b)$ | N2 |
| M2、M3 | 状態の数、十分性、最小性 | 全ての $(a,b)$（全域では balanced な語の数） | N3 |
| M4 | 次の一回の確率とrisk | 全ての $(a,b)$ | N4 |
| M5 | 二枚ずつ独立、三枚も独立、続く四枚は独立でない | 全域の族だけ（4 は全ての $(a,b)$） | 境界 |
| M6、M7 | 基準のrisk。$R_H(n)$ が増えず、正で、0へ向かうこと | 全ての $(a,b)$（$\frac14$ の値は全域の族） | N4 |
| M8、M9 | 選択収束、$V$ の冗長さ | 全ての $(a,b)$ | N1、N1とN4の境界 |
| M10、M11 | 負の対照、列の全体を超えないこと | 全ての $(a,b)$ | 境界 |
| M12 | 区間を一点に縮めたときの極限 | 全ての $(a,b)$（$n$ を固定） | 前の定理との関係 |

計算で確かめる方法が無い命題が四つある。M3 の2（全未来の分布が重ならないこと）、M8 の1（確率1の収束）、M12 の2と3（極限と、有理数にならない量の不等式）である。この四つは、解析の導出だけである。M7 の3 の不等式は、check には無く、test の十分条件で、探索の条件についてだけ確かめる。

### 3.2 共通の道具

#### P0 — 入れ子の情報と proper score（既知）

- **仮定.** $Y=x_n$ とする。$G$ と $G'$ は同じ確率空間の上の確率変数で、$G$ は $G'$ の関数である。予測は真の法則のもとでの条件付き確率 $\pi_G=P(Y=1\mid G)$、$\pi_{G'}=P(Y=1\mid G')$ である。
- **結論.** $R(G)-R(G')=E[(\pi_{G'}-\pi_G)^2]\ge0$、$R_{\log}(G)-R_{\log}(G')=I(Y;G'\mid G)\ge0$。二つの差は、$P(\pi_{G'}\ne\pi_G)>0$ のとき、かつそのときに限り正になる。$G'$ が観測した列と一対一に対応するなら $R(G')=R_H(n)$。
- **証明.** $E[(Y-\pi_G)^2\mid G]=\pi_G(1-\pi_G)$ なので $R(G)=E[\pi_G]-E[\pi_G^2]$。$G$ は $G'$ の関数だから、条件付き期待値の入れ子により $\pi_G=E[\pi_{G'}\mid G]$ で、$E[\pi_G]=E[\pi_{G'}]$、$E[\pi_{G'}\pi_G]=E[\pi_G^2]$。したがって $R(G)-R(G')=E[\pi_{G'}^2]-E[\pi_G^2]=E[(\pi_{G'}-\pi_G)^2]$。log risk は $R_{\log}(G)=H(Y\mid G)$ で、差は $H(Y\mid G)-H(Y\mid G')=I(Y;G'\mid G)=E\bigl[D_{\mathrm{KL}}(\mathrm{Bern}(\pi_{G'})\,\Vert\,\mathrm{Bern}(\pi_G))\bigr]$ である（$\pi_G=E[\pi_{G'}\mid G]$ なので、$\pi_G$ が0か1のときは $\pi_{G'}$ も同じ値で、右辺は有限である）。二乗も KL divergence も非負で、0になるのは $\pi_{G'}=\pi_G$ のときに限る。$G'$ が列と一対一なら $\pi_{G'}$ は列の全体を使う予測なので $R(G')=R_H(n)$。$\square$
- **土台の定理.** `research/strong-nuts-information-theorem.md` の定理1と定理2。そこでの命題は有限の確率空間についてのものである。上の証明は条件付き期待値の入れ子だけを使うので、$G'$ が連続な量を含む場合（M12 の3 で情報に $\alpha$ を足す場合）にも、そのまま成り立つ。
- **確かめる check.** この命題だけを確かめる check は無い。`no_predictor_beats_full_history`、`full_history_risk_nonincreasing`、`strict_over_face_matches_theorem` と、出力の `comparisons` の `strict` が、この命題を使う。
- **境界.** 「差が正」は、Brier riskの差の厳密な比較一回で判定する。log riskの狭義の改善は同じ判定から従うので、log riskの小数を証拠に使わない。$G$ が $G'$ の関数でない組（個数や連の長さと、$(B,C)$）は、$G'$ を列の全体に置いて比べる。個数と連の長さは $(B,C)$ の関数として定義したものではないが、列の関数である。

### 3.3 命題

#### M0 — 二倍の円への書き換え、定常性、対称性

- **仮定.** 族の定義（3.1節）。
- **結論.**
  1. $x_t=(x_0+F_t)\bmod2$、$F_t=\lfloor\psi+t\beta\rfloor$、$f_t=F_t-F_{t-1}=\lfloor\psi_{t-1}+\beta\rfloor\in\{0,1\}$。$\beta$、$\psi$、$x_0$ は互いに独立で、$\beta\sim\mathrm{Unif}(2a,2b)$、$\psi\sim\mathrm{Unif}[0,1)$、$x_0$ は公平な一枚である。
  2. 定常である。どの $s\ge0$ でも、$(\alpha,(x_{t+s})_{t\ge0})$ の法則は $(\alpha,(x_t)_{t\ge0})$ と同じである。現在の座標 $(\beta,\psi_j,x_j)$ は、どの $j$ でも $(\beta,\psi,x_0)$ と同じ法則を持ち（互いに独立で、$\psi_j$ は一様、$x_j$ は公平）、$x_{j+i}=x_j\oplus(\lfloor\psi_j+i\beta\rfloor\bmod2)$（$i\ge0$）。特に $x_{j+1}=x_j\oplus\mathbf 1\{\psi_j\ge1-\beta\}$。
  3. 対称性が二つある。全てのコインを反転した列は、同じ法則を持つ。奇数の時刻のコインだけを反転した列は、$\mathcal M_{1/2-b,\,1/2-a}$ の法則を持つ。
- **証明.**
  - 1: 実数 $y$ について $\lfloor2y\rfloor=2\lfloor y\rfloor+\lfloor2\,\mathrm{frac}(y)\rfloor$ で、$\lfloor2\,\mathrm{frac}(y)\rfloor$ は $\mathrm{frac}(y)\ge\frac12$ のとき1、そうでなければ0である。よって $x_t=\lfloor2\Phi+t\beta\rfloor\bmod2$。$2\Phi=x_0+\psi$ と分けると $\lfloor2\Phi+t\beta\rfloor=x_0+\lfloor\psi+t\beta\rfloor$。$\tilde F_t=\lfloor\psi+t\beta\rfloor$ とおくと、$\psi+(t-1)\beta=\tilde F_{t-1}+\psi_{t-1}$ から $\tilde F_t-\tilde F_{t-1}=\lfloor\psi_{t-1}+\beta\rfloor$ で、$0\le\psi_{t-1}+\beta<2$（$0<\beta<1$）なので値は0か1である。$x_t\ne x_{t-1}$ は、この差が1であることと同値だから、$f_t=\tilde F_t-\tilde F_{t-1}$、したがって $F_t=\tilde F_t$。$\Phi\in[0,\frac12)$ は $(x_0,\psi)=(0,2\Phi)$ に、$\Phi\in[\frac12,1)$ は $(1,2\Phi-1)$ に写るので、$x_0$ は公平、$\psi$ は一様で、二つは独立である。$\alpha$ は $\Phi$ と独立なので、$\beta=2\alpha$、$\psi$、$x_0$ は互いに独立で、$\beta$ は $(2a,2b)$ 上で一様である。最後に $\psi_j=\psi+j\beta-F_j=\psi+\delta_j(\beta)$。
  - 2: $\alpha$ を固定する。$\Phi_s=\mathrm{frac}(\Phi+s\alpha)$ は $[0,1)$ 上で一様で（円周の回転は一様分布を保つ）、$x_{t+s}=\mathbf 1\{\mathrm{frac}(\Phi_s+t\alpha)\ge\frac12\}$ である。したがって、$\alpha$ を固定したときの $(x_{t+s})_{t\ge0}$ の法則は、$(x_t)_{t\ge0}$ の法則と同じである。これがどの $\alpha$ でも成り立つので、$\alpha$ と合わせた法則も同じである。次に、$2\Phi_j=2\Phi+j\beta-2k$（$k$ は整数）$=x_0+F_j+\psi_j-2k$ で、$2\Phi_j\in[0,2)$、$\psi_j\in[0,1)$ だから、$\mathrm{frac}(2\Phi_j)=\psi_j$、$\lfloor2\Phi_j\rfloor=(x_0+F_j)\bmod2=x_j$。つまり $(x_j,\psi_j)$ は、$\Phi_j$ から、$(x_0,\psi)$ を $\Phi$ から作るのと同じ式で作られる。$\alpha$ を固定すると $\Phi_j$ は一様なので、1と同じ理由で $(\beta,\psi_j,x_j)$ は $(\beta,\psi,x_0)$ と同じ法則を持つ。$F_{j+i}-F_j=\lfloor\psi+(j+i)\beta\rfloor-F_j=\lfloor\psi_j+i\beta\rfloor$ から、後半の式が出る。$i=1$ では $\lfloor\psi_j+\beta\rfloor=\mathbf 1\{\psi_j\ge1-\beta\}$。
  - 3 の前半: $\Phi\mapsto\mathrm{frac}(\Phi+\frac12)$ は一様分布を保ち、全ての $t$ で $x_t$ を $1-x_t$ に変える（$\mathrm{frac}(\Phi+\frac12+t\alpha)\ge\frac12$ は $\mathrm{frac}(\Phi+t\alpha)<\frac12$ と同値）。$\alpha$ は変わらない。
  - 3 の後半: $y_t=x_t\oplus(t\bmod2)$ とおくと $y_t=(x_0+F_t+t)\bmod2$。$\beta'=1-\beta$、$\psi'=1-\psi$ とする。$\psi+t\beta$ が整数でないとき、$\lfloor\psi'+t\beta'\rfloor=\lfloor1+t-(\psi+t\beta)\rfloor=1+t-\lceil\psi+t\beta\rceil=t-F_t$。$\psi+t\beta$ が整数になる $(\beta,\psi)$ の集合は、$t$ ごとに有限本の線分で、面積0である。$t$ は可算個なので、確率1で、全ての $t$ について $F'_t:=\lfloor\psi'+t\beta'\rfloor=t-F_t$ が成り立つ。このとき $y_t=(x_0+2t-F'_t)\bmod2=(x_0+F'_t)\bmod2$。$\beta'$ は $(1-2b,\,1-2a)=(2(\frac12-b),\,2(\frac12-a))$ 上で一様、$\psi'$ は（確率0の一点を除いて）$[0,1)$ 上で一様で、$\beta'$、$\psi'$、$x_0$ は互いに独立である。1により、これは $\mathcal M_{1/2-b,\,1/2-a}$ の列の法則である。反転の列は $f'_t=1-f_t$ で、0と1が入れ替わる。$\square$
- **土台の定理.** 反転の列 $f_t$ は、傾き $\beta$、切片 $\psi$ の下側の力学的な語である（Lothaireの章の定義。311-318行、再掲）。1は、前の定理の R0 を証明し直したものである。
- **確かめる check.** `total_probability_is_one`、`one_convex_piece_per_history`、`complement_symmetry`。3 の後半（鏡映）は check に無く、test（群「鏡映」）で確かめる。
- **境界.** 傾きと水位を知れば、未来は決まる。偶然は $\alpha$ と $\Phi$（同じことだが $\beta$、$\psi$、$x_0$）だけにある。鏡映は、確率0の集合を除いて成り立つ。

#### M1 — 候補の領域は凸な多角形で、事後分布はその上で一様（N2 の主な道）

- **仮定.** M0。$n\ge1$。
- **結論.**
  1. 列 $x_0..x_{n-1}$ を観測することは、$x_0$ と、$(\beta,\psi)\in\Pi$ であることを知るのと同じである。$\Pi$ の閉包は、有限個の閉じた半平面の共通部分で、凸な多角形になる。頂点の座標は有理数である。
  2. $(\beta,\psi)$ の事後分布は $\Pi$ 上の一様分布である。列の確率は $\lvert\Pi\rvert/(4(b-a))$。$\beta$ の事後の密度は $w_+(\beta)$ に比例し、$\beta$ を決めると $\psi$ は $[L(\beta),U(\beta))$ 上で一様である。現在の座標では、$(\beta,\psi_{n-1})$ が $\{(\beta,y):\ 2a<\beta<2b,\ u(\beta)\le y<1-v(\beta)\}$ の上で一様である。
  3. $I$ は空か、一つの開区間である。任意の二値列について、族の法則のもとで出る（確率が正）ことと、$I\ne\emptyset$ は同値である。全域の族では、これは反転の列 $f_1..f_{n-1}$ が balanced であることと同値である。
  4. $(B,C)$ は、到達可能な列と一対一に対応する。$C$ は $\Pi$ を決める。
- **証明.**
  - 1: M0 の1により、列 $x_0..x_{n-1}$ と、組 $(x_0;F_1,\dots,F_{n-1})$ は互いに決まる（$x_t=(x_0+F_t)\bmod2$、$F_t-F_{t-1}\in\{0,1\}$）。$F_j=\lfloor\psi+j\beta\rfloor$ は $F_j\le\psi+j\beta<F_j+1$ と同値で（$j=0$ では $0\le\psi<1$）、$j=0..n-1$ の全部を合わせると $L(\beta)\le\psi<U(\beta)$ になる。$\beta$ の範囲 $(2a,2b)$ と合わせた集合が $\Pi$ である。不等号を全て等号つきにした集合は、$2n+2$ 個の閉じた半平面の共通部分で、凸な多角形であり、$\Pi$ との差は境界の上（面積0）にある。境界の直線の係数は整数か $2a$、$2b$ なので、頂点は有理数の座標を持つ。
  - 2: M0 の1により、$(\beta,\psi)$ の事前分布は長方形 $(2a,2b)\times[0,1)$ の上で一様（面積は $2(b-a)$）で、$x_0$ と独立である。1により、列の確率は $P(x_0)\cdot P((\beta,\psi)\in\Pi)=\frac12\cdot\frac{\lvert\Pi\rvert}{2(b-a)}$ で、事後分布は $\Pi$ 上の一様分布である。$\beta$ での切り口は $[L(\beta),U(\beta))$ で、長さは $w_+(\beta)$ だから、面積は $\int w_+$、$\beta$ の密度は $w_+$ に比例し、切り口の上で $\psi$ は一様である。これは、傾きを決めたときの前の定理の R2 の3（水位の事後分布は区間の上で一様で、列の確率は $\frac12w_+$）を、証明し直したものである。$\Pi$ の上では $\psi_{n-1}=\psi+\delta_{n-1}(\beta)$ で、写像 $(\beta,\psi)\mapsto(\beta,\psi+\delta_{n-1}(\beta))$ は面積を保つ（縦にずらすだけである）。$L+\delta_{n-1}=\delta_{n-1}-\min_j\delta_j=u$、$U+\delta_{n-1}=1-(\max_j\delta_j-\delta_{n-1})=1-v$ なので、像は $\{u(\beta)\le y<1-v(\beta)\}$ である。
  - 3: $U$ は一次式の最小で上に凸、$L$ は一次式の最大で下に凸だから、$w=U-L$ は連続で上に凸な折れ線である。上に凸な連続関数が正になる集合は、空か一つの開区間で、それと $(2a,2b)$ の共通部分 $I$ も同じである。$I\ne\emptyset$ なら $\lvert\Pi\rvert=\int w_+>0$ で、列の確率は正である。$I=\emptyset$ なら $(2a,2b)$ の上で $w\le0$ で、確率は0である。
    全域の族の部分。（出るなら balanced）$\beta\in I$ と、$L(\beta)\le\psi<U(\beta)$ を満たす $\psi$ をとると、$F_j=\lfloor\psi+j\beta\rfloor$（$0\le j\le n-1$）である。位置 $i+1$ から $i+\ell$ までの窓の反転の数は $F_{i+\ell}-F_i=\lfloor\psi_i+\ell\beta\rfloor$ で、$\lfloor\ell\beta\rfloor$ か $\lfloor\ell\beta\rfloor+1$ である。同じ長さの二つの窓の差は1以下なので、balanced である（これは Lemma 2.1.14 の内容でもある）。
    （balanced なら出る）二段に分ける。一段目は引用である。balanced な有限の語 $f_1..f_{n-1}$ は、ある Sturm 列 $s$ の部分語である（Proposition 2.1.17）。Sturm 列は、無理数の傾き $\theta\in(0,1)$ の力学的な語である（Theorem 2.1.13）。つまり、ある切片 $\rho$ と位置 $k_0\ge0$ があって、$z_j=\theta(k_0+j)+\rho$ とおくと、$j=1..n-1$ で、$f_j=\lfloor z_j\rfloor-\lfloor z_{j-1}\rfloor$（下側の語）か、$f_j=\lceil z_j\rceil-\lceil z_{j-1}\rceil$（上側の語）である。二段目で、これを、下側の語 $\lfloor\psi+j\beta\rfloor$ の先頭に移す。上側の語の場合は、まず下側の語に直す。$0<\varepsilon<1$ を、整数でない全ての $z_j$（$0\le j\le n-1$）について $\varepsilon<\mathrm{frac}(z_j)$ となるようにとる。$z_j$ が整数でなければ $\lfloor z_j-\varepsilon\rfloor=\lfloor z_j\rfloor=\lceil z_j\rceil-1$、整数なら $\lfloor z_j-\varepsilon\rfloor=z_j-1=\lceil z_j\rceil-1$ なので、切片を $\rho-\varepsilon$ に替えた下側の語が、同じ窓で同じ語を与える。下側の語の場合は、$\psi=\mathrm{frac}(z_0)\in[0,1)$ とおくと $\lfloor z_j\rfloor=\lfloor z_0\rfloor+\lfloor\psi+j\theta\rfloor$ だから、$F_j=\lfloor\psi+j\theta\rfloor$（$0\le j\le n-1$）である。$\beta=\theta$ とすると $F_j\le\psi+j\beta<F_j+1$ が全ての $j$ で成り立ち、$L(\beta)\le\psi<U(\beta)$、つまり $w(\beta)>0$。全域の族では $(2a,2b)=(0,1)$ なので $\beta\in I$ で、$I\ne\emptyset$。
  - 4: まず、$C$ が $\Pi$ を決めることを示す。$I$ の上で、直線 $F_j-j\beta$ が最大になる $\beta$ の集合を $J_j$ とする。$J_j$ は閉区間で、有限個の $J_j$ が $I$ を覆う。$I$ と正の長さで交わる $J_j$（$j\in S^\downarrow$）だけの和集合は、$I$ の中で閉じていて、$I$ から有限個の点を除いた集合を含むので、$I$ の全体に等しい。したがって、$I$ の上で $L(\beta)=\max_{j\in S^\downarrow}(F_j-j\beta)$。同じように $U(\beta)=\min_{j\in S^\uparrow}(F_j+1-j\beta)$。$\Pi$ は $\beta\in I$ の部分にしか点を持たないので、$\Pi=\{\beta\in(\beta_{lo},\beta_{hi}),\ L(\beta)\le\psi<U(\beta)\}$ は $C$ から決まる。次に、到達可能な二つの違う列が同じ $B$ を持つなら、反転の列が違う（反転の列と $B$ から、$x_0=(B-F_{n-1})\bmod2$ が決まるからである）。反転の列が違えば、どこかの $j$ で $F_j$ が違うので、二つの $\Pi$ は交わらない。どちらも正の面積を持つので、$\Pi$ は違い、$C$ も違う。よって $(B,C)$ は到達可能な列ごとに違う。$\square$
- **土台の定理.** 回転で作る語では、ある並びが現れることと、回転の点が一つの区間に入ることが同じである（Lothaireの章の式 2.1.10 と 2.1.11、482-510行、再掲）。傾きを決めたときの、並びと水位の区間の対応は、この記述にある。今回足したのは、傾きも未知としたときの領域と、一様な選び方のもとでの確率の読みである。3 の全域の部分は、Lemma 2.1.14（523-525行）、Proposition 2.1.17（606-607行）、Theorem 2.1.13（516-519行）による。どれも再掲である。
- **確かめる check.** `one_convex_piece_per_history`、`history_probability_matches`、`bc_bijective`。負の対照の `valid_iff_balanced`（全域の族で、$C_n$ が valid であることと、反転の列が balanced であることが、$2^n$ 個の列の全部で一致する）。
- **境界.** $C$ は、観測した列の別の書き方である。事後分布が一様であることは、入れた仮定（傾きと最初の位置の一様な選び方）の帰結である。$C$ は、法則が全ての窓について保証する公平さ（どの窓でも、反転の数が取り分の切り捨てか切り上げ。取り分の割合は未知）から導いた特徴であり、Necklace Splitting の定理から導いた特徴ではない。

#### M2 — 状態の数（N3）

- **仮定.** M0、M1。$n\ge1$。
- **結論.** 到達可能な長さ $n$ の列の数は
  $$N_{a,b}(n)=2\Bigl(n+\sum_{q=2}^{n-1}(n-q)\,\varphi_{a,b}(q)\Bigr).$$
  全域の族では $2\bigl(1+\sum_{i=1}^{n-1}(n-i)\varphi(i)\bigr)$ で、長さ $n-1$ の balanced な語の数の2倍である。$n\ge2$ なら $N_{a,b}(n)\le N_{0,1/2}(n)\le n^3$。
- **証明.** M1 により、到達可能な列の数は、$I\ne\emptyset$ となる反転の列（長さ $n-1$ の語）の数の2倍である（$x_0$ が二通り）。語 $\omega$ の $w$ を $w_\omega$ と書き、$w_\omega(\beta)>0$ のとき「$\omega$ は傾き $\beta$ で現れる」と言う。
  - (i) 傾き $\beta\in(0,1)$ を固定して、水位 $\psi$ を $[0,1)$ で動かす。$F_j(\psi)=\lfloor\psi+j\beta\rfloor$ は $\psi$ について広義に増え、$j\beta$ が整数でなければ $\psi=1-\mathrm{frac}(j\beta)$ で1だけ上がり、整数なら変わらない。したがって、$[0,1)$ は、相異なる点 $1-\mathrm{frac}(j\beta)$（$1\le j\le n-1$、$j\beta\notin\mathbb Z$）で半開の弧に分かれ、弧ごとに語が決まる。隣の弧へ移ると、どれかの $F_j$ が上がり、下がるものは無いので、弧ごとの語は全て違う。弧の数は、$\mathrm{frac}(j\beta)$（$0\le j\le n-1$）がとる相異なる値の数 $K(\beta)$ に等しく、これが、傾き $\beta$ で現れる語の数である。
  - (ii) $\mathrm{frac}(i\beta)=\mathrm{frac}(j\beta)$（$0\le i<j\le n-1$）は、$\beta$ が分母 $j-i\le n-1$ の分数であることと同値である。よって、$\beta$ が分母 $n-1$ 以下の分数でなければ $K(\beta)=n$。$\beta=p/q$（既約、$q\le n-1$）なら $K(\beta)=q$。
  - (iii) $(2a,2b)$ の内側にある、分母 $n-1$ 以下の分数を $r_1<\dots<r_m$（既約の分母を $q_1,\dots,q_m$）とし、$r_0=2a$、$r_{m+1}=2b$ として、区切りの間 $G_k=(r_k,r_{k+1})$（$0\le k\le m$）を考える。$w_\omega(\beta)>0$ は、全ての $i,j$ で $F_j+1-j\beta>F_i-i\beta$ が成り立つことと同値で、この不等式の両辺が等しくなる $\beta$ は、分母 $\lvert j-i\rvert\le n-1$ の分数だけである（$i=j$ では、いつも成り立つ）。したがって、一つの $G_k$ の上では、各不等式の真偽は変わらず、語 $\omega$ は、$G_k$ の全体で現れるか、$G_k$ のどこにも現れないかのどちらかである。(ii) により、どの $G_k$ でも、現れる語はちょうど $n$ 個である。
  - (iv) 語 $\omega$ が現れる傾きの集合 $I_\omega$ は開区間なので（M1 の3）、$\omega$ が現れる $G_k$ は、連続する番号の $G_k$ である。$I_\omega\ne\emptyset$ なら、$\omega$ は少なくとも一つの $G_k$ で現れる（$G_k$ の和集合は、$(2a,2b)$ から有限個の点を除いたものだからである）。
  - (v) 内側の分数 $r_k=p/q$ をはさむ二つの $G_{k-1}$、$G_k$ の両方で現れる語は、$w_\omega(r_k)>0$ となる語と同じである。両側で正なら、$w_\omega$ は上に凸なので $r_k$ でも正である。$r_k$ で正なら、$w_\omega$ は連続なので両側でも正である。そのような語は、(ii) により $K(r_k)=q_k$ 個である。
  - (vi) 数える。$G_k$ ごとの「現れる語の数」を足すと $(m+1)n$ で、番号 $k_1$ から $k_2$ までの $G_k$ で現れる語は、この和に $k_2-k_1+1$ 回、(v) の「はさんで続く語の数」の和 $\sum_kq_k$ に $k_2-k_1$ 回数えられる。よって、語の数は $(m+1)n-\sum_{k=1}^mq_k=n+\sum_{k=1}^m(n-q_k)=n+\sum_{q=1}^{n-1}(n-q)\varphi_{a,b}(q)$。$(2a,2b)\subseteq(0,1)$ は整数を含まないので $\varphi_{a,b}(1)=0$ で、和は $q=2$ から始まる。区間の端 $2a$、$2b$ が分母の小さい分数に重なっても、端は開区間に入らないので数えない。
  - 全域の族では、$q\ge2$ で $\varphi_{0,1/2}(q)=\varphi(q)$、$\varphi(1)=1$ なので、$n+\sum_{q=2}^{n-1}(n-q)\varphi(q)=1+\sum_{i=1}^{n-1}(n-i)\varphi(i)$。これは、Theorem 2.2.36 の式で $m=n-1$ としたもので、M1 の3（valid と balanced の同値）と合う。
  - 上界。$\varphi_{a,b}(q)\le\varphi_{0,1/2}(q)$ から $N_{a,b}(n)\le N_{0,1/2}(n)$。$\varphi(i)\le i$ と $\sum_{i=1}^{n-1}(n-i)i=\frac{(n-1)n(n+1)}6$ から $N_{0,1/2}(n)\le2+\frac{n^3-n}3$ で、$n\ge2$ ならこれは $n^3$ 以下である。$\square$
- **土台の定理.** balanced な語の数の式（Theorem 2.2.36、1396-1401行、再掲）。別の証明があることは、章の注（2481-2483行）にある。上の証明は、一般の $(a,b)$ について、引用に依らずに書いたものである。全域の族で式が balanced な語の数と一致することは、引用した定理と M1 の3 から出る。
- **確かめる check.** `state_count_matches`、`state_count_polynomial_bound`。負の対照の `invalid_count_matches_formula`（族に入らない列の数が $2^n-N_{a,b}(n)$）。
- **境界.** 回転数を知っている族では、状態の数は $2\min(n,q_\beta)$ だった。今回は $n^3$ の程度で増える。$n=1$ では $N_{a,b}(1)=2>1^3$ なので、上界は $n\ge2$ に限る。

#### M3 — 十分性と最小性（N3）

- **仮定.** M0、M1。
- **結論.**
  1. $(B,C)$ は全未来の分布に十分である。
  2. 到達可能な違う列は、全未来 $(x_n,x_{n+1},\dots)$ の違う条件付き分布を与える。二つの分布は、重なりの無い集合に乗っている。したがって、同じ予測の力を保ったまま、二つの列を一つの状態にまとめることはできない。
  3. 各 $n$ について、ある有限の $h$ で、続く $h$ 枚 $(x_n,\dots,x_{n+h-1})$ の条件付き分布が、全ての状態で互いに違う。
- **証明.**
  - 1: 列は $(B,C)$ の関数である（M1 の4）。列を条件とした未来の分布は、列の関数だから、$(B,C)$ の関数である。中身を書くと、未来は $x_{n-1+i}=(B+\lfloor\psi_{n-1}+i\beta\rfloor)\bmod2$（$i\ge1$。M0 の2）で、$(\beta,\psi_{n-1})$ の事後分布は $\{u(\beta)\le y<1-v(\beta)\}$ 上の一様分布である（M1 の2）。
  - 2: 未来の列から過去の列を復元する写像 $\mathcal R$ を作り、確率1で $\mathcal R(x_n,x_{n+1},\dots)=(x_0,\dots,x_{n-1})$ となることを示す。成り立つのは、傾き $\beta$ が無理数である集合の上である。$\beta$ は密度を持つので、この集合の確率は1である。
    - (a) 未来の列から、$x_n$ と、反転 $f_{n+1},f_{n+2},\dots$ が決まる。$D_i=f_{n+1}+\dots+f_{n+i}$ とおくと、M0 の2から $D_i=\lfloor\psi_n+i\beta\rfloor$。
    - (b) $i\beta-1<D_i<i\beta+1$ なので $\beta=\lim_{i\to\infty}D_i/i$。
    - (c) $D_i-i\beta=\psi_n-\mathrm{frac}(\psi_n+i\beta)\le\psi_n$。$\beta$ が無理数なら、点列 $\mathrm{frac}(\psi_n+i\beta)$（$i\ge1$）は $[0,1)$ で稠密である（下の補足）。よって $\inf_i\mathrm{frac}(\psi_n+i\beta)=0$ で、$\psi_n=\sup_{i\ge1}(D_i-i\beta)$。上限は達成されなくてよい。
    - (d) 一歩戻す。時刻 $t$ の反転は $\psi_t<\beta$ と同値である（$\psi_{t-1}\ge1-\beta$ なら $\psi_t=\psi_{t-1}+\beta-1<\beta$、そうでなければ $\psi_t=\psi_{t-1}+\beta\ge\beta$）。したがって $f_t=\mathbf 1\{\psi_t<\beta\}$、$\psi_{t-1}=\psi_t-\beta+f_t$、$x_{t-1}=x_t\oplus f_t$。これを $t=n,n-1,\dots,1$ の順に使うと、$(x_n,\beta,\psi_n)$ から $(x_{n-1},\dots,x_0)$ が一意に決まる。同じことだが、$(B,\beta,\psi_{n-1})$ から $(x_0,\beta,\psi)$ が一意に戻る。違う列に対応する $(B,\beta,\psi_{n-1})$ の集合が交わらないのは、このためである。
    - (e) (a) から (d) は、未来の列の可測な関数である。これを $\mathcal R$ とすると、$\beta$ が無理数のとき $\mathcal R(\text{未来})=\text{過去}$。到達可能な列 $h$ を条件とすると、未来は確率1で集合 $\mathcal R^{-1}(h)$ に入る。違う列 $h\ne h'$ では $\mathcal R^{-1}(h)$ と $\mathcal R^{-1}(h')$ は交わらないので、二つの条件付き分布は、重なりの無い集合に乗っている。
    - (f) 列の関数 $T$ が、到達可能な違う列 $h\ne h'$ を同じ値に写すとする。$T$ の値を条件とした未来の分布は、$h$ と $h'$ を条件とした分布の、正の重みの混合を含む。これは、$h$ を条件とした分布とも、$h'$ を条件とした分布とも違う。よって $T$ は全未来の分布に十分でない。
    - 補足（無理数の回転の軌道は稠密である）。$N\ge1$ とする。$N+1$ 個の点 $\mathrm{frac}(k\beta)$（$0\le k\le N$）のうち二つは、円周の上で距離が $\frac1N$ 以下である（鳩の巣の原理）。その差 $d\ge1$ について、$d\beta$ は、円周の上で長さ $\frac1N$ 以下の、0でない移動である（$\beta$ が無理数なので、0にならない）。点 $\psi_n+(1+jd)\beta$（$j=0,1,2,\dots$）は、この幅で円周を一方向に進み続けるので、円周のどの点にも $\frac1N$ 以内まで近づく。$N$ は任意なので、稠密である。
  - 3: 状態（到達可能な列）は有限個である。違う二つの状態は、2により、全未来の分布が違う。無限の二値列の上の二つの確率測度は、全ての有限個の座標の分布が一致すれば一致するので、ある有限の $h$ で、続く $h$ 枚の分布が違う。続く $h$ 枚の分布は、続く $h+1$ 枚の分布の周辺分布なので、$h$ で違えば、それより長い全ての長さで違う。有限個の組についての最大をとればよい。$\square$
- **土台の定理.** causal state が最小の十分統計量であること（Shalizi–Crutchfield、原典）は、背景として引く。2は直接に証明しているので、論理の依存は無い。無理数の回転の軌道の稠密性は、上の補足で初等的に示しており、一様分布定理の引用には依らない。
- **確かめる check.** `flip_formula_matches`、`bc_bijective`、`future_laws_separate_states`（$n\le12$ で、続く $h$ 枚のコインの条件付き分布を状態ごとに全列挙し、全ての状態の組で違う最小の $h\le96$ を `minimality.horizon` に出す）。2は、計算で確かめる方法が無く、解析の導出だけである。
- **境界.** 状態は到達可能な列と一対一で、圧縮ではない。まとめられる列は一つも無い。$h$ の一般の式は示さない。探す範囲（96）は見立てであり、証明ではない。状態を分ける未来の長さは、区間の幅だけでは決まらない（5節。幅が $\frac7{26}$ の $(\frac3{13},\frac12)$ で11、幅が $\frac1{40}$ の $(\frac1{10},\frac18)$ で7）。

#### M4 — 次の一回の確率とrisk（N4）

- **仮定.** M1。
- **結論.**
  1. 列のもとで、次に反転する確率は
     $$\frac{\lvert\Pi\cap\{\psi+n\beta\ge F_{n-1}+1\}\rvert}{\lvert\Pi\rvert}=\frac{\int_{2a}^{2b}\mathrm{clip}\bigl(\beta-v(\beta),\,0,\,w_+(\beta)\bigr)\,d\beta}{\int_{2a}^{2b}w_+(\beta)\,d\beta},\qquad\mathrm{clip}(z,0,c)=\min(\max(z,0),c).$$
     $\pi$ は、$B=0$ ならこの値、$B=1$ なら1からこの値を引いたものである。
  2. 反転の列ごとに、$\Pi$ のうち次が反転する部分と、しない部分の面積を $A^1$、$A^0$ とすると、$R_H(n)=\dfrac{1}{2(b-a)}\sum\dfrac{A^0A^1}{A^0+A^1}$（和は、到達可能な反転の列にわたる）。
  3. 確率とriskは全て有理数である。$w_+$ と上の被積分関数の折れ点は、分母が $n$ 以下の分数なので、Farey の分点の上の台形則が厳密な値を与える。
- **証明.**
  - 1: 次の反転は $f_n=\lfloor\psi_{n-1}+\beta\rfloor=1$、つまり $\psi_{n-1}\ge1-\beta$ である（M0 の2）。$\psi_{n-1}=\psi+(n-1)\beta-F_{n-1}$ なので、これは $\psi+n\beta\ge F_{n-1}+1$ と同値である。事後分布は $\Pi$ 上で一様（M1 の2）だから、確率は面積の比である。傾き $\beta$ での切り口で見る。$w(\beta)\le0$ なら切り口は空で、$\mathrm{clip}(\cdot,0,w_+)=0$ である。$w(\beta)>0$ なら、$\psi_{n-1}$ は $[u,1-v)$ にあり、そのうち反転する部分 $[\max(u,1-\beta),\,1-v)$ の長さは $\bigl(\min(1-v-u,\ \beta-v)\bigr)_+=\mathrm{clip}(\beta-v,0,w)$ である。これを $\beta$ について積分すると、分子になる。傾きを決めたときの反転の確率は、$v\ge\beta$ なら0、$u\ge1-\beta$ なら1、それ以外は $(\beta-v)/w$ で、前の定理の R5 の1と同じ式である。$x_n=B$ か $1-B$ かは、反転の有無で決まる。
  - 2: 反転の列を一つ決めると、$x_0=0,1$ の二つの列は、どちらも確率 $(A^0+A^1)/(4(b-a))$ で、$\pi(1-\pi)=A^0A^1/(A^0+A^1)^2$ である。二つを足すと $\frac{1}{2(b-a)}\cdot\frac{A^0A^1}{A^0+A^1}$。
  - 3: 頂点が有理数（M1 の1）なので、面積も、その比も有理数である。折れ点を調べる。$\min_j\delta_j$、$\max_j\delta_j$ が折れるのは、二本の直線が交わる $\beta=\frac{F_j-F_i}{j-i}$ で、分母は $n-1$ 以下。$w=0$ の解は $\beta=\frac{F_j-F_i\pm1}{j-i}$ で、分母は $n-1$ 以下。$\beta-v(\beta)=\min_j\bigl((n-j)\beta-(F_{n-1}-F_j)\bigr)$ が0になるのは $\beta=\frac{F_{n-1}-F_j}{n-j}$、$\beta-v=w$（つまり $u=1-\beta$）になるのは $\beta=\frac{1+F_{n-1}-F_j}{n-j}$ で、分母 $n-j$ は、$j=0$ のとき $n$ になる。したがって、分母が $n$ 以下の分数と $2a$、$2b$ で区切った各区間の上で、二つの被積分関数は一次式であり、台形則は厳密である。分点の分母を $n-1$ までにすると、厳密でなくなる場合がある（test で確かめる）。$\square$
- **土台の定理.** 傾きを決めたとき、次の文字が1であることと、回転の点が $[1-\beta,1)$ に入ることが同じである、という記述は既存である（Lothaireの章の式 2.1.10、482-496行、再掲）。前の定理の R2 の3と R5 の1は、上と M1 の中で証明し直した。
- **確かめる check.** `flip_formula_matches`、`history_probability_matches`（どの列でも、定義からの全列挙の値が、多角形を使わない台形則の値と一致する）。
- **境界.** 回転数を知っている族の式を、傾きの事後分布で混ぜたものである。

#### M5 — 全域の族: 二枚ずつ独立、三枚も独立、続く四枚は独立でない

- **仮定.** 1から3は $a=0$、$b=\frac12$。4は全ての $(a,b)$。
- **結論.**
  1. どの二枚 $x_s$、$x_t$（$s\ne t$）も、独立な公平コイン二枚と同じ分布を持つ。
  2. どの三枚も、独立な公平コイン三枚と同じ分布を持つ（続く三枚は、その特別な場合である）。
  3. 続く四枚は独立でない。$P(x_0..x_3=\texttt{0101})=\frac1{12}\ne\frac1{16}$、$E[(-1)^{x_0+x_1+x_2+x_3}]=\frac13\ne0$。一般に、$x_0..x_k$ が $0101\cdots$ になる確率は $\frac{1}{4k}$（$k\ge1$）。
  4. 全ての $(a,b)$ で、$\kappa_\ell=\dfrac{1}{2(b-a)\ell}\displaystyle\int_{2a\ell}^{2b\ell}g(z)\,dz$（$\ell\ge1$）で、$x_s$ と $x_s\oplus x_{s+\ell}$ は独立である。$\kappa_1=a+b$。$\kappa_1=\frac12$ は $a+b=\frac12$ と同値。$\kappa_1=\kappa_2=\frac12$ は $(a,b)=(0,\frac12)$ と同値。したがって、二枚ずつ独立な族は、全域の族だけである。
- **証明.**
  - 4 の式: M0 の2により $x_{s+\ell}\oplus x_s=\lfloor\psi_s+\ell\beta\rfloor\bmod2$ で、$\beta$、$\psi_s$、$x_s$ は互いに独立、$\psi_s$ は一様である。$z\ge0$ を $z=k+r$（$k=\lfloor z\rfloor$、$0\le r<1$）と書くと、$\lfloor\psi+z\rfloor$ は $\psi<1-r$ で $k$、$\psi\ge1-r$ で $k+1$ である。これが奇数である確率は、$k$ が偶数なら $r$、奇数なら $1-r$ で、どちらも $g(z)$ に等しい。よって $\kappa_\ell=E[g(\ell\beta)]=\frac{1}{2(b-a)}\int_{2a}^{2b}g(\ell\beta)\,d\beta$ で、変数を $z=\ell\beta$ に替えると式になる。$x_s$ は $(\beta,\psi_s)$ と独立なので、$x_s\oplus x_{s+\ell}$ とも独立である。
  - 1: 全域の族では $\frac1\ell\int_0^\ell g=\frac12$ である（$g$ は周期2で、一周期の積分は1。$\ell$ が奇数なら、残りの $\int_0^1z\,dz=\frac12$ を足す）。よって全ての $\ell\ge1$ で $\kappa_\ell=\frac12$ で、$x_s$ と $x_s\oplus x_{s+\ell}$ は独立な公平な二枚、したがって $(x_s,x_{s+\ell})$ も独立な公平な二枚である。
  - 2: 相異なる三つの時刻 $s,t,r$ をとり、$\sigma_t=(-1)^{x_t}$ とおく。三枚の並び $(c_s,c_t,c_r)$ の確率は、$\frac18\sum_{T\subseteq\{s,t,r\}}\bigl(\prod_{\tau\in T}(-1)^{c_\tau}\bigr)E\bigl[\prod_{\tau\in T}\sigma_\tau\bigr]$ と書ける。$T$ が一点なら期待値は0（公平）、二点なら $\rho_\ell=0$（1）。三点の場合、全てのコインを反転しても法則が変わらない（M0 の3）ので、$E[\sigma_s\sigma_t\sigma_r]=E[(-\sigma_s)(-\sigma_t)(-\sigma_r)]=-E[\sigma_s\sigma_t\sigma_r]$ で、0である。残るのは $T=\emptyset$ の項だけで、どの並びの確率も $\frac18$ になる。
  - 3: $x_0..x_k$ が $0101\cdots$ であることは、$x_0=0$ かつ $F_k=k$（全ての切れ目で反転）と同じである。$F_k=\lfloor\psi+k\beta\rfloor=k$ は $\psi\ge k(1-\beta)$ と同値で、その面積は $\int_{(k-1)/k}^1(1-k+k\beta)\,d\beta=\frac1{2k}$（全域の族では、$(\beta,\psi)$ は一辺1の正方形の上で一様なので、面積がそのまま確率である）。$x_0$ の分 $\frac12$ を掛けて $\frac1{4k}$。$k=3$ で $\frac1{12}$。次に、$x_0+x_1\equiv f_1$、$x_2+x_3\equiv f_3$（$\mathrm{mod}\ 2$）なので $E[(-1)^{x_0+x_1+x_2+x_3}]=1-2P(f_1\ne f_3)$。反転の並び $f_1f_2f_3=101$ は $F=(0,1,1,2)$ で、領域は $\max(1-\beta,\,2-3\beta)\le\psi<\min(1,\,2-2\beta)$。切り口の長さは、$\frac13<\beta\le\frac12$ で $3\beta-1$、$\beta\ge\frac12$ で $1-\beta$ なので、面積は $\int_{1/3}^{1/2}(3\beta-1)\,d\beta+\int_{1/2}^1(1-\beta)\,d\beta=\frac1{24}+\frac18=\frac16$。$f_1f_2f_3=111$ の面積は $\frac16$（上の式で $k=3$）。よって $P(f_1=f_3=1)=\frac13$ で、$P(f_1\ne f_3)=P(f_1=1)+P(f_3=1)-2P(f_1=f_3=1)=\frac12+\frac12-\frac23=\frac13$、期待値は $\frac13$ である。独立な公平コインなら、$\frac1{16}$ と $0$ である。
  - 4 の残り: $[2a,2b]\subseteq[0,1]$ では $g(z)=z$ なので $\kappa_1=\frac{(2b)^2-(2a)^2}{4(b-a)}=a+b$。$a+b=\frac12$ とする。このとき $0\le4a<1<4b=2-4a\le2$ で、$g(2-z)=g(z)$ から $\int_{4a}^{2-4a}g=1-2\int_0^{4a}z\,dz=1-16a^2$、$4(b-a)=2(1-4a)$ なので $\kappa_2=\frac{1-16a^2}{2(1-4a)}=\frac{1+4a}2$。これが $\frac12$ になるのは $a=0$ のときだけである。二枚ずつ独立なら $\kappa_1=\kappa_2=\frac12$ が要るので、$(a,b)=(0,\frac12)$。逆は1である。$\square$
- **土台の定理.** 無し（初等的な積分と、M0）。
- **確かめる check.** `pair_law_closed_form`、`lag_independence_matches_theorem`、`full_family_pairs_and_triples_uniform`（位置 $0..\min(n,12)$ の全ての二枚と三枚）、`full_family_four_not_independent`。
- **境界.** 四枚以上を合わせて見れば、独立なコインと区別できる。独立なコインと区別できない族だ、とは書かない。区間を狭めた族では、1と2は成り立たない。$a+b=\frac12$ で全域でない区間（登録した条件では $(\frac15,\frac3{10})$、$(\frac3{14},\frac27)$、$(\frac19,\frac7{18})$）では、隣り合う二枚は独立だが、一つ飛ばしの二枚は独立でない。

#### M6 — 基準のrisk: 現在の面と、直近 $k$ 個

- **仮定.** M0。3は全域の族。
- **結論.**
  1. $R(\mathrm{face})=(a+b)(1-a-b)$。$\frac14$ になるのは、$a+b=\frac12$ のとき、かつそのときに限る。
  2. $k\le n$ なら $R(\mathrm{markov}_k)=R_H(k)$。
  3. 全域の族では $R(\mathrm{face})=R(\mathrm{markov}_2)=\frac14$（現在の面も、直近2個も、次の一回について何の情報も持たない）。$R(\mathrm{markov}_3)=\frac29$。
- **証明.**
  - 1: $B=x_{n-1}$ は $(\beta,\psi_{n-1})$ と独立で、次の反転は $\psi_{n-1}\ge1-\beta$ である（M0 の2）。$B$ だけを知ったときの反転の確率は $P(\psi_{n-1}\ge1-\beta)=E[\beta]=a+b$ なので、$\pi_{\mathrm{face}}$ は $a+b$ か $1-(a+b)$ で、$R(\mathrm{face})=(a+b)(1-a-b)$。$t(1-t)=\frac14$ は $t=\frac12$ のときだけである。
  - 2: 定常性（M0 の2）により、$(x_{n-k},\dots,x_n)$ の法則は $(x_0,\dots,x_k)$ の法則と同じである。直近 $k$ 個から $x_n$ を予測するriskは、$(x_0..x_{k-1})$ から $x_k$ を予測するrisk $R_H(k)$ に等しい。
  - 3: $R(\mathrm{face})=\frac14$ は1。$(x_0,x_1,x_2)$ は一様（M5 の2）なので、$P(x_2=1\mid x_0,x_1)=\frac12$ で $R_H(2)=\frac14$。$R_H(3)$ を求める。反転の列 $(f_t)$ も定常である。M5 の3 の証明から、$P(f_1f_2f_3=111)=\frac16$、$P(101)=\frac16$、$P(f_1=f_2=1)=\frac1{2\cdot2}=\frac14$。定常性から $P(f_2=f_3=1)=\frac14$ なので $P(011)=P(110)=\frac14-\frac16=\frac1{12}$。全域の族は鏡映で自分自身に写る（M0 の3）ので、反転の列の0と1を入れ替えても法則は変わらず、$P(000)=\frac16$、$P(010)=\frac16$、$P(100)=P(001)=\frac1{12}$。したがって、$f_1f_2$ が $00,01,10,11$ のとき、次に反転する確率は順に $\frac13,\frac13,\frac23,\frac23$ で、どの場合も $\pi(1-\pi)=\frac29$。よって $R_H(3)=\frac29$。$\square$
- **土台の定理.** 無し（M0 と M5）。
- **確かめる check.** `face_risk_closed_form`、`markov_risk_matches_shorter_history`、`full_family_baseline_values`。
- **境界.** 個数、個数と現在の面、連の長さ、$(B,V)$ の基準は、条件ごとの厳密な値として報告するだけで、一般の命題にしない。

#### M7 — $R_H(n)$ は増えず、正で、0へ向かう（N4）

- **仮定.** P0、M0、M2。
- **結論.**
  1. $R_H(n+1)\le R_H(n)$（$n\ge0$）。
  2. $R_H(n)>0$。
  3. $n\ge1$ なら $R_H(n)\le\dfrac{\log_2N_{a,b}(n+1)}{4(n+1)}\le\dfrac{3\log_2(n+1)}{4(n+1)}$。したがって $R_H(n)\to0$。
  4. $R_H(n)<R(\mathrm{face})$ となるのは、$n\ge3$ のとき、または、$n=2$ で全域の族でないとき、かつそのときに限る。
  5. 各 $k$ について、十分大きい $n$ で $R_H(n)<R(\mathrm{markov}_k)$。
- **証明.**
  - 1: 定常性により、$R_H(n)$ は、$(x_1..x_n)$ から $x_{n+1}$ を予測するriskに等しい。$(x_1..x_n)$ は $(x_0..x_n)$ の関数なので、P0 から $R_H(n+1)\le R_H(n)$。$n=0$ では、何も使わない予測のrisk $\frac14$ と比べればよい。同じ議論で、log riskも増えない。
  - 2: M2 の式から $N_{a,b}(n+1)-N_{a,b}(n)=2\bigl(1+\sum_{q=2}^{n}\varphi_{a,b}(q)\bigr)\ge2$。到達可能な長さ $n+1$ の列は、到達可能な長さ $n$ の列を一枚伸ばしたものなので、続きが二通りとも到達可能な列 $h$ がある。$h$ では $0<\pi<1$ で、$R_H(n)\ge P(h)\pi(1-\pi)>0$。
  - 3: 四つの段による。対数の底は2である。
    - (i) 連鎖律。$H(x_0..x_n)=\sum_{k=0}^nH(x_k\mid x_0..x_{k-1})=\sum_{k=0}^nR_{\log,H}(k)$。
    - (ii) 単調さ。1の log risk版から、$k\le n$ で $R_{\log,H}(k)\ge R_{\log,H}(n)$。よって $(n+1)R_{\log,H}(n)\le H(x_0..x_n)$。
    - (iii) 種類の数。エントロピーは、確率が正の列の数の対数以下なので $H(x_0..x_n)\le\log_2N_{a,b}(n+1)$。$n+1\ge2$ なので、M2 から $N_{a,b}(n+1)\le(n+1)^3$。
    - (iv) $0\le\pi\le1$ で $\pi(1-\pi)\le\frac14h_2(\pi)$。したがって $R_H(n)\le\frac14R_{\log,H}(n)$。これを示す。$\phi(\pi)=h_2(\pi)-4\pi(1-\pi)$ は $\pi=\frac12$ について対称で、$\phi(0)=\phi(\frac12)=\phi(1)=0$、$\phi''(\pi)=8-\frac{1}{\pi(1-\pi)\ln2}$ である。$\pi(1-\pi)=\frac{1}{8\ln2}$（$<\frac14$）の小さいほうの解を $\pi_1$ とすると、$\phi$ は $[\pi_1,1-\pi_1]$ で下に凸、その外側の二つの区間で上に凸である。下に凸で対称な部分では、最小は中央の $\phi(\frac12)=0$ である。上に凸な部分 $[0,\pi_1]$ では、$\phi$ は両端の値（$0$ と $\phi(\pi_1)\ge0$）を結ぶ線分より上にある。よって $\phi\ge0$。
    - (i) から (iv) を合わせて $R_H(n)\le\frac{1}{4}R_{\log,H}(n)\le\frac{H(x_0..x_n)}{4(n+1)}\le\frac{\log_2N_{a,b}(n+1)}{4(n+1)}\le\frac{3\log_2(n+1)}{4(n+1)}$。全域の族の $n=1,2$ では、最初の三つの不等号が等号になる（$R_H(1)=R_H(2)=\frac14$、$N_{0,1/2}(2)=4$、$N_{0,1/2}(3)=8$）。不等号を狭義にはできない。
  - 4: $R(\mathrm{face})$ は $n$ に依らず $(a+b)(1-a-b)=R_H(1)$ である（M6）。
    - $n=1$ では、列の全体が現在の面そのものなので、等しい。
    - $n=2$。P0 により、$R_H(2)<R(\mathrm{face})$ は、$P(x_2=1\mid x_0,x_1)$ が正の確率で $P(x_2=1\mid x_1)$ と違うことと同値である。$x_0=x_1\oplus f_1$、$x_2=x_1\oplus f_2$ で、$x_1$ は $(f_1,f_2)$ と独立である（$(f_1,f_2)$ は $(\beta,\psi)$ の関数で、$x_1=x_0\oplus f_1$ は、$(\beta,\psi)$ を決めても公平な一枚だからである）。したがって、この条件は、$f_1$ と $f_2$ が独立でないことと同値である。二値の変数なので、独立であることは $P(f_1=f_2=1)=P(f_1=1)P(f_2=1)=(a+b)^2$ と同値である。$P(f_1=f_2=1)=P(\psi\ge2(1-\beta))=E[(2\beta-1)_+]$ を、三つの場合に分けて比べる。
      - $b\le\frac14$。$\beta<\frac12$ なので $E[(2\beta-1)_+]=0<(a+b)^2$。独立でない。
      - $a\ge\frac14$。$\beta>\frac12$ なので $E[2\beta-1]=2(a+b)-1$。これが $(a+b)^2$ に等しいのは $a+b=1$ のときだけで、$a+b<1$ だから、独立でない。
      - $a<\frac14<b$。$E[(2\beta-1)_+]=\frac{1}{2(b-a)}\int_{1/2}^{2b}(2\beta-1)\,d\beta=\frac{(4b-1)^2}{8(b-a)}$。$D(a,b)=8(b-a)(a+b)^2-(4b-1)^2$ とおくと、独立であることは $D=0$ と同値である。$b$ を固定すると、$\frac{\partial D}{\partial a}=8(a+b)(b-3a)$、$\frac{\partial^2D}{\partial a^2}=-16(b+3a)<0$ なので、$D$ は $a$ について狭義に上に凸で（$a=\frac b3$ まで増え、その先で減る）、$[0,\frac14]$ の内側では、両端の値の小さいほうより真に大きい。両端の値は $D(0,b)=(2b-1)(4b^2-6b+1)$ と $D(\frac14,b)=2(4b-1)(b-\frac34)^2$ である。$\frac14<b\le\frac12$ では、$2b-1\le0$、$4b^2-6b+1<0$（二つの根 $\frac{3\pm\sqrt5}4$ の間にある）なので $D(0,b)\ge0$ で、0になるのは $b=\frac12$ のときだけである。$D(\frac14,b)>0$。よって、$0<a<\frac14$ なら $D>0$、$a=0$ なら $D\ge0$ で、等号は $b=\frac12$ のときだけである。$b=\frac12$ の辺の上でも、$a>0$ なら狭義に正である。
      - 以上から、$f_1$ と $f_2$ が独立になるのは全域の族だけで、$n=2$ では、全域の族でないとき、かつそのときに限り $R_H(2)<R(\mathrm{face})$。
    - $n\ge3$。全域の族でなければ、1から $R_H(n)\le R_H(2)<R(\mathrm{face})$。全域の族では $R_H(n)\le R_H(3)=\frac29<\frac14$（M6 の3）。
  - 5: 2から $R(\mathrm{markov}_k)=R_H(k)>0$、3から $R_H(n)\to0$。$\square$
- **土台の定理.** 無し（P0 と M2 だけを使う）。3は、部分語の種類が多項式でしか増えない列はエントロピー率が0である、という既知の事実の、有限の形である。
- **確かめる check.** `full_history_risk_nonincreasing`、`full_history_risk_positive`、`state_count_polynomial_bound`、`strict_over_face_matches_theorem`。3 の不等式そのものは対数を含むので、check には無い。test では、対数を使わない十分条件 $4(k+1)R_H(k)\le\lfloor\log_2N_{a,b}(k+1)\rfloor$ を、登録した探索の条件（15件）の全ての $k\le n$ について確かめる（成り立てば、3 の一つ目の不等式が出る。成り立たなくても、不等式が偽とは限らない）。validation の条件については、test では確かめていない。実装Aの作成の後に、artifact の値を使った作業用の計算で、登録した38件の全ての $k$（520組）でこの十分条件が成り立つことを見たが、これは成果物の検査に入っておらず、証拠には数えない。
- **境界.** 減る速さは証明しない。証明するのは、上の上界だけである。狭義に減るとは限らない（全域の族で $R_H(1)=R_H(2)$。$(\frac1{10},\frac18)$ では $R_H(5)$ から $R_H(10)$ までが同じ値 $\frac1{18}$ である。5節）。

#### M8 — 選択収束（N1）

- **仮定.** 規則は等差数列 $A_{s,c}=\{t\ge0:\ t\equiv c\ (\mathrm{mod}\ s)\}$（$s\ge1$、$0\le c<s$）。採否は時刻だけで決まり、過去の結果も未来の結果も見ない。選んだ部分列を $z_i=x_{c+is}$、最初の $M$ 個の表の数を $S_M$、頻度を $\hat p_M=S_M/M$ とする。
- **結論.**
  1. 確率1で、全ての $(s,c)$ で同時に、$\hat p_M\to\frac12$。
  2. $E[S_M]=\frac M2$、$E[(S_M-\frac M2)^2]=\frac14\sum_{i,j=0}^{M-1}\rho_{s\lvert i-j\rvert}$。全域の族では $\frac M4$ で、独立な公平コインと同じ値になる。一般には $\lvert\rho_\ell\rvert\le\frac{1}{4(b-a)\ell}$（$\ell\ge1$）で、$E[(\hat p_M-\frac12)^2]\le\frac{1}{4M}\bigl(1+\frac{H_{M-1}}{2s(b-a)}\bigr)$（$H_m=\sum_{d=1}^m\frac1d$）。
- **証明.** 2を先に示す。
  - 2: どのコインも公平なので $E[S_M]=\frac M2$。$z_i-\frac12=-\frac12(-1)^{z_i}$ なので、共分散は $\frac14E[(-1)^{z_i+z_j}]=\frac14\rho_{s\lvert i-j\rvert}$（M5 の4）で、二乗の期待値は、その和である。全域の族では $\ell\ge1$ で $\rho_\ell=0$ なので $\frac M4$。上界を示す。M5 の4から $\rho_\ell=\frac{1}{2(b-a)\ell}\int_{2a\ell}^{2b\ell}(1-2g(z))\,dz$。$1-2g$ の原始関数 $T(z)=\int_0^z(1-2g)$ は、$[0,1]$ で $z-z^2$、$[1,2]$ で $(z-1)(z-2)$ で、周期2を持ち、値は $[-\frac14,\frac14]$ に収まる。よって、どの区間の上の積分も絶対値が $\frac12$ 以下で、$\lvert\rho_\ell\rvert\le\frac{1}{4(b-a)\ell}$。これを使うと、$E[(\hat p_M-\frac12)^2]=\frac{1}{4M^2}\bigl(M+2\sum_{d=1}^{M-1}(M-d)\rho_{sd}\bigr)\le\frac{1}{4M^2}\bigl(M+\frac{M}{2s(b-a)}\sum_{d=1}^{M-1}\frac1d\bigr)$。
  - 1: 規則 $(s,c)$ を一つ決める。2と $H_{M-1}\le1+\ln M$ から、定数 $K$ があって $E[(\hat p_M-\frac12)^2]\le K\frac{1+\ln M}{M}$。$M=k^2$ に沿って、Chebyshev の不等式から $P(\lvert\hat p_{k^2}-\frac12\rvert>\varepsilon)\le\frac{K(1+2\ln k)}{\varepsilon^2k^2}$。右辺は $k$ について足して有限なので、Borel–Cantelli の補題により、確率1で、有限個の $k$ を除いて $\lvert\hat p_{k^2}-\frac12\rvert\le\varepsilon$。$\varepsilon=\frac1m$（$m=1,2,\dots$）について合わせると、確率1で $\hat p_{k^2}\to\frac12$。間の $M$（$k^2\le M<(k+1)^2$）は、表の数が一つずつしか変わらないことで埋める。$0\le S_M-S_{k^2}\le M-k^2\le2k$ なので、$\lvert\hat p_M-\hat p_{k^2}\rvert\le\frac{S_M-S_{k^2}}{M}+S_{k^2}\bigl(\frac1{k^2}-\frac1M\bigr)\le\frac{2k}{k^2}+\frac{2k}{k^2}=\frac4k\to0$。規則 $(s,c)$ は可算個なので、確率1で、全ての規則で同時に成り立つ。$\square$
- **土台の定理.** 無し（初等的で、引用に依らない）。注: より強い形（$\alpha$ が無理数なら、全ての $\Phi$ で収束する）は、Weylの一様分布定理から出る。ただし、引用元は講義録の演習の文で、証明が載っていない（[正誤表](band-nuts-theorem-errata.md)）。この強い形は、命題に入れない。
- **確かめる check.** `selection_second_moment_matches`（法 $s\le4$ の全ての規則で、定義からの全列挙の平均が $\frac M2$、二次のモーメントが上の式の値。全域の族では $\frac M4$）、`pair_law_closed_form`（$\rho_\ell$ の上界を含む）。1 の極限は、有限の計算では確かめることができず、解析の導出だけである。
- **境界.** 規則は、時刻だけで決まる等差数列に限る。確率1で成り立つ形であり、確率0の例外（$\alpha$ が有理数の場合など）は除かれる。過去の結果を見て選ぶ規則では、頻度は $\frac12$ にとどまるとは限らない。全ての計算可能な選び方に耐えるランダムさは主張しない。$V_n$ は、この収束する頻度を、有限の時点で数えた量である。

#### M9 — $V$ の冗長さ

- **仮定.** M1。
- **結論.** $R(B,V,C)=R(B,C)=R_H(n)$。
- **証明.** $V_n$ は観測した列の関数で、列は $(B,C)$ から復元できる（M1 の4）。$(B,C)$ が作る区分は、列の全体が作る区分と同じで、$V$ を足しても変わらない。$\square$
- **土台の定理.** P0。
- **確かめる check.** `state_risk_equals_full_history`。$R(B,V)$ と、$(B,V)$ の後で $C$ が足す差は、条件ごとの値として報告する（5節）。
- **境界.** $V$ は N1（選択収束）を担う観測量である。予測の改善を担うのは $C$ である。$V$ と $C$ の両方が必要な形は、示さない（9節）。

#### M10 — 負の対照

- **仮定.** $x_0,x_1,\dots$ は独立な公平コイン。特徴は、3.1節の定義どおりに、任意の二値列に対して計算する（族に入らない列は、$C_n$ が $\mathrm{invalid}$ という一つの値になる）。
- **結論.** 観測した列のどの関数 $G$ についても $P(x_n=1\mid G)=\frac12$、$R(G)=\frac14$、log riskは1 bitで、どの特徴を足しても改善は0である。
- **証明.** $x_n$ は $(x_0..x_{n-1})$ と独立で、$G$ はその関数だからである。$\square$
- **土台の定理.** 無し（独立性だけを使う）。
- **確かめる check.** `all_prefixes_kept`、`every_bucket_exactly_half`、`every_risk_is_quarter`、`invalid_count_matches_formula`、`valid_iff_balanced`（6節）。
- **境界.** 独立なコインの次の一回を $\frac12$ より良く当てるとは主張しない。区分のどこかで確率が $\frac12$ からずれたら、支持ではなく、特徴が $x_n$ を見ている実装の誤りとして扱う。

#### M11 — 列の全体を使う予測を上回らない

- **仮定.** M0。
- **結論.** 観測した列のどの関数 $G$ についても $R(G)\ge R_H(n)$。$(B,C)$ では等号。
- **証明.** P0 で $G'$ を列の全体に置く。等号は M9。$\square$
- **土台の定理.** P0。
- **確かめる check.** `no_predictor_beats_full_history`。
- **境界.** 改善は、情報を落とした基準に対するものだけである。$(B,C)$ は、列の全体と同じ予測を与える別の書き方とは、同点である。

#### M12 — 区間を一点に縮めると、回転数を知っている族へ近づく

- **仮定.** $n$ を固定する。$\alpha_0\in[a,b]$、$0<\alpha_0<\frac12$。回転数 $\alpha_0$ を知っている族 $\mathcal R_{\alpha_0}$ のもとでの列 $h$ の確率を $P_{\alpha_0}(h)$ と書く。$P_{\alpha_0}(h)=\frac12w_+(2\alpha_0)$ である（$w$ は列 $h$ のもの。M1 の2 の証明で、傾きを決めた場合に当たる）。
- **結論.**
  1. 長さ $n$ のどの列 $h$ でも $\lvert P_{a,b}(h)-P_{\alpha_0}(h)\rvert\le(n-1)(b-a)$。$\alpha_0$ が区間の中点なら $\frac12(n-1)(b-a)$。
  2. したがって、区間を $\alpha_0$ へ縮めると、長さ $n+1$ までの列の法則は $\mathcal R_{\alpha_0}$ の法則に収束し、列の関数であるどの基準のriskも、$\mathcal R_{\alpha_0}$ での値に収束する。
  3. $R_H^{a,b}(n)\ge\dfrac{1}{b-a}\displaystyle\int_a^bR_H^{\alpha}(n)\,d\alpha$（回転数を知っている観測者の平均のriskは、知らない観測者のrisk以下である）。
- **証明.**
  - 1: M1 の2から $P_{a,b}(h)=\frac{1}{4(b-a)}\int_{2a}^{2b}w_+(\beta)\,d\beta=\frac{1}{b-a}\int_a^bP_\alpha(h)\,d\alpha$。$w=1-(\max_j\delta_j-\min_j\delta_j)$ で、$\delta_j$ の傾きは $j\in[0,n-1]$ だから、$\max_j\delta_j$ と $\min_j\delta_j$ の傾きはどちらも $[0,n-1]$ にあり、$w$、したがって $w_+$ は、$\beta$ について定数 $n-1$ の Lipschitz である。よって $\lvert P_\alpha(h)-P_{\alpha_0}(h)\rvert\le(n-1)\lvert\alpha-\alpha_0\rvert$ で、$\lvert P_{a,b}(h)-P_{\alpha_0}(h)\rvert\le\frac{n-1}{b-a}\int_a^b\lvert\alpha-\alpha_0\rvert\,d\alpha$。右辺の積分は、$\alpha_0\in[a,b]$ なら $\frac12(b-a)^2$ 以下、中点なら $\frac14(b-a)^2$ である。したがって、結論より強く、一般に $\frac12(n-1)(b-a)$、中点で $\frac14(n-1)(b-a)$ が成り立つ。
  - 2: 1を $n+1$ について使うと、長さ $n+1$ の列（有限個）の確率が、それぞれ収束する。列の関数 $G$ のriskは $R(G)=\sum_g\frac{P(g,1)P(g,0)}{P(g,1)+P(g,0)}$（$g$ は $G$ の値、$P(g,c)$ は $G=g$ かつ $x_n=c$ の確率）で、$(x,y)\mapsto\frac{xy}{x+y}$（$(0,0)$ では0）は、$0\le\frac{xy}{x+y}\le\min(x,y)$ から、$x,y\ge0$ で連続である。よってriskも収束する。
  - 3: P0 で、$G$ を列の全体、$G'$ を列の全体と $\alpha$ の組に置く。$\alpha$ を決めると、過程は $\mathcal R_\alpha$ で、列の全体を使う予測のriskは $R_H^\alpha(n)$ だから、$R(G')=E[R_H^\alpha(n)]$。$\square$
- **注.** 結論の1の定数は、Design Contract のとおりに書いた。上の証明のとおり、定数は半分にできる（Lipschitz の定数は $2(n-1)$ ではなく $n-1$ である）。check は、結論の1の形（中点で $\frac12(n-1)(b-a)$）を確かめる。
- **土台の定理.** 前の定理の R2 の3（M1 の中で証明し直した）と、P0。
- **確かめる check.** `point_limit_law_bound`（到達可能な全ての列で、中点についての1。加えて、$\frac12w_+(a+b)$ の和が1になること）。2と3は、計算で確かめる方法が無く、解析の導出だけである。
- **境界.** 収束は $n$ について一様ではない（状態の数は、どんなに狭い区間でも $n^3$ の程度で増え、$\mathcal R_{\alpha_0}$ では $2n$ 以下である）。3 の右辺は、$\beta$ の有理式の積分で、一般に対数を含み、有理数にならない。値は出力しない。

## 4. 統合形の六項目との対応

`harness/EVALUATION.md` の「ナッツ予想の統合形を証明済みとする合格条件」の各項目に、命題を対応づける。判定は設計の時点の見込みで、確定するのは、Reviewerの評価と本人の判断の後である。この文書は、確定した判定を書かない。

| 項目 | 対応する命題 | 見込み | 但し書き |
| --- | --- | --- | --- |
| 1 選択収束 | M8。$V_n$ は、収束する頻度を有限の時点で数えた量 | 満たす | 規則は、時刻だけで決まる等差数列に限る。収束は確率1で成り立つ形で、二次のモーメントの上界から、引用に依らずに示す。計算で確かめるのは、二次のモーメントの式だけである |
| 2 公平構造予測 | M1、M4 | **部分的** | $C$ は、法則が全ての窓について保証する公平さ（どの窓でも、反転の数が取り分の切り捨てか切り上げ。取り分の割合は未知）から導く。Necklace Splitting の定理（公平な分割の存在）からは導かない。前の定理の R3（半分の窓との対応）に当たるものは、今回は無い |
| 3 最小予測状態 | M2、M3、M9 | **条件つき**（前の定理と同じ形で、今回のほうが弱い） | 十分性と最小性は証明する。ただし、違う列は必ず違う状態になり（M3 の2）、状態の数は到達可能な列の数そのもので、$n^3$ の程度で増える。項目の「全履歴を一意に符号化するだけでは不合格」に当たるかは、Reviewerと本人の判断に残す |
| 4 一般未来情報抽出 | M4、M6、M7 | 満たす | 族は $(a,b)$ で変わる。`face` に対して、全域の族では $n\ge3$、ほかの区間では $n\ge2$ で狭義。全域の族では、`face` と直近2個の基準のriskが $\frac14$ のまま動かず、特徴のriskは0へ向かう。$V$ は冗長で、差を担うのは $C$ である |
| 5 IIDで0、列の全体を超えない | M10、M11 | 満たす | — |
| 6 独立の導出と実装、複数の条件、未調整holdout | 8節の手続き（Design Contract の9節、10節） | 実行で確かめる | 結果は、この文書には書かない |

満たせない項目は項目2である（定理からの導出という文言どおりには満たさない）。項目3は、判断が要る項目である。この族について「統合形を証明済み」と書くことができるかは、この二つに依る。

N1–N4 との対応は次のとおりである。

| 命題 | この族で証明した対象 | 境界 |
| --- | --- | --- |
| N1 | 等差数列の規則で選んだ部分列の頻度が、確率1で $\frac12$ に収束する（M8） | 時刻だけで決まる規則に限る。$V$ は選択収束を担うが、$(B,C)$ の後では予測に何も足さない（M9） |
| N2 | 法則が保証する公平さから導いた $C$ が、候補の領域を決め、その上の一様分布が次の一回の確率を決める（M1、M4） | Necklace Splitting の定理からの導出ではない。$C$ は列の別の書き方である |
| N3 | $(B,C)$ は全未来の分布に十分で、違う状態は違う未来の分布を与える（M2、M3） | 状態は列と一対一で、圧縮ではない。数は $n^3$ の程度で増える |
| N4 | $R(B,C)=R_H(n)<R(\mathrm{face})$（全域の族では $n\ge3$、ほかの区間では $n\ge2$）。$R_H(n)\to0$。直近 $k$ 個の基準との比較（M6、M7） | 列の全体を使う予測との差は0（M11）。独立なコインでは0（M10） |

## 5. 基準ごとのrisk

値は、登録した条件を実装Aで計算した結果（[`results/unknown_rotation_nuts_theorem_exact.json`](../results/unknown_rotation_nuts_theorem_exact.json)）から写した。分数は厳密な値である。小数は、artifact の `meta.display` にある表示用の値で、Brier riskは厳密な値を小数10桁に四捨五入したもの、log risk（bits）は浮動小数点で計算したものである。小数は証拠にも照合にも使わない。「（長い）」と書いた値は、厳密な値が長いので小数だけを載せた。厳密な値は、artifact の `results` の `predictors.<基準>.brier` にある。

読み方の決まり:

- 「差が0の基準」は、その基準のriskが $R(B,C)$ と厳密に等しい基準である。勝てない基準と、等しくなる基準を省かない。
- 主張する比較は、命題で条件を示したものだけである（`face`、`markov_k`、`full_history`）。それ以外（`count`、`count_face`、`run`、`BV`）は、値を報告するだけである。
- 改善は、現在の面や直近の数個のような、情報を落とした基準に対するものである。観測した列の全体を正しい法則のもとで使う予測に対しては、差は0である。
- `markov_1` は `face` と同じ情報なので、表では省いた（値は全ての条件で `face` と等しい）。

### 5.1 条件と、導かれる量

| 条件 | 区分 | $(a,b)$ | $a+b$ | 列の数（状態の数） | 式の値 $N_{a,b}(n)$ | 状態を分ける未来の長さ |
| --- | --- | --- | --- | ---: | ---: | ---: |
| `unk:a=0:b=1/2:n=1` | 探索 | $(0,\ \frac{1}{2})$ | $\frac{1}{2}$ | 2 | 2 | 3 |
| `unk:a=0:b=1/2:n=2` | 探索 | $(0,\ \frac{1}{2})$ | $\frac{1}{2}$ | 4 | 4 | 3 |
| `unk:a=0:b=1/2:n=3` | 探索 | $(0,\ \frac{1}{2})$ | $\frac{1}{2}$ | 8 | 8 | 3 |
| `unk:a=0:b=1/2:n=4` | 探索 | $(0,\ \frac{1}{2})$ | $\frac{1}{2}$ | 16 | 16 | 2 |
| `unk:a=0:b=1/2:n=5` | 探索 | $(0,\ \frac{1}{2})$ | $\frac{1}{2}$ | 28 | 28 | 2 |
| `unk:a=0:b=1/2:n=6` | 探索 | $(0,\ \frac{1}{2})$ | $\frac{1}{2}$ | 48 | 48 | 3 |
| `unk:a=0:b=1/2:n=7` | 探索 | $(0,\ \frac{1}{2})$ | $\frac{1}{2}$ | 72 | 72 | 4 |
| `unk:a=0:b=1/2:n=8` | 探索 | $(0,\ \frac{1}{2})$ | $\frac{1}{2}$ | 108 | 108 | 5 |
| `unk:a=0:b=1/2:n=12` | 探索 | $(0,\ \frac{1}{2})$ | $\frac{1}{2}$ | 356 | 356 | 9 |
| `unk:a=0:b=1/2:n=16` | 探索 | $(0,\ \frac{1}{2})$ | $\frac{1}{2}$ | 836 | 836 | 計算しない |
| `unk:a=1/5:b=2/5:n=10` | 探索 | $(\frac{1}{5},\ \frac{2}{5})$ | $\frac{3}{5}$ | 100 | 100 | 5 |
| `unk:a=1/10:b=1/8:n=10` | 探索 | $(\frac{1}{10},\ \frac{1}{8})$ | $\frac{9}{40}$ | 22 | 22 | 7 |
| `unk:a=0:b=1/4:n=10` | 探索 | $(0,\ \frac{1}{4})$ | $\frac{1}{4}$ | 106 | 106 | 7 |
| `unk:a=1/4:b=1/2:n=10` | 探索 | $(\frac{1}{4},\ \frac{1}{2})$ | $\frac{3}{4}$ | 106 | 106 | 7 |
| `unk:a=1/5:b=3/10:n=9` | 探索 | $(\frac{1}{5},\ \frac{3}{10})$ | $\frac{1}{2}$ | 40 | 40 | 5 |
| `unk:a=0:b=1/2:n=30` | validation | $(0,\ \frac{1}{2})$ | $\frac{1}{2}$ | 5480 | 5480 | 計算しない |
| `unk:a=0:b=1/2:n=34` | validation | $(0,\ \frac{1}{2})$ | $\frac{1}{2}$ | 7988 | 7988 | 計算しない |
| `unk:a=1/7:b=3/7:n=6` | validation | $(\frac{1}{7},\ \frac{3}{7})$ | $\frac{4}{7}$ | 42 | 42 | 3 |
| `unk:a=1/7:b=3/7:n=11` | validation | $(\frac{1}{7},\ \frac{3}{7})$ | $\frac{4}{7}$ | 184 | 184 | 7 |
| `unk:a=1/7:b=3/7:n=20` | validation | $(\frac{1}{7},\ \frac{3}{7})$ | $\frac{4}{7}$ | 978 | 978 | 計算しない |
| `unk:a=2/9:b=4/9:n=6` | validation | $(\frac{2}{9},\ \frac{4}{9})$ | $\frac{2}{3}$ | 34 | 34 | 7 |
| `unk:a=2/9:b=4/9:n=11` | validation | $(\frac{2}{9},\ \frac{4}{9})$ | $\frac{2}{3}$ | 150 | 150 | 8 |
| `unk:a=2/9:b=4/9:n=20` | validation | $(\frac{2}{9},\ \frac{4}{9})$ | $\frac{2}{3}$ | 770 | 770 | 計算しない |
| `unk:a=0:b=3/11:n=7` | validation | $(0,\ \frac{3}{11})$ | $\frac{3}{11}$ | 48 | 48 | 9 |
| `unk:a=0:b=3/11:n=12` | validation | $(0,\ \frac{3}{11})$ | $\frac{3}{11}$ | 200 | 200 | 9 |
| `unk:a=0:b=3/11:n=22` | validation | $(0,\ \frac{3}{11})$ | $\frac{3}{11}$ | 1176 | 1176 | 計算しない |
| `unk:a=3/13:b=1/2:n=7` | validation | $(\frac{3}{13},\ \frac{1}{2})$ | $\frac{19}{26}$ | 48 | 48 | 11 |
| `unk:a=3/13:b=1/2:n=12` | validation | $(\frac{3}{13},\ \frac{1}{2})$ | $\frac{19}{26}$ | 200 | 200 | 11 |
| `unk:a=3/13:b=1/2:n=22` | validation | $(\frac{3}{13},\ \frac{1}{2})$ | $\frac{19}{26}$ | 1158 | 1158 | 計算しない |
| `unk:a=3/14:b=2/7:n=8` | validation | $(\frac{3}{14},\ \frac{2}{7})$ | $\frac{1}{2}$ | 28 | 28 | 6 |
| `unk:a=3/14:b=2/7:n=12` | validation | $(\frac{3}{14},\ \frac{2}{7})$ | $\frac{1}{2}$ | 60 | 60 | 7 |
| `unk:a=3/14:b=2/7:n=28` | validation | $(\frac{3}{14},\ \frac{2}{7})$ | $\frac{1}{2}$ | 636 | 636 | 計算しない |
| `unk:a=1/9:b=7/18:n=8` | validation | $(\frac{1}{9},\ \frac{7}{18})$ | $\frac{1}{2}$ | 84 | 84 | 5 |
| `unk:a=1/9:b=7/18:n=12` | validation | $(\frac{1}{9},\ \frac{7}{18})$ | $\frac{1}{2}$ | 228 | 228 | 7 |
| `unk:a=1/9:b=7/18:n=24` | validation | $(\frac{1}{9},\ \frac{7}{18})$ | $\frac{1}{2}$ | 1608 | 1608 | 計算しない |
| `unk:a=1/11:b=2/13:n=9` | validation | $(\frac{1}{11},\ \frac{2}{13})$ | $\frac{35}{143}$ | 40 | 40 | 5 |
| `unk:a=1/11:b=2/13:n=12` | validation | $(\frac{1}{11},\ \frac{2}{13})$ | $\frac{35}{143}$ | 76 | 76 | 7 |
| `unk:a=1/11:b=2/13:n=36` | validation | $(\frac{1}{11},\ \frac{2}{13})$ | $\frac{35}{143}$ | 1256 | 1256 | 計算しない |

- 列の数は、38件の全部で、M2 の式の値に一致した（`state_count_matches`）。
- 状態を分ける未来の長さは、$n\le12$ の28件の全部で、96以下で見つかった。最大は11である。幅の広い区間でも深くなる（幅が $\frac7{26}$ の $(\frac3{13},\frac12)$ で11、幅が $\frac1{40}$ の $(\frac1{10},\frac18)$ で7）。探す範囲（96）は見立てであり、証明ではない。

### 5.2 厳密な値

$R(\mathrm{face})$ は、全ての条件で、式 $(a+b)(1-a-b)$ の値に一致した（`face_risk_closed_form`）。$R(\mathrm{markov}_k)$ は $R_H(k)$ に一致した（`markov_risk_matches_shorter_history`）。

| 条件 | $R(\mathrm{face})$ | $R(\mathrm{markov}_2)$ | $R(\mathrm{markov}_3)$ | $R(\mathrm{run})$ | $R_H(n)=R(B,C)$ | 差が0の基準 |
| --- | --- | --- | --- | --- | --- | --- |
| `unk:a=0:b=1/2:n=1` | $\frac{1}{4}$ | — | — | $\frac{1}{4}$ | $\frac{1}{4}$ | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`BV` |
| `unk:a=0:b=1/2:n=2` | $\frac{1}{4}$ | $\frac{1}{4}$ | — | $\frac{1}{4}$ | $\frac{1}{4}$ | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`BV` |
| `unk:a=0:b=1/2:n=3` | $\frac{1}{4}$ | $\frac{1}{4}$ | $\frac{2}{9}$ | $\frac{17}{72}$ | $\frac{2}{9}$ | `count`、`count_face`、`markov_3`、`BV` |
| `unk:a=0:b=1/2:n=4` | $\frac{1}{4}$ | $\frac{1}{4}$ | $\frac{2}{9}$ | $\frac{67}{288}$ | $\frac{3}{16}$ | `BV` |
| `unk:a=0:b=1/2:n=5` | $\frac{1}{4}$ | $\frac{1}{4}$ | $\frac{2}{9}$ | $\frac{833}{3600}$ | $\frac{31}{200}$ | `markov_5` |
| `unk:a=0:b=1/2:n=6` | $\frac{1}{4}$ | $\frac{1}{4}$ | $\frac{2}{9}$ | $\frac{277}{1200}$ | $\frac{973}{7200}$ | 無し |
| `unk:a=0:b=1/2:n=7` | $\frac{1}{4}$ | $\frac{1}{4}$ | $\frac{2}{9}$ | $\frac{40669}{176400}$ | $\frac{1301}{11025}$ | 無し |
| `unk:a=0:b=1/2:n=8` | $\frac{1}{4}$ | $\frac{1}{4}$ | $\frac{2}{9}$ | $\frac{325127}{1411200}$ | $\frac{24223}{235200}$ | `markov_8` |
| `unk:a=0:b=1/2:n=12` | $\frac{1}{4}$ | $\frac{1}{4}$ | $\frac{2}{9}$ | $\frac{35371261}{153679680}$ | $\frac{10054769}{139708800}$ | 無し |
| `unk:a=0:b=1/2:n=16` | $\frac{1}{4}$ | $\frac{1}{4}$ | $\frac{2}{9}$ | （長い）0.2301065916 | $\frac{9480489479}{173145772800}$ | 無し |
| `unk:a=1/5:b=2/5:n=10` | $\frac{6}{25}$ | $\frac{21}{128}$ | $\frac{131}{810}$ | $\frac{787}{4800}$ | $\frac{3453173}{43545600}$ | 無し |
| `unk:a=1/10:b=1/8:n=10` | $\frac{279}{1600}$ | $\frac{99}{620}$ | $\frac{117}{880}$ | $\frac{1}{18}$ | $\frac{1}{18}$ | `run`、`markov_5`、`markov_8` |
| `unk:a=0:b=1/4:n=10` | $\frac{3}{16}$ | $\frac{1}{6}$ | $\frac{1}{6}$ | $\frac{491867}{3175200}$ | $\frac{32104571}{381024000}$ | 無し |
| `unk:a=1/4:b=1/2:n=10` | $\frac{3}{16}$ | $\frac{1}{6}$ | $\frac{1}{6}$ | $\frac{1}{6}$ | $\frac{32104571}{381024000}$ | 無し |
| `unk:a=1/5:b=3/10:n=9` | $\frac{1}{4}$ | $\frac{9}{100}$ | $\frac{4}{45}$ | $\frac{161}{1800}$ | $\frac{97}{1323}$ | 無し |
| `unk:a=0:b=1/2:n=30` | $\frac{1}{4}$ | $\frac{1}{4}$ | $\frac{2}{9}$ | （長い）0.2300721046 | （長い）0.0295944214 | 無し |
| `unk:a=0:b=1/2:n=34` | $\frac{1}{4}$ | $\frac{1}{4}$ | $\frac{2}{9}$ | （長い）0.2300701729 | （長い）0.0259498973 | 無し |
| `unk:a=1/7:b=3/7:n=6` | $\frac{12}{49}$ | $\frac{1443}{7168}$ | $\frac{10507}{52650}$ | $\frac{12580073}{62899200}$ | （長い）0.1299791672 | 無し |
| `unk:a=1/7:b=3/7:n=11` | $\frac{12}{49}$ | $\frac{1443}{7168}$ | $\frac{10507}{52650}$ | $\frac{12580073}{62899200}$ | （長い）0.0739593018 | 無し |
| `unk:a=1/7:b=3/7:n=20` | $\frac{12}{49}$ | $\frac{1443}{7168}$ | $\frac{10507}{52650}$ | $\frac{12580073}{62899200}$ | （長い）0.0429217556 | 無し |
| `unk:a=2/9:b=4/9:n=6` | $\frac{2}{9}$ | $\frac{799}{4608}$ | $\frac{14351}{82908}$ | $\frac{112657}{649728}$ | （長い）0.1307879466 | 無し |
| `unk:a=2/9:b=4/9:n=11` | $\frac{2}{9}$ | $\frac{799}{4608}$ | $\frac{14351}{82908}$ | $\frac{112657}{649728}$ | （長い）0.0735867629 | 無し |
| `unk:a=2/9:b=4/9:n=20` | $\frac{2}{9}$ | $\frac{799}{4608}$ | $\frac{14351}{82908}$ | $\frac{112657}{649728}$ | （長い）0.0429773111 | 無し |
| `unk:a=0:b=3/11:n=7` | $\frac{24}{121}$ | $\frac{26341}{152064}$ | $\frac{134}{781}$ | $\frac{266796883}{1653220800}$ | $\frac{16705583}{149895900}$ | 無し |
| `unk:a=0:b=3/11:n=12` | $\frac{24}{121}$ | $\frac{26341}{152064}$ | $\frac{134}{781}$ | $\frac{956239181}{5951594880}$ | $\frac{10583969}{152409600}$ | 無し |
| `unk:a=0:b=3/11:n=22` | $\frac{24}{121}$ | $\frac{26341}{152064}$ | $\frac{134}{781}$ | （長い）0.1605215029 | （長い）0.0397160757 | 無し |
| `unk:a=3/13:b=1/2:n=7` | $\frac{133}{676}$ | $\frac{58297}{338884}$ | $\frac{13567}{79443}$ | $\frac{1615657}{9391928}$ | $\frac{30728023}{274897350}$ | 無し |
| `unk:a=3/13:b=1/2:n=12` | $\frac{133}{676}$ | $\frac{58297}{338884}$ | $\frac{13567}{79443}$ | $\frac{1615657}{9391928}$ | （長い）0.0694012282 | 無し |
| `unk:a=3/13:b=1/2:n=22` | $\frac{133}{676}$ | $\frac{58297}{338884}$ | $\frac{13567}{79443}$ | $\frac{1615657}{9391928}$ | （長い）0.0394149080 | 無し |
| `unk:a=3/14:b=2/7:n=8` | $\frac{1}{4}$ | $\frac{13}{196}$ | $\frac{6}{91}$ | $\frac{337}{5096}$ | $\frac{1}{16}$ | `markov_8` |
| `unk:a=3/14:b=2/7:n=12` | $\frac{1}{4}$ | $\frac{13}{196}$ | $\frac{6}{91}$ | $\frac{337}{5096}$ | $\frac{11177}{196020}$ | 無し |
| `unk:a=3/14:b=2/7:n=28` | $\frac{1}{4}$ | $\frac{13}{196}$ | $\frac{6}{91}$ | $\frac{337}{5096}$ | （長い）0.0314681317 | 無し |
| `unk:a=1/9:b=7/18:n=8` | $\frac{1}{4}$ | $\frac{65}{324}$ | $\frac{2926}{14625}$ | $\frac{17539721}{88030800}$ | $\frac{166063}{1764000}$ | `markov_8` |
| `unk:a=1/9:b=7/18:n=12` | $\frac{1}{4}$ | $\frac{65}{324}$ | $\frac{2926}{14625}$ | $\frac{17539721}{88030800}$ | $\frac{332677}{4878720}$ | 無し |
| `unk:a=1/9:b=7/18:n=24` | $\frac{1}{4}$ | $\frac{65}{324}$ | $\frac{2926}{14625}$ | $\frac{17539721}{88030800}$ | （長い）0.0366275611 | 無し |
| `unk:a=1/11:b=2/13:n=9` | $\frac{3780}{20449}$ | $\frac{2555}{15444}$ | $\frac{1330}{10439}$ | （長い）0.0910763048 | （長い）0.0740813929 | 無し |
| `unk:a=1/11:b=2/13:n=12` | $\frac{3780}{20449}$ | $\frac{2555}{15444}$ | $\frac{1330}{10439}$ | （長い）0.0910763048 | （長い）0.0636724675 | 無し |
| `unk:a=1/11:b=2/13:n=36` | $\frac{3780}{20449}$ | $\frac{2555}{15444}$ | $\frac{1330}{10439}$ | （長い）0.0910763048 | （長い）0.0244359894 | 無し |

- 全域の族の $n=1,2$ では、全ての基準が $\frac14$ で、差は0である。$n=3$ では、個数、個数と現在の面、直近3個、$(B,V)$ が、列の全体と同点である。$n=4$ では $(B,V)$ が同点である。
- $n$ が $k$ に等しい条件では、直近 $k$ 個の基準は列の全体そのものなので、同点である（`unk:a=0:b=1/2:n=5` の `markov_5`、$n=8$ の三件の `markov_8`）。
- `unk:a=1/10:b=1/8:n=10` では、連の長さの基準と、直近5個、直近8個の基準が、列の全体と同点である（どれも $\frac1{18}$）。この条件では、列の全体のriskも、$n=5$ から $n=10$ まで $\frac1{18}$ のままで動かない（M7 の境界）。特徴は、連の長さという通常の特徴に、この条件では勝てない。
- $a+b=\frac12$ で全域でない区間（$(\frac15,\frac3{10})$、$(\frac3{14},\frac27)$、$(\frac19,\frac7{18})$）では、現在の面の基準は $\frac14$ だが、直近2個の基準は $\frac14$ より小さい。現在の面も直近2個も情報を持たないのは、全域の族だけである（M5 の4、M6）。

### 5.3 Brier risk（表示用の小数）

| 条件 | `none` | `face` | `count` | `count_face` | `run` | `markov_2` | `markov_3` | `markov_5` | `markov_8` | `BV` | 列の全体 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `unk:a=0:b=1/2:n=1` | 0.2500000000 | 0.2500000000 | 0.2500000000 | 0.2500000000 | 0.2500000000 | — | — | — | — | 0.2500000000 | 0.2500000000 |
| `unk:a=0:b=1/2:n=2` | 0.2500000000 | 0.2500000000 | 0.2500000000 | 0.2500000000 | 0.2500000000 | 0.2500000000 | — | — | — | 0.2500000000 | 0.2500000000 |
| `unk:a=0:b=1/2:n=3` | 0.2500000000 | 0.2500000000 | 0.2222222222 | 0.2222222222 | 0.2361111111 | 0.2500000000 | 0.2222222222 | — | — | 0.2222222222 | 0.2222222222 |
| `unk:a=0:b=1/2:n=4` | 0.2500000000 | 0.2500000000 | 0.2187500000 | 0.2083333333 | 0.2326388889 | 0.2500000000 | 0.2222222222 | — | — | 0.1875000000 | 0.1875000000 |
| `unk:a=0:b=1/2:n=5` | 0.2500000000 | 0.2500000000 | 0.2200000000 | 0.2170833333 | 0.2313888889 | 0.2500000000 | 0.2222222222 | 0.1550000000 | — | 0.2000000000 | 0.1550000000 |
| `unk:a=0:b=1/2:n=6` | 0.2500000000 | 0.2500000000 | 0.2201388889 | 0.2137345679 | 0.2308333333 | 0.2500000000 | 0.2222222222 | 0.1550000000 | — | 0.1875000000 | 0.1351388889 |
| `unk:a=0:b=1/2:n=7` | 0.2500000000 | 0.2500000000 | 0.2204167526 | 0.2114665972 | 0.2305498866 | 0.2500000000 | 0.2222222222 | 0.1550000000 | — | 0.1867789025 | 0.1180045351 |
| `unk:a=0:b=1/2:n=8` | 0.2500000000 | 0.2500000000 | 0.2245496696 | 0.2178366213 | 0.2303904478 | 0.2500000000 | 0.2222222222 | 0.1550000000 | 0.1029889456 | 0.1944462084 | 0.1029889456 |
| `unk:a=0:b=1/2:n=12` | 0.2500000000 | 0.2500000000 | 0.2273561361 | 0.2192337137 | 0.2301622505 | 0.2500000000 | 0.2222222222 | 0.1550000000 | 0.1029889456 | 0.1972050477 | 0.0719694751 |
| `unk:a=0:b=1/2:n=16` | 0.2500000000 | 0.2500000000 | 0.2305373562 | 0.2227174483 | 0.2301065916 | 0.2500000000 | 0.2222222222 | 0.1550000000 | 0.1029889456 | 0.1973352281 | 0.0547543802 |
| `unk:a=1/5:b=2/5:n=10` | 0.2500000000 | 0.2400000000 | 0.2378182697 | 0.2288761848 | 0.1639583333 | 0.1640625000 | 0.1617283951 | 0.1303009300 | 0.0909880051 | 0.2013462223 | 0.0793001589 |
| `unk:a=1/10:b=1/8:n=10` | 0.2500000000 | 0.1743750000 | 0.2213293651 | 0.1733976834 | 0.0555555556 | 0.1596774194 | 0.1329545455 | 0.0555555556 | 0.0555555556 | 0.1711320254 | 0.0555555556 |
| `unk:a=0:b=1/4:n=10` | 0.2500000000 | 0.1875000000 | 0.2204493028 | 0.1574286563 | 0.1549089821 | 0.1666666667 | 0.1666666667 | 0.1483333333 | 0.1012882653 | 0.1455640568 | 0.0842586582 |
| `unk:a=1/4:b=1/2:n=10` | 0.2500000000 | 0.1875000000 | 0.2284348761 | 0.1793030028 | 0.1666666667 | 0.1666666667 | 0.1666666667 | 0.1483333333 | 0.1012882653 | 0.1455640568 | 0.0842586582 |
| `unk:a=1/5:b=3/10:n=9` | 0.2500000000 | 0.2500000000 | 0.2222222222 | 0.2177777778 | 0.0894444444 | 0.0900000000 | 0.0888888889 | 0.0857142857 | 0.0799319728 | 0.2000000000 | 0.0733182162 |
| `unk:a=0:b=1/2:n=30` | 0.2500000000 | 0.2500000000 | 0.2339913011 | 0.2277093057 | 0.2300721046 | 0.2500000000 | 0.2222222222 | 0.1550000000 | 0.1029889456 | 0.2092184014 | 0.0295944214 |
| `unk:a=0:b=1/2:n=34` | 0.2500000000 | 0.2500000000 | 0.2372267169 | 0.2312311654 | 0.2300701729 | 0.2500000000 | 0.2222222222 | 0.1550000000 | 0.1029889456 | 0.2129411435 | 0.0259498973 |
| `unk:a=1/7:b=3/7:n=6` | 0.2500000000 | 0.2448979592 | 0.2355012093 | 0.2314082779 | 0.2000037043 | 0.2013113839 | 0.1995631529 | 0.1466892598 | — | 0.2107555327 | 0.1299791672 |
| `unk:a=1/7:b=3/7:n=11` | 0.2500000000 | 0.2448979592 | 0.2290400951 | 0.2270903313 | 0.2000037043 | 0.2013113839 | 0.1995631529 | 0.1466892598 | 0.0971923815 | 0.2088664901 | 0.0739593018 |
| `unk:a=1/7:b=3/7:n=20` | 0.2500000000 | 0.2448979592 | 0.2337449303 | 0.2312352209 | 0.2000037043 | 0.2013113839 | 0.1995631529 | 0.1466892598 | 0.0971923815 | 0.2095049079 | 0.0429217556 |
| `unk:a=2/9:b=4/9:n=6` | 0.2500000000 | 0.2222222222 | 0.2227957752 | 0.2090176676 | 0.1733910190 | 0.1733940972 | 0.1730954793 | 0.1485760927 | — | 0.1717400179 | 0.1307879466 |
| `unk:a=2/9:b=4/9:n=11` | 0.2500000000 | 0.2222222222 | 0.2306959438 | 0.2119400237 | 0.1733910190 | 0.1733940972 | 0.1730954793 | 0.1485760927 | 0.0987997228 | 0.1800612747 | 0.0735867629 |
| `unk:a=2/9:b=4/9:n=20` | 0.2500000000 | 0.2222222222 | 0.2283184525 | 0.2096929835 | 0.1733910190 | 0.1733940972 | 0.1730954793 | 0.1485760927 | 0.0987997228 | 0.1884398509 | 0.0429773111 |
| `unk:a=0:b=3/11:n=7` | 0.2500000000 | 0.1983471074 | 0.2081799742 | 0.1588055206 | 0.1613800667 | 0.1732231166 | 0.1715749040 | 0.1435462774 | — | 0.1574345063 | 0.1114478982 |
| `unk:a=0:b=3/11:n=12` | 0.2500000000 | 0.1983471074 | 0.2236750057 | 0.1681502972 | 0.1606694004 | 0.1732231166 | 0.1715749040 | 0.1435462774 | 0.0978461908 | 0.1642662419 | 0.0694442410 |
| `unk:a=0:b=3/11:n=22` | 0.2500000000 | 0.1983471074 | 0.2291129641 | 0.1709843891 | 0.1605215029 | 0.1732231166 | 0.1715749040 | 0.1435462774 | 0.0978461908 | 0.1628583983 | 0.0397160757 |
| `unk:a=3/13:b=1/2:n=7` | 0.2500000000 | 0.1967455621 | 0.2240828959 | 0.1866628408 | 0.1720261271 | 0.1720264161 | 0.1707765316 | 0.1440055253 | — | 0.1560088379 | 0.1117799899 |
| `unk:a=3/13:b=1/2:n=12` | 0.2500000000 | 0.1967455621 | 0.2296068153 | 0.1916263663 | 0.1720261271 | 0.1720264161 | 0.1707765316 | 0.1440055253 | 0.0980427855 | 0.1634656784 | 0.0694012282 |
| `unk:a=3/13:b=1/2:n=22` | 0.2500000000 | 0.1967455621 | 0.2327093923 | 0.1909952698 | 0.1720261271 | 0.1720264161 | 0.1707765316 | 0.1440055253 | 0.0980427855 | 0.1607361470 | 0.0394149080 |
| `unk:a=3/14:b=2/7:n=8` | 0.2500000000 | 0.2500000000 | 0.2321428571 | 0.2261904762 | 0.0661302983 | 0.0663265306 | 0.0659340659 | 0.0649350649 | 0.0625000000 | 0.2142857143 | 0.0625000000 |
| `unk:a=3/14:b=2/7:n=12` | 0.2500000000 | 0.2500000000 | 0.2232142857 | 0.2156588125 | 0.0661302983 | 0.0663265306 | 0.0659340659 | 0.0649350649 | 0.0625000000 | 0.1964285714 | 0.0570196919 |
| `unk:a=3/14:b=2/7:n=28` | 0.2500000000 | 0.2500000000 | 0.2320513749 | 0.2286746452 | 0.0661302983 | 0.0663265306 | 0.0659340659 | 0.0649350649 | 0.0625000000 | 0.2133159820 | 0.0314681317 |
| `unk:a=1/9:b=7/18:n=8` | 0.2500000000 | 0.2500000000 | 0.2351059663 | 0.2332751251 | 0.1992452755 | 0.2006172840 | 0.2000683761 | 0.1394189261 | 0.0941400227 | 0.2202119326 | 0.0941400227 |
| `unk:a=1/9:b=7/18:n=12` | 0.2500000000 | 0.2500000000 | 0.2299444962 | 0.2224510226 | 0.1992452755 | 0.2006172840 | 0.2000683761 | 0.1394189261 | 0.0941400227 | 0.2047918302 | 0.0681894021 |
| `unk:a=1/9:b=7/18:n=24` | 0.2500000000 | 0.2500000000 | 0.2355235843 | 0.2318659675 | 0.1992452755 | 0.2006172840 | 0.2000683761 | 0.1394189261 | 0.0941400227 | 0.2166786999 | 0.0366275611 |
| `unk:a=1/11:b=2/13:n=9` | 0.2500000000 | 0.1848501149 | 0.2493945563 | 0.1682149929 | 0.0910763048 | 0.1654364154 | 0.1274068397 | 0.0911332427 | 0.0804865894 | 0.1630139201 | 0.0740813929 |
| `unk:a=1/11:b=2/13:n=12` | 0.2500000000 | 0.1848501149 | 0.2392478247 | 0.1378109361 | 0.0910763048 | 0.1654364154 | 0.1274068397 | 0.0911332427 | 0.0804865894 | 0.1372339579 | 0.0636724675 |
| `unk:a=1/11:b=2/13:n=36` | 0.2500000000 | 0.1848501149 | 0.2389503689 | 0.1567738708 | 0.0910763048 | 0.1654364154 | 0.1274068397 | 0.0911332427 | 0.0804865894 | 0.1477618749 | 0.0244359894 |

- 全域の族では、`face` と `markov_2` は $n$ に依らず 0.25 のままで、列の全体のriskは $n=16$ で約0.0548、$n=30$ で約0.0296、$n=34$ で約0.0259 まで下がる。
- 同じ全域の族の $n\ge5$ で、個数は約0.22から0.24、連の長さは約0.23、$(B,V)$ は約0.19から0.21 にとどまる。特徴が勝つのは、情報を落とした基準に対してだけである。
- 個数の基準は、条件によって、現在の面の基準より強い場合も、弱い場合もある（全域の族では強く、$(\frac1{10},\frac18)$ や $(0,\frac14)$ では弱い）。一般の命題にしない。個数に勝つことを成果として強調しない。

### 5.4 除去比較（表示用の小数）

$R(B)$ は `face` のriskである。

| 条件 | $R(B)-R(B,V)$ | $R(B)-R(B,C)$ | $R(B,V)-R(B,V,C)$ | $R(B,C)-R(B,V,C)$ |
| --- | ---: | ---: | ---: | ---: |
| `unk:a=0:b=1/2:n=1` | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 |
| `unk:a=0:b=1/2:n=2` | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 |
| `unk:a=0:b=1/2:n=3` | 0.0277777778 | 0.0277777778 | 0.0000000000 | 0.0000000000 |
| `unk:a=0:b=1/2:n=4` | 0.0625000000 | 0.0625000000 | 0.0000000000 | 0.0000000000 |
| `unk:a=0:b=1/2:n=5` | 0.0500000000 | 0.0950000000 | 0.0450000000 | 0.0000000000 |
| `unk:a=0:b=1/2:n=6` | 0.0625000000 | 0.1148611111 | 0.0523611111 | 0.0000000000 |
| `unk:a=0:b=1/2:n=7` | 0.0632210975 | 0.1319954649 | 0.0687743674 | 0.0000000000 |
| `unk:a=0:b=1/2:n=8` | 0.0555537916 | 0.1470110544 | 0.0914572628 | 0.0000000000 |
| `unk:a=0:b=1/2:n=12` | 0.0527949523 | 0.1780305249 | 0.1252355727 | 0.0000000000 |
| `unk:a=0:b=1/2:n=16` | 0.0526647719 | 0.1952456198 | 0.1425808479 | 0.0000000000 |
| `unk:a=1/5:b=2/5:n=10` | 0.0386537777 | 0.1606998411 | 0.1220460634 | 0.0000000000 |
| `unk:a=1/10:b=1/8:n=10` | 0.0032429746 | 0.1188194444 | 0.1155764699 | 0.0000000000 |
| `unk:a=0:b=1/4:n=10` | 0.0419359432 | 0.1032413418 | 0.0613053985 | 0.0000000000 |
| `unk:a=1/4:b=1/2:n=10` | 0.0419359432 | 0.1032413418 | 0.0613053985 | 0.0000000000 |
| `unk:a=1/5:b=3/10:n=9` | 0.0500000000 | 0.1766817838 | 0.1266817838 | 0.0000000000 |
| `unk:a=0:b=1/2:n=30` | 0.0407815986 | 0.2204055786 | 0.1796239800 | 0.0000000000 |
| `unk:a=0:b=1/2:n=34` | 0.0370588565 | 0.2240501027 | 0.1869912462 | 0.0000000000 |
| `unk:a=1/7:b=3/7:n=6` | 0.0341424265 | 0.1149187919 | 0.0807763655 | 0.0000000000 |
| `unk:a=1/7:b=3/7:n=11` | 0.0360314691 | 0.1709386574 | 0.1349071883 | 0.0000000000 |
| `unk:a=1/7:b=3/7:n=20` | 0.0353930513 | 0.2019762036 | 0.1665831523 | 0.0000000000 |
| `unk:a=2/9:b=4/9:n=6` | 0.0504822044 | 0.0914342756 | 0.0409520712 | 0.0000000000 |
| `unk:a=2/9:b=4/9:n=11` | 0.0421609475 | 0.1486354593 | 0.1064745118 | 0.0000000000 |
| `unk:a=2/9:b=4/9:n=20` | 0.0337823713 | 0.1792449112 | 0.1454625399 | 0.0000000000 |
| `unk:a=0:b=3/11:n=7` | 0.0409126011 | 0.0868992093 | 0.0459866082 | 0.0000000000 |
| `unk:a=0:b=3/11:n=12` | 0.0340808655 | 0.1289028664 | 0.0948220009 | 0.0000000000 |
| `unk:a=0:b=3/11:n=22` | 0.0354887092 | 0.1586310318 | 0.1231423226 | 0.0000000000 |
| `unk:a=3/13:b=1/2:n=7` | 0.0407367242 | 0.0849655723 | 0.0442288480 | 0.0000000000 |
| `unk:a=3/13:b=1/2:n=12` | 0.0332798838 | 0.1273443339 | 0.0940644502 | 0.0000000000 |
| `unk:a=3/13:b=1/2:n=22` | 0.0360094151 | 0.1573306541 | 0.1213212390 | 0.0000000000 |
| `unk:a=3/14:b=2/7:n=8` | 0.0357142857 | 0.1875000000 | 0.1517857143 | 0.0000000000 |
| `unk:a=3/14:b=2/7:n=12` | 0.0535714286 | 0.1929803081 | 0.1394088796 | 0.0000000000 |
| `unk:a=3/14:b=2/7:n=28` | 0.0366840180 | 0.2185318683 | 0.1818478503 | 0.0000000000 |
| `unk:a=1/9:b=7/18:n=8` | 0.0297880674 | 0.1558599773 | 0.1260719099 | 0.0000000000 |
| `unk:a=1/9:b=7/18:n=12` | 0.0452081698 | 0.1818105979 | 0.1366024280 | 0.0000000000 |
| `unk:a=1/9:b=7/18:n=24` | 0.0333213001 | 0.2133724389 | 0.1800511388 | 0.0000000000 |
| `unk:a=1/11:b=2/13:n=9` | 0.0218361948 | 0.1107687220 | 0.0889325272 | 0.0000000000 |
| `unk:a=1/11:b=2/13:n=12` | 0.0476161570 | 0.1211776474 | 0.0735614904 | 0.0000000000 |
| `unk:a=1/11:b=2/13:n=36` | 0.0370882400 | 0.1604141255 | 0.1233258855 | 0.0000000000 |

- $R(B)-R(B,C)$ が、$C$ が現在の面の後で足す分である（M7 の4。全域の族の $n\le2$ では0）。
- $R(B,C)-R(B,V,C)$ は、全ての条件で厳密に0である（M9。`state_risk_equals_full_history`）。
- $R(B)-R(B,V)$ は、条件ごとの値で、一般の命題にしない。

### 5.5 log risk（bits、表示用の小数）

| 条件 | `face` | `count` | `run` | `markov_2` | `markov_3` | `markov_8` | `BV` | 列の全体 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `unk:a=0:b=1/2:n=1` | 1.000000 | 1.000000 | 1.000000 | — | — | — | 1.000000 | 1.000000 |
| `unk:a=0:b=1/2:n=2` | 1.000000 | 1.000000 | 1.000000 | 1.000000 | — | — | 1.000000 | 1.000000 |
| `unk:a=0:b=1/2:n=3` | 1.000000 | 0.918296 | 0.959148 | 1.000000 | 0.918296 | — | 0.918296 | 0.918296 |
| `unk:a=0:b=1/2:n=4` | 1.000000 | 0.905639 | 0.948120 | 1.000000 | 0.918296 | — | 0.770426 | 0.770426 |
| `unk:a=0:b=1/2:n=5` | 1.000000 | 0.908695 | 0.943605 | 1.000000 | 0.918296 | — | 0.827364 | 0.668704 |
| `unk:a=0:b=1/2:n=6` | 1.000000 | 0.909263 | 0.941323 | 1.000000 | 0.918296 | — | 0.797323 | 0.573173 |
| `unk:a=0:b=1/2:n=7` | 1.000000 | 0.910365 | 0.940012 | 1.000000 | 0.918296 | — | 0.782022 | 0.516030 |
| `unk:a=0:b=1/2:n=8` | 1.000000 | 0.920920 | 0.939190 | 1.000000 | 0.918296 | 0.453640 | 0.811237 | 0.453640 |
| `unk:a=0:b=1/2:n=12` | 1.000000 | 0.929895 | 0.937766 | 1.000000 | 0.918296 | 0.453640 | 0.822259 | 0.322628 |
| `unk:a=0:b=1/2:n=16` | 1.000000 | 0.939493 | 0.937292 | 1.000000 | 0.918296 | 0.453640 | 0.815750 | 0.248396 |
| `unk:a=1/5:b=2/5:n=10` | 0.970951 | 0.964266 | 0.705170 | 0.707576 | 0.698199 | 0.400470 | 0.839560 | 0.345400 |
| `unk:a=1/10:b=1/8:n=10` | 0.769193 | 0.913669 | 0.222992 | 0.673582 | 0.536811 | 0.222992 | 0.754952 | 0.222992 |
| `unk:a=0:b=1/4:n=10` | 0.811278 | 0.906464 | 0.646939 | 0.688722 | 0.688722 | 0.441080 | 0.639222 | 0.368490 |
| `unk:a=1/4:b=1/2:n=10` | 0.811278 | 0.935556 | 0.688722 | 0.688722 | 0.688722 | 0.441080 | 0.639222 | 0.368490 |
| `unk:a=1/5:b=3/10:n=9` | 1.000000 | 0.891968 | 0.460964 | 0.468996 | 0.452933 | 0.364893 | 0.800000 | 0.336838 |
| `unk:a=0:b=1/2:n=30` | 1.000000 | 0.950491 | 0.936872 | 1.000000 | 0.918296 | 0.453640 | 0.865628 | 0.137693 |
| `unk:a=0:b=1/2:n=34` | 1.000000 | 0.960260 | 0.936836 | 1.000000 | 0.918296 | 0.453640 | 0.874117 | 0.121355 |
| `unk:a=1/7:b=3/7:n=6` | 0.985228 | 0.957297 | 0.842089 | 0.849921 | 0.841339 | — | 0.876482 | 0.541812 |
| `unk:a=1/7:b=3/7:n=11` | 0.985228 | 0.932457 | 0.842089 | 0.849921 | 0.841339 | 0.422918 | 0.857754 | 0.323926 |
| `unk:a=1/7:b=3/7:n=20` | 0.985228 | 0.949206 | 0.842089 | 0.849921 | 0.841339 | 0.422918 | 0.869770 | 0.193071 |
| `unk:a=2/9:b=4/9:n=6` | 0.918296 | 0.918574 | 0.714943 | 0.715156 | 0.714089 | — | 0.721094 | 0.544177 |
| `unk:a=2/9:b=4/9:n=11` | 0.918296 | 0.936158 | 0.714943 | 0.715156 | 0.714089 | 0.427746 | 0.756576 | 0.324446 |
| `unk:a=2/9:b=4/9:n=20` | 0.918296 | 0.932100 | 0.714943 | 0.715156 | 0.714089 | 0.427746 | 0.794224 | 0.193795 |
| `unk:a=0:b=3/11:n=7` | 0.845351 | 0.871813 | 0.679933 | 0.720079 | 0.714938 | — | 0.676371 | 0.491583 |
| `unk:a=0:b=3/11:n=12` | 0.845351 | 0.916247 | 0.675815 | 0.720079 | 0.714938 | 0.435493 | 0.688159 | 0.314552 |
| `unk:a=0:b=3/11:n=22` | 0.845351 | 0.933267 | 0.674435 | 0.720079 | 0.714938 | 0.435493 | 0.697240 | 0.184201 |
| `unk:a=3/13:b=1/2:n=7` | 0.840359 | 0.923842 | 0.713737 | 0.713777 | 0.709873 | — | 0.669920 | 0.491807 |
| `unk:a=3/13:b=1/2:n=12` | 0.840359 | 0.938954 | 0.713737 | 0.713777 | 0.709873 | 0.435509 | 0.684996 | 0.314379 |
| `unk:a=3/13:b=1/2:n=22` | 0.840359 | 0.948851 | 0.713737 | 0.713777 | 0.709873 | 0.435509 | 0.689578 | 0.183057 |
| `unk:a=3/14:b=2/7:n=8` | 1.000000 | 0.946079 | 0.367265 | 0.371232 | 0.363298 | 0.310608 | 0.857143 | 0.310608 |
| `unk:a=3/14:b=2/7:n=12` | 1.000000 | 0.914698 | 0.367265 | 0.371232 | 0.363298 | 0.310608 | 0.785714 | 0.272929 |
| `unk:a=3/14:b=2/7:n=28` | 1.000000 | 0.946897 | 0.367265 | 0.371232 | 0.363298 | 0.310608 | 0.882588 | 0.148023 |
| `unk:a=1/9:b=7/18:n=8` | 1.000000 | 0.942675 | 0.846033 | 0.852405 | 0.850394 | 0.414476 | 0.885230 | 0.414476 |
| `unk:a=1/9:b=7/18:n=12` | 1.000000 | 0.940284 | 0.846033 | 0.852405 | 0.850394 | 0.414476 | 0.848371 | 0.301658 |
| `unk:a=1/9:b=7/18:n=24` | 1.000000 | 0.957411 | 0.846033 | 0.852405 | 0.850394 | 0.414476 | 0.893238 | 0.165619 |
| `unk:a=1/11:b=2/13:n=9` | 0.802859 | 0.998252 | 0.394670 | 0.686334 | 0.509867 | 0.337394 | 0.692596 | 0.318189 |
| `unk:a=1/11:b=2/13:n=12` | 0.802859 | 0.967642 | 0.394670 | 0.686334 | 0.509867 | 0.337394 | 0.599569 | 0.271801 |
| `unk:a=1/11:b=2/13:n=36` | 0.802859 | 0.967589 | 0.394670 | 0.686334 | 0.509867 | 0.337394 | 0.654615 | 0.108953 |

log riskの小数は、浮動小数点で計算した表示用の値である。狭義の改善は、Brier riskの差の厳密な比較で判定する（P0）。

### 5.6 全域の族の $R_H(k)$

`unk:a=0:b=1/2:n=34` の `risk_by_length` から写した。$R_H(k)$ は $k$ について増えない（`full_history_risk_nonincreasing`）。$R_H(1)=R_H(2)=\frac14$ で、狭義に減るとは限らない。

| $k$ | $R_H(k)$ | 小数 | $k$ | $R_H(k)$ | 小数 |
| ---: | --- | ---: | ---: | --- | ---: |
| 0 | $\frac{1}{4}$ | 0.2500000000 | 18 | $\frac{85266778573}{1759188105675}$ | 0.0484693924 |
| 1 | $\frac{1}{4}$ | 0.2500000000 | 19 | （長い） | 0.0459479618 |
| 2 | $\frac{1}{4}$ | 0.2500000000 | 20 | （長い） | 0.0437747620 |
| 3 | $\frac{2}{9}$ | 0.2222222222 | 21 | （長い） | 0.0423919014 |
| 4 | $\frac{3}{16}$ | 0.1875000000 | 22 | （長い） | 0.0398885224 |
| 5 | $\frac{31}{200}$ | 0.1550000000 | 23 | （長い） | 0.0381246320 |
| 6 | $\frac{973}{7200}$ | 0.1351388889 | 24 | （長い） | 0.0368693382 |
| 7 | $\frac{1301}{11025}$ | 0.1180045351 | 25 | （長い） | 0.0356856194 |
| 8 | $\frac{24223}{235200}$ | 0.1029889456 | 26 | （長い） | 0.0337827127 |
| 9 | $\frac{288133}{3048192}$ | 0.0945258698 | 27 | （長い） | 0.0328118867 |
| 10 | $\frac{32398571}{381024000}$ | 0.0850302632 | 28 | （長い） | 0.0316953361 |
| 11 | $\frac{1783782013}{23051952000}$ | 0.0773809529 | 29 | （長い） | 0.0305942563 |
| 12 | $\frac{10054769}{139708800}$ | 0.0719694751 | 30 | （長い） | 0.0295944214 |
| 13 | $\frac{18759407}{281080800}$ | 0.0667402647 | 31 | （長い） | 0.0286439560 |
| 14 | $\frac{4429770743}{72721224576}$ | 0.0609144135 | 32 | （長い） | 0.0276703262 |
| 15 | $\frac{37937776049}{649296648000}$ | 0.0584290342 | 33 | （長い） | 0.0270787841 |
| 16 | $\frac{9480489479}{173145772800}$ | 0.0547543802 | 34 | （長い） | 0.0259498973 |
| 17 | $\frac{161271538409}{3127445521200}$ | 0.0515665380 |  |  |  |

証明した上界 $\frac{3\log_2(k+1)}{4(k+1)}$ は、$k=34$ で約0.110 で（この小数は、ここでだけ使う概算である）、表の値の約0.026 よりかなり大きい。減る速さは証明していない。

## 6. 負の対照

独立な公平コインでは、$x_n$ は $x_0..x_{n-1}$ と独立である。観測した列のどの関数 $G$ についても $P(x_n=1\mid G)=\frac12$、$R(G)=\frac14$、log riskは1 bitで、どの特徴を足しても改善は0である（M10）。

解析に加えて、全列挙で確かめる。長さ $n$ の全ての列 $2^n$ 個と、次の一回2通り、合わせて $2^{n+1}$ 個の同じ重みの原子を数え、区分ごとに、次が表の原子がちょうど半分であることを、整数で確かめる。

- 特徴は、任意の二値列に対して値が決まる関数にする。$C_n$ は、族に入らない列を $\mathrm{invalid}$ という一つの値に写す。`BC` と `BVC` の区分は、$\mathrm{invalid}$ の列を、$B$（または $(B,V)$）ごとに一つにまとめる。
- 条件に合わない列を捨てない。原子の数が $2^{n+1}$ であること、$\mathrm{invalid}$ の区分にも原子が入っていて、そこでも確率がちょうど $\frac12$ であることを、出力に残す。
- 特徴の関数は、列と、既知の $a$、$b$ だけを引数にとる。$x_n$ を渡す引数を持たない。testでは、特徴に $x_n$ を混ぜた版を作ると `every_bucket_exactly_half` が `false` になることも確かめる。
- $\mathrm{invalid}$ の列の数が $2^n-N_{a,b}(n)$ であること（`invalid_count_matches_formula`）と、全域の族では、$C_n$ が valid であることと反転の列が balanced であることが、$2^n$ 個の列の全部で一致すること（`valid_iff_balanced`。全ての窓を調べる）を、あわせて確かめる。

登録した6件の結果（実装A）。対象の基準は、`face`、`count`、`count_face`、`run`、`markov_k`、`BV`、`BC`、`BVC`、`full_history` である。

| 条件 | 区分 | 原子の数 | $\mathrm{invalid}$ の列の数 | valid の列の数 | 区分の数 | 全ての基準のBrier risk |
| --- | --- | ---: | ---: | ---: | --- | --- |
| `iid-unk:a=0:b=1/2:n=8` | 探索 | 512 | 148 | 108 | `face` 2、`count` 9、`count_face` 16、`run` 16、`BV` 40、`BC` 110、`BVC` 140、`full_history` 256 | $\frac{1}{4}$ |
| `iid-unk:a=1/5:b=2/5:n=8` | 探索 | 512 | 198 | 58 | `face` 2、`count` 9、`count_face` 16、`run` 16、`BV` 40、`BC` 60、`BVC` 98、`full_history` 256 | $\frac{1}{4}$ |
| `iid-unk:a=0:b=1/2:n=12` | validation | 8192 | 3740 | 356 | `face` 2、`count` 13、`count_face` 24、`run` 24、`BV` 84、`BC` 358、`BVC` 432、`full_history` 4096 | $\frac{1}{4}$ |
| `iid-unk:a=0:b=1/2:n=13` | validation | 16384 | 7744 | 448 | `face` 2、`count` 14、`count_face` 26、`run` 26、`BV` 98、`BC` 450、`BVC` 538、`full_history` 8192 | $\frac{1}{4}$ |
| `iid-unk:a=1/7:b=3/7:n=10` | validation | 2048 | 878 | 146 | `face` 2、`count` 11、`count_face` 20、`run` 20、`BV` 60、`BC` 148、`BVC` 206、`full_history` 1024 | $\frac{1}{4}$ |
| `iid-unk:a=3/14:b=2/7:n=10` | validation | 2048 | 984 | 40 | `face` 2、`count` 11、`count_face` 20、`run` 20、`BV` 60、`BC` 42、`BVC` 100、`full_history` 1024 | $\frac{1}{4}$ |

6件とも、適用する check は全て `true` である（`valid_iff_balanced` は、全域の族の3件に適用する）。

負の対照の出力は、valid な列の集合だけで決まる。区間が違っても、valid な列の集合が同じなら、同じ数になる。この層は、特徴に次の一回が混ざっていないことの検査として働くが、区間ごとに新しい数が出るとは限らない。

## 7. 反証の探索が示した境界と、停止理由との整合

[反証の探索](../tasks/nuts-refutation-search-20261125/refutation-search.md)の4節が示した境界と、この定理の扱いは、次のとおりである。

| 境界 | この定理での扱い |
| --- | --- |
| B1 交換可能な族では、個数で尽きる | この族は交換可能でない（全域の族の長さ5で、`01010` の確率は $\frac1{16}$、`00011` は $\frac1{24}$、`00010` は0）。個数の基準は、値を並べて報告する（5節） |
| B2 既知の一次のMarkov連鎖では、現在の面で尽きる | この族はMarkov連鎖でない。全域の族では、現在の面も直近2個も情報を持たないのに、列の全体のriskは0へ向かう（M6、M7） |
| B3 独立なコインでは、何も足さない | M10。全ての区分で $\frac12$ になることを全列挙で確かめる（6節） |
| B4 どの特徴も、列の全体を使う予測を超えない | M11 を命題と check にした。$(B,C)$ は列の別の書き方である |
| B5 公平な分割が一つあることは、未来の候補を除かない | Alonの定理を使わない。使うのは、法則が全ての窓について保証する公平さである（M1） |

8月31日の最終停止判定（`tasks/goal-stop-after-design-gate-20260831.md`）は維持する。止めた枝の計画（4次元の実験）は再開しない。六つの停止理由は、この定理の制約として使う。

| 停止理由 | この定理での扱い |
| --- | --- |
| 1・2 既存の理論にある | 命題ごとに土台の定理を挙げた（2節、3節）。候補の領域は、回転で作る語と区間の対応（式 2.1.10、2.1.11）を、傾きについて束ねたものである。状態の数は balanced な語の数え上げ、最小性は causal state の理論の言う最小の十分統計量に当たる。この定理は既存の定理の系であり、新規性を主張しない |
| 3 入れた条件の結果である | 今回入れた条件は、傾きと最初の位置を一様に選ぶことである。事後分布が一様であることも、全域の族の $\frac14$ という値も、その帰結である。作り方しだいの分解になる両必須の形は入れない |
| 4 通常の特徴に勝てなかった | 個数、現在の面、連の長さ、直近 $k$ 個と並べて報告した（5節）。連の長さの基準と同点になる条件があること（$(\frac1{10},\frac18)$、$n=10$）を、表から省かない。$(B,C)$ は列の別の書き方で、Necklaceならではの優位は主張しない |
| 5 公平な分割の存在は候補を除かない | Alonの定理を予測の根拠に使わない。使うのは、法則が全ての窓について保証する公平さである |
| 6 完全な予測状態を超えない | M11 で、列の全体を使う予測との差が0であることを命題にし、check にした |

## 8. 機械検証

### 8.1 条件の区別

| 区分 | 条件 | 件数 |
| --- | --- | ---: |
| 探索 | 特徴と基準の定義を固定するまでに使った条件のうち、登録したもの（未知回転15、負の対照2） | 17 |
| validation | Design Contract の9.2節で、計算する前に固定した条件（未知回転23、負の対照4） | 27 |
| 未調整holdout | 封印の後に、封印から決まる種で選ぶ条件 | 22 |

- 登録した44件（探索とvalidation）は [`registered-request.json`](../tasks/unknown-rotation-nuts-theorem-20261125/checks/registered-request.json) にある。artifact は、この入力に対する実装Aの出力である。
- validation の27件は、設計と提案の段階では計算していない（Design Contract の9.2節と、二つの提案の10節の記載による。関連する開示は下にある）。実装Aでは、実装とtestが出来上がった後に、登録した44件の全体を `write-artifact` に通す形で、初めて計算した。44件の全てで、`false` の check は無かった（`true` が 811、`"not_applicable"` が 93、`false` が 0）。条件の入れ替えも、check の変更もしていない。
- **設計と提案の段階で計算された条件.** どれもProjectの外の試作による計算で、証拠には数えない。範囲は、Design Contract の9.1節と15節、提案Aの10節、提案Bの10節に列挙してある。要点は次のとおりである。
  - 設計: 全域の族の $n\le16$、$(\frac15,\frac25)$、$(0,\frac14)$、$(\frac15,\frac3{10})$ の $n\le12$、$(\frac1{10},\frac18)$ の $n\le14$、$(\frac14,\frac12)$ の $n\le10$ など、探索の区間。列の法則だけ、状態を分ける未来の長さだけ、負の対照だけを見た区間。計算の時間だけを見た $(\frac1{1000},\frac{499}{1000})$ の $n=24,32,40$。閉じた式だけの確認として、分母が60以下の全ての区間で、$\kappa_1$ と $\kappa_2$ が $\frac12$ になるかどうか（validation の区間と、封印の後の候補の区間を含む。riskも状態の数も計算していない）。check `lag_independence_matches_theorem` については、候補での結果が前もって分かっている。
  - 提案A: 探索の17件と、登録にも候補にも無い4063件（分母が20以下の区間の掃引、分母が41、43、82、400、1000 の区間など）。
  - 提案B: 探索の17件、照合点、登録にも候補にも無い条件（分母12以下の区間のうち validation の三つを除いた69個の掃引、分母が41、50、82、1000 の区間など）。
- **提案の段階で見えた数（開示）.** 採用案の同じ名前の節による。
  - 二人の提案者は、時間を測るために、族 $(\frac1{1000},\frac{499}{1000})$ を計算した。この族は、到達可能な列の集合が全域の族と同じである。負の対照の $n=13$ と $n=15$ の、$\mathrm{invalid}$ の数（7,744 と 32,076）は、validation の `iid-unk:a=0:b=1/2:n=13` と、封印の後の候補の `iid-unk:a=0:b=1/2:n=15` が出すはずの数と同じになる。未知回転の $n=40$ の列の数（12,980）も、全域の族の式の値と同じである。どれも、M2 の式から決まる数で、条件そのものの出力ではない。
  - 提案Bは、長さ15の全ての二値列で、balanced の判定だけを一度実行した。
  - validation の27件と、封印の後の候補は、二人とも、一件も計算していない（二人の報告による）。
  - holdoutの22件は、互いに独立な22個の確認ではない。同じ区間が、小さい $n$ の層と大きい $n$ の層の両方で選ばれると、小さいほうの `risk_by_length` は、大きいほうの先頭の部分と同じ値になる。`unk-full` の二件も同じである。
- **実装Aの作成とtestで計算した条件.** 次の四つである。
  - 登録した44件（上のとおり。全体を通す形でだけ計算した）。登録した探索の17件は、照合点として、開発の最初と test の中でも計算した。
  - 採用案の照合点の三件と、二つの提案が期待値として挙げた条件のうち、封印の前の照合の条件でないもの（$(\frac14,\frac12)$ の $n=3$、$(\frac1{41},\frac2{41})$ の $n=5$、$(\frac1{41},\frac{39}{82})$ の $n=2$、$(\frac{99}{400},\frac{101}{400})$ の $n=3$）。
  - test の中の小さい条件: 全域の族の $n\le9$ と $n=13$（未知回転）、$n\le9$（負の対照）。$(\frac15,\frac25)$、$(\frac1{10},\frac18)$、$(0,\frac14)$、$(\frac14,\frac12)$、$(\frac16,\frac13)$、$(\frac15,\frac3{10})$ の $n\le9$。$(\frac38,\frac25)$ の $n\le7$。$(\frac1{100},\frac1{50})$ の長さ7までの列の法則と、$n=5$ の負の対照。$(\frac1{41},\frac2{41})$ の $n=5$ の負の対照。$(\frac13,\frac12)$ と $(\frac1{100},\frac1{50})$ の特徴だけ（$n\le8$ の全ての二値列）。どれも、登録した validation の条件にも、封印の後の候補にも、封印の前の照合の条件にも無い。
  - `select-holdout` は、でたらめな種二つ（`0` を64個、`f` を64個）と、test の中の種一つで実行したが、選ばれた条件は計算していない。候補は、ラベルを並べて数えただけである。
  - 封印の前の照合の条件（`checks/conformance-request.json` の九件と、`checks/conformance-notfound-request.json` の一件）は、Commander が二つの実装を突き合わせるためのもので、実装Aの作成とtestでは、その出力を計算していない。計算の時間を見るための代わりの条件も、計算していない。開示が一つある。test の初めの版は、照合の条件のうち二件と同じ区間 $(\frac1{41},\frac2{41})$ について、長さ7までの列の法則、$n\le8$ の全ての二値列の特徴、$n\le15$ の列の数の式の値を計算していた。条件の出力（risk、表、区分の数）は計算しておらず、途中の値も残していない。その後、この区間を、上に挙げた $n=5$ の二件を除いて、test から外した（[引き渡しの報告](../tasks/unknown-rotation-nuts-theorem-20261125/handoffs/coder-a.md)に記録がある）。

### 8.2 計算の方法

- 同じ量を二通りに計算し、実装の中で厳密に照合する。方法E（定義からの全列挙）は、$(\alpha,\Phi)$ の長方形 $[a,b]\times[0,1]$ から始めて、列を一枚ずつ伸ばす。定義 $x_t=\mathbf 1\{\mathrm{frac}(\Phi+t\alpha)\ge\frac12\}$ だけを使い、M0 の書き換えは使わない。方法F（閉じた式と、別の計算）は、列の数の式（M2）、多角形を使わない Farey の分点の上の台形則（M4）、$\kappa_\ell$ と $R(\mathrm{face})$ と二次のモーメントの式（M5、M6、M8）、全域の族の定数（M5、M6）、点の法則 $\frac12w_+(a+b)$（M12）である。出力するrisk、表、$R_H(k)$ は方法Eの値で、方法Fとの一致は `checks` に入る。
- 数は、整数と既約分数だけで持つ。無理数は出ない。浮動小数点は、証拠になる値にも並べ替えにも使わない。実装Aの、正規のJSONを書く関数は、整数と分数のほかの数を受け取ると止まる。
- 特徴の関数は、観測した列と、既知の $a$、$b$ だけを引数にとる。$x_n$、$\alpha$、$\Phi$ を渡す引数を持たない。
- 二つの実装は、計算の進め方を変えてある（採用案の「計算の進め方」）。実装Aは、定義そのものではない進め方を使う。部分を、その内側を通る直線だけで分けて、内点で定義を評価してコインを決める進め方。列の傾きの範囲の外の分点を飛ばす台形則。二点ごとの傾きの式による支えの切れ目。ほかの全部の状態と分布が違うと分かった状態を、それ以上伸ばさない未来の長さの探し方。それぞれ、小さい条件で、定義どおりの計算（全ての帯で切る、分点を飛ばさない、区切りの間の中点で調べる、全部の状態を伸ばす）と一致することを、test で確かめる。
- check を適用するかどうかは、ラベルではなく値で決める。適用しない check は `"not_applicable"` と出す（全域の族だけの三つ、$n>12$ の `future_laws_separate_states`、全域の族でない負の対照の `valid_iff_balanced`）。
- 状態を分ける未来の長さは、$n\le12$ のときだけ、$h=1,2,\dots,96$ の順に探す。比べるのは、コインの列の条件付き分布である（反転の列ではない。全部のコインを反転して写り合う二つの状態も、別の状態として比べる）。

### 8.3 再計算のコマンド

```bash
python3 -m unittest -v tests/test_unknown_rotation_nuts_theorem.py
python3 -I experiments/unknown_rotation_nuts_theorem.py check-artifact \
  --request tasks/unknown-rotation-nuts-theorem-20261125/checks/registered-request.json \
  --path results/unknown_rotation_nuts_theorem_exact.json
node --test tests/unknown_rotation_nuts_theorem_node.test.mjs
node experiments/unknown_rotation_nuts_theorem.mjs run \
  --request tasks/unknown-rotation-nuts-theorem-20261125/checks/registered-request.json
```

- 一つ目は実装Aのtest（64件）である。群は、照合点、数、正規のJSON、正常系、境界、不可能な入力、決定性、情報の締切、方法Eと方法Fの素朴な再計算、鏡映、負の対照、check が形だけでないこと、select-holdout、コマンド、進め方の照合、未来の長さ、M7 の3 である。照合点の群は、採用案の三件（`unk:a=0:b=1/2:n=3`、`unk:a=1/5:b=2/5:n=3`、`iid-unk:a=0:b=1/2:n=3`）のバイトと、登録した探索の17件を並べた `results_sha256` を再現する。
- 二つ目は、登録した44件を計算し直して、artifact の `results` と `results_sha256` に一致するかを調べる。
- **二つの実装の一致を確かめる手順.** 四つ目の出力の `results_sha256` を、artifact の `results_sha256` と照合する。実装Aの値は `18a01bd6ea649d50259f1ce55d83aa0578b419563e650e2a494083d042f4915d` である。照合は Commander が行う。一致しない場合は、この文書の冒頭の状態は成り立たない。
- 終了コードは、0（全ての check が `true` か `"not_applicable"`）、1（`false` の check がある。出力は全部書く）、2（入力が不正）である。
- `./scripts/run-checks.sh`（既存の回帰）は変更しない。新しい検査は、上の別のコマンドで実行する。

### 8.4 未調整holdoutの手続き

結果は、この文書には書かない。手続きは Design Contract の9.3節から9.5節と、採用案の「設計の変更」のとおりである。

1. 実装Aと実装B、二つのtest、artifact、この文書、意味対象表、Task Contract、Design Contract、採用案、登録した条件の、11個のファイルのSHA-256を封印する。
2. 種は、封印したハッシュから決める（パスを昇順に並べ、`unknown-rotation-nuts-theorem-holdout-v1\n` の後に各行 `<パス> <sha256>\n` を続けた文字列のSHA-256）。種は封印の内容から一意に決まり、後から検算できる。ただし、封印の前にファイルを変えれば種も変わるので、この方式は、選び直しが無かったことの証明にはならない。
3. 10の層の候補から、`sha256(種 + ":" + ラベル)` が小さい順に、合わせて22件を選ぶ（`select-holdout`）。全域の族の層 `unk-full` の候補は、採用案の変更により、$n\in\{35,\dots,40\}$ の六件である（validation の $n=34$ の出力が、$R_H(0)$ から $R_H(34)$ までを含むためである）。候補は合わせて19,488個、区間は548個で、分母が23、29、31、37の区間は、探索にもvalidationにも無い。
4. 合格条件は、封印したファイルが変わっていないこと、二つの実装の `select-holdout` の出力が、封印のときも開封のときもバイトで一致すること、22件の全てで二つの実装が終了コード0で終わり `false` の check が無く、`"not_applicable"` が適用の条件どおりであること、二つの実装の `results_sha256` が一致すること、である。一件でも満たさない場合は、不合格として記録し、条件、合格条件、封印したファイルは変えない。
5. 狭義の改善の向きは、定理が条件を与える比較（`strict_over_face_matches_theorem`）だけを合格条件に入れる。個数、連の長さ、`markov_k`、`BV` との差は、値を記録するだけで、合否に使わない。
6. holdoutは、証明した式を別の条件で厳密に計算し直すもので、統計的な再現ではない。確かめるのは、実装の誤りと、命題の条件の書き誤りが無いことである。二つの実装は同じ設計と同じ照合点を読んで書かれるので、設計の読み違いは、二つの一致では見つからない。その部分は、Reviewerの独立の導き直しが受け持つ。計算で確かめる方法が無い命題（M3 の2、M8 の1、M12 の2と3）と、check に無い M7 の3 も、同じである。
7. 事前登録は `results/unknown_rotation_nuts_theorem_holdout_preregistration.json`、結果は `results/unknown_rotation_nuts_theorem_holdout_result.json` に、Commander が書く。

## 9. 証明していないこと、主張しないこと

証明していないこと:

- $R_H(n)$ が減る速さ（証明するのは $\frac{3\log_2(n+1)}{4(n+1)}$ の上界だけ）と、狭義に減ること。
- 個数、個数と現在の面、連の長さ、$(B,V)$ の基準に対する一般の命題（条件ごとの値だけを報告する）。
- 状態の数を、到達可能な列の数より減らす圧縮（まとめられる列は一つも無い）。
- 状態を分ける未来の長さの一般の式（計算で確かめるのは $n\le12$ だけ。探す範囲の96は見立てである）と、支えの切れ目の数の上界。
- 回転数を知っている観測者との差の厳密な値（不等式だけ）。区間を縮める極限の、$n$ について一様な収束（成り立たない）。
- $V$ と $C$ の両方が必要な形。Necklace Splitting の定理の公平な分割から $C$ を導くこと。半分の窓による指紋との対応。
- 端が無理数の区間、一様でない選び方、六値のサイコロ、未来の区間のrisk、現実の列、仮想収束点の一般形。
- 選択収束の極限の、計算による確認（確かめるのは二次のモーメントの式だけ）。$\alpha$ が無理数なら全ての $\Phi$ で収束する、という強い形（引用に依るので、命題に入れない）。
- M7 の3 の不等式の、check による確認（check には無い。test の十分条件で確かめるのは、探索の条件だけである）。

主張しないこと:

- 独立なコインと区別できない族だということ（全域の族も、四枚で区別できる）。
- Necklaceならではの優位、固有性、新規性。
- 独立なコインの次の一回を $\frac12$ より良く当てること。列の全体を使う予測を上回ること。
- 偶然が残る族だということ（偶然は傾きと最初の位置だけにある）。過去が未来を因果的に変えること。
- 全ての計算可能な選び方に耐えるランダムさ。
- 「水位」と「傾き」が因果的な力であること。どちらも、未来の確率が同じになる過去をまとめるための、予測のための量である。
- 止めた枝の計画（4次元の実験）の再開、またはその結果の書き換え。
- ナッツ予想の全体が証明済みであること、統合形の六項目の全部を満たすこと（本人の判断に残す）。
- 現実の列が、この族に近いかどうか。
