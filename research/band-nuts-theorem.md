# 偏差帯形ナッツ定理

状態: 解析の証明と、登録した条件での二つの実装の一致まで  
意味対象表: [`referent-table-band-nuts-theorem-20261125.md`](../referent-table-band-nuts-theorem-20261125.md)（第3版）  
契約: [Task Contract](../tasks/band-nuts-theorem-20261125/task-contract.md)、[Design Contract](../tasks/band-nuts-theorem-20261125/design-contract.md)、[採用案](../tasks/band-nuts-theorem-20261125/adopted-proposal.md)  
実装A: [`experiments/band_nuts_theorem.py`](../experiments/band_nuts_theorem.py)、[`tests/test_band_nuts_theorem.py`](../tests/test_band_nuts_theorem.py)  
実装B: `experiments/band_nuts_theorem.mjs`、`tests/band_nuts_theorem_node.test.mjs`  
登録した条件: [`registered-request.json`](../tasks/band-nuts-theorem-20261125/checks/registered-request.json)  
登録した条件の結果: [`results/band_nuts_theorem_exact.json`](../results/band_nuts_theorem_exact.json)  
未調整holdoutの事前登録と結果: `results/band_nuts_theorem_holdout_preregistration.json`、`results/band_nuts_theorem_holdout_result.json`  
既存研究との対応: [主張と原文の行の対応表](../tasks/band-nuts-theorem-20261125/literature/claims.md)、[説の各部分と既存の定理](nuts-conjecture-existing-research-map-20261125.md)

この文書は、封印するファイルの一つである。封印の後に行う未調整holdoutと、Reviewerの評価の結果は、この文書には書かない。二つの実装の一致は、8節の手順で確かめる。

## 1. 結論

最初に、この定理の境界を五つ書く。

1. この定理は、既存の定理（一様分布定理、力学的な語の理論、三距離定理、causal state の理論、制約つきの歩みの数え上げ）の系である。
2. 固有性と新規性を主張しない。Necklaceならではの優位も主張しない。
3. 特徴を足した予測と、列の全体を使う予測との差は0である。改善は、個数や現在の面のような、情報を落とした基準に対するものだけである。
4. 選び方の特徴 $V$ は冗長である。$V$ は選択収束を担うが、$(B,C)$ の後では予測に何も足さない。
5. 回転コイン族は、最初の位置 $\Phi$ を知れば未来が決まる族である。偶然は最初の位置だけにある。偶然が残る族は、帯つき一様コイン族である。

そのうえで、次の二つを証明する。どちらも、生成の法則（$\alpha$、または $K$ と $T$）を知っている観測者についての命題で、予測は真の法則のもとでの条件付き確率である。

> **偏差帯形ナッツ定理（回転コイン族 $\mathcal R_\alpha$）**
> $0<\alpha<\frac12$、$\beta=2\alpha$ とし、$\Phi$ を $[0,1)$ から一様に選んで $x_t=\mathbf 1\{\mathrm{frac}(\Phi+t\alpha)\ge\frac12\}$ とする。$x_0,\dots,x_{n-1}$ を観測した直後に、次が成り立つ。
>
> 1. 反転の数は、どの窓でも、長さに比例した取り分の切り捨てか切り上げである。この公平さから、見えない現在の水位の事後分布は、区間 $[u,\,1-v)$ 上の一様分布になる（$u$ は底からの高さ、$v$ は天井からの深さ）。切り上げの数 $H$ と $(u,v)$ は互いに決まる。
> 2. 到達可能な列は $2\min(n,q_\beta)$ 個で、$(B,H)$ はその列と一対一に対応する。$(B,H)$ は全未来の分布に十分で、違う状態は違う未来の分布を与える。
> 3. 次の一回のBrier riskは、現在の面だけの基準で $\beta(1-\beta)$、$(B,C)$ で $R_H(n)$（列の全体を使う予測のrisk）である。$n\ge2$ なら $R_H(n)<\beta(1-\beta)$。連の長さの基準に対して狭義に小さいのは、$\theta\ne0$ かつ $n\ge2m_\beta+1$ のとき、かつそのときに限る。直近 $k$ 個の基準のriskは $R_H(k)$ である。
> 4. 時刻だけで決まる等差数列の規則で選んだ部分列の表の頻度は、$\alpha$ が無理数なら、全ての最初の位置で $\frac12$ に収束する（引用した一様分布定理による）。有限の長さでの保証と、有理数の場合の条件は、R1b と R1 に書く。
> 5. $\alpha=1/(4k)$、$n=4k$ のとき、証明済みの周期ネックレス形の状態数とriskを再現する。

> **偏差帯形ナッツ定理（帯つき一様コイン族 $\mathcal U_{K,T}$）**
> 整数 $K\ge1$、$T\ge2$ とし、組 $(a;s_0,\dots,s_{T-1})$ を、水位 $a+s_0+\dots+s_{j-1}$ が $j=0..T$ の全部で $[0,K]$ に収まる組の全体から一様に選ぶ。$s_0,\dots,s_{n-1}$（$1\le n\le T-1$）を観測した直後に、次が成り立つ。
>
> 1. 現在の水位の事後分布は、$\{u,\dots,K-v\}$ の上で、残りの歩みの数 $N_{T-n}(\ell)$ に比例する。$(u,v)$ は全未来の分布に十分で、残りの長さが $K$ 以上なら最小である。
> 2. $(u,v)$ による予測のriskは、列の全体を使う予測のriskに等しい。個数だけの基準に対して狭義に小さいのは、（$K\ge2$ かつ $n\ge2$）または（$K=1$ かつ $n$ が偶数）のとき、かつそのときに限る。
> 3. $K\ge T$ なら、どの列の後でも、次が表である確率と $\frac12$ の差は $\dfrac{T}{2(2K+2-T)}$ 以下である。

どちらの族でも、独立な公平コインを負の対照にする。独立な公平コインでは、同じ特徴を足しても、次の一回の確率は $\frac12$ のままで、改善は0である（R7、U5）。

二つの族に共通する仕組みは一つである。生成の法則が、見えない水位を幅の決まった帯に閉じ込める。観測者には水位の増減だけが見える。観測した偏差の最低点と最高点が、現在の水位の候補を区間に絞り、次の一回の確率は、その区間のうち反転（帯つき族では上がる歩み）が起きる部分の重みで決まる。

`harness/EVALUATION.md` の「統合形を証明済みとする合格条件」の六項目との対応は、4節に書く。項目2は部分的、項目3は条件つきであり、この文書は、統合形の全体についての判定を下さない。

## 2. 土台にした既存の定理

原文のファイルと行は、[対応表](../tasks/band-nuts-theorem-20261125/literature/claims.md)から引く。「今回」のファイルは `tasks/band-nuts-theorem-20261125/literature/sources/` の下、「前回」のファイルは `tasks/nuts-close-reverification-20261124/imozuru/sources/` の下にある。「再掲」は、定理を述べ直している別の文献で確かめたことを表し、原典で確かめたことにはならない。

| 既存の定理 | 使う命題 | 対応表の節 | ファイル | 行 | 種類 |
| --- | --- | --- | --- | --- | --- |
| 入れ子の情報と proper score（log lossとBrier lossの情報価値） | P0 | — | `research/strong-nuts-information-theorem.md`（定理1、定理2。`harness/MEMORY.md` の M-009） | — | Projectの中の証明 |
| 力学的な語の定義 $s_{\alpha,\rho}(n)=\lfloor\alpha(n+1)+\rho\rfloor-\lfloor\alpha n+\rho\rfloor$ | R0、R2 | D | 今回 `lothaire-acw-ch2-sturmian-words.txt` | 311-318 | 再掲（教科書の章） |
| Sturm列、balanced で周期的でない列、無理数の傾きの力学的な語の同値（Morse–Hedlund、Coven–Hedlund） | R2 | D | 今回 `lothaire-acw-ch2-sturmian-words.txt` | 516-519 | 再掲（証明つき。文字の一部が欠けて取得されている） |
| 補数について対称で、長さ $n$ の部分語がちょうど $2n$ 種類の二値列は、差の列が無理数のSturm列であるものに限る（Rote） | R0、R4 | D | 今回 `rote-1994-sequences-subword-complexity-2n.txt` | 635-637 | 原典（著者の公開版） |
| 三距離定理 | R4 | D | 今回 `arxiv-1612.04906-marklof-strombergsson-three-gap.txt` | 5-7 | 再掲（別証明の論文） |
| Weylの一様分布定理（どの等差数列の上でも一様に分布する形） | R1 | C | 今回 `tao-254b-notes1-equidistribution.md` | 50、96、102 | 再掲（講義録。数式は画像のため文字に残っていない） |
| Denjoy–Koksmaの不等式 | R1b | B | 今回 `arxiv-1705.06484-bromberg-ulcigrai-temporal-clt-rotations.txt` | 247-251 | 再掲 |
| 無理数回転で、区間に入る回数の偏差が有界にとどまる条件（Hecke、Ostrowski、Kesten） | 3.1節の注意（回転コイン族で帯に収まるのは反転の偏差であること） | B | 今回 `arxiv-1404.0165-grepstad-lev-bounded-discrepancy-rotation.txt` | 47-49 | 再掲 |
| causal state は十分統計量であり、最小である（Shalizi–Crutchfield） | R4、U2 | E | 前回 `arxiv-cond-mat9907176-computational-mechanics.txt` | 908-910、1048-1054 | 原典 |
| 直近の有限個から測る不確かさが、どの有限の長さでも極限に届かない過程がある（Crutchfield–Feldman） | R5 の7の背景 | E | 今回 `arxiv-cond-mat0102181-crutchfield-feldman-regularities-unseen.txt` | 1262-1266 | 原典 |
| 偏差の累積が有界な符号（Pierobon） | U1 の背景 | B | 今回 `ashley-siegel-capacity-rll-charge-constrained.txt` | 86-89 | 再掲 |
| CUSUMの最適性（Lorden、Moustakides）。$u$ はCUSUMの統計量と同じ形である | U1 の背景 | B | 今回 `arxiv-1210.5552-veeravalli-banerjee-quickest-change-detection.txt` | 133-136 | 再掲 |
| 周期ネックレス形の公平な半分の窓（補題3）と、相乗形の粗切れ目（補題1） | R3 | — | `research/cyclic-necklace-nuts-theorem.md`、`research/cyclic-necklace-synergy-nuts-theorem.md` | — | Projectの中の証明 |

予測の根拠に使わない定理: 色ごとの個数が人数で割り切れるネックレスには公平な分割がある（Alon。対応表 D、前回 `alon-1987-splitting-necklaces.txt` の36-37行、原典）。公平な分割の存在は、未来の候補を除かない。この文書が使うのは、生成の法則が全ての窓について保証する公平さだけである。

取得できなかった原典（対応表の末尾から、この定理に関わるものを写した）:

- Kestenの1966年の論文の本体。定理の文は Grepstad–Lev の再掲で確かめた。
- Morse–Hedlundの1940年の論文とCoven–Hedlundの1973年の論文の本体。定理の文と証明は、Lothaireの教科書の章で確かめた。
- Weylの1916年の論文の本体。定理の文は講義録で確かめた。
- Pierobonの1984年の論文の本体。定理の文は Ashley–Siegel の再掲で確かめた。
- Imminkの本と、Marcus–Roth–Siegelの講義録。帯の幅ごとの容量の式は、根拠に使わない。帯つき族は、歩みの数の漸化式だけを使う。

表で「再掲」とした行のうち、上に無いもの（Denjoy–Koksmaの不等式、三距離定理、CUSUMの最適性）は、対応表が再掲の文献で確かめた行である。原典で確かめたことにはならない。R1b は、区間の場合を3.3節で初等的に証明し直しているので、不等式の引用には依らない。

## 3. 記号、命題と証明

### 3.1 記号

添字は全て0始まり。$\mathrm{frac}(y)=y-\lfloor y\rfloor$。情報 $G$ を使う予測を $\pi_G=P(x_n=1\mid G)$、Brier risk を $R(G)=E[\pi_G(1-\pi_G)]$、log risk を $R_{\log}(G)=E[h_2(\pi_G)]$（底2、bits）と書く。$R_H(n)$ は、長さ $n$ の列の全体を使う予測のBrier riskである。記号 $H$ は切り上げの数だけに使い、観測した列そのものを $H$ とは書かない。

**回転コイン族 $\mathcal R_\alpha$。** $\alpha\in(0,\frac12)$ は既知、$\Phi\sim\mathrm{Unif}[0,1)$ は未知で、$x_t=\mathbf 1\{\mathrm{frac}(\Phi+t\alpha)\ge\frac12\}$（$t=0,1,2,\dots$）。表の領域は、半開の半円 $[\frac12,1)$ である。

| 記号 | 定義 |
| --- | --- |
| $\beta$、$q_\beta$ | $\beta=2\alpha\in(0,1)$。$\alpha=p_\alpha/q_\alpha$（既約）のとき、$\beta$ の既約分母を $q_\beta$ とする（$q_\alpha$ が偶数なら $q_\alpha/2$、奇数なら $q_\alpha$）。$\alpha$ が無理数なら $q_\beta=\infty$ |
| $x_0$、$\psi$ | $x_0=\lfloor2\Phi\rfloor\in\{0,1\}$、$\psi=\mathrm{frac}(2\Phi)\in[0,1)$ |
| 反転の列 $f_t$ | $f_t=\mathbf 1\{x_t\ne x_{t-1}\}$（$t\ge1$） |
| $F_j$ | $F_0=0$、$F_j=f_1+\dots+f_j$ |
| 反転の偏差 $\delta_j$ | $\delta_j=j\beta-F_j$ |
| 水位 $\psi_j$ | $\psi_j=\mathrm{frac}(\psi+j\beta)$。R0 により $\psi_j=\psi+\delta_j$ |
| 閾値 $\tau_j$ | $\tau_j=1-\mathrm{frac}(j\beta)\in(0,1]$ |
| 取り分の切り上げ $e_j$ | $e_j=F_j-\lfloor j\beta\rfloor$（$1\le j\le n-1$） |
| 切り上げの数 $H$ | $H=\sum_{j=1}^{n-1}e_j$（$n=1$ のときは0） |
| $u$、$v$ | $u=\delta_{n-1}-\min_{0\le j\le n-1}\delta_j$、$v=\max_{0\le j\le n-1}\delta_j-\delta_{n-1}$ |
| $B$ | 現在の面 $x_{n-1}$ |
| $m_\beta$、$\theta$ | $m_\beta=\lfloor1/\beta\rfloor$、$\theta=\mathrm{frac}(1/\beta)$。したがって $1=(m_\beta+\theta)\beta$ |
| 選び方の特徴 $V_n$ | $(c_{2,0},c_{2,1})$。$c_{s,a}=\#\{t<n:\ t\equiv a\ (\mathrm{mod}\ s),\ x_t=1\}$ |
| 切れ目の特徴 $C_n$ | $u+v<1$ なら $\mathrm{valid}(H)$、そうでなければ $\mathrm{invalid}$ |

$F_j,\delta_j,e_j,H,u,v,V_n,C_n$ は、族に入らない列も含めて、任意の二値列 $x_0..x_{n-1}$ に対して値が決まる。族の法則のもとでは、$e_j\in\{0,1\}$ で、$C_n$ はいつも $\mathrm{valid}$ になる（R2）。

回転コイン族で帯に収まるのは、コインの表を+1、裏を−1として足した値 $W_j$ ではなく、反転の偏差 $\delta_j$ である。回転数が無理数のとき、$W_j$ は幅の決まった帯に収まらない（Kestenの定理。2節の表）。$C_n$ は、法則が保証する公平さから導いた特徴であり、Necklace Splitting の定理から導いた特徴ではない。

**帯つき一様コイン族 $\mathcal U_{K,T}$。** 整数 $K\ge1$、$T\ge2$ は既知。組 $(a;s_0,\dots,s_{T-1})$（$a\in\{0..K\}$、$s_t\in\{+1,-1\}$）を、水位 $\ell_j=a+s_0+\dots+s_{j-1}$ が $j=0..T$ の全部で $0\le\ell_j\le K$ を満たす組の全体 $\Omega_{K,T}$ から、一様に選ぶ。$a$ は未知。組を同時に一様に選ぶのであって、$a$ を先に一様に選ぶ二段階の選び方ではない。

| 記号 | 定義 |
| --- | --- |
| $x_t$ | $\mathbf 1\{s_t=+1\}$ |
| コインの偏差 $W_j$ | $W_0=0$、$W_j=s_0+\dots+s_{j-1}$（$0\le j\le T$） |
| 水位 $\ell_j$ | $\ell_j=a+W_j$ |
| $u$、$v$ | $u=W_n-\min_{0\le j\le n}W_j$、$v=\max_{0\le j\le n}W_j-W_n$ |
| 残りの長さ $r$ | $r=T-n$。$1\le n\le T-1$ とする |
| $N_j(\ell)$ | 水位 $\ell$ から始めて $[0,K]$ にとどまる長さ $j$ の歩みの数。$N_0(\ell)=1$、$N_j(\ell)=N_{j-1}(\ell-1)+N_{j-1}(\ell+1)$。$\ell\notin[0,K]$ では0 |
| $G_j(w)$ | $N_j(w)+N_j(w-1)$ |

回転コイン族では $n$ 個のコインから $n$ 個の偏差 $\delta_0..\delta_{n-1}$ が決まり、帯つき族では $n$ 個の歩みから $n+1$ 個の偏差 $W_0..W_n$ が決まる。添字の範囲が一つ違う。

**基準予測。** どの基準も、その基準が使う情報のもとでの真の条件付き確率である。$\frac12$ の固定値を比べる相手にしない。

| 名前 | 使う情報 |
| --- | --- |
| `none` | 何も使わない（目盛り） |
| `face` | 現在の面 $x_{n-1}$ |
| `count` | 表の数（と $n$） |
| `count_face` | 表の数と現在の面 |
| `run` | 現在の面と、末尾の連の長さ（末尾から同じ面が続く個数。$x_{n-1}$ を含めて数える） |
| `markov_k` | 直近 $k$ 個（$k=1,2,3,5,8$ のうち $n$ 以下のもの） |
| `full_history` | 列の全体（上限。どの特徴もこれを上回らない） |

### 3.2 共通の道具

#### P0 — 入れ子の情報と proper score（既知）

- **仮定.** $G$ と $G'$ は観測した列の関数で、$G$ は $G'$ の関数である。予測は真の法則のもとでの条件付き確率である。
- **結論.** $R(G)-R(G')=E[(\pi_{G'}-\pi_G)^2]\ge0$、$R_{\log}(G)-R_{\log}(G')=I(x_n;G'\mid G)\ge0$。二つの差は、$P(\pi_{G'}\ne\pi_G)>0$ のとき、かつそのときに限り正になる。$G'$ が未来の分布に十分なら $R(G')=R_H(n)$。
- **証明.** $Y=x_n$ と書く。$E[(Y-\pi_G)^2\mid G]=\pi_G(1-\pi_G)$ なので $R(G)=E[\pi_G]-E[\pi_G^2]$。$G$ は $G'$ の関数だから $\pi_G=E[\pi_{G'}\mid G]$ で、$E[\pi_G]=E[\pi_{G'}]$、$E[\pi_{G'}\pi_G]=E[\pi_G^2]$。したがって $R(G)-R(G')=E[\pi_{G'}^2]-E[\pi_G^2]=E[(\pi_{G'}-\pi_G)^2]$。log risk は $R_{\log}(G)=H(Y\mid G)$ で、差は $I(Y;G'\mid G)=E\bigl[D_{\mathrm{KL}}(\mathrm{Bern}(\pi_{G'})\,\Vert\,\mathrm{Bern}(\pi_G))\bigr]$ である。二乗も KL divergence も非負で、0になるのは $\pi_{G'}=\pi_G$ のときに限る。観測した列は有限個なので、差が0であることは、確率が正の全ての列で $\pi_{G'}=\pi_G$ であることと同じである。$G'$ が十分なら $\pi_{G'}=\pi_{\mathrm{full\_history}}$ なので $R(G')=R_H(n)$。$\square$
- **土台の定理.** `research/strong-nuts-information-theorem.md` の定理1と定理2。
- **確かめる check.** この命題だけを確かめる check は無い。`no_predictor_beats_full_history`、`strict_over_face_matches_theorem`、`strict_over_run_matches_theorem`、`strict_over_count_matches_theorem` と、出力の `comparisons` の `strict` が、この命題を使う。
- **境界.** 「差が正」は、Brier riskの差の厳密な比較一回で判定する。log riskの狭義の改善は同じ判定から従うので、log riskの小数を証拠に使わない。$G$ が $G'$ の関数でない組（帯つき族の個数と $(u,v)$）は、$G'$ を列の全体に置いて比べる。

#### L0 — 帯と、窓ごとの公平さは同じ条件である（初等的）

- **仮定.** $\Delta_0,\dots,\Delta_r$ は実数、$K>0$。
- **結論.** $\max_j\Delta_j-\min_j\Delta_j\le K$ と、全ての $i<j$ で $\lvert\Delta_j-\Delta_i\rvert\le K$ は同値である。水位 $\lambda_j=\lambda_0+\Delta_j$ が全て $[0,K]$ に入るなら、$\lambda_r\in[u,\,K-v]$（$u=\Delta_r-\min_j\Delta_j$、$v=\max_j\Delta_j-\Delta_r$）。帯が半開の $[0,K)$ なら $\lambda_r\in[u,\,K-v)$。
- **証明.** $\max_j\Delta_j-\min_j\Delta_j=\max_{i,j}\lvert\Delta_j-\Delta_i\rvert$ なので、前半が出る。後半は、$\lambda_r=\min_j\lambda_j+u\ge u$ と $\lambda_r=\max_j\lambda_j-v\le K-v$ による。$\square$
- **土台の定理.** 無し（初等的）。
- **確かめる check.** この命題だけを確かめる check は無い。R2 と U1 が使う。
- **境界.** 偏差から作る $(u,v)$ と、切り方から作る $H$ は、同じ制約の二つの書き方である。二つを独立な手がかりとして数えない。

### 3.3 回転コイン族

#### R0 — 二倍の円への書き換え

- **仮定.** $\alpha\in(0,\frac12)$、$\Phi\sim\mathrm{Unif}[0,1)$。
- **結論.** $x_t=(x_0+F_t)\bmod2$、$F_t=\lfloor\psi+t\beta\rfloor$、$f_t=F_t-F_{t-1}=\lfloor\psi_{t-1}+\beta\rfloor\in\{0,1\}$。$x_0$ と $\psi$ は独立で、$x_0$ は公平な一枚、$\psi$ は $[0,1)$ 上で一様。$B=x_{n-1}$ も $\psi$ と独立で、公平な一枚である。
- **証明.** 実数 $y$ について $\lfloor2y\rfloor=2\lfloor y\rfloor+\lfloor2\,\mathrm{frac}(y)\rfloor$ で、$\lfloor2\,\mathrm{frac}(y)\rfloor$ は $\mathrm{frac}(y)\ge\frac12$ のとき1、そうでなければ0である。よって $x_t=\lfloor2\Phi+t\beta\rfloor\bmod2$。$2\Phi=x_0+\psi$ と分けると $\lfloor2\Phi+t\beta\rfloor=x_0+\lfloor\psi+t\beta\rfloor$。$\tilde F_t=\lfloor\psi+t\beta\rfloor$ とおくと、$\psi+(t-1)\beta=\tilde F_{t-1}+\psi_{t-1}$ から $\tilde F_t-\tilde F_{t-1}=\lfloor\psi_{t-1}+\beta\rfloor$ で、$0\le\psi_{t-1}+\beta<2$ なので値は0か1である。$x_t\ne x_{t-1}$ は、この差が1であることと同値だから、$f_t=\tilde F_t-\tilde F_{t-1}$、$F_t=\tilde F_t$。$\Phi\in[0,\frac12)$ は $(x_0,\psi)=(0,2\Phi)$ に、$\Phi\in[\frac12,1)$ は $(1,2\Phi-1)$ に写るので、$x_0$ は公平で、$\psi$ は一様で、二つは独立である。$\psi$ を固定すると $B=(x_0+F_{n-1})\bmod2$ は公平な一枚なので、$B$ も $\psi$ と独立である。最後に $\psi_j=\psi+j\beta-F_j=\psi+\delta_j$。$\square$
- **土台の定理.** 反転の列 $f_t$ は、傾き $\beta$、切片 $\psi$ の力学的な語である（Lothaireの章の定義）。$\beta$ が無理数のとき、$x_t$ は、補数について対称で、長さ $n$ の部分語が $2n$ 種類の列である（Rote）。
- **確かめる check.** `total_probability_is_one`、`state_count_matches`（定義からの全列挙と、この式から決まる列の数の一致）。
- **境界.** 偶然は $\Phi$（同じことだが $x_0$ と $\psi$）だけにある。$\Phi$ を知れば未来は決まる。

#### R1 — 選択収束（N1）

- **仮定.** 規則は等差数列 $A_{s,a}=\{t\ge0:\ t\equiv a\ (\mathrm{mod}\ s)\}$（$s\ge1$、$0\le a<s$）。採否は時刻だけで決まり、過去の結果も未来の結果も見ない。
- **結論.**
  1. $\alpha$ が無理数なら、全ての $\Phi$、全ての $(s,a)$ で、選んだ部分列の表の頻度は $\frac12$ に収束する。
  2. $\alpha=p_\alpha/q_\alpha$（既約）のとき、$L=q_\alpha/\gcd(s,q_\alpha)$ とおく。$L$ が偶数なら、選んだ部分列は一巡 $L$ 個のうちちょうど $L/2$ 個が表で、最初の $M$ 個の頻度 $\hat p_M$ は $\lvert\hat p_M-\frac12\rvert\le(M\bmod L)/(2M)<L/(2M)$ を満たす。$L$ が奇数なら、頻度は $(L+1)/(2L)$ か $(L-1)/(2L)$ に収束し、$\frac12$ にはならない。どちらの値も、正の長さを持つ $\Phi$ の集合で起きる。
- **証明.** 選んだ部分列 $z_j=x_{a+js}$ は、回転数 $\gamma=s\alpha$、最初の位置 $\Phi'=\Phi+a\alpha$ の回転コイン列である。
  - 1: $\gamma$ は無理数なので、点列 $\mathrm{frac}(\Phi'+j\gamma)$ は、どの $\Phi'$ でも $[0,1)$ に一様に分布する（Weylの一様分布定理）。区間 $[\frac12,1)$ に入る頻度は、その長さ $\frac12$ に収束する。
  - 2: $g=\gcd(s,q_\alpha)$ とすると $\gamma=\frac{(s/g)p_\alpha}{L}$ で、分子と $L$ は互いに素である。よって、$j=0..L-1$ の点 $\mathrm{frac}(\Phi'+j\gamma)$ は、剰余類 $\Phi'+\frac1L\mathbb Z$ の $L$ 個の点をちょうど一度ずつ通り、以後は周期 $L$ で繰り返す。長さ $k/L$ の半開の区間は、この剰余類の点をちょうど $k$ 個含む。$L$ が偶数なら、$[\frac12,1)$ は長さ $\frac{L/2}{L}$ なので、一巡の表は $L/2$ 個である。$M=cL+\mu$（$0\le\mu<L$）と書くと、表の数は $cL/2+R_\mu$（$0\le R_\mu\le\mu$）で、$\lvert\hat p_M-\frac12\rvert=\lvert R_\mu-\mu/2\rvert/M\le\mu/(2M)$。$L$ が奇数なら、$[\frac12,1)$ の長さは $\frac{(L-1)/2}{L}$ と $\frac{(L+1)/2}{L}$ の間にあり、含む点の数は $(L-1)/2$ か $(L+1)/2$ である。剰余類の位置 $\varphi=\mathrm{frac}(L\Phi')/L\in[0,\frac1L)$ について、$L\varphi<\frac12$ なら $(L-1)/2$ 個、$L\varphi\ge\frac12$ なら $(L+1)/2$ 個で、どちらの範囲も正の長さを持つ。頻度は、一巡の表の数を $L$ で割った値に収束する。$\square$
- **土台の定理.** Weylの一様分布定理（講義録の再掲）。結論の1の極限は、この引用に依る。
- **確かめる check.** 有理数の $\alpha$ では `selection_cycle_balance`（法 $s\in\{1,2,3,4\}$ について、全ての最初の位置にわたる一巡の表の数を全列挙する）。無理数の $\alpha$ の極限は有限の計算で確かめることができないので、計算で確かめるのは R1b の有限の不等式だけである。
- **境界.** 規則の族は次のとおりで、全ての計算可能な選び方に耐えるランダムさは主張しない。

| $\alpha$ | 規則の族 | 収束 |
| --- | --- | --- |
| 無理数 | 全ての等差数列 $A_{s,a}$。可算無限個 | 全ての $\Phi$ で $\frac12$ へ。有限の保証は R1b |
| 有理数 $p_\alpha/q_\alpha$ | $q_\alpha/\gcd(s,q_\alpha)$ が偶数になる $A_{s,a}$ の全体。$q_\alpha$ が奇数なら空 | 一巡ごとにちょうど半分。残差は $L/(2M)$ 未満 |
| 有理数で、条件を満たさない規則 | 族に入れない | $(L\pm1)/(2L)$ へ収束し、$\frac12$ にならない。条件が緩められないことを示す境界の例である |

証明済みの二つの周期の族は、この条件に入る。$\alpha=1/(4k)$ では、法が $2k$ の約数の規則は $L=4k/s$ が偶数で、相乗形の探針の法 $4k+1$ は $L=4k$ である。$V_n$ に使う法は1と2（全体、偶数の時刻、奇数の時刻）だけに固定した。到達可能な列は $2n$ 種類しか無く、規則を増やすと $V_n$ が列の符号化に近づくからである。

#### R1b — 選択収束の有限の保証

- **仮定.** $\gamma$ は実数、$p/q$ は既約で $\lvert q\gamma-p\rvert<1/q$（良い分母）。
- **結論.** 全ての最初の位置 $\vartheta$ について、回転数 $\gamma$ の回転コイン列の、連続する $q$ 個の中の表の数 $S$ は $\lvert2S-q\rvert\le3$ を満たす。したがって、規則 $A_{s,a}$ で選んだ最初の $M$ 個の頻度は、$\gamma=s\alpha$ の良い分母 $q$ のどれについても $\lvert\hat p_M-\frac12\rvert\le\dfrac{3}{2q}+\dfrac{q}{2M}$ を満たす。
- **証明.** $\varepsilon=\gamma-p/q$ とおくと $\lvert\varepsilon\rvert<1/q^2$。点 $y_j=\vartheta+j\gamma$（$0\le j<q$）を、$y_j=c_j+j\varepsilon$、$c_j=\vartheta+jp/q$ と分ける。$p/q$ は既約なので、$c_j$ は剰余類 $\vartheta+\frac1q\mathbb Z$ の $q$ 個の点をちょうど一度ずつ通る。
  - (i) 剰余類の点のうち、半開の弧 $[\frac12,1)$ に入るものの数 $S_0$ は、$\lfloor q/2\rfloor$ か $\lceil q/2\rceil$ である（長さ $k/q$ の半開の弧は、剰余類の点をちょうど $k$ 個含む）。よって $\lvert S_0-q/2\rvert\le\frac12$。
  - (ii) ずれ $j\varepsilon$ は全て同じ向きで、大きさは $(q-1)\lvert\varepsilon\rvert<1/q$ 未満である。$c_j$ と $y_j$ で弧に入るかどうかが変わるのは、ずれが弧の端（$\frac12$ か $1$）を越えるときだけである。一つの端を越え得る点は、その端から、ずれと逆の向きに距離 $1/q$ 未満の所にある剰余類の点で、剰余類の点は $1/q$ ずつ離れているから、高々一つである。ずれが正の向きなら、端 $\frac12$ を越える点は弧に入り、端 $1$ を越える点は弧から出る。負の向きなら逆である。どちらの向きでも、入る点は高々一つ、出る点は高々一つなので、$\lvert S-S_0\rvert\le1$。
  - (i) と (ii) から $\lvert S-q/2\rvert\le\frac32$、つまり $\lvert2S-q\rvert\le3$。最初の $M$ 個を、長さ $q$ のかたまり $\lfloor M/q\rfloor$ 個と、$q$ 個未満の余りに分けると、表の数と $M/2$ の差は $\frac32\cdot\frac Mq+\frac q2$ 以下である。$\square$
- **土台の定理.** Denjoy–Koksmaの不等式（再掲）。上の証明は、区間の場合を初等的に書き直したものである。$p/q$ が既約であることは、$c_j$ が剰余類の点を一度ずつ通る所で使う。既約でないと成り立たない（$\gamma$ が小さく $p=0$ のとき、$q$ 個が全部表になり得る）。
- **確かめる check.** `selection_certificate`。法 $s\in\{1,2,3,4\}$ と $q\le64$ について、$p=\lfloor q\,s\alpha+\frac12\rfloor$、$\gcd(p,q)=1$、$q\lvert q\,s\alpha-p\rvert<1$ を厳密に判定し、全ての最初の位置にわたる $\lvert2S-q\rvert$ の最大が3以下であることを全列挙で確かめる。$q=1$ はいつも良い分母である。$2S-q$ は $q$ と偶奇が同じなので、とり得る値は、$q$ が奇数なら1か3、偶数なら0か2である。上界の3に届く例がある（$\alpha=(3-\sqrt5)/2$、$s=2$、$q=3$）。
- **境界.** 生成の法則に依る保証であり、切れ目の幾何は使わない。仮想収束点の一般形は主張しない。

#### R2 — 全ての切り方での公平さから、水位の区間へ（N2 の主な道）

- **仮定.** R0。$n\ge1$。
- **結論.**
  1. 反転の列のどの窓（位置 $i+1$ から $i+L$ まで）でも、反転の数は $\lfloor L\beta\rfloor$ か $\lfloor L\beta\rfloor+1$ であり、多いほうになるのは、窓の始まりの水位が $\psi_i\ge1-\mathrm{frac}(L\beta)$ のとき、かつそのときに限る（$L\beta$ が整数なら、いつも $\lfloor L\beta\rfloor$）。
  2. 先頭から $j$ 個で切る切り方について、$e_j\in\{0,1\}$ で、$e_j=1\iff\psi\ge\tau_j$。
  3. 観測した列のもとで、$\psi$ の事後分布は $[-\min_j\delta_j,\ 1-\max_j\delta_j)$ 上の一様分布。現在の水位 $\psi_{n-1}$ の事後分布は $[u,\ 1-v)$ 上の一様分布。その列が出る確率は $(1-u-v)/2$。任意の二値列について、その列が族の法則のもとで出ることと、$u+v<1$ は同値である。
  4. $H$ は $\psi$ の単調な階段関数で、区間ごとに違う値をとる。したがって $H$、区間、$(u,v)$ は互いに決まり、$(B,H)$ も $(B,u,v)$ も、到達可能な列と一対一に対応する。
- **証明.**
  - 1: R0 から $F_{i+L}-F_i=\lfloor\psi_i+L\beta\rfloor=\lfloor L\beta\rfloor+\lfloor\psi_i+\mathrm{frac}(L\beta)\rfloor$。最後の項は、$\psi_i+\mathrm{frac}(L\beta)\ge1$ のとき1、そうでなければ0である。
  - 2: 1で $i=0$、$L=j$ とする。
  - 3: 列 $x_0..x_{n-1}$ を観測することは、$x_0$ と $F_1..F_{n-1}$ を観測することと同じである。$F_j=\lfloor\psi+j\beta\rfloor$ は $0\le\psi+\delta_j<1$ と同値で、$j=0..n-1$ の共通部分は $\psi\in[-\min_j\delta_j,\ 1-\max_j\delta_j)$。$\psi$ は一様で $x_0$ と独立なので、事後分布はこの区間の上の一様分布で、列の確率は $\frac12\cdot(1-\max_j\delta_j+\min_j\delta_j)=(1-u-v)/2$。$\psi_{n-1}=\psi+\delta_{n-1}$ なので、現在の水位は $[u,1-v)$ 上で一様である。任意の二値列について、$\delta_j$ を列から計算すれば、同じ計算で、両立する $\psi$ の集合は長さ $1-u-v$ の区間（負なら空）になる。これは L0 の、半開の帯の場合である。
  - 4: $F_j=\lfloor j\beta\rfloor+e_j$ なので、反転の並びを知ることは $(e_1,\dots,e_{n-1})$ を知ることと同じで、2から $e_j=\mathbf 1\{\psi\ge\tau_j\}$ である。したがって、3の区間は、$[0,1)$ を、$(0,1)$ にある $\tau_j$ の全部で区切った区間である。$H(\psi)=\#\{1\le j\le n-1:\ \tau_j\le\psi\}$ で（$\tau_j=1$ の $j$ は数に入らない）、隣の区間へ移るごとに、少なくとも一つの $\tau_j$ を越えるので、$H$ は真に増える。よって区間と $H$ は一対一。$\psi\mapsto\psi_{n-1}$ は円周の回転なので、違う区間は違う $[u,1-v)$ に写り、区間と $(u,v)$ も一対一。区間を決めれば $F_1..F_{n-1}$ が決まり、$B=(x_0+F_{n-1})\bmod2$ から $x_0$ が決まるので、$(B,H)$ と列は一対一である。$\square$
- **土台の定理.** どの窓でも1の数が1個以内でそろう性質（balance）と、力学的な語の同値（Morse–Hedlund、Coven–Hedlund。Lothaireの章の再掲）。
- **確かめる check.** `roundup_bits_are_binary`、`history_probability_matches`、`bh_bijective`、`uv_bijective`。
- **境界.** 使うのは、法則が全ての窓について保証する公平さである。公平な分割が一つあること（存在の定理）は使わない。$C_n$ の $\mathrm{invalid}$ は $u+v\ge1$ で決める。先頭からの切り方の $e_j$ が全部0か1でも、$u+v\ge1$ になる列がある（例: $\alpha=\frac15$ の列 `0010` は $e_1e_2e_3=0,1,1$ で、$u+v=\frac65$）。

#### R3 — 周期ネックレス形の切れ目との対応（N2 の補題）

- **仮定.** $\alpha=1/(4k)$、$n=N=4k$。
- **結論.** この族は、証明済みの周期ネックレスの族（$0^{2k}1^{2k}$ を一様な位相から周期的に読む族）と同じである。観測した一周期の公平な半分の窓（長さ $2k$ で表が $k$ 個）の始まりは、ちょうど二つで、$t^*-k$ と $t^*+k$（$\mathrm{mod}\ N$）。ここで $t^*=2k-H/2$ は最初の反転の時刻で、$H$ は偶数。したがって、証明済みの切断指紋は $C_N=(k-H/2)\bmod2k$、粗切れ目は $\bar C_N=(-H/2)\bmod k$ と書ける。
- **証明.** $\phi=\lfloor4k\Phi\rfloor$ とおく。$\Phi\in[\frac{\phi}{4k},\frac{\phi+1}{4k})$ なので、$\mathrm{frac}(\Phi+\frac{t}{4k})\ge\frac12$ は $(\phi+t)\bmod4k\ge2k$ と同値で、$x_t=w_k((\phi+t)\bmod4k)$（$w_k=0^{2k}1^{2k}$）。$\phi$ は $\mathbb Z_{4k}$ 上で一様である。これは、証明済みの周期ネックレスの族の定義そのものである。次に、$\beta=1/(2k)$ で、$\psi\in[\frac{i}{2k},\frac{i+1}{2k})$（$i=0..2k-1$。左端を含む）とする。$F_t=\lfloor\psi+\frac{t}{2k}\rfloor=\lfloor\frac{i+t}{2k}\rfloor$ なので、反転は $i+t$ が $2k$ の倍数になる時刻に起き、最初の反転は $t^*=2k-i$（$1\le t^*\le2k$）、次は $t^*+2k$ である。閾値は、$j=1..2k-1$ と $j=2k+1..4k-1$ のどちらでも $\{\frac{1}{2k},\dots,\frac{2k-1}{2k}\}$ を一度ずつ通り、$\tau_{2k}=1$ なので、$H=2\,\#\{1\le m\le2k-1:\ \frac{m}{2k}\le\psi\}=2i$。よって $H$ は偶数で $t^*=2k-H/2$。観測した一周期を円環にすると、位置 $t^*..t^*+2k-1$ が一つの面、残りの $2k$ 個が反対の面である（$i=0$ のときは、反転が周期の端 $t^*=2k$ に来るだけで、同じである）。始まりが $t^*+j'$（$0\le j'\le2k$）の長さ $2k$ の窓は、前者の面を $2k-j'$ 個含み、$t^*-j'$ でも同じなので、表が $k$ 個になるのは $j'=k$ のときだけである。よって公平な窓の始まりは $t^*\pm k$ の二つで、$2k$ で割った余りはどちらも $(t^*+k)\bmod2k=(k-H/2)\bmod2k$。これは、証明済みの定理の公平な開始位置 $\{(k-\phi)\bmod N,\ (3k-\phi)\bmod N\}$ と同じ二点である（反転の時刻は $2k-\phi$ と $-\phi$ を $4k$ で割った余りなので）。$\square$
- **土台の定理.** `research/cyclic-necklace-nuts-theorem.md` の補題3、`research/cyclic-necklace-synergy-nuts-theorem.md` の補題1。
- **確かめる check.** `cyclic_reproduction`（状態が $4k$、$R(\mathrm{face})=(2k-1)/(4k^2)$、現在の面ごとの確率が $1/(2k)$ と $1-1/(2k)$、$R(\mathrm{run})=R_H=0$、$R(B,V)=R(\mathrm{face})$）、`cyclic_fingerprint_correspondence`（観測した列だけから公平な窓を全列挙し、$H$ から計算した値と照合する）、`cyclic_synergy_reproduction`（$k\ge2$ で、$(B,x_{k-1})$、$(B,(-H/2)\bmod k)$、その三つ組のriskが $(k-1)/(2k^2)$、$1/(4k)$、$0$）。適用は、ラベルではなく値（$\alpha=1/(4k)$ かつ $n=4k$）で決める。
- **境界.** この対応は $\alpha=1/(4k)$ に限る。無理数の $\alpha$ には周期が無く、半分の窓の指紋は定義しない。

#### R4 — 状態の数、十分性、最小性（N3）

- **仮定.** R0、R2。
- **結論.**
  1. 到達可能な長さ $n$ の列の数は $2\min(n,q_\beta)$。無理数なら $2n$、$\alpha=1/(4k)$ で $n\ge2k$ なら $4k$。
  2. $(B,H)$（同じことだが $(B,u,v)$）は、全未来の分布に十分である。
  3. 違う状態は違う未来の分布を与える。したがって、同じ予測の力を保ったままこれより粗くまとめることはできない。
  4. $\psi$ の区間の長さは、高々3種類である。
- **証明.**
  - 1: R2 の3と4により、列の数は、$\psi$ の区間の数の2倍である。区間の数は、$(0,1)$ にある相異なる閾値 $\tau_j$（$1\le j\le n-1$）の数に1を足したものである。$\beta$ が無理数なら $\mathrm{frac}(j\beta)$ は全て相異なり0でないので、区間は $n$ 個。$\beta$ の既約分母が $q_\beta$ なら、$\mathrm{frac}(j\beta)$（$1\le j\le n-1$）がとる0でない値は $\min(n-1,q_\beta-1)$ 種類なので、区間は $\min(n,q_\beta)$ 個。
  - 2: 列のもとで、$\psi_{n-1}$ は $[u,1-v)$ 上で一様で（R2 の3）、未来は $x_{n-1+i}=(B+\lfloor\psi_{n-1}+i\beta\rfloor)\bmod2$ と、$B$ と $\psi_{n-1}$ だけで決まる。
  - 3: 下の補題と、その後の二つの段落による。
  - 4: 区間の境界は、円周の上の $n$ 個の点 $\mathrm{frac}(-j\beta)$（$0\le j\le n-1$）で、これは回転の軌道の最初の $n$ 点である。三距離定理により、すき間の長さは高々3種類である。
- **補題（未来の区切りと状態）.** $h\ge2$ とする。未来の区切りを $D_h=\{\mathrm{frac}(-t\alpha),\ \mathrm{frac}(\tfrac12-t\alpha):\ n\le t<n+h\}$ とし、$D_h$ の点で円周 $[0,1)$ を区切ってできる半開の区間を弧と呼ぶ。状態（一つの列を与える $\Phi$ の集合）は、円周の一つの半開の区間である（R2 の3）。違う二つの状態が、長さ $h$ の未来 $(x_n,\dots,x_{n+h-1})$ について同じ条件付き分布を持つのは、二つがどちらも同じ一つの弧に含まれるとき、かつそのときに限る。
- **補題の証明.**
  1. $x_t=1$ となる $\Phi$ の集合は、半開の半円 $[\frac12-t\alpha,\ 1-t\alpha)$（$\mathrm{mod}\ 1$）で、$x_t=0$ となる集合は、その補集合の半開の半円である。$D_h$ の各点は、ある $t$（$n\le t<n+h$）の半円の端なので、その点を越えると $x_t$ が変わる。
  2. 半開の半円をいくつ重ねても、共通部分は空か、一つの区間である。長さが $\frac12$ 以下の区間 $J$ と半円 $S$ の共通部分が二つに割れるには、$J$ が $S$ に入り、$S$ の補集合を通り抜けて、もう一度 $S$ に入る必要がある。そのとき $J$ は長さ $\frac12$ の補集合をまるごと含み、その両側にも点を持つので、長さが $\frac12$ を超えてしまう。
  3. 未来の列を一つ決めると、その列を与える $\Phi$ の集合は、2により一つの区間で、1により弧の和集合である。隣り合う二つの弧を含むと、その境の点でコインが一枚変わるので、列が一定であることに反する。よって、未来の列と弧は一対一に対応する。
  4. $t=n$ と $t=n+1$ の区切りは四点で、$0<\alpha<\frac12$ なので相異なる。よって弧は四つ以上ある。
  5. 状態 $S$ のもとで未来の列が弧 $J$ に対応する列である確率は、$\lvert S\cap J\rvert/\lvert S\rvert$ である。同じ弧に含まれる二つの状態は、どちらも確率1で同じ列を与えるので、分布が同じである。逆を示す。違う状態 $S,S'$ が同じ分布を持つとし、正の重みを持つ弧の集合を $\mathcal A$ とする（二つの状態で同じ集合になる）。$\mathcal A$ が一つの弧だけなら、$S$ も $S'$ もその弧に含まれる（状態も弧も左端を含む半開の区間なので、重みが0の弧にはみ出さない）。$\mathcal A$ が二つ以上の弧を含むとする。$S$ は区間なので、内側に $D_h$ の点 $d$ を含み、$d$ で隣り合う二つの弧 $J_1,J_2$ は、どちらも $\mathcal A$ に入る。$S'$ も $J_1$ と $J_2$ に正の重みを持つ区間なので、$J_1$ の点と $J_2$ の点を結ぶ道を含む。道は二通りである。$d$ を通る道は、$S$ と $S'$ が交わらないことに反する。反対回りの道は、$J_1,J_2$ 以外の全ての弧をまるごと通るので、$\mathcal A$ は全ての弧になる。すると $S$ も全ての弧に正の重みを持つ。$S$ の補集合（これも区間）が $D_h$ の点を内側に二つ含むと、その間の弧に $S$ が触れられないので、補集合が正の重みを持つ弧は高々二つである。$S'$ は補集合に含まれるので、4の「四つ以上」に反する。$\square$
- **補題から3へ.** 状態が区切りをまたぐ（内側に $D_h$ の点を含む）とき、その状態は一つの弧に含まれないので、補題により、ほかのどの状態とも分布が違う。したがって、「区切りをまたがない状態のどの二つも、同じ弧に入らない」なら、全ての状態の、長さ $h$ の未来の分布は互いに違う。有限の $h$ で分布が違えば、全未来の分布も違う。
  - $\alpha$ が無理数のとき。未来の区切りは円周で稠密なので、十分長い $h$ をとれば、正の長さを持つどの状態も区切りをまたぐ。
  - $\alpha=p_\alpha/q_\alpha$ のとき。$t$ が連続する $q_\alpha$ 個の値を動くと、$-tp_\alpha$ は $q_\alpha$ を法として全ての値を通るので、区切りは格子 $\frac1{q_\alpha}\mathbb Z\cup(\frac12+\frac1{q_\alpha}\mathbb Z)$ の全部の点になる。状態の境界（$t<n$ の区切り）はこの格子の点なので、状態は格子の区画の和集合である。$h\ge\max(q_\alpha,2)$ とすると、二つ以上の区画を含む状態は区切りをまたぎ、区画一つだけの状態は、それぞれ違う弧（弧は区画と一致する）に入る。
- **土台の定理.** Roteの定理（語の種類が $2n$）、三距離定理、causal state が最小の十分統計量であること（Shalizi–Crutchfield）。
- **確かめる check.** `state_count_matches`、`interval_length_kinds_at_most_three`、`future_partition_separates_states`（補題の条件を、厳密に並べた区切りで確かめ、全ての状態を分ける最小の $h\in\{2,4,8,\dots,65536\}$ を `minimality.horizon` に出す。無理数で $n>160$ のときは計算しない）、`future_laws_brute_force_agrees`（$n\le21$ かつ `horizon` が1024以下のとき、状態ごとの未来の分布そのものを全列挙し、`horizon` の $h$ では全ての組で違い、$h\ge4$ なら $h/2$ では同じ分布の組があることを確かめる）。
- **境界.** 状態の数は到達可能な列の数と同じで、圧縮ではない。$(B,H)$ は、列を別の形に書いたものである。次の一回だけなら、もっと粗い区分で足りる。無理数の $\alpha$ で「全ての状態が、ある有限の $h$ で分かれる」ことは上の証明により成り立つが、その $h$ を計算で確かめるのは、$n\le160$ の条件だけである。

#### R5 — 次の一回のriskと、基準との比較（N4）

- **仮定.** R0、R2。$n\ge1$。
- **結論.**
  1. 次に反転する確率は、$v\ge\beta$ なら0、$u\ge1-\beta$ なら1、それ以外は $\dfrac{\beta-v}{1-u-v}$。$\pi_{B,u,v}$ は、$B=0$ ならこの値、$B=1$ なら1からこの値を引いたもの。
  2. $R(\mathrm{face})=\beta(1-\beta)$、$R_{\log}(\mathrm{face})=h_2(\beta)$。
  3. $\tau_n$ が、$0$、$1$、$\tau_1..\tau_{n-1}$ のどれとも違うとき、両隣までの距離を $a,b$ として $R_H(n)=\dfrac{ab}{a+b}$、$R_{\log,H}(n)=(a+b)\,h_2\!\left(\dfrac{a}{a+b}\right)$。どれかと一致するときは0。
  4. $R_H(n)$ は $n$ について増えない。無理数なら $R_H(n)>0$ で $R_H(n)\to0$。有理数なら $n\ge q_\beta$ で $R_H(n)=0$。
  5. $R_H(n)<R(\mathrm{face})$ となるのは、$n\ge2$ のとき、かつそのときに限る。
  6. $n\ge m_\beta+2$ なら $R(\mathrm{run})=\beta\,\theta(1-\theta)$。$R_H(n)<R(\mathrm{run})$ となるのは、$\theta\ne0$ かつ $n\ge2m_\beta+1$ のとき、かつそのときに限る。
  7. $k\le n$ なら $R(\mathrm{markov}_k)=R_H(k)$。無理数ではどの $k$ でも正で、各 $k$ について、十分大きい $n$ で $R_H(n)<R(\mathrm{markov}_k)$。
- **証明.**
  - 1: 次の反転は $f_n=\lfloor\psi_{n-1}+\beta\rfloor=1$、つまり $\psi_{n-1}\ge1-\beta$ である。$\psi_{n-1}$ は $[u,1-v)$ 上で一様（R2 の3）なので、反転の確率は $[\max(u,1-\beta),\ 1-v)$ の長さを $1-u-v$ で割った値で、三つの場合に分かれる（$u+v<1$ なので、$v\ge\beta$ と $u\ge1-\beta$ は同時には起きない）。$x_n=B$ か $1-B$ かは、反転の有無で決まる。
  - 2: $B$ は $\psi$ と独立で（R0）、$\psi_{n-1}$ は $[0,1)$ 上で一様なので、$B$ だけを知ったときの反転の確率は $\beta$ である。
  - 3: 列のもとで、$x_n=(x_0+F_n)\bmod2$、$F_n=\lfloor n\beta\rfloor+e_n$、$e_n=\mathbf 1\{\psi\ge\tau_n\}$（R2 の2）。列は $x_0$ と $\psi$ の区間を決めるので、$\tau_n$ が区間の内側に無ければ $x_n$ は決まり、riskへの寄与は0である。区間の境界は $0$、$1$ と $\tau_1..\tau_{n-1}$ なので、$\tau_n$ がそのどれとも違えば、$\tau_n$ はちょうど一つの区間 $[\lambda_-,\lambda_+)$ の内側にある。$a=\tau_n-\lambda_-$、$b=\lambda_+-\tau_n$ とすると、その区間を持つ二つの列（$x_0=0,1$）は合わせて確率 $a+b$ で、$\pi(1-\pi)=ab/(a+b)^2$。よって $R_H(n)=ab/(a+b)$。log riskも同じ区分から出る。
  - 4: 列 $(x_t)$ は定常である（$\Phi$ が一様なら $\Phi+\alpha$ も一様）。$R_H(n)$ は、$(x_1..x_n)$ から $x_{n+1}$ を予測するriskに等しく、$(x_1..x_n)$ は $(x_0..x_n)$ の関数なので、P0 から $R_H(n+1)\le R_H(n)$。無理数なら、$\tau_n$ は $0$、$1$、$\tau_j$（$j<n$）のどれとも違うので $R_H(n)>0$。$ab/(a+b)\le(a+b)/4$ で、軌道 $\mathrm{frac}(-j\beta)$ は稠密なので区間の最大の長さは0へ向かい、$R_H(n)\to0$。有理数で $n\ge q_\beta$ なら、$\tau_n$ は $1$（$n=q_\beta$）か $\tau_{n-q_\beta}$ と一致し、$R_H(n)=0$。
  - 5: $R_H(1)=\beta(1-\beta)=R(\mathrm{face})$（3で $a=1-\beta$、$b=\beta$）。$R_H(2)$ を計算する。$\beta<\frac12$ なら $\tau_2=1-2\beta\in(0,\tau_1)$ で $R_H(2)=\beta(1-2\beta)/(1-\beta)$、これが $\beta(1-\beta)$ より小さいことは $\beta^2>0$ と同値。$\beta=\frac12$ なら $\tau_2=1$ で $R_H(2)=0$。$\beta>\frac12$ なら $\tau_2=2-2\beta\in(\tau_1,1)$ で $R_H(2)=(1-\beta)(2\beta-1)/\beta$、これが $\beta(1-\beta)$ より小さいことは $(1-\beta)^2>0$ と同値。よって $R_H(2)<R(\mathrm{face})$ で、4から $n\ge2$ の全てで $R_H(n)<R(\mathrm{face})$。$n=1$ では等しい。
  - 6: 現在の水位 $y=\psi_{n-1}$ の座標で考える。
    - (a) $y$ は $[0,1)$ 上で一様で、$B$ と独立である。
    - (b) 時刻 $t$ の反転は $\psi_t<\beta$ と同値である（$\psi_{t-1}\ge1-\beta$ なら $\psi_t=\psi_{t-1}+\beta-1<\beta$、そうでなければ $\psi_t=\psi_{t-1}+\beta\ge\beta$）。$i$ 歩前の水位は $\psi_{n-1-i}=\mathrm{frac}(y-i\beta)$ である。$i=0,1,2,\dots$ とさかのぼるとき、$y-i\beta$ が初めて $\beta$ 未満になるのは $i=\lfloor y/\beta\rfloor$ で、それまでの値は $[\beta,1)$ にある。したがって、最後の反転は $\lfloor y/\beta\rfloor$ 歩前の時刻で、それが観測した範囲（時刻1以降）にあれば、連の長さは $\lfloor y/\beta\rfloor+1$ である。よって、連の長さが $\rho\le n-1$ であることは $y\in[(\rho-1)\beta,\ \rho\beta)$ と同値で、連の長さが $n$（観測した範囲に反転が無い）であることは $y\ge(n-1)\beta$ と同値である。
    - (c) $1-\beta=(m_\beta-1+\theta)\beta$ なので、次の反転は $y\ge(m_\beta-1+\theta)\beta$ と同値である。
    - (d) したがって、連の長さが $m_\beta-1$ 以下の区分では反転の確率は0、$m_\beta+1$ の区分（$\theta\ne0$ のときだけ現れ、$y\in[m_\beta\beta,1)$）では1、$m_\beta$ の区分 $J=[(m_\beta-1)\beta,\ m_\beta\beta)\cap[0,1)$ では $1-\theta$ である。$n\ge m_\beta+2$ なら、連の長さが $n$ の区分は空で、$J$ の確率は $\beta$ なので、$R(\mathrm{run})=\beta\,\theta(1-\theta)$。
    - (e) 列の全体が作る区分の境界は、$y$ の座標で $\mathrm{frac}(i\beta)$（$0\le i\le n-1$）である。$\psi$ の座標の境界 $0$ と $\tau_j$ が、$y=\mathrm{frac}(\psi+(n-1)\beta)$ によって $\mathrm{frac}((n-1)\beta)$ と $\mathrm{frac}((n-1-j)\beta)$ へ移るからである。
    - (f) 連の長さの区分のうち、列の全体を見ることで予測が変わり得るのは、反転の確率が0でも1でもなく、しかも列の区分の境界で分かれる区分だけである（P0）。連の長さが $n$ の区分 $[(n-1)\beta,1)$ は、確率が正のとき $(n-1)\beta<1$ で、境界 $\mathrm{frac}(i\beta)=i\beta$（$i\le n-1$）はどれもこの区分の内側に入らない。よって、この区分は分かれない。連の長さが $m_\beta$ の区分 $J$ は、$\theta=0$ なら反転の確率が1で、変わらない。$\theta\ne0$ とする。$i\le m_\beta$ の境界は $\beta$ の整数倍で、$J$ の内側に入らない。$i=m_\beta+j$（$1\le j\le m_\beta$）の境界は $\mathrm{frac}(i\beta)=(j-\theta)\beta$ で、連の長さが $j$ の区分の内側にある。$J$ の内側に入るのは $i=2m_\beta$ のときだけである。$n\le2m_\beta$ なら $i\le2m_\beta-1$ なので $J$ は分かれず、$R_H(n)=R(\mathrm{run})$。$n\ge2m_\beta+1$ なら、$J$ は点 $(m_\beta-\theta)\beta$ で分かれる。この点より左の部分での反転の確率は $\max(0,1-2\theta)/(1-\theta)$ で、$\theta\ne0$ なら $1-\theta$ と違う。左の部分を作る列の区分のうち少なくとも一つで、予測が連の長さの基準と違うので、P0 から $R_H(n)<R(\mathrm{run})$。$\theta=\frac12$ では、分かれ目が反転の境目と重なり、左右の予測は0と1になる。
  - 7: 定常性から、直近 $k$ 個から $x_n$ を予測するriskは、$(x_0..x_{k-1})$ から $x_k$ を予測するrisk $R_H(k)$ に等しい。後半は4による。$\square$
- **土台の定理.** R2 と同じ。7の背景として、直近の有限個から測る不確かさが極限に届かない過程があること（Crutchfield–Feldman）。
- **確かめる check.** `flip_formula_matches`、`face_risk_closed_form`、`full_history_risk_closed_form`、`full_history_risk_nonincreasing`、`strict_over_face_matches_theorem`、`run_risk_closed_form`（$n\ge m_\beta+2$ のとき）、`strict_over_run_matches_theorem`、`markov_risk_matches_shorter_history`。
- **境界.** 6により、$1/\beta$ が整数の族（周期ネックレスの族を含む）では、連の長さの基準に対する改善は0である。$n\le2m_\beta$ でも0である。個数の基準との比較は、条件ごとの厳密な値として報告するだけで、一般の命題にしない。

#### R6 — V の冗長さ

- **仮定.** R2。
- **結論.** $V_n$ は観測した列の関数で、列は $(B,C)$ から復元できる。したがって $R(B,V,C)=R(B,C)=R_H(n)$、$I(x_n;V\mid B,C)=0$。
- **証明.** R2 の4により、$(B,C)$ が作る区分は、列の全体が作る区分と同じである。$V$ を足しても区分は変わらない。$\square$
- **土台の定理.** P0。
- **確かめる check.** `state_risk_equals_full_history`。$R(B,V)$ と、$(B,V)$ の後で $C$ が足す差は、条件ごとの厳密な値として報告する（5節）。
- **境界.** $V$ は N1（選択収束）を担う観測量で、収束する頻度を有限の時点で数えた量である。予測の改善を担うのは $C$ である。$V$ と $C$ の両方が必要な形は、無理数の回転数については示さない（9節）。

#### R7 — 負の対照（回転コイン族の特徴）

- **仮定.** $x_0,x_1,\dots$ は独立な公平コイン。特徴は、3.1節の定義どおりに、任意の二値列に対して計算する（族に入らない列は、$C_n$ が $\mathrm{invalid}$ という一つの値になる）。
- **結論.** 観測した列のどの関数 $G$ についても $P(x_n=1\mid G)=\frac12$、$R(G)=\frac14$、log riskは1 bitで、どの特徴を足しても改善は0である。
- **証明.** $x_n$ は $(x_0..x_{n-1})$ と独立で、$G$ はその関数だからである。$\square$
- **土台の定理.** 無し（独立性だけを使う）。
- **確かめる check.** `all_prefixes_kept`、`every_bucket_exactly_half`、`every_risk_is_quarter`（6節）。
- **境界.** 独立なコインの次の一回を $\frac12$ より良く当てるとは主張しない。区分のどこかで確率が $\frac12$ からずれたら、支持ではなく、特徴が $x_n$ を見ている実装の誤りとして扱う。

#### R8 — 列の全体を使う予測を上回らない

- **仮定.** R0。
- **結論.** 観測した列のどの関数 $G$ についても $R(G)\ge R_H(n)$。$(B,C)$ では等号。
- **証明.** P0 と R6。$\square$
- **土台の定理.** P0。
- **確かめる check.** `no_predictor_beats_full_history`。
- **境界.** 改善は、情報を落とした基準に対するものだけである。$(u,v)$ も $H$ も、列の全体と同じ予測を与える別の書き方（連の長さの列など）と同点である。

### 3.4 帯つき一様コイン族

#### U0 — 法則の形

- **仮定.** 3.1節の定義（組を同時に一様に選ぶ）。
- **結論.** 列 $s$ の確率は $(K+1-\text{振れ幅})_+$ に比例する（振れ幅は $\max_jW_j-\min_jW_j$、$0\le j\le T$）。組の総数は $\sum_\ell N_T(\ell)$。表と裏を入れ替え、帯を上下に返す対称性があり、$P(x_n=1)=\frac12$、$\pi_{u,v}+\pi_{v,u}=1$。
- **証明.** 列 $s$ と両立する $a$ は、$-\min_jW_j\le a\le K-\max_jW_j$ を満たす整数で、$W_0=0$ からこの範囲は $[0,K]$ に入り、個数は $(K+1-\text{振れ幅})_+$ である。組の総数は、$a$ ごとの歩みの数 $N_T(a)$ の和である。写像 $(a,s)\mapsto(K-a,-s)$ は、水位を $K-\ell_j$ に写す $\Omega_{K,T}$ の全単射で、全てのコインを反転させ、$(u,v)$ を $(v,u)$ に写す。一様分布はこの写像で不変なので、$P(x_n=1)=P(x_n=0)$、$\pi_{u,v}=1-\pi_{v,u}$。$\square$
- **土台の定理.** 無し（数え上げ）。
- **確かめる check.** `omega_size_matches_transfer_count`、`sequence_weight_is_K_plus_1_minus_range`（どちらも、全ての組 $(a,s)$ を並べる `omega` の条件で）、`reflection_symmetry`。
- **境界.** 振れ幅が小さい列ほど出やすい。これは、入れた制約（帯）の帰結である。

#### U1 — 水位の事後分布と十分性

- **仮定.** $1\le n\le T-1$、$r=T-n$。
- **結論.** 現在の水位 $\ell_n$ の事後分布は、$\{u,\dots,K-v\}$ の上で $N_r(\ell)$ に比例する。全未来の分布は $(u,v)$ だけで決まる。次の一回は、$Z=\sum_{\ell=u}^{K-v}N_r(\ell)$ として
  $$\pi_{u,v}=\frac{\sum_{\ell=u}^{K-v}N_{r-1}(\ell+1)}{Z}=\frac12+\frac{G_{r-1}(v)-G_{r-1}(u)}{2Z}.$$
- **証明.** 組を同時に一様に選ぶので、観測した列のもとでの条件付き分布は、その列で始まる組の上の一様分布である。列と両立する $a$ は $[-\min_{j\le n}W_j,\ K-\max_{j\le n}W_j]$ の整数で、そのとき $\ell_n=a+W_n$ は $\{u,\dots,K-v\}$ を動く（L0）。$\ell_n=\ell$ である組の数は、残りの歩みの数 $N_r(\ell)$ である。よって事後分布は $N_r(\ell)$ に比例する。$\ell_n$ を決めると、残りの歩みは、$\ell_n$ から始めて帯にとどまる歩みの上で一様で、過去に依らない。したがって全未来の分布は $(u,v)$ だけで決まる。次が上がる組の数は $\sum_\ell N_{r-1}(\ell+1)$ である。二つ目の式を示す。$A=\sum_{\ell=u}^{K-v}N_{r-1}(\ell+1)$、$A'=\sum_{\ell=u}^{K-v}N_{r-1}(\ell-1)$ とおくと、漸化式から $A+A'=Z$ で、和の打ち消しから $A-A'=N_{r-1}(K-v)+N_{r-1}(K-v+1)-N_{r-1}(u-1)-N_{r-1}(u)$。帯を上下に返す対称性 $N_j(\ell)=N_j(K-\ell)$ により、前の二項は $G_{r-1}(v)$ で、後の二項は $G_{r-1}(u)$ である。$\pi_{u,v}=A/Z=\frac12+(A-A')/(2Z)$。$\square$
- **土台の定理.** 制約つきの歩みの数え上げ（上の漸化式だけを使う）。背景として、偏差の累積が有界な符号（Pierobon）と、CUSUMの統計量（$u$ と同じ形）。
- **確かめる check.** `prefix_weights_match_brute_force`（`omega` の条件で、全ての組から数えた列ごとの重みと、$N_r$ で数えた重みの一致）、`uv_prediction_equals_history_prediction`、`uv_closed_form_matches`。
- **境界.** $a$ を先に一様に選び、その後で列を選ぶ二段階の法則では、$a$ ごとの組の数 $N_T(a)$ が違うので、この事後分布は成り立たず、$(u,v)$ は十分にならない。

#### U2 — 最小性

- **仮定.** $r\ge K$。
- **結論.** 違う $(u,v)$ は違う未来の分布を与える。到達可能な $(u,v)$ の数は $(K+1)(K+2)/2-1$ 以下。
- **証明.** 状態 $(u,v)$ のもとで、$\ell_n$ は $\{u,\dots,K-v\}$ の全ての値を正の確率でとる。未来の最初の $j$ 回（$j\le r$）が全て上がる確率が正であるのは、$u+j\le K$、つまり $j\le K-u$ のとき、かつそのときに限る（$K\ge1$ なので、帯の中のどの水位からも、残りの歩みを帯の中で続けることができる）。$r\ge K\ge K-u$ なので、未来の分布から $K-u$ が読める。最初の $j$ 回が全て下がるほうから、同じく $K-v$ が読める。数については、$u,v\ge0$、$u+v\le K$ で、$n\ge1$ なら $(u,v)\ne(0,0)$ である。$\square$
- **土台の定理.** causal state が最小の十分統計量であること（Shalizi–Crutchfield）。
- **確かめる check.** `state_count_within_bound`、`minimality_when_horizon_ge_K`（$K\le r\le16$ のとき、状態ごとの全未来の分布を厳密に計算し、種類の数が状態の数と同じであることを確かめる）、`future_law_matches_brute_force`（`omega` かつ $r\le16$ のとき、U1 の事後分布から作った未来の分布が、全ての組から直接作った分布と一致する）。
- **境界.** $r<K$ では、違う $(u,v)$ が同じ未来の分布を持つ場合がある（例: $(K,T,n)=(3,5,4)$ では、状態は9個、未来の分布は7種類）。その場合も十分性は成り立つが、最小とは書かない。回転コイン族では状態が列と一対一だったが、帯つき族では、登録した $K\ge2$ の条件の全てで、状態の数は列の数より真に少ない（5.4節の表）。

#### U3 — 個数だけの基準に対する狭義の改善

- **仮定.** $T\ge n+1$。
- **結論.** $R(u,v)<R(\mathrm{count})$ となるのは、（$K\ge2$ かつ $n\ge2$）または（$K=1$ かつ $n$ が偶数）のとき、かつそのときに限る。それ以外（$K=1$ で $n$ が奇数、または $n=1$）では等しい。
- **証明.** 個数は $(u,v)$ の関数ではなく、逆も成り立たないので、P0 を「個数」と「列の全体」の組に使い、U4 で $R(u,v)=R_H(n)$ に置き換える。差が正であるのは、同じ個数を持ち、予測の違う二つの列（どちらも正の確率）があるとき、かつそのときに限る。
  - $n$ が偶数のとき。上下を交互に並べた列 $(+,-)^{n/2}$ と $(-,+)^{n/2}$ は、表の数がどちらも $n/2$ で、振れ幅は1なので $K\ge1$ で出る。$(u,v)$ は $(0,1)$ と $(1,0)$。U1 の式から $\pi_{0,1}-\frac12=\frac{G_{r-1}(1)-G_{r-1}(0)}{2Z}=\frac{N_{r-1}(1)}{2Z}>0$（$r=1$ でも $N_0(1)=1$）で、U0 から $\pi_{1,0}<\frac12$。
  - $n$ が3以上の奇数で $K\ge2$ のとき。$(+,-)^{(n-1)/2}(+)$ と $(+)(+,-)^{(n-1)/2}$ は、表の数がどちらも $(n+1)/2$ で、振れ幅は1と2なので $K\ge2$ で出る。$(u,v)$ は $(1,0)$ と $(1,1)$ で、予測は $\frac12$ 未満と $\frac12$。
  - $K=1$ で $n$ が奇数のとき。水位は0と1を交互にとるので、出る列は、上がる歩みから始まる交互の列と、下がる歩みから始まる交互の列の二つだけで、表の数は $(n+1)/2$ と $(n-1)/2$。個数が列を決めるので、等しい。
  - $n=1$ のとき。個数が列を決めるので、等しい。$\square$
- **土台の定理.** P0、U1。
- **確かめる check.** `strict_over_count_matches_theorem`。
- **境界.** 個数と現在の面、現在の面と連の長さ、直近 $k$ 個との比較は、条件ごとの厳密な値として報告するだけで、一般の命題にしない。

#### U4 — 列の全体を使う予測と一致し、上回らない

- **仮定.** U1。
- **結論.** $R(u,v)=R_H(n)$。観測した列のどの関数 $G$ についても $R(G)\ge R_H(n)$。
- **証明.** U1 により、どの列でも、列の全体を使う予測は $\pi_{u,v}$ に等しい。後半は P0。$\square$
- **土台の定理.** P0、U1。
- **確かめる check.** `uv_risk_equals_full_history`、`no_predictor_beats_full_history`。
- **境界.** 改善は、情報を落とした基準に対するものだけである。

#### U5 — 負の対照（帯つき族の特徴）

- **仮定.** $x_0,x_1,\dots$ は独立な公平コイン。$(u,v)$ は、振れ幅が $K$ を超える列にもそのままの値を与える（切り詰めない。$K$ は使わない）。
- **結論.** R7 と同じ。どの特徴を足しても、次の一回の確率は $\frac12$、Brier riskは $\frac14$ である。
- **証明.** R7 と同じ。$\square$
- **土台の定理.** 無し（独立性だけを使う）。
- **確かめる check.** `all_prefixes_kept`、`every_bucket_exactly_half`、`every_risk_is_quarter`。
- **境界.** R7 と同じ。

#### U6 — 帯が広い極限

- **仮定.** $K\ge T$。
- **結論.** どの列の後でも $\lvert\pi_{\mathrm{full\_history}}-\frac12\rvert\le\dfrac{T}{2(2K+2-T)}$。したがって $0\le\frac14-R_H(n)\le\dfrac{T^2}{4(2K+2-T)^2}$ で、$K\to\infty$ で改善は0へ向かう。
- **証明.** $K\ge T$ なら、長さ $T$ の全ての列が出て、重み $K+1-\text{振れ幅}$ は $[K+1-T,\ K+1]$ に入る。観測した列を、次が表の続き方と裏の続き方に分けると、続き方の数は同数（$2^{r-1}$ ずつ）である。重みの和を $w_1,w_0$ とすると、どちらも $2^{r-1}[K+1-T,\ K+1]$ に入り、$\lvert\pi-\frac12\rvert=\frac{\lvert w_1-w_0\rvert}{2(w_1+w_0)}\le\frac{(K+1)-(K+1-T)}{2\,((K+1)+(K+1-T))}$。後半は $\frac14-R_H(n)=E[(\pi-\frac12)^2]$ による。$\square$
- **土台の定理.** 無し（数え上げ）。
- **確かめる check.** `wide_band_bound`（$K\ge T$ のとき、重みが正の全ての列で不等式を確かめる）。
- **境界.** $K$ を大きくすると、帯つき族は独立な公平コインに近づき、特徴の価値は消える。

## 4. 統合形の六項目との対応

`harness/EVALUATION.md` の「ナッツ予想の統合形を証明済みとする合格条件」の各項目に、回転コイン族（無理数の回転数）の命題を対応づける。判定は設計の時点の見込みで、確定するのは、Reviewerの評価と本人の判断の後である。この文書は、確定した判定を書かない。

| 項目 | 対応する命題 | 見込み | 但し書き |
| --- | --- | --- | --- |
| 1 選択収束 | R1、R1b。$V_n$ は収束する頻度を有限の時点で数えた量 | 満たす | 規則は時刻だけで決まる等差数列に限る。過去の結果を見て選ぶ規則では頻度は $\frac12$ にとどまらない（連の長さが $m_\beta+1$ になった直後を選べば、必ず反転する）。全ての計算可能な選び方に耐えるランダムさは主張しない。無理数の極限は引用した定理（講義録の再掲）に依り、計算で確かめるのは R1b の有限の不等式だけである |
| 2 公平構造予測 | R2（主な道）、R3（補題）、R5 | **部分的** | $C$ は、法則が全ての窓について保証する公平さ（balance）から導く。Necklace Splitting の定理（公平な分割の存在）からは導かない。定理の公平な二分割との対応は $\alpha=1/(4k)$ の場合だけである（R3） |
| 3 最小予測状態 | R4、R6 | **条件つき**で満たす | 十分性と最小性は証明する。ただし、状態は到達可能な列と一対一で（$2n$ 個）、圧縮ではない。項目の「全履歴を一意に符号化するだけでは不合格」に当たるかは、Reviewerと本人の判断に残す。証明済みの周期ネックレス形と同じ形の主張である |
| 4 一般未来情報抽出 | R5 | 満たす | 族は $\alpha$ で連続に変わる。現在の面の基準に対しては全ての $\alpha$、$n\ge2$ で狭義。連の長さの基準に対しては $n\ge2m_\beta+1$ で狭義（無理数の回転数では $\theta\ne0$ である）。$V$ は冗長で、差を担うのは $C$ である |
| 5 IIDで0、列の全体を超えない | R7、R8 | 満たす | — |
| 6 独立の導出と実装、複数の条件、未調整holdout | 8節の手続き | 実行で確かめる | 結果は、この文書には書かない |

満たせない項目は項目2である（定理からの導出という文言どおりには満たさない）。項目3は、判断が要る項目である。回転コイン族について統合形をどう判定するかは、この二つに依る。

帯つき一様コイン族は、六項目の対象にしない。この族が答えるのは、基準ノートの物差し、つまり、観測した列から作る特徴（偏差から作る $(u,v)$）が、結果の前に決めた基準予測を上回り、別の条件でも再現するか、である。選択収束（N1）は主張しない。$K=1$ では列が上下の交互になり、偶数の時刻だけを選ぶと頻度が0か1になるので、等差数列の規則一般では成り立たない。

N1–N4 との対応は次のとおりである。

| 命題 | 回転コイン族で証明した対象 | 境界 |
| --- | --- | --- |
| N1 | 等差数列の規則で選んだ部分列の頻度の収束（R1）と、有限の保証（R1b） | 時刻だけで決まる規則に限る。$V$ は選択収束を担うが、$(B,C)$ の後では予測に何も足さない |
| N2 | 法則が保証する公平さから導いた $C$ が、水位の区間を決める（R2）。$\alpha=1/(4k)$ では、証明済みの切断指紋と式で結ばれる（R3） | Necklace Splitting の定理からの導出ではない |
| N3 | $(B,C)$ は全未来の分布に十分で、最小である（R4）。$V$ を足しても変わらない（R6） | 状態は列と一対一で、圧縮ではない |
| N4 | $R(B,C)=R_H(n)<R(\mathrm{face})$（$n\ge2$）。連の長さと直近 $k$ 個の基準との比較（R5） | 列の全体を使う予測との差は0（R8）。独立なコインでは0（R7） |

## 5. 基準ごとのrisk

値は、登録した条件を実装Aで計算した結果（[`results/band_nuts_theorem_exact.json`](../results/band_nuts_theorem_exact.json)）から写した。分数と $\sqrt d$ を含む式は厳密な値である。小数は、artifact の `meta.display` にある表示用の値で、Brier riskは厳密な値を小数10桁に四捨五入したもの、log risk（bits）は浮動小数点で計算したものである。小数は証拠にも照合にも使わない。厳密な値が長い条件は、artifact の `results` の `predictors.<基準>.brier` にある。

読み方の決まり:

- 「差が0の基準」は、その基準のriskが $R(B,C)$（帯つき族では $R(u,v)$）と厳密に等しい基準である。勝てない基準と、等しくなる基準を省かない。
- 主張する比較は、命題で条件を示したものだけである（回転: `face`、`run`、`markov_k`、`full_history`。帯: `count`、`full_history`）。それ以外は、値を報告するだけである。
- 今回の改善は、個数や直近の値のような集計の基準に対するものである。観測した列の全体を正しい法則のもとで使う予測に対しては、差は0である。

### 5.1 回転コイン族、無理数の回転数

条件と、導かれる量。

| 条件 | 区分 | $\alpha$ | $\beta$ | $m_\beta$ | $\theta$ | 状態の数 | 区間の長さの種類 | 状態を分ける未来の長さ |
| --- | --- | --- | --- | ---: | --- | ---: | ---: | ---: |
| `rot-alg:d=5:a=3/2:b=-1/2:n=13` | 探索 | $\frac{3}{2} - \frac{1}{2}\sqrt{5}$ | $3 - \sqrt{5}$ | 1 | $-\frac{1}{4} + \frac{1}{4}\sqrt{5}$ | 26 | 2 | 16 |
| `rot-alg:d=5:a=3/2:b=-1/2:n=34` | 探索 | $\frac{3}{2} - \frac{1}{2}\sqrt{5}$ | $3 - \sqrt{5}$ | 1 | $-\frac{1}{4} + \frac{1}{4}\sqrt{5}$ | 68 | 3 | 32 |
| `rot-alg:d=2:a=-1:b=1:n=34` | 探索 | $-1 + \sqrt{2}$ | $-2 + 2\sqrt{2}$ | 1 | $-\frac{1}{2} + \frac{1}{2}\sqrt{2}$ | 68 | 3 | 32 |
| `rot-irr:d=2:c=4:n=34` | 探索 | $-\frac{1}{4} + \frac{1}{4}\sqrt{2}$ | $-\frac{1}{2} + \frac{1}{2}\sqrt{2}$ | 4 | $-2 + 2\sqrt{2}$ | 68 | 3 | 32 |
| `rot-irr:d=5:c=2:n=5` | validation | $-1 + \frac{1}{2}\sqrt{5}$ | $-2 + \sqrt{5}$ | 4 | $-2 + \sqrt{5}$ | 10 | 2 | 4 |
| `rot-irr:d=5:c=2:n=21` | validation | $-1 + \frac{1}{2}\sqrt{5}$ | $-2 + \sqrt{5}$ | 4 | $-2 + \sqrt{5}$ | 42 | 2 | 32 |
| `rot-irr:d=5:c=2:n=55` | validation | $-1 + \frac{1}{2}\sqrt{5}$ | $-2 + \sqrt{5}$ | 4 | $-2 + \sqrt{5}$ | 110 | 2 | 64 |
| `rot-irr:d=5:c=2:n=144` | validation | $-1 + \frac{1}{2}\sqrt{5}$ | $-2 + \sqrt{5}$ | 4 | $-2 + \sqrt{5}$ | 288 | 3 | 128 |
| `rot-irr:d=2:c=3:n=5` | validation | $-\frac{1}{3} + \frac{1}{3}\sqrt{2}$ | $-\frac{2}{3} + \frac{2}{3}\sqrt{2}$ | 3 | $-\frac{3}{2} + \frac{3}{2}\sqrt{2}$ | 10 | 3 | 4 |
| `rot-irr:d=2:c=3:n=21` | validation | $-\frac{1}{3} + \frac{1}{3}\sqrt{2}$ | $-\frac{2}{3} + \frac{2}{3}\sqrt{2}$ | 3 | $-\frac{3}{2} + \frac{3}{2}\sqrt{2}$ | 42 | 3 | 32 |
| `rot-irr:d=2:c=3:n=55` | validation | $-\frac{1}{3} + \frac{1}{3}\sqrt{2}$ | $-\frac{2}{3} + \frac{2}{3}\sqrt{2}$ | 3 | $-\frac{3}{2} + \frac{3}{2}\sqrt{2}$ | 110 | 3 | 32 |
| `rot-irr:d=2:c=3:n=144` | validation | $-\frac{1}{3} + \frac{1}{3}\sqrt{2}$ | $-\frac{2}{3} + \frac{2}{3}\sqrt{2}$ | 3 | $-\frac{3}{2} + \frac{3}{2}\sqrt{2}$ | 288 | 3 | 256 |
| `rot-irr:d=7:c=2:n=5` | validation | $-1 + \frac{1}{2}\sqrt{7}$ | $-2 + \sqrt{7}$ | 1 | $-\frac{1}{3} + \frac{1}{3}\sqrt{7}$ | 10 | 2 | 4 |
| `rot-irr:d=7:c=2:n=21` | validation | $-1 + \frac{1}{2}\sqrt{7}$ | $-2 + \sqrt{7}$ | 1 | $-\frac{1}{3} + \frac{1}{3}\sqrt{7}$ | 42 | 3 | 32 |
| `rot-irr:d=7:c=2:n=55` | validation | $-1 + \frac{1}{2}\sqrt{7}$ | $-2 + \sqrt{7}$ | 1 | $-\frac{1}{3} + \frac{1}{3}\sqrt{7}$ | 110 | 3 | 64 |
| `rot-irr:d=7:c=2:n=144` | validation | $-1 + \frac{1}{2}\sqrt{7}$ | $-2 + \sqrt{7}$ | 1 | $-\frac{1}{3} + \frac{1}{3}\sqrt{7}$ | 288 | 3 | 256 |
| `rot-irr:d=6:c=5:n=5` | validation | $-\frac{2}{5} + \frac{1}{5}\sqrt{6}$ | $-\frac{4}{5} + \frac{2}{5}\sqrt{6}$ | 5 | $-\frac{5}{2} + \frac{5}{4}\sqrt{6}$ | 10 | 2 | 4 |
| `rot-irr:d=6:c=5:n=21` | validation | $-\frac{2}{5} + \frac{1}{5}\sqrt{6}$ | $-\frac{4}{5} + \frac{2}{5}\sqrt{6}$ | 5 | $-\frac{5}{2} + \frac{5}{4}\sqrt{6}$ | 42 | 3 | 16 |
| `rot-irr:d=6:c=5:n=55` | validation | $-\frac{2}{5} + \frac{1}{5}\sqrt{6}$ | $-\frac{4}{5} + \frac{2}{5}\sqrt{6}$ | 5 | $-\frac{5}{2} + \frac{5}{4}\sqrt{6}$ | 110 | 3 | 64 |
| `rot-irr:d=6:c=5:n=144` | validation | $-\frac{2}{5} + \frac{1}{5}\sqrt{6}$ | $-\frac{4}{5} + \frac{2}{5}\sqrt{6}$ | 5 | $-\frac{5}{2} + \frac{5}{4}\sqrt{6}$ | 288 | 3 | 128 |
| `rot-irr:d=14:c=2:n=5` | validation | $-\frac{3}{2} + \frac{1}{2}\sqrt{14}$ | $-3 + \sqrt{14}$ | 1 | $-\frac{2}{5} + \frac{1}{5}\sqrt{14}$ | 10 | 3 | 4 |
| `rot-irr:d=14:c=2:n=21` | validation | $-\frac{3}{2} + \frac{1}{2}\sqrt{14}$ | $-3 + \sqrt{14}$ | 1 | $-\frac{2}{5} + \frac{1}{5}\sqrt{14}$ | 42 | 3 | 32 |
| `rot-irr:d=14:c=2:n=55` | validation | $-\frac{3}{2} + \frac{1}{2}\sqrt{14}$ | $-3 + \sqrt{14}$ | 1 | $-\frac{2}{5} + \frac{1}{5}\sqrt{14}$ | 110 | 3 | 32 |
| `rot-irr:d=14:c=2:n=144` | validation | $-\frac{3}{2} + \frac{1}{2}\sqrt{14}$ | $-3 + \sqrt{14}$ | 1 | $-\frac{2}{5} + \frac{1}{5}\sqrt{14}$ | 288 | 3 | 128 |

厳密な値。$R(\mathrm{run})$ は定義からの全列挙の値で、$n\ge m_\beta+2$ の条件では閉じた式 $\beta\theta(1-\theta)$ に一致する（`run_risk_closed_form`）。

| 条件 | $R(\mathrm{face})=\beta(1-\beta)$ | $R(\mathrm{run})$ | $R_H(n)=R(B,C)$ | 差が0の基準 |
| --- | --- | --- | --- | --- |
| `rot-alg:d=5:a=3/2:b=-1/2:n=13` | $-11 + 5\sqrt{5}$ | $-\frac{15}{4} + \frac{7}{4}\sqrt{5}$ | $13 - \frac{29}{5}\sqrt{5}$ | 無し |
| `rot-alg:d=5:a=3/2:b=-1/2:n=34` | $-11 + 5\sqrt{5}$ | $-\frac{15}{4} + \frac{7}{4}\sqrt{5}$ | $-199 + 89\sqrt{5}$ | 無し |
| `rot-alg:d=2:a=-1:b=1:n=34` | $-14 + 10\sqrt{2}$ | $\frac{13}{2} - \frac{9}{2}\sqrt{2}$ | $\frac{150}{7} - \frac{106}{7}\sqrt{2}$ | 無し |
| `rot-irr:d=2:c=4:n=34` | $-\frac{5}{4} + \sqrt{2}$ | $17 - 12\sqrt{2}$ | $99 - 70\sqrt{2}$ | 無し |
| `rot-irr:d=5:c=2:n=5` | $-11 + 5\sqrt{5}$ | $47 - 21\sqrt{5}$ | $47 - 21\sqrt{5}$ | `count_face`、`run`、`markov_5`、`BV` |
| `rot-irr:d=5:c=2:n=21` | $-11 + 5\sqrt{5}$ | $47 - 21\sqrt{5}$ | $-199 + 89\sqrt{5}$ | 無し |
| `rot-irr:d=5:c=2:n=55` | $-11 + 5\sqrt{5}$ | $47 - 21\sqrt{5}$ | $-55 + \frac{123}{5}\sqrt{5}$ | 無し |
| `rot-irr:d=5:c=2:n=144` | $-11 + 5\sqrt{5}$ | $47 - 21\sqrt{5}$ | $843 - 377\sqrt{5}$ | 無し |
| `rot-irr:d=2:c=3:n=5` | $-2 + \frac{14}{9}\sqrt{2}$ | $\frac{27}{2} - \frac{19}{2}\sqrt{2}$ | $\frac{27}{2} - \frac{19}{2}\sqrt{2}$ | `count_face`、`run`、`markov_5`、`BV` |
| `rot-irr:d=2:c=3:n=21` | $-2 + \frac{14}{9}\sqrt{2}$ | $\frac{27}{2} - \frac{19}{2}\sqrt{2}$ | $-\frac{53}{2} + \frac{75}{4}\sqrt{2}$ | 無し |
| `rot-irr:d=2:c=3:n=55` | $-2 + \frac{14}{9}\sqrt{2}$ | $\frac{27}{2} - \frac{19}{2}\sqrt{2}$ | $-\frac{214}{3} + \frac{454}{9}\sqrt{2}$ | 無し |
| `rot-irr:d=2:c=3:n=144` | $-2 + \frac{14}{9}\sqrt{2}$ | $\frac{27}{2} - \frac{19}{2}\sqrt{2}$ | $\frac{915}{2} - \frac{647}{2}\sqrt{2}$ | 無し |
| `rot-irr:d=7:c=2:n=5` | $-13 + 5\sqrt{7}$ | $\frac{19}{3} - \frac{7}{3}\sqrt{7}$ | $\frac{61}{3} - \frac{23}{3}\sqrt{7}$ | `markov_5` |
| `rot-irr:d=7:c=2:n=21` | $-13 + 5\sqrt{7}$ | $\frac{19}{3} - \frac{7}{3}\sqrt{7}$ | $-209 + 79\sqrt{7}$ | 無し |
| `rot-irr:d=7:c=2:n=55` | $-13 + 5\sqrt{7}$ | $\frac{19}{3} - \frac{7}{3}\sqrt{7}$ | $-\frac{463}{2} + \frac{175}{2}\sqrt{7}$ | 無し |
| `rot-irr:d=7:c=2:n=144` | $-13 + 5\sqrt{7}$ | $\frac{19}{3} - \frac{7}{3}\sqrt{7}$ | $\frac{1225}{6} - \frac{463}{6}\sqrt{7}$ | 無し |
| `rot-irr:d=6:c=5:n=5` | $-\frac{12}{5} + \frac{26}{25}\sqrt{6}$ | $-\frac{20}{19} + \frac{26}{57}\sqrt{6}$ | $-\frac{20}{19} + \frac{26}{57}\sqrt{6}$ | `count_face`、`run`、`markov_5`、`BV` |
| `rot-irr:d=6:c=5:n=21` | $-\frac{12}{5} + \frac{26}{25}\sqrt{6}$ | $\frac{65}{2} - \frac{53}{4}\sqrt{6}$ | $\frac{3534}{115} - \frac{1442}{115}\sqrt{6}$ | 無し |
| `rot-irr:d=6:c=5:n=55` | $-\frac{12}{5} + \frac{26}{25}\sqrt{6}$ | $\frac{65}{2} - \frac{53}{4}\sqrt{6}$ | $-\frac{347}{2} + \frac{425}{6}\sqrt{6}$ | 無し |
| `rot-irr:d=6:c=5:n=144` | $-\frac{12}{5} + \frac{26}{25}\sqrt{6}$ | $\frac{65}{2} - \frac{53}{4}\sqrt{6}$ | $-\frac{1212}{5} + \frac{2474}{25}\sqrt{6}$ | 無し |
| `rot-irr:d=14:c=2:n=5` | $-26 + 7\sqrt{14}$ | $\frac{42}{5} - \frac{11}{5}\sqrt{14}$ | $-43 + \frac{23}{2}\sqrt{14}$ | `markov_5`、`BV` |
| `rot-irr:d=14:c=2:n=21` | $-26 + 7\sqrt{14}$ | $\frac{42}{5} - \frac{11}{5}\sqrt{14}$ | $19 - \frac{71}{14}\sqrt{14}$ | 無し |
| `rot-irr:d=14:c=2:n=55` | $-26 + 7\sqrt{14}$ | $\frac{42}{5} - \frac{11}{5}\sqrt{14}$ | $-782 + 209\sqrt{14}$ | 無し |
| `rot-irr:d=14:c=2:n=144` | $-26 + 7\sqrt{14}$ | $\frac{42}{5} - \frac{11}{5}\sqrt{14}$ | $-1289 + \frac{689}{2}\sqrt{14}$ | 無し |

Brier risk（表示用の小数）。

| 条件 | `none` | `face` | `count` | `count_face` | `run` | `BV` | `BC`=`BVC`=`full_history` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `rot-alg:d=5:a=3/2:b=-1/2:n=13` | 0.2500000000 | 0.1803398875 | 0.2483173873 | 0.1796454498 | 0.1631189606 | 0.0588337100 | 0.0308057305 |
| `rot-alg:d=5:a=3/2:b=-1/2:n=34` | 0.2500000000 | 0.1803398875 | 0.2498065350 | 0.1802967228 | 0.1631189606 | 0.1801826887 | 0.0100499975 |
| `rot-alg:d=2:a=-1:b=1:n=34` | 0.2500000000 | 0.1421356237 | 0.2499878487 | 0.1345856687 | 0.1360389693 | 0.0659135726 | 0.0133374841 |
| `rot-irr:d=2:c=4:n=34` | 0.2500000000 | 0.1642135624 | 0.2162927810 | 0.0694957019 | 0.0294372515 | 0.0506928974 | 0.0050506339 |
| `rot-irr:d=5:c=2:n=5` | 0.2500000000 | 0.1803398875 | 0.1671842700 | 0.0425724725 | 0.0425724725 | 0.0425724725 | 0.0425724725 |
| `rot-irr:d=5:c=2:n=21` | 0.2500000000 | 0.1803398875 | 0.2313251166 | 0.0905653575 | 0.0425724725 | 0.0905653575 | 0.0100499975 |
| `rot-irr:d=5:c=2:n=55` | 0.2500000000 | 0.1803398875 | 0.2332937791 | 0.1248347094 | 0.0425724725 | 0.1248347094 | 0.0072722465 |
| `rot-irr:d=5:c=2:n=144` | 0.2500000000 | 0.1803398875 | 0.2493098622 | 0.1800862131 | 0.0425724725 | 0.1800330374 | 0.0023724826 |
| `rot-irr:d=2:c=3:n=5` | 0.2500000000 | 0.1998877637 | 0.1267573754 | 0.0649711575 | 0.0649711575 | 0.0649711575 | 0.0649711575 |
| `rot-irr:d=2:c=3:n=21` | 0.2500000000 | 0.1998877637 | 0.1815852282 | 0.1512030853 | 0.0649711575 | 0.1177930179 | 0.0165042945 |
| `rot-irr:d=2:c=3:n=55` | 0.2500000000 | 0.1998877637 | 0.1824621710 | 0.1057390736 | 0.0649711575 | 0.0909109680 | 0.0058841464 |
| `rot-irr:d=2:c=3:n=144` | 0.2500000000 | 0.1998877637 | 0.2171852333 | 0.1771844378 | 0.0649711575 | 0.1714176687 | 0.0019125723 |
| `rot-irr:d=7:c=2:n=5` | 0.2500000000 | 0.2287565553 | 0.1382258486 | 0.1369659582 | 0.1599136075 | 0.1369659582 | 0.0492399485 |
| `rot-irr:d=7:c=2:n=21` | 0.2500000000 | 0.2287565553 | 0.2031395176 | 0.1764179814 | 0.1599136075 | 0.0775233688 | 0.0143535741 |
| `rot-irr:d=7:c=2:n=55` | 0.2500000000 | 0.2287565553 | 0.1969062904 | 0.1680111090 | 0.1599136075 | 0.1148316436 | 0.0032397182 |
| `rot-irr:d=7:c=2:n=144` | 0.2500000000 | 0.2287565553 | 0.2254869031 | 0.2099563007 | 0.1599136075 | 0.1356103816 | 0.0028571628 |
| `rot-irr:d=6:c=5:n=5` | 0.2500000000 | 0.1474693325 | 0.2444754289 | 0.0646795318 | 0.0646795318 | 0.0646795318 | 0.0646795318 |
| `rot-irr:d=6:c=5:n=21` | 0.2500000000 | 0.1474693325 | 0.1459106521 | 0.0829079289 | 0.0442609081 | 0.0763056865 | 0.0159633992 |
| `rot-irr:d=6:c=5:n=55` | 0.2500000000 | 0.1474693325 | 0.2210562069 | 0.1336644260 | 0.0442609081 | 0.0973835964 | 0.0055234471 |
| `rot-irr:d=6:c=5:n=144` | 0.2500000000 | 0.1474693325 | 0.2279835270 | 0.1367023392 | 0.0442609081 | 0.1290381140 | 0.0015049458 |
| `rot-irr:d=14:c=2:n=5` | 0.2500000000 | 0.1916017074 | 0.2036788102 | 0.1513190690 | 0.1683537491 | 0.0290599479 | 0.0290599479 |
| `rot-irr:d=14:c=2:n=21` | 0.2500000000 | 0.1916017074 | 0.2156704717 | 0.1775035590 | 0.1683537491 | 0.0613168137 | 0.0244518242 |
| `rot-irr:d=14:c=2:n=55` | 0.2500000000 | 0.1916017074 | 0.2143633012 | 0.1905855275 | 0.1683537491 | 0.1905396952 | 0.0063938358 |
| `rot-irr:d=14:c=2:n=144` | 0.2500000000 | 0.1916017074 | 0.2180451062 | 0.1890423272 | 0.1683537491 | 0.1193059486 | 0.0009697436 |

| 条件 | `markov_1` | `markov_2` | `markov_3` | `markov_5` | `markov_8` | `BC` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `rot-alg:d=5:a=3/2:b=-1/2:n=13` | 0.1803398875 | 0.1631189606 | 0.1304951685 | 0.0425724725 | 0.0425724725 | 0.0308057305 |
| `rot-alg:d=5:a=3/2:b=-1/2:n=34` | 0.1803398875 | 0.1631189606 | 0.1304951685 | 0.0425724725 | 0.0425724725 | 0.0100499975 |
| `rot-alg:d=2:a=-1:b=1:n=34` | 0.1421356237 | 0.1360389693 | 0.1267573754 | 0.0777365539 | 0.0243866176 | 0.0133374841 |
| `rot-irr:d=2:c=4:n=34` | 0.1642135624 | 0.1530096874 | 0.1338834765 | 0.0294372515 | 0.0294372515 | 0.0050506339 |
| `rot-irr:d=5:c=2:n=5` | 0.1803398875 | 0.1631189606 | 0.1304951685 | 0.0425724725 | — | 0.0425724725 |
| `rot-irr:d=5:c=2:n=21` | 0.1803398875 | 0.1631189606 | 0.1304951685 | 0.0425724725 | 0.0425724725 | 0.0100499975 |
| `rot-irr:d=5:c=2:n=55` | 0.1803398875 | 0.1631189606 | 0.1304951685 | 0.0425724725 | 0.0425724725 | 0.0072722465 |
| `rot-irr:d=5:c=2:n=144` | 0.1803398875 | 0.1631189606 | 0.1304951685 | 0.0425724725 | 0.0425724725 | 0.0023724826 |
| `rot-irr:d=2:c=3:n=5` | 0.1998877637 | 0.1707976102 | 0.1058229337 | 0.0649711575 | — | 0.0649711575 |
| `rot-irr:d=2:c=3:n=21` | 0.1998877637 | 0.1707976102 | 0.1058229337 | 0.0649711575 | 0.0408369298 | 0.0165042945 |
| `rot-irr:d=2:c=3:n=55` | 0.1998877637 | 0.1707976102 | 0.1058229337 | 0.0649711575 | 0.0408369298 | 0.0058841464 |
| `rot-irr:d=2:c=3:n=144` | 0.1998877637 | 0.1707976102 | 0.1058229337 | 0.0649711575 | 0.0408369298 | 0.0019125723 |
| `rot-irr:d=7:c=2:n=5` | 0.2287565553 | 0.1599136075 | 0.0516322109 | 0.0492399485 | — | 0.0492399485 |
| `rot-irr:d=7:c=2:n=21` | 0.2287565553 | 0.1599136075 | 0.0516322109 | 0.0492399485 | 0.0455353299 | 0.0143535741 |
| `rot-irr:d=7:c=2:n=55` | 0.2287565553 | 0.1599136075 | 0.0516322109 | 0.0492399485 | 0.0455353299 | 0.0032397182 |
| `rot-irr:d=7:c=2:n=144` | 0.2287565553 | 0.1599136075 | 0.0516322109 | 0.0492399485 | 0.0455353299 | 0.0028571628 |
| `rot-irr:d=6:c=5:n=5` | 0.1474693325 | 0.1403830674 | 0.1293178359 | 0.0646795318 | — | 0.0646795318 |
| `rot-irr:d=6:c=5:n=21` | 0.1474693325 | 0.1403830674 | 0.1293178359 | 0.0646795318 | 0.0442609081 | 0.0159633992 |
| `rot-irr:d=6:c=5:n=55` | 0.1474693325 | 0.1403830674 | 0.1293178359 | 0.0646795318 | 0.0442609081 | 0.0055234471 |
| `rot-irr:d=6:c=5:n=144` | 0.1474693325 | 0.1403830674 | 0.1293178359 | 0.0646795318 | 0.0442609081 | 0.0015049458 |
| `rot-irr:d=14:c=2:n=5` | 0.1916017074 | 0.1683537491 | 0.1202526779 | 0.0290599479 | — | 0.0290599479 |
| `rot-irr:d=14:c=2:n=21` | 0.1916017074 | 0.1683537491 | 0.1202526779 | 0.0290599479 | 0.0284205643 | 0.0244518242 |
| `rot-irr:d=14:c=2:n=55` | 0.1916017074 | 0.1683537491 | 0.1202526779 | 0.0290599479 | 0.0284205643 | 0.0063938358 |
| `rot-irr:d=14:c=2:n=144` | 0.1916017074 | 0.1683537491 | 0.1202526779 | 0.0290599479 | 0.0284205643 | 0.0009697436 |

除去比較（表示用の小数）。$R(B)$ は `face` のriskである。

| 条件 | $R(B)-R(B,V)$ | $R(B)-R(B,C)$ | $R(B,V)-R(B,V,C)$ | $R(B,C)-R(B,V,C)$ |
| --- | ---: | ---: | ---: | ---: |
| `rot-alg:d=5:a=3/2:b=-1/2:n=13` | 0.1215061775 | 0.1495341570 | 0.0280279795 | 0.0000000000 |
| `rot-alg:d=5:a=3/2:b=-1/2:n=34` | 0.0001571988 | 0.1702898900 | 0.1701326912 | 0.0000000000 |
| `rot-alg:d=2:a=-1:b=1:n=34` | 0.0762220512 | 0.1287981397 | 0.0525760885 | 0.0000000000 |
| `rot-irr:d=2:c=4:n=34` | 0.1135206650 | 0.1591629285 | 0.0456422635 | 0.0000000000 |
| `rot-irr:d=5:c=2:n=5` | 0.1377674150 | 0.1377674150 | 0.0000000000 | 0.0000000000 |
| `rot-irr:d=5:c=2:n=21` | 0.0897745300 | 0.1702898900 | 0.0805153600 | 0.0000000000 |
| `rot-irr:d=5:c=2:n=55` | 0.0555051781 | 0.1730676410 | 0.1175624629 | 0.0000000000 |
| `rot-irr:d=5:c=2:n=144` | 0.0003068501 | 0.1779674049 | 0.1776605548 | 0.0000000000 |
| `rot-irr:d=2:c=3:n=5` | 0.1349166062 | 0.1349166062 | 0.0000000000 | 0.0000000000 |
| `rot-irr:d=2:c=3:n=21` | 0.0820947457 | 0.1833834692 | 0.1012887235 | 0.0000000000 |
| `rot-irr:d=2:c=3:n=55` | 0.1089767957 | 0.1940036173 | 0.0850268216 | 0.0000000000 |
| `rot-irr:d=2:c=3:n=144` | 0.0284700950 | 0.1979751914 | 0.1695050964 | 0.0000000000 |
| `rot-irr:d=7:c=2:n=5` | 0.0917905971 | 0.1795166068 | 0.0877260097 | 0.0000000000 |
| `rot-irr:d=7:c=2:n=21` | 0.1512331865 | 0.2144029812 | 0.0631697947 | 0.0000000000 |
| `rot-irr:d=7:c=2:n=55` | 0.1139249117 | 0.2255168372 | 0.1115919254 | 0.0000000000 |
| `rot-irr:d=7:c=2:n=144` | 0.0931461737 | 0.2258993925 | 0.1327532187 | 0.0000000000 |
| `rot-irr:d=6:c=5:n=5` | 0.0827898007 | 0.0827898007 | 0.0000000000 | 0.0000000000 |
| `rot-irr:d=6:c=5:n=21` | 0.0711636460 | 0.1315059333 | 0.0603422873 | 0.0000000000 |
| `rot-irr:d=6:c=5:n=55` | 0.0500857361 | 0.1419458854 | 0.0918601493 | 0.0000000000 |
| `rot-irr:d=6:c=5:n=144` | 0.0184312185 | 0.1459643867 | 0.1275331682 | 0.0000000000 |
| `rot-irr:d=14:c=2:n=5` | 0.1625417595 | 0.1625417595 | 0.0000000000 | 0.0000000000 |
| `rot-irr:d=14:c=2:n=21` | 0.1302848937 | 0.1671498832 | 0.0368649895 | 0.0000000000 |
| `rot-irr:d=14:c=2:n=55` | 0.0010620122 | 0.1852078717 | 0.1841458594 | 0.0000000000 |
| `rot-irr:d=14:c=2:n=144` | 0.0722957589 | 0.1906319638 | 0.1183362049 | 0.0000000000 |

- $R(B)-R(B,C)$ が、$C$ が現在の面の後で足す分である（R5）。
- $R(B,C)-R(B,V,C)$ は、どの条件でも厳密に0である（R6）。$V$ は冗長である。
- $R(B)-R(B,V)$ と $R(B,V)-R(B,V,C)$ は、条件ごとの値である。$R(B,V)$ は $n$ について単調でなく、現在の面だけの基準とほぼ同じになる条件もある。$V$ の寄与を一般の傾向として書かない。

log risk（bits、表示用の小数）。

| 条件 | `none` | `face` | `count` | `run` | `markov_8` | `BV` | `BC` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `rot-alg:d=5:a=3/2:b=-1/2:n=13` | 1.000000 | 0.788440 | 0.995140 | 0.681454 | 0.186125 | 0.235539 | 0.123608 |
| `rot-alg:d=5:a=3/2:b=-1/2:n=34` | 1.000000 | 0.788440 | 0.999441 | 0.681454 | 0.186125 | 0.787813 | 0.043938 |
| `rot-alg:d=2:a=-1:b=1:n=34` | 1.000000 | 0.661290 | 0.999965 | 0.609653 | 0.113459 | 0.284468 | 0.053481 |
| `rot-irr:d=2:c=4:n=34` | 1.000000 | 0.735916 | 0.875959 | 0.136958 | 0.136958 | 0.203950 | 0.023498 |
| `rot-irr:d=5:c=2:n=5` | 1.000000 | 0.788440 | 0.719386 | 0.186125 | — | 0.186125 | 0.186125 |
| `rot-irr:d=5:c=2:n=21` | 1.000000 | 0.788440 | 0.944410 | 0.186125 | 0.186125 | 0.372389 | 0.043938 |
| `rot-irr:d=5:c=2:n=55` | 1.000000 | 0.788440 | 0.949583 | 0.186125 | 0.186125 | 0.530009 | 0.029180 |
| `rot-irr:d=5:c=2:n=144` | 1.000000 | 0.788440 | 0.998005 | 0.186125 | 0.186125 | 0.787232 | 0.010372 |
| `rot-irr:d=2:c=3:n=5` | 1.000000 | 0.850141 | 0.544242 | 0.264297 | — | 0.264297 | 0.264297 |
| `rot-irr:d=2:c=3:n=21` | 1.000000 | 0.850141 | 0.758435 | 0.264297 | 0.165591 | 0.492089 | 0.066290 |
| `rot-irr:d=2:c=3:n=55` | 1.000000 | 0.850141 | 0.758618 | 0.264297 | 0.165591 | 0.371443 | 0.025026 |
| `rot-irr:d=2:c=3:n=144` | 1.000000 | 0.850141 | 0.889852 | 0.264297 | 0.165591 | 0.730690 | 0.007780 |
| `rot-irr:d=7:c=2:n=5` | 1.000000 | 0.937805 | 0.591742 | 0.641346 | — | 0.587009 | 0.219035 |
| `rot-irr:d=7:c=2:n=21` | 1.000000 | 0.937805 | 0.819495 | 0.641346 | 0.193884 | 0.311098 | 0.058844 |
| `rot-irr:d=7:c=2:n=55` | 1.000000 | 0.937805 | 0.807685 | 0.641346 | 0.193884 | 0.486487 | 0.014976 |
| `rot-irr:d=7:c=2:n=144` | 1.000000 | 0.937805 | 0.919656 | 0.641346 | 0.193884 | 0.571907 | 0.012165 |
| `rot-irr:d=6:c=5:n=5` | 1.000000 | 0.679630 | 0.983844 | 0.264660 | — | 0.264660 | 0.264660 |
| `rot-irr:d=6:c=5:n=21` | 1.000000 | 0.679630 | 0.589805 | 0.177805 | 0.177805 | 0.346849 | 0.067643 |
| `rot-irr:d=6:c=5:n=55` | 1.000000 | 0.679630 | 0.895866 | 0.177805 | 0.177805 | 0.442939 | 0.022136 |
| `rot-irr:d=6:c=5:n=144` | 1.000000 | 0.679630 | 0.919222 | 0.177805 | 0.177805 | 0.577523 | 0.006936 |
| `rot-irr:d=14:c=2:n=5` | 1.000000 | 0.824235 | 0.853979 | 0.691647 | — | 0.143422 | 0.143422 |
| `rot-irr:d=14:c=2:n=21` | 1.000000 | 0.824235 | 0.872862 | 0.691647 | 0.136254 | 0.248830 | 0.104572 |
| `rot-irr:d=14:c=2:n=55` | 1.000000 | 0.824235 | 0.893139 | 0.691647 | 0.136254 | 0.820205 | 0.027505 |
| `rot-irr:d=14:c=2:n=144` | 1.000000 | 0.824235 | 0.901767 | 0.691647 | 0.136254 | 0.499133 | 0.004786 |

表から読めること（主張は命題の範囲に限る）:

- 個数の基準は、現在の面の基準より弱い条件も、強い条件もある（表の24件のうち、個数の基準のriskのほうが大きいのは15件、小さいのは9件）。個数に勝つことを成果として強調しない。
- 連の長さの基準とは、$n\le2m_\beta$ の条件で同点になる（R5 の6）。
- 直近 $k$ 個の基準のriskは $n$ に依らず $R_H(k)$ で、$n=5$ の条件では直近5個が列の全体と同点になる。
- 選択収束の有限の保証（R1b）。登録した無理数の回転数は8種類で、法 $s=1,2,3,4$ の良い分母（$q\le64$）は延べ210個ある。全ての最初の位置にわたる $\lvert2S-q\rvert$ の最大は、1が115個、2が69個、3が26個で、3を超えるものは無い。

### 5.2 回転コイン族、有理数の回転数（validation）

分母が偶数の四つ（$q_\alpha=20,18,22,40$）と、分母が奇数の二つ（$q_\alpha=7,9$。境界の例）である。「一巡の表の数」は、法 $s=1,2,3,4$ の規則について、全ての最初の位置にわたる一巡 $L$ 個の中の表の数の種類である。$L$ が奇数になる規則では、値が二つになり、頻度は $\frac12$ に収束しない（R1）。

| 条件 | $q_\beta$ | 状態の数 | $R(\mathrm{face})$ | $R(\mathrm{run})$ | $R_H(n)$ | `count`（表示用） | `BV`（表示用） | 差が0の基準 | 一巡の表の数（$s=1,2,3,4$） |
| --- | ---: | ---: | --- | --- | --- | ---: | ---: | --- | --- |
| `rot-rat:p=7:q=20:n=9` | 10 | 18 | $\frac{21}{100}$ | $\frac{6}{35}$ | $\frac{1}{20}$ | 0.2500000000 | 0.1666666667 | `markov_8` | {10} {5} {10} {2,3} |
| `rot-rat:p=7:q=20:n=10` | 10 | 20 | $\frac{21}{100}$ | $\frac{6}{35}$ | $0$ | 0.1950000000 | 0.0500000000 | 無し | {10} {5} {10} {2,3} |
| `rot-rat:p=7:q=20:n=20` | 10 | 20 | $\frac{21}{100}$ | $\frac{6}{35}$ | $0$ | 0.2500000000 | 0.2100000000 | 無し | {10} {5} {10} {2,3} |
| `rot-rat:p=7:q=20:n=23` | 10 | 20 | $\frac{21}{100}$ | $\frac{6}{35}$ | $0$ | 0.2400000000 | 0.0750000000 | 無し | {10} {5} {10} {2,3} |
| `rot-rat:p=5:q=18:n=8` | 9 | 16 | $\frac{20}{81}$ | $\frac{4}{45}$ | $\frac{1}{18}$ | 0.2500000000 | 0.1333333333 | `markov_8` | {9} {4,5} {3} {4,5} |
| `rot-rat:p=5:q=18:n=9` | 9 | 18 | $\frac{20}{81}$ | $\frac{4}{45}$ | $0$ | 0.1587301587 | 0.1333333333 | 無し | {9} {4,5} {3} {4,5} |
| `rot-rat:p=5:q=18:n=18` | 9 | 18 | $\frac{20}{81}$ | $\frac{4}{45}$ | $0$ | 0.2500000000 | 0.2444444444 | 無し | {9} {4,5} {3} {4,5} |
| `rot-rat:p=5:q=18:n=21` | 9 | 18 | $\frac{20}{81}$ | $\frac{4}{45}$ | $0$ | 0.1728395062 | 0.0555555556 | 無し | {9} {4,5} {3} {4,5} |
| `rot-rat:p=9:q=22:n=10` | 11 | 20 | $\frac{18}{121}$ | $\frac{14}{99}$ | $\frac{1}{22}$ | 0.2500000000 | 0.0681818182 | `markov_8` | {11} {5,6} {11} {5,6} |
| `rot-rat:p=9:q=22:n=11` | 11 | 22 | $\frac{18}{121}$ | $\frac{14}{99}$ | $0$ | 0.1704545455 | 0.1333333333 | 無し | {11} {5,6} {11} {5,6} |
| `rot-rat:p=9:q=22:n=22` | 11 | 22 | $\frac{18}{121}$ | $\frac{14}{99}$ | $0$ | 0.2500000000 | 0.1484848485 | 無し | {11} {5,6} {11} {5,6} |
| `rot-rat:p=9:q=22:n=25` | 11 | 22 | $\frac{18}{121}$ | $\frac{14}{99}$ | $0$ | 0.2314049587 | 0.1363636364 | 無し | {11} {5,6} {11} {5,6} |
| `rot-rat:p=11:q=40:n=19` | 20 | 38 | $\frac{99}{400}$ | $\frac{9}{110}$ | $\frac{1}{40}$ | 0.2500000000 | 0.2450000000 | 無し | {20} {10} {20} {5} |
| `rot-rat:p=11:q=40:n=20` | 20 | 40 | $\frac{99}{400}$ | $\frac{9}{110}$ | $0$ | 0.1800000000 | 0.1200000000 | 無し | {20} {10} {20} {5} |
| `rot-rat:p=11:q=40:n=40` | 20 | 40 | $\frac{99}{400}$ | $\frac{9}{110}$ | $0$ | 0.2500000000 | 0.2475000000 | 無し | {20} {10} {20} {5} |
| `rot-rat:p=11:q=40:n=43` | 20 | 40 | $\frac{99}{400}$ | $\frac{9}{110}$ | $0$ | 0.1600000000 | 0.0777777778 | 無し | {20} {10} {20} {5} |
| `rot-rat:p=3:q=7:n=6` | 7 | 12 | $\frac{6}{49}$ | $\frac{5}{42}$ | $\frac{1}{14}$ | 0.1428571429 | 0.0714285714 | `BV` | {3,4} {3,4} {3,4} {3,4} |
| `rot-rat:p=3:q=7:n=7` | 7 | 14 | $\frac{6}{49}$ | $\frac{5}{42}$ | $0$ | 0.2448979592 | 0.0000000000 | `BV` | {3,4} {3,4} {3,4} {3,4} |
| `rot-rat:p=3:q=7:n=9` | 7 | 14 | $\frac{6}{49}$ | $\frac{5}{42}$ | $0$ | 0.1904761905 | 0.0000000000 | `markov_8`、`BV` | {3,4} {3,4} {3,4} {3,4} |
| `rot-rat:p=4:q=9:n=8` | 9 | 16 | $\frac{8}{81}$ | $\frac{7}{72}$ | $\frac{1}{18}$ | 0.1388888889 | 0.0555555556 | `markov_8`、`BV` | {4,5} {4,5} {1,2} {4,5} |
| `rot-rat:p=4:q=9:n=9` | 9 | 18 | $\frac{8}{81}$ | $\frac{7}{72}$ | $0$ | 0.2469135802 | 0.0000000000 | `BV` | {4,5} {4,5} {1,2} {4,5} |
| `rot-rat:p=4:q=9:n=11` | 9 | 18 | $\frac{8}{81}$ | $\frac{7}{72}$ | $0$ | 0.2083333333 | 0.0000000000 | `BV` | {4,5} {4,5} {1,2} {4,5} |

### 5.3 周期ネックレスの族（$\alpha=1/(4k)$、$n=4k$）

証明済みの周期ネックレス形の値を、全ての条件で再現した（`cyclic_reproduction` は12件とも `true`）。連の長さの基準は、この族ではriskが0で、特徴を足しても改善は0である。

| 条件 | 区分 | $n=4k$ | 状態の数 | $R(\mathrm{face})$ | $R(B,V)$ | $R(\mathrm{run})$ | $R_H(n)$ | `cyclic_fingerprint_correspondence` | `cyclic_synergy_reproduction` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `rot-cyc:k=1` | 探索 | 4 | 4 | $\frac{1}{4}$ | $\frac{1}{4}$ | $0$ | $0$ | true | 適用しない |
| `rot-cyc:k=2` | 探索 | 8 | 8 | $\frac{3}{16}$ | $\frac{3}{16}$ | $0$ | $0$ | true | true |
| `rot-cyc:k=3` | 探索 | 12 | 12 | $\frac{5}{36}$ | $\frac{5}{36}$ | $0$ | $0$ | true | true |
| `rot-cyc:k=4` | 探索 | 16 | 16 | $\frac{7}{64}$ | $\frac{7}{64}$ | $0$ | $0$ | true | true |
| `rot-cyc:k=5` | 探索 | 20 | 20 | $\frac{9}{100}$ | $\frac{9}{100}$ | $0$ | $0$ | true | true |
| `rot-cyc:k=6` | 探索 | 24 | 24 | $\frac{11}{144}$ | $\frac{11}{144}$ | $0$ | $0$ | true | true |
| `rot-cyc:k=7` | 探索 | 28 | 28 | $\frac{13}{196}$ | $\frac{13}{196}$ | $0$ | $0$ | true | true |
| `rot-cyc:k=8` | 探索 | 32 | 32 | $\frac{15}{256}$ | $\frac{15}{256}$ | $0$ | $0$ | true | true |
| `rot-cyc:k=16` | validation | 64 | 64 | $\frac{31}{1024}$ | $\frac{31}{1024}$ | $0$ | $0$ | true | true |
| `rot-cyc:k=24` | validation | 96 | 96 | $\frac{47}{2304}$ | $\frac{47}{2304}$ | $0$ | $0$ | true | true |
| `rot-cyc:k=48` | validation | 192 | 192 | $\frac{95}{9216}$ | $\frac{95}{9216}$ | $0$ | $0$ | true | true |
| `rot-cyc:k=96` | validation | 384 | 384 | $\frac{191}{36864}$ | $\frac{191}{36864}$ | $0$ | $0$ | true | true |

### 5.4 帯つき一様コイン族

条件と、状態の数。$K\ge2$ の16件では、状態の数は列の数より真に少ない（$K=1$ の2件は、列も状態も二つである）。$r<K$ の条件のうち2件（$K=16$ と $K=30$）では、未来の分布の種類が状態の数より少ない（U2 の境界）。

| 条件 | 区分 | 組の数 | 列の数 | 状態の数 / 上限 | 未来の分布の種類 | $r$ | 差が0の基準 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| `band:K=3:T=16:n=8:omega` | 探索 | 8362 | 130 | 9 / 9 | 9 | 8 | `markov_8` |
| `band:K=4:T=20:n=10:prefix` | 探索 | 275562 | 668 | 14 / 14 | 14 | 10 | 無し |
| `band:K=6:T=24:n=12:prefix` | 探索 | 15877568 | 3596 | 27 / 27 | 27 | 12 | 無し |
| `band:K=12:T=30:n=12:prefix` | 探索 | 5642460446 | 4096 | 64 / 90 | 計算しない | 18 | 無し |
| `band:K=2:T=14:n=11:omega` | validation | 384 | 126 | 5 / 5 | 5 | 3 | 無し |
| `band:K=3:T=15:n=12:omega` | validation | 5168 | 1028 | 9 / 9 | 9 | 3 | 無し |
| `band:K=4:T=16:n=12:omega` | validation | 30618 | 2182 | 14 / 14 | 14 | 4 | 無し |
| `band:K=8:T=16:n=12:omega` | validation | 234250 | 4016 | 44 / 44 | 44 | 4 | 無し |
| `band:K=9:T=15:n=11:omega` | validation | 155010 | 2042 | 49 / 54 | 49 | 4 | 無し |
| `band:K=1:T=13:n=11:omega` | validation | 2 | 2 | 2 / 2 | 2 | 2 | `face`、`count`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8` |
| `band:K=1:T=14:n=12:omega` | validation | 2 | 2 | 2 / 2 | 2 | 2 | `face`、`count_face`、`run`、`markov_1`、`markov_2`、`markov_3`、`markov_5`、`markov_8` |
| `band:K=16:T=14:n=11:omega` | validation | 195384 | 2048 | 55 / 152 | 51 | 3 | 無し |
| `band:K=4:T=26:n=14:prefix` | validation | 7440174 | 7012 | 14 / 14 | 14 | 12 | 無し |
| `band:K=6:T=28:n=16:prefix` | validation | 185082496 | 49086 | 27 / 27 | 27 | 12 | 無し |
| `band:K=9:T=30:n=17:prefix` | validation | 2731617694 | 125760 | 54 / 54 | 54 | 13 | 無し |
| `band:K=3:T=30:n=15:prefix` | validation | 7049156 | 4656 | 9 / 9 | 9 | 15 | 無し |
| `band:K=11:T=29:n=13:prefix` | validation | 2382108386 | 8186 | 68 / 77 | 68 | 16 | 無し |
| `band:K=30:T=15:n=12:prefix` | validation | 842656 | 4096 | 64 / 495 | 57 | 3 | 無し |

Brier risk（表示用の小数）。

| 条件 | `none` | `face` | `count` | `count_face` | `run` | `uv`=`full_history` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `band:K=3:T=16:n=8:omega` | 0.2500000000 | 0.2248920399 | 0.2188337288 | 0.2081952081 | 0.2101977549 | 0.1862546877 |
| `band:K=4:T=20:n=10:prefix` | 0.2500000000 | 0.2358276644 | 0.2243778170 | 0.2193164492 | 0.2256867659 | 0.2050992413 |
| `band:K=6:T=24:n=12:prefix` | 0.2500000000 | 0.2456396050 | 0.2373843923 | 0.2358345602 | 0.2412694710 | 0.2304768478 |
| `band:K=12:T=30:n=12:prefix` | 0.2500000000 | 0.2495101518 | 0.2481142335 | 0.2479798510 | 0.2489097894 | 0.2475761308 |
| `band:K=2:T=14:n=11:omega` | 0.2500000000 | 0.2222222222 | 0.2222222222 | 0.2083333333 | 0.2000000000 | 0.1684027778 |
| `band:K=3:T=15:n=12:omega` | 0.2500000000 | 0.2267508315 | 0.2221362229 | 0.2119856946 | 0.2127745025 | 0.1838532984 |
| `band:K=4:T=16:n=12:omega` | 0.2500000000 | 0.2358276644 | 0.2242635051 | 0.2191850101 | 0.2256867659 | 0.2024668029 |
| `band:K=8:T=16:n=12:omega` | 0.2500000000 | 0.2482941425 | 0.2446410008 | 0.2440324699 | 0.2465432962 | 0.2424329614 |
| `band:K=9:T=15:n=11:omega` | 0.2500000000 | 0.2488742181 | 0.2466371338 | 0.2462553006 | 0.2477232300 | 0.2454288581 |
| `band:K=1:T=13:n=11:omega` | 0.2500000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 |
| `band:K=1:T=14:n=12:omega` | 0.2500000000 | 0.0000000000 | 0.2500000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 |
| `band:K=16:T=14:n=11:omega` | 0.2500000000 | 0.2498288631 | 0.2496147321 | 0.2495527450 | 0.2497066784 | 0.2494516983 |
| `band:K=4:T=26:n=14:prefix` | 0.2500000000 | 0.2358276644 | 0.2242254012 | 0.2191411592 | 0.2256867659 | 0.2004402950 |
| `band:K=6:T=28:n=16:prefix` | 0.2500000000 | 0.2456395405 | 0.2368232670 | 0.2352217740 | 0.2412689096 | 0.2277326650 |
| `band:K=9:T=30:n=17:prefix` | 0.2500000000 | 0.2487761362 | 0.2443143210 | 0.2438935201 | 0.2472607181 | 0.2418732761 |
| `band:K=3:T=30:n=15:prefix` | 0.2500000000 | 0.2249223954 | 0.2111456696 | 0.2034442615 | 0.2102021808 | 0.1756967966 |
| `band:K=11:T=29:n=13:prefix` | 0.2500000000 | 0.2493535627 | 0.2473078993 | 0.2471216338 | 0.2485401796 | 0.2464928607 |
| `band:K=30:T=15:n=12:prefix` | 0.2500000000 | 0.2499645665 | 0.2499249431 | 0.2499110607 | 0.2499419392 | 0.2498878847 |

| 条件 | `markov_1` | `markov_2` | `markov_3` | `markov_5` | `markov_8` | `uv` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `band:K=3:T=16:n=8:omega` | 0.2248920399 | 0.2131303253 | 0.2045994768 | 0.1937651681 | 0.1862546877 | 0.1862546877 |
| `band:K=4:T=20:n=10:prefix` | 0.2358276644 | 0.2291228070 | 0.2229336179 | 0.2150910196 | 0.2080854560 | 0.2050992413 |
| `band:K=6:T=24:n=12:prefix` | 0.2456396050 | 0.2429804186 | 0.2406262299 | 0.2370484164 | 0.2333184964 | 0.2304768478 |
| `band:K=12:T=30:n=12:prefix` | 0.2495101518 | 0.2491567650 | 0.2488478605 | 0.2483616277 | 0.2478693497 | 0.2475761308 |
| `band:K=2:T=14:n=11:omega` | 0.2222222222 | 0.2000000000 | 0.1944444444 | 0.1805555556 | 0.1708333333 | 0.1684027778 |
| `band:K=3:T=15:n=12:omega` | 0.2267508315 | 0.2160145536 | 0.2077786492 | 0.1974725995 | 0.1895702577 | 0.1838532984 |
| `band:K=4:T=16:n=12:omega` | 0.2358276644 | 0.2291228070 | 0.2229336179 | 0.2150910196 | 0.2080854560 | 0.2024668029 |
| `band:K=8:T=16:n=12:omega` | 0.2482941425 | 0.2472763100 | 0.2463959096 | 0.2450220736 | 0.2435341196 | 0.2424329614 |
| `band:K=9:T=15:n=11:omega` | 0.2488742181 | 0.2481926875 | 0.2476254091 | 0.2467608783 | 0.2458765705 | 0.2454288581 |
| `band:K=1:T=13:n=11:omega` | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 |
| `band:K=1:T=14:n=12:omega` | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 | 0.0000000000 |
| `band:K=16:T=14:n=11:omega` | 0.2498288631 | 0.2497368449 | 0.2496650976 | 0.2495684376 | 0.2494861391 | 0.2494516983 |
| `band:K=4:T=26:n=14:prefix` | 0.2358276644 | 0.2291228070 | 0.2229336179 | 0.2150910196 | 0.2080854560 | 0.2004402950 |
| `band:K=6:T=28:n=16:prefix` | 0.2456395405 | 0.2429798993 | 0.2406250129 | 0.2370425307 | 0.2332579220 | 0.2277326650 |
| `band:K=9:T=30:n=17:prefix` | 0.2487761362 | 0.2478860812 | 0.2471102012 | 0.2458246544 | 0.2443154687 | 0.2418732761 |
| `band:K=3:T=30:n=15:prefix` | 0.2249223954 | 0.2131438771 | 0.2046411723 | 0.1937887857 | 0.1853904515 | 0.1756967966 |
| `band:K=11:T=29:n=13:prefix` | 0.2493535627 | 0.2488779701 | 0.2484640310 | 0.2477935177 | 0.2470682069 | 0.2464928607 |
| `band:K=30:T=15:n=12:prefix` | 0.2499645665 | 0.2499466377 | 0.2499324300 | 0.2499136671 | 0.2498973516 | 0.2498878847 |

個数の基準との比較の厳密な値（値が短い条件だけ。ほかの条件の厳密な値は artifact にある）。

| 条件 | $R(\mathrm{count})$ | $R(u,v)=R_H(n)$ | 差 | 差の符号 |
| --- | --- | --- | --- | --- |
| `band:K=3:T=16:n=8:omega` | $\frac{81430}{372109}$ | $\frac{548911801}{2947103280}$ | $\frac{96013799}{2947103280}$ | 正 |
| `band:K=4:T=20:n=10:prefix` | $\frac{1145}{5103}$ | $\frac{146527}{714420}$ | $\frac{4591}{238140}$ | 正 |
| `band:K=2:T=14:n=11:omega` | $\frac{2}{9}$ | $\frac{97}{576}$ | $\frac{31}{576}$ | 正 |
| `band:K=3:T=15:n=12:omega` | $\frac{287}{1292}$ | $\frac{772}{4199}$ | $\frac{643}{16796}$ | 正 |
| `band:K=4:T=16:n=12:omega` | $\frac{13733}{61236}$ | $\frac{433939}{2143260}$ | $\frac{3893}{178605}$ | 正 |
| `band:K=1:T=13:n=11:omega` | $0$ | $0$ | $0$ | 0 |
| `band:K=1:T=14:n=12:omega` | $\frac{1}{4}$ | $0$ | $\frac{1}{4}$ | 正 |
| `band:K=4:T=26:n=14:prefix` | $\frac{10298}{45927}$ | $\frac{1288787}{6429780}$ | $\frac{152933}{6429780}$ | 正 |

log risk（bits、表示用の小数）。

| 条件 | `none` | `face` | `count` | `count_face` | `run` | `uv` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `band:K=3:T=16:n=8:omega` | 1.000000 | 0.926290 | 0.905342 | 0.871972 | 0.864045 | 0.771768 |
| `band:K=4:T=20:n=10:prefix` | 1.000000 | 0.958712 | 0.912189 | 0.896872 | 0.921186 | 0.843058 |
| `band:K=6:T=24:n=12:prefix` | 1.000000 | 0.987382 | 0.960189 | 0.955516 | 0.973530 | 0.937752 |
| `band:K=12:T=30:n=12:prefix` | 1.000000 | 0.998586 | 0.994523 | 0.994132 | 0.996834 | 0.992958 |
| `band:K=2:T=14:n=11:omega` | 1.000000 | 0.918296 | 0.918296 | 0.874185 | 0.809125 | 0.674530 |
| `band:K=3:T=15:n=12:omega` | 1.000000 | 0.931837 | 0.915864 | 0.884144 | 0.872438 | 0.752735 |
| `band:K=4:T=16:n=12:omega` | 1.000000 | 0.958712 | 0.911749 | 0.896373 | 0.921186 | 0.831816 |
| `band:K=8:T=16:n=12:omega` | 1.000000 | 0.995072 | 0.983736 | 0.981931 | 0.989792 | 0.976996 |
| `band:K=9:T=15:n=11:omega` | 1.000000 | 0.996749 | 0.990012 | 0.988890 | 0.993320 | 0.986430 |
| `band:K=1:T=13:n=11:omega` | 1.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |
| `band:K=1:T=14:n=12:omega` | 1.000000 | 0.000000 | 1.000000 | 0.000000 | 0.000000 | 0.000000 |
| `band:K=16:T=14:n=11:omega` | 1.000000 | 0.999506 | 0.998888 | 0.998709 | 0.999153 | 0.998417 |
| `band:K=4:T=26:n=14:prefix` | 1.000000 | 0.958712 | 0.911602 | 0.896206 | 0.921186 | 0.822884 |
| `band:K=6:T=28:n=16:prefix` | 1.000000 | 0.987382 | 0.958251 | 0.953406 | 0.973530 | 0.927810 |
| `band:K=9:T=30:n=17:prefix` | 1.000000 | 0.996466 | 0.982954 | 0.981700 | 0.991973 | 0.975496 |
| `band:K=3:T=30:n=15:prefix` | 1.000000 | 0.926380 | 0.858130 | 0.834746 | 0.864014 | 0.717383 |
| `band:K=11:T=29:n=13:prefix` | 1.000000 | 0.998134 | 0.992133 | 0.991589 | 0.995753 | 0.989747 |
| `band:K=30:T=15:n=12:prefix` | 1.000000 | 0.999898 | 0.999783 | 0.999743 | 0.999832 | 0.999676 |

表から読めること:

- 個数の基準に対する差は、$K=1$ で $n$ が奇数の条件（`band:K=1:T=13:n=11:omega`）では0、それ以外の17件では正である（U3）。
- 帯が広い条件（$K=16$、$K=30$）では、全ての基準が $\frac14$ に近く、差は小さい（U6）。
- $(u,v)$ は、偏差の最低点と最高点からの距離という通常の特徴であり、Necklaceならではの優位は主張しない。

## 6. 負の対照

独立な公平コインでは、$x_n$ は $x_0..x_{n-1}$ と独立である。観測した列のどの全関数 $G$ についても $P(x_n=1\mid G)=\frac12$、$R(G)=\frac14$、log riskは1 bitで、どの特徴を足しても改善は0である（R7、U5）。

解析に加えて、全列挙で確かめる。長さ $n$ の全ての列 $2^n$ 個と、次の一回2通り、合わせて $2^{n+1}$ 個の同じ重みの原子を数え、区分ごとに、次が表の原子がちょうど半分であることを、整数で確かめる。

- 特徴は全関数にする。回転コイン族の $C_n$ は、族に入らない列を $\mathrm{invalid}$ という一つの値に写す。帯つき族の $(u,v)$ は、切り詰めない。
- 条件に合わない列を捨てない。原子の数が $2^{n+1}$ であること、$\mathrm{invalid}$ の区分にも原子が入っていて、そこでも確率がちょうど $\frac12$ であることを、出力に残す。
- 特徴の関数は、列（と既知の $\alpha$）だけを引数にとる。$x_n$ を渡す引数を持たない。testでは、特徴に $x_n$ を混ぜた版を作ると `every_bucket_exactly_half` が `false` になることも確かめる。

登録した8件の結果（実装A）。対象の基準は、回転の特徴が `face`、`count`、`count_face`、`run`、`markov_k`、`BV`、`BC`、`BVC`、`full_history`、帯の特徴が `face`、`count`、`count_face`、`run`、`markov_k`、`uv`、`full_history` である。

| 条件 | 区分 | 特徴 | 原子の数 | $\mathrm{invalid}$ の列の数 | 区分の数 | 全ての基準のBrier risk |
| --- | --- | --- | ---: | ---: | --- | --- |
| `iid-rot-alg:d=5:a=3/2:b=-1/2:n=8` | 探索 | 回転 | 512 | 240 | `face` 2、`count` 9、`run` 16、`BV` 40、`BC` 18、`BVC` 56、`full_history` 256 | $\frac14$ |
| `iid-band:n=8` | 探索 | 帯 | 512 | 0 | `face` 2、`count` 9、`run` 16、`uv` 32、`full_history` 256 | $\frac14$ |
| `iid-rot:d=7:c=2:n=6` | validation | 回転 | 128 | 52 | `face` 2、`count` 7、`run` 12、`BV` 24、`BC` 14、`BVC` 36、`full_history` 64 | $\frac14$ |
| `iid-rot:d=7:c=2:n=10` | validation | 回転 | 2048 | 1004 | `face` 2、`count` 11、`run` 20、`BV` 60、`BC` 22、`BVC` 80、`full_history` 1024 | $\frac14$ |
| `iid-rot-rat:p=7:q=20:n=9` | validation | 回転 | 1024 | 494 | `face` 2、`count` 10、`run` 18、`BV` 50、`BC` 20、`BVC` 68、`full_history` 512 | $\frac14$ |
| `iid-band:n=5` | validation | 帯 | 64 | 0 | `face` 2、`count` 6、`run` 10、`uv` 15、`full_history` 32 | $\frac14$ |
| `iid-band:n=9` | validation | 帯 | 1024 | 0 | `face` 2、`count` 10、`run` 18、`uv` 39、`full_history` 512 | $\frac14$ |
| `iid-band:n=11` | validation | 帯 | 4096 | 0 | `face` 2、`count` 12、`run` 22、`uv` 55、`full_history` 2048 | $\frac14$ |

8件とも、`all_prefixes_kept`、`every_bucket_exactly_half`、`every_risk_is_quarter` は `true` である。

## 7. 六つの停止理由との整合

8月31日の最終停止判定（`tasks/goal-stop-after-design-gate-20260831.md`）は維持する。六つの停止理由は、この定理の制約として使う。

| 停止理由 | この定理での扱い |
| --- | --- |
| 1・2 既存の理論にある | 命題ごとに土台の定理を挙げた（2節、3節）。$2n$ 個の状態はRoteの定理、状態の最小性は causal state の理論、$(u,v)$ の $u$ はCUSUMの統計量と同じ形である。この定理は既存の定理の系であり、新規性を主張しない |
| 3 入れた条件の結果である | 生成の法則に仮定したことを、3.1節に明記した。回転コイン族の公平さは、回転という法則の帰結である。帯つき族の予測は、帯という入れた制約の帰結である。作り方しだいの分解になる両必須の形は入れない |
| 4 通常の特徴に勝てなかった | 個数、現在の面、連の長さ、直近 $k$ 個と並べて報告した（5節）。$(u,v)$ 自身が通常の特徴であり、Necklaceならではの優位は主張しない。列の全体と一対一の別の書き方とは同点である |
| 5 公平な分割の存在は候補を除かない | Alonの定理を予測の根拠に使わない。使うのは、法則が全ての窓について保証する公平さである（R2） |
| 6 完全な予測状態を超えない | R8 と U4 で、列の全体を使う予測との差が0であることを命題にし、check にした |

## 8. 機械検証

### 8.1 条件の区別

| 区分 | 条件 | 件数 |
| --- | --- | ---: |
| 探索 | 特徴と基準の定義を固定するまでに使った条件のうち、登録したもの（回転12、帯4、負の対照2） | 18 |
| validation | Design Contract の11.2節で、計算する前に固定した条件（回転46、帯14、負の対照6） | 66 |
| 未調整holdout | 封印の後に、封印から決まる種で選ぶ条件 | 25 |

- 登録した84件（探索とvalidation）は [`registered-request.json`](../tasks/band-nuts-theorem-20261125/checks/registered-request.json) にある。artifact は、この入力に対する実装Aの出力である。
- validationの条件は、設計と提案の段階では計算していない（Design Contract の11.2節と、二つの提案の記載による）。実装Aでは、登録した84件の全てで、`false` の check は無かった。条件の入れ替えも、check の変更もしていない。
- 設計と提案の段階で、探索の条件と、候補の外の代わりの条件が計算されている。計算した範囲は、Design Contract の11.1節と17節、提案Aの7.4節、提案Bの2.6節と6節に列挙してある。どれもProjectの外の試作による計算で、証拠には数えない。設計の下見では、封印の後に選ぶ族の一部（$n=64,160$ と、一部の $n=400$）について、状態を分けるのに要る未来の長さだけを見ている。この三つの $n$ は、候補から除いてある。
- 実装Aの作成とtestで計算した条件は、次の四つである。登録した84件。封印の前の照合用の5件（`checks/conformance-request.json`）。test の中の小さい条件（無理数は $\mathbb Q(\sqrt5)$ と $\mathbb Q(\sqrt2)$ の数、有理数は分母が20以下、帯は $K\le12$ かつ $n\le12$、負の対照は $n\le8$）。計算の時間を見るための代わりの条件6件（回転の $\alpha=\frac1{800}$・$n=800$、$\alpha=(3-\sqrt5)/2$・$n=160$ と $n=399$、$\alpha=\frac7{302}$・$n=305$、帯の $(K,T,n)=(11,36,20)$ の `prefix` と $(10,16,10)$ の `omega`）。どれも、封印の後に選ぶ候補には無い。候補は、ラベルを並べて数えただけで、一件も計算していない。`select-holdout` は、でたらめな種二つ（`0` を64個、`f` を64個）と、test の中の種一つで実行したが、選ばれた条件は計算していない。
- 加えて、実装の確認のために、候補の外の条件3058件を一度だけ掃引した（回転1708件、帯1275件、負の対照75件。有理数の回転数は分母が49以下、無理数は $d<10$ の体の数と、候補に入らない $(d,c)$ の数で、$n\le200$。帯は $n\le10$。負の対照は、回転の特徴が $d<10$ の体の数と有理数で $n\le11$、帯の特徴が $n\in\{1,2,3,4,5,8,9,11,12\}$）。掃引の条件が、候補と値でも重ならないことを先に確かめた。`false` の check は無く、状態を分ける未来の長さが見つからない条件も無かった。この掃引は開発の途中の確認で、証拠には数えない。

### 8.2 計算の方法

- 同じ量を二通りに計算し、実装の中で厳密に照合する。方法E（定義からの全列挙）は、回転コイン族では $\Phi$ の区切り $\mathrm{frac}(-t\alpha)$、$\mathrm{frac}(\frac12-t\alpha)$ を厳密に並べて区間ごとに列を作り、帯つき族では全ての組 $(a,s)$ を並べる（`omega`）か、長さ $n$ の列を全て並べて続き方の数を $N_r$ で数える（`prefix`）。方法F（閉じた式）は、R2、R5、U1 の式である。出力するriskと表は方法Eの値で、方法Fとの一致は `checks` に入る。
- 数は、整数、分数、$\mathbb Q(\sqrt d)$ の元だけで持つ。浮動小数点は、証拠になる値にも並べ替えにも使わない。計算で確かめる $\alpha$ は、有理数と二次の無理数に限る。
- 特徴の関数は、観測した列（と既知の $\alpha$）だけを引数にとる。$x_n$、$\Phi$、$a$ を渡す引数を持たない。
- 二つの実装は、計算の進め方を変えてある。実装Aは、区切りを昇順に進んで反転させる進め方、開区間に初めて入る時刻から求める未来の長さ、閾値を一つずつ挿入する $R_H(k)$、枝を刈る深さ優先の数え上げを使う。それぞれ、小さい条件で定義どおりの計算と一致することを、test で確かめる。
- check を適用するかどうかは、ラベルではなく値で決める。適用しない check は `"not_applicable"` と出す。

### 8.3 再計算のコマンド

```bash
python3 -m unittest -v tests/test_band_nuts_theorem.py
python3 experiments/band_nuts_theorem.py check-artifact \
  --request tasks/band-nuts-theorem-20261125/checks/registered-request.json \
  --path results/band_nuts_theorem_exact.json
node --test tests/band_nuts_theorem_node.test.mjs
node experiments/band_nuts_theorem.mjs run \
  --request tasks/band-nuts-theorem-20261125/checks/registered-request.json
```

- 一つ目は実装Aのtest（58件）である。群は、数、正規のJSON、計算例、定義、正常系、境界、不可能な入力、決定性、情報の締切、R4 の補題、進め方の照合、負の対照、check が形だけでないこと、並び、select-holdout、コマンドである。計算例の群は、採用案の照合点二件（`rot-cyc:k=1` と `band:K=2:T=4:n=2:omega`）を、バイトで再現する。定義の群は、小さい条件で、実装の部品を使わない素朴な再計算と、出力の表の全体を照合する。
- 二つ目は、登録した84件を計算し直して、artifact の `results` と `results_sha256` に一致するかを調べる。
- **二つの実装の一致を確かめる手順.** 四つ目の出力の `results_sha256` を、artifact の `results_sha256` と照合する。実装Aの値は `ef1f0a9c9e7d3e9760228f7a19e337746e3084e3513240fc949cb7cb754a959c` である。照合はCommanderが行う。一致しない場合は、この文書の冒頭の状態は成り立たない。
- 終了コードは、0（全ての check が `true` か `"not_applicable"`）、1（`false` の check がある）、2（入力が不正）である。
- `./scripts/run-checks.sh`（既存の回帰）は変更しない。新しい検査は、上の別のコマンドで実行する。

### 8.4 未調整holdoutの手続き

結果は、この文書には書かない。手続きは Design Contract の11.3節から11.5節と、採用案の「設計の変更」のとおりである。

1. 実装Aと実装B、二つのtest、artifact、この文書、意味対象表、Task Contract、Design Contract、採用案、登録した条件の、11個のファイルのSHA-256を封印する。
2. 種は、封印したハッシュから一意に決める（パスを昇順に並べ、`band-nuts-theorem-holdout-v1\n` の後に各行 `<パス> <sha256>\n` を続けた文字列のSHA-256）。OSの乱数は使わない。
3. 13の層の候補から、`sha256(種 + ":" + ラベル)` が小さい順に、合わせて25件を選ぶ（`select-holdout`）。`rot-rat-even` の層からは、周期ネックレスの条件そのものである63件（$p=1$、$q$ が4の倍数、$n=q$）を除いてある。
4. 合格条件は、封印したファイルが変わっていないこと、二つの実装の `select-holdout` の出力がバイトで一致すること、25件の全てで二つの実装が終了コード0で終わり `false` の check が無いこと、二つの実装の `results_sha256` が一致すること、である。一件でも満たさない場合は、不合格として記録し、条件、合格条件、封印したファイルは変えない。
5. 狭義の改善の向きは、定理が条件を与える比較（R5 の5と6、U3）だけを合格条件に入れる。
6. 事前登録は `results/band_nuts_theorem_holdout_preregistration.json`、結果は `results/band_nuts_theorem_holdout_result.json` に、Commanderが書く。

## 9. 証明していないこと、主張しないこと

証明していないこと:

- $V$ と $C$ の両方が必要な形の、非周期の族での版。$\alpha=1/(4k)$ では、証明済みの相乗形をそのまま再現するだけである（R3）。
- 無理数の $\alpha$ で、Necklace Splitting の定理の公平な分割から $C$ を導くこと。
- 状態の数を、到達可能な列の数より減らす圧縮（回転コイン族）。
- 帯つき一様コイン族での選択収束（N1）と、統合形の六項目。
- 帯つき一様コイン族の $r<K$ での最小性。
- 個数と現在の面、連の長さ、直近 $k$ 個の基準に対する、帯つき族での一般の狭義の改善（条件ごとの値だけを報告する）。
- 回転コイン族での、個数の基準に対する一般の命題。
- 未来の区間のrisk、六値のサイコロ、現実の列、仮想収束点の一般形。
- 二次でない無理数の $\alpha$ の厳密な計算（命題は全ての $\alpha$ について証明するが、計算で確かめるのは二次の無理数と有理数だけである）。
- 無理数の $\alpha$ の選択収束の極限の、計算による確認（引用した定理に依る）。
- 生成の法則（$\alpha$、$K$、$T$）が未知の場合。

主張しないこと:

- Necklaceならではの優位、固有性、新規性、世界で初めてという主張。
- 独立なコインの次の一回を $\frac12$ より良く当てること。
- 列の全体を使う予測を上回ること。
- 回転コイン族に偶然が残ること（偶然は最初の位置だけにある）。
- 全ての計算可能な選び方に耐えるランダムさ。
- 「水位」が因果的な力であること。水位は、未来の確率が同じになる過去をまとめた、予測のための状態である。
- ナッツ予想の全体が証明済みであること、統合形の六項目の全部を満たすこと（本人の判断に残す）。
- 現実の列がどちらの族に近いか。
