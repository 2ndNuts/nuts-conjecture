# 周期ネックレス両必須相乗形ナッツ定理

status: `THEOREM — ANALYTIC PROOF / INDEPENDENT PYTHON+TYPESCRIPT / SEALED HOLDOUT / MATH+WEB REVIEW PASS`  
exact artifact: [`cyclic_necklace_synergy_exact.json`](../results/cyclic_necklace_synergy_exact.json)  
final holdout: [`cyclic_necklace_synergy_final_holdout_result.json`](../results/cyclic_necklace_synergy_final_holdout_result.json)  
reviews: [Math](../tasks/reviews/cyclic-necklace-synergy-math-review.md) / [Web](../tasks/reviews/cyclic-necklace-synergy-web-review.md)

## 結論

任意の整数$k\ge2$について、$N=4k$、$w_k=0^{2k}1^{2k}$を一様な未知位相から周期反復して読むコイン過程を考える。一周期を観測した直後の次コインと全未来について、次が同時に成立する。

1. 結果を見る前に固定したKollektiv探針$A_k^*$の選択部分列は1頻度$1/2$へ収束する。
2. 探針が締切までに拾う一枚$V_N$と、公平half-windowから作る粗切れ目指紋$\bar C_N$はともにprefix-onlyである。
3. 現在面$B_N$、$V_N$、$\bar C_N$の三座標は$4k$個の最小causal stateと全単射になる。
4. $V_N$と$\bar C_N$はbaselineへ個別に追加してもstrictに予測riskを下げるが、どちらを除いても不確実性が残り、両方を合わせたときだけrisk 0になる。
5. 既知IID Bernoulli$(1/2)$では、同じprefix-only観測を加えても追加情報は0である。

この定理は完全履歴Bayesを超えない。既知周期性の下では$Y=x_N=x_0$なので、一周期の完全履歴は既に次値と全未来を決定する。ここで証明するのは、完全履歴の最小causal stateを、Kollektiv手掛かりと公平切断手掛かりの両方が必要な三座標へfactorizeできることである。

## 1. 生成過程、締切、予測対象

$\mathbb Z_N=\{0,\ldots,N-1\}$上のblock wordを

$$
w_k(s)=
\begin{cases}
0,&0\le s<2k,\\
1,&2k\le s<4k
\end{cases}
$$

とする。位相$\Phi$を$\mathbb Z_N$上一様に選び、

$$
x_t=w_k((\Phi+t)\bmod N),\qquad t=0,1,\ldots
$$

と定義する。全indexは0始まりである。

情報締切は

$$
H_N=(x_0,\ldots,x_{N-1})
$$

を観測し終えた直後、targetは

$$
Y=x_N=w_k(\Phi)=x_0
$$

である。baseline情報を

$$
B_N=(k,x_{N-1})
$$

とする。以下では$k$を固定しているため、式中では現在面$x_{N-1}$も$B$と略記する。

一様位相分布は一段shiftで巡回する有限軌道上の不変分布であり、shift不変集合は空集合か全位相集合だけなので、この過程は定常かつergodicである。ただしperiodicでありmixingではない。

## 2. Kollektiv探針

結果を見る前に、決定的な場所選択

$$
A_k^*=\{t\ge0:t\equiv k-1\pmod{N+1}\}
$$

を固定する。選択時刻を

$$
t_m=k-1+m(N+1),\qquad m=0,1,\ldots
$$

と書く。$N+1\equiv1\pmod N$なので、

$$
t_m\equiv k-1+m\pmod N.
$$

従って選択位置は選択回数$m$について全$N$位置を順に一巡する。任意の$\Phi$で、連続する$N$選択値は$w_k$の一回転となり、0と1を各$2k$個含む。

最初の$M=\ell N+r$選択の1個数を$S_M$とする。完全な$\ell$ cycleの偏差は0であり、残り$r<N$の偏差の絶対値は高々$r/2$だから、

$$
\left|\frac{S_M}{M}-\frac12\right|
\le\frac{r}{2M}
\le\frac{N}{2M}
\longrightarrow0.
$$

これが本定理でいう限定Kollektiv収束である。有限合同探針一つについての結論であり、von MisesまたはChurchの全場所選択不変性は主張しない。

締切$t<N$で$A_k^*$が選ぶ時刻は$t=k-1$だけなので、

$$
V_N=x_{k-1}
$$

と定義する。$V_N$は$H_N$の一成分でありprefix-onlyである。これは収束する探針が締切までに拾った一枚であって、有限標本から計算した安定度ではない。

## 3. 公平half-windowと粗切れ目指紋

長さ$N$のbinary prefix $h$について、円環上の公平half-window開始集合を

$$
F(h)=
\left\{
s\in\mathbb Z_N:
\sum_{i=0}^{2k-1}h_{(s+i)\bmod N}=k
\right\}
$$

とする。

### 補題1: block wordの公平開始はちょうど二点

base word $w_k$で開始$s$から長さ$2k$を取る。$0\le s\le2k$ではwindow中の1個数は$s$、$2k\le s<4k$では$4k-s$である。従って1個数が$k$になる開始は

$$
s=k,\qquad s=3k
$$

だけである。

位相$\Phi$で観測した$H_N$はbase wordの回転なので、

$$
F(H_N)=
\{(k-\Phi)\bmod N,\ (3k-\Phi)\bmod N\}.
$$

二点は向かい合い、mod $2k$で同じ値を持つ。従って

$$
C_N=(k-\Phi)\bmod2k
$$

を公平開始集合だけから定義できる。さらに

$$
\bar C_N=C_N\bmod k=(-\Phi)\bmod k
$$

を粗切れ目指紋とする。$F(H_N)$の全列挙だけで計算できるのでprefix-onlyである。

標準Necklace Splittingが与えるのは公平分割の存在と切断数上界である。exact-twoの開始位置と$\bar C_N$の式はblock word固有の上の補題から得る特殊系であり、標準定理単独の予測公式ではない。

## 4. 位相の4象限分解

$c=\bar C_N$、$\delta=\Phi\bmod k=(-c)\bmod k$と置く。各$c$について位相は

$$
\Phi=jk+\delta,\qquad j\in\{0,1,2,3\}
$$

の4候補である。$B=x_{N-1}=w_k(\Phi-1)$、$V=x_{k-1}=w_k(\Phi+k-1)$を計算する。

### $c=0$

| $j$ | $\Phi$ | $B$ | $V$ | $Y$ |
| ---: | ---: | ---: | ---: | ---: |
| 0 | $0$ | 1 | 0 | 0 |
| 1 | $k$ | 0 | 0 | 0 |
| 2 | $2k$ | 0 | 1 | 1 |
| 3 | $3k$ | 1 | 1 | 1 |

従って$c=0$では$Y=V$である。

### $c\ne0$

この場合$\delta=k-c\in\{1,\ldots,k-1\}$で、位相はblockの0/1境界にない。

| $j$ | 位相区間 | $B$ | $V$ | $Y$ |
| ---: | --- | ---: | ---: | ---: |
| 0 | $(0,k)$ | 0 | 0 | 0 |
| 1 | $(k,2k)$ | 0 | 1 | 0 |
| 2 | $(2k,3k)$ | 1 | 1 | 1 |
| 3 | $(3k,4k)$ | 1 | 0 | 1 |

従って$c\ne0$では$Y=B$である。二表から子ども向けrule

$$
Y=
\begin{cases}
V,&\bar C_N=0,\\
B,&\bar C_N\ne0
\end{cases}
$$

が従う。

次の一点だけなら

$$
Z_N=\mathbf1\{\bar C_N=0\}
$$

で十分であり、非zeroの$c$同士を区別する必要はない。$k$値の$\bar C_N$全体が必要になるのは全未来位相の復元である。

## 5. 最小causal stateの三座標factorization

上の二表で、各$c$に対し$(B,V)$は4通りをちょうど一回ずつ取る。逆写像は次の通りである。

| 条件 | $(B,V)$ | $\Phi$ |
| --- | --- | ---: |
| $c=0$ | $(1,0)$ | $0$ |
| $c=0$ | $(0,0)$ | $k$ |
| $c=0$ | $(0,1)$ | $2k$ |
| $c=0$ | $(1,1)$ | $3k$ |
| $c>0$ | $(0,0)$ | $k-c$ |
| $c>0$ | $(0,1)$ | $2k-c$ |
| $c>0$ | $(1,1)$ | $3k-c$ |
| $c>0$ | $(1,0)$ | $4k-c$ |

従って

$$
(B_N,V_N,\bar C_N)\longleftrightarrow\Phi
$$

は全単射である。

$w_k$のtransition集合は$\{0,2k\}$である。もし$0<d<N$が周期なら、この集合は$d$ shiftで不変でなければならない。唯一の候補$d=2k$は0と1を反転し、wordを保存しない。従って最小周期は$N$であり、異なる位相は異なる無限未来を持つ。

よって全未来causal-state partitionは$4k$個のsingletonで、$(B,V,\bar C)$のpartitionと一致する。一方、$B+V$は高々4状態、$B+\bar C$は高々$2k$状態なので、$k\ge2$ではどちらも全未来stateを復元できない。

到達可能な三座標stateも位相も$4k$個である。これは最小causal stateの構造的factorizationであり、state数またはentropyの圧縮ではない。

## 6. 条件付き予測とscalar Brier risk

### Baseline $Q_B$

$B=0$の$2k$位相のうち$Y=1$は$\Phi=2k$だけ、$B=1$の$2k$位相のうち$Y=0$は$\Phi=0$だけである。$r=1/(2k)$とすると、

$$
P(Y=1\mid B=0)=r,\qquad
P(Y=1\mid B=1)=1-r.
$$

従って

$$
R_{Br}(Q_B)=r(1-r)=\frac{2k-1}{4k^2}.
$$

### $Q_{BV}$

各$(B,V)$ bucketは$k$位相を持つ。

| $(B,V)$ | $P(Y=1\mid B,V)$ |
| --- | ---: |
| $(0,0)$ | $0$ |
| $(0,1)$ | $1/k$ |
| $(1,1)$ | $1$ |
| $(1,0)$ | $(k-1)/k$ |

4 bucketのmassは各$1/4$なので、

$$
R_{Br}(Q_{BV})
=2\cdot\frac14\cdot\frac1k\left(1-\frac1k\right)
=\frac{k-1}{2k^2}.
$$

曖昧groupは$(0,1)$と$(1,0)$の二つである。

### $Q_{B\bar C}$

$c>0$では$Y=B$でrisk 0である。$c=0$では各$B$について$Y=0,1$が一つずつあり、条件付き確率は$1/2$である。$c=0$のmassは$1/k$なので、

$$
R_{Br}(Q_{B\bar C})=\frac1k\cdot\frac14=\frac1{4k}.
$$

曖昧groupは$(B,c)=(0,0),(1,0)$の二つである。

### 統合

子ども向けruleが全位相でexactなので、

$$
R_{Br}(Q_{BV\bar C})=0.
$$

baselineからの個別改善は

$$
R_{Br}(Q_B)-R_{Br}(Q_{BV})=\frac1{4k^2}>0,
$$

$$
R_{Br}(Q_B)-R_{Br}(Q_{B\bar C})
=\frac{k-1}{4k^2}>0.
$$

$k=1$では後者が0になるため、本定理は$k\ge2$に限定する。$k\ge2$では単独risk

$$
R_{Br}(Q_{BV})>0,\qquad R_{Br}(Q_{B\bar C})>0
$$

も成立し、片方を除けば不確実性が残る。

## 7. log riskとstrictness

$h_2$をbase-2 binary entropyとする。条件付きbucketから

$$
R_{\log}(Q_B)=h_2\left(\frac1{2k}\right),
$$

$$
R_{\log}(Q_{BV})=\frac12h_2\left(\frac1k\right),
$$

$$
R_{\log}(Q_{B\bar C})=\frac1k,
\qquad
R_{\log}(Q_{BV\bar C})=0.
$$

$B=0$を固定しても、$V=0$ bucketと$V=1$ bucketで次分布が異なる。また$B=0$を固定しても、$c=0$と$c=1$で次分布が異なる。いずれも正の位相massを持つため、

$$
I(Y;V\mid B)>0,\qquad I(Y;\bar C\mid B)>0.
$$

従ってlog riskの個別改善も狭義である。$Q_{BV}$と$Q_{B\bar C}$のlog riskはともに正で、統合だけが0になる。

## 8. IID負の対照

既知IID Bernoulli$(1/2)$には位相$\Phi$がない。従って$(-\Phi)\bmod k$を負の対照へ使わず、任意prefix $h\in\{0,1\}^{4k}$に対してtotalな観測を定義する。

$$
\bar C^{obs}(h)=
\begin{cases}
\operatorname{valid}(c),&
F(h)=\{s,s+2k\}\ \text{かつ}\ s\bmod k=c,\\
\operatorname{invalid},&\text{otherwise}.
\end{cases}
$$

invalidも一つのbucket値として保持し、validなprefixだけを事後選別しない。周期block族では常に

$$
\bar C^{obs}(H_N)=\operatorname{valid}((-\Phi)\bmod k)
$$

になる。

IIDでは$B,V,\bar C^{obs}$は全て$H_N$の決定的関数で、freshな$Y=x_N$は$H_N$と独立である。従って

$$
P(Y=1\mid B,V,\bar C^{obs})=\frac12,
$$

$$
I(Y;V,\bar C^{obs}\mid B)=0,
$$

$$
R_{Br}(Q_B)=R_{Br}(Q_{BV\bar C})=\frac14,
$$

かつ両log riskは1 bitである。

## 9. 実装と証拠

独立Python verifierは以下を別経路で計算する。

- 全$4k$位相のprefix、次値、全未来signature。
- prefixの公平window全列挙からのみ得るvalid/invalid粗指紋。
- $A_k^*$のmod $N$巡回、N選択cycle均衡、有限残差上界。
- $B$、$BV$、$B\bar C$、$BV\bar C$の条件付きbucket。
- Fractionによるexact scalar Brier riskとbase-2 log risk。
- 曖昧group、strict witness、child rule、全未来state count。
- 実用的な小さい$k$で全$2^{4k+1}$ IID joint atoms。

探索は$k=2,\ldots,8$、validationは$k=9,\ldots,64$、追加tracked regressionは$\{67,71,79\}$である。tracked値はfinal holdoutではない。

その後、Python/TypeScriptのsource、tests、実行runner、exact artifactのSHA-256と判定条件を封印し、seed `56963331b353a375e6f8b1a25d23d4b1`から未使用$k=104,161,164$を選んだ。封印対象を変更せず両実装で開封し、各$k$で全状態数$4k$、Python 29 checks、child rule、4本のBrier/log式、曖昧group数$2,2,0$が一致した。事前登録と結果は[`preregistration`](../results/cyclic_necklace_synergy_final_holdout_preregistration.json)と[`result`](../results/cyclic_necklace_synergy_final_holdout_result.json)へ分離して保存する。

## 10. 主張境界

この定理が示すこと:

- 一つの無限parameterized周期classで、Kollektiv探針と公平切断指紋が同じ予測stateの相補的な座標になる。
- $V$と$\bar C$がbaselineへそれぞれstrictな追加情報を持つ。
- どちらのablationも不確実性を残し、統合だけが全未来位相を復元する。
- 既知IIDでは同じprefix-only観測の追加価値が0である。

この定理が示さないこと:

- Church randomnessまたは一般Kollektiv。
- 標準Necklace Splitting定理単独の次出目予測。
- state数が$4k$未満になる圧縮。
- 完全履歴Bayesを超える情報生成。
- 非周期、IID、現実の運、人生、ギャンブル、金融への予測優位。
- 仮想収束点一般化。

UIでは学習に使った輪と別のfresh phaseをchallengeに使い、challengeのraw輪と絶対切断位置を予測前のrender treeへ置かない。このUI境界は表示とaccessibility treeの情報漏洩を対象とし、公開bundleやDevToolsに対する暗号的秘匿を主張しない。
