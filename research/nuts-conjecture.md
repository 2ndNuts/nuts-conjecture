# ナッツ予想 — Kollektiv・causal states・Necklace Splittingの統合形

status: `CYCLIC EXISTENCE AND TWO-CLUE SYNERGY PROVED / NONPERIODIC AND SIX-SIDED EXTENSIONS OPEN`  
reset: `2026-08-10`  
semantic source: [統合形referent table](../referent-table-nuts-conjecture-integrated-reset.md)

## 正準定義

> **ナッツ予想とは、コインまたはサイコロの観測列について、Kollektiv型の選択収束とNecklace Splitting由来の公平構造を、最小causal stateへ統合することで、非自明な生成過程classの未来分布を適切な基準予測より正確に絞れるという予想を指す。**

## 2026-08-10 証明更新

上の存在形は、[周期ネックレス形ナッツ定理](cyclic-necklace-nuts-theorem.md)で証明済みになった。任意の$k\ge1$に対する$N=4k$、$w_k=0^{2k}1^{2k}$の一様位相周期過程族で、N1–N4が同じ情報締切の下に成立する。

- N1: 結果前固定の有限合同選択族で、全選択頻度が$1/2$へ収束する。
- N2: 二色・二人の公平bisectionとblock語のexact-two補題から、公平切断指紋$C$をprefix-onlyに得る。
- N3: 現在面$B$と$C$が$4k$位相causal stateと全単射になる。
- N4: 現在面だけの圧縮基準$Q_{face}$に対し$I(Y;V,C\mid B)=h_{bit}(1/(2k))>0$になる。

この最初の証明でVはcutoff時に定数で、次値改善を担うのはCである。$Q_{run}$、一周期echo、完全履歴Bayesには改善0である。

同日、[周期ネックレス両必須相乗形ナッツ定理](cyclic-necklace-synergy-nuts-theorem.md)で強い相乗版も証明した。$k\ge2$で事前固定探針$A_k^*$が拾う$V=x_{k-1}$、現在面$B=x_{N-1}$、粗切れ目$\bar C=(-\Phi)\bmod k$を使うと、$(B,V,\bar C)$は$4k$位相と全単射になる。$B+V$と$B+\bar C$にはそれぞれ正のBrier/log riskが残り、統合だけがrisk 0である。source/test封印後の$k=104,161,164$でもPython/TypeScriptが一致した。

従ってV/C双方が不可欠な周期存在形は証明済みである。一方、一般Kollektiv、標準Necklace Splitting単独の予測力、非周期class、六値サイコロ、IIDや現実一般の運は引き続き未証明である。

この定義でのコイン・サイコロは、観測結果のalphabetである。コインなら$\mathcal A=\{0,1\}$、サイコロなら$\mathcal A=\{1,\ldots,6\}$とする。道具の名称だけから独立性や公平性を仮定しない。

時刻$n$までの履歴を$H_n=(X_1,\ldots,X_n)$、予測対象を

$$
Y_{n,m}=(X_{n+1},\ldots,X_{n+m})
$$

とする。$m=1$は次の一回、$m>1$は有限未来blockである。未来情報とは、結果を一つに決め打ちすることではなく、$Y_{n,m}$へ割り当てる条件付き分布が、基準情報$B_n$だけの場合から変わることを指す。

追加未来情報の判定は

$$
I(Y_{n,m};V_n,C_n\mid B_n)>0
$$

または、それと対応する真の条件付き予測のlog loss・Brier lossの狭義改善で行う。

## 四命題と現在の証明範囲

### N1 — Kollektiv型選択収束

周期ネックレス形: `PROVED FOR THE PREREGISTERED FINITE CONGRUENCE FAMILY`

非自明なコイン・サイコロ過程classと、結果前に固定した未来を見ない場所選択規則族が存在し、各選択部分列の相対頻度について明示された収束・安定条件が成り立つ。

有限場所選択プロファイル$V_n$は、単に履歴を符号化する特徴ではなく、その選択収束へ至る有限時点の観測量として定義できる。

この命題は、現在のPhase 2で使う4規則の8-tupleが、von Misesの無限Kollektiv条件を満たすとすでに証明した、という意味ではない。

### N2 — Necklace Splitting由来の公平構造予測

周期ネックレス形: `PROVED AS A BLOCK-CLASS COROLLARY, NOT FROM THE STANDARD THEOREM ALONE`

Necklace Splittingの公平分割構造から、実現した未来suffixを使わないprefix-only特徴$C_n$を導ける。さらに、単一の人工的な重み付け分布だけでなく、明示された過程classで

$$
I(Y_{n,m};C_n\mid B_n,V_n)>0
$$

となる条件を、Necklace Splittingの定理拡張または系として示せる。

公平分割の存在だけでは不十分である。どの存在・位置・切断数・配分が未来分布を制約するのかを、同じ仮定系の中で導く必要がある。

### N3 — V/Cによる最小causal state

周期ネックレス形: `PROVED AS A THREE-COORDINATE MINIMAL PREDICTIVE PARTITION IN THE STRENGTHENED CLASS`

二つの履歴$h,h'$について、全ての未来列$F$の条件付き分布が同じなら

$$
h\sim h'
\iff
P(F\mid H_n=h)=P(F\mid H_n=h')
$$

とし、この予測的同値類を$S_n$とする。causal stateは因果介入を意味する語ではなく、未来分布が同じ履歴をまとめた予測状態である。

ナッツ予想は、適切な$V_n,C_n$について

$$
\sigma(B_n,V_n,C_n)=\sigma(S_n)
$$

が成り立ち、同じ未来予測能力を保つ状態の中でこれ以上粗くできない、と予想する。

現在の312成分$C_6$のように全履歴をほぼ識別するだけでは、この命題の証明にならない。同じ未来分布を持つ履歴を統合し、低次元または有限記述の最小状態を得る必要がある。両必須相乗形の$(B,V,\bar C)$は位相causal stateと全単射だが、$4k$状態を$4k$状態へ写すためstate数圧縮とは呼ばない。

### N4 — 一般未来情報抽出

周期ネックレス形: `PROVED AGAINST Q_face; ZERO IMPROVEMENT AGAINST Q_run/Q_echo/Q_H`

N1–N3を同じ仮定系で満たす、単一の手作り有限分布ではないparameterizedな過程class$\mathcal P_{\mathrm{Nuts}}$が存在する。

そのclassでは、結果前固定の$B_n,V_n,C_n$を使う予測が、生成条件に適合した基準

$$
Q_0=P(Y_{n,m}\mid B_n)
$$

より期待proper lossを真に下げる。改善は複数の列長・parameter・未調整holdoutで再現し、完全履歴Bayesを超えるとは主張しない。

「一般」とは全ての確率過程を意味しない。少なくとも一つの人工分布ではなく、仮定とparameterで閉じた非自明な生成過程classを意味する。

## 既知IIDは負の対照

既知確率$p$のIIDコイン、または既知の出目確率ベクトル$p_1,\ldots,p_6$を持つIIDサイコロでは、過去の履歴だけから次の物理確率は変わらない。

$$
P(Y_{n,m}\mid B_n,V_n,C_n)=P(Y_{n,m}\mid B_n)
$$

したがって条件付き相互情報量とproper-risk改善は0である。これはナッツ予想の失敗ではなく、適用過程classの外側を固定する必須の負の対照である。

周期ネックレスclass以外の候補は、固定組成、未知parameterのmixture、Markovまたは高次文脈、潜在regime、経路依存、環境変化を含み得る。これらのより自然なclassで四命題が同時に成立するかは未証明である。

## Phase 2有限存在定理との関係

[Phase 2有限存在定理](strong-nuts-information-theorem.md)は、長さ12・固定6/6の明示分布で、Project固有の$V_6,C_6$が圧縮baselineの捨てた情報を回収し、$Q_N$が$Q_0$より小さいproper riskを持つことを証明した。

これはN4の「追加情報が存在し得る」に対する有限witnessである。しかし、次をまだ満たさない。

- $V_6$のKollektiv収束を証明していない。
- $C_6$の予測力をNecklace Splitting定理から一般に導いていない。
- $(B_6,V_6,C_6)$の最小causal state性を証明していない。
- 単一の明示分布を超えるparameterizedな過程classを与えていない。

よってPhase 2はナッツ予想の本体を証明したものではなく、証明可能性を示す支持例として保持する。

## 証明済みと呼ぶための合格条件

1. N1–N4が同一の生成過程classと同一の情報締切で定式化される。
2. コインまたはサイコロの少なくとも一方で、単一分布ではないparameterized classを与える。
3. Vの規則族と収束概念を結果前に固定する。
4. Cを実現suffixなしで計算し、Necklace Splittingとの論理的導出を示す。
5. $(B,V,C)$が未来予測に十分かつ最小であることを証明する。
6. $I(Y;V,C\mid B)>0$またはproper-riskの狭義改善を示す。
7. IID負の対照で改善0を示す。
8. 完全履歴Bayesを超えない情報境界を保つ。
9. 独立実装、複数parameter、holdoutで再現する。

一条件でも欠ける場合は、四命題の一部支持または有限存在結果であり、ナッツ予想全体の証明とは呼ばない。

## 次の証明順序

1. [Kollektiv仮想収束点抽出仮説](virtual-kollektiv-convergence-point-hypothesis.md)を、非周期classで反証可能に検証する。
2. fixed-composition Markov bridgeまたはlatent-regime classを第一候補として選ぶ。
3. $N$、切断数・位置、有限$V_n$から低次元な仮想収束尺度を導く。
4. $V$単独、$(V,N,G)$、full history、真のcausal-state partitionを比較する。
5. 周期classで証明した両必須性が非周期classでも再現する条件を探す。
6. 二値で成立後、六値サイコロへ一般化する。

## 関連する証拠

- [統合形の証明状態](../referent-table-three-theory-proof-status.md)
- [Phase 2有限存在定理](strong-nuts-information-theorem.md)
- [Phase 2 exact結果](../results/strong_nuts_phase2_exact.json)
- [周期ネックレス形ナッツ定理](cyclic-necklace-nuts-theorem.md)
- [最終未調整holdout](../results/cyclic_necklace_final_holdout_result.json)
- [周期ネックレス両必須相乗形ナッツ定理](cyclic-necklace-synergy-nuts-theorem.md)
- [両必須相乗形exact結果](../results/cyclic_necklace_synergy_exact.json)
- [両必須相乗形の最終未調整holdout](../results/cyclic_necklace_synergy_final_holdout_result.json)
- [Kollektiv仮想収束点抽出仮説](virtual-kollektiv-convergence-point-hypothesis.md)
- [先行研究調査](nuts-conjecture-prior-art.md)
- [関連研究](related-work.md)
