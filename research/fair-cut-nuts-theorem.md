# 公平切断形ナッツ定理

状態: 解析の証明と、登録した条件での二つの実装の一致まで（二つの実装の一致は、Commander が照合する）  
意味対象表: [`referent-table-fair-cut-nuts-theorem-20261125.md`](../referent-table-fair-cut-nuts-theorem-20261125.md)（v2）、[`referent-table-band-nuts-theorem-20261125.md`](../referent-table-band-nuts-theorem-20261125.md)  
契約: [Task Contract](../tasks/fair-cut-nuts-theorem-20261125/task-contract.md)、[Design Contract](../tasks/fair-cut-nuts-theorem-20261125/design-contract.md)、[採用案](../tasks/fair-cut-nuts-theorem-20261125/adopted-proposal.md)  
実装A: [`experiments/fair_cut_nuts_theorem.py`](../experiments/fair_cut_nuts_theorem.py)、[`tests/test_fair_cut_nuts_theorem.py`](../tests/test_fair_cut_nuts_theorem.py)  
実装B: `experiments/fair_cut_nuts_theorem.mjs`、`tests/fair_cut_nuts_theorem_node.test.mjs`  
登録した条件: [`registered-request.json`](../tasks/fair-cut-nuts-theorem-20261125/checks/registered-request.json)  
登録した条件の結果: [`results/fair_cut_nuts_theorem_exact.json`](../results/fair_cut_nuts_theorem_exact.json)  
未調整holdoutの事前登録と結果: `results/fair_cut_nuts_theorem_holdout_preregistration.json`、`results/fair_cut_nuts_theorem_holdout_result.json`  
既存研究との対応: [今回足す行](../tasks/fair-cut-nuts-theorem-20261125/literature/claims.md)、[偏差帯形の対応表](../tasks/band-nuts-theorem-20261125/literature/claims.md)、[未知回転形の対応表](../tasks/unknown-rotation-nuts-theorem-20261125/literature/claims.md)

この文書は、封印するファイルの一つである。封印の後に行う未調整holdoutと、Reviewerの評価の結果は、この文書には書かない。二つの実装の一致は、8節の手順で確かめる。

**名前について.** 「公平切断形ナッツ定理」という名前は、ナッツ予想の統合形（`harness/EVALUATION.md` の六項目）の合格を意味しない。統合形が証明済みである族は、周期ネックレスの族のままである。この定理が示すのは、回転コイン族で、観測した列を二人で分ける全ての切り方の偏りの値を並べた特徴が、情報を落とした基準を上回る条件と、上回らない条件である。六項目との対応は4節に書く。項目2は条件つきで、項目3は文言では満たさない。この文書は、統合形の全体についての判定を下さない。

以下、[偏差帯形ナッツ定理](band-nuts-theorem.md)を「前の定理」と呼ぶ。

## 1. 結論

最初に、この定理の境界を九つ書く。

1. この定理は、既存の理論（回転で作る列の理論、二人・二色の Necklace Splitting の初等的な議論、入れ子の情報と proper score）の系である。固有性と新規性を主張しない。Necklaceならではの優位も主張しない。
2. 特徴 $D_n$ は $h$ 個の数の組で、低い次元の要約ではない。$h$ 枚離れた二枚の差の並びと同じ情報である（F1 の3）。ネックレスの言葉を使わずに書ける、通常の特徴である。族の中では、すき間の条件のもとで、$D_n$ は観測した列の別の書き方であり、状態の数は減らない（F5）。
3. 予測の力の出どころは、回転という法則である。Necklace Splitting の定理（公平な分け方があること）からは、予測の力は出ない。補題（F3）の証明は、その定理を使わない。
4. 定理が出した答えは、「公平な切れ目の存在でも、位置でも、数でもなく、全ての切り方の偏りの値が、未来を絞る」である。公平な切れ目の位置だけ（$Z_n$、$s^*$）では、現在の面に何も足さない条件がある。特徴が定数でない登録した77件のうち、$(B,Z_n)$ は5件、$(B,s^*)$ は22件で、現在の面だけの基準と同じriskだった（5.6節）。
5. すき間の条件を満たさない観測の数がある。そのような $n$ では、$D_n$ だけでは列が決まらない。$h\alpha$ が整数になる条件では、特徴は定数で、何も運ばない（F2、F4 の5、F7 の1）。登録した回転の88件のうち、すき間の条件を満たすのは60件、満たさないのは28件で、そのうち11件は特徴が定数である（5.1節）。
6. $R(B,D_n)$ は、$n$ について単調でない。観測が増えるほど絞れる、とは言えない。$\alpha=(3-\sqrt5)/2$ では、$n=8$ のriskが $47-21\sqrt5\approx0.0426$ なのに、$n=10$ は $23-\frac{41}{4}\sqrt5\approx0.0803$、$n=16$ は $-\frac{1501}{71}+\frac{673}{71}\sqrt5\approx0.0546$ である（5.2節）。特徴が、観測の数に合わせて作り直されるためである（$h$ が変わると、$D_{n+2}$ は $D_n$ の細分にならない）。
7. 特徴を足した予測と、列の全体を使う予測との差は0以上である。上回ることは無い（F7 の4）。長いすき間の数が4以上の登録した22件では、$(B,D_n)$ は、全部で、列の全体を使う予測より狭義に悪かった。三つ組 $(B,V,D_n)$ が列の全体と同じriskになったのは、そのうち1件だけである（5.4節）。
8. 偶然は、最初の位置 $\Phi$ だけにある。過去が未来を変える効果は無い。予測の改善は全て、過去が最初の位置を教えることによる。
9. $(B,V)$ の後で $D_n$ が狭義に足すこと（正準定義の N2 の式の形）は、命題にしていない。足す分が0の条件がある。登録した条件では21件で、そのうち10件は、特徴が定数でない条件である（5.5節）。

そのうえで、次を証明する。生成の法則（$\alpha$）を知っている観測者についての命題で、予測は真の法則のもとでの条件付き確率である。

> **公平切断形ナッツ定理（回転コイン族 $\mathcal R_\alpha$、観測の数 $n=2h$）**
> $0<\alpha<\frac12$、$\beta=2\alpha$ とし、$\Phi$ を $[0,1)$ から一様に選んで $x_t=\mathbf 1\{\mathrm{frac}(\Phi+t\alpha)\ge\frac12\}$ とする。$x_0,\dots,x_{n-1}$ を観測した直後に、半分の窓 $[s,s+h)$ の偏り $d(s)$（窓の中の表の数から、窓の外の表の数を引いた値）を並べた $D_n=(d(0),\dots,d(h-1))$ について、次が成り立つ。$\eta_h$ は $h\alpha$ から最も近い整数までの距離、$P_h$ は最初の $h$ 回の区切りの点の集合、$\mu_h$ は $P_h$ のすき間のうち $\eta_h$ より長いものの数である。
>
> 1. $d(s)$ は、二人・二色の Necklace Splitting の証明が0を探す関数である。どの二値列でも、偏りの絶対値が1以下の切れ目がある。$D_n$ と、向かい合う差 $e_s=x_{s+h}-x_s$ の並びは、互いに決まる（F1）。
> 2. $e_s$ は、回転の点 $\mathrm{frac}(\Phi+s\alpha)$ が、長さ $\eta_h$ の二つの弧のどちらに入るかで決まる（F2）。二つの最初の位置が同じ $D_n$ を与え、$D_n$ が全部0でなければ、二つは同じ列を与える。回転数にも最初の位置にも、例外は無い（F3）。
> 3. $D_n$ が全部0になる確率は $\sum_i(g_i-\eta_h)_+$（$g_i$ は $P_h$ のすき間の長さ）で、全部0の列はちょうど $\mu_h$ 個あり、どれも同じ並びを二回繰り返した形である。$D_n$ の値は $2\min(n,q_\beta)-\mu_h+\mathbf 1\{\mu_h\ge1\}$ 種類、$(B,D_n)$ の値は $2\min(n,q_\beta)-\mu_h+2\cdot\mathbf 1\{\mu_h\ge2\}$ 種類である（F4）。
> 4. $D_n$ が到達可能な列と一対一であること、$D_n$ が全未来の分布に十分であること、すき間の条件 $\mu_h=0$ の三つは同値である。現在の面を足した $(B,D_n)$ では、$\mu_h\le2$ と同値である。このとき、違う値は違う未来の分布を与える（F5）。
> 5. $\alpha$ が無理数なら、すき間の条件を満たさない $h$ の密度は0である（F6）。
> 6. $R(B,D_n)\le\beta(1-\beta)$ で、狭義になるのは、$h\alpha$ が整数でないとき、かつそのときに限る。$\mu_h\le2$ なら $R(B,D_n)=R(B,V_n,D_n)=R_H(n)$ で、このとき連の長さの基準に対して狭義に小さいのは、$\mathrm{frac}(1/\beta)\ne0$ かつ $n\ge2\lfloor1/\beta\rfloor+1$ のとき、かつそのときに限る。観測した列のどの関数も、$R_H(n)$ を下回らない（F7）。
> 7. $R_H(n)\le R(B,D_n)\le R(B,Z_n)\le R(B,s^*)\le\beta(1-\beta)$。全てのコインの反転で変わらない特徴（$Z_n$、$s^*$ など）だけを使う予測のriskは、ちょうど $\frac14$ である（F8）。
> 8. $\alpha=1/(4k)$、$n=4k$ のとき、$Z_n$ はちょうど一つの位置で、証明済みの切断指紋に等しい。状態数とriskは、証明済みの周期ネックレス形の値になる（F9）。

独立な公平コインを負の対照にする。独立な公平コインでは、同じ特徴を足しても、次の一回の確率は $\frac12$ のままで、改善は0である（F10）。

仕組みは一つである。$h$ 枚離れた二枚のコインが違う面になるのは、回転の点が、半円の境の手前（または先）の、長さ $\eta_h$ の弧に入ったときだけである。その弧に一度でも入った記録があれば、最初の位置は $\eta_h$ 未満の幅でしか動けず、その幅の中では、観測した $n$ 枚は変わらない。一度も入らなかったとき（偏りが全部0のとき）は、この議論が使えず、列は前半の繰り返しであることしか分からない。

`harness/EVALUATION.md` の「統合形を証明済みとする合格条件」の六項目との対応は、4節に書く。

## 2. 土台にした既存の定理

原文のファイルと行は、[今回の対応表](../tasks/fair-cut-nuts-theorem-20261125/literature/claims.md)と[偏差帯形の対応表](../tasks/band-nuts-theorem-20261125/literature/claims.md)から引く。「今回」のファイルは `tasks/band-nuts-theorem-20261125/literature/sources/` の下、「前回」のファイルは `tasks/nuts-close-reverification-20261124/imozuru/sources/` の下にある。「再掲」は、定理を述べ直している別の文献で確かめたことを表し、原典で確かめたことにはならない。

| 既存の記述 | 使う命題 | 対応表 | ファイル | 行 | 種類 |
| --- | --- | --- | --- | --- | --- |
| 入れ子の情報と proper score（log lossとBrier lossの情報価値） | P0 | — | `research/strong-nuts-information-theorem.md`（定理1、定理2。`harness/MEMORY.md` の M-009） | — | Projectの中の証明 |
| 二色なら、一つの区間を補集合まで少しずつ動かせば、切れ目二つで公平に分けられる（Alon–West の導入の文） | F1 の2 | 今回足す行 | 前回 `alon-west-1986-borsuk-ulam-bisection-necklaces.txt` | 58-60 | 原典 |
| 二色の区間の塗り分けでは、どの割合 $a$ についても、高々二つの切れ目で両方の色から割合 $a$ を取れる。証明は、区間 $[x,x+a]$ の中の色1の量 $g(x)$ が平均の値をとる点を探す（Alon–West の Proposition 4.3） | F1 | 今回足す行 | 同上 | 187-199 | 原典 |
| 回転で作る語では、文字が1であることは、回転の点が一つの区間に入ることと同じである（式2.1.10）。語が現れることは、回転の点が一つの区間に入ることと同じである（式2.1.11） | F0 の1、F2 | 偏差帯形の D節 | 今回 `lothaire-acw-ch2-sturmian-words.txt` | 482-506 | 再掲（教科書の章。文字の一部が欠けて取得されている） |
| 補数について対称で、長さ $n$ の部分語がちょうど $2n$ 種類の二値列は、差の列が無理数のSturm列であるものに限る（Rote） | F0 の1 | 偏差帯形の D節 | 今回 `rote-1994-sequences-subword-complexity-2n.txt` | 635-637 | 原典（著者の公開版） |
| causal state は十分統計量であり、最小である（Shalizi–Crutchfield） | F0 の5、F5（背景） | 偏差帯形の E節 | 前回 `arxiv-cond-mat9907176-computational-mechanics.txt` | 908-910、1048-1054 | 原典 |
| 三距離定理 | F4、F6（背景） | 偏差帯形の D節 | 今回 `arxiv-1612.04906-marklof-strombergsson-three-gap.txt` | 5-7 | 再掲（別証明の論文） |
| Weylの一様分布定理 | F6（背景）。4節の項目1が引く前の定理の R1 | 偏差帯形の C節 | 今回 `tao-254b-notes1-equidistribution.md` | 50、96、102 | 再掲（講義録） |
| 色ごとの個数が人数で割り切れるネックレスには、公平な分割がある（Alon） | F1（背景。予測の根拠に使わない） | 偏差帯形の D節 | 前回 `alon-1987-splitting-necklaces.txt` | 36-37 | 原典 |
| 周期ネックレス形の公平な半分の窓（補題3）と切断指紋の定義 | F9 | — | `research/cyclic-necklace-nuts-theorem.md` | — | Projectの中の証明 |
| 前の定理の R1・R1b（選択収束）、R3（周期ネックレス形との対応）、R4 の補題（有限の未来で状態が分かれる判定）、R5 の6（連の長さの基準） | 4節の項目1、F9、F0 の5 の check、F7 の3 | — | `research/band-nuts-theorem.md`、[正誤表](band-nuts-theorem-errata.md) | — | Projectの中の証明 |

- 既存の記述が述べているのは、公平な切り方があることと、回転で作る語と区間の対応である。偏りの値の全体を、回転で作る列の予測の特徴として使うことは、この文書が足す部分である。これを述べた既存の記述があるかは、探していない（今回の対応表の記載のとおり）。
- 「背景」とした行は、命題の論理に使っていない。F4 と F6 は、引用に依らない初等的な形で証明する。F0 は、前の定理の R0、R2、R4、R5 と同じ内容を、二倍の円ではなく、もとの円で書いたもので、この文書の中で証明し直す。
- 取得できなかった原典は、偏差帯形の対応表の末尾のとおりである（Morse–Hedlund と Coven–Hedlund の本体、Weyl の本体など）。今回、新しく取得した文献は無い。

## 3. 記号、命題と証明

### 3.1 記号

添字は全て0始まり。$\mathrm{frac}(y)=y-\lfloor y\rfloor$。$\lVert y\rVert$ は、$y$ から最も近い整数までの距離である。円周は $[0,1)$ で、足し算は1を法とする。**弧、区間、区画は、全て左端を含み右端を含まない（半開）。** 表の領域は、半開の半円 $[\frac12,1)$ である。情報 $G$ を使う予測を $\pi_G=P(x_n=1\mid G)$、Brier risk を $R(G)=E[\pi_G(1-\pi_G)]$、log risk を $R_{\log}(G)=E[h_2(\pi_G)]$（底2、bits）と書く。$R_H(k)$ は、長さ $k$ の列の全体を使って $x_k$ を予測するBrier riskである。

**回転コイン族 $\mathcal R_\alpha$。** $\alpha\in(0,\frac12)$ は既知、$\Phi\sim\mathrm{Unif}[0,1)$ は未知で、$z_t=\mathrm{frac}(\Phi+t\alpha)$、$x_t=\mathbf 1\{z_t\ge\frac12\}$（$t=0,1,2,\dots$）。観測の数は偶数 $n=2h$（$h\ge1$）に限る。

| 記号 | 定義 |
| --- | --- |
| $\beta$、$q_\alpha$、$q_\beta$ | $\beta=2\alpha\in(0,1)$。$\alpha=p_\alpha/q_\alpha$（既約）のとき、$\beta$ の既約分母が $q_\beta$（$q_\alpha$ が偶数なら $q_\alpha/2$、奇数なら $q_\alpha$）。無理数なら $q_\beta=\infty$。$\beta\in(0,1)$ なので $q_\beta\ge2$ |
| 半円 $H_t$ | $x_t=1$ となる $\Phi$ の集合。$H_t=[\frac12-t\alpha,\ 1-t\alpha)$（1を法とする半開の半円） |
| 区切りの集合 $P_k$ | $P_k=\{\mathrm{frac}(-t\alpha),\ \mathrm{frac}(\frac12-t\alpha):\ 0\le t<k\}$。集合なので、重なる点は一つに数える。$H_t$（$t<k$）の端の全体である。$0$ と $\frac12$ を必ず含み、$\Phi\mapsto\Phi+\frac12$ で変わらない |
| 区画 | $P_k$ の点で円周を区切ってできる半開の区間（隣り合う二点 $p<p'$ に対する $[p,p')$。最後の点からは、1を回って0まで） |
| 半分の窓の表の数 $c(s)$ | $c(s)=\sum_{t=s}^{s+h-1}x_t$（$0\le s\le h$）。全体の表の数は $T=c(0)+c(h)$ |
| 窓の偏り $d(s)$ | $d(s)=2c(s)-T$（窓の中の表の数から、窓の外の表の数を引いた値。$0\le s\le h$） |
| 偏りの並び $D_n$ | $D_n=(d(0),\dots,d(h-1))$。切れ目の特徴 $C_n$ は、この文書では $D_n$ を指す |
| 向かい合う差 $e_s$ | $e_s=x_{s+h}-x_s$（$0\le s<h$） |
| $\omega_h$、$\eta_h$ | $\omega_h=\mathrm{frac}(h\alpha)$、$\eta_h=\lVert h\alpha\rVert=\min(\omega_h,1-\omega_h)\in[0,\frac12]$ |
| 二つの弧 $A_+$、$A_-$ | $\omega_h\le\frac12$ なら $A_+=[\frac12-\eta_h,\frac12)$、$A_-=[1-\eta_h,1)$。$\omega_h>\frac12$ なら $A_+=[0,\eta_h)$、$A_-=[\frac12,\frac12+\eta_h)$。どちらも長さ $\eta_h$ の半開の区間で、0をまたがず、$A_-=A_++\frac12$ |
| すき間 $g_i$、$G_h$ | $P_h$ の隣り合う点の間の長さが $g_i$。最大が $G_h$ |
| 長いすき間の数 $\mu_h$ | $\mu_h=\#\{i:\ g_i>\eta_h\}$（等しいものは数えない） |
| すき間の条件 | $G_h\le\eta_h$。$\mu_h=0$ と同じ |
| $Z_n$、$s^*$、$\Sigma_n$ | $Z_n=\{0\le s<h:\ \lvert d(s)\rvert\le1\}$（$s=h$ は入れない）、$s^*=\min Z_n$、$\Sigma_n=(\mathrm{sgn}\,d(s))_{0\le s<h}$ |
| $B$、$V_n$ | 現在の面 $B=x_{n-1}$。$V_n=(c_{2,0},c_{2,1})$ は、偶数の時刻と奇数の時刻にある表の数（前の定理と同じ） |

- $c(s)$、$d(s)$、$D_n$、$e_s$、$Z_n$、$s^*$、$\Sigma_n$、$V_n$ は、族に入らない列も含めて、任意の二値列 $x_0..x_{n-1}$ に対して値が決まる。回転数を知らなくても計算できる。$\mathrm{invalid}$ という値は置かない。
- $T$ が偶数のとき、$Z_n$ は公平な切れ目（$d(s)=0$）の位置の集合である。$T$ が奇数のとき、$d(s)$ は奇数で0にならないので、$Z_n$ は、取り分の差が1個の切れ目の位置の集合になる。
- 切れ目 $s$ と $s+h$ は、列を、半分の窓 $[s,s+h)$ と、その外（両端）に分ける。一人が窓を取り、もう一人が残りを取る。$d(s)=0$ なら、表も裏も半分ずつに分かれる。

**予測と基準。** どの基準も、その基準が使う情報のもとでの真の条件付き確率である。$\frac12$ の固定値を比べる相手にしない。

| 名前 | 使う情報 | 区分 |
| --- | --- | --- |
| `none` | 何も使わない（目盛り） | 基準 |
| `face` | 現在の面 $B$ | 基準 |
| `count` | 表の数 $T$（と $n$） | 基準 |
| `count_face` | 表の数と現在の面 | 基準 |
| `run` | 現在の面と、末尾の連の長さ（末尾から同じ面が続く個数。$x_{n-1}$ を含めて数える） | 基準 |
| `markov_k` | 直近 $k$ 個（$k=1,2,3,5,8$ のうち $n$ 以下のもの） | 基準 |
| `BV` | $(B,V_n)$ | 基準（選び方の特徴を足した基準） |
| `C`、`BC`、`BVC` | $D_n$、$(B,D_n)$、$(B,V_n,D_n)$ | 特徴を使う予測 |
| `BZ`、`BS`、`BG` | $(B,Z_n)$、$(B,s^*)$、$(B,\Sigma_n)$ | 粗い特徴を使う予測 |
| `full_history` | 列の全体（上限。どの特徴もこれを上回らない） | 上限 |

### 3.2 共通の道具

#### P0 — 入れ子の情報と proper score（既知）

- **仮定.** $G$ と $G'$ は観測した列の関数で、$G$ は $G'$ の関数である。予測は真の法則のもとでの条件付き確率である。
- **結論.** $R(G)-R(G')=E[(\pi_{G'}-\pi_G)^2]\ge0$、$R_{\log}(G)-R_{\log}(G')=I(x_n;G'\mid G)\ge0$。二つの差は、$P(\pi_{G'}\ne\pi_G)>0$ のとき、かつそのときに限り正になる。$G'$ が未来の分布に十分なら $R(G')=R_H(n)$。
- **証明.** $Y=x_n$ と書く。$E[(Y-\pi_G)^2\mid G]=\pi_G(1-\pi_G)$ なので $R(G)=E[\pi_G]-E[\pi_G^2]$。$G$ は $G'$ の関数だから $\pi_G=E[\pi_{G'}\mid G]$ で、$E[\pi_G]=E[\pi_{G'}]$、$E[\pi_{G'}\pi_G]=E[\pi_G^2]$。したがって $R(G)-R(G')=E[\pi_{G'}^2]-E[\pi_G^2]=E[(\pi_{G'}-\pi_G)^2]$。log risk は $R_{\log}(G)=H(Y\mid G)$ で、差は $I(Y;G'\mid G)=E\bigl[D_{\mathrm{KL}}(\mathrm{Bern}(\pi_{G'})\,\Vert\,\mathrm{Bern}(\pi_G))\bigr]$ である。二乗も KL divergence も非負で、0になるのは $\pi_{G'}=\pi_G$ のときに限る。観測した列は有限個なので、差が0であることは、確率が正の全ての列で $\pi_{G'}=\pi_G$ であることと同じである。$G'$ が十分なら $\pi_{G'}=\pi_{\mathrm{full\_history}}$ なので $R(G')=R_H(n)$。$\square$
- **土台の定理.** `research/strong-nuts-information-theorem.md` の定理1と定理2（Projectの中の証明。`harness/MEMORY.md` の M-009）。
- **確かめる check.** この命題だけを確かめる check は無い。`no_predictor_beats_full_history`、`coarse_chain_holds`、`strict_over_face_matches_theorem`、`strict_over_run_matches_theorem` が、この命題を使う。出力の `comparisons`、`ablation`、`coarse` の差のうち、入れ子になる組（`face` と $(B,D_n)$、$(B,V)$ と $(B,V,D_n)$ など）の差は、この命題により0以上である。入れ子にならない組（`count`、`count_face`、`run`、$k\ge2$ の `markov_k`、`BV` と $(B,D_n)$）の差の符号は、この命題からは決まらない（P0 は、入れ子にならない組に順序を与えない）。$\mu_h\le2$ の条件では、$(B,D_n)$ が到達可能な列を決めるので、F7 の2と4から、これらの差も0以上である。$\mu_h\ge4$ の条件での符号は、命題にしていない。登録した回転の88件のうち、差が負だった（その基準のほうが $(B,D_n)$ よりriskが小さかった）条件があるのは、`count_face`（5件）、`run`（13件）、`markov_2`（11件）、`markov_3`（12件）、`markov_5`（20件）、`markov_8`（20件）、`BV`（7件）で、どれも $\mu_h\ge4$ の条件である。`count` は、正が86件、0が2件で、負の条件は無かった。これは登録した条件での値であり、`count` との差が一般に負にならないことは、証明していない（5.4節）。
- **境界.** 「差が正」は、Brier riskの差の厳密な比較一回で判定する。log riskの狭義の改善は同じ判定から従うので、log riskの小数を証拠に使わない。$G$ が $G'$ の関数でない組（$D_n$ だけの予測と、現在の面の基準など）には、この命題は順序を与えない。

### 3.3 回転コイン族の命題

#### F0 — 族の基本（もとの円での書き方）

- **仮定.** $\alpha\in(0,\frac12)$、$\Phi\sim\mathrm{Unif}[0,1)$、$k\ge1$。
- **結論.**
  1. 長さ $k$ の列 $(x_0,\dots,x_{k-1})$ は、$P_k$ の区画の上で一定で、違う区画では違う。到達可能な列は $\lvert P_k\rvert=2\min(k,q_\beta)$ 個で、列の確率は区画の長さである。列のもとでの $\Phi$ の事後分布は、区画の上の一様分布である。到達可能な列は、どれも正の確率を持つ。
  2. $\Phi$ を $\Phi+\frac12$ に替えると、全てのコインが反転する。列と、その補数の列は、同じ確率を持つ。
  3. $R(\mathrm{face})=\beta(1-\beta)$。現在の面が裏なら次が表の確率は $\beta$、表なら $1-\beta$ である。
  4. $c=\mathrm{frac}(-k\alpha)$ が $P_k$ の点なら $R_H(k)=0$。そうでなければ、$c$ から、$P_k$ の両隣の点までの距離を $a$、$b$ として $R_H(k)=\dfrac{2ab}{a+b}$。
  5. 違う到達可能な列は、違う未来の分布を持つ。
- **証明.**
  - 準備. $x_t=1$ は $\mathrm{frac}(\Phi+t\alpha)\in[\frac12,1)$ と同じで、$\Phi\in H_t=[\frac12-t\alpha,\ 1-t\alpha)$ と同じである。$x_t=0$ となる集合は $H_t+\frac12$ で、これも半開の半円である。$H_t$ の二つの端は $\mathrm{frac}(\frac12-t\alpha)$ と $\mathrm{frac}(-t\alpha)$ で、$t<k$ なら $P_k$ の点である。
  - 補題A（半円の共通部分）. 長さ $\ell\le\frac12$ の半開の弧 $J$ と、半開の半円 $S=[s,s+\frac12)$ の共通部分は、空か、一つの半開の弧である。証明: 座標を $y=\mathrm{frac}(\Phi-s)$ にとると $S=[0,\frac12)$ で、$J=[u,u+\ell)$（$0\le u<1$）と書ける。$u+\ell\le1$ なら $J$ は0をまたがず、$J\cap S$ は、$u<\frac12$ のとき $[u,\min(u+\ell,\frac12))$、そうでなければ空である。$u+\ell>1$ なら $J=[u,1)\cup[0,u+\ell-1)$ で、$u>1-\ell\ge\frac12$ だから前半は $S$ と交わらず、後半は $u+\ell-1<\ell\le\frac12$ だから $S$ に含まれる。よって $J\cap S=[0,u+\ell-1)$ である。どの場合も、空か一つの半開の弧で、長さは $\ell$ 以下である。$\square$（半開の約束が効いている。閉じた半円なら、向かい合う二点だけで交わることがあり、共通部分は連結にならない。）
  - 1: (a) 区画 $[p,p')$ の内側 $(p,p')$ には $P_k$ の点が無い。$H_t$（$t<k$）の指示関数は、半開の弧の指示関数なので右連続で、値が変わるのは端の二点だけである。よって、$x_t$ は区画の上で一定である。(b) 列 $w$ を与える $\Phi$ の集合 $E_w$ は、$k$ 個の半開の半円（$H_t$ か $H_t+\frac12$）の共通部分である。半円一つは長さ $\frac12$ の半開の弧なので、補題Aを繰り返して、$E_w$ は空か一つの半開の弧である。(c) (a) により、$E_w$ は区画の和集合である。$E_w$ が隣り合う二つの区画 $[p,p')$ と $[p',p'')$ を含むとする。$p'$ は、ある $H_t$（$t<k$）の端なので、$p'$ のすぐ手前と $p'$ とで $x_t$ が違う（$H_t$ の長さは $\frac12$ で、端の手前と端とは、$H_t$ の内と外に分かれる）。これは、$E_w$ の上で $x_t$ が一定であることに反する。連結な区画の和集合で、隣り合う二つを含まないものは、区画一つだけである。よって $E_w$ は一つの区画で、違う区画は違う列を与える（区画が二つだけの $k=1$ でも、同じ議論で、二つの区画は違う列を与える）。(d) 写像 $\Phi\mapsto\mathrm{frac}(2\Phi)$ は、$\mathrm{frac}(-t\alpha)$ と $\mathrm{frac}(\frac12-t\alpha)$ をどちらも $\mathrm{frac}(-t\beta)$ に写し、逆に $\mathrm{frac}(-t\beta)$ の逆像はこの二点である。よって $\lvert P_k\rvert=2\,\#\{\mathrm{frac}(-t\beta):0\le t<k\}$。$\mathrm{frac}(-t\beta)$ は、$\beta$ が無理数なら全て相異なり、既約分母が $q_\beta$ なら周期 $q_\beta$ で、$t<q_\beta$ では相異なる。したがって $\lvert P_k\rvert=2\min(k,q_\beta)$。(e) $\Phi$ は一様なので、列の確率は区画の長さ（正）で、事後分布は区画の上の一様分布である。
  - 2: $\mathrm{frac}(\Phi+\frac12+t\alpha)$ は $z_t$ を半周ずらした点なので、$[\frac12,1)$ に入るかどうかが全ての $t$ で入れ替わる。$\Phi+\frac12$ も一様なので、列と補数の列の確率は等しい（補数の列の区画は、もとの区画を $\frac12$ ずらしたものである）。
  - 3: $z_k=\mathrm{frac}(z_{k-1}+\alpha)$。$z_{k-1}<\frac12$ のとき、$z_{k-1}+\alpha<1$ なので、$x_k=1$ は $z_{k-1}\in[\frac12-\alpha,\frac12)$ と同じである。$z_{k-1}\ge\frac12$ のとき、$z_{k-1}+\alpha<\frac32$ なので、$x_k=0$ は $z_{k-1}+\alpha\ge1$、つまり $z_{k-1}\in[1-\alpha,1)$ と同じである。$z_{k-1}$ は一様なので、現在の面がどちらでも、次に反転する確率は $\alpha/\frac12=\beta$ である。よって $\pi_{\mathrm{face}}$ は $\beta$ か $1-\beta$ で、$R(\mathrm{face})=\beta(1-\beta)$。
  - 4: $x_k=1$ となる $\Phi$ の集合は $H_k=[c-\frac12,\ c)$（1を法とする）で、端は $c$ と $c+\frac12$ である。$P_k$ は半周ずらしても変わらないので、二つの端は、両方とも $P_k$ の点であるか、両方ともそうでないかのどちらかである。両方とも点なら、どの区画も $H_k$ の中か外かに収まり（1の (a) と同じ議論）、どの列のもとでも $x_k$ は決まるので $R_H(k)=0$。そうでないとする。$0$ と $\frac12$ が $P_k$ の点なので、区画の長さは $\frac12$ 以下である。$c$ は、ちょうど一つの区画 $S=[p,p')$ の内側にあり、$a=c-p$、$b=p'-c$ とおくと $a,b<\frac12$。$c+\frac12$ は、向かい側の区画 $S+\frac12$ の内側にあり、両隣までの距離は同じ $a$、$b$ である（二点は半周離れているので、同じ区画の内側には入らない）。この二つのほかの区画では、$x_k$ は決まる。$S$ の中では、$[p,c)$ は $H_k$ に入り（$a<\frac12$）、$[c,p')$ は入らない（$b<\frac12$）。よって $P(x_k=1\mid S)=a/(a+b)$ で、riskへの寄与は $(a+b)\cdot\frac{ab}{(a+b)^2}=\frac{ab}{a+b}$。向かい側の区画も同じ寄与なので、$R_H(k)=\frac{2ab}{a+b}$。
  - 5: 状態（長さ $k$ の列の区画）$S$ を一つ決める。$L\ge1$ に対し、未来の区切りを $D_L=\{\mathrm{frac}(-t\alpha),\ \mathrm{frac}(\frac12-t\alpha):\ k\le t<k+L\}$ とし、$D_L$ の点で円周を区切ってできる半開の区間を弧と呼ぶ。1の議論を、時刻 $k,\dots,k+L-1$ のコインに当てはめると（$\Phi$ を $\Phi+k\alpha$ に置き換えれば、長さ $L$ の列の話になる）、未来の列 $(x_k,\dots,x_{k+L-1})$ は弧の上で一定で、違う弧では違う。そこで、ある $L$ と、$S$ に含まれる弧 $J$ があれば、$J$ の未来の列 $y$ について $P(y\mid S)=\lvert J\rvert/\lvert S\rvert>0$ で、$y$ を与える $\Phi$ は $J$ の点だけだから、ほかの状態 $S'$ では $P(y\mid S')=0$ となる。そのような $L$ と $J$ があることを示す。$\alpha$ が無理数のとき、$\mathrm{frac}(-t\alpha)$（$t\ge k$）は円周で稠密なので、$S$ の内側に未来の区切りが二つ以上入る $L$ がある。その $L$ を先に決め、$S$ の内側にある $D_L$ の点のうち隣り合う二つ $p<p'$ をとれば、弧 $[p,p')$ は $S$ に含まれる。$\alpha=p_\alpha/q_\alpha$ のとき、$t$ が連続する $q_\alpha$ 個の値を動くと、$-tp_\alpha$ は $q_\alpha$ を法として全ての値を通るので、$L\ge q_\alpha$ なら $D_L$ は格子 $\frac1{q_\alpha}\mathbb Z\cup(\frac12+\frac1{q_\alpha}\mathbb Z)$ の全部の点になる。状態の境界（$P_k$ の点）はこの格子の点なので、$S$ は格子の区画の和集合で、その一つを $J$ にとればよい。有限の $L$ で分布が違えば、全未来の分布も違う。
- **土台の定理.** 回転で作る語と区間の対応（Lothaireの章の式2.1.10と2.1.11。偏差帯形の対応表 D、今回 `lothaire-acw-ch2-sturmian-words.txt` の482-506行、再掲）。語の種類が $2n$ であること（Rote。同 D、今回 `rote-1994-sequences-subword-complexity-2n.txt` の635-637行、原典）。causal state が最小の十分統計量であること（Shalizi–Crutchfield。同 E、前回 `arxiv-cond-mat9907176-computational-mechanics.txt` の908-910行と1048-1054行、原典。背景で、5は上で直接に証明した）。内容は、前の定理の R0、R2 の3、R4 の1と3、R5 の2と3 と同じである。
- **確かめる check.** `total_probability_is_one`、`history_count_matches`、`complement_symmetry`、`face_risk_closed_form`、`full_history_risk_closed_form`、`future_partition_separates_states`、`future_laws_brute_force_agrees`。
- **境界.** 偶然は $\Phi$ だけにある。5の計算での確認は、前の定理の R4 の補題（$L\ge2$ のとき、違う二つの状態が長さ $L$ の未来について同じ分布を持つのは、二つが同じ一つの弧に含まれるとき、かつそのときに限る）を、同じ定義で使う。二つの状態が同じ弧に入れば、その間の状態も同じ弧に入るので、判定は「隣り合う二つの状態を合わせた開区間のどれにも、未来の区切りが一つ以上入っている」ことと同じである。この条件を満たす最小の $L\in\{2,4,8,\dots,65536\}$ を `minimality.horizon` に出す。無理数で「全ての状態が、ある有限の $L$ で分かれる」ことは上の証明により成り立つが、その $L$ を計算で確かめるのは、$n\le160$ の条件だけである。

#### F1 — 偏りの並びと、Necklace Splitting の定理が使う関数

- **仮定.** 任意の二値列 $x_0..x_{2h-1}$。生成の法則に依らない。
- **結論.**
  1. $d(h)=-d(0)$。$d(s+1)-d(s)=2e_s\in\{0,\pm2\}$（$0\le s<h$）。$d(s)$ と $T$ は偶奇が同じ。
  2. （二人・二色、切れ目二つ）$Z_n$ は空でない。$T$ が偶数なら、$d(s)=0$ となる $s\in[0,h)$ があり、切れ目 $s$ と $s+h$ で、表も裏も半分ずつに分かれる。$T$ が奇数なら、$\lvert d(s)\rvert=1$ となる $s\in[0,h)$ がある。
  3. $D_n$ と $(e_0,\dots,e_{h-1})$ は互いに決まる。$e_s=\frac12(d(s+1)-d(s))$（$d(h)=-d(0)$ とおく）、$d(s)=\sum_{j<s}e_j-\sum_{j\ge s}e_j$。
  4. $D_n\equiv0$ は、$e\equiv0$ と同じで、前半と後半が同じ並びであること（$x=ww$）と同じである。
  5. 全てのコインを反転すると、$D_n$ は符号が変わり、$Z_n$ と $s^*$ は変わらない。
  6. $s^*\ge\frac{\lvert d(0)\rvert-1}{2}$。
- **証明.**
  - 1: $c(0)+c(h)=T$ から $d(h)=2c(h)-T=T-2c(0)=-d(0)$。窓を一つ進めると、$x_s$ が出て $x_{s+h}$ が入るので $c(s+1)-c(s)=e_s$、$d(s+1)-d(s)=2e_s$。$d(s)=2c(s)-T\equiv T\pmod2$。
  - 2: $d(0)$ と $d(h)=-d(0)$ は、0をはさむ（符号が逆か、どちらも0）。隣どうしの差の絶対値は2以下である（1）。$T$ が偶数のとき、$d(s)$ は全て偶数である。$d(0)=0$ なら $s=0$ でよい。$d(0)>0$ とする（負の場合も同じ）。$d(h)<0$ なので、$s_1=\min\{s:d(s)\le0\}$ は $1\le s_1\le h$ を満たし、$d(s_1-1)\ge2$ と $d(s_1)\ge d(s_1-1)-2\ge0$ から $d(s_1)=0$。$s_1=h$ なら $d(0)=-d(h)=0$ となって仮定に反するので、$s_1\le h-1$。$T$ が奇数のとき、$d(s)$ は全て奇数で、$d(0)\ne0$。$d(0)>0$ とする。$s_1=\min\{s:d(s)<0\}$ は $1\le s_1\le h$ を満たし、$d(s_1-1)\ge1$ と $d(s_1)\ge d(s_1-1)-2$ から $d(s_1-1)=1$。$s=s_1-1\le h-1$ で $\lvert d(s)\rvert=1$。配分は、$d(s)=0$ なら、窓の中の表は $T/2$ 個、裏は $h-T/2$ 個で、窓の外も同じ数である。
  - 3: 前半は1。後半は、$E=\sum_{j<h}e_j=c(h)-c(0)=-d(0)$ と $d(s)=d(0)+2\sum_{j<s}e_j$ から、$d(s)=-E+2\sum_{j<s}e_j=\sum_{j<s}e_j-\sum_{j\ge s}e_j$。
  - 4: $D_n\equiv0$ なら、3の式で $e_s=0$（$s=h-1$ では $d(h)=-d(0)=0$ を使う）。逆に $e\equiv0$ なら、3の式で $d\equiv0$。$e\equiv0$ は、全ての $s<h$ で $x_{s+h}=x_s$ であることである。
  - 5: 反転した列では $c'(s)=h-c(s)$、$T'=2h-T$ なので $d'(s)=-d(s)$。$\lvert d(s)\rvert$ は変わらないので、$Z_n$ と $s^*$ も変わらない。
  - 6: 一歩で2しか動かないので $\lvert d(s)\rvert\ge\lvert d(0)\rvert-2s$。$s=s^*$ で左辺は1以下である。$\square$
- **土台の定理.** 二色なら、区間を補集合まで少しずつ動かせば、切れ目二つで足りる（Alon–West の導入。今回の対応表、前回 `alon-west-1986-borsuk-ulam-bisection-necklaces.txt` の58-60行、原典）。その証明が使う関数は、区間 $[x,x+a]$ の中の色1の量 $g(x)$ である（同じファイルの187-199行、Proposition 4.3、原典）。$d(s)$ は、割合を $a=\frac12$ にした $g$ を、離散の列について書き、全体の表の数を引いた形（$2g-T$）である。一般の定理（Alon 1987。偏差帯形の対応表 D、前回 `alon-1987-splitting-necklaces.txt` の36-37行、原典）は背景である。6は `harness/MEMORY.md` の M-005 と同じ内容である。
- **確かめる check.** `bias_definition_consistent`（族の列で、1、3、2の「$Z_n$ が空でない」）、`zero_histories_are_squares`（4）、`necklace_bisection_exists`（負の対照の、全ての二値列で2）。5と6には check が無く、test で、長さ4、8、10、12の全ての二値列について確かめる。
- **境界.** 2は法則に依らない存在の命題で、未来の候補を一つも除かない（反証の探索の境界 B5）。予測に使うのは、公平な分け方があることではなく、観測した列の $d$ の値の全体である。$D_n$ は $h$ 個の数の組で、$h$ 枚離れた二枚の比較を並べたものと同じ情報である。

#### F2 — 向かい合う差は、回転の点が二つの弧のどちらに入るかで決まる

- **仮定.** 回転コイン族、$h\ge1$。
- **結論.** $e_s=+1$ は $z_s\in A_+$ と同値、$e_s=-1$ は $z_s\in A_-$ と同値で、それ以外は $e_s=0$。$\eta_h=0$ なら二つの弧は空で、$e\equiv0$。$\eta_h=\frac12$ なら二つの弧で円周の全部になり、$e_s=1-2x_s$。
- **証明.** $z=z_s$、$\omega=\omega_h$ と書く。$z_{s+h}=\mathrm{frac}(z+h\alpha)=\mathrm{frac}(z+\omega)$ で、$0\le z+\omega<2$。
  - $z<\frac12$（$x_s=0$）のとき。$z+\omega<\frac32$ なので、$x_{s+h}=1$ は $z+\omega\in[\frac12,1)$、つまり $z\in[\frac12-\omega,\ 1-\omega)$ と同じである。$[0,\frac12)$ との共通部分は、$\omega\le\frac12$ なら $[\frac12-\omega,\frac12)$、$\omega>\frac12$ なら $[0,1-\omega)$ で、どちらも $A_+$ である。
  - $z\ge\frac12$（$x_s=1$）のとき。$z+\omega\ge\frac12$ で、$x_{s+h}=0$ は $z+\omega\in[1,\frac32)$、つまり $z\in[1-\omega,\ \frac32-\omega)$ と同じである。$[\frac12,1)$ との共通部分は、$\omega\le\frac12$ なら $[1-\omega,1)$、$\omega>\frac12$ なら $[\frac12,\frac32-\omega)=[\frac12,\frac12+\eta_h)$ で、どちらも $A_-$ である。
  - $\omega=0$ は $\omega\le\frac12$ の側で、$A_+=[\frac12,\frac12)$ と $A_-=[1,1)$ は空である。$\omega=\frac12$ も $\omega\le\frac12$ の側で、$A_+=[0,\frac12)$、$A_-=[\frac12,1)$ となり、$x_s=0$ なら $e_s=1$、$x_s=1$ なら $e_s=-1$。$\square$
- **土台の定理.** 回転で作る語と区間の対応（F0 と同じ行。今回 `lothaire-acw-ch2-sturmian-words.txt` の482-506行、再掲）。
- **確かめる check.** `arc_rule_matches`（方法Eが並べる $P_{n+1}$ の全ての区画の、左端と中点で、回転の点が弧に入るかで決めた値が、列から数えた $e_s$ に等しい）。
- **境界.** 弧は半開で、端に乗る点（有理数の回転数で起きる）も、式のとおりに扱う。二つの弧は、どちらも0をまたがない。

#### F3 — 補題（全部0でなければ、列が決まる）

- **仮定.** 回転コイン族、$h\ge1$。最初の位置 $\Phi$、$\Phi'$ は、どの二つでもよい（確率0の例外を置かない）。回転数は有理数でも無理数でもよい。
- **結論.** $\Phi$ と $\Phi'$ が同じ $D_n$ を与え、$D_n\not\equiv0$ なら、二つは同じ列 $x_0..x_{n-1}$ を与える。
- **証明.** $\Phi'$ から決まる量に ${}'$ を付ける。
  1. $D_n$ が同じなので、$e$ も同じである（F1 の3）。$D_n\not\equiv0$ なので、$e_{s_0}\ne0$ となる $s_0$ がある（F1 の4）。F2 により、$z_{s_0}$ と $z'_{s_0}$ は、同じ弧（$e_{s_0}=1$ なら $A_+$、$-1$ なら $A_-$）に入る。この弧は、0をまたがない、長さ $\eta_h$ の半開の区間なので、二点の実数としての差 $\delta=z'_{s_0}-z_{s_0}$ は $\lvert\delta\rvert<\eta_h$ を満たす。結論は $\Phi$ と $\Phi'$ について対称なので、必要なら二つを入れ替えて $0\le\delta<\eta_h$ としてよい。$\delta\equiv\Phi'-\Phi\pmod1$ なので、全ての $t$ で $z'_t=\mathrm{frac}(z_t+\delta)$ である。
  2. $\delta=0$ なら $\Phi'=\Phi$ で、終わり。$\delta>0$ で、ある $t<n$ で $x'_t\ne x_t$ とする。$e'=e$ は、全ての $s<h$ で $x'_{s+h}-x_{s+h}=x'_s-x_s$ であることなので、$s=t$（$t<h$ のとき）か $s=t-h$（$t\ge h$ のとき）について、$x'_s-x_s=x'_{s+h}-x_{s+h}=\epsilon\ne0$ となる。
  3. $0<\delta<\eta_h\le\frac12$ である。時刻 $\tau$ で $x'_\tau-x_\tau=+1$ なら、$z_\tau<\frac12$ かつ $\mathrm{frac}(z_\tau+\delta)\ge\frac12$ で、$z_\tau+\delta<1$ だから $z_\tau\in[\frac12-\delta,\frac12)$。$x'_\tau-x_\tau=-1$ なら、$z_\tau\ge\frac12$ かつ $\mathrm{frac}(z_\tau+\delta)<\frac12$ で、$z_\tau+\delta\in[\frac12,\frac32)$ だから $z_\tau+\delta\ge1$、つまり $z_\tau\in[1-\delta,1)$。したがって、$z_s$ と $z_{s+h}$ は、$\epsilon=+1$ なら二つとも $[\frac12-\delta,\frac12)$ に、$\epsilon=-1$ なら二つとも $[1-\delta,1)$ に入る。
  4. 長さ $\delta$ の半開の区間に入る二点の差の絶対値は、$\delta$ より狭義に小さい。よって、円周の上の距離も $\lVert z_{s+h}-z_s\rVert<\delta$。一方、$z_{s+h}-z_s\equiv h\alpha\pmod1$ なので、この距離は $\eta_h$ である。$\eta_h<\delta$ となり、$\delta<\eta_h$ に反する。$\square$
- **土台の定理.** 無し（初等的）。
- **確かめる check.** `nonzero_bias_determines_history`（$D_n\not\equiv0$ の列の $D_n$ が、互いに全部違う）。
- **境界.** 族の中だけの単射である。任意の二値列の上では、$D_n$ は単射でない（値は $3^h$ 種類で、列は $4^h$ 個。F10）。$\eta_h=0$ のときは、$D_n\not\equiv0$ となる $\Phi$ が無いので、仮定を満たす組が無い。仮定に $\eta_h>0$ を書く必要は無い。

#### F4 — 全部0の事象と、区分の数

- **仮定.** 回転コイン族、$h\ge1$。
- **結論.**
  1. $D_n\equiv0$ となる $\Phi$ の集合は、$P_h$ のすき間のうち $\eta_h$ より長いものごとに、長さ $g_i-\eta_h$ の半開の区間が一つずつである。したがって $P(D_n\equiv0)=\sum_i(g_i-\eta_h)_+$。この集合は、空か、正の確率を持つ。
  2. 全部0の列は、ちょうど $\mu_h$ 個で、どれも $ww$ の形である。$\mu_h$ は偶数。
  3. $D_n$ の値の種類は $2\min(n,q_\beta)-\mu_h+\mathbf 1\{\mu_h\ge1\}$。$(B,D_n)$ の値の種類は $2\min(n,q_\beta)-\mu_h+2\cdot\mathbf 1\{\mu_h\ge2\}$。
  4. （最初の一周）$h\alpha\le\frac12$ のとき。$(2h-1)\alpha<\frac12$ なら $\mu_h=2$ で、全部0の列は、全部が裏の列と全部が表の列であり、$P(D_n\equiv0)=1-(4h-2)\alpha$。$(2h-1)\alpha\ge\frac12$ なら $\mu_h=0$。
  5. （有理数で $h\ge q_\beta$）$\mu_h=0$ は $q_\alpha\nmid h$ と同値。$q_\alpha\mid h$ なら、全ての $\Phi$ で $D_n\equiv0$ で、特徴は定数になる。
  6. （必要条件）$\mu_h=0$ なら $\eta_h\ge\frac{1}{2h}$。
- **証明.**
  - 1: F1 の4と F2 から、$D_n\not\equiv0$ は、ある $s<h$ で $z_s\in A_+\cup A_-$ となることと同じである。$z_s=\mathrm{frac}(\Phi+s\alpha)$ なので、そのような $\Phi$ の集合は $N=\bigcup_{s<h}\bigl((A_+\cup A_-)-s\alpha\bigr)$。$\omega_h\le\frac12$ のとき、$A_+-s\alpha=[\frac12-s\alpha-\eta_h,\ \frac12-s\alpha)$、$A_--s\alpha=[-s\alpha-\eta_h,\ -s\alpha)$ で、どちらも、$P_h$ の点の手前に付けた長さ $\eta_h$ の半開の弧である。$\omega_h>\frac12$ のとき、$A_+-s\alpha=[-s\alpha,\ -s\alpha+\eta_h)$、$A_--s\alpha=[\frac12-s\alpha,\ \frac12-s\alpha+\eta_h)$ で、どちらも、$P_h$ の点の先に付けた弧である。$s<h$ を動かすと、弧の付く点は $P_h$ の全部を通る。よって、$\omega_h\le\frac12$ なら $N=\bigcup_{p\in P_h}[p-\eta_h,p)$、$\omega_h>\frac12$ なら $N=\bigcup_{p\in P_h}[p,p+\eta_h)$ である。すき間 $[p,p')$（$p,p'$ は $P_h$ の隣り合う点、長さ $g$）の点 $y$ をとる。手前に付ける場合、$y\in N$ は、$y$ から先へ進んで初めて出会う $P_h$ の点（$y$ 自身は数えない）までの距離が $\eta_h$ 以下であることと同じで、その点は $p'$ だから、$p'-y\le\eta_h$ と同じである。先に付ける場合、$y\in N$ は、$y$ から手前へ戻って初めて出会う $P_h$ の点（$y$ 自身を含む）までの距離が $\eta_h$ 未満であることと同じで、その点は $p$ だから、$y-p<\eta_h$ と同じである。遠い点の弧が届く所は、近い点の弧がすでに覆っている。したがって、すき間の中で $N$ に入らない部分は、手前に付ける場合 $[p,\ p'-\eta_h)$、先に付ける場合 $[p+\eta_h,\ p')$ で、$g>\eta_h$ なら長さ $g-\eta_h$ の半開の区間、$g\le\eta_h$ なら空である。$\eta_h=0$ なら $N$ は空で、どのすき間も長く、確率は1。$\eta_h=\frac12$ なら、すき間は $\frac12$ 以下なので、残らない。点が重なる場合も、同じ弧が二度出るだけで、$P_h$ を集合として同じ式になる。
  - 2: 長いすき間 $[p,p')$ の、$N$ に入らない部分を $U$ とする。$U$ の上では、前半 $x_0..x_{h-1}$ は、$P_h$ の区画 $[p,p')$ の列 $w$ で一定である（F0 の1）。$e\equiv0$ なので、後半は前半と同じで、列は $ww$ である。逆に、列 $ww$ を与える $\Phi$ は、前半が $w$ なので $[p,p')$ に入り、$D_n\equiv0$ なので $N$ に入らない。つまり $U$ は、列 $ww$ を与える $\Phi$ の全体で、$P_{2h}$ の区画そのものである。違うすき間は違う $w$ を持つ（F0 の1）ので、全部0の列は、長いすき間と一対一で、$\mu_h$ 個である。$\Phi\mapsto\Phi+\frac12$ は、$P_h$ を変えず、すき間をすき間に、長さを保って写す。すき間が自分自身に写ることは無いので、長いすき間は二つずつ組になり、$\mu_h$ は偶数である。組の二つの列は、互いに補数である（F0 の2）。
  - 3: 到達可能な列は $2\min(n,q_\beta)$ 個（F0 の1）。そのうち $\mu_h$ 個が全部0で、$D_n$ の値を一つ（0の並び）だけ使う。残りの列の $D_n$ は、互いに違い（F3）、0の並びとも違う。$(B,D_n)$ では、全部0の列は、補数どうしの組になり（2）、組の二つは $B$ が違うので、$\mu_h\ge2$ なら、$B$ で二つの区分に分かれる。
  - 4: $(h-1)\alpha<\frac12$ なので、$P_h$ の点は、$0<\frac12-(h-1)\alpha<\dots<\frac12-\alpha<\frac12<1-(h-1)\alpha<\dots<1-\alpha$ の $2h$ 個で、すき間は、長さ $\alpha$ が $2(h-1)$ 個と、長さ $\frac12-(h-1)\alpha$ が2個（$[0,\frac12-(h-1)\alpha)$ と $[\frac12,1-(h-1)\alpha)$）である。$h=1$ では、長さ $\alpha$ のすき間は無い。$\eta_h=h\alpha$ で、$h\ge2$ なら $\alpha<\eta_h$。長さ $\frac12-(h-1)\alpha$ のすき間が長いのは、$\frac12-(h-1)\alpha>h\alpha$、つまり $(2h-1)\alpha<\frac12$ のときである。このとき $\mu_h=2$、確率は $2(\frac12-(2h-1)\alpha)=1-(4h-2)\alpha$。$\Phi\in[0,\frac12-(h-1)\alpha)$ では $z_t=\Phi+t\alpha<\frac12$（$t<h$）なので $w$ は全部が裏、もう一つのすき間では全部が表である。境目 $(2h-1)\alpha=\frac12$ では、すき間が $\eta_h$ にちょうど等しく、長いすき間に数えない。
  - 5: F0 の1の (d) と同じ対応で、$P_h$ は、二倍の円の点 $\{\mathrm{frac}(-t\beta):t<h\}$ の逆像である。$h\ge q_\beta$ なら、この点の集合は $\frac1{q_\beta}\mathbb Z$ の全部なので、$P_h$ は間隔 $\frac1{2q_\beta}$ の格子で、すき間は全て $\frac1{2q_\beta}$ である。$q_\alpha$ が偶数のときは、$p_\alpha$ が奇数で $q_\beta\alpha=\frac{p_\alpha}2\equiv\frac12\pmod1$ だから、$P_h=\{\mathrm{frac}(-j\alpha):\ j\in[0,h)\cup[q_\beta,q_\beta+h)\}$ と書くこともでき、$h\ge q_\beta$ なら、これは $\frac1{q_\alpha}\mathbb Z$ の全部である（$h<q_\alpha$ でもよい）。$\eta_h=\lVert hp_\alpha/q_\alpha\rVert$ は $\frac1{q_\alpha}$ の整数倍である。$q_\alpha\mid h$ なら $\eta_h=0$ で、F2 から全ての $\Phi$ で $e\equiv0$。$q_\alpha\nmid h$ なら $\eta_h\ge\frac1{q_\alpha}\ge\frac1{2q_\beta}$（$q_\alpha$ が偶数なら等号、奇数なら $\frac1{q_\alpha}>\frac1{2q_\alpha}$）で、長いすき間は無い。
  - 6: 最大のすき間は、平均 $1/\lvert P_h\rvert\ge\frac1{2h}$ 以上である。$\mu_h=0$ なら $\eta_h\ge G_h\ge\frac1{2h}$。$\square$
- **土台の定理.** 無し（初等的）。背景として、三距離定理（偏差帯形の対応表 D、今回 `arxiv-1612.04906-marklof-strombergsson-three-gap.txt` の5-7行、再掲）。
- **確かめる check.** `zero_histories_are_squares`、`zero_probability_closed_form`、`class_counts_match`、`first_turn_formula`（$h\alpha\le\frac12$ のとき）、`rational_full_period_dichotomy`（有理数で $h\ge q_\beta$ のとき）。6には check が無く、test で、小さい条件について確かめる。
- **境界.** 4の $1-(4h-2)\alpha$ は、観測の中に反転が一つも無い確率である。5により、周期ネックレスの族でちょうど二周期を観測すると（$n=8k$）、特徴は何も運ばない。

#### F5 — すき間の条件、十分性、最小性

- **仮定.** 回転コイン族、$h\ge1$。
- **結論.**
  1. 次の四つは同値である。(a) $G_h\le\eta_h$。(b) $\mu_h=0$。(c) $D_n\equiv0$ となる $\Phi$ が一つも無い。(d) $D_n$ が、到達可能な列と一対一に対応する。
  2. $D_n$ が全未来の分布に十分であることは、すき間の条件と同値である。このとき、違う値は違う未来の分布を与える（同じ予測の力を保ったまま、これより粗くまとめることはできない）。
  3. $(B,D_n)$ が到達可能な列と一対一であることと、全未来の分布に十分であることは、どちらも $\mu_h\le2$ と同値である。このときも、違う値は違う未来の分布を与える。
  4. （橋渡し）$\mu_h\le2$ のとき、$(B,D_n)$ が作る区分は、前の定理の状態 $(B,H)$（現在の面と切り上げの数）が作る区分と同じである。
- **証明.**
  - 1: (a) と (b) は定義で同じ。(b) と (c) は F4 の1（長いすき間ごとに、正の長さの区間が残る。長いすき間が無ければ、何も残らない）。(c) なら (d) は F3（全ての到達可能な列で $D_n\not\equiv0$ で、違う列は違う $D_n$ を持つ）。(d) なら (c): $D_n\equiv0$ となる $\Phi$ があれば $\mu_h\ge1$ で、$\mu_h$ は偶数だから $\mu_h\ge2$。互いに補数の二つの列（F4 の2）が同じ $D_n\equiv0$ を持つので、一対一でない。
  - 2: すき間の条件のもとでは、$D_n$ は列を決める（1）ので、列のもとでの未来の分布は $D_n$ だけで決まり、十分である。違う値は違う列に対応し、違う列は違う未来の分布を持つ（F0 の5）。逆に、条件を満たさないとする。$D_n\equiv0$ の区分には、$\mu_h\ge2$ 個の違う列が入り、どれも正の確率を持ち（F4 の1）、未来の分布は互いに違う（F0 の5）。$D_n$ が十分なら、この区分の全ての列の未来の分布が、区分のもとでの分布（それらを正の重みで混ぜたもの）に等しくなければならない。すると全ての列の分布が同じになり、矛盾する。
  - 3: $\mu_h=0$ なら1。$\mu_h=2$ なら、全部0の列は互いに補数の二つだけで、$B$ が違うので、$(B,D_n)$ で区別できる。ほかの列は F3 で区別できる。$\mu_h\ge4$ なら、全部0の列が四つ以上あり、$B$ は二通りなので、同じ $(B,D_n)$ を持つ違う列が二つある。十分でないことは、2と同じ混合の議論による。一対一のとき、違う値が違う未来の分布を与えることは、F0 の5。
  - 4: $\mu_h\le2$ のとき、$(B,D_n)$ は到達可能な列と一対一である（3）。前の定理の $(B,H)$ も、到達可能な列と一対一である（前の定理の R2 の4）。どちらの区分も、列を一つずつに分けた区分である。$\square$
- **土台の定理.** causal state が最小の十分統計量であること（Shalizi–Crutchfield。偏差帯形の対応表 E、前回 `arxiv-cond-mat9907176-computational-mechanics.txt` の908-910行と1048-1054行、原典。背景で、十分性と最小性は上で直接に証明した）。
- **確かめる check.** `gap_condition_matches_bijection`（「$G_h\le\eta_h$」「$\mu_h=0$」「全部0の列が無い」「$D_n$ の値の種類が列の数に等しい」の真偽が全部同じ。「$(B,D_n)$ の値の種類が列の数に等しい」の真偽が「$\mu_h\le2$」と同じ）、`state_risk_equals_full_history`、`future_partition_separates_states`。
- **境界.** 状態は到達可能な列と一対一で（無理数なら $2n$ 個）、圧縮ではない。この族では、同じ未来の分布を持つ二つの列が無いので、まとめることのできる列は一つも無い。$D_n$ は $h$ 個の数の組で、低い次元の要約ではない。4は、二つの文書の命題を並べただけで、新しい内容を足さない。check は置かない（前の定理の $H$ を実装し直さない）。

#### F6 — すき間の条件を満たす観測の数は、無限にある

- **仮定.** $\alpha$ は無理数。
- **結論.**
  1. $h\to\infty$ で $G_h\to0$。
  2. $\lVert h\alpha\rVert\ge\frac14$ となる $h$ は無限にある。したがって、$G_h\le\frac14\le\eta_h$ となる $h$、つまりすき間の条件を満たす $h$ は、無限にある。
  3. すき間の条件を満たさない $h$ の集合の密度は0である。
- **証明.**
  - 1: $P_h\subseteq P_{h+1}$ なので、$G_h$ は $h$ について増えない。整数 $N\ge2$ をとる。$N+1$ 個の数 $\mathrm{frac}(j\alpha)$（$0\le j\le N$）を、$N$ 個の区間 $[\frac iN,\frac{i+1}N)$ に入れると、同じ区間に二つ入る（鳩の巣原理）。その二つの添字の差 $q$ は $1\le q\le N$ で、$\rho=\lVert q\alpha\rVert<\frac1N$。$\alpha$ は無理数なので $\rho>0$。$K=\lceil1/\rho\rceil$ とおく。点 $\mathrm{frac}(-iq\alpha)$（$i=0,1,\dots,K$）は、0から始めて、同じ向きに $\rho$ ずつ進む。$K\rho\ge1$ なので、$K$ 歩のうちに一周し、最初の $K$ 個の点（$i<K$）の隣どうしの間は、最後の点から0へ戻る間（$1-(K-1)\rho\le\rho$）も含めて、全て $\rho$ 以下である。$h>Kq$ なら、$P_h$ はこの点を全部含む（$iq<h$）ので、$G_h\le\rho<\frac1N$。$N$ は任意だから $G_h\to0$。
  - 2: $\lVert u\rVert\le\frac14$ なら $\lVert2u\rVert=2\lVert u\rVert$ である（$u\equiv\pm y$、$0\le y\le\frac14$ なら $2u\equiv\pm2y$ で、$2y\le\frac12$）。$\lVert h\alpha\rVert\ge\frac14$ となる $h$ が有限個しか無いとすると、ある $h_0$ から先の全ての $h$ で $y=\lVert h\alpha\rVert\in(0,\frac14)$。$h\ge h_0$ を一つとり、$2^jy\ge\frac14$ となる最小の $j\ge1$ をとると、$2^{j-1}y<\frac14$ なので、上の等式を $j$ 回使って $\lVert2^jh\alpha\rVert=2^jy\in[\frac14,\frac12)$。$2^jh\ge h_0$ なので矛盾する。1により、十分大きい全ての $h$ で $G_h\le\frac14$ だから、そのうち $\lVert h\alpha\rVert\ge\frac14$ となる無限個の $h$ で、すき間の条件が成り立つ。
  - 3: 整数 $L\ge2$ に対し、$\varepsilon_L=\frac12\min_{1\le j<L}\lVert j\alpha\rVert>0$ とおく。1により、ある $h_L$ から先の全ての $h$ で $G_h\le\varepsilon_L$。$h\ge h_L$ が条件を満たさないなら、$\eta_h<G_h\le\varepsilon_L$。そのような二つ $h<h'$ については $\lVert(h'-h)\alpha\rVert\le\lVert h'\alpha\rVert+\lVert h\alpha\rVert<2\varepsilon_L=\min_{1\le j<L}\lVert j\alpha\rVert$ なので、$h'-h\ge L$。よって、$h_L$ から先で条件を満たさない $h$ は、$L$ 以上ずつ離れており、上密度は $\frac1L$ 以下である。$L$ は任意だから、密度は0である。$\square$
- **土台の定理.** 使わない（鳩の巣原理だけ）。背景として、一様分布定理（偏差帯形の対応表 C、今回 `tao-254b-notes1-equidistribution.md` の50、96、102行、再掲）と三距離定理（同 D、今回 `arxiv-1612.04906-marklof-strombergsson-three-gap.txt` の5-7行、再掲）。
- **確かめる check.** 極限の命題なので、有限の計算では確かめることができない。check は無い。計算で確かめるのは、条件ごとの F5 の1の同値（`gap_condition_matches_bijection`）だけである。
- **境界.** 「観測の数」は $n=2h$ で、密度は $h$ について数える。条件を満たさない $h$ が無限にあるかは、証明しない（9節の注）。

#### F7 — 基準との比較（N4）

- **仮定.** 回転コイン族、$n=2h$、$h\ge1$。
- **結論.**
  1. $R(B,D_n)\le R(\mathrm{face})=\beta(1-\beta)$。狭義になるのは、$h\alpha$ が整数でないとき、かつそのときに限る。無理数なら、いつも狭義である。log risk も同じ。
  2. $\mu_h\le2$ なら $R(B,D_n)=R(B,V_n,D_n)=R_H(n)$。$\mu_h=0$ なら $R(D_n)=R_H(n)$ でもある。
  3. $\mu_h\le2$ のとき、$R(B,D_n)<R(\mathrm{run})$ となるのは、$\mathrm{frac}(1/\beta)\ne0$ かつ $n\ge2\lfloor1/\beta\rfloor+1$ のとき、かつそのときに限る。
  4. 観測した列のどの関数 $G$ についても $R(G)\ge R_H(n)$。
- **証明.**
  - 1: $B$ は $(B,D_n)$ の関数なので、不等式は P0 と F0 の3。$h\alpha$ が整数なら $\eta_h=0$ で、$D_n$ は定数（F2）だから、等しい。$\eta_h>0$ とする。
    - $h=1$ のとき。$(B,D_2)=(x_1,\ x_0-x_1)$ は列 $(x_0,x_1)$ と一対一なので、$R(B,D_2)=R_H(2)$。F0 の4で計算する。$P_2=\{0,\ \frac12-\alpha,\ \frac12,\ 1-\alpha\}$、$c=1-2\alpha$。$\alpha<\frac14$ なら $c\in(\frac12,1-\alpha)$ で、$a=\frac12-2\alpha$、$b=\alpha$、$R_H(2)=\frac{\beta(1-2\beta)}{1-\beta}$。これが $\beta(1-\beta)$ より小さいことは、$\beta^2>0$ と同じである。$\alpha=\frac14$ なら $c=\frac12\in P_2$ で $R_H(2)=0$。$\alpha>\frac14$ なら $c\in(\frac12-\alpha,\frac12)$ で、$a=\frac12-\alpha$、$b=2\alpha-\frac12$、$R_H(2)=\frac{(1-\beta)(2\beta-1)}{\beta}$。これが $\beta(1-\beta)$ より小さいことは、$(1-\beta)^2>0$ と同じである。
    - $h\ge2$ のとき。F4 の1で、$P_h$ の点 $p=\mathrm{frac}(u-s\alpha)$（$u\in\{0,\frac12\}$、$s<h$）に付けた弧の、もう一方の端を見る。$\omega_h\le\frac12$ なら $p-\eta_h\equiv u-(s+h)\alpha$、$\omega_h>\frac12$ なら $p+\eta_h\equiv u-(s+h)\alpha$（$\eta_h\equiv-h\alpha$）で、どちらの場合も、もう一方の端は $P_{2h}$ の点 $\mathrm{frac}(u-(s+h)\alpha)$ である。弧は、両端が $P_{2h}$ の点で、長さ $\eta_h>0$ の半開の区間だから、$P_{2h}$ の区画の和集合で、$p$ に接する区画（手前に付ける場合は $p$ で終わる区画、先に付ける場合は $p$ から始まる区画）を含む。違う $p$ に接する区画は違う。弧は $N$ に含まれるので、$D_n\not\equiv0$ となる $P_{2h}$ の区画（列）は $\lvert P_h\rvert=2\min(h,q_\beta)\ge4$ 個以上ある（$q_\beta\ge2$）。一方、次のコイン $x_n$ が決まらない列は、内側に $c=\mathrm{frac}(-n\alpha)$ か $c+\frac12$ を持つ区画だけで、高々2個である（F0 の4）。したがって、$D_n\not\equiv0$ で、$x_n$ が決まっている列がある。その列は、F3 により $(B,D_n)$ の一つの区分をなし、正の確率を持ち、そこでの予測は0か1である。現在の面だけの予測は $\beta$ か $1-\beta$ で、0でも1でもない。P0 から差は正である。
    - $\alpha$ が無理数なら $h\alpha$ は整数でない。log risk の狭義の改善は、同じ判定（P0）から従う。
  - 2: F5 の3と1により、$(B,D_n)$（$\mu_h=0$ なら $D_n$ も）が作る区分は、列を一つずつに分けた区分である。$V_n$ を足しても変わらない。
  - 3: 2により $R(B,D_n)=R_H(n)$。前の定理の R5 の6（$R_H(n)<R(\mathrm{run})$ となるのは、$\theta=\mathrm{frac}(1/\beta)\ne0$ かつ $n\ge2m_\beta+1$、$m_\beta=\lfloor1/\beta\rfloor$ のとき、かつそのときに限る）を、そのまま言い換えただけである。$\mu_h\le2$ の仮定は、$R(B,D_n)=R_H(n)$ を言うためだけに使う。
  - 4: 列の全体は、$G$ を関数として持つ。P0。$\square$
- **土台の定理.** 前の定理の R5 の6（`research/band-nuts-theorem.md`。Projectの中の証明。独立の評価で、命題と証明に誤りの指摘は無かった）。P0。
- **確かめる check.** `strict_over_face_matches_theorem`（「$R(B,D_n)<R(\mathrm{face})$」の真偽が「$\eta_h\ne0$」と同じ）、`state_risk_equals_full_history`（$\mu_h\le2$ のとき）、`strict_over_run_matches_theorem`（$\mu_h\le2$ のとき）、`no_predictor_beats_full_history`、`face_risk_closed_form`。
- **境界.** `count`、`count_face`、`markov_k`、$(B,V)$ との比較と、$\mu_h\ge4$ のときの `run`、列の全体との比較は、条件ごとの厳密な値を報告するだけで、命題にしない（5節）。$D_n$ だけ（$B$ を足さない）の予測は、現在の面の基準と入れ子にならず、すき間の条件を満たさない条件では、現在の面の基準より悪くなることがある（5.3節）。$1/\beta$ が整数の族（周期ネックレスの族を含む）では、連の長さの基準に対する改善は0である。

#### F8 — 粗い特徴

- **仮定.** 回転コイン族、$n=2h$。
- **結論.**
  1. $R_H(n)\le R(B,D_n)\le R(B,Z_n)\le R(B,s^*)\le R(\mathrm{face})$。$R(B,D_n)\le R(B,\Sigma_n)\le R(\mathrm{face})$。
  2. 全てのコインの反転で変わらない特徴 $G$（$Z_n$、$s^*$、$\lvert D_n\rvert$ など）だけを使うと、どの区分でも $P(x_n=1\mid G)=\frac12$ で、$R(G)=\frac14$。
- **証明.**
  - 1: $Z_n$ と $\Sigma_n$ は $D_n$ の関数、$s^*$ は $Z_n$ の関数、$B$ は $(B,s^*)$ と $(B,\Sigma_n)$ の関数である。P0 を順に使う。左端は F7 の4。
  - 2: $\Phi\mapsto\Phi+\frac12$ は、一様な法則を保ち、$x_n$ を含む全てのコインを反転し（F0 の2）、$G$ の値を変えない（$Z_n$、$s^*$ については F1 の5）。よって、どの値 $g$ についても $P(x_n=1,G=g)=P(x_n=0,G=g)$。$\square$
- **土台の定理.** P0。
- **確かめる check.** `coarse_chain_holds`（1の不等式と、$R(B,V,D_n)\le R(B,D_n)$、$R(B,V,D_n)\le R(B,V)\le R(\mathrm{face})$）、`complement_symmetry`（どの列も補数の列が同じ確率で出る。$Z_n$ だけの区分と $s^*$ だけの区分のそれぞれで、次が表の確率がちょうど $\frac12$）。
- **境界.** 粗い特徴について言えるのは、この二つと、F9（周期ネックレスの族）だけである。$(B,Z_n)$ や $(B,s^*)$ が現在の面の基準に狭義に勝つこと、列の全体に届くことは、命題にしない。成り立たない条件がある（5.6節）。偏りの符号の並び $\Sigma_n$ が $D_n$ と同じ区分を作ることも、命題にしない（登録した88件では、区分の数は全部同じだった。証明は無い）。

#### F9 — 周期ネックレスの族での対応

- **仮定.** $\alpha=1/(4k)$、$n=4k$、$h=2k$（$k\ge1$）。
- **結論.** $\eta_h=\frac12$ で、すき間の条件を満たす。$e_s=1-2x_s$。$Z_n$ はちょうど一つの位置で、証明済みの切断指紋 $C_N=(k-\phi)\bmod2k$（$\phi=\lfloor4k\Phi\rfloor$）に等しい。したがって $s^*=C_N$。値は、状態が $4k$、$R(\mathrm{face})=\frac{2k-1}{4k^2}$、$R(B,Z_n)=R(B,s^*)=R(D_n)=R(B,D_n)=R(\mathrm{run})=R_H=0$、$R(B,V)=R(\mathrm{face})$。
- **証明.** $h\alpha=\frac12$ なので $\omega_h=\eta_h=\frac12$ で、F2 から $e_s=1-2x_s$。$q_\beta=2k=h$ なので、$P_h$ は間隔 $\frac1{4k}$ の格子（F4 の5の証明）で、すき間 $\frac1{4k}\le\frac12$ は長くない。$\Phi\in[\frac{\phi}{4k},\frac{\phi+1}{4k})$ なので、$\mathrm{frac}(\Phi+\frac{t}{4k})\ge\frac12$ は $(\phi+t)\bmod4k\ge2k$ と同じで、$x_t=w_k((\phi+t)\bmod4k)$（$w_k=0^{2k}1^{2k}$）。これは、証明済みの周期ネックレスの族の定義である。観測した $4k$ 枚は一周期なので、どの列でも $T=2k$ で、$d(s)=0$ は $c(s)=k$ と同じである。始まりが $s\in[0,2k)$ の線形の窓は、位置 $s,\dots,s+2k-1\le4k-2$ を使い、巻きつかないので、一周期を円環にしたときの窓と同じである。円環の位置 $u=(\phi+s)\bmod4k$ から始まる長さ $2k$ の窓の表の数は、$u\le2k$ なら $u$、そうでなければ $4k-u$ で、$k$ になるのは $u=k$ と $u=3k$ だけである。二つは $2k$ だけ離れているので、$s\in[0,2k)$ に入るのは一つで、$s=(k-\phi)\bmod2k$。よって $Z_n=\{C_N\}$。状態の数は $2\min(4k,2k)=4k$（F0 の1）。$R(\mathrm{face})=\beta(1-\beta)=\frac1{2k}(1-\frac1{2k})$。$c=\mathrm{frac}(-n\alpha)=0\in P_n$ なので $R_H=0$（F0 の4）。$\mu_h=0$ なので $R(D_n)=R(B,D_n)=0$（F7 の2）。$C_N$ は $\phi\bmod2k$ を決め、残る二つの候補 $\phi$、$\phi+2k$ は現在の面 $x_{n-1}=w_k((\phi-1)\bmod4k)$ が逆なので、$(B,Z_n)$ は列を決め、$R(B,Z_n)=R(B,s^*)=0$。$1/\beta=2k$ は整数なので、前の定理の R5 の6から $R(\mathrm{run})=R_H=0$。表は、$4k$ を法として続く $2k$ 個の時刻にあり、$4k$ は偶数なので、偶数の時刻と奇数の時刻に $k$ 個ずつ入る。$V_n$ は定数で、$R(B,V)=R(\mathrm{face})$。$\square$
- **土台の定理.** `research/cyclic-necklace-nuts-theorem.md` の補題3と、切断指紋の定義（3.2節。Projectの中の証明）。前の定理の R3 と R5 の6（`research/band-nuts-theorem.md`）。
- **確かめる check.** `cyclic_reproduction`、`cyclic_fingerprint_correspondence`（観測した列だけから、線形の窓の $Z_n$ と、一周期を円環にした窓の公平な始まりを別々に求める。どの列でも、$Z_n$ がちょうど一つの位置で、円環の公平な始まりがちょうど二つで、どちらも $2k$ で割った余りが $Z_n$ の位置に等しく、$e_s=1-2x_s$）。適用は、ラベルではなく値（$\alpha=1/(4k)$ かつ $n=4k$）で決める。
- **境界.** 証明済みの切断指紋（公平な位置）との一致は、$\alpha=1/(4k)$、$n=4k$ に限る。周期の族では、公平な切れ目の位置と現在の面だけで足りる。無理数の族では、位置だけでは足りない条件がある（F8、5.6節）。同じ族でも、ちょうど二周期を観測すると（$n=8k$）、特徴は定数になる（F4 の5）。

#### F10 — 負の対照

- **仮定.** $x_0,x_1,\dots$ は独立な公平コイン。特徴は、3.1節の定義どおりに、任意の二値列に対して計算する。
- **結論.** 観測した列のどの関数 $G$ についても $P(x_n=1\mid G)=\frac12$、$R(G)=\frac14$、log riskは1 bitで、どの特徴を足しても改善は0である。$D_n$ の値は $3^h$ 種類、$(B,D_n)$ の値は $4\cdot3^{h-1}$ 種類である。
- **証明.** $x_n$ は $(x_0..x_{n-1})$ と独立で、$G$ はその関数だからである。区分の数は、組 $(x_s,x_{s+h})$ ごとに $e_s$ が三通り（$00$ と $11$ が0、$01$ が $+1$、$10$ が $-1$）で、$D_n$ と $e$ が互いに決まる（F1 の3）ことによる。$s=h-1$ の組は $B=x_{2h-1}$ を含み、$(e_{h-1},B)$ は四通り（$e_{h-1}=0$ のとき $B$ が二通り）である。$\square$
- **土台の定理.** 無し（独立性だけを使う）。
- **確かめる check.** `all_prefixes_kept`、`every_bucket_exactly_half`、`every_risk_is_quarter`、`iid_class_counts_match`、`necklace_bisection_exists`（6節）。
- **境界.** 独立なコインの次の一回を $\frac12$ より良く当てるとは主張しない。区分のどこかで確率が $\frac12$ からずれたら、支持ではなく、特徴が $x_n$ を見ている実装の誤りとして扱う。

## 4. 統合形の六項目との対応

`harness/EVALUATION.md` の「ナッツ予想の統合形を証明済みとする合格条件」の各項目に、命題を対応づける。対象は、回転コイン族の無理数の回転数と、すき間の条件を満たす偶数の観測の数である（F6 により、回転数ごとに密度1）。見込みは、設計と提案の段階のもので、確定するのは、Reviewerの評価と本人の判断の後である。この文書は、確定した判定を書かない。

| 項目 | 対応する命題 | 見込み | 但し書き |
| --- | --- | --- | --- |
| 1 選択収束 | 前の定理の R1、R1b（同じ族、同じ $V_n$） | 満たす（引き継ぎ） | 今回は、新しい証明も計算も足さない。前の定理の但し書き（時刻だけで決まる等差数列の規則に限る。無理数の極限は引用に依る）が、そのまま付く。$V$ は、$\mu_h\le2$ では予測に何も足さない（F7 の2） |
| 2 公平構造予測 | F1、F2、F3、F4、F7 の1 | **条件つき** | 下の「項目2」。条件は三つで、三つとも採らなければ満たさない |
| 3 最小予測状態 | F0 の5、F5 | **文言では満たさない。** 実質は下の「項目3」 | 前の二つの定理より、一段不利である |
| 4 一般未来情報抽出 | F7、F6 | 満たす | 族は $\alpha$ で連続に変わる。現在の面の基準に対しては、全ての無理数と全ての偶数の $n$ で狭義。連の長さの基準に対しては、$\mu_h\le2$ かつ $n\ge2\lfloor1/\beta\rfloor+1$ で狭義。個数、直近 $k$ 個、$(B,V)$ に対しては値の報告だけ。差を担うのは $C$（$D_n$）である |
| 5 IIDで0、列の全体を超えない | F10、F7 の4 | 満たす | — |
| 6 独立の導出と実装、複数の条件、未調整holdout | 8節の手続き | 実行で確かめる | 結果は、この文書には書かない。holdoutは、証明した式を別の条件で厳密に計算し直すもので、統計的な再現ではない |

### 項目2（公平構造予測）

項目の文は「Necklace Splittingの公平分割構造からprefix-only $C_n$ を導き、適切な基準情報後にも未来分布へ追加情報を持つ条件を定理拡張または系として示す」である。

見込みは**条件つき**である。次の三つの読み方を全部採った場合に限り、満たす。三つとも採らなければ満たさない（一つでも採らない読み方では、満たさない）。

- (i) 基準を、現在の面と読むこと。正準定義（`research/nuts-conjecture.md` の N2）の式のとおりに $(B,V)$ と読めば、満たさない。
- (ii)「公平分割構造」を、公平な切れ目の位置ではなく、全ての切り方の偏りの値まで広げて読むこと。
- (iii)「定理拡張または系」を、Necklace Splitting の定理の系ではなく、族についての定理と読むこと。

材料は次のとおりである。

- **特徴の導出.** $C_n=D_n$ は、観測した列そのものを、切れ目二つで二人に分ける全ての切り方（半分の窓）について、偏りを並べたものである。二人・二色の Necklace Splitting の証明は、この関数が0になる点を探す（F1。原典の行は、Alon–West の58-60行と187-199行）。観測した列だけから計算でき、回転数も使わない。
- **条件の定理化（基準が現在の面の場合）.** 現在の面の後で狭義に情報を足すのは、$h\alpha$ が整数でないとき、かつそのときに限る（F7 の1）。全未来に十分になるのは、すき間の条件のとき、かつそのときに限る（F5）。
- **正準定義の N2 の式は、命題にしていない。成り立たない条件がある.** N2 の式は $I(Y;C_n\mid B_n,V_n)>0$ で、$(B,V)$ の後で $C$ が足す分である。登録した条件のうち21件で、この分（結果のファイルの `ablation` の `C_after_BV`）は0である。特徴が定数でない条件に限っても10件ある（5.5節の表の太字の0）。探索の条件では、$\alpha=\frac16$ の $n=4$、$\alpha=\frac38$ の $n=6$、$\alpha=(3-\sqrt5)/2$ の $n=2$ が、その例である。大きい $n$ で成り立つかは、証明も反例も無い。
- **定理が出した答え.** 正準定義は「どの存在・位置・切断数・配分が未来分布を制約するのか」を導くことを求めている。この定理の答えは、「公平な切れ目の存在でも、位置でも、数でもなく、全ての切り方の偏りの値」である。公平な切れ目の位置だけ（$Z_n$、$s^*$）は、$B$ を足さなければriskがちょうど $\frac14$ で（F8 の2）、$B$ を足しても、現在の面に何も足さない条件がある（5.6節）。「公平分割構造」を、公平な切れ目の存在、位置、数、配分に限って読むなら、周期ネックレスの族の外では、満たさない。
- **対応の相手.** 前の定理（偏差帯形）は、公平な半分の窓との対応を $\alpha=1/(4k)$ に限っていた。今回対応がつくのは、半分の窓の偏りの値の全体である。証明済みの切断指紋（公平な位置）との一致は、今回も $\alpha=1/(4k)$、$n=4k$ に限る（F9）。証明済みの周期ネックレス形で N2 を担ったのは、公平な切れ目の位置で、基準は現在の面で、$V$ は定数だった。その先例と同じ読み方が、そのまま通るのは、F9 の範囲だけである。
- **予測の力の出どころ.** 予測の力は、Necklace Splitting の定理（公平な分け方があること）からは出ない。出どころは、回転という法則である。F3 の証明は、定理を使わない。
- **通常の特徴との関係.** $D_n$ は、$h$ 枚離れた二枚の差の並びと同じ情報で（F1 の3）、通常の特徴である。隣どうしの差の並びと現在の面は、法則を使わなくても、どの二値列でも列を決める。$D_n$ は、任意の二値列の上では列を決めず、族の中でも、すき間の条件を満たさない $h$ では列を決めない。優位ではない。

### 項目3（最小予測状態）

項目の文は「$(B_n,V_n,C_n)$ が全未来分布に十分で、同じ予測能力を保つ状態の中で最小であることを示す。全履歴を一意に符号化するだけでは不合格とする」である。文言と実質を分けて書く。

- **文言.** 項目の二つ目の文（全履歴を一意に符号化するだけでは不合格）に当たる。すき間の条件のもとで、$D_n$ は、族の中で、観測した列と一対一である（F5 の1）。文言では、満たさない。
- **実質.** すき間の条件（$B$ を足すなら $\mu_h\le2$）のもとで、$D_n$ が作る区分は、最小の予測状態の区分と一致する（F5、F0 の5）。ただし、この族では、同じ未来の分布を持つ二つの列が無く、まとめることのできる列が一つも無いので、最小性の中身は薄い。どの一対一の書き方にも、同じことが言える。記述は $h$ 個の数の組で、観測とともに長くなり、正準定義の N3 が求める「低次元または有限記述」ではない。前の定理の状態 $(B,H)$ は、同じ区分を二つの数で書く（F5 の4）。前の二つの定理より、一段不利である。
- **三つ組と範囲.** 項目の主語は三つ組 $(B,V,C)$ である。$\mu_h\ge4$ の $n$ では、三つ組でも十分でない条件がある（登録した22件のうち21件で、$R(B,V,D_n)>R_H(n)$。5.4節）。$\mu_h\le2$ では、$V$ は何も足さない（F7 の2）。$\mu_h=0$ では、$B$ も要らない。成り立つ $h$ は密度1だが（F6）、全部ではない。
- **そのほかの材料.** 任意の二値列の上では、$D_n$ は列を一意に符号化しない（$4^h$ 個の列に対して $3^h$ 種類。F10）。一対一になるのは、族の中だけである。ただし、項目が問うのは族の中での状態なので、不合格の文を外す材料としては弱い。

### まとめ

満たすと言い切ることのできない項目は、項目2と項目3である。したがって、この文書は、周期を持たない族で統合形を証明済みとは書かない。前の定理の項目2の判定（部分的）は、前の定理の特徴（切り上げの数）についての判定であり、書き換えない。

N1–N4 との対応は次のとおりである。

| 命題 | 今回証明する対象 | 境界 |
| --- | --- | --- |
| N1 | 新しい命題は無い。前の定理の R1、R1b を引く | $V$ は $\mu_h\le2$ で冗長 |
| N2 | 二人・二色の Necklace Splitting の証明が0を探す関数 $d$ を並べた $D_n$ が、全部0でない限り、列を決める（F1〜F4）。$\alpha=1/(4k)$、$n=4k$ では、0の位置が証明済みの切断指紋になる（F9） | 定理そのものの系ではない。向かい合う差と同じ情報。公平な切れ目の位置だけでは足りない条件がある。$(B,V)$ の後で足す分は、命題にしていない |
| N3 | すき間の条件のもとで、$D_n$ は全未来の分布に十分で、違う値は違う未来の分布を与える（F5）。条件を満たす $h$ は密度1（F6） | 状態は列と一対一で、圧縮ではない。$h$ 個の数の組である |
| N4 | $R(B,D_n)<R(\mathrm{face})$（$h\alpha$ が整数でない限り）。$\mu_h\le2$ なら $R(B,D_n)=R_H(n)$（F7） | 列の全体を使う予測との差は0以上（F7 の4）。独立なコインでは0（F10） |

## 5. 基準ごとのrisk

値は、登録した条件を実装Aで計算した結果（[`results/fair_cut_nuts_theorem_exact.json`](../results/fair_cut_nuts_theorem_exact.json)）から写した。分数と $\sqrt d$ を含む式は、厳密な値である。小数は、artifact の `meta.display` にある表示用の値で、Brier riskと差は厳密な値を小数10桁に四捨五入したもの、log risk（bits）は浮動小数点で計算したものである。小数は証拠にも照合にも使わない。厳密な値が長い欄は「長い（artifact）」と書いた。その値は、artifact の `results` の `predictors.<名前>.brier` にある。

読み方の決まり:

- 登録した回転の条件は88件（探索29、validation 59）で、無理数の回転数が36件、有理数が42件、周期ネックレスの条件（`rot-cyc`）が10件である。表は、この順に、回転数ごとに $n$ の昇順で並べる。
- すき間の条件を満たす条件（60件）と満たさない条件（28件。$\mu_h=2$ が6件、$\mu_h\ge4$ が22件）を、同じ表に並べる。特徴が定数になる条件（$h\alpha$ が整数。11件）も省かない。
- 主張する比較は、命題で条件を示したものだけである（`face`、$\mu_h\le2$ のときの `run` と `full_history`）。それ以外は、値を報告するだけである。勝てない基準と、等しくなる基準を省かない。
- 今回の改善は、情報を落とした基準に対するものである。観測した列の全体を正しい法則のもとで使う予測に対しては、差は0以上である。

### 5.1 条件と、導かれる量

「全部0の列の数」は方法Eの値、$\lvert P_h\rvert$、$G_h$、$\mu_h$ は方法Fの値である。全ての条件で、全部0の列の数は $\mu_h$ に等しく、全部0の確率は $\sum_i(g_i-\eta_h)_+$ に等しい（`zero_probability_closed_form`）。

| 条件 | 区分 | $\alpha$ | $n$ | $\eta_h$ | $\lvert P_h\rvert$ | $G_h$ | $\mu_h$ | すき間の条件 | 列の数 | 全部0の列の数 | 全部0の確率 | $D_n$ の値の種類 | $(B,D_n)$ の値の種類 | 状態を分ける未来の長さ |
| --- | --- | --- | ---: | --- | ---: | --- | ---: | --- | ---: | ---: | --- | ---: | ---: | ---: |
| `rot-irr:d=2:c=4:n=18` | 探索 | $-\frac{1}{4} + \frac{1}{4}\sqrt{2}$ | 18 | $\frac{13}{4} - \frac{9}{4}\sqrt{2}$ | 18 | $\frac{3}{2} - \sqrt{2}$ | 10 | 満たさない | 36 | 10 | $-\frac{35}{2} + \frac{25}{2}\sqrt{2}$ | 27 | 28 | 32 |
| `rot-irr:d=2:c=4:n=30` | 探索 | $-\frac{1}{4} + \frac{1}{4}\sqrt{2}$ | 30 | $\frac{23}{4} - \frac{15}{4}\sqrt{2}$ | 30 | $\frac{13}{4} - \frac{9}{4}\sqrt{2}$ | 0 | 満たす | 60 | 0 | $0$ | 60 | 60 | 32 |
| `rot-irr:d=2:c=3:n=4` | validation | $-\frac{1}{3} + \frac{1}{3}\sqrt{2}$ | 4 | $-\frac{2}{3} + \frac{2}{3}\sqrt{2}$ | 4 | $\frac{5}{6} - \frac{1}{3}\sqrt{2}$ | 2 | 満たさない | 8 | 2 | $3 - 2\sqrt{2}$ | 7 | 8 | 4 |
| `rot-irr:d=2:c=3:n=8` | validation | $-\frac{1}{3} + \frac{1}{3}\sqrt{2}$ | 8 | $\frac{7}{3} - \frac{4}{3}\sqrt{2}$ | 8 | $-\frac{1}{3} + \frac{1}{3}\sqrt{2}$ | 0 | 満たす | 16 | 0 | $0$ | 16 | 16 | 8 |
| `rot-irr:d=2:c=3:n=22` | validation | $-\frac{1}{3} + \frac{1}{3}\sqrt{2}$ | 22 | $\frac{17}{3} - \frac{11}{3}\sqrt{2}$ | 22 | $-\frac{11}{6} + \frac{4}{3}\sqrt{2}$ | 0 | 満たす | 44 | 0 | $0$ | 44 | 44 | 32 |
| `rot-irr:d=2:c=3:n=56` | validation | $-\frac{1}{3} + \frac{1}{3}\sqrt{2}$ | 56 | $\frac{40}{3} - \frac{28}{3}\sqrt{2}$ | 56 | $\frac{10}{3} - \frac{7}{3}\sqrt{2}$ | 0 | 満たす | 112 | 0 | $0$ | 112 | 112 | 32 |
| `rot-irr:d=2:c=3:n=144` | validation | $-\frac{1}{3} + \frac{1}{3}\sqrt{2}$ | 144 | $34 - 24\sqrt{2}$ | 144 | $\frac{17}{2} - 6\sqrt{2}$ | 0 | 満たす | 288 | 0 | $0$ | 288 | 288 | 256 |
| `rot-alg:d=2:a=-1:b=1:n=34` | 探索 | $-1 + \sqrt{2}$ | 34 | $-24 + 17\sqrt{2}$ | 34 | $-\frac{31}{2} + 11\sqrt{2}$ | 12 | 満たさない | 68 | 12 | $102 - 72\sqrt{2}$ | 57 | 58 | 32 |
| `rot-alg:d=2:a=-1:b=1:n=40` | 探索 | $-1 + \sqrt{2}$ | 40 | $-28 + 20\sqrt{2}$ | 40 | $-\frac{31}{2} + 11\sqrt{2}$ | 0 | 満たす | 80 | 0 | $0$ | 80 | 80 | 64 |
| `rot-alg:d=2:a=-1:b=1:n=58` | 探索 | $-1 + \sqrt{2}$ | 58 | $-41 + 29\sqrt{2}$ | 58 | $-\frac{65}{2} + 23\sqrt{2}$ | 58 | 満たさない | 116 | 58 | $2379 - 1682\sqrt{2}$ | 59 | 60 | 64 |
| `rot-irr:d=5:c=2:n=4` | validation | $-1 + \frac{1}{2}\sqrt{5}$ | 4 | $-2 + \sqrt{5}$ | 4 | $\frac{3}{2} - \frac{1}{2}\sqrt{5}$ | 2 | 満たさない | 8 | 2 | $7 - 3\sqrt{5}$ | 7 | 8 | 4 |
| `rot-irr:d=5:c=2:n=8` | validation | $-1 + \frac{1}{2}\sqrt{5}$ | 8 | $-4 + 2\sqrt{5}$ | 8 | $\frac{7}{2} - \frac{3}{2}\sqrt{5}$ | 0 | 満たす | 16 | 0 | $0$ | 16 | 16 | 4 |
| `rot-irr:d=5:c=2:n=22` | validation | $-1 + \frac{1}{2}\sqrt{5}$ | 22 | $-12 + \frac{11}{2}\sqrt{5}$ | 22 | $-\frac{11}{2} + \frac{5}{2}\sqrt{5}$ | 0 | 満たす | 44 | 0 | $0$ | 44 | 44 | 32 |
| `rot-irr:d=5:c=2:n=56` | validation | $-1 + \frac{1}{2}\sqrt{5}$ | 56 | $-31 + 14\sqrt{5}$ | 56 | $\frac{9}{2} - 2\sqrt{5}$ | 0 | 満たす | 112 | 0 | $0$ | 112 | 112 | 64 |
| `rot-irr:d=5:c=2:n=144` | validation | $-1 + \frac{1}{2}\sqrt{5}$ | 144 | $-80 + 36\sqrt{5}$ | 144 | $\frac{123}{2} - \frac{55}{2}\sqrt{5}$ | 0 | 満たす | 288 | 0 | $0$ | 288 | 288 | 128 |
| `rot-alg:d=5:a=3/2:b=-1/2:n=2` | 探索 | $\frac{3}{2} - \frac{1}{2}\sqrt{5}$ | 2 | $\frac{3}{2} - \frac{1}{2}\sqrt{5}$ | 2 | $\frac{1}{2}$ | 2 | 満たさない | 4 | 2 | $-2 + \sqrt{5}$ | 3 | 4 | 2 |
| `rot-alg:d=5:a=3/2:b=-1/2:n=8` | 探索 | $\frac{3}{2} - \frac{1}{2}\sqrt{5}$ | 8 | $-4 + 2\sqrt{5}$ | 8 | $\frac{7}{2} - \frac{3}{2}\sqrt{5}$ | 0 | 満たす | 16 | 0 | $0$ | 16 | 16 | 4 |
| `rot-alg:d=5:a=3/2:b=-1/2:n=10` | 探索 | $\frac{3}{2} - \frac{1}{2}\sqrt{5}$ | 10 | $-\frac{11}{2} + \frac{5}{2}\sqrt{5}$ | 10 | $-1 + \frac{1}{2}\sqrt{5}$ | 8 | 満たさない | 20 | 8 | $36 - 16\sqrt{5}$ | 13 | 14 | 16 |
| `rot-alg:d=5:a=3/2:b=-1/2:n=16` | 探索 | $\frac{3}{2} - \frac{1}{2}\sqrt{5}$ | 16 | $9 - 4\sqrt{5}$ | 16 | $-1 + \frac{1}{2}\sqrt{5}$ | 8 | 満たさない | 32 | 8 | $-107 + 48\sqrt{5}$ | 25 | 26 | 16 |
| `rot-alg:d=5:a=3/2:b=-1/2:n=24` | 探索 | $\frac{3}{2} - \frac{1}{2}\sqrt{5}$ | 24 | $-13 + 6\sqrt{5}$ | 24 | $-\frac{11}{2} + \frac{5}{2}\sqrt{5}$ | 0 | 満たす | 48 | 0 | $0$ | 48 | 48 | 32 |
| `rot-alg:d=5:a=3/2:b=-1/2:n=64` | 探索 | $\frac{3}{2} - \frac{1}{2}\sqrt{5}$ | 64 | $36 - 16\sqrt{5}$ | 64 | $\frac{9}{2} - 2\sqrt{5}$ | 0 | 満たす | 128 | 0 | $0$ | 128 | 128 | 64 |
| `rot-irr:d=6:c=5:n=4` | validation | $-\frac{2}{5} + \frac{1}{5}\sqrt{6}$ | 4 | $-\frac{4}{5} + \frac{2}{5}\sqrt{6}$ | 4 | $\frac{9}{10} - \frac{1}{5}\sqrt{6}$ | 2 | 満たさない | 8 | 2 | $\frac{17}{5} - \frac{6}{5}\sqrt{6}$ | 7 | 8 | 4 |
| `rot-irr:d=6:c=5:n=8` | validation | $-\frac{2}{5} + \frac{1}{5}\sqrt{6}$ | 8 | $-\frac{8}{5} + \frac{4}{5}\sqrt{6}$ | 8 | $\frac{17}{10} - \frac{3}{5}\sqrt{6}$ | 0 | 満たす | 16 | 0 | $0$ | 16 | 16 | 8 |
| `rot-irr:d=6:c=5:n=22` | validation | $-\frac{2}{5} + \frac{1}{5}\sqrt{6}$ | 22 | $\frac{27}{5} - \frac{11}{5}\sqrt{6}$ | 22 | $\frac{5}{2} - \sqrt{6}$ | 22 | 満たさない | 44 | 22 | $-\frac{589}{5} + \frac{242}{5}\sqrt{6}$ | 23 | 24 | 16 |
| `rot-irr:d=6:c=5:n=56` | validation | $-\frac{2}{5} + \frac{1}{5}\sqrt{6}$ | 56 | $\frac{71}{5} - \frac{28}{5}\sqrt{6}$ | 56 | $-\frac{83}{10} + \frac{17}{5}\sqrt{6}$ | 0 | 満たす | 112 | 0 | $0$ | 112 | 112 | 64 |
| `rot-irr:d=6:c=5:n=144` | validation | $-\frac{2}{5} + \frac{1}{5}\sqrt{6}$ | 144 | $-\frac{174}{5} + \frac{72}{5}\sqrt{6}$ | 144 | $\frac{27}{5} - \frac{11}{5}\sqrt{6}$ | 0 | 満たす | 288 | 0 | $0$ | 288 | 288 | 128 |
| `rot-irr:d=7:c=2:n=4` | validation | $-1 + \frac{1}{2}\sqrt{7}$ | 4 | $3 - \sqrt{7}$ | 4 | $-1 + \frac{1}{2}\sqrt{7}$ | 0 | 満たす | 8 | 0 | $0$ | 8 | 8 | 4 |
| `rot-irr:d=7:c=2:n=8` | validation | $-1 + \frac{1}{2}\sqrt{7}$ | 8 | $-5 + 2\sqrt{7}$ | 8 | $\frac{3}{2} - \frac{1}{2}\sqrt{7}$ | 0 | 満たす | 16 | 0 | $0$ | 16 | 16 | 16 |
| `rot-irr:d=7:c=2:n=22` | validation | $-1 + \frac{1}{2}\sqrt{7}$ | 22 | $15 - \frac{11}{2}\sqrt{7}$ | 22 | $-\frac{21}{2} + 4\sqrt{7}$ | 0 | 満たす | 44 | 0 | $0$ | 44 | 44 | 32 |
| `rot-irr:d=7:c=2:n=56` | validation | $-1 + \frac{1}{2}\sqrt{7}$ | 56 | $-37 + 14\sqrt{7}$ | 56 | $4 - \frac{3}{2}\sqrt{7}$ | 0 | 満たす | 112 | 0 | $0$ | 112 | 112 | 64 |
| `rot-irr:d=7:c=2:n=144` | validation | $-1 + \frac{1}{2}\sqrt{7}$ | 144 | $-95 + 36\sqrt{7}$ | 144 | $\frac{45}{2} - \frac{17}{2}\sqrt{7}$ | 0 | 満たす | 288 | 0 | $0$ | 288 | 288 | 256 |
| `rot-irr:d=14:c=2:n=4` | validation | $-\frac{3}{2} + \frac{1}{2}\sqrt{14}$ | 4 | $4 - \sqrt{14}$ | 4 | $-\frac{3}{2} + \frac{1}{2}\sqrt{14}$ | 2 | 満たさない | 8 | 2 | $-11 + 3\sqrt{14}$ | 7 | 8 | 4 |
| `rot-irr:d=14:c=2:n=8` | validation | $-\frac{3}{2} + \frac{1}{2}\sqrt{14}$ | 8 | $-7 + 2\sqrt{14}$ | 8 | $2 - \frac{1}{2}\sqrt{14}$ | 0 | 満たす | 16 | 0 | $0$ | 16 | 16 | 4 |
| `rot-irr:d=14:c=2:n=22` | validation | $-\frac{3}{2} + \frac{1}{2}\sqrt{14}$ | 22 | $-\frac{41}{2} + \frac{11}{2}\sqrt{14}$ | 22 | $-13 + \frac{7}{2}\sqrt{14}$ | 8 | 満たさない | 44 | 8 | $60 - 16\sqrt{14}$ | 37 | 38 | 32 |
| `rot-irr:d=14:c=2:n=56` | validation | $-\frac{3}{2} + \frac{1}{2}\sqrt{14}$ | 56 | $-52 + 14\sqrt{14}$ | 56 | $-43 + \frac{23}{2}\sqrt{14}$ | 0 | 満たす | 112 | 0 | $0$ | 112 | 112 | 32 |
| `rot-irr:d=14:c=2:n=144` | validation | $-\frac{3}{2} + \frac{1}{2}\sqrt{14}$ | 144 | $135 - 36\sqrt{14}$ | 144 | $-\frac{101}{2} + \frac{27}{2}\sqrt{14}$ | 0 | 満たす | 288 | 0 | $0$ | 288 | 288 | 128 |
| `rot-rat:p=1:q=8:n=16` | 探索 | $\frac{1}{8}$ | 16 | $0$ | 8 | $\frac{1}{8}$ | 8 | 満たさない | 8 | 8 | $1$ | 1 | 2 | 4 |
| `rot-rat:p=1:q=6:n=4` | 探索 | $\frac{1}{6}$ | 4 | $\frac{1}{3}$ | 4 | $\frac{1}{3}$ | 0 | 満たす | 6 | 0 | $0$ | 6 | 6 | 4 |
| `rot-rat:p=13:q=62:n=14` | validation | $\frac{13}{62}$ | 14 | $\frac{29}{62}$ | 14 | $\frac{5}{62}$ | 0 | 満たす | 28 | 0 | $0$ | 28 | 28 | 16 |
| `rot-rat:p=13:q=62:n=62` | validation | $\frac{13}{62}$ | 62 | $\frac{1}{2}$ | 62 | $\frac{1}{62}$ | 0 | 満たす | 62 | 0 | $0$ | 62 | 62 | 32 |
| `rot-rat:p=13:q=62:n=64` | validation | $\frac{13}{62}$ | 64 | $\frac{9}{31}$ | 62 | $\frac{1}{62}$ | 0 | 満たす | 62 | 0 | $0$ | 62 | 62 | 32 |
| `rot-rat:p=13:q=62:n=124` | validation | $\frac{13}{62}$ | 124 | $0$ | 62 | $\frac{1}{62}$ | 62 | 満たさない | 62 | 62 | $1$ | 1 | 2 | 32 |
| `rot-rat:p=13:q=62:n=126` | validation | $\frac{13}{62}$ | 126 | $\frac{13}{62}$ | 62 | $\frac{1}{62}$ | 0 | 満たす | 62 | 0 | $0$ | 62 | 62 | 32 |
| `rot-rat:p=1:q=4:n=8` | 探索 | $\frac{1}{4}$ | 8 | $0$ | 4 | $\frac{1}{4}$ | 4 | 満たさない | 4 | 4 | $1$ | 1 | 2 | 2 |
| `rot-rat:p=19:q=70:n=16` | validation | $\frac{19}{70}$ | 16 | $\frac{6}{35}$ | 16 | $\frac{1}{7}$ | 0 | 満たす | 32 | 0 | $0$ | 32 | 32 | 16 |
| `rot-rat:p=19:q=70:n=70` | validation | $\frac{19}{70}$ | 70 | $\frac{1}{2}$ | 70 | $\frac{1}{70}$ | 0 | 満たす | 70 | 0 | $0$ | 70 | 70 | 64 |
| `rot-rat:p=19:q=70:n=72` | validation | $\frac{19}{70}$ | 72 | $\frac{8}{35}$ | 70 | $\frac{1}{70}$ | 0 | 満たす | 70 | 0 | $0$ | 70 | 70 | 64 |
| `rot-rat:p=19:q=70:n=140` | validation | $\frac{19}{70}$ | 140 | $0$ | 70 | $\frac{1}{70}$ | 70 | 満たさない | 70 | 70 | $1$ | 1 | 2 | 64 |
| `rot-rat:p=19:q=70:n=142` | validation | $\frac{19}{70}$ | 142 | $\frac{19}{70}$ | 70 | $\frac{1}{70}$ | 0 | 満たす | 70 | 0 | $0$ | 70 | 70 | 64 |
| `rot-rat:p=3:q=10:n=10` | 探索 | $\frac{3}{10}$ | 10 | $\frac{1}{2}$ | 10 | $\frac{1}{10}$ | 0 | 満たす | 10 | 0 | $0$ | 10 | 10 | 8 |
| `rot-rat:p=311:q=1009:n=6` | 探索 | $\frac{311}{1009}$ | 6 | $\frac{76}{1009}$ | 6 | $\frac{387}{2018}$ | 6 | 満たさない | 12 | 6 | $\frac{553}{1009}$ | 7 | 8 | 8 |
| `rot-rat:p=20:q=63:n=62` | validation | $\frac{20}{63}$ | 62 | $\frac{10}{63}$ | 62 | $\frac{2}{63}$ | 0 | 満たす | 124 | 0 | $0$ | 124 | 124 | 64 |
| `rot-rat:p=20:q=63:n=124` | validation | $\frac{20}{63}$ | 124 | $\frac{20}{63}$ | 124 | $\frac{1}{63}$ | 0 | 満たす | 126 | 0 | $0$ | 126 | 126 | 64 |
| `rot-rat:p=20:q=63:n=126` | validation | $\frac{20}{63}$ | 126 | $0$ | 126 | $\frac{1}{126}$ | 126 | 満たさない | 126 | 126 | $1$ | 1 | 2 | 64 |
| `rot-rat:p=20:q=63:n=128` | validation | $\frac{20}{63}$ | 128 | $\frac{20}{63}$ | 126 | $\frac{1}{126}$ | 0 | 満たす | 126 | 0 | $0$ | 126 | 126 | 64 |
| `rot-rat:p=20:q=63:n=252` | validation | $\frac{20}{63}$ | 252 | $0$ | 126 | $\frac{1}{126}$ | 126 | 満たさない | 126 | 126 | $1$ | 1 | 2 | 64 |
| `rot-rat:p=1:q=3:n=6` | 探索 | $\frac{1}{3}$ | 6 | $0$ | 6 | $\frac{1}{6}$ | 6 | 満たさない | 6 | 6 | $1$ | 1 | 2 | 4 |
| `rot-rat:p=25:q=68:n=16` | validation | $\frac{25}{68}$ | 16 | $\frac{1}{17}$ | 16 | $\frac{7}{68}$ | 8 | 満たさない | 32 | 8 | $\frac{5}{17}$ | 25 | 26 | 16 |
| `rot-rat:p=25:q=68:n=68` | validation | $\frac{25}{68}$ | 68 | $\frac{1}{2}$ | 68 | $\frac{1}{68}$ | 0 | 満たす | 68 | 0 | $0$ | 68 | 68 | 64 |
| `rot-rat:p=25:q=68:n=70` | validation | $\frac{25}{68}$ | 70 | $\frac{9}{68}$ | 68 | $\frac{1}{68}$ | 0 | 満たす | 68 | 0 | $0$ | 68 | 68 | 64 |
| `rot-rat:p=25:q=68:n=136` | validation | $\frac{25}{68}$ | 136 | $0$ | 68 | $\frac{1}{68}$ | 68 | 満たさない | 68 | 68 | $1$ | 1 | 2 | 64 |
| `rot-rat:p=25:q=68:n=138` | validation | $\frac{25}{68}$ | 138 | $\frac{25}{68}$ | 68 | $\frac{1}{68}$ | 0 | 満たす | 68 | 0 | $0$ | 68 | 68 | 64 |
| `rot-rat:p=3:q=8:n=6` | 探索 | $\frac{3}{8}$ | 6 | $\frac{1}{8}$ | 6 | $\frac{1}{4}$ | 2 | 満たさない | 8 | 2 | $\frac{1}{4}$ | 7 | 8 | 4 |
| `rot-rat:p=144:q=377:n=8` | 探索 | $\frac{144}{377}$ | 8 | $\frac{178}{377}$ | 8 | $\frac{55}{377}$ | 0 | 満たす | 16 | 0 | $0$ | 16 | 16 | 4 |
| `rot-rat:p=144:q=377:n=10` | 探索 | $\frac{144}{377}$ | 10 | $\frac{34}{377}$ | 10 | $\frac{89}{754}$ | 8 | 満たさない | 20 | 8 | $\frac{84}{377}$ | 13 | 14 | 16 |
| `rot-rat:p=144:q=377:n=16` | 探索 | $\frac{144}{377}$ | 16 | $\frac{21}{377}$ | 16 | $\frac{89}{754}$ | 8 | 満たさない | 32 | 8 | $\frac{125}{377}$ | 25 | 26 | 16 |
| `rot-rat:p=144:q=377:n=24` | 探索 | $\frac{144}{377}$ | 24 | $\frac{157}{377}$ | 24 | $\frac{34}{377}$ | 0 | 満たす | 48 | 0 | $0$ | 48 | 48 | 32 |
| `rot-rat:p=144:q=377:n=64` | 探索 | $\frac{144}{377}$ | 64 | $\frac{84}{377}$ | 64 | $\frac{21}{754}$ | 0 | 満たす | 128 | 0 | $0$ | 128 | 128 | 64 |
| `rot-rat:p=31:q=76:n=18` | validation | $\frac{31}{76}$ | 18 | $\frac{25}{76}$ | 18 | $\frac{7}{76}$ | 0 | 満たす | 36 | 0 | $0$ | 36 | 36 | 16 |
| `rot-rat:p=31:q=76:n=76` | validation | $\frac{31}{76}$ | 76 | $\frac{1}{2}$ | 76 | $\frac{1}{76}$ | 0 | 満たす | 76 | 0 | $0$ | 76 | 76 | 64 |
| `rot-rat:p=31:q=76:n=78` | validation | $\frac{31}{76}$ | 78 | $\frac{7}{76}$ | 76 | $\frac{1}{76}$ | 0 | 満たす | 76 | 0 | $0$ | 76 | 76 | 64 |
| `rot-rat:p=31:q=76:n=152` | validation | $\frac{31}{76}$ | 152 | $0$ | 76 | $\frac{1}{76}$ | 76 | 満たさない | 76 | 76 | $1$ | 1 | 2 | 64 |
| `rot-rat:p=31:q=76:n=154` | validation | $\frac{31}{76}$ | 154 | $\frac{31}{76}$ | 76 | $\frac{1}{76}$ | 0 | 満たす | 76 | 0 | $0$ | 76 | 76 | 64 |
| `rot-rat:p=29:q=71:n=70` | validation | $\frac{29}{71}$ | 70 | $\frac{21}{71}$ | 70 | $\frac{5}{142}$ | 0 | 満たす | 140 | 0 | $0$ | 140 | 140 | 128 |
| `rot-rat:p=29:q=71:n=140` | validation | $\frac{29}{71}$ | 140 | $\frac{29}{71}$ | 140 | $\frac{1}{71}$ | 0 | 満たす | 142 | 0 | $0$ | 142 | 142 | 128 |
| `rot-rat:p=29:q=71:n=142` | validation | $\frac{29}{71}$ | 142 | $0$ | 142 | $\frac{1}{142}$ | 142 | 満たさない | 142 | 142 | $1$ | 1 | 2 | 128 |
| `rot-rat:p=29:q=71:n=144` | validation | $\frac{29}{71}$ | 144 | $\frac{29}{71}$ | 142 | $\frac{1}{142}$ | 0 | 満たす | 142 | 0 | $0$ | 142 | 142 | 128 |
| `rot-rat:p=29:q=71:n=284` | validation | $\frac{29}{71}$ | 284 | $0$ | 142 | $\frac{1}{142}$ | 142 | 満たさない | 142 | 142 | $1$ | 1 | 2 | 128 |
| `rot-cyc:k=96` | validation | $\frac{1}{384}$ | 384 | $\frac{1}{2}$ | 384 | $\frac{1}{384}$ | 0 | 満たす | 384 | 0 | $0$ | 384 | 384 | 256 |
| `rot-cyc:k=48` | validation | $\frac{1}{192}$ | 192 | $\frac{1}{2}$ | 192 | $\frac{1}{192}$ | 0 | 満たす | 192 | 0 | $0$ | 192 | 192 | 128 |
| `rot-cyc:k=24` | validation | $\frac{1}{96}$ | 96 | $\frac{1}{2}$ | 96 | $\frac{1}{96}$ | 0 | 満たす | 96 | 0 | $0$ | 96 | 96 | 64 |
| `rot-cyc:k=16` | validation | $\frac{1}{64}$ | 64 | $\frac{1}{2}$ | 64 | $\frac{1}{64}$ | 0 | 満たす | 64 | 0 | $0$ | 64 | 64 | 32 |
| `rot-cyc:k=6` | 探索 | $\frac{1}{24}$ | 24 | $\frac{1}{2}$ | 24 | $\frac{1}{24}$ | 0 | 満たす | 24 | 0 | $0$ | 24 | 24 | 16 |
| `rot-cyc:k=5` | 探索 | $\frac{1}{20}$ | 20 | $\frac{1}{2}$ | 20 | $\frac{1}{20}$ | 0 | 満たす | 20 | 0 | $0$ | 20 | 20 | 16 |
| `rot-cyc:k=4` | 探索 | $\frac{1}{16}$ | 16 | $\frac{1}{2}$ | 16 | $\frac{1}{16}$ | 0 | 満たす | 16 | 0 | $0$ | 16 | 16 | 8 |
| `rot-cyc:k=3` | 探索 | $\frac{1}{12}$ | 12 | $\frac{1}{2}$ | 12 | $\frac{1}{12}$ | 0 | 満たす | 12 | 0 | $0$ | 12 | 12 | 8 |
| `rot-cyc:k=2` | 探索 | $\frac{1}{8}$ | 8 | $\frac{1}{2}$ | 8 | $\frac{1}{8}$ | 0 | 満たす | 8 | 0 | $0$ | 8 | 8 | 4 |
| `rot-cyc:k=1` | 探索 | $\frac{1}{4}$ | 4 | $\frac{1}{2}$ | 4 | $\frac{1}{4}$ | 0 | 満たす | 4 | 0 | $0$ | 4 | 4 | 2 |

特徴が定数になる条件（$D_n$ の値が1種類）は、次の11件である: `rot-rat:p=1:q=8:n=16`、`rot-rat:p=13:q=62:n=124`、`rot-rat:p=1:q=4:n=8`、`rot-rat:p=19:q=70:n=140`、`rot-rat:p=20:q=63:n=126`、`rot-rat:p=20:q=63:n=252`、`rot-rat:p=1:q=3:n=6`、`rot-rat:p=25:q=68:n=136`、`rot-rat:p=31:q=76:n=152`、`rot-rat:p=29:q=71:n=142`、`rot-rat:p=29:q=71:n=284`。

### 5.2 厳密な値

| 条件 | $\mu_h$ | $R(\mathrm{face})=\beta(1-\beta)$ | $R(B,V)$ | $R(D_n)$ | $R(B,D_n)$ | $R(B,V,D_n)$ | $R_H(n)$ |
| --- | ---: | --- | --- | --- | --- | --- | --- |
| `rot-irr:d=2:c=4:n=18` | 10 | $-\frac{5}{4} + \sqrt{2}$ | $-\frac{33}{10} + \frac{19}{8}\sqrt{2}$ | $-\frac{549}{56} + \frac{391}{56}\sqrt{2}$ | $-\frac{288}{35} + \frac{41}{7}\sqrt{2}$ | $-\frac{38}{7} + \frac{27}{7}\sqrt{2}$ | $-\frac{38}{7} + \frac{27}{7}\sqrt{2}$ |
| `rot-irr:d=2:c=4:n=30` | 0 | $-\frac{5}{4} + \sqrt{2}$ | $-\frac{42599}{140} + \frac{12055}{56}\sqrt{2}$ | $99 - 70\sqrt{2}$ | $99 - 70\sqrt{2}$ | $99 - 70\sqrt{2}$ | $99 - 70\sqrt{2}$ |
| `rot-irr:d=2:c=3:n=4` | 2 | $-2 + \frac{14}{9}\sqrt{2}$ | $\frac{27}{2} - \frac{19}{2}\sqrt{2}$ | $\frac{57}{4} - 10\sqrt{2}$ | $\frac{27}{2} - \frac{19}{2}\sqrt{2}$ | $\frac{27}{2} - \frac{19}{2}\sqrt{2}$ | $\frac{27}{2} - \frac{19}{2}\sqrt{2}$ |
| `rot-irr:d=2:c=3:n=8` | 0 | $-2 + \frac{14}{9}\sqrt{2}$ | $\frac{569}{966} - \frac{142}{483}\sqrt{2}$ | $-\frac{76}{9} + 6\sqrt{2}$ | $-\frac{76}{9} + 6\sqrt{2}$ | $-\frac{76}{9} + 6\sqrt{2}$ | $-\frac{76}{9} + 6\sqrt{2}$ |
| `rot-irr:d=2:c=3:n=22` | 0 | $-2 + \frac{14}{9}\sqrt{2}$ | $-\frac{7067555}{802452} + \frac{2554519}{401226}\sqrt{2}$ | $-\frac{53}{2} + \frac{75}{4}\sqrt{2}$ | $-\frac{53}{2} + \frac{75}{4}\sqrt{2}$ | $-\frac{53}{2} + \frac{75}{4}\sqrt{2}$ | $-\frac{53}{2} + \frac{75}{4}\sqrt{2}$ |
| `rot-irr:d=2:c=3:n=56` | 0 | $-2 + \frac{14}{9}\sqrt{2}$ | $\frac{10545518}{8577} - \frac{7456186}{8577}\sqrt{2}$ | $-\frac{214}{3} + \frac{454}{9}\sqrt{2}$ | $-\frac{214}{3} + \frac{454}{9}\sqrt{2}$ | $-\frac{214}{3} + \frac{454}{9}\sqrt{2}$ | $-\frac{214}{3} + \frac{454}{9}\sqrt{2}$ |
| `rot-irr:d=2:c=3:n=144` | 0 | $-2 + \frac{14}{9}\sqrt{2}$ | 長い（artifact） | $\frac{915}{2} - \frac{647}{2}\sqrt{2}$ | $\frac{915}{2} - \frac{647}{2}\sqrt{2}$ | $\frac{915}{2} - \frac{647}{2}\sqrt{2}$ | $\frac{915}{2} - \frac{647}{2}\sqrt{2}$ |
| `rot-alg:d=2:a=-1:b=1:n=34` | 12 | $-14 + 10\sqrt{2}$ | $\frac{1914}{73} - \frac{1350}{73}\sqrt{2}$ | $\frac{657}{14} - \frac{232}{7}\sqrt{2}$ | $\frac{1495}{42} - \frac{176}{7}\sqrt{2}$ | $\frac{957}{28} - \frac{169}{7}\sqrt{2}$ | $\frac{150}{7} - \frac{106}{7}\sqrt{2}$ |
| `rot-alg:d=2:a=-1:b=1:n=40` | 0 | $-14 + 10\sqrt{2}$ | $\frac{2045}{7} - \frac{5783}{28}\sqrt{2}$ | $-478 + 338\sqrt{2}$ | $-478 + 338\sqrt{2}$ | $-478 + 338\sqrt{2}$ | $-478 + 338\sqrt{2}$ |
| `rot-alg:d=2:a=-1:b=1:n=58` | 58 | $-14 + 10\sqrt{2}$ | $\frac{6267201}{761098} - \frac{4356925}{761098}\sqrt{2}$ | $\frac{2379}{4} - \frac{841}{2}\sqrt{2}$ | $\frac{475434}{1393} - \frac{336142}{1393}\sqrt{2}$ | $\frac{9981074}{29273} - \frac{7056862}{29273}\sqrt{2}$ | $-478 + 338\sqrt{2}$ |
| `rot-irr:d=5:c=2:n=4` | 2 | $-11 + 5\sqrt{5}$ | $-\frac{11}{4} + \frac{5}{4}\sqrt{5}$ | $\frac{7}{4} - \frac{3}{4}\sqrt{5}$ | $-\frac{11}{4} + \frac{5}{4}\sqrt{5}$ | $-\frac{11}{4} + \frac{5}{4}\sqrt{5}$ | $-\frac{11}{4} + \frac{5}{4}\sqrt{5}$ |
| `rot-irr:d=5:c=2:n=8` | 0 | $-11 + 5\sqrt{5}$ | $-\frac{83}{11} + \frac{189}{55}\sqrt{5}$ | $47 - 21\sqrt{5}$ | $47 - 21\sqrt{5}$ | $47 - 21\sqrt{5}$ | $47 - 21\sqrt{5}$ |
| `rot-irr:d=5:c=2:n=22` | 0 | $-11 + 5\sqrt{5}$ | $327 - \frac{731}{5}\sqrt{5}$ | $-199 + 89\sqrt{5}$ | $-199 + 89\sqrt{5}$ | $-199 + 89\sqrt{5}$ | $-199 + 89\sqrt{5}$ |
| `rot-irr:d=5:c=2:n=56` | 0 | $-11 + 5\sqrt{5}$ | $\frac{17153969}{1159} - \frac{38357119}{5795}\sqrt{5}$ | $-55 + \frac{123}{5}\sqrt{5}$ | $-55 + \frac{123}{5}\sqrt{5}$ | $-55 + \frac{123}{5}\sqrt{5}$ | $-55 + \frac{123}{5}\sqrt{5}$ |
| `rot-irr:d=5:c=2:n=144` | 0 | $-11 + 5\sqrt{5}$ | $-\frac{491456798}{29068385} + \frac{222126551}{29068385}\sqrt{5}$ | $843 - 377\sqrt{5}$ | $843 - 377\sqrt{5}$ | $843 - 377\sqrt{5}$ | $843 - 377\sqrt{5}$ |
| `rot-alg:d=5:a=3/2:b=-1/2:n=2` | 2 | $-11 + 5\sqrt{5}$ | $-\frac{15}{4} + \frac{7}{4}\sqrt{5}$ | $-\frac{17}{4} + 2\sqrt{5}$ | $-\frac{15}{4} + \frac{7}{4}\sqrt{5}$ | $-\frac{15}{4} + \frac{7}{4}\sqrt{5}$ | $-\frac{15}{4} + \frac{7}{4}\sqrt{5}$ |
| `rot-alg:d=5:a=3/2:b=-1/2:n=8` | 0 | $-11 + 5\sqrt{5}$ | $-\frac{83}{11} + \frac{189}{55}\sqrt{5}$ | $47 - 21\sqrt{5}$ | $47 - 21\sqrt{5}$ | $47 - 21\sqrt{5}$ | $47 - 21\sqrt{5}$ |
| `rot-alg:d=5:a=3/2:b=-1/2:n=10` | 8 | $-11 + 5\sqrt{5}$ | $\frac{3}{2} - \frac{3}{5}\sqrt{5}$ | $\frac{101}{4} - \frac{45}{4}\sqrt{5}$ | $23 - \frac{41}{4}\sqrt{5}$ | $\frac{83}{4} - \frac{37}{4}\sqrt{5}$ | $\frac{65}{4} - \frac{29}{4}\sqrt{5}$ |
| `rot-alg:d=5:a=3/2:b=-1/2:n=16` | 8 | $-11 + 5\sqrt{5}$ | $-\frac{1135}{79} + \frac{511}{79}\sqrt{5}$ | $-\frac{107}{4} + 12\sqrt{5}$ | $-\frac{1501}{71} + \frac{673}{71}\sqrt{5}$ | $-\frac{1501}{71} + \frac{673}{71}\sqrt{5}$ | $13 - \frac{29}{5}\sqrt{5}$ |
| `rot-alg:d=5:a=3/2:b=-1/2:n=24` | 0 | $-11 + 5\sqrt{5}$ | $\frac{5129}{31} - \frac{11461}{155}\sqrt{5}$ | $-199 + 89\sqrt{5}$ | $-199 + 89\sqrt{5}$ | $-199 + 89\sqrt{5}$ | $-199 + 89\sqrt{5}$ |
| `rot-alg:d=5:a=3/2:b=-1/2:n=64` | 0 | $-11 + 5\sqrt{5}$ | $\frac{769299}{418} - \frac{1720093}{2090}\sqrt{5}$ | $-55 + \frac{123}{5}\sqrt{5}$ | $-55 + \frac{123}{5}\sqrt{5}$ | $-55 + \frac{123}{5}\sqrt{5}$ | $-55 + \frac{123}{5}\sqrt{5}$ |
| `rot-irr:d=6:c=5:n=4` | 2 | $-\frac{12}{5} + \frac{26}{25}\sqrt{6}$ | $-\frac{396}{365} + \frac{178}{365}\sqrt{6}$ | $\frac{17}{20} - \frac{3}{10}\sqrt{6}$ | $-\frac{396}{365} + \frac{178}{365}\sqrt{6}$ | $-\frac{396}{365} + \frac{178}{365}\sqrt{6}$ | $-\frac{396}{365} + \frac{178}{365}\sqrt{6}$ |
| `rot-irr:d=6:c=5:n=8` | 0 | $-\frac{12}{5} + \frac{26}{25}\sqrt{6}$ | $\frac{65}{2} - \frac{53}{4}\sqrt{6}$ | $\frac{65}{2} - \frac{53}{4}\sqrt{6}$ | $\frac{65}{2} - \frac{53}{4}\sqrt{6}$ | $\frac{65}{2} - \frac{53}{4}\sqrt{6}$ | $\frac{65}{2} - \frac{53}{4}\sqrt{6}$ |
| `rot-irr:d=6:c=5:n=22` | 22 | $-\frac{12}{5} + \frac{26}{25}\sqrt{6}$ | $\frac{1547549}{539350} - \frac{3603367}{3236100}\sqrt{6}$ | $-\frac{589}{20} + \frac{121}{10}\sqrt{6}$ | $-\frac{404808}{22315} + \frac{166274}{22315}\sqrt{6}$ | $-\frac{967693}{77050} + \frac{2391119}{462300}\sqrt{6}$ | $\frac{3534}{115} - \frac{1442}{115}\sqrt{6}$ |
| `rot-irr:d=6:c=5:n=56` | 0 | $-\frac{12}{5} + \frac{26}{25}\sqrt{6}$ | $-\frac{223866549}{6541700} + \frac{825952741}{58875300}\sqrt{6}$ | $-\frac{347}{2} + \frac{425}{6}\sqrt{6}$ | $-\frac{347}{2} + \frac{425}{6}\sqrt{6}$ | $-\frac{347}{2} + \frac{425}{6}\sqrt{6}$ | $-\frac{347}{2} + \frac{425}{6}\sqrt{6}$ |
| `rot-irr:d=6:c=5:n=144` | 0 | $-\frac{12}{5} + \frac{26}{25}\sqrt{6}$ | 長い（artifact） | $-\frac{1212}{5} + \frac{2474}{25}\sqrt{6}$ | $-\frac{1212}{5} + \frac{2474}{25}\sqrt{6}$ | $-\frac{1212}{5} + \frac{2474}{25}\sqrt{6}$ | $-\frac{1212}{5} + \frac{2474}{25}\sqrt{6}$ |
| `rot-irr:d=7:c=2:n=4` | 0 | $-13 + 5\sqrt{7}$ | $\frac{19}{9} - \frac{7}{9}\sqrt{7}$ | $-\frac{29}{2} + \frac{11}{2}\sqrt{7}$ | $-\frac{29}{2} + \frac{11}{2}\sqrt{7}$ | $-\frac{29}{2} + \frac{11}{2}\sqrt{7}$ | $-\frac{29}{2} + \frac{11}{2}\sqrt{7}$ |
| `rot-irr:d=7:c=2:n=8` | 0 | $-13 + 5\sqrt{7}$ | $\frac{199}{6} - \frac{25}{2}\sqrt{7}$ | $\frac{77}{6} - \frac{29}{6}\sqrt{7}$ | $\frac{77}{6} - \frac{29}{6}\sqrt{7}$ | $\frac{77}{6} - \frac{29}{6}\sqrt{7}$ | $\frac{77}{6} - \frac{29}{6}\sqrt{7}$ |
| `rot-irr:d=7:c=2:n=22` | 0 | $-13 + 5\sqrt{7}$ | $-\frac{29975}{2862} + \frac{5756}{1431}\sqrt{7}$ | $-209 + 79\sqrt{7}$ | $-209 + 79\sqrt{7}$ | $-209 + 79\sqrt{7}$ | $-209 + 79\sqrt{7}$ |
| `rot-irr:d=7:c=2:n=56` | 0 | $-13 + 5\sqrt{7}$ | 長い（artifact） | $-\frac{463}{2} + \frac{175}{2}\sqrt{7}$ | $-\frac{463}{2} + \frac{175}{2}\sqrt{7}$ | $-\frac{463}{2} + \frac{175}{2}\sqrt{7}$ | $-\frac{463}{2} + \frac{175}{2}\sqrt{7}$ |
| `rot-irr:d=7:c=2:n=144` | 0 | $-13 + 5\sqrt{7}$ | $-\frac{9821}{3} + \frac{25985}{21}\sqrt{7}$ | $\frac{1225}{6} - \frac{463}{6}\sqrt{7}$ | $\frac{1225}{6} - \frac{463}{6}\sqrt{7}$ | $\frac{1225}{6} - \frac{463}{6}\sqrt{7}$ | $\frac{1225}{6} - \frac{463}{6}\sqrt{7}$ |
| `rot-irr:d=14:c=2:n=4` | 2 | $-26 + 7\sqrt{14}$ | $-43 + \frac{23}{2}\sqrt{14}$ | $-\frac{183}{4} + \frac{49}{4}\sqrt{14}$ | $-43 + \frac{23}{2}\sqrt{14}$ | $-43 + \frac{23}{2}\sqrt{14}$ | $-43 + \frac{23}{2}\sqrt{14}$ |
| `rot-irr:d=14:c=2:n=8` | 0 | $-26 + 7\sqrt{14}$ | $-\frac{299}{206} + \frac{45}{103}\sqrt{14}$ | $\frac{176}{5} - \frac{47}{5}\sqrt{14}$ | $\frac{176}{5} - \frac{47}{5}\sqrt{14}$ | $\frac{176}{5} - \frac{47}{5}\sqrt{14}$ | $\frac{176}{5} - \frac{47}{5}\sqrt{14}$ |
| `rot-irr:d=14:c=2:n=22` | 8 | $-26 + 7\sqrt{14}$ | $\frac{18}{5} - \frac{33}{35}\sqrt{14}$ | $34 - \frac{127}{14}\sqrt{14}$ | $\frac{121}{4} - \frac{113}{14}\sqrt{14}$ | $29 - \frac{325}{42}\sqrt{14}$ | $19 - \frac{71}{14}\sqrt{14}$ |
| `rot-irr:d=14:c=2:n=56` | 0 | $-26 + 7\sqrt{14}$ | $-\frac{4366889}{44330} + \frac{1753826}{66495}\sqrt{14}$ | $-782 + 209\sqrt{14}$ | $-782 + 209\sqrt{14}$ | $-782 + 209\sqrt{14}$ | $-782 + 209\sqrt{14}$ |
| `rot-irr:d=14:c=2:n=144` | 0 | $-26 + 7\sqrt{14}$ | $\frac{24530414671}{6891610} - \frac{45890665413}{48241270}\sqrt{14}$ | $-1289 + \frac{689}{2}\sqrt{14}$ | $-1289 + \frac{689}{2}\sqrt{14}$ | $-1289 + \frac{689}{2}\sqrt{14}$ | $-1289 + \frac{689}{2}\sqrt{14}$ |
| `rot-rat:p=1:q=8:n=16` | 8 | $\frac{3}{16}$ | $\frac{3}{16}$ | $\frac{1}{4}$ | $\frac{3}{16}$ | $\frac{3}{16}$ | $0$ |
| `rot-rat:p=1:q=6:n=4` | 0 | $\frac{2}{9}$ | $0$ | $0$ | $0$ | $0$ | $0$ |
| `rot-rat:p=13:q=62:n=14` | 0 | $\frac{234}{961}$ | $\frac{1459}{6510}$ | $\frac{2}{93}$ | $\frac{2}{93}$ | $\frac{2}{93}$ | $\frac{2}{93}$ |
| `rot-rat:p=13:q=62:n=62` | 0 | $\frac{234}{961}$ | $\frac{603}{2480}$ | $0$ | $0$ | $0$ | $0$ |
| `rot-rat:p=13:q=62:n=64` | 0 | $\frac{234}{961}$ | $\frac{32}{279}$ | $0$ | $0$ | $0$ | $0$ |
| `rot-rat:p=13:q=62:n=124` | 62 | $\frac{234}{961}$ | $\frac{603}{2480}$ | $\frac{1}{4}$ | $\frac{234}{961}$ | $\frac{603}{2480}$ | $0$ |
| `rot-rat:p=13:q=62:n=126` | 0 | $\frac{234}{961}$ | $\frac{32}{279}$ | $0$ | $0$ | $0$ | $0$ |
| `rot-rat:p=1:q=4:n=8` | 4 | $\frac{1}{4}$ | $\frac{1}{4}$ | $\frac{1}{4}$ | $\frac{1}{4}$ | $\frac{1}{4}$ | $0$ |
| `rot-rat:p=19:q=70:n=16` | 0 | $\frac{304}{1225}$ | $\frac{517}{4410}$ | $\frac{2}{105}$ | $\frac{2}{105}$ | $\frac{2}{105}$ | $\frac{2}{105}$ |
| `rot-rat:p=19:q=70:n=70` | 0 | $\frac{304}{1225}$ | $\frac{1328}{5355}$ | $0$ | $0$ | $0$ | $0$ |
| `rot-rat:p=19:q=70:n=72` | 0 | $\frac{304}{1225}$ | $\frac{16}{225}$ | $0$ | $0$ | $0$ | $0$ |
| `rot-rat:p=19:q=70:n=140` | 70 | $\frac{304}{1225}$ | $\frac{1328}{5355}$ | $\frac{1}{4}$ | $\frac{304}{1225}$ | $\frac{1328}{5355}$ | $0$ |
| `rot-rat:p=19:q=70:n=142` | 0 | $\frac{304}{1225}$ | $\frac{16}{225}$ | $0$ | $0$ | $0$ | $0$ |
| `rot-rat:p=3:q=10:n=10` | 0 | $\frac{6}{25}$ | $\frac{7}{30}$ | $0$ | $0$ | $0$ | $0$ |
| `rot-rat:p=311:q=1009:n=6` | 6 | $\frac{240714}{1018081}$ | $\frac{5389401}{25134190}$ | $\frac{553}{4036}$ | $\frac{74730}{557977}$ | $\frac{8595563}{75402570}$ | $\frac{12616}{237115}$ |
| `rot-rat:p=20:q=63:n=62` | 0 | $\frac{920}{3969}$ | $\frac{724}{6237}$ | $\frac{1}{126}$ | $\frac{1}{126}$ | $\frac{1}{126}$ | $\frac{1}{126}$ |
| `rot-rat:p=20:q=63:n=124` | 0 | $\frac{920}{3969}$ | $0$ | $0$ | $0$ | $0$ | $0$ |
| `rot-rat:p=20:q=63:n=126` | 126 | $\frac{920}{3969}$ | $\frac{905}{3906}$ | $\frac{1}{4}$ | $\frac{920}{3969}$ | $\frac{905}{3906}$ | $0$ |
| `rot-rat:p=20:q=63:n=128` | 0 | $\frac{920}{3969}$ | $\frac{13}{84}$ | $0$ | $0$ | $0$ | $0$ |
| `rot-rat:p=20:q=63:n=252` | 126 | $\frac{920}{3969}$ | $\frac{905}{3906}$ | $\frac{1}{4}$ | $\frac{920}{3969}$ | $\frac{905}{3906}$ | $0$ |
| `rot-rat:p=1:q=3:n=6` | 6 | $\frac{2}{9}$ | $\frac{1}{6}$ | $\frac{1}{4}$ | $\frac{2}{9}$ | $\frac{1}{6}$ | $0$ |
| `rot-rat:p=25:q=68:n=16` | 8 | $\frac{225}{1156}$ | $\frac{101}{612}$ | $\frac{5}{68}$ | $\frac{21}{340}$ | $\frac{21}{340}$ | $\frac{1}{51}$ |
| `rot-rat:p=25:q=68:n=68` | 0 | $\frac{225}{1156}$ | $\frac{225}{1156}$ | $0$ | $0$ | $0$ | $0$ |
| `rot-rat:p=25:q=68:n=70` | 0 | $\frac{225}{1156}$ | $\frac{72}{425}$ | $0$ | $0$ | $0$ | $0$ |
| `rot-rat:p=25:q=68:n=136` | 68 | $\frac{225}{1156}$ | $\frac{225}{1156}$ | $\frac{1}{4}$ | $\frac{225}{1156}$ | $\frac{225}{1156}$ | $0$ |
| `rot-rat:p=25:q=68:n=138` | 0 | $\frac{225}{1156}$ | $\frac{72}{425}$ | $0$ | $0$ | $0$ | $0$ |
| `rot-rat:p=3:q=8:n=6` | 2 | $\frac{3}{16}$ | $0$ | $\frac{1}{16}$ | $0$ | $0$ | $0$ |
| `rot-rat:p=144:q=377:n=8` | 0 | $\frac{25632}{142129}$ | $\frac{15300}{110461}$ | $\frac{1428}{33553}$ | $\frac{1428}{33553}$ | $\frac{1428}{33553}$ | $\frac{1428}{33553}$ |
| `rot-rat:p=144:q=377:n=10` | 8 | $\frac{25632}{142129}$ | $\frac{14687}{92742}$ | $\frac{2415}{25636}$ | $\frac{1029}{12818}$ | $\frac{1701}{25636}$ | $\frac{987}{25636}$ |
| `rot-rat:p=144:q=377:n=16` | 8 | $\frac{25632}{142129}$ | $\frac{7614}{78793}$ | $\frac{125}{1508}$ | $\frac{198}{3625}$ | $\frac{198}{3625}$ | $\frac{42}{1363}$ |
| `rot-rat:p=144:q=377:n=24` | 0 | $\frac{25632}{142129}$ | $\frac{344402}{3065387}$ | $\frac{80}{7917}$ | $\frac{80}{7917}$ | $\frac{80}{7917}$ | $\frac{80}{7917}$ |
| `rot-rat:p=144:q=377:n=64` | 0 | $\frac{25632}{142129}$ | $\frac{495878}{4148079}$ | $\frac{30}{4147}$ | $\frac{30}{4147}$ | $\frac{30}{4147}$ | $\frac{30}{4147}$ |
| `rot-rat:p=31:q=76:n=18` | 0 | $\frac{217}{1444}$ | $\frac{13}{228}$ | $\frac{1}{57}$ | $\frac{1}{57}$ | $\frac{1}{57}$ | $\frac{1}{57}$ |
| `rot-rat:p=31:q=76:n=76` | 0 | $\frac{217}{1444}$ | $\frac{217}{1444}$ | $0$ | $0$ | $0$ | $0$ |
| `rot-rat:p=31:q=76:n=78` | 0 | $\frac{217}{1444}$ | $\frac{84}{589}$ | $0$ | $0$ | $0$ | $0$ |
| `rot-rat:p=31:q=76:n=152` | 76 | $\frac{217}{1444}$ | $\frac{217}{1444}$ | $\frac{1}{4}$ | $\frac{217}{1444}$ | $\frac{217}{1444}$ | $0$ |
| `rot-rat:p=31:q=76:n=154` | 0 | $\frac{217}{1444}$ | $\frac{84}{589}$ | $0$ | $0$ | $0$ | $0$ |
| `rot-rat:p=29:q=71:n=70` | 0 | $\frac{754}{5041}$ | $\frac{995}{14058}$ | $\frac{1}{142}$ | $\frac{1}{142}$ | $\frac{1}{142}$ | $\frac{1}{142}$ |
| `rot-rat:p=29:q=71:n=140` | 0 | $\frac{754}{5041}$ | $0$ | $0$ | $0$ | $0$ | $0$ |
| `rot-rat:p=29:q=71:n=142` | 142 | $\frac{754}{5041}$ | $\frac{13369}{89460}$ | $\frac{1}{4}$ | $\frac{754}{5041}$ | $\frac{13369}{89460}$ | $0$ |
| `rot-rat:p=29:q=71:n=144` | 0 | $\frac{754}{5041}$ | $\frac{292}{2059}$ | $0$ | $0$ | $0$ | $0$ |
| `rot-rat:p=29:q=71:n=284` | 142 | $\frac{754}{5041}$ | $\frac{13369}{89460}$ | $\frac{1}{4}$ | $\frac{754}{5041}$ | $\frac{13369}{89460}$ | $0$ |
| `rot-cyc:k=96` | 0 | $\frac{191}{36864}$ | $\frac{191}{36864}$ | $0$ | $0$ | $0$ | $0$ |
| `rot-cyc:k=48` | 0 | $\frac{95}{9216}$ | $\frac{95}{9216}$ | $0$ | $0$ | $0$ | $0$ |
| `rot-cyc:k=24` | 0 | $\frac{47}{2304}$ | $\frac{47}{2304}$ | $0$ | $0$ | $0$ | $0$ |
| `rot-cyc:k=16` | 0 | $\frac{31}{1024}$ | $\frac{31}{1024}$ | $0$ | $0$ | $0$ | $0$ |
| `rot-cyc:k=6` | 0 | $\frac{11}{144}$ | $\frac{11}{144}$ | $0$ | $0$ | $0$ | $0$ |
| `rot-cyc:k=5` | 0 | $\frac{9}{100}$ | $\frac{9}{100}$ | $0$ | $0$ | $0$ | $0$ |
| `rot-cyc:k=4` | 0 | $\frac{7}{64}$ | $\frac{7}{64}$ | $0$ | $0$ | $0$ | $0$ |
| `rot-cyc:k=3` | 0 | $\frac{5}{36}$ | $\frac{5}{36}$ | $0$ | $0$ | $0$ | $0$ |
| `rot-cyc:k=2` | 0 | $\frac{3}{16}$ | $\frac{3}{16}$ | $0$ | $0$ | $0$ | $0$ |
| `rot-cyc:k=1` | 0 | $\frac{1}{4}$ | $\frac{1}{4}$ | $0$ | $0$ | $0$ | $0$ |

$R(B,D_n)$ は、$n$ について単調でない。$\alpha=(3-\sqrt5)/2$ の行を $n=2,8,10,16,24,64$ と追うと、$n=10$ と $n=16$ で、$n=8$ より大きくなる。$\alpha=\sqrt2-1$ では、$n=58$（$\mu_h=58$）のriskが、$n=40$ の約10倍である。

### 5.3 基準と特徴のBrier risk（表示用の小数）

`markov_k` の「—」は、$k>n$ で定義されないことを表す。

| 条件 | $\mu_h$ | `none` | `face` | `count` | `count_face` | `run` | `markov_1` | `markov_2` | `markov_3` | `markov_5` | `markov_8` | `BV` | `C` | `BC` | `BVC` | `BZ` | `BS` | `BG` | `full_history` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `rot-irr:d=2:c=4:n=18` | 10 | 0.2500000000 | 0.1642135624 | 0.1050775542 | 0.0590513686 | 0.0294372515 | 0.1642135624 | 0.1530096874 | 0.1338834765 | 0.0294372515 | 0.0294372515 | 0.0587572106 | 0.0706696944 | 0.0546794368 | 0.0262523120 | 0.0875978530 | 0.1642135624 | 0.0546794368 | 0.0262523120 |
| `rot-irr:d=2:c=4:n=30` | 0 | 0.2500000000 | 0.1642135624 | 0.2045784031 | 0.1642071741 | 0.0294372515 | 0.1642135624 | 0.1530096874 | 0.1338834765 | 0.0294372515 | 0.0294372515 | 0.1561516859 | 0.0050506339 | 0.0050506339 | 0.0050506339 | 0.0050506339 | 0.0294372515 | 0.0050506339 | 0.0050506339 |
| `rot-irr:d=2:c=3:n=4` | 2 | 0.2500000000 | 0.1998877637 | 0.1873076101 | 0.0649711575 | 0.0649711575 | 0.1998877637 | 0.1707976102 | 0.1058229337 | — | — | 0.0649711575 | 0.1078643763 | 0.0649711575 | 0.0649711575 | 0.1707976102 | 0.1707976102 | 0.0649711575 | 0.0649711575 |
| `rot-irr:d=2:c=3:n=8` | 0 | 0.2500000000 | 0.1998877637 | 0.2238576251 | 0.1993963586 | 0.0649711575 | 0.1998877637 | 0.1707976102 | 0.1058229337 | 0.0649711575 | 0.0408369298 | 0.1732539837 | 0.0408369298 | 0.0408369298 | 0.0408369298 | 0.0408369298 | 0.0408369298 | 0.0408369298 | 0.0408369298 |
| `rot-irr:d=2:c=3:n=22` | 0 | 0.2500000000 | 0.1998877637 | 0.2491462245 | 0.1997575823 | 0.0649711575 | 0.1998877637 | 0.1707976102 | 0.1058229337 | 0.0649711575 | 0.0408369298 | 0.1965423854 | 0.0165042945 | 0.0165042945 | 0.0165042945 | 0.0165042945 | 0.0787015873 | 0.0165042945 | 0.0165042945 |
| `rot-irr:d=2:c=3:n=56` | 0 | 0.2500000000 | 0.1998877637 | 0.1635951052 | 0.1155313273 | 0.0649711575 | 0.1998877637 | 0.1707976102 | 0.1058229337 | 0.0649711575 | 0.0408369298 | 0.1024408562 | 0.0058841464 | 0.0058841464 | 0.0058841464 | 0.0152078614 | 0.1979816889 | 0.0058841464 | 0.0058841464 |
| `rot-irr:d=2:c=3:n=144` | 0 | 0.2500000000 | 0.1998877637 | 0.2171852333 | 0.1771844378 | 0.0649711575 | 0.1998877637 | 0.1707976102 | 0.1058229337 | 0.0649711575 | 0.0408369298 | 0.1714176687 | 0.0019125723 | 0.0019125723 | 0.0019125723 | 0.0019125723 | 0.1217660757 | 0.0019125723 | 0.0019125723 |
| `rot-alg:d=2:a=-1:b=1:n=34` | 12 | 0.2500000000 | 0.1421356237 | 0.2499878487 | 0.1345856687 | 0.1360389693 | 0.1421356237 | 0.1360389693 | 0.1267573754 | 0.0777365539 | 0.0243866176 | 0.0659135726 | 0.0574933613 | 0.0378685270 | 0.0354154227 | 0.1065500437 | 0.1421356237 | 0.0378685270 | 0.0133374841 |
| `rot-alg:d=2:a=-1:b=1:n=40` | 0 | 0.2500000000 | 0.1421356237 | 0.1334964779 | 0.0826698249 | 0.1360389693 | 0.1421356237 | 0.1360389693 | 0.1267573754 | 0.0777365539 | 0.0243866176 | 0.0572488856 | 0.0041840821 | 0.0041840821 | 0.0041840821 | 0.0262620207 | 0.1333036352 | 0.0041840821 | 0.0041840821 |
| `rot-alg:d=2:a=-1:b=1:n=58` | 58 | 0.2500000000 | 0.1421356237 | 0.2499782190 | 0.1406755164 | 0.1360389693 | 0.1421356237 | 0.1360389693 | 0.1267573754 | 0.0777365539 | 0.0243866176 | 0.1387187652 | 0.0731970221 | 0.0412237737 | 0.0397653744 | 0.1421356237 | 0.1421356237 | 0.0412237737 | 0.0041840821 |
| `rot-irr:d=5:c=2:n=4` | 2 | 0.2500000000 | 0.1803398875 | 0.2221359550 | 0.0450849719 | 0.0450849719 | 0.1803398875 | 0.1631189606 | 0.1304951685 | — | — | 0.0450849719 | 0.0729490169 | 0.0450849719 | 0.0450849719 | 0.1631189606 | 0.1631189606 | 0.0450849719 | 0.0450849719 |
| `rot-irr:d=5:c=2:n=8` | 0 | 0.2500000000 | 0.1803398875 | 0.1942719100 | 0.1384881409 | 0.0425724725 | 0.1803398875 | 0.1631189606 | 0.1304951685 | 0.0425724725 | 0.0425724725 | 0.1384881409 | 0.0425724725 | 0.0425724725 | 0.0425724725 | 0.0425724725 | 0.1114561800 | 0.0425724725 | 0.0425724725 |
| `rot-irr:d=5:c=2:n=22` | 0 | 0.2500000000 | 0.1803398875 | 0.1860399741 | 0.0868616895 | 0.0425724725 | 0.1803398875 | 0.1631189606 | 0.1304951685 | 0.0425724725 | 0.0425724725 | 0.0868616895 | 0.0100499975 | 0.0100499975 | 0.0100499975 | 0.0166278062 | 0.1642713036 | 0.0100499975 | 0.0100499975 |
| `rot-irr:d=5:c=2:n=56` | 0 | 0.2500000000 | 0.1803398875 | 0.2054416381 | 0.1241578863 | 0.0425724725 | 0.1803398875 | 0.1631189606 | 0.1304951685 | 0.0425724725 | 0.0425724725 | 0.1241578863 | 0.0072722465 | 0.0072722465 | 0.0072722465 | 0.0138500552 | 0.1640667540 | 0.0072722465 | 0.0072722465 |
| `rot-irr:d=5:c=2:n=144` | 0 | 0.2500000000 | 0.1803398875 | 0.2493098622 | 0.1800862131 | 0.0425724725 | 0.1803398875 | 0.1631189606 | 0.1304951685 | 0.0425724725 | 0.0425724725 | 0.1800330374 | 0.0023724826 | 0.0023724826 | 0.0023724826 | 0.0023724826 | 0.1615523066 | 0.0023724826 | 0.0023724826 |
| `rot-alg:d=5:a=3/2:b=-1/2:n=2` | 2 | 0.2500000000 | 0.1803398875 | 0.1909830056 | 0.1631189606 | 0.1631189606 | 0.1803398875 | 0.1631189606 | — | — | — | 0.1631189606 | 0.2221359550 | 0.1631189606 | 0.1631189606 | 0.1803398875 | 0.1803398875 | 0.1631189606 | 0.1631189606 |
| `rot-alg:d=5:a=3/2:b=-1/2:n=8` | 0 | 0.2500000000 | 0.1803398875 | 0.2500000000 | 0.1756402009 | 0.1631189606 | 0.1803398875 | 0.1631189606 | 0.1304951685 | 0.0425724725 | 0.0425724725 | 0.1384881409 | 0.0425724725 | 0.0425724725 | 0.0425724725 | 0.1440335036 | 0.1489002518 | 0.0425724725 | 0.0425724725 |
| `rot-alg:d=5:a=3/2:b=-1/2:n=10` | 8 | 0.2500000000 | 0.1803398875 | 0.2099106359 | 0.1583592135 | 0.1631189606 | 0.1803398875 | 0.1631189606 | 0.1304951685 | 0.0425724725 | 0.0425724725 | 0.1583592135 | 0.0942352531 | 0.0803032306 | 0.0663712081 | 0.1724069756 | 0.1803398875 | 0.0803032306 | 0.0385071631 |
| `rot-alg:d=5:a=3/2:b=-1/2:n=16` | 8 | 0.2500000000 | 0.1803398875 | 0.2500000000 | 0.1708957213 | 0.1631189606 | 0.1803398875 | 0.1631189606 | 0.1304951685 | 0.0425724725 | 0.0425724725 | 0.0965916013 | 0.0828157300 | 0.0545598431 | 0.0545598431 | 0.1384881409 | 0.1803398875 | 0.0545598431 | 0.0308057305 |
| `rot-alg:d=5:a=3/2:b=-1/2:n=24` | 0 | 0.2500000000 | 0.1803398875 | 0.2456147942 | 0.1753125267 | 0.1631189606 | 0.1803398875 | 0.1631189606 | 0.1304951685 | 0.0425724725 | 0.0425724725 | 0.1124187734 | 0.0100499975 | 0.0100499975 | 0.0100499975 | 0.0518460650 | 0.1769846878 | 0.0100499975 | 0.0100499975 |
| `rot-alg:d=5:a=3/2:b=-1/2:n=64` | 0 | 0.2500000000 | 0.1803398875 | 0.1952555171 | 0.1708138565 | 0.1631189606 | 0.1803398875 | 0.1631189606 | 0.1304951685 | 0.0425724725 | 0.0425724725 | 0.1196767361 | 0.0072722465 | 0.0072722465 | 0.0072722465 | 0.0072722465 | 0.1737849098 | 0.0072722465 | 0.0072722465 |
| `rot-irr:d=6:c=5:n=4` | 2 | 0.2500000000 | 0.1474693325 | 0.2444610988 | 0.1096141759 | 0.1096141759 | 0.1474693325 | 0.1403830674 | 0.1293178359 | — | — | 0.1096141759 | 0.1151530772 | 0.1096141759 | 0.1096141759 | 0.1403830674 | 0.1403830674 | 0.1096141759 | 0.1096141759 |
| `rot-irr:d=6:c=5:n=8` | 0 | 0.2500000000 | 0.1474693325 | 0.1262357728 | 0.0442609081 | 0.0442609081 | 0.1474693325 | 0.1403830674 | 0.1293178359 | 0.0646795318 | 0.0442609081 | 0.0442609081 | 0.0442609081 | 0.0442609081 | 0.0442609081 | 0.0442609081 | 0.0646795318 | 0.0442609081 | 0.0442609081 |
| `rot-irr:d=6:c=5:n=22` | 22 | 0.2500000000 | 0.1474693325 | 0.2480405737 | 0.1464237599 | 0.0442609081 | 0.1474693325 | 0.1403830674 | 0.1293178359 | 0.0646795318 | 0.0442609081 | 0.1418013949 | 0.1888258877 | 0.1110668829 | 0.1100226352 | 0.1474693325 | 0.1474693325 | 0.1110668829 | 0.0159633992 |
| `rot-irr:d=6:c=5:n=56` | 0 | 0.2500000000 | 0.1474693325 | 0.2482173323 | 0.1474404212 | 0.0442609081 | 0.1474693325 | 0.1403830674 | 0.1293178359 | 0.0646795318 | 0.0442609081 | 0.1420600167 | 0.0055234471 | 0.0055234471 | 0.0055234471 | 0.0055234471 | 0.0786922002 | 0.0055234471 | 0.0055234471 |
| `rot-irr:d=6:c=5:n=144` | 0 | 0.2500000000 | 0.1474693325 | 0.2279835270 | 0.1367023392 | 0.0442609081 | 0.1474693325 | 0.1403830674 | 0.1293178359 | 0.0646795318 | 0.0442609081 | 0.1290381140 | 0.0015049458 | 0.0015049458 | 0.0015049458 | 0.0015049458 | 0.1156803499 | 0.0015049458 | 0.0015049458 |
| `rot-irr:d=7:c=2:n=4` | 0 | 0.2500000000 | 0.2287565553 | 0.2500000000 | 0.1990558469 | 0.1599136075 | 0.2287565553 | 0.1599136075 | 0.0516322109 | — | — | 0.0533045358 | 0.0516322109 | 0.0516322109 | 0.0516322109 | 0.1973835219 | 0.2203552699 | 0.0516322109 | 0.0516322109 |
| `rot-irr:d=7:c=2:n=8` | 0 | 0.2500000000 | 0.2287565553 | 0.1745202182 | 0.1684027509 | 0.1599136075 | 0.2287565553 | 0.1599136075 | 0.0516322109 | 0.0492399485 | 0.0455353299 | 0.0947752784 | 0.0455353299 | 0.0455353299 | 0.0455353299 | 0.1457513111 | 0.2008401285 | 0.0455353299 | 0.0455353299 |
| `rot-irr:d=7:c=2:n=22` | 0 | 0.2500000000 | 0.2287565553 | 0.2426554147 | 0.2206846511 | 0.1599136075 | 0.2287565553 | 0.1599136075 | 0.0516322109 | 0.0492399485 | 0.0455353299 | 0.1687243511 | 0.0143535741 | 0.0143535741 | 0.0143535741 | 0.0143535741 | 0.0973087833 | 0.0143535741 | 0.0143535741 |
| `rot-irr:d=7:c=2:n=56` | 0 | 0.2500000000 | 0.2287565553 | 0.2398335065 | 0.2164466425 | 0.1599136075 | 0.2287565553 | 0.1599136075 | 0.0516322109 | 0.0492399485 | 0.0455353299 | 0.1974954002 | 0.0032397182 | 0.0032397182 | 0.0032397182 | 0.0497048490 | 0.2165373959 | 0.0032397182 | 0.0032397182 |
| `rot-irr:d=7:c=2:n=144` | 0 | 0.2500000000 | 0.2287565553 | 0.2254869031 | 0.2099563007 | 0.1599136075 | 0.2287565553 | 0.1599136075 | 0.0516322109 | 0.0492399485 | 0.0455353299 | 0.1356103816 | 0.0028571628 | 0.0028571628 | 0.0028571628 | 0.0028571628 | 0.1011550058 | 0.0028571628 | 0.0028571628 |
| `rot-irr:d=14:c=2:n=4` | 2 | 0.2500000000 | 0.1916017074 | 0.1520438938 | 0.1514678783 | 0.1683537491 | 0.1916017074 | 0.1683537491 | 0.1202526779 | — | — | 0.0290599479 | 0.0853029880 | 0.0290599479 | 0.0290599479 | 0.1683537491 | 0.1916017074 | 0.0290599479 | 0.0290599479 |
| `rot-irr:d=14:c=2:n=8` | 0 | 0.2500000000 | 0.1916017074 | 0.2416573868 | 0.1832483729 | 0.1683537491 | 0.1916017074 | 0.1683537491 | 0.1202526779 | 0.0290599479 | 0.0284205643 | 0.1832483729 | 0.0284205643 | 0.0284205643 | 0.0284205643 | 0.1593985141 | 0.1638543059 | 0.0284205643 | 0.0284205643 |
| `rot-irr:d=14:c=2:n=22` | 8 | 0.2500000000 | 0.1916017074 | 0.2481584291 | 0.1841406619 | 0.1683537491 | 0.1916017074 | 0.1683537491 | 0.1202526779 | 0.0290599479 | 0.0284205643 | 0.0721516068 | 0.0578222771 | 0.0494796639 | 0.0466987928 | 0.1616598173 | 0.1916017074 | 0.0494796639 | 0.0244518242 |
| `rot-irr:d=14:c=2:n=56` | 0 | 0.2500000000 | 0.1916017074 | 0.2219275147 | 0.1802713987 | 0.1683537491 | 0.1916017074 | 0.1683537491 | 0.1202526779 | 0.0290599479 | 0.0284205643 | 0.1786977670 | 0.0063938358 | 0.0063938358 | 0.0063938358 | 0.0584165681 | 0.1874542930 | 0.0063938358 | 0.0063938358 |
| `rot-irr:d=14:c=2:n=144` | 0 | 0.2500000000 | 0.1916017074 | 0.2180451062 | 0.1890423272 | 0.1683537491 | 0.1916017074 | 0.1683537491 | 0.1202526779 | 0.0290599479 | 0.0284205643 | 0.1193059486 | 0.0009697436 | 0.0009697436 | 0.0009697436 | 0.0009697436 | 0.1713527362 | 0.0009697436 | 0.0009697436 |
| `rot-rat:p=1:q=8:n=16` | 8 | 0.2500000000 | 0.1875000000 | 0.2500000000 | 0.1875000000 | 0.0000000000 | 0.1875000000 | 0.1666666667 | 0.1250000000 | 0.0000000000 | 0.0000000000 | 0.1875000000 | 0.2500000000 | 0.1875000000 | 0.1875000000 | 0.1875000000 | 0.1875000000 | 0.1875000000 | 0.0000000000 |
| `rot-rat:p=1:q=6:n=4` | 0 | 0.2500000000 | 0.2222222222 | 0.0833333333 | 0.0000000000 | 0.0000000000 | 0.2222222222 | 0.1666666667 | 0.0000000000 | — | — | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.1666666667 | 0.1666666667 | 0.0000000000 | 0.0000000000 |
| `rot-rat:p=13:q=62:n=14` | 0 | 0.2500000000 | 0.2434963580 | 0.2292626728 | 0.2242251739 | 0.0992555831 | 0.2434963580 | 0.1164874552 | 0.0992555831 | 0.0604838710 | 0.0387096774 | 0.2241167435 | 0.0215053763 | 0.0215053763 | 0.0215053763 | 0.0215053763 | 0.1334598355 | 0.0215053763 | 0.0215053763 |
| `rot-rat:p=13:q=62:n=62` | 0 | 0.2500000000 | 0.2434963580 | 0.2500000000 | 0.2434963580 | 0.0992555831 | 0.2434963580 | 0.1164874552 | 0.0992555831 | 0.0604838710 | 0.0387096774 | 0.2431451613 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.1672325976 | 0.0000000000 | 0.0000000000 |
| `rot-rat:p=13:q=62:n=64` | 0 | 0.2500000000 | 0.2434963580 | 0.2213261649 | 0.1164874552 | 0.0992555831 | 0.2434963580 | 0.1164874552 | 0.0992555831 | 0.0604838710 | 0.0387096774 | 0.1146953405 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.1594982079 | 0.0000000000 | 0.0000000000 |
| `rot-rat:p=13:q=62:n=124` | 62 | 0.2500000000 | 0.2434963580 | 0.2500000000 | 0.2434963580 | 0.0992555831 | 0.2434963580 | 0.1164874552 | 0.0992555831 | 0.0604838710 | 0.0387096774 | 0.2431451613 | 0.2500000000 | 0.2434963580 | 0.2431451613 | 0.2434963580 | 0.2434963580 | 0.2434963580 | 0.0000000000 |
| `rot-rat:p=13:q=62:n=126` | 0 | 0.2500000000 | 0.2434963580 | 0.2213261649 | 0.1164874552 | 0.0992555831 | 0.2434963580 | 0.1164874552 | 0.0992555831 | 0.0604838710 | 0.0387096774 | 0.1146953405 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.2434963580 | 0.0000000000 | 0.0000000000 |
| `rot-rat:p=1:q=4:n=8` | 4 | 0.2500000000 | 0.2500000000 | 0.2500000000 | 0.2500000000 | 0.0000000000 | 0.2500000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.2500000000 | 0.2500000000 | 0.2500000000 | 0.2500000000 | 0.2500000000 | 0.2500000000 | 0.2500000000 | 0.0000000000 |
| `rot-rat:p=19:q=70:n=16` | 0 | 0.2500000000 | 0.2481632653 | 0.2341269841 | 0.2171428571 | 0.0721804511 | 0.2481632653 | 0.0721804511 | 0.0696428571 | 0.0659340659 | 0.0600000000 | 0.1172335601 | 0.0190476190 | 0.0190476190 | 0.0190476190 | 0.1460317460 | 0.2394957983 | 0.0190476190 | 0.0190476190 |
| `rot-rat:p=19:q=70:n=70` | 0 | 0.2500000000 | 0.2481632653 | 0.2500000000 | 0.2481632653 | 0.0721804511 | 0.2481632653 | 0.0721804511 | 0.0696428571 | 0.0659340659 | 0.0600000000 | 0.2479925303 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.2000000000 | 0.0000000000 | 0.0000000000 |
| `rot-rat:p=19:q=70:n=72` | 0 | 0.2500000000 | 0.2481632653 | 0.1357142857 | 0.0721804511 | 0.0721804511 | 0.2481632653 | 0.0721804511 | 0.0696428571 | 0.0659340659 | 0.0600000000 | 0.0711111111 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0982142857 | 0.0000000000 | 0.0000000000 |
| `rot-rat:p=19:q=70:n=140` | 70 | 0.2500000000 | 0.2481632653 | 0.2500000000 | 0.2481632653 | 0.0721804511 | 0.2481632653 | 0.0721804511 | 0.0696428571 | 0.0659340659 | 0.0600000000 | 0.2479925303 | 0.2500000000 | 0.2481632653 | 0.2479925303 | 0.2481632653 | 0.2481632653 | 0.2481632653 | 0.0000000000 |
| `rot-rat:p=19:q=70:n=142` | 0 | 0.2500000000 | 0.2481632653 | 0.1357142857 | 0.0721804511 | 0.0721804511 | 0.2481632653 | 0.0721804511 | 0.0696428571 | 0.0659340659 | 0.0600000000 | 0.0711111111 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0721804511 | 0.2481632653 | 0.0000000000 | 0.0000000000 |
| `rot-rat:p=3:q=10:n=10` | 0 | 0.2500000000 | 0.2400000000 | 0.2500000000 | 0.2400000000 | 0.1333333333 | 0.2400000000 | 0.1333333333 | 0.1000000000 | 0.0000000000 | 0.0000000000 | 0.2333333333 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.2000000000 | 0.0000000000 | 0.0000000000 |
| `rot-rat:p=311:q=1009:n=6` | 6 | 0.2500000000 | 0.2364389474 | 0.2281169296 | 0.2144250919 | 0.1449096396 | 0.2364389474 | 0.1449096396 | 0.0914764535 | 0.0532062501 | — | 0.2144250919 | 0.1370168484 | 0.1339302516 | 0.1139956238 | 0.2364389474 | 0.2364389474 | 0.1339302516 | 0.0532062501 |
| `rot-rat:p=20:q=63:n=62` | 0 | 0.2500000000 | 0.2317964223 | 0.1269841270 | 0.1190476190 | 0.1551587302 | 0.2317964223 | 0.1551587302 | 0.0703933747 | 0.0616246499 | 0.0432900433 | 0.1160814494 | 0.0079365079 | 0.0079365079 | 0.0079365079 | 0.0079365079 | 0.1529100529 | 0.0079365079 | 0.0079365079 |
| `rot-rat:p=20:q=63:n=124` | 0 | 0.2500000000 | 0.2317964223 | 0.2063492063 | 0.1551497792 | 0.1551587302 | 0.2317964223 | 0.1551587302 | 0.0703933747 | 0.0616246499 | 0.0432900433 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.1551587302 | 0.2317964223 | 0.0000000000 | 0.0000000000 |
| `rot-rat:p=20:q=63:n=126` | 126 | 0.2500000000 | 0.2317964223 | 0.2499370118 | 0.2316948285 | 0.1551587302 | 0.2317964223 | 0.1551587302 | 0.0703933747 | 0.0616246499 | 0.0432900433 | 0.2316948285 | 0.2500000000 | 0.2317964223 | 0.2316948285 | 0.2317964223 | 0.2317964223 | 0.2317964223 | 0.0000000000 |
| `rot-rat:p=20:q=63:n=128` | 0 | 0.2500000000 | 0.2317964223 | 0.2019841270 | 0.1547619048 | 0.1551587302 | 0.2317964223 | 0.1551587302 | 0.0703933747 | 0.0616246499 | 0.0432900433 | 0.1547619048 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.1551587302 | 0.2317964223 | 0.0000000000 | 0.0000000000 |
| `rot-rat:p=20:q=63:n=252` | 126 | 0.2500000000 | 0.2317964223 | 0.2499370118 | 0.2316948285 | 0.1551587302 | 0.2317964223 | 0.1551587302 | 0.0703933747 | 0.0616246499 | 0.0432900433 | 0.2316948285 | 0.2500000000 | 0.2317964223 | 0.2316948285 | 0.2317964223 | 0.2317964223 | 0.2317964223 | 0.0000000000 |
| `rot-rat:p=1:q=3:n=6` | 6 | 0.2500000000 | 0.2222222222 | 0.2222222222 | 0.1666666667 | 0.1666666667 | 0.2222222222 | 0.1666666667 | 0.0000000000 | 0.0000000000 | — | 0.1666666667 | 0.2500000000 | 0.2222222222 | 0.1666666667 | 0.2222222222 | 0.2222222222 | 0.2222222222 | 0.0000000000 |
| `rot-rat:p=25:q=68:n=16` | 8 | 0.2500000000 | 0.1946366782 | 0.2205882353 | 0.1650326797 | 0.1694117647 | 0.1946366782 | 0.1694117647 | 0.1158088235 | 0.0457516340 | 0.0420168067 | 0.1650326797 | 0.0735294118 | 0.0617647059 | 0.0617647059 | 0.1504524887 | 0.1946366782 | 0.0617647059 | 0.0196078431 |
| `rot-rat:p=25:q=68:n=68` | 0 | 0.2500000000 | 0.1946366782 | 0.2500000000 | 0.1946366782 | 0.1694117647 | 0.1946366782 | 0.1694117647 | 0.1158088235 | 0.0457516340 | 0.0420168067 | 0.1946366782 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.1402714932 | 0.0000000000 | 0.0000000000 |
| `rot-rat:p=25:q=68:n=70` | 0 | 0.2500000000 | 0.1946366782 | 0.1838235294 | 0.1694117647 | 0.1694117647 | 0.1946366782 | 0.1694117647 | 0.1158088235 | 0.0457516340 | 0.0420168067 | 0.1694117647 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.1458333333 | 0.0000000000 | 0.0000000000 |
| `rot-rat:p=25:q=68:n=136` | 68 | 0.2500000000 | 0.1946366782 | 0.2500000000 | 0.1946366782 | 0.1694117647 | 0.1946366782 | 0.1694117647 | 0.1158088235 | 0.0457516340 | 0.0420168067 | 0.1946366782 | 0.2500000000 | 0.1946366782 | 0.1946366782 | 0.1946366782 | 0.1946366782 | 0.1946366782 | 0.0000000000 |
| `rot-rat:p=25:q=68:n=138` | 0 | 0.2500000000 | 0.1946366782 | 0.1838235294 | 0.1694117647 | 0.1694117647 | 0.1946366782 | 0.1694117647 | 0.1158088235 | 0.0457516340 | 0.0420168067 | 0.1694117647 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.1694117647 | 0.1946366782 | 0.0000000000 | 0.0000000000 |
| `rot-rat:p=3:q=8:n=6` | 2 | 0.2500000000 | 0.1875000000 | 0.1875000000 | 0.1666666667 | 0.1666666667 | 0.1875000000 | 0.1666666667 | 0.1250000000 | 0.0000000000 | — | 0.0000000000 | 0.0625000000 | 0.0000000000 | 0.0000000000 | 0.1875000000 | 0.1875000000 | 0.0000000000 | 0.0000000000 |
| `rot-rat:p=144:q=377:n=8` | 0 | 0.2500000000 | 0.1803432093 | 0.2500000000 | 0.1756457030 | 0.1631207633 | 0.1803432093 | 0.1631207633 | 0.1304933154 | 0.0425595327 | 0.0425595327 | 0.1385104245 | 0.0425595327 | 0.0425595327 | 0.0425595327 | 0.1440259170 | 0.1488933159 | 0.0425595327 | 0.0425595327 |
| `rot-rat:p=144:q=377:n=10` | 8 | 0.2500000000 | 0.1803432093 | 0.2099034159 | 0.1583640637 | 0.1631207633 | 0.1803432093 | 0.1631207633 | 0.1304933154 | 0.0425595327 | 0.0425595327 | 0.1583640637 | 0.0942034639 | 0.0802777344 | 0.0663520050 | 0.1724057552 | 0.1803432093 | 0.0802777344 | 0.0385005461 |
| `rot-rat:p=144:q=377:n=16` | 8 | 0.2500000000 | 0.1803432093 | 0.2500000000 | 0.1709035067 | 0.1631207633 | 0.1803432093 | 0.1631207633 | 0.1304933154 | 0.0425595327 | 0.0425595327 | 0.0966329496 | 0.0828912467 | 0.0546206897 | 0.0546206897 | 0.1385104245 | 0.1803432093 | 0.0546206897 | 0.0308143800 |
| `rot-rat:p=144:q=377:n=24` | 0 | 0.2500000000 | 0.1803432093 | 0.2456471468 | 0.1753057839 | 0.1631207633 | 0.1803432093 | 0.1631207633 | 0.1304933154 | 0.0425595327 | 0.0425595327 | 0.1123518825 | 0.0101048377 | 0.0101048377 | 0.0101048377 | 0.0518820260 | 0.1769882778 | 0.0101048377 | 0.0101048377 |
| `rot-rat:p=144:q=377:n=64` | 0 | 0.2500000000 | 0.1803432093 | 0.1955951239 | 0.1709171261 | 0.1631207633 | 0.1803432093 | 0.1631207633 | 0.1304933154 | 0.0425595327 | 0.0425595327 | 0.1195440106 | 0.0072341452 | 0.0072341452 | 0.0072341452 | 0.0072341452 | 0.1737282466 | 0.0072341452 | 0.0072341452 |
| `rot-rat:p=31:q=76:n=18` | 0 | 0.2500000000 | 0.1502770083 | 0.2054953560 | 0.1409812487 | 0.1426146010 | 0.1502770083 | 0.1426146010 | 0.1304824561 | 0.0552631579 | 0.0451127820 | 0.0570175439 | 0.0175438596 | 0.0175438596 | 0.0175438596 | 0.0175438596 | 0.1364522417 | 0.0175438596 | 0.0175438596 |
| `rot-rat:p=31:q=76:n=76` | 0 | 0.2500000000 | 0.1502770083 | 0.2500000000 | 0.1502770083 | 0.1426146010 | 0.1502770083 | 0.1426146010 | 0.1304824561 | 0.0552631579 | 0.0451127820 | 0.1502770083 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.1052631579 | 0.0000000000 | 0.0000000000 |
| `rot-rat:p=31:q=76:n=78` | 0 | 0.2500000000 | 0.1502770083 | 0.2039473684 | 0.1426146010 | 0.1426146010 | 0.1502770083 | 0.1426146010 | 0.1304824561 | 0.0552631579 | 0.0451127820 | 0.1426146010 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.1041666667 | 0.0000000000 | 0.0000000000 |
| `rot-rat:p=31:q=76:n=152` | 76 | 0.2500000000 | 0.1502770083 | 0.2500000000 | 0.1502770083 | 0.1426146010 | 0.1502770083 | 0.1426146010 | 0.1304824561 | 0.0552631579 | 0.0451127820 | 0.1502770083 | 0.2500000000 | 0.1502770083 | 0.1502770083 | 0.1502770083 | 0.1502770083 | 0.1502770083 | 0.0000000000 |
| `rot-rat:p=31:q=76:n=154` | 0 | 0.2500000000 | 0.1502770083 | 0.2039473684 | 0.1426146010 | 0.1426146010 | 0.1502770083 | 0.1426146010 | 0.1304824561 | 0.0552631579 | 0.0451127820 | 0.1426146010 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.1426146010 | 0.1502770083 | 0.0000000000 | 0.0000000000 |
| `rot-rat:p=29:q=71:n=70` | 0 | 0.2500000000 | 0.1495734973 | 0.1267605634 | 0.0794209703 | 0.1420592521 | 0.1495734973 | 0.1420592521 | 0.1302034429 | 0.0578206079 | 0.0455037920 | 0.0707782046 | 0.0070422535 | 0.0070422535 | 0.0070422535 | 0.0070422535 | 0.1386614259 | 0.0070422535 | 0.0070422535 |
| `rot-rat:p=29:q=71:n=140` | 0 | 0.2500000000 | 0.1495734973 | 0.2288732394 | 0.1419852448 | 0.1420592521 | 0.1495734973 | 0.1420592521 | 0.1302034429 | 0.0578206079 | 0.0455037920 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.1420592521 | 0.1495734973 | 0.0000000000 | 0.0000000000 |
| `rot-rat:p=29:q=71:n=142` | 142 | 0.2500000000 | 0.1495734973 | 0.2499504067 | 0.1494410910 | 0.1420592521 | 0.1495734973 | 0.1420592521 | 0.1302034429 | 0.0578206079 | 0.0455037920 | 0.1494410910 | 0.2500000000 | 0.1495734973 | 0.1494410910 | 0.1495734973 | 0.1495734973 | 0.1495734973 | 0.0000000000 |
| `rot-rat:p=29:q=71:n=144` | 0 | 0.2500000000 | 0.1495734973 | 0.2251092763 | 0.1418164157 | 0.1420592521 | 0.1495734973 | 0.1420592521 | 0.1302034429 | 0.0578206079 | 0.0455037920 | 0.1418164157 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.1420592521 | 0.1495734973 | 0.0000000000 | 0.0000000000 |
| `rot-rat:p=29:q=71:n=284` | 142 | 0.2500000000 | 0.1495734973 | 0.2499504067 | 0.1494410910 | 0.1420592521 | 0.1495734973 | 0.1420592521 | 0.1302034429 | 0.0578206079 | 0.0455037920 | 0.1494410910 | 0.2500000000 | 0.1495734973 | 0.1494410910 | 0.1495734973 | 0.1495734973 | 0.1495734973 | 0.0000000000 |
| `rot-cyc:k=96` | 0 | 0.2500000000 | 0.0051812066 | 0.2500000000 | 0.0051812066 | 0.0000000000 | 0.0051812066 | 0.0051810646 | 0.0051809211 | 0.0051806294 | 0.0051801802 | 0.0051812066 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 |
| `rot-cyc:k=48` | 0 | 0.2500000000 | 0.0103081597 | 0.2500000000 | 0.0103081597 | 0.0000000000 | 0.0103081597 | 0.0103070175 | 0.0103058511 | 0.0103034420 | 0.0102996255 | 0.0103081597 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 |
| `rot-cyc:k=24` | 0 | 0.2500000000 | 0.0203993056 | 0.2500000000 | 0.0203993056 | 0.0000000000 | 0.0203993056 | 0.0203900709 | 0.0203804348 | 0.0203598485 | 0.0203252033 | 0.0203993056 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 |
| `rot-cyc:k=16` | 0 | 0.2500000000 | 0.0302734375 | 0.2500000000 | 0.0302734375 | 0.0000000000 | 0.0302734375 | 0.0302419355 | 0.0302083333 | 0.0301339286 | 0.0300000000 | 0.0302734375 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 |
| `rot-cyc:k=6` | 0 | 0.2500000000 | 0.0763888889 | 0.2500000000 | 0.0763888889 | 0.0000000000 | 0.0763888889 | 0.0757575758 | 0.0750000000 | 0.0729166667 | 0.0666666667 | 0.0763888889 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 |
| `rot-cyc:k=5` | 0 | 0.2500000000 | 0.0900000000 | 0.2500000000 | 0.0900000000 | 0.0000000000 | 0.0900000000 | 0.0888888889 | 0.0875000000 | 0.0833333333 | 0.0666666667 | 0.0900000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 |
| `rot-cyc:k=4` | 0 | 0.2500000000 | 0.1093750000 | 0.2500000000 | 0.1093750000 | 0.0000000000 | 0.1093750000 | 0.1071428571 | 0.1041666667 | 0.0937500000 | 0.0000000000 | 0.1093750000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 |
| `rot-cyc:k=3` | 0 | 0.2500000000 | 0.1388888889 | 0.2500000000 | 0.1388888889 | 0.0000000000 | 0.1388888889 | 0.1333333333 | 0.1250000000 | 0.0833333333 | 0.0000000000 | 0.1388888889 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 |
| `rot-cyc:k=2` | 0 | 0.2500000000 | 0.1875000000 | 0.2500000000 | 0.1875000000 | 0.0000000000 | 0.1875000000 | 0.1666666667 | 0.1250000000 | 0.0000000000 | 0.0000000000 | 0.1875000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 |
| `rot-cyc:k=1` | 0 | 0.2500000000 | 0.2500000000 | 0.2500000000 | 0.2500000000 | 0.0000000000 | 0.2500000000 | 0.0000000000 | 0.0000000000 | — | — | 0.2500000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 |

$D_n$ だけの予測（`C`）が、現在の面だけの基準（`face`）より大きいriskになる条件は、次の12件である（どれも、すき間の条件を満たさない）: `rot-alg:d=5:a=3/2:b=-1/2:n=2`、`rot-irr:d=6:c=5:n=22`、`rot-rat:p=1:q=8:n=16`、`rot-rat:p=13:q=62:n=124`、`rot-rat:p=19:q=70:n=140`、`rot-rat:p=20:q=63:n=126`、`rot-rat:p=20:q=63:n=252`、`rot-rat:p=1:q=3:n=6`、`rot-rat:p=25:q=68:n=136`、`rot-rat:p=31:q=76:n=152`、`rot-rat:p=29:q=71:n=142`、`rot-rat:p=29:q=71:n=284`。

### 5.4 $(B,D_n)$ と基準の比較

「riskが等しい基準」は、その基準のriskが $R(B,D_n)$ と厳密に等しい基準である。「$(B,D_n)$ より狭義に小さい基準」は、$(B,D_n)$ が負ける基準である。

| 条件 | $\mu_h$ | $(B,D_n)$ が狭義に小さい基準 | riskが等しい基準 | $(B,D_n)$ より狭義に小さい基準 | 列の全体との関係 |
| --- | ---: | --- | --- | --- | --- |
| `rot-irr:d=2:c=4:n=18` | 10 | `none`、`face`、`count`、`count_face`、`markov_1`、`markov_2`、`markov_3`、`BV` | 無し | `run`、`markov_5`、`markov_8` | 列の全体より大きい |
| `rot-irr:d=2:c=4:n=30` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 無し | 無し | 等しい |
| `rot-irr:d=2:c=3:n=4` | 2 | `none`、`face`、`count`、`markov_1`、`markov_2`、`markov_3` | `count_face`、`run`、`BV` | 無し | 等しい |
| `rot-irr:d=2:c=3:n=8` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`BV` | `markov_8` | 無し | 等しい |
| `rot-irr:d=2:c=3:n=22` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 無し | 無し | 等しい |
| `rot-irr:d=2:c=3:n=56` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 無し | 無し | 等しい |
| `rot-irr:d=2:c=3:n=144` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 無し | 無し | 等しい |
| `rot-alg:d=2:a=-1:b=1:n=34` | 12 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`BV` | 無し | `markov_8` | 列の全体より大きい |
| `rot-alg:d=2:a=-1:b=1:n=40` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 無し | 無し | 等しい |
| `rot-alg:d=2:a=-1:b=1:n=58` | 58 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`BV` | 無し | `markov_8` | 列の全体より大きい |
| `rot-irr:d=5:c=2:n=4` | 2 | `none`、`face`、`count`、`markov_1`、`markov_2`、`markov_3` | `count_face`、`run`、`BV` | 無し | 等しい |
| `rot-irr:d=5:c=2:n=8` | 0 | `none`、`face`、`count`、`count_face`、`markov_1`、`markov_2`、`markov_3`、`BV` | `run`、`markov_5`、`markov_8` | 無し | 等しい |
| `rot-irr:d=5:c=2:n=22` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 無し | 無し | 等しい |
| `rot-irr:d=5:c=2:n=56` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 無し | 無し | 等しい |
| `rot-irr:d=5:c=2:n=144` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 無し | 無し | 等しい |
| `rot-alg:d=5:a=3/2:b=-1/2:n=2` | 2 | `none`、`face`、`count`、`markov_1` | `count_face`、`run`、`markov_2`、`BV` | 無し | 等しい |
| `rot-alg:d=5:a=3/2:b=-1/2:n=8` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`BV` | `markov_5`、`markov_8` | 無し | 等しい |
| `rot-alg:d=5:a=3/2:b=-1/2:n=10` | 8 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`BV` | 無し | `markov_5`、`markov_8` | 列の全体より大きい |
| `rot-alg:d=5:a=3/2:b=-1/2:n=16` | 8 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`BV` | 無し | `markov_5`、`markov_8` | 列の全体より大きい |
| `rot-alg:d=5:a=3/2:b=-1/2:n=24` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 無し | 無し | 等しい |
| `rot-alg:d=5:a=3/2:b=-1/2:n=64` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 無し | 無し | 等しい |
| `rot-irr:d=6:c=5:n=4` | 2 | `none`、`face`、`count`、`markov_1`、`markov_2`、`markov_3` | `count_face`、`run`、`BV` | 無し | 等しい |
| `rot-irr:d=6:c=5:n=8` | 0 | `none`、`face`、`count`、`markov_1`、`markov_2`、`markov_3`、`markov_5` | `count_face`、`run`、`markov_8`、`BV` | 無し | 等しい |
| `rot-irr:d=6:c=5:n=22` | 22 | `none`、`face`、`count`、`count_face`、`markov_1`、`markov_2`、`markov_3`、`BV` | 無し | `run`、`markov_5`、`markov_8` | 列の全体より大きい |
| `rot-irr:d=6:c=5:n=56` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 無し | 無し | 等しい |
| `rot-irr:d=6:c=5:n=144` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 無し | 無し | 等しい |
| `rot-irr:d=7:c=2:n=4` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`BV` | `markov_3` | 無し | 等しい |
| `rot-irr:d=7:c=2:n=8` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`BV` | `markov_8` | 無し | 等しい |
| `rot-irr:d=7:c=2:n=22` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 無し | 無し | 等しい |
| `rot-irr:d=7:c=2:n=56` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 無し | 無し | 等しい |
| `rot-irr:d=7:c=2:n=144` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 無し | 無し | 等しい |
| `rot-irr:d=14:c=2:n=4` | 2 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3` | `BV` | 無し | 等しい |
| `rot-irr:d=14:c=2:n=8` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`BV` | `markov_8` | 無し | 等しい |
| `rot-irr:d=14:c=2:n=22` | 8 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`BV` | 無し | `markov_5`、`markov_8` | 列の全体より大きい |
| `rot-irr:d=14:c=2:n=56` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 無し | 無し | 等しい |
| `rot-irr:d=14:c=2:n=144` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 無し | 無し | 等しい |
| `rot-rat:p=1:q=8:n=16` | 8 | `none`、`count` | `face`、`count_face`、`markov_1`、`BV` | `run`、`markov_2`、`markov_3`、`markov_5`、`markov_8` | 列の全体より大きい |
| `rot-rat:p=1:q=6:n=4` | 0 | `none`、`face`、`count`、`markov_1`、`markov_2` | `count_face`、`run`、`markov_3`、`BV` | 無し | 等しい |
| `rot-rat:p=13:q=62:n=14` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 無し | 無し | 等しい |
| `rot-rat:p=13:q=62:n=62` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 無し | 無し | 等しい |
| `rot-rat:p=13:q=62:n=64` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 無し | 無し | 等しい |
| `rot-rat:p=13:q=62:n=124` | 62 | `none`、`count` | `face`、`count_face`、`markov_1` | `run`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 列の全体より大きい |
| `rot-rat:p=13:q=62:n=126` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 無し | 無し | 等しい |
| `rot-rat:p=1:q=4:n=8` | 4 | 無し | `none`、`face`、`count`、`count_face`、`markov_1`、`BV` | `run`、`markov_2`、`markov_3`、`markov_5`、`markov_8` | 列の全体より大きい |
| `rot-rat:p=19:q=70:n=16` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 無し | 無し | 等しい |
| `rot-rat:p=19:q=70:n=70` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 無し | 無し | 等しい |
| `rot-rat:p=19:q=70:n=72` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 無し | 無し | 等しい |
| `rot-rat:p=19:q=70:n=140` | 70 | `none`、`count` | `face`、`count_face`、`markov_1` | `run`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 列の全体より大きい |
| `rot-rat:p=19:q=70:n=142` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 無し | 無し | 等しい |
| `rot-rat:p=3:q=10:n=10` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`BV` | `markov_5`、`markov_8` | 無し | 等しい |
| `rot-rat:p=311:q=1009:n=6` | 6 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`BV` | 無し | `markov_3`、`markov_5` | 列の全体より大きい |
| `rot-rat:p=20:q=63:n=62` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 無し | 無し | 等しい |
| `rot-rat:p=20:q=63:n=124` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8` | `BV` | 無し | 等しい |
| `rot-rat:p=20:q=63:n=126` | 126 | `none`、`count` | `face`、`markov_1` | `count_face`、`run`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 列の全体より大きい |
| `rot-rat:p=20:q=63:n=128` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 無し | 無し | 等しい |
| `rot-rat:p=20:q=63:n=252` | 126 | `none`、`count` | `face`、`markov_1` | `count_face`、`run`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 列の全体より大きい |
| `rot-rat:p=1:q=3:n=6` | 6 | `none` | `face`、`count`、`markov_1` | `count_face`、`run`、`markov_2`、`markov_3`、`markov_5`、`BV` | 列の全体より大きい |
| `rot-rat:p=25:q=68:n=16` | 8 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`BV` | 無し | `markov_5`、`markov_8` | 列の全体より大きい |
| `rot-rat:p=25:q=68:n=68` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 無し | 無し | 等しい |
| `rot-rat:p=25:q=68:n=70` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 無し | 無し | 等しい |
| `rot-rat:p=25:q=68:n=136` | 68 | `none`、`count` | `face`、`count_face`、`markov_1`、`BV` | `run`、`markov_2`、`markov_3`、`markov_5`、`markov_8` | 列の全体より大きい |
| `rot-rat:p=25:q=68:n=138` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 無し | 無し | 等しい |
| `rot-rat:p=3:q=8:n=6` | 2 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3` | `markov_5`、`BV` | 無し | 等しい |
| `rot-rat:p=144:q=377:n=8` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`BV` | `markov_5`、`markov_8` | 無し | 等しい |
| `rot-rat:p=144:q=377:n=10` | 8 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`BV` | 無し | `markov_5`、`markov_8` | 列の全体より大きい |
| `rot-rat:p=144:q=377:n=16` | 8 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`BV` | 無し | `markov_5`、`markov_8` | 列の全体より大きい |
| `rot-rat:p=144:q=377:n=24` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 無し | 無し | 等しい |
| `rot-rat:p=144:q=377:n=64` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 無し | 無し | 等しい |
| `rot-rat:p=31:q=76:n=18` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 無し | 無し | 等しい |
| `rot-rat:p=31:q=76:n=76` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 無し | 無し | 等しい |
| `rot-rat:p=31:q=76:n=78` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 無し | 無し | 等しい |
| `rot-rat:p=31:q=76:n=152` | 76 | `none`、`count` | `face`、`count_face`、`markov_1`、`BV` | `run`、`markov_2`、`markov_3`、`markov_5`、`markov_8` | 列の全体より大きい |
| `rot-rat:p=31:q=76:n=154` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 無し | 無し | 等しい |
| `rot-rat:p=29:q=71:n=70` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 無し | 無し | 等しい |
| `rot-rat:p=29:q=71:n=140` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8` | `BV` | 無し | 等しい |
| `rot-rat:p=29:q=71:n=142` | 142 | `none`、`count` | `face`、`markov_1` | `count_face`、`run`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 列の全体より大きい |
| `rot-rat:p=29:q=71:n=144` | 0 | `none`、`face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 無し | 無し | 等しい |
| `rot-rat:p=29:q=71:n=284` | 142 | `none`、`count` | `face`、`markov_1` | `count_face`、`run`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | 列の全体より大きい |
| `rot-cyc:k=96` | 0 | `none`、`face`、`count`、`count_face`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | `run` | 無し | 等しい |
| `rot-cyc:k=48` | 0 | `none`、`face`、`count`、`count_face`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | `run` | 無し | 等しい |
| `rot-cyc:k=24` | 0 | `none`、`face`、`count`、`count_face`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | `run` | 無し | 等しい |
| `rot-cyc:k=16` | 0 | `none`、`face`、`count`、`count_face`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | `run` | 無し | 等しい |
| `rot-cyc:k=6` | 0 | `none`、`face`、`count`、`count_face`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | `run` | 無し | 等しい |
| `rot-cyc:k=5` | 0 | `none`、`face`、`count`、`count_face`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8`、`BV` | `run` | 無し | 等しい |
| `rot-cyc:k=4` | 0 | `none`、`face`、`count`、`count_face`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`BV` | `run`、`markov_8` | 無し | 等しい |
| `rot-cyc:k=3` | 0 | `none`、`face`、`count`、`count_face`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`BV` | `run`、`markov_8` | 無し | 等しい |
| `rot-cyc:k=2` | 0 | `none`、`face`、`count`、`count_face`、`markov_1`、`markov_2`、`markov_3`、`BV` | `run`、`markov_5`、`markov_8` | 無し | 等しい |
| `rot-cyc:k=1` | 0 | `none`、`face`、`count`、`count_face`、`markov_1`、`BV` | `run`、`markov_2`、`markov_3` | 無し | 等しい |

- $\mu_h\le2$ の66件では、全部で $R(B,D_n)=R(B,V,D_n)=R_H(n)$ である（F7 の2）。連の長さの基準に対しては、49件で狭義に小さく、17件で等しい。等しい17件は、$1/\beta$ が整数の条件（周期ネックレスの10件と $\alpha=\frac16$）と、$n\le2\lfloor1/\beta\rfloor$ の条件である（F7 の3）。
- $\mu_h\ge4$ の22件では、全部で $R(B,D_n)>R_H(n)$ である（命題ではない。値の報告である）。そのうち特徴が定数でない11件（`rot-irr:d=2:c=4:n=18`、`rot-alg:d=2:a=-1:b=1:n=34`、`rot-alg:d=2:a=-1:b=1:n=58`、`rot-alg:d=5:a=3/2:b=-1/2:n=10`、`rot-alg:d=5:a=3/2:b=-1/2:n=16`、`rot-irr:d=6:c=5:n=22`、`rot-irr:d=14:c=2:n=22`、`rot-rat:p=311:q=1009:n=6`、`rot-rat:p=25:q=68:n=16`、`rot-rat:p=144:q=377:n=10`、`rot-rat:p=144:q=377:n=16`）では、$(B,D_n)$ より狭義に良い基準がある（表の五列目）。
- 三つ組 $(B,V,D_n)$ が列の全体と同じriskになった $\mu_h\ge4$ の条件は、`rot-irr:d=2:c=4:n=18` の1件だけである。

### 5.5 除去比較

四つの差を並べる。太字の **0** は、差が厳密に0であることを表す。三列目（$R(B,V)-R(B,V,D_n)$）が、正準定義の N2 の式の形（$(B,V)$ の後で $C$ が足す分）に当たる。

| 条件 | $\mu_h$ | $R(B)-R(B,D_n)$ | $R(B)-R(B,V)$ | $R(B,V)-R(B,V,D_n)$ | $R(B,D_n)-R(B,V,D_n)$ |
| --- | ---: | ---: | ---: | ---: | ---: |
| `rot-irr:d=2:c=4:n=18` | 10 | 0.1095341256 | 0.1054563517 | 0.0325048986 | 0.0284271247 |
| `rot-irr:d=2:c=4:n=30` | 0 | 0.1591629285 | 0.0080618765 | 0.1511010520 | **0** |
| `rot-irr:d=2:c=3:n=4` | 2 | 0.1349166062 | 0.1349166062 | **0** | **0** |
| `rot-irr:d=2:c=3:n=8` | 0 | 0.1590508339 | 0.0266337800 | 0.1324170539 | **0** |
| `rot-irr:d=2:c=3:n=22` | 0 | 0.1833834692 | 0.0033453783 | 0.1800380909 | **0** |
| `rot-irr:d=2:c=3:n=56` | 0 | 0.1940036173 | 0.0974469075 | 0.0965567098 | **0** |
| `rot-irr:d=2:c=3:n=144` | 0 | 0.1979751914 | 0.0284700950 | 0.1695050964 | **0** |
| `rot-alg:d=2:a=-1:b=1:n=34` | 12 | 0.1042670967 | 0.0762220512 | 0.0304981498 | 0.0024531043 |
| `rot-alg:d=2:a=-1:b=1:n=40` | 0 | 0.1379515416 | 0.0848867381 | 0.0530648035 | **0** |
| `rot-alg:d=2:a=-1:b=1:n=58` | 58 | 0.1009118500 | 0.0034168585 | 0.0989533908 | 0.0014583993 |
| `rot-irr:d=5:c=2:n=4` | 2 | 0.1352549156 | 0.1352549156 | **0** | **0** |
| `rot-irr:d=5:c=2:n=8` | 0 | 0.1377674150 | 0.0418517466 | 0.0959156684 | **0** |
| `rot-irr:d=5:c=2:n=22` | 0 | 0.1702898900 | 0.0934781980 | 0.0768116920 | **0** |
| `rot-irr:d=5:c=2:n=56` | 0 | 0.1730676410 | 0.0561820012 | 0.1168856398 | **0** |
| `rot-irr:d=5:c=2:n=144` | 0 | 0.1779674049 | 0.0003068501 | 0.1776605548 | **0** |
| `rot-alg:d=5:a=3/2:b=-1/2:n=2` | 2 | 0.0172209269 | 0.0172209269 | **0** | **0** |
| `rot-alg:d=5:a=3/2:b=-1/2:n=8` | 0 | 0.1377674150 | 0.0418517466 | 0.0959156684 | **0** |
| `rot-alg:d=5:a=3/2:b=-1/2:n=10` | 8 | 0.1000366569 | 0.0219806740 | 0.0919880054 | 0.0139320225 |
| `rot-alg:d=5:a=3/2:b=-1/2:n=16` | 8 | 0.1257800444 | 0.0837482862 | 0.0420317582 | **0** |
| `rot-alg:d=5:a=3/2:b=-1/2:n=24` | 0 | 0.1702898900 | 0.0679211141 | 0.1023687759 | **0** |
| `rot-alg:d=5:a=3/2:b=-1/2:n=64` | 0 | 0.1730676410 | 0.0606631514 | 0.1124044896 | **0** |
| `rot-irr:d=6:c=5:n=4` | 2 | 0.0378551566 | 0.0378551566 | **0** | **0** |
| `rot-irr:d=6:c=5:n=8` | 0 | 0.1032084244 | 0.1032084244 | **0** | **0** |
| `rot-irr:d=6:c=5:n=22` | 22 | 0.0364024496 | 0.0056679376 | 0.0317787596 | 0.0010442476 |
| `rot-irr:d=6:c=5:n=56` | 0 | 0.1419458854 | 0.0054093158 | 0.1365365696 | **0** |
| `rot-irr:d=6:c=5:n=144` | 0 | 0.1459643867 | 0.0184312185 | 0.1275331682 | **0** |
| `rot-irr:d=7:c=2:n=4` | 0 | 0.1771243445 | 0.1754520195 | 0.0016723250 | **0** |
| `rot-irr:d=7:c=2:n=8` | 0 | 0.1832212255 | 0.1339812770 | 0.0492399485 | **0** |
| `rot-irr:d=7:c=2:n=22` | 0 | 0.2144029812 | 0.0600322042 | 0.1543707770 | **0** |
| `rot-irr:d=7:c=2:n=56` | 0 | 0.2255168372 | 0.0312611551 | 0.1942556821 | **0** |
| `rot-irr:d=7:c=2:n=144` | 0 | 0.2258993925 | 0.0931461737 | 0.1327532187 | **0** |
| `rot-irr:d=14:c=2:n=4` | 2 | 0.1625417595 | 0.1625417595 | **0** | **0** |
| `rot-irr:d=14:c=2:n=8` | 0 | 0.1631811431 | 0.0083533346 | 0.1548278085 | **0** |
| `rot-irr:d=14:c=2:n=22` | 8 | 0.1421220435 | 0.1194501007 | 0.0254528139 | 0.0027808711 |
| `rot-irr:d=14:c=2:n=56` | 0 | 0.1852078717 | 0.0129039404 | 0.1723039312 | **0** |
| `rot-irr:d=14:c=2:n=144` | 0 | 0.1906319638 | 0.0722957589 | 0.1183362049 | **0** |
| `rot-rat:p=1:q=8:n=16` | 8 | **0** | **0** | **0** | **0** |
| `rot-rat:p=1:q=6:n=4` | 0 | 0.2222222222 | 0.2222222222 | **0** | **0** |
| `rot-rat:p=13:q=62:n=14` | 0 | 0.2219909816 | 0.0193796145 | 0.2026113671 | **0** |
| `rot-rat:p=13:q=62:n=62` | 0 | 0.2434963580 | 0.0003511967 | 0.2431451613 | **0** |
| `rot-rat:p=13:q=62:n=64` | 0 | 0.2434963580 | 0.1288010175 | 0.1146953405 | **0** |
| `rot-rat:p=13:q=62:n=124` | 62 | **0** | 0.0003511967 | **0** | 0.0003511967 |
| `rot-rat:p=13:q=62:n=126` | 0 | 0.2434963580 | 0.1288010175 | 0.1146953405 | **0** |
| `rot-rat:p=1:q=4:n=8` | 4 | **0** | **0** | **0** | **0** |
| `rot-rat:p=19:q=70:n=16` | 0 | 0.2291156463 | 0.1309297052 | 0.0981859410 | **0** |
| `rot-rat:p=19:q=70:n=70` | 0 | 0.2481632653 | 0.0001707350 | 0.2479925303 | **0** |
| `rot-rat:p=19:q=70:n=72` | 0 | 0.2481632653 | 0.1770521542 | 0.0711111111 | **0** |
| `rot-rat:p=19:q=70:n=140` | 70 | **0** | 0.0001707350 | **0** | 0.0001707350 |
| `rot-rat:p=19:q=70:n=142` | 0 | 0.2481632653 | 0.1770521542 | 0.0711111111 | **0** |
| `rot-rat:p=3:q=10:n=10` | 0 | 0.2400000000 | 0.0066666667 | 0.2333333333 | **0** |
| `rot-rat:p=311:q=1009:n=6` | 6 | 0.1025086958 | 0.0220138555 | 0.1004294681 | 0.0199346278 |
| `rot-rat:p=20:q=63:n=62` | 0 | 0.2238599143 | 0.1157149729 | 0.1081449415 | **0** |
| `rot-rat:p=20:q=63:n=124` | 0 | 0.2317964223 | 0.2317964223 | **0** | **0** |
| `rot-rat:p=20:q=63:n=126` | 126 | **0** | 0.0001015938 | **0** | 0.0001015938 |
| `rot-rat:p=20:q=63:n=128` | 0 | 0.2317964223 | 0.0770345175 | 0.1547619048 | **0** |
| `rot-rat:p=20:q=63:n=252` | 126 | **0** | 0.0001015938 | **0** | 0.0001015938 |
| `rot-rat:p=1:q=3:n=6` | 6 | **0** | 0.0555555556 | **0** | 0.0555555556 |
| `rot-rat:p=25:q=68:n=16` | 8 | 0.1328719723 | 0.0296039985 | 0.1032679739 | **0** |
| `rot-rat:p=25:q=68:n=68` | 0 | 0.1946366782 | **0** | 0.1946366782 | **0** |
| `rot-rat:p=25:q=68:n=70` | 0 | 0.1946366782 | 0.0252249135 | 0.1694117647 | **0** |
| `rot-rat:p=25:q=68:n=136` | 68 | **0** | **0** | **0** | **0** |
| `rot-rat:p=25:q=68:n=138` | 0 | 0.1946366782 | 0.0252249135 | 0.1694117647 | **0** |
| `rot-rat:p=3:q=8:n=6` | 2 | 0.1875000000 | 0.1875000000 | **0** | **0** |
| `rot-rat:p=144:q=377:n=8` | 0 | 0.1377836767 | 0.0418327848 | 0.0959508918 | **0** |
| `rot-rat:p=144:q=377:n=10` | 8 | 0.1000654749 | 0.0219791456 | 0.0920120588 | 0.0139257294 |
| `rot-rat:p=144:q=377:n=16` | 8 | 0.1257225197 | 0.0837102597 | 0.0420122600 | **0** |
| `rot-rat:p=144:q=377:n=24` | 0 | 0.1702383716 | 0.0679913269 | 0.1022470448 | **0** |
| `rot-rat:p=144:q=377:n=64` | 0 | 0.1731090642 | 0.0607991987 | 0.1123098654 | **0** |
| `rot-rat:p=31:q=76:n=18` | 0 | 0.1327331487 | 0.0932594645 | 0.0394736842 | **0** |
| `rot-rat:p=31:q=76:n=76` | 0 | 0.1502770083 | **0** | 0.1502770083 | **0** |
| `rot-rat:p=31:q=76:n=78` | 0 | 0.1502770083 | 0.0076624073 | 0.1426146010 | **0** |
| `rot-rat:p=31:q=76:n=152` | 76 | **0** | **0** | **0** | **0** |
| `rot-rat:p=31:q=76:n=154` | 0 | 0.1502770083 | 0.0076624073 | 0.1426146010 | **0** |
| `rot-rat:p=29:q=71:n=70` | 0 | 0.1425312438 | 0.0787952927 | 0.0637359511 | **0** |
| `rot-rat:p=29:q=71:n=140` | 0 | 0.1495734973 | 0.1495734973 | **0** | **0** |
| `rot-rat:p=29:q=71:n=142` | 142 | **0** | 0.0001324063 | **0** | 0.0001324063 |
| `rot-rat:p=29:q=71:n=144` | 0 | 0.1495734973 | 0.0077570816 | 0.1418164157 | **0** |
| `rot-rat:p=29:q=71:n=284` | 142 | **0** | 0.0001324063 | **0** | 0.0001324063 |
| `rot-cyc:k=96` | 0 | 0.0051812066 | **0** | 0.0051812066 | **0** |
| `rot-cyc:k=48` | 0 | 0.0103081597 | **0** | 0.0103081597 | **0** |
| `rot-cyc:k=24` | 0 | 0.0203993056 | **0** | 0.0203993056 | **0** |
| `rot-cyc:k=16` | 0 | 0.0302734375 | **0** | 0.0302734375 | **0** |
| `rot-cyc:k=6` | 0 | 0.0763888889 | **0** | 0.0763888889 | **0** |
| `rot-cyc:k=5` | 0 | 0.0900000000 | **0** | 0.0900000000 | **0** |
| `rot-cyc:k=4` | 0 | 0.1093750000 | **0** | 0.1093750000 | **0** |
| `rot-cyc:k=3` | 0 | 0.1388888889 | **0** | 0.1388888889 | **0** |
| `rot-cyc:k=2` | 0 | 0.1875000000 | **0** | 0.1875000000 | **0** |
| `rot-cyc:k=1` | 0 | 0.2500000000 | **0** | 0.2500000000 | **0** |

- $(B,V)$ の後で $D_n$ が足す分が0の条件は21件である。特徴が定数の11件のほかに、次の10件がある: `rot-irr:d=2:c=3:n=4`、`rot-irr:d=5:c=2:n=4`、`rot-alg:d=5:a=3/2:b=-1/2:n=2`、`rot-irr:d=6:c=5:n=4`、`rot-irr:d=6:c=5:n=8`、`rot-irr:d=14:c=2:n=4`、`rot-rat:p=1:q=6:n=4`、`rot-rat:p=20:q=63:n=124`、`rot-rat:p=3:q=8:n=6`、`rot-rat:p=29:q=71:n=140`。これらの条件では、$(B,V)$ だけで、$(B,V,D_n)$ と同じriskになる。
- $(B,D_n)$ の後で $V$ が足す分（四列目）は、$\mu_h\le2$ の66件では全部0である（F7 の2）。$\mu_h\ge4$ で特徴が定数でない11件のうち8件では正である。値として報告するだけで、$V$ と $C$ の両方が必要な形としては書かない。

### 5.6 粗い特徴

`BZ` は $(B,Z_n)$、`BS` は $(B,s^*)$、`BG` は $(B,\Sigma_n)$ である。「… と `face`」の欄は、現在の面だけの基準との比較（狭義に小さいか、等しいか）、「… と列の全体」の欄は、列の全体を使う予測との比較（等しいか、大きいか）である。

| 条件 | $\mu_h$ | すき間の条件 | 列の数 | `BC` の区分 | `BZ` の区分 | `BZ` と `face` | `BZ` と列の全体 | `BS` の区分 | `BS` と `face` | `BS` と列の全体 | `BG` の区分 | `BG` と列の全体 |
| --- | ---: | --- | ---: | ---: | ---: | --- | --- | ---: | --- | --- | ---: | --- |
| `rot-irr:d=2:c=4:n=18` | 10 | 満たさない | 36 | 28 | 10 | 狭義に小さい | 大きい | 2 | **等しい** | 大きい | 28 | 大きい |
| `rot-irr:d=2:c=4:n=30` | 0 | 満たす | 60 | 60 | 60 | 狭義に小さい | 等しい | 12 | 狭義に小さい | 大きい | 60 | 等しい |
| `rot-irr:d=2:c=3:n=4` | 2 | 満たさない | 8 | 8 | 4 | 狭義に小さい | 大きい | 4 | 狭義に小さい | 大きい | 8 | 等しい |
| `rot-irr:d=2:c=3:n=8` | 0 | 満たす | 16 | 16 | 16 | 狭義に小さい | 等しい | 8 | 狭義に小さい | 等しい | 16 | 等しい |
| `rot-irr:d=2:c=3:n=22` | 0 | 満たす | 44 | 44 | 44 | 狭義に小さい | 等しい | 8 | 狭義に小さい | 大きい | 44 | 等しい |
| `rot-irr:d=2:c=3:n=56` | 0 | 満たす | 112 | 112 | 90 | 狭義に小さい | 大きい | 6 | 狭義に小さい | 大きい | 112 | 等しい |
| `rot-irr:d=2:c=3:n=144` | 0 | 満たす | 288 | 288 | 280 | 狭義に小さい | 等しい | 36 | 狭義に小さい | 大きい | 288 | 等しい |
| `rot-alg:d=2:a=-1:b=1:n=34` | 12 | 満たさない | 68 | 58 | 24 | 狭義に小さい | 大きい | 2 | **等しい** | 大きい | 58 | 大きい |
| `rot-alg:d=2:a=-1:b=1:n=40` | 0 | 満たす | 80 | 80 | 72 | 狭義に小さい | 大きい | 6 | 狭義に小さい | 大きい | 80 | 等しい |
| `rot-alg:d=2:a=-1:b=1:n=58` | 58 | 満たさない | 116 | 60 | 2 | **等しい** | 大きい | 2 | **等しい** | 大きい | 60 | 大きい |
| `rot-irr:d=5:c=2:n=4` | 2 | 満たさない | 8 | 8 | 4 | 狭義に小さい | 大きい | 4 | 狭義に小さい | 大きい | 8 | 等しい |
| `rot-irr:d=5:c=2:n=8` | 0 | 満たす | 16 | 16 | 16 | 狭義に小さい | 等しい | 8 | 狭義に小さい | 大きい | 16 | 等しい |
| `rot-irr:d=5:c=2:n=22` | 0 | 満たす | 44 | 44 | 42 | 狭義に小さい | 大きい | 6 | 狭義に小さい | 大きい | 44 | 等しい |
| `rot-irr:d=5:c=2:n=56` | 0 | 満たす | 112 | 112 | 110 | 狭義に小さい | 大きい | 8 | 狭義に小さい | 大きい | 112 | 等しい |
| `rot-irr:d=5:c=2:n=144` | 0 | 満たす | 288 | 288 | 288 | 狭義に小さい | 等しい | 16 | 狭義に小さい | 大きい | 288 | 等しい |
| `rot-alg:d=5:a=3/2:b=-1/2:n=2` | 2 | 満たさない | 4 | 4 | 2 | **等しい** | 大きい | 2 | **等しい** | 大きい | 4 | 等しい |
| `rot-alg:d=5:a=3/2:b=-1/2:n=8` | 0 | 満たす | 16 | 16 | 6 | 狭義に小さい | 大きい | 4 | 狭義に小さい | 大きい | 16 | 等しい |
| `rot-alg:d=5:a=3/2:b=-1/2:n=10` | 8 | 満たさない | 20 | 14 | 4 | 狭義に小さい | 大きい | 2 | **等しい** | 大きい | 14 | 大きい |
| `rot-alg:d=5:a=3/2:b=-1/2:n=16` | 8 | 満たさない | 32 | 26 | 10 | 狭義に小さい | 大きい | 2 | **等しい** | 大きい | 26 | 大きい |
| `rot-alg:d=5:a=3/2:b=-1/2:n=24` | 0 | 満たす | 48 | 48 | 42 | 狭義に小さい | 大きい | 6 | 狭義に小さい | 大きい | 48 | 等しい |
| `rot-alg:d=5:a=3/2:b=-1/2:n=64` | 0 | 満たす | 128 | 128 | 128 | 狭義に小さい | 等しい | 10 | 狭義に小さい | 大きい | 128 | 等しい |
| `rot-irr:d=6:c=5:n=4` | 2 | 満たさない | 8 | 8 | 4 | 狭義に小さい | 大きい | 4 | 狭義に小さい | 大きい | 8 | 等しい |
| `rot-irr:d=6:c=5:n=8` | 0 | 満たす | 16 | 16 | 16 | 狭義に小さい | 等しい | 8 | 狭義に小さい | 大きい | 16 | 等しい |
| `rot-irr:d=6:c=5:n=22` | 22 | 満たさない | 44 | 24 | 2 | **等しい** | 大きい | 2 | **等しい** | 大きい | 24 | 大きい |
| `rot-irr:d=6:c=5:n=56` | 0 | 満たす | 112 | 112 | 112 | 狭義に小さい | 等しい | 16 | 狭義に小さい | 大きい | 112 | 等しい |
| `rot-irr:d=6:c=5:n=144` | 0 | 満たす | 288 | 288 | 288 | 狭義に小さい | 等しい | 16 | 狭義に小さい | 大きい | 288 | 等しい |
| `rot-irr:d=7:c=2:n=4` | 0 | 満たす | 8 | 8 | 6 | 狭義に小さい | 大きい | 4 | 狭義に小さい | 大きい | 8 | 等しい |
| `rot-irr:d=7:c=2:n=8` | 0 | 満たす | 16 | 16 | 10 | 狭義に小さい | 大きい | 4 | 狭義に小さい | 大きい | 16 | 等しい |
| `rot-irr:d=7:c=2:n=22` | 0 | 満たす | 44 | 44 | 44 | 狭義に小さい | 等しい | 14 | 狭義に小さい | 大きい | 44 | 等しい |
| `rot-irr:d=7:c=2:n=56` | 0 | 満たす | 112 | 112 | 58 | 狭義に小さい | 大きい | 8 | 狭義に小さい | 大きい | 112 | 等しい |
| `rot-irr:d=7:c=2:n=144` | 0 | 満たす | 288 | 288 | 288 | 狭義に小さい | 等しい | 22 | 狭義に小さい | 大きい | 288 | 等しい |
| `rot-irr:d=14:c=2:n=4` | 2 | 満たさない | 8 | 8 | 4 | 狭義に小さい | 大きい | 2 | **等しい** | 大きい | 8 | 等しい |
| `rot-irr:d=14:c=2:n=8` | 0 | 満たす | 16 | 16 | 6 | 狭義に小さい | 大きい | 4 | 狭義に小さい | 大きい | 16 | 等しい |
| `rot-irr:d=14:c=2:n=22` | 8 | 満たさない | 44 | 38 | 16 | 狭義に小さい | 大きい | 2 | **等しい** | 大きい | 38 | 大きい |
| `rot-irr:d=14:c=2:n=56` | 0 | 満たす | 112 | 112 | 70 | 狭義に小さい | 大きい | 4 | 狭義に小さい | 大きい | 112 | 等しい |
| `rot-irr:d=14:c=2:n=144` | 0 | 満たす | 288 | 288 | 288 | 狭義に小さい | 等しい | 10 | 狭義に小さい | 大きい | 288 | 等しい |
| `rot-rat:p=1:q=8:n=16` | 8 | 満たさない | 8 | 2 | 2 | **等しい** | 大きい | 2 | **等しい** | 大きい | 2 | 大きい |
| `rot-rat:p=1:q=6:n=4` | 0 | 満たす | 6 | 6 | 4 | 狭義に小さい | 大きい | 4 | 狭義に小さい | 大きい | 6 | 等しい |
| `rot-rat:p=13:q=62:n=14` | 0 | 満たす | 28 | 28 | 28 | 狭義に小さい | 等しい | 6 | 狭義に小さい | 大きい | 28 | 等しい |
| `rot-rat:p=13:q=62:n=62` | 0 | 満たす | 62 | 62 | 62 | 狭義に小さい | 等しい | 8 | 狭義に小さい | 大きい | 62 | 等しい |
| `rot-rat:p=13:q=62:n=64` | 0 | 満たす | 62 | 62 | 62 | 狭義に小さい | 等しい | 16 | 狭義に小さい | 大きい | 62 | 等しい |
| `rot-rat:p=13:q=62:n=124` | 62 | 満たさない | 62 | 2 | 2 | **等しい** | 大きい | 2 | **等しい** | 大きい | 2 | 大きい |
| `rot-rat:p=13:q=62:n=126` | 0 | 満たす | 62 | 62 | 38 | 狭義に小さい | 等しい | 2 | **等しい** | 大きい | 62 | 等しい |
| `rot-rat:p=1:q=4:n=8` | 4 | 満たさない | 4 | 2 | 2 | **等しい** | 大きい | 2 | **等しい** | 大きい | 2 | 大きい |
| `rot-rat:p=19:q=70:n=16` | 0 | 満たす | 32 | 32 | 18 | 狭義に小さい | 大きい | 4 | 狭義に小さい | 大きい | 32 | 等しい |
| `rot-rat:p=19:q=70:n=70` | 0 | 満たす | 70 | 70 | 70 | 狭義に小さい | 等しい | 8 | 狭義に小さい | 大きい | 70 | 等しい |
| `rot-rat:p=19:q=70:n=72` | 0 | 満たす | 70 | 70 | 70 | 狭義に小さい | 等しい | 28 | 狭義に小さい | 大きい | 70 | 等しい |
| `rot-rat:p=19:q=70:n=140` | 70 | 満たさない | 70 | 2 | 2 | **等しい** | 大きい | 2 | **等しい** | 大きい | 2 | 大きい |
| `rot-rat:p=19:q=70:n=142` | 0 | 満たす | 70 | 70 | 34 | 狭義に小さい | 大きい | 2 | **等しい** | 大きい | 70 | 等しい |
| `rot-rat:p=3:q=10:n=10` | 0 | 満たす | 10 | 10 | 10 | 狭義に小さい | 等しい | 4 | 狭義に小さい | 大きい | 10 | 等しい |
| `rot-rat:p=311:q=1009:n=6` | 6 | 満たさない | 12 | 8 | 2 | **等しい** | 大きい | 2 | **等しい** | 大きい | 8 | 大きい |
| `rot-rat:p=20:q=63:n=62` | 0 | 満たす | 124 | 124 | 124 | 狭義に小さい | 等しい | 20 | 狭義に小さい | 大きい | 124 | 等しい |
| `rot-rat:p=20:q=63:n=124` | 0 | 満たす | 126 | 126 | 48 | 狭義に小さい | 大きい | 2 | **等しい** | 大きい | 126 | 等しい |
| `rot-rat:p=20:q=63:n=126` | 126 | 満たさない | 126 | 2 | 2 | **等しい** | 大きい | 2 | **等しい** | 大きい | 2 | 大きい |
| `rot-rat:p=20:q=63:n=128` | 0 | 満たす | 126 | 126 | 48 | 狭義に小さい | 大きい | 2 | **等しい** | 大きい | 126 | 等しい |
| `rot-rat:p=20:q=63:n=252` | 126 | 満たさない | 126 | 2 | 2 | **等しい** | 大きい | 2 | **等しい** | 大きい | 2 | 大きい |
| `rot-rat:p=1:q=3:n=6` | 6 | 満たさない | 6 | 2 | 2 | **等しい** | 大きい | 2 | **等しい** | 大きい | 2 | 大きい |
| `rot-rat:p=25:q=68:n=16` | 8 | 満たさない | 32 | 26 | 10 | 狭義に小さい | 大きい | 2 | **等しい** | 大きい | 26 | 大きい |
| `rot-rat:p=25:q=68:n=68` | 0 | 満たす | 68 | 68 | 68 | 狭義に小さい | 等しい | 12 | 狭義に小さい | 大きい | 68 | 等しい |
| `rot-rat:p=25:q=68:n=70` | 0 | 満たす | 68 | 68 | 68 | 狭義に小さい | 等しい | 14 | 狭義に小さい | 大きい | 68 | 等しい |
| `rot-rat:p=25:q=68:n=136` | 68 | 満たさない | 68 | 2 | 2 | **等しい** | 大きい | 2 | **等しい** | 大きい | 2 | 大きい |
| `rot-rat:p=25:q=68:n=138` | 0 | 満たす | 68 | 68 | 20 | 狭義に小さい | 大きい | 2 | **等しい** | 大きい | 68 | 等しい |
| `rot-rat:p=3:q=8:n=6` | 2 | 満たさない | 8 | 8 | 2 | **等しい** | 大きい | 2 | **等しい** | 大きい | 8 | 等しい |
| `rot-rat:p=144:q=377:n=8` | 0 | 満たす | 16 | 16 | 6 | 狭義に小さい | 大きい | 4 | 狭義に小さい | 大きい | 16 | 等しい |
| `rot-rat:p=144:q=377:n=10` | 8 | 満たさない | 20 | 14 | 4 | 狭義に小さい | 大きい | 2 | **等しい** | 大きい | 14 | 大きい |
| `rot-rat:p=144:q=377:n=16` | 8 | 満たさない | 32 | 26 | 10 | 狭義に小さい | 大きい | 2 | **等しい** | 大きい | 26 | 大きい |
| `rot-rat:p=144:q=377:n=24` | 0 | 満たす | 48 | 48 | 42 | 狭義に小さい | 大きい | 6 | 狭義に小さい | 大きい | 48 | 等しい |
| `rot-rat:p=144:q=377:n=64` | 0 | 満たす | 128 | 128 | 128 | 狭義に小さい | 等しい | 10 | 狭義に小さい | 大きい | 128 | 等しい |
| `rot-rat:p=31:q=76:n=18` | 0 | 満たす | 36 | 36 | 34 | 狭義に小さい | 等しい | 6 | 狭義に小さい | 大きい | 36 | 等しい |
| `rot-rat:p=31:q=76:n=76` | 0 | 満たす | 76 | 76 | 76 | 狭義に小さい | 等しい | 16 | 狭義に小さい | 大きい | 76 | 等しい |
| `rot-rat:p=31:q=76:n=78` | 0 | 満たす | 76 | 76 | 76 | 狭義に小さい | 等しい | 16 | 狭義に小さい | 大きい | 76 | 等しい |
| `rot-rat:p=31:q=76:n=152` | 76 | 満たさない | 76 | 2 | 2 | **等しい** | 大きい | 2 | **等しい** | 大きい | 2 | 大きい |
| `rot-rat:p=31:q=76:n=154` | 0 | 満たす | 76 | 76 | 16 | 狭義に小さい | 大きい | 2 | **等しい** | 大きい | 76 | 等しい |
| `rot-rat:p=29:q=71:n=70` | 0 | 満たす | 140 | 140 | 140 | 狭義に小さい | 等しい | 14 | 狭義に小さい | 大きい | 140 | 等しい |
| `rot-rat:p=29:q=71:n=140` | 0 | 満たす | 142 | 142 | 28 | 狭義に小さい | 大きい | 2 | **等しい** | 大きい | 142 | 等しい |
| `rot-rat:p=29:q=71:n=142` | 142 | 満たさない | 142 | 2 | 2 | **等しい** | 大きい | 2 | **等しい** | 大きい | 2 | 大きい |
| `rot-rat:p=29:q=71:n=144` | 0 | 満たす | 142 | 142 | 28 | 狭義に小さい | 大きい | 2 | **等しい** | 大きい | 142 | 等しい |
| `rot-rat:p=29:q=71:n=284` | 142 | 満たさない | 142 | 2 | 2 | **等しい** | 大きい | 2 | **等しい** | 大きい | 2 | 大きい |
| `rot-cyc:k=96` | 0 | 満たす | 384 | 384 | 384 | 狭義に小さい | 等しい | 384 | 狭義に小さい | 等しい | 384 | 等しい |
| `rot-cyc:k=48` | 0 | 満たす | 192 | 192 | 192 | 狭義に小さい | 等しい | 192 | 狭義に小さい | 等しい | 192 | 等しい |
| `rot-cyc:k=24` | 0 | 満たす | 96 | 96 | 96 | 狭義に小さい | 等しい | 96 | 狭義に小さい | 等しい | 96 | 等しい |
| `rot-cyc:k=16` | 0 | 満たす | 64 | 64 | 64 | 狭義に小さい | 等しい | 64 | 狭義に小さい | 等しい | 64 | 等しい |
| `rot-cyc:k=6` | 0 | 満たす | 24 | 24 | 24 | 狭義に小さい | 等しい | 24 | 狭義に小さい | 等しい | 24 | 等しい |
| `rot-cyc:k=5` | 0 | 満たす | 20 | 20 | 20 | 狭義に小さい | 等しい | 20 | 狭義に小さい | 等しい | 20 | 等しい |
| `rot-cyc:k=4` | 0 | 満たす | 16 | 16 | 16 | 狭義に小さい | 等しい | 16 | 狭義に小さい | 等しい | 16 | 等しい |
| `rot-cyc:k=3` | 0 | 満たす | 12 | 12 | 12 | 狭義に小さい | 等しい | 12 | 狭義に小さい | 等しい | 12 | 等しい |
| `rot-cyc:k=2` | 0 | 満たす | 8 | 8 | 8 | 狭義に小さい | 等しい | 8 | 狭義に小さい | 等しい | 8 | 等しい |
| `rot-cyc:k=1` | 0 | 満たす | 4 | 4 | 4 | 狭義に小さい | 等しい | 4 | 狭義に小さい | 等しい | 4 | 等しい |

- 特徴が定数でない77件のうち、$(B,Z_n)$ が現在の面だけの基準と同じriskになるのは5件（`rot-alg:d=2:a=-1:b=1:n=58`、`rot-alg:d=5:a=3/2:b=-1/2:n=2`、`rot-irr:d=6:c=5:n=22`、`rot-rat:p=311:q=1009:n=6`、`rot-rat:p=3:q=8:n=6`）、$(B,s^*)$ が同じになるのは22件である。公平な切れ目の位置だけでは、現在の面に何も足さない条件がある。
- 周期ネックレスの10件では、$(B,Z_n)$ も $(B,s^*)$ も、列の全体と同じrisk（0）である（F9）。
- $(B,\Sigma_n)$ の区分の数は、88件の全部で、$(B,D_n)$ の区分の数と同じだった。命題ではない（証明が無い）。

### 5.7 log risk（bits、表示用）

浮動小数点で計算した値で、証拠にも照合にも使わない。狭義の改善の判定は、Brier riskの厳密な比較による（P0）。

| 条件 | $\mu_h$ | `face` | `run` | `BV` | `C` | `BC` | `BVC` | `BZ` | `BS` | `BG` | `full_history` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `rot-irr:d=2:c=4:n=18` | 10 | 0.7359159380 | 0.1369576919 | 0.2740615995 | 0.2903856527 | 0.2409807481 | 0.1127161230 | 0.4044001297 | 0.7359159380 | 0.2409807481 | 0.1127161230 |
| `rot-irr:d=2:c=4:n=30` | 0 | 0.7359159380 | 0.1369576919 | 0.6962098129 | 0.0234982250 | 0.0234982250 | 0.0234982250 | 0.0234982250 | 0.1240032884 | 0.0234982250 | 0.0234982250 |
| `rot-irr:d=2:c=3:n=4` | 2 | 0.8501411284 | 0.2642970171 | 0.2642970171 | 0.4358698924 | 0.2642970171 | 0.2642970171 | 0.6942414063 | 0.6942414063 | 0.2642970171 | 0.2642970171 |
| `rot-irr:d=2:c=3:n=8` | 0 | 0.8501411284 | 0.2642970171 | 0.7181555827 | 0.1655913402 | 0.1655913402 | 0.1655913402 | 0.1655913402 | 0.1655913402 | 0.1655913402 | 0.1655913402 |
| `rot-irr:d=2:c=3:n=22` | 0 | 0.8501411284 | 0.2642970171 | 0.8379983216 | 0.0662902289 | 0.0662902289 | 0.0662902289 | 0.0662902289 | 0.3774429019 | 0.0662902289 | 0.0662902289 |
| `rot-irr:d=2:c=3:n=56` | 0 | 0.8501411284 | 0.2642970171 | 0.4265068190 | 0.0250258182 | 0.0250258182 | 0.0250258182 | 0.0869448198 | 0.8386046538 | 0.0250258182 | 0.0250258182 |
| `rot-irr:d=2:c=3:n=144` | 0 | 0.8501411284 | 0.2642970171 | 0.7306900713 | 0.0077801778 | 0.0077801778 | 0.0077801778 | 0.0077801778 | 0.5154440326 | 0.0077801778 | 0.0077801778 |
| `rot-alg:d=2:a=-1:b=1:n=34` | 12 | 0.6612902347 | 0.6096527246 | 0.2844678170 | 0.2301050045 | 0.1682907365 | 0.1490086882 | 0.4864754450 | 0.6612902347 | 0.1682907365 | 0.0534814954 |
| `rot-alg:d=2:a=-1:b=1:n=40` | 0 | 0.6612902347 | 0.6096527246 | 0.2416551327 | 0.0194665670 | 0.0194665670 | 0.0194665670 | 0.1149937598 | 0.6167680129 | 0.0194665670 | 0.0194665670 |
| `rot-alg:d=2:a=-1:b=1:n=58` | 58 | 0.6612902347 | 0.6096527246 | 0.6433775588 | 0.2927880885 | 0.1922608450 | 0.1842122026 | 0.6612902347 | 0.6612902347 | 0.1922608450 | 0.0194665670 |
| `rot-irr:d=5:c=2:n=4` | 2 | 0.7884400892 | 0.2052853347 | 0.2052853347 | 0.2917960675 | 0.2052853347 | 0.2052853347 | 0.6814544735 | 0.6814544735 | 0.2052853347 | 0.2052853347 |
| `rot-irr:d=5:c=2:n=8` | 0 | 0.7884400892 | 0.1861254572 | 0.6073755357 | 0.1861254572 | 0.1861254572 | 0.1861254572 | 0.1861254572 | 0.4660800692 | 0.1861254572 | 0.1861254572 |
| `rot-irr:d=5:c=2:n=22` | 0 | 0.7884400892 | 0.1861254572 | 0.3509767556 | 0.0439382603 | 0.0439382603 | 0.0439382603 | 0.0702494952 | 0.7049291878 | 0.0439382603 | 0.0439382603 |
| `rot-irr:d=5:c=2:n=56` | 0 | 0.7884400892 | 0.1861254572 | 0.5246639622 | 0.0291799062 | 0.0291799062 | 0.0291799062 | 0.0554911412 | 0.6936288727 | 0.0291799062 | 0.0291799062 |
| `rot-irr:d=5:c=2:n=144` | 0 | 0.7884400892 | 0.1861254572 | 0.7872320194 | 0.0103724162 | 0.0103724162 | 0.0103724162 | 0.0103724162 | 0.6879721543 | 0.0103724162 | 0.0103724162 |
| `rot-alg:d=5:a=3/2:b=-1/2:n=2` | 2 | 0.7884400892 | 0.6814544735 | 0.6814544735 | 0.9175224510 | 0.6814544735 | 0.6814544735 | 0.7884400892 | 0.7884400892 | 0.6814544735 | 0.6814544735 |
| `rot-alg:d=5:a=3/2:b=-1/2:n=8` | 0 | 0.7884400892 | 0.6814544735 | 0.6073755357 | 0.1861254572 | 0.1861254572 | 0.1861254572 | 0.5918557139 | 0.6074138332 | 0.1861254572 | 0.1861254572 |
| `rot-alg:d=5:a=3/2:b=-1/2:n=10` | 8 | 0.7884400892 | 0.6814544735 | 0.6663801147 | 0.3837819393 | 0.3417135007 | 0.2723257593 | 0.7361962780 | 0.7884400892 | 0.3417135007 | 0.1608695793 |
| `rot-alg:d=5:a=3/2:b=-1/2:n=16` | 8 | 0.7884400892 | 0.6814544735 | 0.4261290747 | 0.3312629200 | 0.2443169534 | 0.2443169534 | 0.6073755357 | 0.7884400892 | 0.2443169534 | 0.1236080662 |
| `rot-alg:d=5:a=3/2:b=-1/2:n=24` | 0 | 0.7884400892 | 0.6814544735 | 0.4824945615 | 0.0439382603 | 0.0439382603 | 0.0439382603 | 0.2247821816 | 0.7658145332 | 0.0439382603 | 0.0439382603 |
| `rot-alg:d=5:a=3/2:b=-1/2:n=64` | 0 | 0.7884400892 | 0.6814544735 | 0.5034032084 | 0.0291799062 | 0.0291799062 | 0.0291799062 | 0.0291799062 | 0.7448647357 | 0.0291799062 | 0.0291799062 |
| `rot-irr:d=6:c=5:n=4` | 2 | 0.6796303411 | 0.4444997650 | 0.4444997650 | 0.4606123087 | 0.4444997650 | 0.4444997650 | 0.6223052792 | 0.6223052792 | 0.4444997650 | 0.4444997650 |
| `rot-irr:d=6:c=5:n=8` | 0 | 0.6796303411 | 0.1778054614 | 0.1778054614 | 0.1778054614 | 0.1778054614 | 0.1778054614 | 0.1778054614 | 0.2646599281 | 0.1778054614 | 0.1778054614 |
| `rot-irr:d=6:c=5:n=22` | 22 | 0.6796303411 | 0.1778054614 | 0.6415143975 | 0.7553035507 | 0.5122420966 | 0.5071127821 | 0.6796303411 | 0.6796303411 | 0.5122420966 | 0.0676430586 |
| `rot-irr:d=6:c=5:n=56` | 0 | 0.6796303411 | 0.1778054614 | 0.6516246535 | 0.0221358366 | 0.0221358366 | 0.0221358366 | 0.0221358366 | 0.3372164031 | 0.0221358366 | 0.0221358366 |
| `rot-irr:d=6:c=5:n=144` | 0 | 0.6796303411 | 0.1778054614 | 0.5775225880 | 0.0069357257 | 0.0069357257 | 0.0069357257 | 0.0069357257 | 0.4921188319 | 0.0069357257 | 0.0069357257 |
| `rot-irr:d=7:c=2:n=4` | 0 | 0.9378053642 | 0.6413463942 | 0.2547923094 | 0.2386734957 | 0.2386734957 | 0.2386734957 | 0.8216787400 | 0.8965693317 | 0.2386734957 | 0.2386734957 |
| `rot-irr:d=7:c=2:n=8` | 0 | 0.9378053642 | 0.6413463942 | 0.4129189564 | 0.1938839978 | 0.1938839978 | 0.1938839978 | 0.5830052443 | 0.8382281817 | 0.1938839978 | 0.1938839978 |
| `rot-irr:d=7:c=2:n=22` | 0 | 0.9378053642 | 0.6413463942 | 0.6890529213 | 0.0588435980 | 0.0588435980 | 0.0588435980 | 0.0588435980 | 0.4169797619 | 0.0588435980 | 0.0588435980 |
| `rot-irr:d=7:c=2:n=56` | 0 | 0.9378053642 | 0.6413463942 | 0.8246242881 | 0.0149758231 | 0.0149758231 | 0.0149758231 | 0.2029536188 | 0.8873359093 | 0.0149758231 | 0.0149758231 |
| `rot-irr:d=7:c=2:n=144` | 0 | 0.9378053642 | 0.6413463942 | 0.5719070227 | 0.0121654583 | 0.0121654583 | 0.0121654583 | 0.0121654583 | 0.4490810803 | 0.0121654583 | 0.0121654583 |
| `rot-irr:d=14:c=2:n=4` | 2 | 0.8242350402 | 0.6916467538 | 0.1434217700 | 0.3683939303 | 0.1434217700 | 0.1434217700 | 0.6916467538 | 0.8242350402 | 0.1434217700 | 0.1434217700 |
| `rot-irr:d=14:c=2:n=8` | 0 | 0.8242350402 | 0.6916467538 | 0.7826444639 | 0.1362541700 | 0.1362541700 | 0.1362541700 | 0.6944893645 | 0.7083938335 | 0.1362541700 | 0.1362541700 |
| `rot-irr:d=14:c=2:n=22` | 8 | 0.8242350402 | 0.6916467538 | 0.3062906056 | 0.2380536295 | 0.2128626917 | 0.1965036616 | 0.6854701103 | 0.8242350402 | 0.2128626917 | 0.1045718179 |
| `rot-irr:d=14:c=2:n=56` | 0 | 0.8242350402 | 0.6916467538 | 0.7562519425 | 0.0275050966 | 0.0275050966 | 0.0275050966 | 0.2435165988 | 0.8092729395 | 0.0275050966 | 0.0275050966 |
| `rot-irr:d=14:c=2:n=144` | 0 | 0.8242350402 | 0.6916467538 | 0.4991325430 | 0.0047860494 | 0.0047860494 | 0.0047860494 | 0.0047860494 | 0.7406379579 | 0.0047860494 | 0.0047860494 |
| `rot-rat:p=1:q=8:n=16` | 8 | 0.8112781245 | 0.0000000000 | 0.8112781245 | 1.0000000000 | 0.8112781245 | 0.8112781245 | 0.8112781245 | 0.8112781245 | 0.8112781245 | 0.0000000000 |
| `rot-rat:p=1:q=6:n=4` | 0 | 0.9182958341 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.6666666667 | 0.6666666667 | 0.0000000000 | 0.0000000000 |
| `rot-rat:p=13:q=62:n=14` | 0 | 0.9811522342 | 0.4030992213 | 0.9227775128 | 0.0888673388 | 0.0888673388 | 0.0888673388 | 0.0888673388 | 0.6202993855 | 0.0888673388 | 0.0888673388 |
| `rot-rat:p=13:q=62:n=62` | 0 | 0.9811522342 | 0.4030992213 | 0.9801112726 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.7189754312 | 0.0000000000 | 0.0000000000 |
| `rot-rat:p=13:q=62:n=64` | 0 | 0.9811522342 | 0.4030992213 | 0.4884678408 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.6399796476 | 0.0000000000 | 0.0000000000 |
| `rot-rat:p=13:q=62:n=124` | 62 | 0.9811522342 | 0.4030992213 | 0.9801112726 | 1.0000000000 | 0.9811522342 | 0.9801112726 | 0.9811522342 | 0.9811522342 | 0.9811522342 | 0.0000000000 |
| `rot-rat:p=13:q=62:n=126` | 0 | 0.9811522342 | 0.4030992213 | 0.4884678408 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.9811522342 | 0.0000000000 | 0.0000000000 |
| `rot-rat:p=1:q=4:n=8` | 4 | 1.0000000000 | 0.0000000000 | 1.0000000000 | 1.0000000000 | 1.0000000000 | 1.0000000000 | 1.0000000000 | 1.0000000000 | 1.0000000000 | 0.0000000000 |
| `rot-rat:p=19:q=70:n=16` | 0 | 0.9946937954 | 0.3415924358 | 0.5055236696 | 0.0787110715 | 0.0787110715 | 0.0787110715 | 0.5884073308 | 0.9617072832 | 0.0787110715 | 0.0787110715 |
| `rot-rat:p=19:q=70:n=70` | 0 | 0.9946937954 | 0.3415924358 | 0.9941974962 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.8075617859 | 0.0000000000 | 0.0000000000 |
| `rot-rat:p=19:q=70:n=72` | 0 | 0.9946937954 | 0.3415924358 | 0.3356744561 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.4096174777 | 0.0000000000 | 0.0000000000 |
| `rot-rat:p=19:q=70:n=140` | 70 | 0.9946937954 | 0.3415924358 | 0.9941974962 | 1.0000000000 | 0.9946937954 | 0.9941974962 | 0.9946937954 | 0.9946937954 | 0.9946937954 | 0.0000000000 |
| `rot-rat:p=19:q=70:n=142` | 0 | 0.9946937954 | 0.3415924358 | 0.3356744561 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.3415924358 | 0.9946937954 | 0.0000000000 | 0.0000000000 |
| `rot-rat:p=3:q=10:n=10` | 0 | 0.9709505945 | 0.5509775004 | 0.9509775004 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.8000000000 | 0.0000000000 | 0.0000000000 |
| `rot-rat:p=311:q=1009:n=6` | 6 | 0.9605094139 | 0.5896258681 | 0.8942499033 | 0.5480673935 | 0.5391276149 | 0.4792420735 | 0.9605094139 | 0.9605094139 | 0.5391276149 | 0.2182043881 |
| `rot-rat:p=20:q=63:n=62` | 0 | 0.9468188317 | 0.6245766747 | 0.4718128768 | 0.0317460317 | 0.0317460317 | 0.0317460317 | 0.0317460317 | 0.6413274285 | 0.0317460317 | 0.0317460317 |
| `rot-rat:p=20:q=63:n=124` | 0 | 0.9468188317 | 0.6245766747 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.6245766747 | 0.9468188317 | 0.0000000000 | 0.0000000000 |
| `rot-rat:p=20:q=63:n=126` | 126 | 0.9468188317 | 0.6245766747 | 0.9465026034 | 1.0000000000 | 0.9468188317 | 0.9465026034 | 0.9468188317 | 0.9468188317 | 0.9468188317 | 0.0000000000 |
| `rot-rat:p=20:q=63:n=128` | 0 | 0.9468188317 | 0.6245766747 | 0.6234047773 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.6245766747 | 0.9468188317 | 0.0000000000 | 0.0000000000 |
| `rot-rat:p=20:q=63:n=252` | 126 | 0.9468188317 | 0.6245766747 | 0.9465026034 | 1.0000000000 | 0.9468188317 | 0.9465026034 | 0.9468188317 | 0.9468188317 | 0.9468188317 | 0.0000000000 |
| `rot-rat:p=1:q=3:n=6` | 6 | 0.9182958341 | 0.6666666667 | 0.6666666667 | 1.0000000000 | 0.9182958341 | 0.6666666667 | 0.9182958341 | 0.9182958341 | 0.9182958341 | 0.0000000000 |
| `rot-rat:p=25:q=68:n=16` | 8 | 0.8337649072 | 0.6931494039 | 0.6865674475 | 0.2941176471 | 0.2592032057 | 0.2592032057 | 0.6426272195 | 0.8337649072 | 0.2592032057 | 0.0810261030 |
| `rot-rat:p=25:q=68:n=68` | 0 | 0.8337649072 | 0.6931494039 | 0.8337649072 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.6043542468 | 0.0000000000 | 0.0000000000 |
| `rot-rat:p=25:q=68:n=70` | 0 | 0.8337649072 | 0.6931494039 | 0.6931494039 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.6147278606 | 0.0000000000 | 0.0000000000 |
| `rot-rat:p=25:q=68:n=136` | 68 | 0.8337649072 | 0.6931494039 | 0.8337649072 | 1.0000000000 | 0.8337649072 | 0.8337649072 | 0.8337649072 | 0.8337649072 | 0.8337649072 | 0.0000000000 |
| `rot-rat:p=25:q=68:n=138` | 0 | 0.8337649072 | 0.6931494039 | 0.6931494039 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.6931494039 | 0.8337649072 | 0.0000000000 | 0.0000000000 |
| `rot-rat:p=3:q=8:n=6` | 2 | 0.8112781245 | 0.6887218755 | 0.0000000000 | 0.2500000000 | 0.0000000000 | 0.0000000000 | 0.8112781245 | 0.8112781245 | 0.0000000000 | 0.0000000000 |
| `rot-rat:p=144:q=377:n=8` | 0 | 0.7884507510 | 0.6814584233 | 0.6074682152 | 0.1860852421 | 0.1860852421 | 0.1860852421 | 0.5918171657 | 0.6073768505 | 0.1860852421 | 0.1860852421 |
| `rot-rat:p=144:q=377:n=10` | 8 | 0.7884507510 | 0.6814584233 | 0.6663940170 | 0.3836687833 | 0.3416193468 | 0.2722629477 | 0.7361796427 | 0.7884507510 | 0.3416193468 | 0.1608571122 |
| `rot-rat:p=144:q=377:n=16` | 8 | 0.7884507510 | 0.6814584233 | 0.4263041966 | 0.3315649867 | 0.2445763860 | 0.2445763860 | 0.6074682152 | 0.7884507510 | 0.2445763860 | 0.1236487466 |
| `rot-rat:p=144:q=377:n=24` | 0 | 0.7884507510 | 0.6814584233 | 0.4822825698 | 0.0441088207 | 0.0441088207 | 0.0441088207 | 0.2248710553 | 0.7658306729 | 0.0441088207 | 0.0441088207 |
| `rot-rat:p=144:q=377:n=64` | 0 | 0.7884507510 | 0.6814584233 | 0.5030604518 | 0.0290035340 | 0.0290035340 | 0.0290035340 | 0.0290035340 | 0.7444956258 | 0.0290035340 | 0.0290035340 |
| `rot-rat:p=31:q=76:n=18` | 0 | 0.6892019851 | 0.6286710829 | 0.2303917764 | 0.0724970395 | 0.0724970395 | 0.0724970395 | 0.0724970395 | 0.5866293738 | 0.0724970395 | 0.0724970395 |
| `rot-rat:p=31:q=76:n=76` | 0 | 0.6892019851 | 0.6286710829 | 0.6892019851 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.4785135899 | 0.0000000000 | 0.0000000000 |
| `rot-rat:p=31:q=76:n=78` | 0 | 0.6892019851 | 0.6286710829 | 0.6286710829 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.4662851786 | 0.0000000000 | 0.0000000000 |
| `rot-rat:p=31:q=76:n=152` | 76 | 0.6892019851 | 0.6286710829 | 0.6892019851 | 1.0000000000 | 0.6892019851 | 0.6892019851 | 0.6892019851 | 0.6892019851 | 0.6892019851 | 0.0000000000 |
| `rot-rat:p=31:q=76:n=154` | 0 | 0.6892019851 | 0.6286710829 | 0.6286710829 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.6286710829 | 0.6892019851 | 0.0000000000 | 0.0000000000 |
| `rot-rat:p=29:q=71:n=70` | 0 | 0.6868088934 | 0.6270956626 | 0.3175207437 | 0.0281690141 | 0.0281690141 | 0.0281690141 | 0.0281690141 | 0.6137875545 | 0.0281690141 | 0.0281690141 |
| `rot-rat:p=29:q=71:n=140` | 0 | 0.6868088934 | 0.6270956626 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.6270956626 | 0.6868088934 | 0.0000000000 | 0.0000000000 |
| `rot-rat:p=29:q=71:n=142` | 142 | 0.6868088934 | 0.6270956626 | 0.6861696967 | 1.0000000000 | 0.6868088934 | 0.6861696967 | 0.6868088934 | 0.6868088934 | 0.6868088934 | 0.0000000000 |
| `rot-rat:p=29:q=71:n=144` | 0 | 0.6868088934 | 0.6270956626 | 0.6260875727 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.6270956626 | 0.6868088934 | 0.0000000000 | 0.0000000000 |
| `rot-rat:p=29:q=71:n=284` | 142 | 0.6868088934 | 0.6270956626 | 0.6861696967 | 1.0000000000 | 0.6868088934 | 0.6861696967 | 0.6868088934 | 0.6868088934 | 0.6868088934 | 0.0000000000 |
| `rot-cyc:k=96` | 0 | 0.0469994478 | 0.0000000000 | 0.0469994478 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 |
| `rot-cyc:k=48` | 0 | 0.0835428883 | 0.0000000000 | 0.0835428883 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 |
| `rot-cyc:k=24` | 0 | 0.1460942501 | 0.0000000000 | 0.1460942501 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 |
| `rot-cyc:k=16` | 0 | 0.2006223243 | 0.0000000000 | 0.2006223243 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 |
| `rot-cyc:k=6` | 0 | 0.4138168503 | 0.0000000000 | 0.4138168503 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 |
| `rot-cyc:k=5` | 0 | 0.4689955936 | 0.0000000000 | 0.4689955936 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 |
| `rot-cyc:k=4` | 0 | 0.5435644432 | 0.0000000000 | 0.5435644432 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 |
| `rot-cyc:k=3` | 0 | 0.6500224216 | 0.0000000000 | 0.6500224216 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 |
| `rot-cyc:k=2` | 0 | 0.8112781245 | 0.0000000000 | 0.8112781245 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 |
| `rot-cyc:k=1` | 0 | 1.0000000000 | 0.0000000000 | 1.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 |

## 6. 負の対照

独立な公平コインでは、$x_n$ は $x_0..x_{n-1}$ と独立である。観測した列のどの関数 $G$ についても $P(x_n=1\mid G)=\frac12$、$R(G)=\frac14$、log riskは1 bitで、どの特徴を足しても改善は0である（F10）。

解析に加えて、全列挙で確かめる。長さ $n$ の全ての列 $2^n$ 個と、次の一回2通り、合わせて $2^{n+1}$ 個の同じ重みの原子を数え、区分ごとに、次が表の原子がちょうど半分であることを、整数で確かめる。

- 特徴は全関数である。$D_n$、$Z_n$、$s^*$、$\Sigma_n$、$V_n$ は、どの二値列にも値を与える。$\mathrm{invalid}$ という値は置かず、列を一つも捨てない。特徴は回転数に依らないので、負の対照の条件は $n$ だけで決まる。
- 特徴の関数は、列 $x_0..x_{n-1}$ だけを引数にとる。$x_n$ を渡す引数を持たない。test では、特徴に $x_n$ を混ぜた版を作ると `every_bucket_exactly_half` が `false` になることも確かめる。
- 同じ全列挙で、F1 の2（$Z_n$ が空でないこと。$T$ が偶数なら $d(s)=0$ となる $s$ があること）を、全ての二値列について確かめる（`necklace_bisection_exists`）。

登録した3件の結果（実装A）。対象の予測は、`face`、`count`、`count_face`、`run`、`markov_k`、`BV`、`C`、`BC`、`BVC`、`BZ`、`BS`、`BG`、`full_history` である。

| 条件 | 区分 | 原子の数 | 区分の数 | 全ての予測のBrier risk |
| --- | --- | ---: | --- | --- |
| `iid-fc:n=8` | 探索 | 512 | `face` 2、`count` 9、`count_face` 16、`run` 16、`BV` 40、`C` 81、`BC` 108、`BVC` 240、`BZ` 30、`BS` 8、`BG` 70、`full_history` 256 | $\frac14$ |
| `iid-fc:n=12` | 探索 | 8192 | `face` 2、`count` 13、`count_face` 24、`run` 24、`BV` 84、`C` 729、`BC` 972、`BVC` 3240、`BZ` 126、`BS` 12、`BG` 374、`full_history` 4096 | $\frac14$ |
| `iid-fc:n=16` | validation | 131072 | `face` 2、`count` 17、`count_face` 32、`run` 32、`BV` 144、`C` 6561、`BC` 8748、`BVC` 40824、`BZ` 510、`BS` 16、`BG` 2014、`full_history` 65536 | $\frac14$ |

3件とも、`all_prefixes_kept`、`every_bucket_exactly_half`、`every_risk_is_quarter`、`iid_class_counts_match`、`necklace_bisection_exists` は `true` である。`C` の区分は $3^h$、`BC` は $4\cdot3^{h-1}$ である（F10）。族の外では、偏りの符号の並びは $D_n$ を決めない（`BG` の区分が `BC` より少ない）。

## 7. 反証の探索が示した境界と、停止理由との整合

[反証の探索](../tasks/nuts-refutation-search-20261125/refutation-search.md)の4節が示した境界と、この定理の関係は、次のとおりである。

| 境界 | この定理での扱い |
| --- | --- |
| B1 交換可能な族では、個数で尽きる | この族は交換可能でない。個数の基準は、値を並べて報告する（5.3節） |
| B2 既知の一次のMarkov連鎖では、現在の面で尽きる | この族はMarkov連鎖でない。現在の面の後で $D_n$ が狭義に情報を足す条件を、命題にした（F7 の1） |
| B3 独立なコインでは、何も足さない | F10。全ての区分で $\frac12$ になることを、全列挙で確かめる（6節） |
| B4 どの特徴も、列の全体を使う予測を超えない | F7 の4を命題と check にした。すき間の条件のもとでは、$D_n$ は列の別の書き方である |
| B5 公平な分割が一つあることは、未来の候補を除かない | 存在（F1 の2）は、法則に依らない命題として分けて置き、予測の根拠にしない。使うのは、観測した列の偏りの値の全体である。公平な切れ目の位置だけでは足りない条件があることを、値で報告する（F8、5.6節） |
| B6 過去の結果を見る選び方の全部で頻度が変わらない定常な族は、独立なコインの混合に限る | B6 と矛盾しない。この定理は、選択収束について新しい命題を足さず、前の定理の R1、R1b（時刻だけで決まる等差数列の規則）を引くだけである（4節の項目1）。過去の結果を見る選び方の全部（一般のKollektiv）については、何も主張しない。回転コイン族は定常で（$\Phi$ が一様なら $\Phi+\alpha$ も一様）、B6 の範囲に入る。B6 が言うのは、過去の結果を見る選び方の全部で頻度が変わらない定常な族では、どの特徴も、個数の後には、未来だけで決まる対象の予測を変えない、ということである。この族では、個数が同じ列（たとえば `01` と `10`）も違う未来の分布を持つ（F0 の1と5）。この定理の命題は、その帰結と逆の側にあり、B6 の仮定の側（過去の結果を見る選び方の全部での頻度の不変）は述べていない |

8月31日の最終停止判定（`tasks/goal-stop-after-design-gate-20260831.md`）は維持する。六つの停止理由は、この定理の制約として使う。

| 停止理由 | この定理での扱い |
| --- | --- |
| 1・2 既存の理論にある | 命題ごとに土台の記述を挙げた（2節、3節）。列と区画の対応は回転で作る語の理論、$2n$ 個の状態はRoteの定理、状態の最小性は causal state の理論、偏りの関数は Alon–West の証明の関数である。この定理は既存の理論の系であり、新規性を主張しない |
| 3 入れた条件の結果である | 生成の法則に仮定したことを、3.1節に明記した。$D_n$ が列を決めることは、回転という法則の帰結である。作り方しだいの分解になる両必須の形は入れない |
| 4 通常の特徴に勝てなかった | 個数、現在の面、連の長さ、直近 $k$ 個、$(B,V)$ と並べて報告した（5節）。$D_n$ そのものが、$h$ 枚離れた二枚の比較を並べた通常の特徴と同じ情報である。列の全体と一対一の別の書き方とは同点で、すき間の条件を満たさない $n$ では劣る |
| 5 公平な分割の存在は候補を除かない | 今回の特徴は、Necklace Splitting の証明が0を探す関数であるが、予測の力は存在の定理からは出ない。出どころは回転という法則である（F3） |
| 6 完全な予測状態を超えない | F7 の4で、列の全体を使う予測との差が0以上であることを命題にし、check にした |

## 8. 機械検証

### 8.1 条件の区別

| 区分 | 条件 | 件数 |
| --- | --- | ---: |
| 探索 | 特徴と基準の定義を固定するまでに使った条件のうち、登録したもの（回転29、負の対照2） | 31 |
| validation | Design Contract の9.2節で、計算する前に固定した条件（回転59、負の対照1） | 60 |
| 未調整holdout | 封印の後に、封印から決まる種で選ぶ条件 | 22 |

- 登録した91件（探索とvalidation）は [`registered-request.json`](../tasks/fair-cut-nuts-theorem-20261125/checks/registered-request.json) にある。artifact は、この入力に対する実装Aの出力である。
- validationの条件は、設計と提案の段階では計算されていない（Design Contract の9.2節と、二つの提案の記載による）。実装Aでは、実装とtestが出来てから、登録した入力の全体を `write-artifact` に通す形で、初めて計算した。登録した91件の全てで、`false` の check は無かった（check の値は、`true` が1662、`"not_applicable"` が377、`false` が0）。条件の入れ替えも、check の変更もしていない。
- **設計と提案の段階で計算された条件.** Design Contract の9.1節と15節、提案Aの12節、提案Bの11節に列挙してある。設計は、既約分数（分母30以下）と名前のある8個の有理数、五つの無理数の、合わせて4992条件で全部の検査を行い、提案Aは同じ4992条件と、反例探しの3960条件、封印の前の照合用の17件、時間を測るための条件を、提案Bは18,080条件（有理数は分母45以下、無理数は $d\in\{2,3,5,6,7\}$ の体の数など）と、照合用の13件を計算している。どれもProjectの外の試作による計算で、証拠には数えない。
- **採用案の開示.** (1) 登録した91件のうち16件は、偏差帯形の定理の登録した条件と、回転数と観測の数が同じである（`rot-alg:d=2:a=-1:b=1:n=34`、`rot-cyc:k=1..6`、validationの無理数の $n=144$ の5件、`rot-cyc:k=16,24,48,96`）。基準のriskと列の数は、偏差帯形の結果のファイルにすでにある。今回の特徴の値は、初めて計算した。(2) 候補のうち、$n=64$ と $n=160$ の無理数の条件は、偏差帯形の提案の段階で、状態を分ける未来の長さだけが計算されている。check `future_partition_separates_states` については、holdoutが未調整とは言い切れない。(3) 偏差帯形の holdout と同じ回転数で、観測の数だけが違う候補が残っている。`face` と `markov_k` の値は回転数だけで決まるので、その部分は前もって分かっている。(4) 提案Aは、偏差帯形の holdout の要約の表を読んでいる。そこにあった三件は、候補から除いてある。(5) validation の60件と候補は、二人の提案者とも、一件も計算していない（二人の報告による）。
- **実装Aの作成とtestで計算した条件.** 登録した91件。採用案の照合点の四件（うち `iid-fc:n=4` は登録の外）。test の中の小さい条件（有理数は、分母13以下の全部から $\frac15$ を除いたものと、$\frac1{60}$、$\frac{144}{377}$、$\frac{311}{1009}$。無理数は $(3-\sqrt5)/2$、$\sqrt2-1$、$(\sqrt2-1)/4$。$n$ は主に26以下で、ほかに $(3-\sqrt5)/2$ の $n=162$、$\sqrt2-1$ の $n=34,36,160$。すき間だけの計算は $h\le64$。負の対照は $n=4,8,10,12$）。計算の時間を見るための代わりの条件（$(3-\sqrt5)/2$ の $n=162,400$、$\sqrt2-1$ の $n=160$、$\frac{144}{377}$ の $n=754,756,1508$、$\frac1{388}$ の $n=388$、$\frac1{820}$ の $n=820$）。
- 加えて、実装の確認のために、候補の外の条件を二度掃引した（開発の途中の確認で、証拠には数えない）。一度目は636件（分母13以下の有理数から $\frac15$ を除いたもので $n\le40$、上の三つの無理数で $n\le64$）。二度目は190件（分母14から40の有理数の一部で、validationと同じ形の $n$。$(3-\sqrt5)/2$、$\sqrt2-1$、$(\sqrt2-1)/4$、$(\sqrt3-1)/5$ で $n=4,8,22,56,144$。周期ネックレスの $k=7,9,11,13,20$）。どちらも `false` の check は無かった。二度目の掃引の $k=7$（$\alpha=\frac1{28}$、$n=28$）は、封印の前の照合の条件の一つと同じ値で、誤って入れたものである。個別の値は表示しておらず、見たのは掃引の全体の集計だけである。test には使っていない。
- 候補は、ラベルを並べて数えただけで、一件も計算していない。`select-holdout` は、でたらめな種二つ（`0` を64個、`f` を64個）と、test の中の種一つで実行したが、選ばれた条件は計算していない。封印の前の照合の条件（20件と2件）は、上の一件を除いて、計算していない。

### 8.2 計算の方法

- 同じ量を二通りに計算し、実装の中で厳密に照合する。方法E（定義からの全列挙）は、$\Phi$ の区切り $\mathrm{frac}(-t\alpha)$、$\mathrm{frac}(\frac12-t\alpha)$（$0\le t\le n$）を厳密に並べて、区画ごとに列 $x_0..x_n$ を作り、列から、定義どおりに特徴を数える。方法F（閉じた式・別の計算）は、$P_h$ のすき間から $\mu_h$ と $\sum_i(g_i-\eta_h)_+$ を求め（$\alpha$ と $h$ だけを使う）、向かい合う差を、回転の点が二つの弧に入るかで決め、区分の数を F4 の3の式、列の全体のriskを F0 の4の式、現在の面のriskを $\beta(1-\beta)$ で求める。出力するriskと表は方法Eの値で、方法Fとの一致は `checks` に入る。
- 数は、整数、分数、$\mathbb Q(\sqrt d)$ の元（整数の三つ組 $(p+q\sqrt d)/c$）だけで持つ。浮動小数点は、証拠になる値にも並べ替えにも使わない。計算で確かめる $\alpha$ は、有理数と二次の無理数に限る。正規のJSONを書く関数は、文字列、真偽、配列、辞書のほかの値を受け取ると止まる。
- 特徴の関数は、観測した列だけを引数にとる。$\alpha$、$x_n$、$\Phi$ を渡す引数を持たない。
- 二つの実装は、計算の進め方を変えてある（採用案の「計算の進め方」）。実装Aは、区切りを昇順に進んで反転させる全列挙、累積和の差で数える窓、開区間に初めて入る時刻から求める未来の長さ、長い未来を一度並べて半分に切る集計、差分で更新する円環の窓を使う。それぞれ、小さい条件で定義どおりの計算と一致することを、test で確かめる。
- check を適用するかどうかは、ラベルではなく値で決める。適用しない check は `"not_applicable"` と出す。check は、回転の一件に23個、負の対照の一件に5個ある。

### 8.3 再計算のコマンド

```bash
python3 -m unittest -v tests/test_fair_cut_nuts_theorem.py
python3 -I experiments/fair_cut_nuts_theorem.py check-artifact \
  --request tasks/fair-cut-nuts-theorem-20261125/checks/registered-request.json \
  --path results/fair_cut_nuts_theorem_exact.json
node --test tests/fair_cut_nuts_theorem_node.test.mjs
node experiments/fair_cut_nuts_theorem.mjs run \
  --request tasks/fair-cut-nuts-theorem-20261125/checks/registered-request.json
```

- 一つ目は実装Aのtest（70件）である。群は、数、正規のJSON、照合点、定義（素朴な再計算）、正常系、導き直した値、境界、不可能な入力、決定性、情報の締切、補題（未来の長さ）、進め方の照合、負の対照、証明済みの値、check が形だけでないこと、check の無い命題、並び、select-holdout、コマンドである。照合点の群は、採用案の四件（`rot-cyc:k=1`、`rot-rat:p=1:q=6:n=4`、`rot-alg:d=5:a=3/2:b=-1/2:n=2`、`iid-fc:n=4`）をバイトで再現し、登録した探索の31件の `results_sha256` を再現する。定義の群は、小さい有理数の条件で、実装の部品を使わない整数だけの再計算と、出力の表の全体を照合する。
- 二つ目は、登録した91件を計算し直して、artifact の `results` と `results_sha256` に一致するかを調べる。
- **二つの実装の一致を確かめる手順.** 四つ目の出力の `results_sha256` を、artifact の `results_sha256` と照合する。実装Aの値は `c54bdb83b02e9d8fdad9d2ecdf31e691da993b019e2306057df82676cae4645b` である。照合はCommanderが行う。一致しない場合は、この文書の冒頭の状態は成り立たない。
- 終了コードは、0（全ての check が `true` か `"not_applicable"`）、1（`false` の check がある）、2（入力が不正）である。
- `./scripts/run-checks.sh`（既存の回帰）は変更しない。新しい検査は、上の別のコマンドで実行する。

### 8.4 未調整holdoutの手続き

結果は、この文書には書かない。手続きは Design Contract の9.3節から9.5節と、採用案の「設計の変更」のとおりである。

1. 実装Aと実装B、二つのtest、artifact、この文書、意味対象表、Task Contract、Design Contract、採用案、登録した条件の、11個のファイルのSHA-256を封印する。
2. 種は、封印したハッシュから決める（パスを昇順に並べ、`fair-cut-nuts-theorem-holdout-v1\n` の後に各行 `<パス> <sha256>\n` を続けた文字列のSHA-256）。種は封印の内容から一意に決まり、後から検算できる。ただし、封印の前にファイルを変えれば種も変わるので、この方式は、選び直しが無かったことの証明にはならない。
3. 十の層の候補（合わせて148,836個）から、`sha256(種 + ":" + ラベル)` が小さい順に、合わせて22件を選ぶ（`select-holdout`）。候補からは、偏差帯形の定理の holdout で計算済みの三件と、validation の `rot-cyc:k=48` と同じ回転数の五件を除いてある。
4. 合格条件は、封印したファイルが変わっていないこと、二つの実装の `select-holdout` の出力が封印のときも開封のときもバイトで一致すること、22件の全てで二つの実装が終了コード0で終わり `false` の check が無く `"not_applicable"` が適用の条件どおりであること、層の作り方から決まる11件の `gap.condition` の真偽が命題のとおりであること、二つの実装の `results_sha256` が一致すること、である。一件でも満たさない場合は、不合格として記録し、条件、合格条件、封印したファイルは変えない。
5. 狭義の改善の向きは、命題が条件を与える比較（`strict_over_face_matches_theorem`、`strict_over_run_matches_theorem`、`state_risk_equals_full_history`）だけを合格条件に入れる。個数、`markov_k`、`BV`、粗い特徴の値は、記録するだけで、合否に使わない。
6. holdoutは、証明した式を別の条件で厳密に計算し直すもので、統計的な再現ではない。確かめるのは、実装の誤りと、命題の条件の書き誤りが無いことである。二つの実装は同じ設計を読んで書かれるので、設計の読み違いは、二つの一致では見つからない。その部分は、Reviewerの独立の導き直しが受け持つ。
7. 事前登録は `results/fair_cut_nuts_theorem_holdout_preregistration.json`、結果は `results/fair_cut_nuts_theorem_holdout_result.json` に、Commanderが書く。

## 9. 証明していないこと、主張しないこと

証明していないこと:

- 観測の数が奇数の場合。半分でない窓、三人以上、三色以上の場合。
- すき間の条件を満たさない $h$ が、無理数の回転数ごとに無限にあるか。条件を、連分数の言葉で書いた必要十分条件。（注: $D_n$ だけについては、連分数の標準の等式から、無限にあることが出る見込みである。隣り合う二つの近似分数の分母 $q_k<q_{k+1}$ について $q_k\lVert q_{k+1}\alpha\rVert+q_{k+1}\lVert q_k\alpha\rVert=1$ が成り立つので、二つのどちらかは $\eta_q<\frac1{2q}$ となり、F4 の6の対偶から、すき間の条件を満たさない。等式の原文の行を取得しておらず、独立の評価も受けていないので、命題にしない。$(B,D_n)$ が十分でない $h$、つまり $\mu_h\ge4$ の $h$ が無限にあるかは、分からない。）
- $\mu_h\ge4$ のときに、$(B,D_n)$ が列の全体に届かないこと（登録した22件では、全部で届かなかった）。
- 個数、個数と現在の面、直近 $k$ 個、$(B,V)$ の基準に対する一般の命題。$(B,V)$ の後で $C$ が狭義に足す条件（正準定義の N2 の式の形）。
- 粗い特徴（公平な切れ目の位置、最初の公平な切れ目、符号の並び）が、現在の面の基準に勝つ条件と、列の全体に届く条件。符号の並びが偏りの並びを決めること。
- $V$ と $C$ の両方が必要な形。
- 状態の数を、到達可能な列の数より減らす圧縮。$h$ 個より少ない数での、$D_n$ の書き直し。
- 選択収束（前の定理の R1、R1b を引くだけで、今回は証明も計算もしない）。
- 回転数が未知の族での、この特徴の値（次の作業に残す）。帯つき一様コイン族、六値のサイコロ、未来の区間のrisk、現実の列。
- 二次でない無理数の回転数の厳密な計算（命題は全ての回転数について証明するが、計算で確かめるのは二次の無理数と有理数だけである）。F6 の極限の、計算による確認。F5 の4（橋渡し）の、計算による確認。

主張しないこと:

- Necklace Splitting の定理（公平な分け方があること）から、予測の力が出ること。
- 公平な切れ目の位置だけで、未来を絞ることができるということ（周期ネックレスの族の外では、足りない条件がある）。
- 観測が増えるほど、この特徴の予測が良くなるということ（$R(B,D_n)$ は $n$ について単調でない）。
- Necklaceならではの優位、固有性、新規性。
- 独立なコインの次の一回を $\frac12$ より良く当てること。列の全体を使う予測を上回ること。
- 回転コイン族に偶然が残ること。過去が未来を因果的に変えること。
- 過去の結果を見る選び方の全部（一般のKollektiv）について、選択収束が成り立つこと。選択収束についてこの定理が引くのは、時刻だけで決まる等差数列の規則についての、前の定理の R1、R1b だけで、新しい命題は足していない（4節の項目1、7節の B6 の行）。
- 前の定理の六項目の判定（項目2は部分的）を書き換えること。前の定理が欠いていた対応を、今回の命題が補ったということ。
- ナッツ予想の全体、または統合形が、周期を持たない族で証明済みであること（本人の判断に残す）。
