# 周期ネックレス形ナッツ定理

status: `THEOREM — 解析証明・独立実装・未調整holdout・数学/UX Reviewer PASS`  
semantic source: [周期ネックレス形referent table](../referent-table-cyclic-necklace-theorem.md)  
exact verifier: [`cyclic_necklace_theorem.py`](../experiments/cyclic_necklace_theorem.py)  
exact artifact: [`cyclic_necklace_theorem_exact.json`](../results/cyclic_necklace_theorem_exact.json)  
tracked holdout provenance: [`cyclic_necklace_holdout_provenance.json`](../results/cyclic_necklace_holdout_provenance.json)
final holdout preregistration: [`cyclic_necklace_final_holdout_preregistration.json`](../results/cyclic_necklace_final_holdout_preregistration.json)  
final holdout result: [`cyclic_necklace_final_holdout_result.json`](../results/cyclic_necklace_final_holdout_result.json)

## 結論

ナッツ予想のN1–N4は、既知IIDではなく、次の無限な二値周期過程族で同時に証明できる。

> **周期ネックレス形ナッツ定理**  
> 任意の整数 $k\ge1$ に対し、$N=4k$、$w_k=0^{2k}1^{2k}$ とする。初期位相を一様に選び、$w_k$を周期的に読むコイン過程では、結果前固定の合同選択族が全て頻度 $1/2$ へ収束する。一周期の観測から得る公平切断指紋 $C$ と現在面 $B$ は位相causal stateをちょうど復元し、次コイン $Y$ について
> $$
> I_{\mathrm{bit}}(Y;V,C\mid B)=h_{\mathrm{bit}}\!\left(\frac1{2k}\right)>0
> $$
> となる。

ここで $V$ はKollektiv型選択収束を有限時点で記録するが、情報締切では位相によらず定数である。したがって次値改善を実際に担うのは $C$ であり、$V$ の冗長性を隠さない。

また、改善は「現在面だけ」の圧縮基準に対するものに限る。現在run長、一周期前の同じ位置、完全履歴を使う基準は既に次値を確定するので改善は0である。標準Necklace Splitting定理だけから一般の未来予測が出るわけでもない。

## 1. index、生成過程、情報締切

数理と実装は全て0始まりで固定する。

- ビーズ位置: $i\in\mathbb Z_N$。
- 時刻: $t=0,1,2,\ldots$。
- 初期位相: $\Phi\sim\operatorname{Unif}(\mathbb Z_N)$。
- 基準語:
  $$
  w_k(i)=
  \begin{cases}
  0,&0\le i<2k,\\
  1,&2k\le i<4k.
  \end{cases}
  $$
- 観測過程:
  $$
  x_t=w_k((\Phi+t)\bmod N).
  $$
- 情報締切: $H_N=(x_0,\ldots,x_{N-1})$を観測した直後。
- 次コイン事象: $Y=x_N=w_k(\Phi)$。

1始まりの表記へ移すと、観測は $(X_1,\ldots,X_N)$、予測対象は $X_{N+1}$ である。実装内の `phase`、時刻、window開始位置は全て0始まりのままにする。

この過程は、$N$個の位相を一様に巡回するので定常である。またshiftは$N$個の位相上で一つのcycleを作るため、shift不変集合は空集合か全体だけでありergodicである。

### 補題1 — $w_k$はprimitiveである

$w_k$の円環上の値変化は $0\to1$ と $1\to0$ の2か所だけである。もし真の周期 $d<N$ を持つなら、長さ$d$の語を $N/d\ge2$ 回繰り返すことになり、非定数の一周期が持つ少なくとも2か所の値変化も $N/d$ 回繰り返される。これは値変化が2か所しかないことに反する。ゆえに最小周期は$N$である。$\square$

## 2. N1 — 許容合同選択族とKollektiv型収束

$q\mid2k$ と $a\in\mathbb Z_q$ を結果を見る前に固定し、時刻だけで

$$
A_{q,a}=\{t\ge0:t\equiv a\pmod q\}
$$

を選ぶ。全規則の有限族を

$$
\mathcal A_k=\{A_{q,a}:q\mid2k,\ 0\le a<q\}
$$

とする。採否は現在値・未来値・途中結果のいずれも参照しない。

### 補題2 — 全許容選択部分列は頻度$1/2$へ収束する

固定した$A_{q,a}$が選ぶ列を

$$
z_j=x_{a+jq}\qquad(j=0,1,2,\ldots)
$$

とする。$q\mid2k$なので、$z_j$の一周期の長さは

$$
L_q=\frac{4k}{q}
$$

である。一周期中、$w_k$の0領域と1領域の各剰余類をそれぞれ $2k/q$ 回通る。したがって0と1は各 $L_q/2$ 個である。

最初の$M$選択値を $M=uL_q+r$、$0\le r<L_q$ と書く。余り部分の1個数を$R_r$とすれば、全1個数は $uL_q/2+R_r$ で、

$$
\left|
\frac{uL_q/2+R_r}{M}-\frac12
\right|
=\frac{|R_r-r/2|}{M}
\le\frac{L_q}{2M}
\longrightarrow0.
$$

ゆえに全ての$A_{q,a}\in\mathcal A_k$で選択頻度は$1/2$へ収束する。$\square$

$V_n$は、各$A_{q,a}$について時刻$n$までの選択数と1個数を並べた有限ベクトルとする。これは上の収束列を有限時点で観測した量である。情報締切$n=N=4k$では、各規則はちょうど一選択cycleを終え、

$$
\#A_{q,a}=\frac{4k}{q},\qquad
\#\{1\text{ in }A_{q,a}\}=\frac{2k}{q}
$$

となる。よって $V_N$ は全位相で同じ値を取り、次値予測には冗長である。

これは結果前固定の有限合同選択族についてのvon Mises型選択収束である。全ての計算可能な場所選択に耐えるChurch randomnessは主張しない。むしろこの過程は周期的であり、強い意味のランダム列ではない。

## 3. N2 — Necklace Splittingの公平構造と公平切断指紋

### 3.1 標準定理が与える存在

二色の各色が$2k$個ある線形ネックレスを二人へ等分するとき、Alon–Westのbisection定理は高々2切断で各人へ0と1を各$k$個渡せることを保証する。

高々2切断後の線形ネックレスは高々3個の連続intervalになる。各人は少なくとも一つのビーズを受け取るので、二人へ高々3 intervalを配れば、少なくとも一人の取り分は単一intervalである。その人は0と1を各$k$個、合計$2k$個受け取るため、その単一intervalの長さは$2k$である。線形ネックレスの両端を接続して円環へ戻すと、このintervalは長さ$2k$の連続half-arcになり、補集合ももう一人の連続half-arcになる。したがって公平half-windowは少なくとも一つ存在する。

ただし標準定理が保証するのは公平分割の存在と切断数上界である。切断位置が位相を識別すること、次コインと関係すること、切断位置が二つだけであることは保証しない。

### 3.2 ブロック語でのexact-two補題

長さ$2k$の円環windowの開始を$s$とし、

$$
F(u)=\left\{s\in\mathbb Z_N:
\sum_{j=0}^{2k-1}u_{(s+j)\bmod N}=k
\right\}
$$

とする。

### 補題3 — $w_k$の公平開始位置はちょうど二つである

$0\le s<2k$では、window中の1個数は$s$である。よって公平になるのは$s=k$だけである。反対側の開始$s+2k$は補弧を与えるため同時に公平で、それ以外は公平でない。したがって

$$
F(w_k)=\{k,3k\}.
$$

$\square$

位相$\phi$の観測一周期 $H_N^\phi$ は $w_k$を$\phi$だけ回転した語なので、回転共変性から

$$
F(H_N^\phi)
=\{(k-\phi)\bmod N,(3k-\phi)\bmod N\}.
$$

向かい合う二開始は同じ二人分割を表す。この半周対称性を割り、prefix-only特徴を

$$
C_N=(k-\Phi)\bmod 2k\in\mathbb Z_{2k}
$$

と定める。実際の計算では、観測済み$H_N$だけを円環化し、公平windowを全列挙して開始位置をmod $2k$へ写す。$Y=x_N$は入力しない。

したがってCの予測力は、標準定理単独ではなく、次の三条件を追加した特殊系から出る。

1. $0^{2k}1^{2k}$というblock形。
2. 回転によって切断位置も同じ量だけ動く共変性。
3. 半周先が補色になる $w_k(i+2k)=1-w_k(i)$。

## 4. N3 — $(B,V,C)$と最小causal state

基準情報を

$$
B_N=(k,b),\qquad b=x_{N-1}=w_k((\Phi-1)\bmod N)
$$

とする。$k$を固定した一つの族内では、未知部分は現在面$b$だけである。

### 補題4 — $(B_N,C_N)$は位相と全単射である

$c=C_N$から

$$
r=(k-c)\bmod2k=\Phi\bmod2k
$$

を得る。候補位相は$r$と$r+2k$の二つである。しかし

$$
w_k(i+2k)=1-w_k(i)
$$

なので、二候補の現在面 $w_k((\Phi-1)\bmod N)$ は必ず反対になる。観測済み$b$と一致する候補が一意に$\Phi$を与える。$\square$

causal stateを、条件付き全未来分布が同じ履歴を同一視する予測的同値類とする。この過程は位相を固定すれば未来が決定的である。補題1より異なる位相は異なる無限未来を与えるので、真のcausal-state partitionは$4k$個の位相そのものである。

補題4により$(B_N,C_N)$が作るpartitionも同じ$4k$状態である。$V_N$は定数なので、$(B_N,V_N,C_N)$を加えてもpartitionは変わらない。ゆえに

$$
\sigma(B_N,V_N,C_N)=\sigma(S_N)
$$

であり、全未来予測に十分である。異なる二位相をまとめれば異なる決定的未来を一つにしてしまうため、これ以上粗い十分partitionはない。これがcausal-stateの意味での最小性である。

ここで「最小」はtupleの全座標が不可欠という意味ではない。$V_N$は削除できる冗長座標だが、tupleが誘導する状態partitionは最小causal-state partitionと同一である。またcausal stateは因果介入の効果を意味しない。

## 5. N4 — 次コインへの追加未来情報

現在面だけを使う真の圧縮Bayes基準を

$$
Q_{\mathrm{face}}=P(Y=1\mid k,b)
$$

とする。$b=0$を持つ$2k$位相のうち、次に1へ移るのは境界直前の一位相だけである。$b=1$でも同様に、次に0へ移る一位相だけが例外になる。$r_k=1/(2k)$とおけば

$$
P(Y=1\mid b=0)=r_k,
\qquad
P(Y=1\mid b=1)=1-r_k.
$$

一方、$(B_N,C_N)$は位相を復元するので$Y$を確率1で予測する。$V_N$は定数だから、

$$
\begin{aligned}
I_{\mathrm{bit}}(Y;V_N,C_N\mid B_N)
&=I_{\mathrm{bit}}(Y;C_N\mid B_N)\\
&=H_{\mathrm{bit}}(Y\mid B_N)-H_{\mathrm{bit}}(Y\mid B_N,C_N)\\
&=h_{\mathrm{bit}}(r_k)>0.
\end{aligned}
$$

ここで底2の対数を使うbinary entropyは

$$
h_{\mathrm{bit}}(r)=-r\log_2 r-(1-r)\log_2(1-r)
$$

である。

この研究では、entropy、conditional mutual information、log lossの単位を全て**bits**へ固定する。数式、Python検証器、JSON artifact、Web表示は底2の対数を使う。Web実装では `Math.log2` と一致させ、field名も `*_bits` とする。異なる対数底の値を同じfieldへ混ぜない。

二値scalar Brier loss $(q-Y)^2$ とlog lossの期待riskは次になる。

| 予測情報 | Brier risk | log risk |
| --- | ---: | ---: |
| 現在面だけ $Q_{\mathrm{face}}$ | $r_k(1-r_k)=\frac{2k-1}{4k^2}$ | $h_{\mathrm{bit}}(r_k)$ bits |
| $(B_N,V_N,C_N)$ | $0$ | $0$ |

従って全ての有限$k\ge1$で狭義改善する。これは単一の手作り有限分布ではなく、整数$k$でparameterizeされた無限の定常・ergodicコイン過程族である。

### 強い基準では改善0

一周期を観測しているため、次値は次の三つからも既に確定する。

- $Q_{\mathrm{run}}$: 現在面と現在run長。run長が$2k$なら反転し、それ未満なら同じ面が続く。
- $Q_{\mathrm{echo}}$: 一周期前の同位置 $x_0$。周期性から $Y=x_N=x_0$。
- $Q_H$: 完全履歴 $H_N$。

よってこれらのBrier riskとlog riskは追加前から0で、$C$を加えた改善も0である。ナッツ特徴は完全履歴Bayesを超えず、公平構造によって圧縮基準が捨てた位相情報を小さく回収する。

## 6. N1–N4の対応

| 命題 | この定理で証明した対象 | 決定的境界 |
| --- | --- | --- |
| N1 | 全$q\mid2k$・全$a\in\mathbb Z_q$の合同選択頻度が$1/2$へ収束 | 全計算可能選択規則ではない |
| N2 | 公平分割の存在と、block形でのexact-two・回転共変な$C_N$ | 標準定理単独の予測力ではない |
| N3 | $(B_N,V_N,C_N)$のpartitionが$4k$位相causal statesと一致 | Vは定数で座標として冗長 |
| N4 | 全$k\ge1$で$I_{\mathrm{bit}}(Y;V,C\mid B)=h_{\mathrm{bit}}(1/(2k))>0$ | run・echo・全履歴基準では改善0 |

## 7. 既知IID負の対照

既知$p$のIIDコインでは、どのprefix-only特徴$B_n,V_n,C_n$に対しても次試行は過去と独立なので、

$$
P(Y=1\mid B_n,V_n,C_n)=p=P(Y=1\mid B_n).
$$

従って

$$
I_{\mathrm{bit}}(Y;V_n,C_n\mid B_n)=0
$$

であり、真のBayes予測のBrier・log risk改善も0である。特に$p=1/2$なら両方のBrier riskは$1/4$のままである。

解析式だけに依存しない負の対照として、検証器は長さ4の全16 prefixと次値2通り、合計32 joint atomも厳密列挙する。現在面だけのbaseline bucketと、固定合同位置の1個数・公平half-window集合を加えた14個のprefix-only bucketの双方で、条件付き次1確率は全bucketちょうど$1/2$、最大偏差0、Brier riskはともに$1/4$となる。

周期ネックレス形ナッツ定理は「独立コインの過去だけで次の物理確率が変わる」という主張ではない。コインは二値alphabetであり、適用対象は上で明記した非IID周期過程族である。

## 8. 機械検証

[`experiments/cyclic_necklace_theorem.py`](../experiments/cyclic_necklace_theorem.py)は乱数を使わず、全位相と全許容合同選択規則を列挙する。次をそれぞれ別assertで検査する。

- primitive性、0/1総数、block語の公平開始位置。
- 全位相での公平位置の回転共変性。
- $(B,C)$からの全位相復元とcausal-state数の一致。
- 全$q\mid2k$、全$a$、全位相で一選択cycleが0/1同数になること。
- $Q_{\mathrm{face}}$の条件付き確率、Brier式、entropy式。
- $Q_{\mathrm{run}}$、$Q_{\mathrm{echo}}$、$Q_H$のrisk 0境界。
- 既知IID Bernoulli$(1/2)$の解析的な追加情報0と、32 joint atomのprefix bucket全列挙。

探索ラベルは$k=1,\ldots,8$、validationラベルは$k=9,\ldots,32$、tracked holdoutラベルは$k\in\{37,53,97\}$とする。$k=37,53,97$はDesign Contractには記載されていたが、独立した事前登録systemでblindに封印されたholdoutだったとは立証できない。このため証拠上は「未調整holdout」と過剰主張せず、**tracked holdout**として扱う。

機械可読な全結果と各列挙signatureは[`results/cyclic_necklace_theorem_exact.json`](../results/cyclic_necklace_theorem_exact.json)へ保存する。現在sourceのhash、実行時刻、Python runtime、最初に追跡保存した$k=37,53,97$の結果は[`results/cyclic_necklace_holdout_provenance.json`](../results/cyclic_necklace_holdout_provenance.json)へ別記する。この来歴記録は再現性を高めるが、事後に作られた記録を事前登録へ変えるものではない。

さらに最終Reviewer前にsource/test hashと抽出手順を封印し、seed `2070e1141dfebb81cd1d45d28f8061e4`から未調整の$k=115,119,139$を選んだ。3 parameterすべてで各15 checkがPASSし、$(B,C)$のriskは0、$Q_{\mathrm{face}}$に対するBrier改善と情報量bitsは解析式に一致した。事前登録と結果は上記final holdout JSONに分離して保存する。

再計算:

```bash
python3 experiments/cyclic_necklace_theorem.py \
  --check-artifact results/cyclic_necklace_theorem_exact.json
python3 -m unittest -v tests/test_cyclic_necklace_theorem.py
```

## 9. 本定理単独では証明していないこと

- $V$と$C$がそれぞれ個別に不可欠な強い相乗版。本定理では未達だったが、後続の[両必須相乗形ナッツ定理](cyclic-necklace-synergy-nuts-theorem.md)で別構成として証明済みである。
- 全ての計算可能なplace selectionに耐えるChurch randomness。
- 標準Necklace Splitting定理単独による一般未来予測。
- 未知IIDの物理確率変化、独立コインの帳尻合わせ。
- 現実の運、人生、ギャンブル、金融、任意の確率過程への外挿。
- 完全履歴Bayesを超える新情報の生成。
- 非周期classで、$N$・切断幾何・$V_n$から一般に真の収束点を有限prefixだけで確定すること。

次の一般化は[Kollektiv仮想収束点抽出仮説](virtual-kollektiv-convergence-point-hypothesis.md)として分離する。周期classでは$N$と選択cycle長から有限誤差certificateを証明できるが、切断幾何がその保証を追加改善する部分は未証明である。

本定理のV冗長性は誤りではなく、最初の構成に固有の境界である。後続定理は探針を$A_k^*=\{t:t\equiv k-1\pmod{N+1}\}$へ変え、粗切れ目$\bar C$と組み合わせることでV/C双方の狭義寄与を得る。

## 10. 一次資料と既存定理

この文書のProject固有部分は、blockネックレス族にN1–N4を同時適用した特殊系と、その厳密式である。次の一般概念自体を新規発見とは主張しない。

- Noga Alon and Douglas B. West, “The Borsuk-Ulam Theorem and Bisection of Necklaces,” *Proceedings of the American Mathematical Society* 98(4), 1986, 623–628. [AMS一次資料](https://www.ams.org/proc/1986-098-04/S0002-9939-1986-0861764-9/), [DOI](https://doi.org/10.1090/S0002-9939-1986-0861764-9)
- Richard von Mises, *Probability, Statistics and Truth*. [scan](https://sites.socsci.uci.edu/~bskyrms/bio/readings/von_mises.pdf)
- Cosma Rohilla Shalizi and James P. Crutchfield, “Computational Mechanics: Pattern and Prediction, Structure and Simplicity,” *Journal of Statistical Physics* 104, 2001, 817–879. [著者資料](https://csc.ucdavis.edu/~cmg/compmech/pubs/cmppss.htm), [DOI](https://doi.org/10.1023/A:1010388907793)
- proper-score改善の一般式は[強いナッツ予想：情報境界定理](strong-nuts-information-theorem.md)を参照。
