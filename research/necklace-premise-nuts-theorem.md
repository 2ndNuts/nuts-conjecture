# ネックレス前提形ナッツ定理

状態: 解析の証明と、登録した条件での実装Aの計算まで（二つの実装の一致は、8.3節の手順で Commander が照合する）  
意味対象表: [`referent-table-necklace-premise-nuts-theorem-20261125.md`](../referent-table-necklace-premise-nuts-theorem-20261125.md)（第3版）  
契約: [Task Contract](../tasks/necklace-premise-nuts-theorem-20261125/task-contract.md)、[Design Contract](../tasks/necklace-premise-nuts-theorem-20261125/design-contract.md)、[採用案](../tasks/necklace-premise-nuts-theorem-20261125/adopted-proposal.md)  
証明のもと: [提案A](../tasks/necklace-premise-nuts-theorem-20261125/proposals/proposal-a.md)、[提案B](../tasks/necklace-premise-nuts-theorem-20261125/proposals/proposal-b.md)  
実装A: [`experiments/necklace_premise_nuts_theorem.py`](../experiments/necklace_premise_nuts_theorem.py)、[`tests/test_necklace_premise_nuts_theorem.py`](../tests/test_necklace_premise_nuts_theorem.py)  
実装B: `experiments/necklace_premise_nuts_theorem.mjs`、`tests/necklace_premise_nuts_theorem_node.test.mjs`  
登録した条件: [`registered-request.json`](../tasks/necklace-premise-nuts-theorem-20261125/checks/registered-request.json)  
登録した条件の結果: [`results/necklace_premise_nuts_theorem_exact.json`](../results/necklace_premise_nuts_theorem_exact.json)  
未調整holdoutの事前登録と結果: `results/necklace_premise_nuts_theorem_holdout_preregistration.json`、`results/necklace_premise_nuts_theorem_holdout_result.json`  
既存研究との対応: [今回足した対応表](../tasks/necklace-premise-nuts-theorem-20261125/literature/claims.md)、[偏差帯形の対応表](../tasks/band-nuts-theorem-20261125/literature/claims.md)、[未知回転形の対応表](../tasks/unknown-rotation-nuts-theorem-20261125/literature/claims.md)、[公平切断形の対応表](../tasks/fair-cut-nuts-theorem-20261125/literature/claims.md)  
前の定理: [偏差帯形](band-nuts-theorem.md)、[未知回転形](unknown-rotation-nuts-theorem.md)、[公平切断形](fair-cut-nuts-theorem.md)、[周期ネックレス形](cyclic-necklace-nuts-theorem.md)、[両必須相乗形](cyclic-necklace-synergy-nuts-theorem.md)

この文書は、封印するファイルの一つである。封印の後に行う未調整holdoutと、Reviewerの評価の結果は、この文書には書かない。

**つまり.** 首飾り（二値の列）について、「どの偶数個の区間も、真ん中の一本で、偶奇が許す限り公平に切れる」という切れ方の条件だけを仮定に置く。時刻をずらしても法則が変わらない過程がこの条件を満たすなら、その首飾りは、針を毎回同じ角度だけ回して作る列になり、針の最初の位置の選び方（一様）まで決まる。回す角度の選び方は決まらない。

**境界.** この仮定は、Necklace Splitting の定理（公平な分け方が在ること）より強い条件である。定理だけからは、未来の候補は一つも除かれず、予測は出ない。この定理は、既存の理論（balanced な語、回転で作る列）の系であり、新規性と固有性を主張しない。

**名前の読み方.** 「ネックレス前提形ナッツ定理」という名前は、ナッツ予想の統合形の合格を意味しない。Necklace Splitting の定理から予測が出た、という意味でもない。統合形（選択収束、公平構造による予測、最小の予測状態、基準を上回る未来情報が同時に成り立つ形）が証明済みである族は、周期ネックレスの族のままである。この定理が示すのは、前の三つの定理が仮定に置いた「回転で作る列である」を、首飾りの切れ方の条件と定常性に置き換えられることと、置き換えられる範囲である。この定理を引く別の文書は、ここに示した範囲より強いことを書かない。

## 1. 結論

最初に、この定理の境界を七つ書く。

1. 既存の理論（balanced な語、回転で作る列、回転の一意エルゴード性）の系である。固有性と新規性を主張しない。Necklaceならではの優位も主張しない。
2. 仮定は、Necklace Splitting の定理より強い。定理が保証するのは、切れ目2本以内の公平な分け方が在ることで、この存在だけからは、未来の候補は一つも除かれない（K12 の3。反証の探索の境界 B5）。仮定は、その分け方が、どの区間でも、真ん中の一本であることを求める。位相の定理（Borsuk–Ulam）は、証明に使わない。
3. 仮定は、未来の全ての区間についての、生成の法則への条件である。入れた条件であり、観測した有限の列からは確かめられない。観測した列が中央公平でも、先へ伸ばせない語が在る（K2 の4、6）。
4. 傾き（1の頻度）の分布は、仮定から決まらない（K6 の3）。基準との比較の値は、傾きの分布を入れて初めて出る（K11）。仮定だけで決まる族の全体には、どの基準に対しても改善が0の成員がある（傾きが一点0の過程など）。
5. 片側に無限に続く列では、傾きが有理数のとき、回転で作る列になるとは限らない（`1000…`。K4 の3）。回転で作る列になるのは、傾きが無理数の列と、定常な過程（確率1で）である。
6. 状態は列と一対一で、列の全体を使う予測が、今回の予測そのものである。新しい特徴は置かない。列の全体を使う予測を上回る主張は無い。
7. 偶然は、傾きと位相（最初の位置）だけにある。この二つを知れば未来は決まる。過去が未来を変える効果は無い。

そのうえで、次を証明する。

> **ネックレス前提形ナッツ定理**
> 二値の列（首飾り）の偶数長の区間のうち、1の数が偶数のもの（二人・二色の Necklace Splitting の定理が当てはまる区間）を考える。「そのような区間の全部で、真ん中の一本の切れ目が、二色ともちょうど半分に分ける」という条件を、偶数の区間だけの形と呼ぶ。
>
> 1. （仮定の二つの書き方）偶数の区間だけの形は、「全ての偶数長の区間で、前半と後半の1の数の差が1以下」（中央公平）と同値である。有限の語でも、無限の列でも成り立つ（K1）。
> 2. （列）右に無限に続く中央公平な列には、1の頻度 $\gamma$ が在り、どの区間でも、1の数と $\gamma\times$（長さ）の差は1以下である。この列は balanced である（同じ長さのどの二つの区間でも、隣り合っていなくても、1の数の差が1以下）。逆に、balanced な列は中央公平で、回転で作る列は、どの傾きでも balanced である。$\gamma$ が無理数なら、列は傾き $\gamma$ の回転で作る列である。$\gamma=p/q$ なら、長さ $q$ の区間の1の数が $p$ でない位置（欠け）は高々1個で、その先は周期 $q$ である（K2、K3、K4、K5）。
> 3. （有限の語）長さ $M\ge n+\lfloor n/3\rfloor$ の中央公平な語の、先頭 $n$ 個は balanced である。$n\ge9$ では、この余地は最良である。どの長さ $n\ge6$ にも、中央公平で balanced でない語が在る（K2 の3′、6）。
> 4. （過程）定常な二値の過程が確率1で中央公平であることと、その法則が、位相が一様な回転の過程 $\mathcal S_\gamma$ の、傾き $\gamma$ についての混合であることは、同値である。位相が一様であることは、定常性から出る。傾きの分布は、どの分布でもよく、仮定から決まらない（K6）。
> 5. （コイン）定常なコインの過程で、反転の首飾りが確率1で中央公平なものは、回転コイン族の、回転数についての混合（回転数の既約分母が奇数のときは、二つの成分の混合）に限る。回転数が $\frac1{4k}$ の一点なら、周期ネックレスの族である（K7）。既存の五つの定理の仮定のうち、族を決める部分は、この条件に置き換えられる。回転数についての知識と分布は、置き換えられない（K8）。
> 6. （続くことのできる列）定常で確率1で中央公平な過程では、観測した長さ $n$ の列は balanced で、後に続くのは balanced な延長に限る。列の種類は $g(n)$ 以下（$n\ge2$ なら $n^3$ 以下）、次の一個が決まらない列は $r(n)$ 個以下である。真の法則を知っている予測のBrier risk $R_H(n)$ は、$n$ について増えず、$n\ge1$ なら $\frac{3\log_2(n+1)}{4(n+1)}$ 以下である。この上界は、傾きの分布に依らない（K9、K10）。
> 7. （傾きが一様な場合）傾きが $(a,b)$ の上で一様なら、$R_H(n)$ が、何も使わない基準より狭義に小さいのは、$n\ge2$ のとき、または $n=1$ で全域でないとき、かつそのときに限る。直近 $k$ 個の基準のriskは $R_H(k)$ である。値は、玉 $n$ 個がコイン $n+1$ 枚に当たる対応で、未知回転形の定理の値に読み替えられる（K11）。
> 8. （段階）ずれを2まで許すと、定常性と頻度を決めても、法則も未来も決まらない（頻度が $\frac12$ で、全ての $n$ で $R_H(n)\ge\frac18$ の過程が在る）。公平な分け方が在ることだけでは、どの列も除かれない（K12）。

独立な公平コインを負の対照にする。独立な公平コインでは、どの区分でも次の一個の確率は $\frac12$ で、先頭 $n$ 個が中央公平である確率は0へ向かう。独立な公平コインは、今回の族の外にある（K13）。

仕組みは一つの恒等式である。同じ長さの離れた二つの窓の、1の数の差の2倍は、三つの偶数長の区間の、真ん中の切れ目でのずれの和と差で書ける（K0）。このため、隣どうしの公平さが、離れた窓どうしの公平さになる。balanced な語は多項式個しか無いので、法則が何であっても、列の全体を使う予測のriskは0へ向かう。

`harness/EVALUATION.md` の「統合形を証明済みとする合格条件」の六項目との対応は、4節に書く。見込みは、項目1と項目2が部分的、項目3が満たさない（文言）、項目4が条件つきである。この文書は、確定した判定を書かない。周期を持たない族で統合形が証明済みである、とは書かない。

採用案が足した命題（K0 の5、K2 の3′・6・7、K4 の2′、K10 の補足）は、二つの提案が独立に導いたものである。この文書では、証明を一段ずつ確かめながら書き直した。独立の評価（Reviewer）は、まだ受けていない。どれかが通らなければ、その命題だけを取り下げて、設計の形（余地 $2n-4$、欠けは高々 $q$ 個）へ戻す。設計の命題は、足した命題に依っていない。

## 2. 土台にした既存の定理

原文のファイルと行は、[今回足した対応表](../tasks/necklace-premise-nuts-theorem-20261125/literature/claims.md)、[偏差帯形の対応表](../tasks/band-nuts-theorem-20261125/literature/claims.md)、[未知回転形の対応表](../tasks/unknown-rotation-nuts-theorem-20261125/literature/claims.md)、[公平切断形の対応表](../tasks/fair-cut-nuts-theorem-20261125/literature/claims.md)から引く。「今回」のファイルは `tasks/band-nuts-theorem-20261125/literature/sources/` の下、「前回」のファイルは `tasks/nuts-close-reverification-20261124/imozuru/sources/` の下にある。新しく取得した原文は無い。「再掲」は、定理を述べ直している別の文献で確かめたことを表し、原典で確かめたことにはならない。`lothaire-acw-ch2-sturmian-words.txt` は、取得のときに文字の一部が欠けている。

| 既存の定理 | 使う命題 | 対応表 | ファイル | 行 | 種類 |
| --- | --- | --- | --- | --- | --- |
| 入れ子の情報と proper score（log lossとBrier lossの情報価値） | P0、K10 | — | `research/strong-nuts-information-theorem.md`（定理1、定理2。`harness/MEMORY.md` の M-009） | — | Projectの中の証明 |
| 各色の個数が人数で割り切れるネックレスには、切れ目 $(k-1)d$ 本以内の公平な分割が在る（Alon、Theorem 1.1） | 仮定の定義、K1 の3、K12 の3 | 偏差帯形の表の D 節 | 前回 `alon-1987-splitting-necklaces.txt` | 36-37 | 原典 |
| 二色なら、切れ目二つで足りる（Alon–West、導入と Proposition 4.3） | 仮定の定義、K1 の3 | 公平切断形の表 | 前回 `alon-west-1986-borsuk-ulam-bisection-necklaces.txt` | 58-60、187-199 | 原典 |
| 力学的な語の定義（切り捨ての形と切り上げの形） | 3.1節の定義、K5 | 偏差帯形の表の D 節 | 今回 `lothaire-acw-ch2-sturmian-words.txt` | 311-318 | 再掲（教科書の章） |
| 語の集合が balanced でないことは、回文 $w$ で $0w0$ と $1w1$ の両方が入るものが在ることと同値である（Proposition 2.1.3） | K2 の背景 | 今回の表 | 同上 | 136-138 | 再掲 |
| balanced な無限の語では、先頭の1の割合が収束する（Corollary 2.1.8） | K3 の背景 | 今回の表 | 同上 | 245-247 | 再掲 |
| balanced な無限の語の傾きが有理数であることは、語がやがて周期的になることと同値である（Proposition 2.1.11） | K4 の2 | 今回の表 | 同上 | 287-288 | 再掲 |
| Sturm 列、balanced で周期的でない語、無理数の傾きの力学的な語の同値（Theorem 2.1.13） | K4 の1の背景 | 偏差帯形の表の D 節 | 同上 | 516-519 | 再掲（証明つき） |
| 力学的な語は balanced である（Lemma 2.1.14） | K5 の背景 | 未知回転形の表 | 同上 | 523-525 | 再掲（証明つき） |
| balanced な無限の語は、周期的でなければ無理数の傾きの回転で作る語で、純粋に周期的なら有理数の傾きの回転で作る語である（Lemma 2.1.15） | K4 の1、K6 の背景 | 今回の表 | 同上 | 542-543 | 再掲 |
| 傾きが有理数のとき、balanced な無限の語が回転で作る語になるとは限らない（Example 2.1.16） | K4 の3 | 今回の表 | 同上 | 582-585 | 再掲 |
| 有限の語が balanced であることは、ある Sturm 列の部分語であることと同値である（Proposition 2.1.17） | K9 | 未知回転形の表 | 同上 | 606-607 | 再掲（証明つき） |
| balanced な有限の語は、右にも左にも balanced のまま延ばせる | K9 | 今回の表 | 同上 | 1350-1353 | 再掲 |
| 長さ $m$ の balanced な語の数は $1+\sum_{i=1}^m(m+1-i)\varphi(i)$（Theorem 2.2.36） | K9 | 未知回転形の表 | 同上 | 1396-1401 | 再掲（証明つき） |
| $0w$ も $1w$ も balanced になる長さ $n$ の語 $w$ の数 $r(n)$ は、$r(n+1)=r(n)+\varphi(n+2)$ を満たす（同じ定理の証明） | K9 | 今回の表 | 同上 | 1402-1404 | 再掲 |
| 補数について対称で、長さ $n$ の部分語がちょうど $2n$ 種類である二値列は、隣どうしの差の列が無理数の Sturm 列であるものに限る（Rote、Theorem 3） | K7 の背景 | 偏差帯形の表の D 節 | 今回 `rote-1994-sequences-subword-complexity-2n.txt` | 635-637 | 原典 |
| 無理数の傾きを持つ一次の列は一様に分布する（Weylの一様分布定理。無理数の回転で変わらない確率測度が一様分布だけであることと、同じ内容） | K6 の背景（命題には使わない） | 偏差帯形の表の C 節 | 今回 `tao-254b-notes1-equidistribution.md` | 50、96、102 | 再掲（講義録。証明は載っていない） |
| 偏差帯形ナッツ定理の R0、R1 の2、R3 | K7、K8 | — | `research/band-nuts-theorem.md` | — | Projectの中の証明。使う部分は、この文書の中で証明し直す |
| 未知回転形ナッツ定理の M0 の1、M2、M6 の3、M7 の3と4 | K9、K10、K11 | — | `research/unknown-rotation-nuts-theorem.md` | — | Projectの中の証明。命題の番号で引く |

既存の記述に在るのは、balanced と回転で作る語の同値（周期的でない場合）、傾きが在ること、有理数の傾きではやがて周期的になること、回転で作る語にならない例、balanced な語の数と、延ばせることである。今回足すのは、次の三つである。条件を「同じ長さのどの二つの区間でも」から「隣り合う二つの区間だけ（真ん中の一本）」に弱めても、無限に続く列では同じになること。定常性から位相の分布が決まること（回転の一意エルゴード性と同じ内容を、Fourier 係数の比較で導く）。これをコインの反転の首飾りに当てた言い換え。足した部分も、初等的な恒等式と既存の記述から出る系であり、新規性は主張しない。

隣り合う区間だけの条件から balanced を導く文と、余地 $n+\lfloor n/3\rfloor$ に当たる文が、既存研究に在るかは、標準の検索（Commander が2回、設計が2回、提案Aが2回、提案Bが3回。一般の数学の語だけを使った）の範囲では、見つかっていない。原文は取得していない。初等的な恒等式から出るので、既に知られている可能性がある。K2 の7の証明の中の議論は、互いに素な二つの周期を持つ語についての既知の議論と同じ形である（該当の原文の行は、確かめていない）。K4 の2′は、既存の理論の、やがて周期的だが周期的でない balanced な語（skew な語）に当たる。この分類は Morse–Hedlund のものと紹介されているが、原文は取得していない。

予測の根拠に使わない定理: 公平な分割の存在（Alon、Alon–West）は、仮定を定理の言葉で書くためにだけ引く。分割が在ることは、未来の候補を除かない。

取得していない原典: Morse–Hedlund（1940）、Coven–Hedlund（1973）。skew な語についての文献。Weyl（1916）。定理の文は、上の再掲で確かめた。

## 3. 記号、命題と証明

### 3.1 記号

添字は全て0始まり。$\mathrm{frac}(z)=z-\lfloor z\rfloor$。意味対象表の1節から3節は傾きを $\alpha$ と書くが、この文書は、コインの回転数 $\alpha$ と区別するために、首飾りの傾き（1の頻度）を $\gamma$ と書く。反転の首飾りでは $\gamma=\beta=2\alpha$ である。

| 記号 | 定義 |
| --- | --- |
| 首飾り $y$、$S(n)$ | 二値の列 $y_0,y_1,\dots$。有限の語は $y_0..y_{M-1}$。$S(0)=0$、$S(n)=y_0+\dots+y_{n-1}$ |
| 区間（窓）$[s,s+L)$、$c(s,L)$ | 位置 $s,\dots,s+L-1$。$c(s,L)=S(s+L)-S(s)$ は、その中の1の数 |
| 符号つきの中央のずれ $\Delta(s,L)$ | 偶数長の区間 $[s,s+2L)$ の、後半の1の数から前半の1の数を引いた値。$\Delta(s,L)=S(s+2L)-2S(s+L)+S(s)$。意味対象表の「中央のずれ」は、この絶対値である。公平切断形の定理の $d(0)$ とは符号が逆で、絶対値は同じ |
| ずれ $C$ までの中央公平 | 語に含まれる全ての偶数長の区間で $\lvert\Delta(s,L)\rvert\le C$。$C=1$ が中央公平 |
| 偶数の区間だけの形 | $c(s,2L)$ が偶数である全ての偶数長の区間で $\Delta(s,L)=0$ |
| 窓のずらしの差 $\mu_{L,D}(i)$ | 長さ $L$ の窓を $D$ だけずらしたときの、1の数の差。$\mu_{L,D}(i)=c(i+D,L)-c(i,L)$。設計の K0 が $\mu$ と書いた量である（傾きの分布 $\mu$ と区別するために、添字を付ける）。$m=\min(L,D)$、$X=\max(L,D)$ |
| 窓の差が $D$ 以下 | 同じ長さのどの二つの区間でも、1の数の差が $D$ 以下。$D=1$ が balanced |
| 頻度（傾き）$\gamma$、超過 | $\gamma=\lim S(n)/n$。$e(n)=S(n)-\gamma n$、$E(s,L)=c(s,L)-\gamma L=e(s+L)-e(s)$。$\underline e=\inf_{n\ge0}e(n)$ |
| 回転で作る列 $\ell_{\gamma,\rho}$、$\ell'_{\gamma,\rho}$ | 切り捨ての形 $\ell_{\gamma,\rho}(t)=\lfloor\gamma(t+1)+\rho\rfloor-\lfloor\gamma t+\rho\rfloor$。切り上げの形 $\ell'$ は、床を天井に替えたもの。$0\le\gamma\le1$。$\rho$ が位相（最初の位置） |
| $\mathcal S_\gamma$、$\mathcal S_\mu$、$\mathcal S_{a,b}$ | $\theta\sim\mathrm{Unif}[0,1)$ として、$y=\ell_{\gamma,\theta}$ の法則が $\mathcal S_\gamma$（位相が一様な回転の過程）。$\mathcal S_\mu=\int\mathcal S_\gamma\,d\mu(\gamma)$。$\mu$ が $(a,b)$ 上の一様分布のとき $\mathcal S_{a,b}$ |
| コイン $x_t$、二つの首飾り | 反転の首飾りは $y_t=\mathbf 1\{x_{t+1}\ne x_t\}$（前の定理の $f_{t+1}$）。面の首飾りは $y_t=x_t$ |
| $\mathcal R_\alpha$、$\mathcal R^\pm_\alpha$ | 回転コイン族 $x_t=\mathbf 1\{\mathrm{frac}(\Phi+t\alpha)\ge\frac12\}$、$\Phi\sim\mathrm{Unif}[0,1)$。この文書では $0\le\alpha\le\frac12$ まで延ばす。$\alpha$ の既約分母 $q_\alpha$ が奇数のとき、$\Phi$ を $\{\mathrm{frac}(q_\alpha\Phi)\ge\frac12\}$ の上で一様にしたものが $\mathcal R^+_\alpha$、残りの上で一様にしたものが $\mathcal R^-_\alpha$。$\mathcal R_\alpha=\frac12\mathcal R^+_\alpha+\frac12\mathcal R^-_\alpha$ |
| $g(n)$、$r(n)$ | $g(n)=1+\sum_{i=1}^{n}(n+1-i)\varphi(i)$（長さ $n$ の balanced な語の数。$\varphi$ は Euler の関数）。$r(n)=\sum_{i=1}^{n+1}\varphi(i)=g(n+1)-g(n)$ |
| $\varphi_{a,b}(q)$、$W_{a,b}(n)$ | $\varphi_{a,b}(q)=\#\{p:\gcd(p,q)=1,\ a<p/q<b\}$（端は含まない）。$W_{a,b}(n)=(n+1)+\sum_{q=2}^{n}(n+1-q)\varphi_{a,b}(q)$。$W_{0,1}(n)=g(n)$ |
| $B_C$、$\sigma(n)$ | $B_C=\max(\lfloor3C/2\rfloor,\,2C-1)$（$C=1,2,3$ で $1,3,5$）。$\sigma(n)$ は、そろい始める長さ（K2 の6） |
| 組の語、組の過程 | `01` か `10`（組）を並べた列を、0個か1個ずらして読んだもの。組の過程は、各組を独立に公平に選び、ずらしを公平に選ぶ |
| risk | $\pi_G=P(y_n=1\mid G)$、$R(G)=E[\pi_G(1-\pi_G)]$（Brier risk）。$R_{\log}(G)=E[h_2(\pi_G)]$（log risk、底2。$h_2(\pi)=-\pi\log_2\pi-(1-\pi)\log_2(1-\pi)$）。$R_H(n)$ は、列の全体 $y_0..y_{n-1}$ を使う予測のBrier risk |

「真ん中の切れ目」は、偶数長の区間を前半 $L$ 個と後半 $L$ 個に分ける一本の切れ目で、二人は前半と後半を一つずつ取る。「欠け」は、傾きが $p/q$ の列で、長さ $q$ の区間の1の数が $p$ でない、区間の始まりの位置である（K4）。

例（語 `001011`）。$S=(0,0,0,1,1,2,3)$。長さ4の区間は `0010`、`0101`、`1011` で、前半と後半の1の数は $(0,1)$、$(1,1)$、$(1,2)$。全体は `001` と `011` で $(1,2)$。どの偶数長の区間でも、ずれは1以下なので、中央公平である。一方、`00` と `11` を含むので、balanced ではない。

**基準予測.** どの基準も、その基準が使う情報のもとでの真の条件付き確率である。$\frac12$ の固定値を比べる相手にしない。新しい特徴は置かない。首飾りの切れ方は、特徴ではなく、族を決める仮定の側に在る。

| 名前 | 使う情報 | 扱い |
| --- | --- | --- |
| `none` | 何も使わない | 主張する（K11 の2と3） |
| `last` | 直前の一個 $y_{n-1}$ | 主張する（K11 の2と4。直近1個の基準である） |
| `count`、`count_last`、`run` | 1の数、1の数と直前の一個、直前の一個と末尾の連の長さ（末尾から同じ玉が続く個数。$y_{n-1}$ を含めて数える） | 値を報告するだけ |
| `markov_k` | 直近 $k$ 個（$k=2,4,7$ のうち $n$ 以下のもの） | 主張する（K11 の2） |
| `full_history` | 列の全体 | 今回の予測そのもの（仮定のもとでの真の条件付き確率） |

「個数」は、首飾りの1の数である。反転の首飾りでは、反転の数になる。未知回転形の定理の `count`（コインの表の数）とは、別の基準である。

**命題の一覧.** 番号は、JSONの `checks` と test の名前で同じものを使う。

| 番号 | 内容 | 対象 | 出どころ |
| --- | --- | --- | --- |
| P0 | 入れ子の情報とrisk | — | 道具 |
| K0 | 三本の切れ目の恒等式、二倍の恒等式 | 任意の数の並び | 設計。5は採用案が足した（提案Bの2.2節） |
| K1 | 仮定の二つの書き方は同じ | 有限の語と無限の列 | 設計 |
| K2 | 中央公平なら、窓の数がそろう。余地と最良性 | 有限の語と無限の列 | 設計。3′、6、7は採用案が足した（提案Aの1.2節、提案Bの2.2節） |
| K3 | 頻度が在り、どの区間も $C$ 以内 | 無限の列 | 設計 |
| K4 | 無限に続く中央公平な列の形 | 無限の列 | 設計。2′は採用案が足した（提案Aの1.3節、提案Bの2.3節） |
| K5 | 回転で作る列は中央公平 | 全ての傾き | 設計 |
| K6 | 定常性が位相を決める | 定常な過程 | 設計 |
| K7 | コインの反転の首飾り | 定常なコインの過程 | 設計 |
| K8 | 既存の定理の仮定を置き換えられる範囲 | 五つの定理 | 設計（4節に書く） |
| K9 | 続くことのできる列 | 定常な過程 | 設計 |
| K10 | 傾きの分布に依らないriskの上界 | 定常な過程 | 設計。補足は採用案が足した（提案Aの1.6節） |
| K11 | 傾きが一様な場合 | $\mathcal S_{a,b}$ | 設計 |
| K12 | 段階（真ん中の一本、ずれ2まで、在ることだけ） | — | 設計。周期の列の例は採用案が足した |
| K13 | 負の対照 | 独立な公平コイン | 設計 |

計算で確かめる方法が無い命題がある。無限の列についての命題（K2 の2、K3 の1と2、K4、K6 の2の一意性、K7 の1の一意性）である。これらは、解析の導出だけである。計算で確かめるのは、有限の面（K2 の3と3′、K3 の3、K5、K6 の3、K7 の2と3と5）である。K10 の不等式は、対数を使わない弱い形で確かめる。

### 3.2 共通の道具

#### P0 — 入れ子の情報と proper score（既知）

- **仮定.** $Y=y_n$ とする。$G$ と $G'$ は同じ確率空間の上の確率変数で、$G$ は $G'$ の関数である。予測は真の法則のもとでの条件付き確率 $\pi_G=P(Y=1\mid G)$、$\pi_{G'}=P(Y=1\mid G')$ である。
- **結論.** $R(G)-R(G')=E[(\pi_{G'}-\pi_G)^2]\ge0$、$R_{\log}(G)-R_{\log}(G')=I(Y;G'\mid G)\ge0$。二つの差は、$P(\pi_{G'}\ne\pi_G)>0$ のとき、かつそのときに限り正になる。
- **証明.** $E[(Y-\pi_G)^2\mid G]=\pi_G(1-\pi_G)$ なので $R(G)=E[\pi_G]-E[\pi_G^2]$。$G$ は $G'$ の関数だから、条件付き期待値の入れ子により $\pi_G=E[\pi_{G'}\mid G]$ で、$E[\pi_G]=E[\pi_{G'}]$、$E[\pi_{G'}\pi_G]=E[\pi_G^2]$。したがって $R(G)-R(G')=E[\pi_{G'}^2]-E[\pi_G^2]=E[(\pi_{G'}-\pi_G)^2]$。log risk は $R_{\log}(G)=H(Y\mid G)$ で、差は $H(Y\mid G)-H(Y\mid G')=I(Y;G'\mid G)=E\bigl[D_{\mathrm{KL}}(\mathrm{Bern}(\pi_{G'})\,\Vert\,\mathrm{Bern}(\pi_G))\bigr]$ である。二乗も KL divergence も非負で、0になるのは $\pi_{G'}=\pi_G$ のときに限る。$\square$
- **土台の定理.** `research/strong-nuts-information-theorem.md` の定理1と定理2。上の証明は条件付き期待値の入れ子だけを使うので、$G'$ が連続な量（傾きや位相）を含む場合にも、そのまま成り立つ。
- **確かめる check.** この命題だけを確かめる check は無い。`no_predictor_beats_full_history`、`full_history_risk_nonincreasing` と、出力の `comparisons` の `strict` が、この命題を使う。
- **境界.** 「差が正」は、Brier riskの差の厳密な比較一回で判定する。log riskの小数は、証拠に使わない。

### 3.3 命題

#### K0 — 三本の切れ目の恒等式

- **仮定.** $S(0),\dots,S(M)$ は任意の数の並び（二値の列の和でなくてもよい）。$c$ と $\Delta$ は、3.1節の式で定める。$i\ge0$、$L,D\ge1$、$i+L+D\le M$。$m=\min(L,D)$、$X=\max(L,D)$。
- **結論.**
  1. $\mu_{L,D}(i)=S(i+L+D)-S(i+D)-S(i+L)+S(i)$。$L$ と $D$ を入れ替えても同じ値である。二値の列では $\lvert\mu_{L,D}(i)\rvert\le m$。
  2. $L=D$ なら $\mu_{L,L}(i)=\Delta(i,L)$。
  3. （三本の切れ目）$L\ne D$ で $i+2X\le M$ なら $2\mu_{L,D}(i)=\Delta(i,L)+\Delta(i,D)-\Delta(i+2m,\ X-m)$。
  4. （鏡像）$b=i+L+D$ とおく。$L\ne D$ で $b-2X\ge0$ なら $2\mu_{L,D}(i)=\Delta(b-2L,L)+\Delta(b-2D,D)-\Delta(b-2X,\ X-m)$。
  5. （二倍の恒等式）$m<X$ なら $\mu_{2m,\,X-m}(i)=2\mu_{m,X}(i)-\Delta(i,m)-\Delta(i+X-m,\,m)$。
- **証明.**
  - 1: 定義から $\mu_{L,D}(i)=[S(i+D+L)-S(i+D)]-[S(i+L)-S(i)]$。右辺は $L$ と $D$ について対称である。二値の列では、二つの窓の1の数はどちらも $0$ 以上 $L$ 以下なので、差の絶対値は $L$ 以下で、対称性から $D$ 以下でもある。
  - 2: 1の式で $D=L$ とすると $S(i+2L)-2S(i+L)+S(i)$。
  - 3: 右辺を展開すると $[S(i+2L)-2S(i+L)+S(i)]+[S(i+2D)-2S(i+D)+S(i)]-[S(i+2X)-2S(i+X+m)+S(i+2m)]$。$\{2L,2D\}=\{2m,2X\}$ なので、$S(i+2L)+S(i+2D)$ は $S(i+2X)+S(i+2m)$ と消える。$X+m=L+D$ なので、残りは $2[S(i+L+D)-S(i+L)-S(i+D)+S(i)]=2\mu_{L,D}(i)$。
  - 4: 右辺を展開すると $2S(b)-2S(b-L)-2S(b-D)+[S(b-2L)+S(b-2D)]-[S(b-2m)+S(b-2X)]+2S(b-X-m)$。角括弧の二つは消え、$b-L=i+D$、$b-D=i+L$、$b-X-m=i$ なので、$2\mu_{L,D}(i)$ である。
  - 5: 左辺は $c(i+X-m,2m)-c(i,2m)=S(i+X+m)-S(i+X-m)-S(i+2m)+S(i)$。右辺は $2[S(i+m+X)-S(i+X)-S(i+m)+S(i)]-[S(i+2m)-2S(i+m)+S(i)]-[S(i+X+m)-2S(i+X)+S(i+X-m)]$ で、整理すると同じ式になる。$\square$
- **読み方.** 3 の三つの項は、区間 $[i,i+2L)$、$[i,i+2D)$、$[i+2m,i+2X)$ の、符号つきの中央のずれで、どれも $[i,i+2X)$ に収まる（4 では $[b-2X,b)$）。離れた二つの窓の比べ合いが、真ん中の切れ目三本ぶんで書ける。使えるのは、先（または手前）に $X-m$ 個ぶんの余地があるときだけである。5 は、左の窓に右隣を、右の窓に左隣を足して、長さ $2m$ の二つの窓に替える式である。使う区間 $[i,i+2m)$、$[i+X-m,i+X+m)$ は、二つの窓が張る区間 $[i,i+m+X)$ の中に在り、余地は要らない。
- **土台の定理.** 無し（恒等式）。ずらしの作用素を $T$、$\delta_L=T^L-1$ と書くと、3 は $2\delta_L\delta_D=\delta_L^2+\delta_D^2-(\delta_L-\delta_D)^2$ である。
- **確かめる check.** check は置かない。test（群「恒等式」）で、でたらめな整数の並びと、長さ12以下の全ての二値の語について、全ての $(i,L,D)$ で確かめる。
- **境界.** 初等的な恒等式で、新しい定理ではない。

#### K1 — 仮定の二つの書き方は同じ

- **仮定.** 任意の二値の語（有限でも無限でもよい）。
- **結論.**
  1. $\Delta(s,L)$ と $c(s,2L)$ は偶奇が同じである。
  2. 中央公平であることと、偶数の区間だけの形は、同値である。
  3. （Necklace Splitting の定理との関係）偶数長の区間で1の数が偶数のものは、二人・二色の定理が当てはまる区間で、定理は、切れ目2本以内の公平な分け方が在ることを保証する。中央公平は、そのような区間の全部で、真ん中の一本がその分け方になることを言う（公平切断形の定理の F1 の言葉で $d(0)=0$、$s^*=0$）。これは、「定理が当てはまるどの区間でも、切れ目が1本で足りる」と同じ条件である。1の数が奇数の区間には、ちょうど公平な分け方が無く、中央のずれ（絶対値）は1になる。
- **証明.**
  - 1: $\Delta(s,L)=c(s+L,L)-c(s,L)=c(s,2L)-2c(s,L)$。
  - 2: 中央公平なら、$c(s,2L)$ が偶数の区間で $\Delta$ は偶数（1）で、絶対値が1以下だから0である。逆に、偶数の区間だけの形を仮定して、$c(s,2L)$ が奇数の区間で $\lvert\Delta(s,L)\rvert=1$ であることを、$L$ についての帰納法で示す（偶数の区間では $\Delta=0$ なので、これで全ての区間が済む）。$L=1$ では、二個の玉が違う色なので成り立つ。$L\ge2$ では、両端の玉を一個ずつ外した区間 $[s+1,s+2L-1)$ を考える。その符号つきの中央のずれは $\Delta(s+1,L-1)=[c(s+L,L)-y_{s+2L-1}]-[c(s,L)-y_s]=\Delta(s,L)+y_s-y_{s+2L-1}$、1の数は $c(s,2L)-y_s-y_{s+2L-1}$ である。$y_s\ne y_{s+2L-1}$ なら、内側の区間は1の数が偶数なので $\Delta(s+1,L-1)=0$、したがって $\Delta(s,L)=y_{s+2L-1}-y_s=\pm1$。$y_s=y_{s+2L-1}$ なら、内側の区間も1の数が奇数で、$\Delta(s,L)=\Delta(s+1,L-1)$、帰納法の仮定から絶対値は1である。使った区間は、全部もとの区間の中に在るので、有限の語でも成り立つ。
  - 3: 一本の切れ目で二人に分けると、二人の取り分は、切れ目の左と右である。二色ともちょうど半分にするには、玉の数も半分ずつでなければならないので、切れ目は真ん中に限る。真ん中の一本が公平であることは $\Delta(s,L)=0$ である。1の数が奇数なら、1をちょうど半分に分けることはできず、2 から $\lvert\Delta\rvert=1$。$\square$
- **土台の定理.** 3 の「分け方が在ること」は、Alon–West（1986）の導入の文と Proposition 4.3（58-60行、187-199行、原典）。Alon（1987）の Theorem 1.1（36-37行、原典）。
- **確かめる check.** `even_count_form_equals_central_fair`（全ての語で、二つの形の真偽が同じ）、`necklace_bisection_exists`（1の数が偶数のどの語にも、半分の窓をずらした公平な分け方が在る）。どちらも `iid_control`。
- **境界.** 仮定は、定理が保証する存在より強い（切れ目の数が1で、位置が真ん中）。定理の系ではない。

#### K2 — 中央公平なら、窓の数がそろう

- **仮定.** 二値の語。$C\ge1$ は整数。$\mu_{L,D}(i)$、$m$、$X$ は K0 のもの。
- **結論.**
  - **1.** 語がずれ $C$ までの中央公平で、K0 の3（または4）の三つの区間が語に含まれるなら $\lvert\mu_{L,D}(i)\rvert\le\lfloor3C/2\rfloor$。$L=D$ で $[i,i+2L)$ が語に含まれるなら $\lvert\mu_{L,L}(i)\rvert\le C$。
  - **2.** （無限）右に無限に続く、ずれ $C$ までの中央公平な列は、窓の差が $\lfloor3C/2\rfloor$ 以下である。$C=1$ なら balanced。
  - **3.** （有限。余地 $2n-4$）長さ $M$ の、ずれ $C$ までの中央公平な語で、$M\ge\max(n,2n-4)$ なら、先頭 $n$ 個は、窓の差が $\lfloor3C/2\rfloor$ 以下である。$C=1$ なら、先頭 $n$ 個は balanced。
  - **3′.** （有限。余地 $n+\lfloor n/3\rfloor$）長さ $M$ の、ずれ $C$ までの中央公平な語で、$M\ge n+\lfloor n/3\rfloor$ なら、先頭 $n$ 個は、窓の差が $B_C$ 以下である。$C=1$ なら、先頭 $n$ 個は balanced。語を逆順にしても中央公平なので、3 と 3′ は、末尾 $n$ 個についても成り立つ。
  - **4.** （有限では成り立たない例）`001011` は中央公平だが、balanced でない。長さ5以下では、中央公平な語は全て balanced である。
  - **5.** （逆）balanced な語は中央公平である。したがって、右に無限に続く列では、中央公平と balanced は同じ条件である。
  - **6.** （最良性。$C=1$）「長さ $M$ の中央公平な語の先頭 $n$ 個が、必ず balanced になる」最小の $M\ge n$ を $\sigma(n)$ とする。$\sigma(n)=n$（$n\le5$）、$\sigma(8)=9$、ほかの $n\ge6$ では $\sigma(n)=n+\lfloor n/3\rfloor$ である（$\sigma(6)=8$、$\sigma(7)=9$、$n\ge9$ で $n+\lfloor n/3\rfloor$）。とくに、どの長さ $n\ge6$ にも、中央公平で balanced でない語が在る。
  - **7.** （崩れ方の形）中央公平な語が balanced でないのは、次の形の部分を含むとき、かつそのときに限る。長さ $u\ge2$ の塊が $t+1$ 個（$t$ は2以上の偶数）並び、塊の1の数が、ある $\kappa$ について $(\kappa-1,\kappa,\dots,\kappa,\kappa+1)$ か、その逆の $(\kappa+1,\kappa,\dots,\kappa,\kappa-1)$ である。
- **証明.**
  - 1: 三つの $\Delta$ は絶対値が $C$ 以下なので $\lvert2\mu_{L,D}(i)\rvert\le3C$。$\mu$ は整数である。$L=D$ の場合は K0 の2。
  - 2: 無限の列では、どの $i,L,D$ でも K0 の3の区間が列に含まれる。
  - 3: 先頭 $n$ 個に含まれる二つの窓 $[i,i+L)$、$[i+D,i+D+L)$（$i+L+D\le n$）をとる。$m=1$ なら K0 の1から $\lvert\mu\rvert\le1\le\lfloor3C/2\rfloor$。$L=D$ なら、$[i,i+2L)$ は先頭 $n$ 個に入り、$\lvert\mu\rvert\le C$。残りは $m\ge2$、$L\ne D$ である。$X\le n-m$ から $X-m\le n-2m\le n-4$ で、$i+2X=(i+X+m)+(X-m)\le n+(n-4)\le M$。1 が使える。
  - 3′: 先頭 $n$ 個の中の二つの窓（$i+L+D\le n$）で $\lvert\mu_{L,D}(i)\rvert\ge B_C+1$ だったとして、矛盾を導く。$B_C+1\ge2C$ である。$T=L+D$ とおき、組 $(L,D)$ を、小さいほう $m$ と大きいほう $X$ で持つ（K0 の1により、$\mu$ は入れ替えで変わらない）。
    - (a) $X>2m$ の間、K0 の5を使って $(m,X)$ を $(2m,X-m)$ に替え、大小を並べ直す。語はずれ $C$ までの中央公平なので、$\lvert\mu_{2m,X-m}(i)\rvert\ge2\lvert\mu_{m,X}(i)\rvert-2C\ge\lvert\mu_{m,X}(i)\rvert$（最後の不等号は $\lvert\mu\rvert\ge2C$ による）。つまり、差の絶対値は小さくならず、$2C$ 以上のままである。和 $T$ は変わらず、小さいほうは $\min(2m,X-m)>m$ と真に増えるので、有限回で $X\le2m$ になる。使う区間は $[i,i+T)$ の中だけで、先頭 $n$ 個に収まる。
    - (b) 止まったとき $m=X$ なら、二つの窓は隣り合い、$\lvert\mu\rvert=\lvert\Delta(i,m)\rvert\le C<2C$ で矛盾する。
    - (c) $m<X\le2m$ なら、$X\le2(T-X)$ から $X-m=2X-T\le T/3$ で、$X-m$ は整数だから $X-m\le\lfloor T/3\rfloor\le\lfloor n/3\rfloor$。$i+2X=(i+T)+(X-m)\le n+\lfloor n/3\rfloor\le M$ なので、K0 の3の三つの区間が語に入り、1 から $\lvert\mu\rvert\le\lfloor3C/2\rfloor\le B_C$。(a) で差は小さくなっていないので、矛盾する。
    - 逆順にした語では、$\Delta$ の符号が変わるだけなので、中央公平のままである。先頭の代わりに、語の途中の部分 $y[a,a+n)$ をとっても、右か左に $\lfloor n/3\rfloor$ 個の余地があれば、同じ結論になる（左の余地を使う場合は、(c) で K0 の4を使う）。
  - 4: `001011` は、3.1節の例のとおり、中央公平で、balanced でない。長さ5以下の語については、7 の形の部分は長さが $(t+1)u\ge6$ 以上なので、含むことができない。
  - 5: 中央公平は、隣り合う二つの窓（長さが同じで、ずらしが長さに等しい）だけを比べる条件である。無限の列については、2 と合わせて同値になる。
  - 7（中央公平で balanced でなければ、この形を含む）: 中央公平な語 $y$ の先頭 $n$ 個が balanced でないとする。先頭 $n$ 個に収まる組（$i+L+D\le n$）のうち $\lvert\mu_{L,D}(i)\rvert\ge2$ のものを考え、幅 $N=L+D$ が最小のものを一つとる。0と1を入れ替えても中央公平のままなので、$\mu_{L,D}(i)\ge2$ としてよい。
    - (a) $0<D'<D$ なら $\mu_{L,D}(i)=\mu_{L,D'}(i)+\mu_{L,D-D'}(i+D')$（窓を二段にずらす）。右辺の二つは、幅が $N$ より小さく、先頭 $n$ 個に収まるので、絶対値は1以下である。よって $\mu_{L,D}(i)=2$ で、二つとも1である。$\mu$ は $L$ と $D$ について対称なので、$L$ を二つに分けても同じことが言える。$D=1$ なら $\mu=y_{i+L}-y_i\le1$ なので、$D\ge2$。同じく $L\ge2$。$L=D$ なら $\mu=\Delta(i,L)$ で、絶対値が1以下になり、矛盾するので、$L\ne D$。
    - (b) (a) を $D'=1,\dots,D-1$ の順に読む。$\mu_{L,1}(i)=y_{i+L}-y_i=1$ から $y_i=0$、$y_{i+L}=1$。$\mu_{L,D'+1}(i)-\mu_{L,D'}(i)=y_{i+D'+L}-y_{i+D'}$ で、両方が1だから、$i<j<i+D-1$ で $y_{j+L}=y_j$。$\mu_{L,1}(i+D-1)=y_{i+N-1}-y_{i+D-1}=1$ から $y_{i+D-1}=0$、$y_{i+N-1}=1$。$L$ と $D$ を入れ替えた側から、$y_{i+D}=1$、$y_{i+L-1}=0$、$i<j<i+L-1$ で $y_{j+D}=y_j$。つまり、両端を除いた語 $z=y_{i+1}\cdots y_{i+N-2}$（$z_j=y_{i+1+j}$、長さ $N-2$）は、周期 $L$ と周期 $D$ を持ち、$z_{L-1}=z_{D-1}=1$、$z_{L-2}=z_{D-2}=0$ である。
    - (c) $L<D$ とし、$d=\gcd(L,D)$ とおく。周期 $L$ から、$z_j$ は $j$ を $L$ で割った余りで決まる（$N-2\ge L$ なので、全ての余りが現れる）。周期 $D$ は、$z_r=z_{r+D}$（$0\le r\le L-3$）として、余り $r$ を余り $(r+D)\bmod L$ に結ぶ。結び目が無いのは、余り $L-2$ と $L-1$ から出る二本だけである。$d=1$ とすると、余り $(D-1)\bmod L$ から $D$ ずつ足してたどった余りは $(jD-1)\bmod L$（$j=1,2,\dots$）で、$kD\equiv-1\pmod L$ となる最初の $k$（$1\le k\le L-1$）で余り $L-2$ に着く。それまでに通る余りは、$L-2$ でも $L-1$ でもない（$L-1$ になるのは $j\equiv0\pmod L$ のときである）ので、通った結び目は全部在る。すると $z_{D-1}=z_{L-2}$、つまり $1=0$ となって矛盾する。よって $d\ge2$。このとき、$r\mapsto r+D$ の巡回は $d$ 個（$d$ を法とする余りごとに一つ）で、結び目の欠ける二本（余り $L-2$ と $L-1$ から出るもの）は別の巡回に在る。どの巡回も、高々一本欠けるだけなので、つながったままである。したがって、$z_j$ は $j$ を $d$ で割った余りだけで決まり、余り $d-1$ で1、余り $d-2$ で0である。
    - (d) $u=d$、$t+1=N/u$ とおく（$L\ne D$ で、どちらも $u$ の倍数なので、$t+1\ge3$）。$z$ の一周期（余り $0,\dots,u-1$）の1の数を $\kappa$ とする。$y[i,i+N)$ を長さ $u$ の塊に切ると、最初の塊は、$y_i=0$ と、余り $0,\dots,u-2$ の $z$ で、1の数は $\kappa-1$。途中の塊は、一周期ぶんで $\kappa$。最後の塊は、余り $u-2$（値は0）を欠いた $z$ と、$y_{i+N-1}=1$ で、$\kappa+1$。
    - (e) $t+1$ が偶数なら、$y[i,i+N)$ の前半と後半の1の数の差が2になり、中央公平に反する。よって $t$ は偶数で、$t\ge2$。
  - 7（この形を含めば balanced でない）: $h=t/2$ とすると、前の $h$ 個の塊と後ろの $h$ 個の塊は、同じ長さ $hu$ の窓で、1の数は $h\kappa-1$ と $h\kappa+1$ である。差が2なので、balanced でない。この向きは、中央公平でない語でも成り立つ。
  - 3′ の別証（$C=1$）と、6 の上界: 中央公平な長さ $M$ の語の先頭 $n$ 個が balanced でないとし、7 の部分を $y[i,i+(t+1)u)$（$i+(t+1)u\le n$）とする。$h=t/2$、$L^*=hu$、$D^*=(h+1)u$ とおくと、$\mu_{L^*,D^*}(i)$ は、後ろの $h$ 個の塊と前の $h$ 個の塊の差で、2である。この組では $X-m=u$ なので、K0 の3が使えるのは $i+(t+2)u\le M$ のとき、K0 の4が使えるのは $i\ge u$ のときである。どちらかが使えれば $4=2\mu\le3$ で矛盾する。したがって、$i\le u-1$ かつ $i+(t+2)u\ge M+1$。$i+(t+1)u\le n$ と合わせて、$M+1\le\min\bigl((t+3)u-1,\ n+u\bigr)$ を得る。
    - $(t+1)u\ge3u\ge6$ なので、$n\le5$ では、このような部分は無い。よって、長さ5以下の中央公平な語は balanced で、$\sigma(n)=n$（$n\le5$）。
    - $n=8$ では、$(t+1)u\le8$ を満たすのは $(u,t)=(2,2)$ だけで、$M+1\le\min(9,10)=9$。よって $M\ge9$ なら balanced で、$\sigma(8)\le9$。
    - 一般に $u\le n/(t+1)\le n/3$ だから $M+1\le n+\lfloor n/3\rfloor$。よって $M\ge n+\lfloor n/3\rfloor$ なら balanced である（3′ の $C=1$ の場合が、もう一度出る）。
  - 6 の下界: 次の語が中央公平であることを示す。
    $$V_{L,z}=0^z\,1\,0^{L}\,1\,0^{L-1}\,1\,0^{L-2}\,1\,0^{L-1}\qquad(L\ge2,\ 0\le z\le L-2).$$
    長さは $4L+z$ である。1の位置を $p_0<p_1<p_2<p_3$ とする（$p_0=z$）。間隔は $L+1$、$L$、$L-1$ と一つずつ減り、語の右端（最後の位置の次）は $p_3+L$ である。偶数長の区間の前半を $H_1=[s,s+h)$、後半を $H_2=[s+h,s+2h)$、1の数を $k_1$、$k_2$ とする。
    - $k_1\ge k_2+2$ は起きない。$H_1$ の1を $p_a,\dots,p_b$ とすると（$k_1=b-a+1\ge2$）、$h\ge p_b-p_a+1$ で、$H_2$ の右端は $s+2h\ge(p_b+1)+h\ge p_b+(p_b-p_a)+2$ である。間隔が減るので、$1\le r\le\min(k_1-1,\,3-b)$ なら、$p_b$ の後ろの $r$ 個の間隔の和は、手前の $r$ 個の間隔の和より小さく、$p_{b+r}<p_b+(p_b-p_a)$。よって $p_{b+r}\in H_2$ で、$k_2\ge\min(k_1-1,\,3-b)$。$k_2\le k_1-2$ になり得るのは、$b=3$（$k_1\ge2$）か、$b=2$ かつ $k_1=3$ のときだけである。前者では $p_3-p_a\ge L-1$ から $s+2h\ge p_3+L+1$、後者では $p_2-p_0=2L+1$ から $s+2h\ge p_2+2L+3=p_3+L+4$ で、どちらも語の右端 $p_3+L$ を超える。
    - $k_2\ge k_1+2$ は起きない。$H_2$ の1を $p_a,\dots,p_b$ とすると（$k_2=b-a+1\ge2$）、$h\ge p_b-p_a+1$ で、$H_1$ の左端は $s\le p_a-h\le p_a-(p_b-p_a)-1$ である。$a\ge1$ なら、$p_a$ の手前の間隔は、後ろの間隔より1大きいので、$p_{a-1}=p_a-(p_{a+1}-p_a)-1\ge p_a-(p_b-p_a)-1\ge s$。$p_{a-1}$ は $H_2$ に入らないので $H_1$ に入り、$k_1\ge1$。したがって、$k_2=2$ で破れるのは $a=0$ のときだけで、そのとき $s\le z-(L+1)-1<0$ となって、語に収まらない。$k_2\ge3$ なら、$a=1$（$b=3$）で $s\le p_1-(p_3-p_1)-1=z+1-L<0$、$a=0$ では、もっと小さい。
    - $n=3L+r$（$r=0,1,2$）と書く。$r\ge1$ なら $V_{L,r-1}$ を、$r=0$ なら $V_{L,0}$ の先頭の1を除いた語（中央公平な語の部分なので、中央公平）をとる。長さは $n+L-1=n+\lfloor n/3\rfloor-1$ で、先頭 $n$ 個は、$0^L$ と $1\,0^{L-2}\,1$（どちらも長さ $L$ の窓で、1の数は0と2）を含み、balanced でない。$z=r-1\le L-2$ が要るので、とれないのは $(L,r)=(2,2)$、つまり $n=8$ だけである。$n=8$ では、$V_{2,0}=$ `10010110` が、長さ8の、中央公平で balanced でない語である。
    - 以上と、上界（3′ と、$n\le5$、$n=8$ の場合）から、6 が出る。どの $n\ge6$ にも、中央公平で balanced でない長さ $n$ の語が在る（上の語の先頭 $n$ 個。$n=8$ は `10010110`）。$\square$
- **土台の定理.** balanced でないことの特徴づけ（Proposition 2.1.3、136-138行、再掲）が、近い記述である。隣り合う窓だけの条件から balanced を導く文は、取得済みの原文には見つかっていない。上の証明は、引用に依らない。3′ は提案Bの2.2節、7 と 3′ の別証は提案Aの1.2節、6 の語の族は提案Bの $V_{L,z}$（提案Aの $W_g$、$1W_g$、$01W_g$ と同じ族）による。
- **確かめる check.** `long_extension_forces_balanced_prefix`、`short_extension_forces_balanced_prefix`、`window_difference_within_bound`、`window_difference_within_short_bound`、`stabilization_matches_formula`、`prefix_sets_contain_balanced`（`words`）、`balanced_implies_central_fair`、`short_words_fair_equals_balanced`（`iid_control`）。2 は、有限の計算では、3 と 3′ の形でしか確かめられない。6 の語の族と 7 の形は、test（群「余地」）で確かめる（$V_{L,z}$ は $2\le L\le12$、7 は長さ14以下の全ての中央公平な語）。3′ は、test でも、$M=n+\lfloor n/3\rfloor$ として、$C=1$ は $n\le16$、$C=2$ は $n\le17$、$C=3$ は $n\le14$ で確かめる（$C=3$ では、この範囲の窓の差の最大は4で、$B_3=5$ には届いていない）。
- **境界.** 長さ $M$ の観測が中央公平なら、$n+\lfloor n/3\rfloor\le M$ となる先頭 $n$ 個は balanced である。残りについては、延ばせない語が実際に在る（`001011` は、長さ8以上の中央公平な語の先頭にならない）。これは、観測した列が族に入っていることの証拠にはならない（独立な公平コインも、どの balanced な語も正の確率で出す）。最良性（6）は $C=1$ だけで、$C\ge2$ の最良の余地は調べていない。$C\ge3$ では、$B_C$ は $\lfloor3C/2\rfloor$ より大きい（$n\le4$ と $C\ge3$ では、3 の形のほうが良い）。上界 $\lfloor3C/2\rfloor$ は、$C=2$ と $C=3$ では、無限の列でも届く（K12 の境界の例）。$C\ge4$ で届くかは、確かめていない。

#### K3 — 頻度が在り、どの区間も $C$ 以内

- **仮定.** 右に無限に続く、ずれ $C$ までの中央公平な列（$C\ge0$）。
- **結論.**
  1. 1の頻度 $\gamma=\lim S(n)/n\in[0,1]$ が在り、全ての $s\ge0$、$L\ge1$ で $\lvert c(s,L)-\gamma L\rvert\le C$。とくに $\lvert S(n)/n-\gamma\rvert\le C/n$。
  2. 超過 $e(n)$ の上限と下限の差は $C$ 以下である。
  3. （有限の形）有限の語でも、$s+2^kL$ が語の長さ以下なら $\lvert c(s,2^kL)-2^kc(s,L)\rvert\le C(2^k-1)$。
- **証明（倍にする議論）.** $c(s,2L)-2c(s,L)=\Delta(s,L)$ なので、この絶対値は $C$ 以下である。
  - (a) $\bigl\lvert c(s,2^{k+1}L)/2^{k+1}-c(s,2^kL)/2^k\bigr\rvert=\lvert\Delta(s,2^kL)\rvert/2^{k+1}\le C/2^{k+1}$。$k$ 回ぶんを足すと $\lvert c(s,2^kL)/2^k-c(s,L)\rvert\le C(1-2^{-k})$ で、これが 3 である（使う区間は $[s,s+2^kL)$ の中だけ）。無限の列では、$c(s,2^kL)/2^k$ は Cauchy 列で、極限 $\Gamma_s(L)$ が在り、$\lvert\Gamma_s(L)-c(s,L)\rvert\le C$。
  - (b) 定義から $\Gamma_s(2L)=2\Gamma_s(L)$。$L<L'$、$k\ge1$ とし、$a=2^kL$、$b=2^kL'$ とおく。$\Delta(s+a,\frac{b-a}2)=S(s+b)-2S(s+\frac{a+b}2)+S(s+a)=c(s,b)-2c(s,\frac{a+b}2)+c(s,a)$ で、絶対値は $C$ 以下である。$\frac{a+b}2=2^{k-1}(L+L')$ なので、$2^k$ で割って $k\to\infty$ とすると $\Gamma_s(L')-\Gamma_s(L+L')+\Gamma_s(L)=0$。
  - (c) (b) から、$\Gamma_s$ は正の整数の上で加法的で、$\Gamma_s(L)=\gamma_sL$（$\gamma_s=\Gamma_s(1)$）。
  - (d) $c(s,n)-c(0,n)=[S(s+n)-S(n)]-S(s)$ で、二つの項はどちらも $0$ 以上 $s$ 以下だから、絶対値は $s$ 以下である。$n=2^kL$ として $2^k$ で割り、極限をとると $\gamma_s=\gamma_0=:\gamma$。$0\le c(s,L)\le L$ から $0\le\gamma\le1$。
  - (e) (a) と (c) と (d) から $\lvert c(s,L)-\gamma L\rvert\le C$。$s=0$ とすると、頻度が在り、$\gamma$ に等しい。2 は $e(n)-e(n')=E(n',n-n')$（$n'<n$）による。$\square$
- **土台の定理.** balanced な無限の語は傾きを持つ（Corollary 2.1.8、245-247行、再掲）。上の証明は、balanced を仮定せず、引用に依らない。
- **確かめる check.** `doubling_inequality_holds`（`words`。3 の形を、語の先頭から測って調べる。中央公平な語の部分は中央公平なので、3 の全ての場合は、もっと短い語の、この形に当たる）、`window_counts_floor_or_ceiling`（`rotation`）。1 の極限は、有限の計算では確かめられない。
- **境界.** 2 は、超過の軌跡が幅 $C$ の帯に収まることで、偏差帯形の定理の L0 と同じ形である。$C=1$ の定数1は最良である（`1000…` は $\gamma=0$ で、先頭の窓の1の数は1）。

#### K4 — 無限に続く中央公平な列の形

- **仮定.** 右に無限に続く中央公平な列（$C=1$）。$\gamma$ は K3 の頻度、$\underline e=\inf_{n\ge0}e(n)$。
- **結論.**
  - **0.** $-1\le\underline e\le0$ で、全ての $n$ で $\gamma n+\underline e\le S(n)\le\gamma n+\underline e+1$。
  - **1.** （無理数）$\gamma$ が無理数なら、列は傾き $\gamma$ の回転で作る列である。$\gamma n+\underline e$ が整数になる $n$ は高々一つで、そのような $n$ が無ければ $y=\ell_{\gamma,1+\underline e}=\ell'_{\gamma,\underline e}$。在れば、$y=\ell_{\gamma,1+\underline e}$（$1+\underline e\in[0,1)$）か $y=\ell'_{\gamma,\underline e}$（$\underline e\in(-1,0]$）の、どちらか一方である。
  - **2.** （有理数）$\gamma=p/q$（既約。$\gamma=0$ は $0/1$、$\gamma=1$ は $1/1$）なら、$c(n,q)\ne p$ となる $n$（欠け）は高々 $q$ 個で、最後の欠けより先では $y_{n+q}=y_n$（周期 $q$）である。欠けが一つも無ければ、列は $\ell_{p/q,j/q}$（$j=0,\dots,q-1$）のどれかである。この $q$ 個は互いに違い、時刻を一つずらすと $j\mapsto j+p\ (\mathrm{mod}\ q)$ で一巡する。
  - **2′.** 欠けは高々1個である。欠けが $n_0$ に在れば、$y_{n+q}=y_n$ が、$n_0-1$ と $n_0$ を除く全ての $n$ で成り立つ。
  - **3.** （回転で作る列でない例）`1000…`（$\gamma=0$）と、`0100` の後に `10` を繰り返す列（$\gamma=\frac12$）は、中央公平で balanced だが、回転で作る列ではない。どちらも、欠けがちょうど1個である。
- **証明.**
  - 0: K3 の2で $C=1$。$e(0)=0$ から $\underline e\le0$、$e(n)\ge e(0)-1$ から $\underline e\ge-1$。全ての $n$ で $\underline e\le e(n)\le\underline e+1$。
  - 1: $\gamma$ は無理数なので、$\gamma n+\underline e$（$n\ge0$）は1を法として互いに違い、整数になるのは高々一つである。整数でない $n$ では、0 の不等式を満たす整数は一つだけで、$S(n)=\lceil\gamma n+\underline e\rceil=\lfloor\gamma n+\underline e\rfloor+1$。整数になる $n_0$ が在れば、$S(n_0)$ は $\gamma n_0+\underline e$ か $\gamma n_0+\underline e+1$ である。前者なら全ての $n$ で $S(n)=\lceil\gamma n+\underline e\rceil$ で、$S(0)=0$ から $\lceil\underline e\rceil=0$、つまり $\underline e\in(-1,0]$ で、$y=\ell'_{\gamma,\underline e}$。後者なら全ての $n$ で $S(n)=\lfloor\gamma n+1+\underline e\rfloor$ で、$S(0)=0$ から $1+\underline e\in[0,1)$、$y=\ell_{\gamma,1+\underline e}$。$n_0$ が無ければ、二つの式が全ての $n$ で一致する。
  - 2: $e(n+q)-e(n)=c(n,q)-p$ は整数で、K3 から絶対値が1以下である。つまり $c(n,q)\in\{p-1,p,p+1\}$。K2 から、$c(\cdot,q)$ の値は互いに1以内なので、全部が $\{p,p+1\}$ に入るか、全部が $\{p-1,p\}$ に入る。前者とする（後者は、0と1を入れ替えた列を考える）。$q$ を法とする剰余 $r$ ごとに、$e(r),e(r+q),e(r+2q),\dots$ は、歩みが0か1で、値が幅1の範囲に収まるので、1の歩みは高々一回である。剰余は $q$ 個なので、欠けは高々 $q$ 個である。$y_{n+q}-y_n=c(n+1,q)-c(n,q)$ なので、$n$ も $n+1$ も欠けでなければ $y_{n+q}=y_n$。
    欠けが無いとき、$e$ は周期 $q$ を持つ。$q\,e(n)=qS(n)-pn\equiv-pn\ (\mathrm{mod}\ q)$ で、$p$ と $q$ は互いに素だから、$e(0),\dots,e(q-1)$ は1を法として互いに違う。$e$ のとる値は有限個なので、最小値 $\underline e$ をとる $n$ が在る。$\underline e+1$ をとる $n'$ が在ったとすると、$e(n')\equiv e(n)\ (\mathrm{mod}\ 1)$ から $n'\equiv n\ (\mathrm{mod}\ q)$、周期性から $e(n')=e(n)$ となって矛盾する。よって $\underline e\le e(n)<\underline e+1$ で、$S(n)=\lceil pn/q+\underline e\rceil$、$\underline e\in\{0,-\frac1q,\dots,-\frac{q-1}q\}$。$z\in\frac1q\mathbb Z$ では $\lceil z\rceil=\lfloor z+1-\frac1q\rfloor$ なので、$y=\ell_{p/q,\rho}$、$\rho=\underline e+1-\frac1q\in\{0,\frac1q,\dots,\frac{q-1}q\}$。$\underline e$ の値が違う二つの列は、$pn/q+\underline e$（小さいほうの $\underline e$）が整数になる $n<q$ で $S(n)$ が違うので、$q$ 個は互いに違う。$\ell_{\gamma,\rho}$ を一つずらすと $\ell_{\gamma,\rho+\gamma}$ で、$\ell_{\gamma,\rho}$ は $\rho$ を1を法として見た値だけで決まるから、$j\mapsto j+p$。$p$ と $q$ は互いに素なので、一巡する。
  - 2′: 2 と同じく、$c(\cdot,q)$ の値が全部 $\{p,p+1\}$ に入る場合を考える。欠け $n$ では $e(n+q)=e(n)+1$ で、超過の値は全部が幅1の区間 $[\underline e,\underline e+1]$ に在るから、$e(n)=\underline e$。$e(n)\equiv-pn/q\ (\mathrm{mod}\ 1)$ なので、別の欠け $n'$ が在れば $p(n-n')\equiv0\ (\mathrm{mod}\ q)$、つまり $n\equiv n'\ (\mathrm{mod}\ q)$。同じ剰余の中では、2 の議論から高々一回である。よって、欠けは全体で高々1個である。後半は、$n$ も $n+1$ も欠けでなければ $y_{n+q}=y_n$ であること（2）による。
  - 3: `1000…` は、どの窓も1の数が0か1なので、balanced で、中央公平である（K2 の5）。傾き0の回転で作る列は、全部0の列だけである。$q=1$、$p=0$ で、欠けは $n=0$ の1個。二つ目の列は、$e(n)$ が $0,-\frac12,0,-\frac12,-1,-\frac12,-1,\dots$ と進み、$n\ge4$ では $-1$ か $-\frac12$ である。$E(s,L)=e(s+L)-e(s)=+1$ となるには $e(s)=-1$、$e(s+L)=0$ が要るが、$e=0$ となるのは $n=0,2$ だけなので、起きない。$E$ は、$L$ が偶数なら $-1$ か $0$、奇数なら $\pm\frac12$ で、同じ長さの窓の1の数の差は1以下である。balanced なので中央公平。先頭の `0100` のために周期2にならず、傾き $\frac12$ の回転で作る列（`0101…` か `1010…`）ではない。欠けは、`00` の始まる $n=2$ の1個である。$\square$
- **土台の定理**（どれも再掲。上の証明は引用に依らない）。balanced で周期的でない無限の語は、無理数の傾きの回転で作る列である（Theorem 2.1.13、516-519行。Lemma 2.1.15、542-543行）。傾きが有理数であることと、やがて周期的になることは同じ（Proposition 2.1.11、287-288行）。balanced な無限の語は、有理数の傾きでは回転で作る列とは限らない（Example 2.1.16、582-585行。0の後に1が続く語で、今回の `1000…` の0と1を入れ替えたもの）。2′ は、提案Aの1.3節と提案Bの2.3節による。
- **確かめる check.** 無限の列についての命題で、有限の計算では確かめられない。有限の面として、check `rational_phase_single_cycle`（`rotation`）と、test（群「無限の列の有限の面」。3 の二つの列の先頭が、長さ60まで、中央公平で balanced で、欠けがちょうど1個であること。前の部分が長さ5以下、周期が5以下の、やがて周期的な全ての列で、中央公平なら欠けが高々1個であること）。
- **境界.** 片側の列では、傾きが有理数のとき、回転で作る列になるとは限らない。なるのは、欠けが無い場合である。Task Contract の objective の(2)は、この範囲に直してある。

#### K5 — 回転で作る列は中央公平（逆向き）

- **仮定.** $0\le\gamma\le1$、$\rho$ は実数。
- **結論.** $\ell_{\gamma,\rho}$ と $\ell'_{\gamma,\rho}$ は二値の列で、どの窓でも $c(s,L)\in\{\lfloor\gamma L\rfloor,\lceil\gamma L\rceil\}$。したがって balanced で、中央公平である。1の頻度は $\gamma$。
- **証明.** $z=\gamma s+\rho$ として $c(s,L)=\lfloor z+\gamma L\rfloor-\lfloor z\rfloor=\lfloor\gamma L\rfloor+\lfloor\mathrm{frac}(z)+\mathrm{frac}(\gamma L)\rfloor$。最後の項は0か1で、$\gamma L$ が整数なら0である。切り上げの形は、$\lceil z\rceil=-\lfloor-z\rfloor$ から、$z'=-z-\gamma L$ として $c(s,L)=\lfloor z'+\gamma L\rfloor-\lfloor z'\rfloor$ となり、同じである。$L=1$ で、値が0か1であることが出る。balanced なら中央公平（K2 の5）。$\lvert S(n)-\gamma n\rvert\le1$ から、頻度は $\gamma$。$\square$
- **土台の定理.** 回転で作る列は balanced（Lemma 2.1.14、523-525行、再掲）。
- **確かめる check.** `words_are_central_fair`、`window_counts_floor_or_ceiling`、`floor_and_ceiling_forms_agree`（`rotation`）。
- **境界.** 切り捨ての形と切り上げの形が違う列を与えるのは、$\gamma t+\rho$ が整数になる $t$ が在るときだけである。

#### K6 — 定常性が位相を決める

- **仮定.** $(y_t)_{t\ge0}$ は定常な二値の過程で、確率1で中央公平である。列を一つずらす写像を $\sigma$（$(\sigma y)_t=y_{t+1}$）と書く。定常とは、$\sigma y$ の法則が $y$ の法則と同じことである。
- **結論.**
  1. 確率1で、1の頻度 $\gamma$ が在る。$\gamma$ は確率変数で、$\gamma(\sigma y)=\gamma(y)$。その分布を $\mu$ と書く。
  2. 過程の法則は $\mathcal S_\mu$ である。つまり、$\gamma$ で条件づけた法則は、位相が一様な回転の過程 $\mathcal S_\gamma$ である。$\gamma$ が無理数の事象の上では、確率1で $y=\ell_{\gamma,\theta}$ と書け、$\theta$ は $\gamma$ と独立で $[0,1)$ 上で一様である。$\gamma=p/q$ の事象の上では、確率1で欠けが無く、$y=\ell_{p/q,J/q}$ で、$J$ は $\mathbb Z_q$ の上で一様である。
  3. （逆）$[0,1]$ の上のどの確率測度 $\mu$ についても、$\mathcal S_\mu$ は定常で、全ての実現が中央公平である。したがって、$\mu$ は仮定から決まらない。
- **証明.**
  - 1: 中央公平な列の全体は、有限個の座標で決まる条件の可算個の共通部分なので、可測な集合である。その上で、K3 から $\gamma=\lim S(n)/n$ が在り、可測な関数の極限なので可測である。$S(n)/n$ の極限は、先頭の一個を除いても変わらない。
  - 2（有理数の部分）: $A=\{\gamma=p/q\}$ は、ずらしで変わらない事象である。$A$ の上で、欠けの数 $N$ は1以下である（K4 の2′。2 の「$q$ 以下」でも、以下の議論は同じに進む）。事象 $A\cap\{c(n,q)\ne p\}$ は、$A\cap\{c(0,q)\ne p\}$ を $n$ 回ずらしたものなので、定常性から、その確率は $n$ に依らない値 $\epsilon$ である。$E[N\mathbf 1_A]=\sum_{n\ge0}\epsilon\le1$ なので $\epsilon=0$ で、$A$ の上では確率1で欠けが無い。K4 の2から $y=\ell_{p/q,J/q}$ で、$J$ は列の可測な関数（$J=q\underline e+q-1$）、ずらすと $J\mapsto J+p$ である。定常性から、$P(A\cap\{J=j\})=P(A\cap\{J=j+p\})$ が全ての $j$ で成り立ち、$j\mapsto j+p$ は一巡するので、$A$ の上の $J$ の分布は一様である。$\theta$ が $[0,1)$ 上で一様なら、$\lfloor q\theta\rfloor$ は $\mathbb Z_q$ 上で一様で、$\lfloor(pt+q\theta)/q\rfloor=\lfloor(pt+\lfloor q\theta\rfloor)/q\rfloor$ から $\ell_{p/q,\theta}=\ell_{p/q,\lfloor q\theta\rfloor/q}$ だから、これは $\mathcal S_{p/q}$ である。
  - 2（無理数の部分）: $\gamma$ が無理数の事象を $\mathrm{irr}$ と書く。その上で、$\theta=\mathrm{frac}(1+\underline e)$ とおく。$\underline e$ は可測な関数の下限なので、$\theta$ は列の可測な関数である。
    - (i) $\theta(\sigma y)=\mathrm{frac}(\theta(y)+\gamma)$ が、傾きが無理数の中央公平な全ての列で成り立つ。ずらした列の超過は $e'(n)=S(n+1)-y_0-\gamma n=e(n+1)+\gamma-y_0$ で、その下限は $\inf_{n\ge1}e(n)+\gamma-y_0$ である。K4 の1から、$\gamma n+\underline e$ が整数でない $n$ では $e(n)-\underline e=\lceil\gamma n+\underline e\rceil-(\gamma n+\underline e)=1-\mathrm{frac}(\gamma n+\underline e)$。点 $\mathrm{frac}(\gamma n+\underline e)$（$n\ge1$）は $[0,1)$ で稠密なので（下の補足）、$\inf_{n\ge1}e(n)=\underline e$。よって、ずらした列の下限は $\underline e+\gamma-y_0$ で、$y_0$ は整数だから、$\theta(\sigma y)=\mathrm{frac}(1+\underline e+\gamma)=\mathrm{frac}(\theta+\gamma)$。
    - (ii) $h$ を有界な可測関数（複素数の値でよい）、$k\ne0$ を整数とする。定常性と (i) から $E[h(\gamma)\mathbf 1_{\mathrm{irr}}e^{2\pi ik\theta}]=E[h(\gamma)\mathbf 1_{\mathrm{irr}}e^{2\pi ik(\theta+\gamma)}]$、つまり $E[h(\gamma)\mathbf 1_{\mathrm{irr}}(e^{2\pi ik\gamma}-1)e^{2\pi ik\theta}]=0$。無理数の $\gamma$ では $e^{2\pi ik\gamma}\ne1$ である。$h$ を、有界な関数 $h(\gamma)\mathbf 1\{\lvert e^{2\pi ik\gamma}-1\rvert\ge\varepsilon\}/(e^{2\pi ik\gamma}-1)$ に替えて $\varepsilon\to0$ とすると（有界収束）、全ての $h$ で $E[h(\gamma)\mathbf 1_{\mathrm{irr}}e^{2\pi ik\theta}]=0$。したがって、三角多項式 $f$ について $E[h(\gamma)\mathbf 1_{\mathrm{irr}}f(\theta)]=E[h(\gamma)\mathbf 1_{\mathrm{irr}}]\int_0^1f$。円周の上の連続関数は三角多項式で一様に近似でき、弧の指示関数は連続関数の単調な極限なので、$P(\gamma\in B,\ \mathrm{irr},\ \theta\in[u,v))=P(\gamma\in B,\ \mathrm{irr})\,(v-u)$。この形の集合は、$(\gamma,\theta)$ の法則を決める。よって、$\mathrm{irr}$ の上で、$\theta$ は $\gamma$ と独立で一様である。
    - (iii) $\theta$ が $\{\mathrm{frac}(-n\gamma):n\ge0\}$ に入る確率は0である（$\gamma$ ごとに可算個の点で、$\theta$ は $\gamma$ と独立で一様）。その外では、$\gamma n+\underline e$ が整数になる $n$ が無く、$1+\underline e\in(0,1)$ で、K4 の1から $y=\ell_{\gamma,\theta}$。
    - 補足（無理数の回転の軌道は稠密である）。$N\ge1$ とする。$N+1$ 個の点 $\mathrm{frac}(k\gamma)$（$0\le k\le N$）のうち二つは、円周の上で距離が $\frac1N$ 以下である（鳩の巣の原理）。その差 $d\ge1$ について、$d\gamma$ は、円周の上で長さ $\frac1N$ 以下の、0でない移動である。点 $\underline e+(1+jd)\gamma$（$j=0,1,2,\dots$）は、この幅で円周を一方向に進み続けるので、円周のどの点にも $\frac1N$ 以内まで近づく。
  - 2（まとめ）: 柱状の事象 $B$ について、無理数の部分から $P(y\in B,\ \mathrm{irr})=\int_{\mathrm{irr}}\mathcal S_\gamma(B)\,d\mu(\gamma)$、有理数の部分から $P(y\in B,\ \gamma=p/q)=\mu(\{p/q\})\,\mathcal S_{p/q}(B)$。足すと $P(y\in B)=\int\mathcal S_\gamma(B)\,d\mu(\gamma)$。
  - 3: $\ell_{\gamma,\theta}$ を一つずらすと $\ell_{\gamma,\mathrm{frac}(\theta+\gamma)}$ で、回転は一様分布を保つので、$\mathcal S_\gamma$ は定常である。中央公平は K5。混合しても、どちらも保たれる。$\square$
- **土台の定理.** 無理数の回転で変わらない確率測度は一様分布だけである（回転の一意エルゴード性。対応表に在るのは、同じ内容の Weyl の一様分布定理の、証明の載っていない講義録の再掲）。上の (ii) は引用に依らない。balanced な無限の語と回転で作る語の関係（Lemma 2.1.15、542-543行、再掲）は、K4 で引用に依らずに示した。
- **確かめる check.** `stationary_marginals_match`（`rotation`、`uniform_slope`。3 の向き）、`rational_phase_single_cycle`（有理数の傾きで、語が $q$ 個、どれも確率 $\frac1q$ で、ずらしが一巡になること）。無理数の部分の一意性は、有限の計算では確かめられない（有限の長さの語の上では、定常な測度は一つに決まらない）。
- **境界.** 位相が一様であることは、定常性から出る。傾きの分布は決まらない。定常であることは、入れた仮定で、独立であることも、エルゴード的であることも含まない。切り捨ての形と切り上げの形が違う列を与えるのは、位相が可算個の点に在るときだけで、確率0である。首飾りそのものについては、有理数の傾きでも、条件づけた法則は一つに決まる（成分が分かれるのは、コインの面に戻すときである。K7）。

#### K7 — コインの反転の首飾り

- **仮定.** $(x_t)_{t\ge0}$ は定常なコインの過程。反転の首飾り $y_t=\mathbf 1\{x_{t+1}\ne x_t\}$ が、確率1で中央公平である。反転の頻度を $\beta$、$\alpha=\beta/2\in[0,\frac12]$ とし、$\alpha$ の分布を $\nu$ と書く。
- **結論.**
  0. （回転コイン族の反転の首飾り。偏差帯形の定理の R0 を、端の回転数まで延ばしたもの）$0\le\alpha\le\frac12$、$x_t=\mathbf 1\{\mathrm{frac}(\Phi+t\alpha)\ge\frac12\}$ のとき、$x_0=\lfloor2\Phi\rfloor$、$\psi=\mathrm{frac}(2\Phi)$、$\beta=2\alpha$ とおくと、$x_t=(x_0+\lfloor\psi+t\beta\rfloor)\bmod2$ で、反転の首飾りは $\ell_{\beta,\psi}$ である。$\Phi$ が一様なら、$x_0$ と $\psi$ は独立で、$x_0$ は公平な一枚、$\psi$ は一様である。
  1. $\alpha$ が無理数の事象の上で、$\alpha$ で条件づけた法則は $\mathcal R_\alpha$ である。
  2. $\beta=p/q$（既約）の事象の上で、$p$ が奇数なら（$\alpha=p/(2q)$ の既約分母は偶数）、条件づけた法則は $\mathcal R_\alpha$ である。$p$ が偶数なら（$\alpha$ の既約分母 $q$ は奇数。$\beta=0$ を含む）、条件づけた法則は $\lambda\mathcal R^+_\alpha+(1-\lambda)\mathcal R^-_\alpha$ で、$\lambda\in[0,1]$ は仮定から決まらない。一周期 $q$ 枚の表は、$\mathcal R^+_\alpha$ で $\frac{q+1}2$ 枚、$\mathcal R^-_\alpha$ で $\frac{q-1}2$ 枚である。
  3. （逆）上の形の混合は、どれも定常で、反転の首飾りが中央公平である。
  4. したがって、定常で反転の首飾りが中央公平なコインの過程は、回転コイン族の、回転数についての混合（分母が奇数の有理数では、二つの成分の混合）に限る。表と裏を入れ替えても法則が変わらないか、$\nu$ が分母が奇数の有理数に重みを持たなければ、法則は $\int\mathcal R_\alpha\,d\nu(\alpha)$ である。
  5. $\nu$ が一点 $\frac1{4k}$ なら、法則は周期ネックレスの族（$0^{2k}1^{2k}$ を一様な位相から周期的に読む族）である。
  6. （注）面の首飾りに当てると、定常なコインの過程で面の首飾りが中央公平なものは、$x=\ell_{\gamma,\theta}$（表の頻度が $\gamma$）の混合になる。回転コイン族とは別の族である。回転コイン族の面の首飾りは、一般に中央公平でない（周期ネックレスの族は `0011` を含む）。
- **証明.**
  - 0: 実数 $z$ について $\lfloor2z\rfloor=2\lfloor z\rfloor+\lfloor2\,\mathrm{frac}(z)\rfloor$ で、$\lfloor2\,\mathrm{frac}(z)\rfloor$ は $\mathrm{frac}(z)\ge\frac12$ のとき1、そうでなければ0である。よって $x_t=\lfloor2\Phi+t\beta\rfloor\bmod2=(x_0+\lfloor\psi+t\beta\rfloor)\bmod2$。$F_t=\lfloor\psi+t\beta\rfloor$ とおくと、$F_{t+1}-F_t\in\{0,1\}$（$0\le\beta\le1$）で、$x_{t+1}\ne x_t$ はこの差が1であることと同値だから、$y_t=F_{t+1}-F_t=\ell_{\beta,\psi}(t)$。$\Phi\in[0,\frac12)$ は $(x_0,\psi)=(0,2\Phi)$ に、$\Phi\in[\frac12,1)$ は $(1,2\Phi-1)$ に写るので、後半が出る。
  - 1: K6 を $y$ に使うと、$\alpha$ が無理数の事象の上で、確率1で $y=\ell_{\beta,\psi}$（$\psi=\theta(y)\in[0,1)$）、つまり反転の累計が $F_t=\lfloor\psi+t\beta\rfloor$ である。$\Phi=(x_0+\psi)/2\in[0,1)$ とおくと、0 の計算を逆にたどって、$x_t=(x_0+F_t)\bmod2=\lfloor2\Phi+t\beta\rfloor\bmod2=\mathbf 1\{\mathrm{frac}(\Phi+t\alpha)\ge\frac12\}$。$\Phi$ はコインの列の可測な関数である。一つずらした列の $\Phi$ を $\Phi'$ と書く。K6 の (i) から $\psi'=\mathrm{frac}(\psi+\beta)$ で、$2\Phi+\beta=x_0+\lfloor\psi+\beta\rfloor+\psi'$、$x_1=(x_0+\lfloor\psi+\beta\rfloor)\bmod2$ だから、$2\Phi+\beta$ と $2\Phi'=x_1+\psi'$ の差は偶数である。よって $\Phi'=\mathrm{frac}(\Phi+\alpha)$（確率1で）。K6 の (ii) と同じ議論を、$(\gamma,\theta)$ の代わりに $(\alpha,\Phi)$ で行うと（無理数の $\alpha$ では $e^{2\pi ik\alpha}\ne1$）、$\Phi$ は $\alpha$ と独立で一様である。これは $\mathcal R_\alpha$ である。
  - 2: この事象の上では、確率1で $y=\ell_{p/q,J/q}$（K6）。コインの列は状態 $(J,x_0)\in\mathbb Z_q\times\{0,1\}$ で決まり、$2q$ 個の状態は違う列を与える。一つずらすと $(j,x)\mapsto(j+p,\ x\oplus y_0)$ で、これは $2q$ 個の状態の置換である。定常性から、状態の分布はこの置換で変わらないので、巡回ごとに一様である。$q$ 回ずらすと $j$ は元に戻り（$p$ と $q$ は互いに素なので、それより前には戻らない）、面は、一周期の反転の数 $p$ の偶奇だけ変わる。$p$ が奇数なら、どの状態も $q$ 回では戻らず $2q$ 回で戻るので、巡回は一つで、変わらない分布は一様分布だけである。$\Phi$ が一様なら、0 から $(J,x_0)=(\lfloor q\psi\rfloor,x_0)$ は一様なので、これは $\mathcal R_\alpha$ である。$p$ が偶数なら、巡回は二つ（長さ $q$）である。面を入れ替える写像はずらしと交換し、一つの巡回は各 $j$ をちょうど一度通るので、面の入れ替えは二つの巡回を入れ替える。変わらない分布は、二つの巡回の上の一様分布の混合の全体である。$p$ が偶数のとき、$q\alpha=p/2$ は整数なので、事象 $\{\mathrm{frac}(q\Phi)\ge\frac12\}$ はずらし $\Phi\mapsto\mathrm{frac}(\Phi+\alpha)$ で変わらない。状態 $(j,x)$ は $\Phi\in[\frac{qx+j}{2q},\frac{qx+j+1}{2q})$ に当たり、この事象は $qx+j$ が奇数の状態の全体（$q$ 個）なので、二つの巡回の一方である。表の数を数える。一周期の点 $\Phi+t\alpha$（$0\le t<q$）は、1を法として、$\phi+\frac kq$（$\phi=\mathrm{frac}(q\Phi)/q$、$k=0,\dots,q-1$）を一度ずつ通る。$\phi+\frac kq\ge\frac12$ は、$k\ge\frac{q+1}2$ ならいつも成り立ち、$k=\frac{q-1}2$ では $\mathrm{frac}(q\Phi)\ge\frac12$ のときだけ成り立つ。よって、表は $\frac{q-1}2+\mathbf 1\{\mathrm{frac}(q\Phi)\ge\frac12\}$ 枚である。
  - 3: $\mathcal R_\alpha$ と $\mathcal R^\pm_\alpha$ は、$\Phi\mapsto\mathrm{frac}(\Phi+\alpha)$ で変わらない分布から作られるので、定常である。反転の列は $\ell_{\beta,\psi}$（0）で、中央公平である（K5）。混合しても、どちらも保たれる。
  - 4: 1 から 3。面を入れ替えると二つの巡回が入れ替わるので、面の入れ替えで法則が変わらなければ $\lambda=\frac12$ で、$\frac12\mathcal R^+_\alpha+\frac12\mathcal R^-_\alpha=\mathcal R_\alpha$。
  - 5: $\beta=\frac1{2k}$ は $p=1$ で奇数なので、法則は $\mathcal R_{1/(4k)}$ である。$\phi=\lfloor4k\Phi\rfloor$ とおくと、$\mathrm{frac}(\Phi+\frac t{4k})\ge\frac12$ は $(\phi+t)\bmod4k\ge2k$ と同値で、$\phi$ は $\mathbb Z_{4k}$ 上で一様だから、これは周期ネックレスの族の定義である（偏差帯形の定理の R3 の前半）。
  - 6: K6 を面の列 $x$ に使う。`0011` は、前半と後半の1の数の差が2である。$\square$
- **土台の定理.** 補数について対称で語の種類が $2n$ の二値列は、差の列が無理数の Sturm 列であるものに限る（Rote の Theorem 3、635-637行、原典）。偏差帯形の定理の R0、R1 の2（$L=q$ が奇数の場合の表の数）、R3（Projectの中の証明。上で証明し直した）。
- **確かめる check.** `coin_lift_matches_rotation_coin`（定義 $x_t=\mathbf 1\{\mathrm{frac}(\Phi+t\alpha)\ge\frac12\}$ から作ったコインの列が、語の2倍の数で、反転の語が表に在り、確率がその半分）、`coin_component_count_matches_parity`（巡回の数と、巡回ごとの表の数。計算では、同じ置換を、周期の中の位置を時刻で数えた座標で書いた $(j,x)\mapsto(j+1,\ x\oplus W_j)$、$W_j=\lfloor(j+1)p/q\rfloor-\lfloor jp/q\rfloor$ を使う）、`cyclic_family_recovered`（傾き $\frac1{2k}$、$n=4k-1$ で、コインの列が $0^{2k}1^{2k}$ の $4k$ 個の回転にちょうど一致する）。どれも `rotation`。1 の一意性は、解析の導出だけである。
- **境界.** 回転数の分布 $\nu$ と、分母が奇数の有理数での成分の重み $\lambda$ は、仮定から決まらない。面の首飾りが中央公平だ、とは言えない（回転コイン族で中央公平なのは、反転の首飾りである）。

K8（既存の定理の仮定を置き換えられる範囲）は、4.1節に書く。

#### K9 — 続くことのできる列

- **仮定.** 定常で、確率1で中央公平な過程（K6 により $\mathcal S_\mu$）。$n\ge1$。
- **結論.**
  1. （傾きの分布に依らない）確率が正の長さ $n$ の列は balanced である。続くことのできる列は、balanced な延長に限る。列の種類は $g(n)$ 以下である。
  2. （傾きの分布に依らない）次の一個が決まらない列（0も1も、正の確率で続く列）は、$r(n)$ 個以下である。
  3. （傾きの分布に依る）$\mu$ が $(a,b)$ 上の一様分布なら、列の種類は $W_{a,b}(n)$、次が決まらない列は $1+\sum_{q=2}^{n+1}\varphi_{a,b}(q)$ 個である。全域 $(0,1)$ では、1 と 2 が等号になる。$\mu$ が一点 $\gamma$ なら、列の種類は、無理数で $n+1$、$p/q$ で $\min(n+1,q)$。次が決まらない列は、無理数か $n+1<q$ のとき1個で、それ以外は0個である。
- **証明.**
  - 1: 確率1で、列は無限に続く中央公平な列なので balanced で（K2 の2）、その一部も balanced である。balanced な語の数は Theorem 2.2.36。
  - 2: 次が決まらない列 $w$ では、$w0$ も $w1$ も balanced である。どの balanced な語も、balanced な延長を一つ以上持つので、$g(n+1)$ は、長さ $n$ の balanced な語の数に、延長を二つ持つ語の数を足したものである。よって、延長を二つ持つ語の数は $g(n+1)-g(n)=\sum_{i=1}^{n}\varphi(i)+\varphi(n+1)=r(n)$。
  - 3（一様）: 語 $w$ が出る傾きと位相の集合は、$S_j\le\rho+j\gamma<S_j+1$（$0\le j\le n$）で決まる（K11 の1）。未知回転形の定理の M2 は、この形の集合が正の面積を持つ語の数を、傾きの区間ごとに数えた式である。反転の語の長さを $n$（コイン $n+1$ 枚）、傾きの区間を $(a,b)$ と読むと、語の数は $(n+1)+\sum_{q=2}^{n}(n+1-q)\varphi_{a,b}(q)=W_{a,b}(n)$ になる。確率が正の語は、確率が正の延長を一つ以上持つので、次が決まらない語の数は $W_{a,b}(n+1)-W_{a,b}(n)=1+\sum_{q=2}^{n+1}\varphi_{a,b}(q)$。全域では $\varphi_{0,1}(q)=\varphi(q)$（$q\ge2$）、$\varphi(1)=1$ から、$W_{0,1}(n)=g(n)$、$1+\sum_{q=2}^{n+1}\varphi(q)=r(n)$。
  - 3（一点）: 位相 $\theta$ を $[0,1)$ で動かすと、$\lfloor\gamma t+\theta\rfloor$（$1\le t\le n$）は、$\theta=\mathrm{frac}(-t\gamma)$ で1だけ上がり、下がることは無い。語は、相異なる点 $\mathrm{frac}(-t\gamma)$（$0\le t\le n$）で区切った区画ごとに決まり、区画ごとに違う。点の数は、無理数で $n+1$、$p/q$ で $\min(n+1,q)$ である。次が決まらないのは、新しい点 $\mathrm{frac}(-(n+1)\gamma)$ が区画の内側に落ちる一つの語だけで、新しい点が今までの点に重なる（有理数で $n+1\ge q$）なら、一つも無い。$\square$
- **土台の定理**（どれも再掲）。balanced な語の数（Theorem 2.2.36、1396-1401行）と、その証明の中の $r(n)$ の式（1402-1404行。原文は左に延ばす向きで数える。語を逆から読んでも balanced は変わらないので、数は同じである）。どの balanced な語も左右に延ばせること（1350-1353行）。有限の balanced な語は Sturm 列の部分語であること（Proposition 2.1.17、606-607行）。未知回転形の定理の M2（Projectの中の証明）。
- **確かめる check.** `balanced_count_matches_formula`、`undetermined_count_matches_formula`、`every_balanced_word_extends`（`iid_control`）、`word_count_matches`、`undetermined_count_matches`（`rotation`、`uniform_slope`）、`support_is_balanced_words`（`uniform_slope`。全域では、語の集合が、定義から並べた balanced な語の集合に等しい）。
- **境界.** 分布に依らないのは、上限だけである。実際に出る列の数と、次が決まらない列の数は、傾きの分布で変わる。「決まらない」は「五分五分」ではない（確率は法則に依る）。

#### K10 — 傾きの分布に依らないriskの上界

- **仮定.** 定常で、確率1で中央公平な過程（傾きの分布は何でもよい）。予測は、真の法則（傾きの分布を含む）を知っていて、その法則のもとでの条件付き確率を使う。$n\ge0$。
- **結論.** $R_H(n)$ は $n$ について増えず、$R_H(n)\le\dfrac{\log_2g(n+1)}{4(n+1)}$。$n\ge1$ なら、右辺は $\dfrac{3\log_2(n+1)}{4(n+1)}$ 以下である。定常なコインの過程で、反転の首飾りが中央公平な場合も、コイン $n$ 枚を見た後の次の一枚について、$n\ge1$ で同じ上界 $\frac{3\log_2(n+1)}{4(n+1)}$ が成り立つ。
- **証明.** 未知回転形の定理の M7 の3と同じ四つの段による。対数の底は2である。$R_{\log,H}(k)=H(y_k\mid y_0..y_{k-1})$ と書く。
  - (i) 連鎖律。$H(y_0..y_n)=\sum_{k=0}^nR_{\log,H}(k)$。
  - (ii) 単調さ。定常性から $R_{\log,H}(k)=H(y_{k+1}\mid y_1..y_k)$ で、$(y_1..y_k)$ は $(y_0..y_k)$ の関数だから、P0 により $R_{\log,H}(k+1)\le R_{\log,H}(k)$。よって $(n+1)R_{\log,H}(n)\le H(y_0..y_n)$。同じ議論で、$R_H(k)$ も増えない。
  - (iii) 種類の数。エントロピーは、確率が正の列の数の対数以下なので、K9 の1から $H(y_0..y_n)\le\log_2g(n+1)$。
  - (iv) $0\le\pi\le1$ で $\pi(1-\pi)\le\frac14h_2(\pi)$。したがって $R_H(n)\le\frac14R_{\log,H}(n)$。これを示す。$\phi(\pi)=h_2(\pi)-4\pi(1-\pi)$ は $\pi=\frac12$ について対称で、$\phi(0)=\phi(\frac12)=\phi(1)=0$、$\phi''(\pi)=8-\frac1{\pi(1-\pi)\ln2}$ である。$\pi(1-\pi)=\frac1{8\ln2}$ の小さいほうの解を $\pi_1$ とすると、$\phi$ は $[\pi_1,1-\pi_1]$ で下に凸、その外側の二つの区間で上に凸である。下に凸で対称な部分では、最小は中央の $\phi(\frac12)=0$。上に凸な部分 $[0,\pi_1]$ では、$\phi$ は両端の値（0 と $\phi(\pi_1)\ge0$）を結ぶ線分より上に在る。よって $\phi\ge0$。
  - (i) から (iv) を合わせて、一つ目の不等式が出る。$\varphi(i)\le i$ と $\sum_{i=1}^m(m+1-i)i=\frac{m(m+1)(m+2)}6$ から $g(m)\le1+\frac{m(m+1)(m+2)}6$ で、$m\ge2$ ならこれは $m^3$ 以下である。$m=n+1$ として、二つ目が出る。
  - コインの場合。確率が正の長さ $m$ のコインの列は、最初の面と、長さ $m-1$ の balanced な反転の語で決まるので、$2g(m-1)$ 個以下である。$2g(m-1)\le2+\frac{m^3-m}3\le m^3$（$m\ge2$）で、コインの過程も定常だから、(i) から (iv) が同じに進む。$\square$
- **補足（個別の列についての形）.** $N\ge2$ とする。長さ $N$ の balanced な語の上の一様分布を $Q_N$ とし、$q_k=Q_N(\text{次の玉}\mid y_0..y_{k-1})$（$0\le k<N$）を予測に使う。この予測は、傾きも、位相も、分布も使わない。右に無限に続く中央公平な列のどれについても、最初の $N$ 個での累積の log loss は $\log_2g(N)\le3\log_2N$ で、累積の二乗誤差は $\ln g(N)\le3\ln N$ 以下である。証明: K2 の2から、先頭の $N$ 個は balanced なので、条件付き確率の積は $Q_N(y_0..y_{N-1})=1/g(N)$。二乗誤差は、実際に出た玉に置いた確率を $q$ として $(1-q)^2\le1-q\le-\ln q$。この形は、定常性も、傾きの分布の知識も要らない。仮定は、その一本の列が中央公平であることだけである。有限の語でも、長さが $N+\lfloor N/3\rfloor$ 以上の中央公平な語の、先頭の $N$ 個について成り立つ（K2 の3′）。
- **土台の定理.** 未知回転形の定理の M7 の3（傾きが一様な場合）を、傾きの分布に依らない形にしたものである。語の種類が多項式でしか増えない列はエントロピー率が0である、という既知の事実の、有限の形である。補足は、語の種類が多項式でしか増えない族は数え上げで当てられる、という既知の事実の当てはめで、提案Aの1.6節による。
- **確かめる check.** `risk_within_entropy_bound`（対数を使わない弱い形 $4(k+1)R_H(k)\le\lceil\log_2g(k+1)\rceil$。`rotation` では $k=n$、`uniform_slope` では $0\le k\le n$）、`full_history_risk_nonincreasing`。補足は、test（群「一様」）で、$N\le10$ について、balanced な語のそれぞれに、条件付き確率の積がちょうど $1/g(N)$ になることを確かめる。
- **境界.** 上界であって、基準との差ではない。傾きの分布によっては、どの基準もriskが0で、差は無い（例: $\mu$ が一点0）。減る速さは証明していない。補足も、基準との差は言わない。

#### K11 — 傾きが一様な場合

- **仮定.** 有理数 $0\le a<b\le1$。過程は $\mathcal S_{a,b}$。
- **結論.**
  1. 長さ $n$ の語 $w$ の確率は $\frac1{b-a}\int_a^bw_+(\gamma)\,d\gamma$、$w_+(\gamma)=\bigl(\min_{0\le j\le n}(S_j+1-j\gamma)-\max_{0\le j\le n}(S_j-j\gamma)\bigr)_+$。折れ点は分母が $n$ 以下の分数なので、その分点（と $a$、$b$）の上の台形則が厳密な値を与える。
  2. （未知回転形の定理との対応）$\mathcal S_{a,b}$ は、$\mathcal M_{a/2,b/2}$ の反転の首飾りの法則である。$R^{\text{首飾り}}_H(n)=R^{\text{コイン}}_H(n+1)$。何も使わない基準のriskは $\bar\gamma(1-\bar\gamma)$（$\bar\gamma=\frac{a+b}2$。コインの現在の面の基準と同じ値）。直近 $k$ 個の基準のriskは $R_H(k)$（コインの直近 $k+1$ 枚の基準と同じ値）。語の種類は $W_{a,b}(n)$ で、コインの列の数の半分である。
  3. $R_H(n)<R(\mathrm{none})$ となるのは、$n\ge2$ のとき、または $n=1$ で $(a,b)\ne(0,1)$ のとき、かつそのときに限る。
  4. 全域 $(0,1)$ では、直前の一個は次の一個と独立で $R(\mathrm{last})=\frac14$、$R(\mathrm{markov}_2)=\frac29$。
  5. 個数、個数と直前の一個、連の長さの基準のriskと、次が決まらない確率は、条件ごとの厳密な値として報告する。命題にしない。
- **証明.**
  - 1: $y=\ell_{\gamma,\rho}$ の先頭が $w$ であることは、$\lfloor\rho+j\gamma\rfloor=S_j$（$0\le j\le n$）、つまり $S_j\le\rho+j\gamma<S_j+1$ と同値である。傾き $\gamma$ を決めたとき、これを満たす位相 $\rho$ の範囲の長さが $w_+(\gamma)$ で、$\rho$ は一様、$\gamma$ は $(a,b)$ 上で一様である。二本の直線 $S_j-j\gamma$ と $S_{j'}-j'\gamma$ が交わるのも、幅が0になるのも、分母が $\lvert j-j'\rvert\le n$ の分数の上なので、分点の間では $w_+$ は一次式である。
  - 2: K7 の0から、$\mathcal M_{a/2,b/2}$（$\alpha$ が $(\frac a2,\frac b2)$ 上で一様、$\Phi$ が一様で、独立）の反転の列は $\ell_{\beta,\psi}$ で、$\beta=2\alpha$ は $(a,b)$ 上で一様、$\psi$ は一様、最初の面 $x_0$ は公平な一枚で、三つは独立である（未知回転形の定理の M0 の1）。コイン $n+1$ 枚は、$x_0$ と玉 $n$ 個で決まる。次の面を当てることは、次の反転を当てることと同じで、$x_0$ は $(\beta,\psi)$ と独立なので何も足さない。よって $R^{\text{首飾り}}_H(n)=R^{\text{コイン}}_H(n+1)$。何も使わない予測の確率は $P(y_n=1)=E[\gamma]=\bar\gamma$。直近 $k$ 個の基準は、定常性から、$(y_0..y_{k-1})$ から $y_k$ を予測するのと同じriskを持つ。
  - 3 と 4: 2 の対応で、未知回転形の定理の M7 の4（コイン $n_c$ 枚で、$n_c\ge3$ か、$n_c=2$ で全域でないとき、かつそのときに限り、現在の面の基準より狭義に小さい）と M6 の3（全域で、現在の面と直近2枚の基準が $\frac14$、直近3枚が $\frac29$）を、$n_c=n+1$ と読み替える。$\square$
- **土台の定理.** 未知回転形の定理の M0 の1、M6 の3、M7 の4（Projectの中の証明）。
- **確かめる check.** `history_probability_matches`（方法Eの確率が、多角形を使わない台形則の値に等しい）、`next_probability_matches`、`none_risk_closed_form`、`markov_risk_matches_shorter_history`、`strict_over_none_matches_theorem`、`full_family_baseline_values`、`no_predictor_beats_full_history`（`uniform_slope`）。未知回転形の結果のファイルとの突き合わせは、Commander の参考の照合で行う（証拠には数えない。実装は、既存の結果を読まない）。
- **境界.** 傾きが一様であることは、入れた仮定である。基準との狭義の差は、既存の定理（M7 の4）の読み替えで、今回の新しい命題ではない。「個数だけ」は、首飾りの1の数（反転の数）で、未知回転形の定理の `count`（コインの表の数）とは別の基準である（例: 玉4個で $\frac{83}{400}$、コイン5枚の表の数で $\frac{11}{50}$）。

#### K12 — 段階

- **結論.**
  1. （真ん中の一本。$C=1$）続くことのできる列は $g(n)$ 個以下（$n\ge2$ なら $n^3$ 以下）で、定常な過程のriskは、傾きの分布が何であっても0へ向かう（K9、K10）。
  2. （ずれ2まで。$C\ge2$）(a) 頻度が在り、どの区間も $C$ 以内で、窓の差は $\lfloor3C/2\rfloor$ 以下である（K3、K2）。(b) 組の語は、どれも、ずれ2までの中央公平な無限の列の先頭である。したがって、先まで伸ばせる長さ $n$ の列は $2^{\lfloor n/2\rfloor}$ 個以上在る。(c) 組の過程は、定常で、全ての実現がずれ2までの中央公平で、頻度は $\frac12$、全ての $n$ で $R_H(n)\ge\frac18$ である。頻度が同じ $\frac12$ の $\mathcal S_{1/2}$ は、$n\ge1$ で $R_H(n)=0$。ずれ2まででは、定常性と頻度を決めても、法則も未来も決まらない。
  3. （在ることだけ）二人・二色の定理が保証する、切れ目2本以内の公平な分け方は、1の数が偶数のどの偶数長の区間にも在る（K1 の3）。この条件は、どの列も除かない（$2^n$ 個。反証の探索の B5）。独立な公平コインは定常で、$R_H(n)=\frac14$ のままである（K13）。
- **証明.**
  - 2(b): 組を並べた列 $z$（ずらし0）の超過 $\tilde e(n)=S_z(n)-\frac n2$ は、組の境（偶数の $n$）で0、ほかで $\pm\frac12$ である。$z$ を $s$ 個ずらして読んだ列では、$\Delta(s',L)=\tilde e(s+s'+2L)-2\tilde e(s+s'+L)+\tilde e(s+s')$ で、三つの値の絶対値は $\frac12$ 以下だから、$\lvert\Delta\rvert\le2$。組の語は、組を足し続ければ、ずれ2までの中央公平な無限の列になる。ずらし0の組の語（長さ $n$）は、$\lceil n/2\rceil$ 個の組の選び方ごとに違う。
  - 2(c): ずらしを一つ進めると、ずらし0は、同じ組の並びのずらし1に、ずらし1は、組の番号を一つ進めた並びのずらし0に移る。組は独立で同じ分布なので、法則は変わらない。ずらしを知っている観測者にとって、次の玉が組の一個目（$n\ge1$ では、ずらしについて確率 $\frac12$）なら、過去と独立な公平な一枚で、riskへの寄与は $\frac14$。二個目なら、直前の玉から決まる。ずらしを知らない観測者のriskは、それ以上である（P0）。$\mathcal S_{1/2}$ は、`0101…` と `1010…` を半々に出すので、一個見れば決まる。
  - 1 と 3 は、引いた命題のとおりである。$\square$
- **確かめる check.** `pair_words_are_fair`、`prefix_count_at_least_pair_bound`、`pair_process_risk_at_least_eighth`、`window_difference_within_bound`、`window_difference_within_short_bound`（`words`）。$C=2,3$ の列の数は、値の報告だけである。
- **境界.** $C\ge2$ について命題にするのは、2 の (a)(b)(c) と、K2 の3′の上界 $B_C$ だけである。列の数の正確な値、増え方の率、定常な過程の全体の形、最良の余地は、命題にしない。窓の差の上界 $\lfloor3C/2\rfloor$ は、$C=2$ と $C=3$ では、無限の列でも届く。周期 `000101110011` を繰り返した列は、全ての偶数長の区間で $\lvert\Delta\rvert\le2$ で、`000` と `111` を含む（窓の差3）。周期 `00001011110011` を繰り返した列は $\lvert\Delta\rvert\le3$ で、`0000` と `1111` を含む（窓の差4）。周期 $P$ の列では $\Delta(s,L+P)=\Delta(s,L)=\Delta(s+P,L)$ なので、$s<P$、$L\le P$ の区間を調べれば、全部の区間を尽くす（test の群「無限の列の有限の面」。提案Aの1.4節、提案Bの2.5節）。$C\ge4$ で届くかは、確かめていない。

#### K13 — 負の対照

- **仮定.** $y_0,y_1,\dots$ は独立な公平コイン（面の首飾り。その反転の首飾りも、独立で公平な二値の列である）。
- **結論.**
  1. 観測した列のどの関数 $G$ についても $P(y_n=1\mid G)=\frac12$、$R(G)=\frac14$。
  2. 先頭 $n$ 個が中央公平である確率は、（長さ $n$ の中央公平な語の数）$/2^n$ で、$n\to\infty$ で0へ向かう。確率1で、列は中央公平でない。独立な公平コインは、今回の族に入らない。
- **証明.** 1 は独立性。2: K2 の3から、長さ $n\ge4$ の中央公平な語は、先頭 $m=\lfloor n/2\rfloor+2$ 個が balanced である（$2m-4\le n$、$m\le n$）。その数は $g(m)2^{n-m}$ 以下で、確率は $g(m)/2^m\le m^3/2^m$ 以下である。列の全体が中央公平である確率は、どの $n$ についても、これ以下である。$\square$
- **確かめる check.** `all_prefixes_kept`、`every_bucket_exactly_half`、`every_risk_is_quarter`（`iid_control`）。確率は、値 `p_central_fair` として出力する。
- **境界.** 区分のどこかで確率が $\frac12$ からずれたら、支持ではなく、区分が $y_n$ を見ている実装の誤りとして扱う。仮定のもとでは次の玉が決まる列でも、独立なコインでは、次は五分五分である。

## 4. 既存の定理の仮定の置き換え（K8）と、統合形の六項目との対応

### 4.1 K8 — 既存の定理の仮定を置き換えられる範囲

K7 により、「回転で作る列で、位相が一様」という仮定は、「定常で、反転の首飾りが中央公平」に置き換えることができる。置き換えで同じになるのは、族（法則）だけである。回転数についての知識と分布は、別に与える。

| 既存の定理 | もとの仮定 | 置き換えた仮定 | 同じになるもの | 別に与えるもの |
| --- | --- | --- | --- | --- |
| 周期ネックレス形（D-012） | $0^{2k}1^{2k}$ を一様な位相から周期的に読む。$k\ge1$ は既知 | 定常で、反転の首飾りが中央公平で、反転の頻度が確率1で $\frac1{2k}$ | 法則そのもの（K7 の5。$p=1$ で、成分は一つ） | 反転の頻度が $\frac1{2k}$ であること（観測者が $k$ を知っていること） |
| 両必須相乗形（D-014） | 同じ族。$k\ge2$ | 同じ | 同じ | 同じ |
| 偏差帯形（回転コイン族の部分） | $\mathcal R_\alpha$。$\alpha\in(0,\frac12)$ は既知 | 定常で、反転の首飾りが中央公平で、反転の頻度が確率1で $2\alpha$ | $\alpha$ が無理数か、既約分母が偶数の有理数なら、法則そのもの（K7 の1、2） | 回転数が既知であること。既約分母が奇数の有理数では、二つの成分の重みが $\frac12$ ずつであること（表と裏を入れ替えても法則が変わらない、という仮定で足りる） |
| 未知回転形 | $\mathcal M_{a,b}$。$\alpha\sim\mathrm{Unif}(a,b)$ と $\Phi\sim\mathrm{Unif}[0,1)$ が独立 | 定常で、反転の首飾りが中央公平で、反転の頻度の分布が $(2a,2b)$ 上の一様分布 | 法則そのもの（有理数の重みは0）。位相が一様であることは、仮定ではなく結論になる | 回転数の分布が一様であること（仮定からは決まらない） |
| 公平切断形 | $\mathcal R_\alpha$。$\alpha$ は既知で、観測の数は偶数 | 偏差帯形と同じ | 同じ | 同じ |

特徴、基準、情報の締切、観測者が知っている量は、置き換えで変わらない。既存の定理の命題は、置き換えた仮定のもとで、同じ文のまま成り立つ。偏差帯形の定理の帯つき一様コイン族は、今回の範囲の外である。既存の文書と六項目の判定は、書き換えない。置き換えは、族の書き方を替えるだけで、それぞれの定理の特徴についての判定を動かさない。

- **確かめる check.** 置き換えそのものを確かめる check は無い（K7 の check が、族の一致の有限の面を確かめる）。値の突き合わせ（`rotation` と偏差帯形の結果、`uniform_slope` と未知回転形の結果）は、Commander の参考の照合で行う。証拠には数えない。
- **境界.** 置き換えられるのは、族を決める部分だけである。回転数が既知であること、回転数の分布、分母が奇数の有理数での成分の重みは、首飾りの切れ方からは出ない。

### 4.2 統合形の六項目との対応

`harness/EVALUATION.md` の「ナッツ予想の統合形を証明済みとする合格条件」の各項目に、命題を対応づける。族は、定常で、反転の首飾りが中央公平なコインの過程である。判定は、設計と採用の時点の見込みで、確定するのは、Reviewerの評価と本人の判断の後である。この文書は、確定した判定を書かない。

| 項目 | 対応する命題 | 見込み | 但し書き |
| --- | --- | --- | --- |
| 1 選択収束 | 新しい命題は無い。偏差帯形の定理の R1・R1b、未知回転形の定理の M8 を、K8 を通して引く | **部分的**（引き継ぎだけ） | 今回の定理には、選び方の規則も $V_n$ も無い。今回足すのは、選ばない場合の頻度が在ること（K3）だけである。今回の族の全体では、成り立たない（傾き $p/q$ では、$q$ の倍数ごとに選ぶと、選んだ列は定数になる。分母が奇数の回転数では、表の頻度が $\frac12$ にならない成分がある） |
| 2 公平構造予測 | K1、K2、K5、K6、K7、K9、K12 | **部分的** | 文言どおりに読めば、二つの要件（列だけから計算できる $C_n$ を導くこと、基準の後で足すと示すこと）の、どちらも満たさない。部分的と読めるのは、正準定義の N2 の最後の一文（どの切断数と位置が未来を制約するか）への答えとしてだけである。評価者Aが挙げた三つの欠けのうち、答えるのは (iii) だけで、それも仮定の言い換えとしてである。仮定は、Necklace Splitting の定理より強い |
| 3 最小予測状態 | 新しい命題は無い | **満たさない**（文言） | 状態は、族の中で、観測した列と一対一である（偏差帯形の定理の R4、未知回転形の定理の M3）。仮定を首飾りの言葉に替えても同じで、今回は何も足さない |
| 4 一般未来情報抽出 | K10、K11、K8 | **条件つき**（傾きの分布を入れた部分族での引き継ぎ。今回の命題だけでは満たさない） | 今回は $V_n$、$C_n$ を置かないので、項目の式には対象が無い。今回の新しい命題は上界（K10）で、基準との差ではない。仮定だけで決まる族の全体には、どの基準に対しても改善が0の成員がある（傾きが一点0など） |
| 5 IIDで0、列の全体を超えない | K13、P0 | 満たす | — |
| 6 独立の導出と実装、複数の条件、未調整holdout | 8節の手続き | 実行で確かめる | holdoutは、証明した式を別の条件で厳密に計算し直すもので、統計的な再現ではない。無限の列についての命題（K2 の2、K3 の1、K4、K6 の無理数の部分、K7 の1）は、計算では確かめられない。足した命題（K2 の3′、6、7、K4 の2′）は、二つの実装の一致では有限の場合しか確かめられず、Reviewer の導き直しが要る |

満たすと言い切ることのできない項目は、1、2、3、4 である。この文書は、周期を持たない族で統合形を証明済みと書かない。

**項目2（公平構造予測）の材料.** 項目の文は「Necklace Splittingの公平分割構造からprefix-only $C_n$ を導き、適切な基準情報後にも未来分布へ追加情報を持つ条件を定理拡張または系として示す」である。公平切断形の定理について、評価者Aは、後半が三つの点で欠けると判定した。(i) 正準定義の式（$(B,V)$ の後で $C$ が足す）の命題が無い。(ii) 使うのは公平な切れ目ではなく、公平でない切り方も含めた偏りの値の全体である。(iii) 予測の力は回転の法則から出る。

- **(iii) に、仮定の言い換えとして答える.** 回転という法則は、切れ方の仮定と定常性から導かれ（K6、K7）、逆も成り立つ（K5）。正準定義の N2 が求める「どの存在・位置・切断数・配分が未来分布を制約するのか」には、次の組で答える。切断数1・位置は真ん中が、全ての区間で成り立つことは、未来を balanced な延長に絞り、定常ならriskを0へ向かわせる（K9、K10）。ずれ2まででは、未来は決まらない（K12 の2）。存在だけでは、何も絞らない（K12 の3）。
- **(i) には答えない.** $(B,V)$ の後で $C$ が足す、という形の命題は、今回も無い。
- **(ii) には答えない.** 今回は特徴を定義しない。族の中では、観測した列の全ての偶数長の区間が中央公平なので、「真ん中の一本が公平か」は定数で、何も運ばない。予測に使う情報は、どの区間で1の数が奇数か、ずれがどちら向きかで、列そのものと同じ情報である。項目の前半（prefix-only $C_n$ を導く）に当たるものが、今回は無い。
- **仮定は、Necklace Splitting の定理より強い.** 定理の系ではない。仮定は、未来の全ての区間についての、生成の法則への条件であり（入れた条件）、観測した有限の列からは確かめられない（K2 の4、6）。同値の中身は、既存の理論である（balanced と回転の同値は Morse–Hedlund の定理。隣り合う区間だけに弱めても同じになることは、初等的な恒等式）。K2 の3′と6は、有限の観測から仮定を確かめられない、という側を強める材料で、項目を満たす側の材料ではない。

N1–N4 との対応は、次のとおりである。N1 と N3 に、新しい命題は無い。N2 は上のとおりである。N4 は、K10（上界）と K11（値と、既存の命題の引き継ぎ）である。

## 5. 値の表

値は、登録した121件を実装Aで計算した結果（[`results/necklace_premise_nuts_theorem_exact.json`](../results/necklace_premise_nuts_theorem_exact.json)）から写した。分数と $\mathbb Q(\sqrt d)$ の元は、厳密な値である。小数は、artifact の `meta.display` に在る表示用の値（厳密な値を小数10桁に四捨五入したもの）で、証拠にも照合にも使わない。「（長い）」と書いた値は、厳密な値が長いので小数だけを載せた。厳密な値は、artifact の `results` に在る。

読み方の決まり:

- 「差が0の基準」は、その基準のriskが $R_H(n)$ と厳密に等しい基準である。勝てない基準と、等しくなる基準を省かない。
- 主張する比較は、命題で条件を示したものだけである（`none`、`last`、`markov_k`）。それ以外（`count`、`count_last`、`run`）は、値を報告するだけである。
- 今回の予測は、列の全体を使う予測そのものである。差は、情報を落とした基準に対するものだけで、傾きの分布を入れて初めて出る。
- $C=2,3$ の数は、値の報告である。命題は K12 の2と K2 の3′の上界だけである。

### 5.1 語の数

長さ $n$ の語の数を、条件ごとに並べる。$C=1$ は `cf:C=1:n=41:M=78`、$C=2$ は `cf:C=2:n=6:M=22`、$C=3$ は `cf:C=3:n=6:M=18` の `fair_counts` の値である（同じ $C$ の条件は、同じ値を持つ）。$g(n)$ と $r(n)$ は式の値である。

| 長さ $n$ | 全ての語 $2^n$ | ずれ3まで（$C=3$） | ずれ2まで（$C=2$） | 中央公平（$C=1$） | balanced $g(n)$ | 延長を二つ持つ balanced な語 $r(n)$ |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 2 | 2 | 2 | 2 | 2 | 2 |
| 2 | 4 | 4 | 4 | 4 | 4 | 4 |
| 3 | 8 | 8 | 8 | 8 | 8 | 6 |
| 4 | 16 | 16 | 16 | 14 | 14 | 10 |
| 5 | 32 | 32 | 32 | 24 | 24 | 12 |
| 6 | 64 | 64 | 62 | 38 | 36 | 18 |
| 7 | 128 | 128 | 120 | 58 | 54 | 22 |
| 8 | 256 | 254 | 224 | 78 | 76 | 28 |
| 9 | 512 | 504 | 418 | 108 | 104 | 32 |
| 10 | 1024 | 988 | 752 | 146 | 136 | 42 |
| 11 | 2048 | 1936 | 1354 | 194 | 178 | 46 |
| 12 | 4096 | 3742 | 2360 | 238 | 224 | 58 |
| 14 | 16384 | 13788 | 7016 | 360 | 346 | 72 |
| 16 | 65536 | 49540 | 19960 | 536 | 498 | 96 |
| 18 | 262144 | 173996 | 54808 | 746 | 696 | 120 |
| 20 | 1048576 | — | 145488 | 994 | 944 | 140 |
| 22 | 4194304 | — | 377246 | 1316 | 1234 | 172 |
| 24 | 16777216 | — | — | 1684 | 1586 | 200 |
| 32 | 4294967296 | — | — | 3868 | 3650 | 344 |
| 40 | 1099511627776 | — | — | 7486 | 6980 | 530 |
| 48 | 281474976710656 | — | — | 12724 | 11926 | 754 |
| 56 | 72057594037927936 | — | — | 20002 | 18776 | 1000 |
| 64 | 18446744073709551616 | — | — | 29700 | 27834 | 1308 |
| 78 | 302231454903657293676544 | — | — | 53332 | 49958 | 1934 |

- 中央公平な語と balanced な語の数は、長さ5まで同じで、長さ6で初めて分かれる（`001011` と `110100`）。差は、先へ伸ばせない語の数である（K2 の4、6）。
- balanced な語は $n^3$ 以下でしか増えない（K10 の証明）。中央公平な語の数も、表の範囲では、同じ程度の増え方である（この増え方の式は、命題にしない）。
- $C=2$、$C=3$ の数は、表の範囲では、長さが1増えるごとに、$C=2$ で約1.6倍から1.8倍、$C=3$ で約1.9倍になる。増え方の率は、値の観察で、命題にしない。命題にするのは、組の語による下界 $2^{\lfloor n/2\rfloor}$ だけである（K12 の2）。

### 5.2 先頭の集合（$C=1$）

長さ $M$ の中央公平な語の、先頭 $n$ 個の種類の数と、それが balanced な語の数 $g(n)$ に等しくなる最小の長さ（`stabilization`）である。

| 条件 | 区分 | $n$ | $M$ | $2n-4$ | $n+\lfloor n/3\rfloor$ | $\sigma(n)$ | 長さ $n$ の中央公平な語 | 長さ $M$ の語の先頭 $n$ 個の種類 | $g(n)$ | `stabilization` | 先頭の窓の差の最大 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `cf:C=1:n=5:M=6` | 探索 | 5 | 6 | 6 | 6 | 5 | 24 | 24 | 24 | 5 | 1 |
| `cf:C=1:n=6:M=8` | 探索 | 6 | 8 | 8 | 8 | 8 | 38 | 36 | 36 | 8 | 1 |
| `cf:C=1:n=8:M=12` | 探索 | 8 | 12 | 12 | 10 | 9 | 78 | 76 | 76 | 9 | 1 |
| `cf:C=1:n=12:M=20` | 探索 | 12 | 20 | 20 | 16 | 16 | 238 | 224 | 224 | 16 | 1 |
| `cf:C=1:n=20:M=26` | 探索 | 20 | 26 | 36 | 26 | 26 | 994 | 944 | 944 | 26 | 1 |
| `cf:C=1:n=20:M=36` | 探索 | 20 | 36 | 36 | 26 | 26 | 994 | 944 | 944 | 26 | 1 |
| `cf:C=1:n=40:M=64` | 探索 | 40 | 64 | 76 | 53 | 53 | 7486 | 6980 | 6980 | 53 | 1 |
| `cf:C=1:n=41:M=78` | validation | 41 | 78 | 78 | 54 | 54 | 8054 | 7510 | 7510 | 54 | 1 |
| `cf:C=1:n=42:M=56` | validation | 42 | 56 | 80 | 56 | 56 | 8626 | 8052 | 8052 | 56 | 1 |

- 9件の全部で、`stabilization` は $\sigma(n)$ に等しい（`stabilization_matches_formula`）。長さ $M$ の語の先頭 $n$ 個の集合は、balanced な語の集合に等しい（`short_extension_forces_balanced_prefix`。9件とも $M\ge n+\lfloor n/3\rfloor$）。
- `cf:C=1:n=20:M=26` と `cf:C=1:n=42:M=56` は、$M=n+\lfloor n/3\rfloor$ ちょうどの条件である。余地 $2n-4$ の命題（K2 の3）は適用されず、余地 $n+\lfloor n/3\rfloor$ の命題（3′）が適用される。`cf:C=1:n=40:M=64` も、余地 $2n-4$ には足りず、3′だけが適用される。
- `cf:C=1:n=8:M=12` は、$\sigma(8)=9$ で、$n+\lfloor n/3\rfloor=10$ より1小さい（K2 の6の例外）。
- 封印の後に選ぶ候補は、$n\ge49$ である。$n=43..48$ は、提案Aが一部を計算したので、候補から外してある（8.1節の開示）。

`prefix_counts`（長さ $m=n,n+1,\dots$ の語の、先頭 $n$ 個の種類の数）の例:

- `cf:C=1:n=12:M=20`: 238、232、228、228、224（$m=16$ で $g(12)=224$ になり、$m=20$ まで同じ）
- `cf:C=1:n=20:M=36`: 994、984、976、968、952、948、944（$m=26$ で $g(20)=944$ になり、$m=36$ まで同じ）
- `cf:C=1:n=42:M=56`: 8626、8578、8512、8472、8432、8392、8332、8288、8252、8224、8172、8120、8088、8064、8052（$m=56=M$ で $g(42)=8052$ になる）
- `cf:C=1:n=41:M=78`: 8054、8006、7958、7894、7854、7814、7774、7718、7674、7646、7618、7566、7534、7510（$m=54$ で $g(41)=7510$ になり、$m=78$ まで同じ）

### 5.3 ずれを許した場合（$C=2,3$。値の報告）

| 条件 | 区分 | $n$ | $M$ | 長さ $n$ の語 | 長さ $M$ の語の先頭 $n$ 個の種類 | $g(n)$ | $2^n$ | 先頭の窓の差の最大 | 上界 $\lfloor3C/2\rfloor$ | 上界 $B_C$ | 組の語 | 組の過程の $R_H(n)$ |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- | ---: | --- |
| `cf:C=2:n=6:M=22` | 探索 | 6 | 22 | 62 | 62 | 36 | 64 | 2 | 3（適用） | 3（適用） | 22 | $\frac{13}{96}$（0.1354166667） |
| `cf:C=2:n=8:M=22` | 探索 | 8 | 22 | 224 | 224 | 76 | 256 | 3 | 3（適用） | 3（適用） | 46 | $\frac{25}{192}$（0.1302083333） |
| `cf:C=2:n=10:M=22` | 探索 | 10 | 22 | 752 | 746 | 136 | 1024 | 3 | 3（適用） | 3（適用） | 94 | $\frac{49}{384}$（0.1276041667） |
| `cf:C=2:n=12:M=22` | 探索 | 12 | 22 | 2360 | 2328 | 224 | 4096 | 3 | 3（適用） | 3（適用） | 190 | $\frac{97}{768}$（0.1263020833） |
| `cf:C=3:n=6:M=18` | 探索 | 6 | 18 | 64 | 64 | 36 | 64 | 3 | 4（適用） | 5（適用） | 22 | $\frac{13}{96}$（0.1354166667） |
| `cf:C=3:n=8:M=18` | 探索 | 8 | 18 | 254 | 254 | 76 | 256 | 3 | 4（適用） | 5（適用） | 46 | $\frac{25}{192}$（0.1302083333） |
| `cf:C=3:n=10:M=18` | 探索 | 10 | 18 | 988 | 988 | 136 | 1024 | 4 | 4（適用） | 5（適用） | 94 | $\frac{49}{384}$（0.1276041667） |
| `cf:C=3:n=12:M=18` | 探索 | 12 | 18 | 3742 | 3738 | 224 | 4096 | 4 | 4（適用しない） | 5（適用） | 190 | $\frac{97}{768}$（0.1263020833） |
| `cf:C=2:n=7:M=22` | validation | 7 | 22 | 120 | 120 | 54 | 128 | 2 | 3（適用） | 3（適用） | 30 | $\frac{17}{128}$（0.1328125000） |
| `cf:C=2:n=11:M=22` | validation | 11 | 22 | 1354 | 1340 | 178 | 2048 | 3 | 3（適用） | 3（適用） | 126 | $\frac{65}{512}$（0.1269531250） |
| `cf:C=3:n=7:M=18` | validation | 7 | 18 | 128 | 128 | 54 | 128 | 3 | 4（適用） | 5（適用） | 30 | $\frac{17}{128}$（0.1328125000） |
| `cf:C=3:n=11:M=18` | validation | 11 | 18 | 1936 | 1936 | 178 | 2048 | 4 | 4（適用） | 5（適用） | 126 | $\frac{65}{512}$（0.1269531250） |

- 先頭の窓の差の最大は、$C=2$ で3、$C=3$ で4まで出ている。どちらも上界 $\lfloor3C/2\rfloor$ の値である（有限の語で届く。無限の列でも届くことは、K12 の境界の例）。
- `cf:C=3:n=12:M=18` は、$M<2n-4$ なので、上界 $\lfloor3C/2\rfloor$ の命題（K2 の3）は適用されない。余地 $n+\lfloor n/3\rfloor$ の上界 $B_3=5$（3′）は適用される。
- 長さ $M$ の語の先頭 $n$ 個の種類は、どの条件でも、balanced な語の数よりずっと多く、組の語の数以上である（`prefix_count_at_least_pair_bound`）。
- 組の過程の $R_H(n)$ は、$n$ に依らず $\frac18$ より大きい。表の値は、奇数 $n=2j-1$ で $\frac18+2^{-(j+3)}$、偶数 $n=2j$ で $\frac18+\frac1{3\cdot2^{j+2}}$ に合う（test で $n\le14$ まで確かめる）。この式は値の観察で、命題にしない。命題は下界 $\frac18$ だけである。

### 5.4 傾きが既知の場合（`rotation`）

傾き $\gamma$ を知っている観測者の値である。語の数と、次が決まらない語の数は、K9 の3（一点）の式に一致した（`word_count_matches`、`undetermined_count_matches`）。$R(\mathrm{none})$ は $\gamma(1-\gamma)$ に一致した（`none_risk_closed_form`）。$R_H(n)$ は、次の式に一致した（`full_history_risk_closed_form`）。新しい点 $\mathrm{frac}(-(n+1)\gamma)$ が、区切り $\{\mathrm{frac}(-t\gamma):0\le t\le n\}$ のどれかに重なれば0。重ならなければ、円周の上の両隣の区切りまでの距離を $a$、$b$ として $\frac{ab}{a+b}$（K9 の3の証明のとおり、次が決まらない語は、新しい点が内側に落ちる区画の語だけで、その区画の長さは $a+b$、次の一個は長さ $a$ の部分と長さ $b$ の部分で分かれる）。コインの列の数は、語の数の2倍である（`coin_lift_matches_rotation_coin`）。

| 条件 | 区分 | 傾き $\gamma$ | $n$ | 語の数 | 次が決まらない語 | $R(\mathrm{none})$ | $R_H(n)$ | コインの列の数 | コインの成分 | 一周期の表の数 |
| --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | --- | --- |
| `mech-alg:d=5:a=3/2:b=-1/2:n=5` | 探索 | $\frac{3}{2}-\frac{1}{2}\sqrt{5}$ | 5 | 6 | 1 | $-2+\sqrt{5}$（0.2360679775） | $9-4\sqrt{5}$（0.0557280900） | 12 | — | — |
| `mech-alg:d=5:a=3/2:b=-1/2:n=13` | 探索 | $\frac{3}{2}-\frac{1}{2}\sqrt{5}$ | 13 | 14 | 1 | $-2+\sqrt{5}$（0.2360679775） | $\frac{47}{2}-\frac{21}{2}\sqrt{5}$（0.0212862363） | 28 | — | — |
| `mech-alg:d=5:a=3/2:b=-1/2:n=20` | 探索 | $\frac{3}{2}-\frac{1}{2}\sqrt{5}$ | 20 | 21 | 1 | $-2+\sqrt{5}$（0.2360679775） | $-38+17\sqrt{5}$（0.0131556175） | 42 | — | — |
| `mech-alg:d=5:a=3:b=-1:n=7` | 探索 | $3-\sqrt{5}$ | 7 | 8 | 1 | $-11+5\sqrt{5}$（0.1803398875） | $47-21\sqrt{5}$（0.0425724725） | 16 | — | — |
| `mech-alg:d=5:a=3:b=-1:n=11` | 探索 | $3-\sqrt{5}$ | 11 | 12 | 1 | $-11+5\sqrt{5}$（0.1803398875） | $\frac{65}{4}-\frac{29}{4}\sqrt{5}$（0.0385071631） | 24 | — | — |
| `mech-alg:d=5:a=3:b=-1:n=23` | 探索 | $3-\sqrt{5}$ | 23 | 24 | 1 | $-11+5\sqrt{5}$（0.1803398875） | $-199+89\sqrt{5}$（0.0100499975） | 48 | — | — |
| `mech-alg:d=2:a=-1:b=1:n=8` | 探索 | $-1+\sqrt{2}$ | 8 | 9 | 1 | $-4+3\sqrt{2}$（0.2426406871） | $-24+17\sqrt{2}$（0.0416305603） | 18 | — | — |
| `mech-alg:d=2:a=-1:b=1:n=13` | 探索 | $-1+\sqrt{2}$ | 13 | 14 | 1 | $-4+3\sqrt{2}$（0.2426406871） | $-12+\frac{17}{2}\sqrt{2}$（0.0208152802） | 28 | — | — |
| `mech-rat:p=1:q=3:n=5` | 探索 | $\frac{1}{3}$ | 5 | 3 | 0 | $\frac{2}{9}$（0.2222222222） | $0$（0.0000000000） | 6 | 1 | 3 |
| `mech-rat:p=2:q=5:n=8` | 探索 | $\frac{2}{5}$ | 8 | 5 | 0 | $\frac{6}{25}$（0.2400000000） | $0$（0.0000000000） | 10 | 2 | 2、3 |
| `mech-rat:p=3:q=8:n=13` | 探索 | $\frac{3}{8}$ | 13 | 8 | 0 | $\frac{15}{64}$（0.2343750000） | $0$（0.0000000000） | 16 | 1 | 8 |
| `mech-rat:p=2:q=3:n=7` | 探索 | $\frac{2}{3}$ | 7 | 3 | 0 | $\frac{2}{9}$（0.2222222222） | $0$（0.0000000000） | 6 | 2 | 1、2 |
| `mech-rat:p=4:q=5:n=7` | 探索 | $\frac{4}{5}$ | 7 | 5 | 0 | $\frac{4}{25}$（0.1600000000） | $0$（0.0000000000） | 10 | 2 | 2、3 |
| `mech-rat:p=1:q=2:n=4` | 探索 | $\frac{1}{2}$ | 4 | 2 | 0 | $\frac{1}{4}$（0.2500000000） | $0$（0.0000000000） | 4 | 1 | 2 |
| `mech-rat:p=3:q=7:n=11` | 探索 | $\frac{3}{7}$ | 11 | 7 | 0 | $\frac{12}{49}$（0.2448979592） | $0$（0.0000000000） | 14 | 1 | 7 |
| `mech-rat:p=4:q=7:n=7` | 探索 | $\frac{4}{7}$ | 7 | 7 | 0 | $\frac{12}{49}$（0.2448979592） | $0$（0.0000000000） | 14 | 2 | 3、4 |
| `mech-cyc:k=1` | 探索 | $\frac{1}{2}$ | 3 | 2 | 0 | $\frac{1}{4}$（0.2500000000） | $0$（0.0000000000） | 4 | 1 | 2 |
| `mech-cyc:k=2` | 探索 | $\frac{1}{4}$ | 7 | 4 | 0 | $\frac{3}{16}$（0.1875000000） | $0$（0.0000000000） | 8 | 1 | 4 |
| `mech-cyc:k=3` | 探索 | $\frac{1}{6}$ | 11 | 6 | 0 | $\frac{5}{36}$（0.1388888889） | $0$（0.0000000000） | 12 | 1 | 6 |
| `mech-cyc:k=4` | 探索 | $\frac{1}{8}$ | 15 | 8 | 0 | $\frac{7}{64}$（0.1093750000） | $0$（0.0000000000） | 16 | 1 | 8 |
| `mech-cyc:k=5` | 探索 | $\frac{1}{10}$ | 19 | 10 | 0 | $\frac{9}{100}$（0.0900000000） | $0$（0.0000000000） | 20 | 1 | 10 |
| `mech-cyc:k=6` | 探索 | $\frac{1}{12}$ | 23 | 12 | 0 | $\frac{11}{144}$（0.0763888889） | $0$（0.0000000000） | 24 | 1 | 12 |
| `mech-cyc:k=7` | 探索 | $\frac{1}{14}$ | 27 | 14 | 0 | $\frac{13}{196}$（0.0663265306） | $0$（0.0000000000） | 28 | 1 | 14 |
| `mech-irr:d=5:c=1:n=4` | validation | $-2+\sqrt{5}$ | 4 | 5 | 1 | $-11+5\sqrt{5}$（0.1803398875） | $47-21\sqrt{5}$（0.0425724725） | 10 | — | — |
| `mech-irr:d=5:c=1:n=20` | validation | $-2+\sqrt{5}$ | 20 | 21 | 1 | $-11+5\sqrt{5}$（0.1803398875） | $-199+89\sqrt{5}$（0.0100499975） | 42 | — | — |
| `mech-irr:d=5:c=1:n=54` | validation | $-2+\sqrt{5}$ | 54 | 55 | 1 | $-11+5\sqrt{5}$（0.1803398875） | $-55+\frac{123}{5}\sqrt{5}$（0.0072722465） | 110 | — | — |
| `mech-irr:d=5:c=1:n=143` | validation | $-2+\sqrt{5}$ | 143 | 144 | 1 | $-11+5\sqrt{5}$（0.1803398875） | $843-377\sqrt{5}$（0.0023724826） | 288 | — | — |
| `mech-irr:d=7:c=1:n=4` | validation | $-2+\sqrt{7}$ | 4 | 5 | 1 | $-13+5\sqrt{7}$（0.2287565553） | $\frac{61}{3}-\frac{23}{3}\sqrt{7}$（0.0492399485） | 10 | — | — |
| `mech-irr:d=7:c=1:n=20` | validation | $-2+\sqrt{7}$ | 20 | 21 | 1 | $-13+5\sqrt{7}$（0.2287565553） | $-209+79\sqrt{7}$（0.0143535741） | 42 | — | — |
| `mech-irr:d=7:c=1:n=54` | validation | $-2+\sqrt{7}$ | 54 | 55 | 1 | $-13+5\sqrt{7}$（0.2287565553） | $-\frac{463}{2}+\frac{175}{2}\sqrt{7}$（0.0032397182） | 110 | — | — |
| `mech-irr:d=7:c=1:n=143` | validation | $-2+\sqrt{7}$ | 143 | 144 | 1 | $-13+5\sqrt{7}$（0.2287565553） | $\frac{1225}{6}-\frac{463}{6}\sqrt{7}$（0.0028571628） | 288 | — | — |
| `mech-irr:d=14:c=1:n=4` | validation | $-3+\sqrt{14}$ | 4 | 5 | 1 | $-26+7\sqrt{14}$（0.1916017074） | $-43+\frac{23}{2}\sqrt{14}$（0.0290599479） | 10 | — | — |
| `mech-irr:d=14:c=1:n=20` | validation | $-3+\sqrt{14}$ | 20 | 21 | 1 | $-26+7\sqrt{14}$（0.1916017074） | $19-\frac{71}{14}\sqrt{14}$（0.0244518242） | 42 | — | — |
| `mech-irr:d=14:c=1:n=54` | validation | $-3+\sqrt{14}$ | 54 | 55 | 1 | $-26+7\sqrt{14}$（0.1916017074） | $-782+209\sqrt{14}$（0.0063938358） | 110 | — | — |
| `mech-irr:d=14:c=1:n=143` | validation | $-3+\sqrt{14}$ | 143 | 144 | 1 | $-26+7\sqrt{14}$（0.1916017074） | $-1289+\frac{689}{2}\sqrt{14}$（0.0009697436） | 288 | — | — |
| `mech-cyc:k=16` | validation | $\frac{1}{32}$ | 63 | 32 | 0 | $\frac{31}{1024}$（0.0302734375） | $0$（0.0000000000） | 64 | 1 | 32 |
| `mech-cyc:k=24` | validation | $\frac{1}{48}$ | 95 | 48 | 0 | $\frac{47}{2304}$（0.0203993056） | $0$（0.0000000000） | 96 | 1 | 48 |
| `mech-cyc:k=48` | validation | $\frac{1}{96}$ | 191 | 96 | 0 | $\frac{95}{9216}$（0.0103081597） | $0$（0.0000000000） | 192 | 1 | 96 |
| `mech-cyc:k=96` | validation | $\frac{1}{192}$ | 383 | 192 | 0 | $\frac{191}{36864}$（0.0051812066） | $0$（0.0000000000） | 384 | 1 | 192 |
| `mech-rat:p=5:q=9:n=7` | validation | $\frac{5}{9}$ | 7 | 8 | 1 | $\frac{20}{81}$（0.2469135802） | $\frac{1}{18}$（0.0555555556） | 16 | 1 | 9 |
| `mech-rat:p=5:q=9:n=8` | validation | $\frac{5}{9}$ | 8 | 9 | 0 | $\frac{20}{81}$（0.2469135802） | $0$（0.0000000000） | 18 | 1 | 9 |
| `mech-rat:p=5:q=9:n=17` | validation | $\frac{5}{9}$ | 17 | 9 | 0 | $\frac{20}{81}$（0.2469135802） | $0$（0.0000000000） | 18 | 1 | 9 |
| `mech-rat:p=5:q=9:n=20` | validation | $\frac{5}{9}$ | 20 | 9 | 0 | $\frac{20}{81}$（0.2469135802） | $0$（0.0000000000） | 18 | 1 | 9 |
| `mech-rat:p=9:q=11:n=9` | validation | $\frac{9}{11}$ | 9 | 10 | 1 | $\frac{18}{121}$（0.1487603306） | $\frac{1}{22}$（0.0454545455） | 20 | 1 | 11 |
| `mech-rat:p=9:q=11:n=10` | validation | $\frac{9}{11}$ | 10 | 11 | 0 | $\frac{18}{121}$（0.1487603306） | $0$（0.0000000000） | 22 | 1 | 11 |
| `mech-rat:p=9:q=11:n=21` | validation | $\frac{9}{11}$ | 21 | 11 | 0 | $\frac{18}{121}$（0.1487603306） | $0$（0.0000000000） | 22 | 1 | 11 |
| `mech-rat:p=9:q=11:n=24` | validation | $\frac{9}{11}$ | 24 | 11 | 0 | $\frac{18}{121}$（0.1487603306） | $0$（0.0000000000） | 22 | 1 | 11 |
| `mech-rat:p=6:q=7:n=5` | validation | $\frac{6}{7}$ | 5 | 6 | 1 | $\frac{6}{49}$（0.1224489796） | $\frac{1}{14}$（0.0714285714） | 12 | 2 | 3、4 |
| `mech-rat:p=6:q=7:n=6` | validation | $\frac{6}{7}$ | 6 | 7 | 0 | $\frac{6}{49}$（0.1224489796） | $0$（0.0000000000） | 14 | 2 | 3、4 |
| `mech-rat:p=6:q=7:n=8` | validation | $\frac{6}{7}$ | 8 | 7 | 0 | $\frac{6}{49}$（0.1224489796） | $0$（0.0000000000） | 14 | 2 | 3、4 |
| `mech-rat:p=8:q=9:n=7` | validation | $\frac{8}{9}$ | 7 | 8 | 1 | $\frac{8}{81}$（0.0987654321） | $\frac{1}{18}$（0.0555555556） | 16 | 2 | 4、5 |
| `mech-rat:p=8:q=9:n=8` | validation | $\frac{8}{9}$ | 8 | 9 | 0 | $\frac{8}{81}$（0.0987654321） | $0$（0.0000000000） | 18 | 2 | 4、5 |
| `mech-rat:p=8:q=9:n=10` | validation | $\frac{8}{9}$ | 10 | 9 | 0 | $\frac{8}{81}$（0.0987654321） | $0$（0.0000000000） | 18 | 2 | 4、5 |
| `mech-irr:d=11:c=1:n=7` | validation | $-3+\sqrt{11}$ | 7 | 8 | 1 | $-23+7\sqrt{11}$（0.2163735325） | $\frac{123}{7}-\frac{37}{7}\sqrt{11}$（0.0406975367） | 16 | — | — |
| `mech-irr:d=11:c=1:n=30` | validation | $-3+\sqrt{11}$ | 30 | 31 | 1 | $-23+7\sqrt{11}$（0.2163735325） | $-461+139\sqrt{11}$（0.0108458594） | 62 | — | — |
| `mech-irr:d=11:c=1:n=89` | validation | $-3+\sqrt{11}$ | 89 | 90 | 1 | $-23+7\sqrt{11}$（0.2163735325） | $\frac{1655}{2}-\frac{499}{2}\sqrt{11}$（0.0021148063） | 180 | — | — |
| `mech-irr:d=11:c=1:n=200` | validation | $-3+\sqrt{11}$ | 200 | 201 | 1 | $-23+7\sqrt{11}$（0.2163735325） | $\frac{2849}{10}-\frac{859}{10}\sqrt{11}$（0.0019305085） | 402 | — | — |
| `mech-irr:d=13:c=2:n=7` | validation | $-\frac{3}{2}+\frac{1}{2}\sqrt{13}$ | 7 | 8 | 1 | $-7+2\sqrt{13}$（0.2111025509） | $\frac{29}{3}-\frac{8}{3}\sqrt{13}$（0.0518632654） | 16 | — | — |
| `mech-irr:d=13:c=2:n=30` | validation | $-\frac{3}{2}+\frac{1}{2}\sqrt{13}$ | 30 | 31 | 1 | $-7+2\sqrt{13}$（0.2111025509） | $-\frac{191}{6}+\frac{53}{6}\sqrt{13}$（0.0157029333） | 62 | — | — |
| `mech-irr:d=13:c=2:n=89` | validation | $-\frac{3}{2}+\frac{1}{2}\sqrt{13}$ | 89 | 90 | 1 | $-7+2\sqrt{13}$（0.2111025509） | $\frac{631}{6}-\frac{175}{6}\sqrt{13}$（0.0047544656） | 180 | — | — |
| `mech-irr:d=13:c=2:n=200` | validation | $-\frac{3}{2}+\frac{1}{2}\sqrt{13}$ | 200 | 201 | 1 | $-7+2\sqrt{13}$（0.2111025509） | $-\frac{1691}{2}+\frac{469}{2}\sqrt{13}$（0.0017740963） | 402 | — | — |
| `mech-irr:d=19:c=3:n=7` | validation | $-\frac{4}{3}+\frac{1}{3}\sqrt{19}$ | 7 | 8 | 1 | $-\frac{47}{9}+\frac{11}{9}\sqrt{19}$（0.1053209310） | $-\frac{47}{30}+\frac{11}{30}\sqrt{19}$（0.0315962793） | 16 | — | — |
| `mech-irr:d=19:c=3:n=30` | validation | $-\frac{4}{3}+\frac{1}{3}\sqrt{19}$ | 30 | 31 | 1 | $-\frac{47}{9}+\frac{11}{9}\sqrt{19}$（0.1053209310） | $-77+\frac{53}{3}\sqrt{19}$（0.0072146692） | 62 | — | — |
| `mech-irr:d=19:c=3:n=89` | validation | $-\frac{4}{3}+\frac{1}{3}\sqrt{19}$ | 89 | 90 | 1 | $-\frac{47}{9}+\frac{11}{9}\sqrt{19}$（0.1053209310） | $\frac{1565}{27}-\frac{359}{27}\sqrt{19}$（0.0057510840） | 180 | — | — |
| `mech-irr:d=19:c=3:n=200` | validation | $-\frac{4}{3}+\frac{1}{3}\sqrt{19}$ | 200 | 201 | 1 | $-\frac{47}{9}+\frac{11}{9}\sqrt{19}$（0.1053209310） | $-\frac{1251}{2}+\frac{287}{2}\sqrt{19}$（0.0019983981） | 402 | — | — |

- 無理数の傾きでは、語は $n+1$ 個、次が決まらない語は1個で、$R_H(n)$ は正である。有理数 $p/q$ では、$n\ge q-1$ で次が決まり、$R_H(n)=0$ になる。$n=q-2$ の条件（`mech-rat:p=5:q=9:n=7` など四件）では、次が決まらない語が1個残る。
- コインの成分は、傾きの既約分子が奇数なら一つ（一周期 $2q$ 枚のうち表が $q$ 枚）、偶数なら二つ（一周期 $q$ 枚のうち表が $\frac{q-1}2$ 枚と $\frac{q+1}2$ 枚）である（K7 の2）。
- `mech-cyc:k` の11件では、長さ $4k$ のコインの列が、$0^{2k}1^{2k}$ の $4k$ 個の回転にちょうど一致し、どれも確率 $\frac1{4k}$ である（`cyclic_family_recovered`。K7 の5）。
- 傾きを知っている観測者にとっては、基準との比較は、偏差帯形の定理と公平切断形の定理が扱った問題である。今回の出力は、何も使わない基準と、列の全体だけである。

### 5.5 傾きが一様な場合（`uniform_slope`）

| 条件 | 区分 | $(a,b)$ | $n$ | 語の数 | 次が決まらない語 | 次が決まらない確率 |
| --- | --- | --- | ---: | ---: | ---: | --- |
| `unif:a=0:b=1:n=1` | 探索 | $(0,\ 1)$ | 1 | 2 | 2 | $1$（1.0000000000） |
| `unif:a=0:b=1:n=2` | 探索 | $(0,\ 1)$ | 2 | 4 | 4 | $1$（1.0000000000） |
| `unif:a=0:b=1:n=3` | 探索 | $(0,\ 1)$ | 3 | 8 | 6 | $\frac{5}{6}$（0.8333333333） |
| `unif:a=0:b=1:n=4` | 探索 | $(0,\ 1)$ | 4 | 14 | 10 | $\frac{5}{6}$（0.8333333333） |
| `unif:a=0:b=1:n=7` | 探索 | $(0,\ 1)$ | 7 | 54 | 22 | $\frac{17}{28}$（0.6071428571） |
| `unif:a=0:b=1:n=8` | 探索 | $(0,\ 1)$ | 8 | 76 | 28 | $\frac{493}{840}$（0.5869047619） |
| `unif:a=0:b=1:n=11` | 探索 | $(0,\ 1)$ | 11 | 178 | 46 | $\frac{12979}{27720}$（0.4682178932） |
| `unif:a=2/5:b=4/5:n=9` | 探索 | $(\frac{2}{5},\ \frac{4}{5})$ | 9 | 50 | 13 | $\frac{1147}{2520}$（0.4551587302） |
| `unif:a=1/5:b=1/4:n=9` | 探索 | $(\frac{1}{5},\ \frac{1}{4})$ | 9 | 11 | 2 | $\frac{9}{40}$（0.2250000000） |
| `unif:a=0:b=1/2:n=9` | 探索 | $(0,\ \frac{1}{2})$ | 9 | 53 | 16 | $\frac{617}{1260}$（0.4896825397） |
| `unif:a=1/2:b=1:n=9` | 探索 | $(\frac{1}{2},\ 1)$ | 9 | 53 | 16 | $\frac{617}{1260}$（0.4896825397） |
| `unif:a=2/5:b=3/5:n=8` | 探索 | $(\frac{2}{5},\ \frac{3}{5})$ | 8 | 20 | 6 | $\frac{37}{70}$（0.5285714286） |
| `unif:a=0:b=1:n=15` | validation | $(0,\ 1)$ | 15 | 418 | 80 | $\frac{12647}{32760}$（0.3860500611） |
| `unif:a=0:b=1:n=29` | validation | $(0,\ 1)$ | 29 | 2740 | 278 | （長い）0.2480814062 |
| `unif:a=0:b=1:n=33` | validation | $(0,\ 1)$ | 33 | 3994 | 360 | （長い）0.2266045101 |
| `unif:a=2/7:b=6/7:n=5` | validation | $(\frac{2}{7},\ \frac{6}{7})$ | 5 | 21 | 9 | $\frac{2063}{3360}$（0.6139880952） |
| `unif:a=2/7:b=6/7:n=10` | validation | $(\frac{2}{7},\ \frac{6}{7})$ | 10 | 92 | 25 | $\frac{1489}{3360}$（0.4431547619） |
| `unif:a=2/7:b=6/7:n=19` | validation | $(\frac{2}{7},\ \frac{6}{7})$ | 19 | 489 | 75 | $\frac{184451291}{620780160}$（0.2971281991） |
| `unif:a=3/7:b=4/7:n=7` | validation | $(\frac{3}{7},\ \frac{4}{7})$ | 7 | 14 | 2 | $\frac{4}{7}$（0.5714285714） |
| `unif:a=3/7:b=4/7:n=11` | validation | $(\frac{3}{7},\ \frac{4}{7})$ | 11 | 30 | 6 | $\frac{37}{77}$（0.4805194805） |
| `unif:a=3/7:b=4/7:n=27` | validation | $(\frac{3}{7},\ \frac{4}{7})$ | 27 | 318 | 34 | $\frac{1570087}{5405400}$（0.2904663855） |
| `unif:a=0:b=6/11:n=6` | validation | $(0,\ \frac{6}{11})$ | 6 | 24 | 10 | $\frac{5471}{7920}$（0.6907828283） |
| `unif:a=0:b=6/11:n=11` | validation | $(0,\ \frac{6}{11})$ | 11 | 100 | 24 | $\frac{157889}{332640}$（0.4746542809） |
| `unif:a=0:b=6/11:n=21` | validation | $(0,\ \frac{6}{11})$ | 21 | 588 | 81 | $\frac{111322597}{349188840}$（0.3188034217） |
| `unif:a=3/17:b=11/17:n=6` | validation | $(\frac{3}{17},\ \frac{11}{17})$ | 6 | 25 | 10 | $\frac{9803}{16320}$（0.6006740196） |
| `unif:a=3/17:b=11/17:n=14` | validation | $(\frac{3}{17},\ \frac{11}{17})$ | 14 | 187 | 36 | $\frac{132949}{371280}$（0.3580828485） |
| `unif:a=3/17:b=11/17:n=22` | validation | $(\frac{3}{17},\ \frac{11}{17})$ | 22 | 621 | 82 | $\frac{8014291}{29560960}$（0.2711106473） |
| `unif:a=0:b=5/17:n=8` | validation | $(0,\ \frac{5}{17})$ | 8 | 26 | 9 | $\frac{7241}{11900}$（0.6084873950） |
| `unif:a=0:b=5/17:n=18` | validation | $(0,\ \frac{5}{17})$ | 18 | 212 | 35 | $\frac{48347}{130900}$（0.3693430099） |
| `unif:a=10/17:b=1:n=8` | validation | $(\frac{10}{17},\ 1)$ | 8 | 37 | 12 | $\frac{114109}{199920}$（0.5707733093） |
| `unif:a=10/17:b=1:n=18` | validation | $(\frac{10}{17},\ 1)$ | 18 | 295 | 49 | $\frac{20209459}{57177120}$（0.3534536017） |

- 語の数は、31件の全部で、式 $W_{a,b}(n)$ の値に一致した（`word_count_matches`）。全域では $g(n)$ である。次が決まらない語の数も、式の値に一致した（`undetermined_count_matches`）。
- 次が決まらない確率は、表の範囲では、同じ区間の中で、$n$ が増えても増えない。式と極限は、命題にしない。

厳密な値:

| 条件 | $R(\mathrm{none})$ | $R(\mathrm{last})$ | $R(\mathrm{markov}_2)$ | $R(\mathrm{count})$ | $R_H(n)$ | 差が0の基準 |
| --- | --- | --- | --- | --- | --- | --- |
| `unif:a=0:b=1:n=1` | $\frac{1}{4}$ | $\frac{1}{4}$ | — | $\frac{1}{4}$ | $\frac{1}{4}$ | `none`、`last`、`count`、`count_last`、`run` |
| `unif:a=0:b=1:n=2` | $\frac{1}{4}$ | $\frac{1}{4}$ | $\frac{2}{9}$ | $\frac{17}{72}$ | $\frac{2}{9}$ | `count_last`、`run`、`markov_2` |
| `unif:a=0:b=1:n=3` | $\frac{1}{4}$ | $\frac{1}{4}$ | $\frac{2}{9}$ | $\frac{7}{32}$ | $\frac{3}{16}$ | `count_last` |
| `unif:a=0:b=1:n=4` | $\frac{1}{4}$ | $\frac{1}{4}$ | $\frac{2}{9}$ | $\frac{83}{400}$ | $\frac{31}{200}$ | `markov_4` |
| `unif:a=0:b=1:n=7` | $\frac{1}{4}$ | $\frac{1}{4}$ | $\frac{2}{9}$ | $\frac{171}{896}$ | $\frac{24223}{235200}$ | `markov_7` |
| `unif:a=0:b=1:n=8` | $\frac{1}{4}$ | $\frac{1}{4}$ | $\frac{2}{9}$ | $\frac{487}{2592}$ | $\frac{288133}{3048192}$ | 無し |
| `unif:a=0:b=1:n=11` | $\frac{1}{4}$ | $\frac{1}{4}$ | $\frac{2}{9}$ | $\frac{577}{3168}$ | $\frac{10054769}{139708800}$ | 無し |
| `unif:a=2/5:b=4/5:n=9` | $\frac{6}{25}$ | $\frac{21}{128}$ | $\frac{131}{810}$ | $\frac{15541}{66912}$ | $\frac{3453173}{43545600}$ | 無し |
| `unif:a=1/5:b=1/4:n=9` | $\frac{279}{1600}$ | $\frac{99}{620}$ | $\frac{117}{880}$ | $\frac{1651}{11484}$ | $\frac{1}{18}$ | `run`、`markov_4`、`markov_7` |
| `unif:a=0:b=1/2:n=9` | $\frac{3}{16}$ | $\frac{1}{6}$ | $\frac{1}{6}$ | $\frac{739}{4200}$ | $\frac{32104571}{381024000}$ | 無し |
| `unif:a=1/2:b=1:n=9` | $\frac{3}{16}$ | $\frac{1}{6}$ | $\frac{1}{6}$ | $\frac{739}{4200}$ | $\frac{32104571}{381024000}$ | 無し |
| `unif:a=2/5:b=3/5:n=8` | $\frac{1}{4}$ | $\frac{9}{100}$ | $\frac{4}{45}$ | $\frac{71}{324}$ | $\frac{97}{1323}$ | 無し |
| `unif:a=0:b=1:n=15` | $\frac{1}{4}$ | $\frac{1}{4}$ | $\frac{2}{9}$ | $\frac{1367}{7680}$ | （長い）0.0547543802 | 無し |
| `unif:a=0:b=1:n=29` | $\frac{1}{4}$ | $\frac{1}{4}$ | $\frac{2}{9}$ | $\frac{2251}{13050}$ | （長い）0.0295944214 | 無し |
| `unif:a=0:b=1:n=33` | $\frac{1}{4}$ | $\frac{1}{4}$ | $\frac{2}{9}$ | $\frac{6553}{38148}$ | （長い）0.0259498973 | 無し |
| `unif:a=2/7:b=6/7:n=5` | $\frac{12}{49}$ | $\frac{1443}{7168}$ | $\frac{10507}{52650}$ | $\frac{6808273}{29106560}$ | （長い）0.1299791672 | 無し |
| `unif:a=2/7:b=6/7:n=10` | $\frac{12}{49}$ | $\frac{1443}{7168}$ | $\frac{10507}{52650}$ | $\frac{172699931}{747799360}$ | （長い）0.0739593018 | 無し |
| `unif:a=2/7:b=6/7:n=19` | $\frac{12}{49}$ | $\frac{1443}{7168}$ | $\frac{10507}{52650}$ | （長い）0.2237157369 | （長い）0.0429217556 | 無し |
| `unif:a=3/7:b=4/7:n=7` | $\frac{1}{4}$ | $\frac{13}{196}$ | $\frac{6}{91}$ | $\frac{10}{49}$ | $\frac{1}{16}$ | `markov_7` |
| `unif:a=3/7:b=4/7:n=11` | $\frac{1}{4}$ | $\frac{13}{196}$ | $\frac{6}{91}$ | $\frac{116}{511}$ | $\frac{11177}{196020}$ | 無し |
| `unif:a=3/7:b=4/7:n=27` | $\frac{1}{4}$ | $\frac{13}{196}$ | $\frac{6}{91}$ | $\frac{3271}{13776}$ | （長い）0.0314681317 | 無し |
| `unif:a=0:b=6/11:n=6` | $\frac{24}{121}$ | $\frac{26341}{152064}$ | $\frac{134}{781}$ | $\frac{146371}{767536}$ | $\frac{16705583}{149895900}$ | 無し |
| `unif:a=0:b=6/11:n=11` | $\frac{24}{121}$ | $\frac{26341}{152064}$ | $\frac{134}{781}$ | $\frac{76729}{418176}$ | $\frac{10583969}{152409600}$ | 無し |
| `unif:a=0:b=6/11:n=21` | $\frac{24}{121}$ | $\frac{26341}{152064}$ | $\frac{134}{781}$ | $\frac{135889}{761376}$ | （長い）0.0397160757 | 無し |
| `unif:a=3/17:b=11/17:n=6` | $\frac{70}{289}$ | $\frac{218303}{1218560}$ | $\frac{5254135}{29472696}$ | （長い）0.2371104327 | （長い）0.1078443670 | 無し |
| `unif:a=3/17:b=11/17:n=14` | $\frac{70}{289}$ | $\frac{218303}{1218560}$ | $\frac{5254135}{29472696}$ | $\frac{142681997}{616553280}$ | （長い）0.0573505104 | 無し |
| `unif:a=3/17:b=11/17:n=22` | $\frac{70}{289}$ | $\frac{218303}{1218560}$ | $\frac{5254135}{29472696}$ | （長い）0.2296627219 | （長い）0.0378317390 | 無し |
| `unif:a=0:b=5/17:n=8` | $\frac{145}{1156}$ | $\frac{60}{493}$ | $\frac{95}{816}$ | $\frac{2504905}{20137248}$ | （長い）0.0897035137 | 無し |
| `unif:a=0:b=5/17:n=18` | $\frac{145}{1156}$ | $\frac{60}{493}$ | $\frac{95}{816}$ | $\frac{58337317}{479422440}$ | （長い）0.0454034678 | 無し |
| `unif:a=10/17:b=1:n=8` | $\frac{189}{1156}$ | $\frac{70}{459}$ | $\frac{102311}{699720}$ | $\frac{1184819}{7437024}$ | $\frac{723076835}{7980166656}$ | 無し |
| `unif:a=10/17:b=1:n=18` | $\frac{189}{1156}$ | $\frac{70}{459}$ | $\frac{102311}{699720}$ | $\frac{113955371}{739238472}$ | （長い）0.0453827908 | 無し |

- $R(\mathrm{none})$ は、全ての条件で $\bar\gamma(1-\bar\gamma)$ に一致した（`none_risk_closed_form`）。$R(\mathrm{last})$ は $R_H(1)$ に、$R(\mathrm{markov}_k)$ は $R_H(k)$ に一致した（`markov_risk_matches_shorter_history`）。
- 全域では、$R(\mathrm{none})=R(\mathrm{last})=\frac14$、$R(\mathrm{markov}_2)=\frac29$ である（K11 の4）。$n=1$ では、全ての基準が $\frac14$ で、差は0である。$n=2$ では、個数と直前の一個、連の長さ、直近2個が、列の全体と同点である。$n=3$ では、個数と直前の一個が同点である。
- $n$ が $k$ に等しい条件では、直近 $k$ 個の基準は列の全体そのものなので、同点である（`unif:a=0:b=1:n=4` の `markov_4`、`unif:a=0:b=1:n=7` と `unif:a=3/7:b=4/7:n=7` の `markov_7`）。
- `unif:a=1/5:b=1/4:n=9` では、連の長さの基準と、直近4個、直近7個の基準が、列の全体と同点である（どれも $\frac1{18}$）。この条件では、列の全体は、連の長さという通常の基準に勝てない。
- 平均の傾きが $\frac12$ で全域でない区間（$(\frac25,\frac35)$、$(\frac37,\frac47)$）では、何も使わない基準は $\frac14$ だが、直前の一個の基準は $\frac14$ よりずっと小さい。直前の一個が何も運ばないのは、全域だけである。
- $(0,\frac12)$ と $(\frac12,1)$ は、0と1の入れ替えで写り合うので、同じ値になる。

Brier risk（表示用の小数）:

| 条件 | `none` | `last` | `count` | `count_last` | `run` | `markov_2` | `markov_4` | `markov_7` | 列の全体 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `unif:a=0:b=1:n=1` | 0.2500000000 | 0.2500000000 | 0.2500000000 | 0.2500000000 | 0.2500000000 | — | — | — | 0.2500000000 |
| `unif:a=0:b=1:n=2` | 0.2500000000 | 0.2500000000 | 0.2361111111 | 0.2222222222 | 0.2222222222 | 0.2222222222 | — | — | 0.2222222222 |
| `unif:a=0:b=1:n=3` | 0.2500000000 | 0.2500000000 | 0.2187500000 | 0.1875000000 | 0.2152777778 | 0.2222222222 | — | — | 0.1875000000 |
| `unif:a=0:b=1:n=4` | 0.2500000000 | 0.2500000000 | 0.2075000000 | 0.1648888889 | 0.2127777778 | 0.2222222222 | 0.1550000000 | — | 0.1550000000 |
| `unif:a=0:b=1:n=7` | 0.2500000000 | 0.2500000000 | 0.1908482143 | 0.1415719697 | 0.2107808957 | 0.2222222222 | 0.1550000000 | 0.1029889456 | 0.1029889456 |
| `unif:a=0:b=1:n=8` | 0.2500000000 | 0.2500000000 | 0.1878858025 | 0.1372684732 | 0.2105879945 | 0.2222222222 | 0.1550000000 | 0.1029889456 | 0.0945258698 |
| `unif:a=0:b=1:n=11` | 0.2500000000 | 0.2500000000 | 0.1821338384 | 0.1304185079 | 0.2103245009 | 0.2222222222 | 0.1550000000 | 0.1029889456 | 0.0719694751 |
| `unif:a=2/5:b=4/5:n=9` | 0.2400000000 | 0.1640625000 | 0.2322602822 | 0.1345442126 | 0.1600661643 | 0.1617283951 | 0.1303009300 | 0.0909880051 | 0.0793001589 |
| `unif:a=1/5:b=1/4:n=9` | 0.1743750000 | 0.1596774194 | 0.1437652386 | 0.1359315589 | 0.0555555556 | 0.1329545455 | 0.0555555556 | 0.0555555556 | 0.0555555556 |
| `unif:a=0:b=1/2:n=9` | 0.1875000000 | 0.1666666667 | 0.1759523810 | 0.1332147852 | 0.1549089821 | 0.1666666667 | 0.1483333333 | 0.1012882653 | 0.0842586582 |
| `unif:a=1/2:b=1:n=9` | 0.1875000000 | 0.1666666667 | 0.1759523810 | 0.1332147852 | 0.1549089821 | 0.1666666667 | 0.1483333333 | 0.1012882653 | 0.0842586582 |
| `unif:a=2/5:b=3/5:n=8` | 0.2500000000 | 0.0900000000 | 0.2191358025 | 0.0875803503 | 0.0888888889 | 0.0888888889 | 0.0857142857 | 0.0799319728 | 0.0733182162 |
| `unif:a=0:b=1:n=15` | 0.2500000000 | 0.2500000000 | 0.1779947917 | 0.1255658544 | 0.2102131831 | 0.2222222222 | 0.1550000000 | 0.1029889456 | 0.0547543802 |
| `unif:a=0:b=1:n=29` | 0.2500000000 | 0.2500000000 | 0.1724904215 | 0.1195417991 | 0.2101442092 | 0.2222222222 | 0.1550000000 | 0.1029889456 | 0.0295944214 |
| `unif:a=0:b=1:n=33` | 0.2500000000 | 0.2500000000 | 0.1717783370 | 0.1187982243 | 0.2101403457 | 0.2222222222 | 0.1550000000 | 0.1029889456 | 0.0259498973 |
| `unif:a=2/7:b=6/7:n=5` | 0.2448979592 | 0.2013113839 | 0.2339085416 | 0.1618729505 | 0.1987379278 | 0.1995631529 | 0.1466892598 | — | 0.1299791672 |
| `unif:a=2/7:b=6/7:n=10` | 0.2448979592 | 0.2013113839 | 0.2309442081 | 0.1454971442 | 0.1985747594 | 0.1995631529 | 0.1466892598 | 0.0971923815 | 0.0739593018 |
| `unif:a=2/7:b=6/7:n=19` | 0.2448979592 | 0.2013113839 | 0.2237157369 | 0.1365660772 | 0.1985747594 | 0.1995631529 | 0.1466892598 | 0.0971923815 | 0.0429217556 |
| `unif:a=3/7:b=4/7:n=7` | 0.2500000000 | 0.0663265306 | 0.2040816327 | 0.0649350649 | 0.0659340659 | 0.0659340659 | 0.0649350649 | 0.0625000000 | 0.0625000000 |
| `unif:a=3/7:b=4/7:n=11` | 0.2500000000 | 0.0663265306 | 0.2270058708 | 0.0634920635 | 0.0659340659 | 0.0659340659 | 0.0649350649 | 0.0625000000 | 0.0570196919 |
| `unif:a=3/7:b=4/7:n=27` | 0.2500000000 | 0.0663265306 | 0.2374419280 | 0.0604503997 | 0.0659340659 | 0.0659340659 | 0.0649350649 | 0.0625000000 | 0.0314681317 |
| `unif:a=0:b=6/11:n=6` | 0.1983471074 | 0.1732231166 | 0.1907024557 | 0.1368208636 | 0.1613793257 | 0.1715749040 | 0.1435462774 | — | 0.1114478982 |
| `unif:a=0:b=6/11:n=11` | 0.1983471074 | 0.1732231166 | 0.1834849441 | 0.1231153613 | 0.1606686595 | 0.1715749040 | 0.1435462774 | 0.0978461908 | 0.0694442410 |
| `unif:a=0:b=6/11:n=21` | 0.1983471074 | 0.1732231166 | 0.1784781764 | 0.1152493004 | 0.1605207619 | 0.1715749040 | 0.1435462774 | 0.0978461908 | 0.0397160757 |
| `unif:a=3/17:b=11/17:n=6` | 0.2422145329 | 0.1791483390 | 0.2371104327 | 0.1509264047 | 0.1769005073 | 0.1782712718 | 0.1407457693 | — | 0.1078443670 |
| `unif:a=3/17:b=11/17:n=14` | 0.2422145329 | 0.1791483390 | 0.2314187624 | 0.1339639464 | 0.1769005073 | 0.1782712718 | 0.1407457693 | 0.0959746351 | 0.0573505104 |
| `unif:a=3/17:b=11/17:n=22` | 0.2422145329 | 0.1791483390 | 0.2296627219 | 0.1304337578 | 0.1769005073 | 0.1782712718 | 0.1407457693 | 0.0959746351 | 0.0378317390 |
| `unif:a=0:b=5/17:n=8` | 0.1254325260 | 0.1217038540 | 0.1243916249 | 0.1204206804 | 0.1073324750 | 0.1164215686 | 0.1110551067 | 0.1001404993 | 0.0897035137 |
| `unif:a=0:b=5/17:n=18` | 0.1254325260 | 0.1217038540 | 0.1216824915 | 0.1154843504 | 0.1066396280 | 0.1164215686 | 0.1110551067 | 0.1001404993 | 0.0454034678 |
| `unif:a=10/17:b=1:n=8` | 0.1634948097 | 0.1525054466 | 0.1593135910 | 0.1411129872 | 0.1355492380 | 0.1462170583 | 0.1380802703 | 0.0992796339 | 0.0906092399 |
| `unif:a=10/17:b=1:n=18` | 0.1634948097 | 0.1525054466 | 0.1541523816 | 0.1316818181 | 0.1350543472 | 0.1462170583 | 0.1380802703 | 0.0992796339 | 0.0453827908 |

- 個数の基準（首飾りの1の数）は、全域では、$n$ を増やしても0へ向かわない（$n=33$ で約0.172）。極限は、証明していない。
- 連の長さの基準は、全域では、約0.210 からほとんど動かない。

### 5.6 全域の $R_H(k)$

`unif:a=0:b=1:n=33` の `risk_by_length` の値（表示用の小数）である。厳密な値は、$k=0..8$ で $\frac14$、$\frac14$、$\frac29$、$\frac3{16}$、$\frac{31}{200}$、$\frac{973}{7200}$、$\frac{1301}{11025}$、$\frac{24223}{235200}$、$\frac{288133}{3048192}$ である。

| $k$ | $R_H(k)$ | $k$ | $R_H(k)$ | $k$ | $R_H(k)$ |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 0.2500000000 | 12 | 0.0667402647 | 24 | 0.0356856194 |
| 1 | 0.2500000000 | 13 | 0.0609144135 | 25 | 0.0337827127 |
| 2 | 0.2222222222 | 14 | 0.0584290342 | 26 | 0.0328118867 |
| 3 | 0.1875000000 | 15 | 0.0547543802 | 27 | 0.0316953361 |
| 4 | 0.1550000000 | 16 | 0.0515665380 | 28 | 0.0305942563 |
| 5 | 0.1351388889 | 17 | 0.0484693924 | 29 | 0.0295944214 |
| 6 | 0.1180045351 | 18 | 0.0459479618 | 30 | 0.0286439560 |
| 7 | 0.1029889456 | 19 | 0.0437747620 | 31 | 0.0276703262 |
| 8 | 0.0945258698 | 20 | 0.0423919014 | 32 | 0.0270787841 |
| 9 | 0.0850302632 | 21 | 0.0398885224 | 33 | 0.0259498973 |
| 10 | 0.0773809529 | 22 | 0.0381246320 |  |  |
| 11 | 0.0719694751 | 23 | 0.0368693382 |  |  |

- $R_H(k)$ は増えない（`full_history_risk_nonincreasing`）。$k=0$ と $k=1$ は同じ値である（狭義には減らない）。
- 証明した上界 $\frac{3\log_2(k+1)}{4(k+1)}$ は、$k=33$ で約0.112 で（この小数は、ここでだけ使う概算である）、表の値の約0.026 よりかなり大きい。減る速さは、証明していない。
- K11 の2の対応により、この列は、未知回転形の定理の全域の族の $R_H(k+1)$（コイン $k+1$ 枚）に当たる。突き合わせは、Commander の参考の照合で行う。

## 6. 負の対照

独立な公平コインでは、$y_n$ は $y_0..y_{n-1}$ と独立である。観測した列のどの関数 $G$ についても $P(y_n=1\mid G)=\frac12$、$R(G)=\frac14$ で、どの区分を使っても改善は0である（K13）。

解析に加えて、全列挙で確かめる。長さ $n$ の全ての語 $2^n$ 個と、次の一個2通り、合わせて $2^{n+1}$ 個の同じ重みの原子を数え、区分ごとに、次が1の原子がちょうど半分であることを、整数で確かめる。

- 区分は、直前の一個、1の数、1の数と直前の一個、連の長さ、直近 $k$ 個、列の全体と、`premise` である。`premise` は、語が中央公平でなければ `s=unfair`、中央公平だが balanced でなければ `s=fair`、balanced なら、balanced な延長になる玉（0だけ、1だけ、両方）で分ける。仮定のもとでは次の玉が決まる語の区分（`next=0`、`next=1`）でも、独立なコインでは、次が1の原子はちょうど半分である。
- 条件に合わない語を捨てない。原子の数が $2^{n+1}$ であることを、出力に残す。
- 区分の鍵を作る関数は、語だけを引数にとる。$y_n$ を渡す引数を持たない。test では、原子に $y_n$ を混ぜた版を作ると、区分の確率が $\frac12$ からずれることも確かめる。
- 同じ全列挙で、語の定義についての命題も確かめる。中央公平の真偽と、偶数の区間だけの形の真偽が、全ての語で同じこと（K1）。balanced な語が全部中央公平であること（K2 の5）。balanced な語の数が $g(n)$、次が決まらない balanced な語の数が $r(n)$ であること、どの balanced な語も延ばせること（K9）。$n$ が偶数なら、1の数が偶数のどの語にも、半分の窓をずらした公平な分け方が在ること（K1 の3。分け方が在ることは、どの語も除かない）。

登録した4件の結果（実装A）。

| 条件 | 区分 | 原子の数 | 中央公平な語 | 偶数の区間だけの形の語 | balanced な語 | 延長を二つ持つ balanced な語 | 先頭 $n$ 個が中央公平である確率 | 区分の数 | 全ての基準のBrier risk |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- | --- | --- |
| `iid-np:n=6` | 探索 | 128 | 38 | 38 | 36 | 18 | $\frac{19}{32}$（0.5937500000） | `last` 2、`count` 7、`count_last` 12、`run` 12、`markov_2` 4、`markov_4` 16、`premise` 5、`full_history` 64 | $\frac{1}{4}$ |
| `iid-np:n=12` | 探索 | 8192 | 238 | 238 | 224 | 58 | $\frac{119}{2048}$（0.0581054688） | `last` 2、`count` 13、`count_last` 24、`run` 24、`markov_2` 4、`markov_4` 16、`markov_7` 128、`premise` 5、`full_history` 4096 | $\frac{1}{4}$ |
| `iid-np:n=16` | 探索 | 131072 | 536 | 536 | 498 | 96 | $\frac{67}{8192}$（0.0081787109） | `last` 2、`count` 17、`count_last` 32、`run` 32、`markov_2` 4、`markov_4` 16、`markov_7` 128、`premise` 5、`full_history` 65536 | $\frac{1}{4}$ |
| `iid-np:n=17` | validation | 262144 | 638 | 638 | 594 | 102 | $\frac{319}{65536}$（0.0048675537） | `last` 2、`count` 18、`count_last` 34、`run` 34、`markov_2` 4、`markov_4` 16、`markov_7` 128、`premise` 5、`full_history` 131072 | $\frac{1}{4}$ |

4件とも、適用する check は全て `true` である（`necklace_bisection_exists` は $n$ が偶数の3件に適用する。`short_words_fair_equals_balanced` は $n\le5$ にだけ適用するので、4件とも適用しない）。先頭 $n$ 個が中央公平である確率は、$n=17$ で約0.005 まで下がる（K13 の2）。

## 7. 反証の探索が示した境界と、停止理由との整合

[反証の探索](../tasks/nuts-refutation-search-20261125/refutation-search.md)の4節が示した境界と、この定理の扱いは、次のとおりである。

| 境界 | この定理での扱い |
| --- | --- |
| B1 交換可能な族では、個数で尽きる | 今回の族は、自明な場合を除いて交換可能でない（傾きが全域で一様なら、長さ3の `010` の確率は $\frac16$、`001` は $\frac1{12}$）。個数の基準は、値を並べて報告する（5節） |
| B2 既知の一次のMarkov連鎖では、現在の面で尽きる | 今回の族はMarkov連鎖でない。直近 $k$ 個の基準のriskは $R_H(k)$ である（K11 の2） |
| B3 独立なコインでは、何も足さない | K13。全ての区分で $\frac12$ になることを全列挙で確かめる（6節） |
| B4 どの特徴も、列の全体を使う予測を超えない | P0。今回の予測は、列の全体を使う予測そのものである |
| B5 公平な分割が一つあることは、未来の候補を除かない | K12 の3として、同じ枠に置く。今回の仮定は、存在より強い（切断数1、位置は真ん中、全ての区間） |
| B6 過去の結果を見る選び方の全部で頻度が変わらない定常な族は、独立なコインの混合に限る | 新しい選択収束の命題を足さない。今回の族には、頻度を変える選び方がある。一般のKollektivは主張しない |

8月31日の最終停止判定は維持する。止めた枝の計画（4次元の実験、未開封のデータ）は再開しない。停止理由（11月24日の報告の表の六つ）は、この定理の制約として使う。

| 停止理由 | この定理での扱い |
| --- | --- |
| 1・2 既存の理論にある | 命題ごとに土台の定理を挙げ、系であると書いた（2節、3節）。balanced と回転の同値は Morse–Hedlund の定理、語の数は balanced な語の数え上げである。新規性を主張しない |
| 3 入れた条件の結果である | そのとおりである。中央公平は、生成の法則に入れた条件で、今回示すのは、その条件が回転の過程と同じものであることである |
| 4 通常の特徴に勝てなかった | 今回は特徴を置かないので、当たる比較が無い。基準の値は並べて報告し、連の長さの基準と同点になる条件（$(\frac15,\frac14)$、$n=9$）を省かない |
| 5 公平な分割の存在は候補を除かない | B5 のとおり、K12 の3に置く |
| 6 完全な予測状態を超えない | B4 のとおり。今回の予測は、列の全体を使う予測そのものである |

9月5日の再監査は、切り方に制約を付ければ候補を除けるが、実際の列がその制約を満たす理由を別に示す必要がある、と書いた。今回は、制約（真ん中の一本）を満たす定常な過程が回転の過程に限ること（K6）と、回転の過程がその制約を満たすこと（K5）を示す。制約そのものを、もっと手前の原理から導くわけではない。

## 8. 機械検証

### 8.1 条件の区別

| 区分 | 条件 | 件数 |
| --- | --- | ---: |
| 探索 | 試算のメモと、設計の導き直しで使った条件のうち、登録したもの（負の対照3、語15、回転23、一様12） | 53 |
| validation | Design Contract の8.2節で、計算する前に固定した条件（負の対照1、語6、回転42、一様19） | 68 |
| 未調整holdout | 封印の後に、封印から決まる種で選ぶ条件 | 25 |

- 登録した121件（探索とvalidation）は [`registered-request.json`](../tasks/necklace-premise-nuts-theorem-20261125/checks/registered-request.json) に在る。artifact は、この入力に対する実装Aの出力である。
- 実装Aでは、最初に、探索の53件が、二つの提案の照合点（下の8.3節）と一致することを確かめた。その後に、登録した121件の全体を通す形で、validation の68件を初めて計算した。121件の全てで、`false` の check は無かった（`true` が 1479、`"not_applicable"` が 222、`false` が 0）。条件の入れ替えも、check の変更もしていない。その後に test を書き、使っていない補助の整理などをしたうえで、同じ121件を通し直して、`results_sha256` が変わらないことを確かめた。
- **設計と提案の段階で計算された条件.** どれもProjectの外の試作による計算で、証拠には数えない。範囲は、Design Contract の8.1節と14節、提案Aの7節、提案Bの9節に列挙してある。要点は次のとおりである。
  - 試算のメモ: 中央公平な語と balanced な語の数（$n\le48$）。先頭の集合（$n\le20$、$M\le48$）。偶数の区間だけの形（$n\le22$）。全域の一様な場合のrisk（$n\le11$）。$C=2$（$M\le22$）、$C=3$（$M\le18$）。
  - 設計: 全ての二値の語で $n\le16$。$C=1$ で $M\le64$、$n\le40$。回転は、探索の傾きと、$\frac5{12}$、$\frac{\sqrt3-1}2$、$\frac7{10}$、$\frac34$、$\frac56$、$\frac35$ で $n\le27$。一様は、探索の区間。全域は $n\le11$。
  - 提案A: 探索の53件、照合点の六件、封印の前の照合に挙げた20件、登録にも候補にも無い小さい条件。
  - 提案B: 探索の53件、封印の前の照合に挙げた36件、登録にも候補にも無い条件（全域の $n=16,20,24$ など）。
- **開示**（採用案の3節による）。
  - 提案Aは、$\sigma(n)$ を確かめる計算で、validation の `cf:C=1:n=42:M=56`（`prefix_counts` と `stabilization` の全部）と `cf:C=1:n=41:M=78`（長さ55までの部分）を計算した。値は、どれも $\sigma(n)$ のとおりだった。validation の条件は入れ替えていない（定義は、計算の前に設計が固定していた）。候補の $n=43..48$ も一部を計算したので、候補を $n\ge49$ へずらした。
  - 提案Bは、時間を測るために、登録の外・候補の外の条件（全域の $n=16,20,24,36$、`cf` の上限の条件）を計算した。その出力は、validation と候補の出力と同じ値（`risk_by_length`、`fair_counts`）を一部含む。提案Bは、全域の $n\ge12$ の `risk_by_length` の値と、$C=1$ の長さ41以上の語の数は見ていない、と書いている。全域の候補は、$n\ge37$ に絞った。
  - 設計と二つの提案は、語の数（`fair_counts`。$n$ に依らない）を、$C=1$ で長さ104まで、$C=2$ で24まで、$C=3$ で20まで数えている。候補で初めて計算するのは、先頭の集合についての値である。
  - validation の「同じ回転数」「同じ区間」の42件は、主な値（列の全体、何も使わない基準、語の数）が、既存の定理の結果のファイルにすでに在る（玉 $n$ 個がコイン $n+1$ 枚に当たる。K11 の2、K8）。
  - 二つの提案の試作は、Projectの外の作業用フォルダに在り、成果物ではない。実装Aを書いた者は、試作のコードを読んでいない。
- **実装Aの作成とtestで計算した条件.**
  - 登録した121件（上のとおり。全体を通す形でだけ計算した）。登録した探索の53件は、照合点として、開発の最初と test の中でも計算した。
  - 採用案の照合点の六件と、提案Bが挙げた無理数の小さい条件（傾き $\frac{3-\sqrt5}2$、$n=2$）。
  - 封印の前の照合の条件（`checks/conformance-request.json` の53件）は、Commander の指示で、実装Aに通して、終了コードと check を確かめた（全ての check が `true` か `"not_applicable"`）。値は、この文書には書かない。test では、この53件を計算していない。
  - test の中の小さい条件。語: $C=1$ で $(n,M)=(n,\sigma(n)+3)$（$n\le16$）、$(10,12)$、$(10,13)$、$(10,15)$、$(10,16)$、$(7,7)$、$(4,4)$、$(7,10)$、$(5,9)$。$C=2$ で $(5,9)$、$(6,9)$、$(7,9)$、$C=3$ で $(5,9)$、$(6,8)$。語の一覧そのものは、$C=1$ で長さ24まで、$C=2$ で22まで、$C=3$ で18まで（$C=2,3$ は、探索の条件と同じ長さ。K2 の3′を、$C=2$ は $n\le17$、$C=3$ は $n\le14$ で、$M=n+\lfloor n/3\rfloor$ として確かめる）。負の対照: $n=2,3,9$。回転: 傾き $\frac13$、$\frac25$、$\frac37$、$\frac47$、$\frac58$、$\frac79$ で $n\in\{1,q-2,q-1,q,q+3\}$、傾き $\frac37$ で $n=5$、$\frac49$ で $n=12$、$\frac16$ で $n=10,11$、$\frac15$ で $n=9$、$3-\sqrt5$ で $n=5,9$、$\sqrt2-1$ で $n=34,35$。一様: $(\frac14,\frac34)$ で $n=1$、$(\frac25,\frac45)$ で $n=5$、$(\frac25,\frac35)$ で $n=6$。語の法則だけを見たもの: $(0,1)$ で長さ6まで、$(\frac25,\frac45)$ で5まで、$(\frac15,\frac14)$ で6まで、$(0,\frac19)$、$(\frac7{20},\frac9{25})$、$(\frac89,1)$ で5まで、$(\frac15,\frac12)$、$(\frac38,\frac58)$ で7、$(0,\frac27)$ で6。区画の語だけ、コインの法則だけ、$R_H$ の式だけを見た小さい条件（傾き $\frac56$、$\frac38$、$\sqrt6-2$、$3363-2378\sqrt2$ など、$n\le30$）も在る。どれも、登録した validation の条件にも、封印の後の候補にも、封印の前の照合の条件にも無い。
  - 候補に近い大きさの分岐を、封印の前に通すための、作業用の31件（登録にも、候補にも、封印の前の照合にも無い。test には入れていない）。`mech-irr` の $(d,c,n)=(401,3,57)$、$(199,2,123)$、$(410,1,200)$、$(173,3,333)$。`mech-rat` の $(p,q)=(100,333)$、$(211,379)$ で $n\in\{\lfloor q/3\rfloor,q-2,q-1,q,q+5\}$。`unif` の $(\frac5{41},\frac{30}{41})$ で $n=18$、$(\frac{20}{41},\frac{23}{41})$ で30、$(0,\frac7{41})$ で10、$(\frac{33}{41},1)$ で11、$(\frac{11}{61},\frac{40}{61})$ で24、$(\frac{30}{61},\frac{31}{61})$ で32、$(\frac3{61},\frac9{61})$ で2。`cf` の $C=1$ で $(n,M)=(48,63)$、$(48,64)$、$(47,90)$、$(45,67)$、$C=2$ で $(16,24)$、$(4,23)$、$(15,23)$、$C=3$ で $(13,19)$、$(4,20)$、$(14,20)$。全ての check が `true` か `"not_applicable"` だった。$C=1$ の $n=45,47,48$ は、提案Aが一部を計算したために候補から外した範囲に在る。値は、この文書には書かない。
  - `select-holdout` は、でたらめな種（`0` を64個、`f` を64個）と、test の中の種一つで実行した。選ばれた条件は計算していない。候補は、ラベルを並べて数え、入力として正しいことを確かめただけである。
  - 封印の後の候補は、一件も計算していない。計算の時間は、候補の外の条件（封印の前の照合の条件）で見た。
  - この文書を書いた者は、書き方の手本として、未知回転形の定理の文書の5節の表を読んだ。K11 の2の対応で今回の値に当たる値（全域のコイン5枚の基準の値など）が、その表に在る。実装は、既存の結果のファイルを読まない。

### 8.2 計算の方法

- 同じ量を二通りに計算し、実装の中で厳密に照合する。出力するriskと表は方法E（定義からの全列挙）の値で、方法F（閉じた式と、別の計算）との一致は `checks` に入る。

| 族 | 方法E（定義から） | 方法F（閉じた式・別の計算） |
| --- | --- | --- |
| `iid_control` | 長さ $n$ の全ての語を並べ、全ての窓を定義どおりに調べる（中央のずれ、偶数の区間だけの形、窓の差、一個の延長） | $g(n)$、$r(n)$ |
| `words` | ずれ $C$ までの中央公平な語を、一個ずつ伸ばして全部並べる（長さ $M$ まで）。先頭 $n$ 個の集合を、長さごとに数える。組の語と、組の過程の法則を、定義から作る | $g(n)$、$\max(n,2n-4)$、$n+\lfloor n/3\rfloor$、$\lfloor3C/2\rfloor$、$B_C$、$\sigma(n)$、組の語の数の式 |
| `rotation` | 位相の区切り $\mathrm{frac}(-t\gamma)$（$0\le t\le n+1$）を厳密に並べ、区画ごとに長さ $n+1$ の語を作る。重みは区画の長さ。コインは、定義 $x_t=\mathbf 1\{\mathrm{frac}(\Phi+t\alpha)\ge\frac12\}$（$\alpha=\gamma/2$）から、$\Phi$ の区画ごとに作る | 語の数 $\min(n+1,q)$。$R(\mathrm{none})=\gamma(1-\gamma)$。$R_H(n)$ の式（5.4節） |
| `uniform_slope` | $(\gamma,\rho)$ の長方形 $(a,b)\times[0,1)$ から始めて、玉を一個ずつ伸ばす。玉 $t$ が1である部分は、直線 $\rho+(t+1)\gamma=S_t+1$ の上側。多角形を直線で切り、面積を頂点から求める | $W_{a,b}(n)$。語ごとに、K11 の1の台形則（多角形を使わない）。$\bar\gamma(1-\bar\gamma)$ |

- 数は、整数、既約分数、$\mathbb Q(\sqrt d)$ の元（整数の三つ組 $(p+q\sqrt d)/r$）だけで持つ。二次の無理数の符号と床関数は、整数の平方根で厳密に決める。浮動小数点は、証拠になる値にも、並べ替えにも、表示用の小数にも使わない（表示用の小数は、整数の演算で作る）。正規のJSONを書く関数は、これらのほかの数を受け取ると止まる。
- 区分の鍵を作る関数は、観測した語だけを引数にとる。次の玉、位相、傾きの実現値を渡す引数を持たない。
- 二つの実装は、計算の進め方を変えてある（採用案の2.3節）。実装Aは、定義そのものではない進め方を使う所ごとに、定義どおりの計算との一致を確かめる。
  - 語を伸ばすとき、足した玉を含む偶数長の区間だけを調べる（親の語は、全ての区間で条件を満たしている）。同じ $C$ の語の一覧は、条件をまたいで使い回す。test で、長さ13（$C=1$）、11（$C=2,3$）までの全ての語を定義どおりに調べた結果と一致することと、使い回した一覧が、並べ直した一覧と同じであることを確かめる。
  - 回転の区画の語は、最初の区画だけ中点から定義どおりに作り、区切りを越えるごとに玉を入れ替える。実行のたびに、全部の区画で、切り捨ての形（左端と中点）と切り上げの形（中点と右端）の語を定義から作って、照合する（`floor_and_ceiling_forms_agree`）。入れ替える前の値と、一周して最初の語に戻ることも、この check に入れてある。
  - $R_H(n)$ の式は、区切りを一つずつ挿入して並べる。test で、並べ直して両隣を探す計算と照合する。
  - 負の対照で、語の三つの性質（中央公平、偶数の区間だけの形、balanced）が全部破れた所で、窓を調べるのを止める。test で、止めない計算と照合する。
  - 一様な場合は、多角形（方法E）、台形則（方法F）に加えて、test で、傾きを分母 $n$ 以下の分数で帯に分ける素朴な再計算（多角形も台形則も使わない）と照合する。
- check を適用するかどうかは、ラベルではなく値で決める。適用しない check は `"not_applicable"` と出す。check の数は、`iid_control` が10、`words` が12、`rotation` が15、`uniform_slope` が14 で、いつも全部のキーを出す。

### 8.3 再計算のコマンド

```bash
python3 -m unittest -v tests/test_necklace_premise_nuts_theorem.py
python3 experiments/necklace_premise_nuts_theorem.py check-artifact \
  --request tasks/necklace-premise-nuts-theorem-20261125/checks/registered-request.json \
  --path results/necklace_premise_nuts_theorem_exact.json
node --test tests/necklace_premise_nuts_theorem_node.test.mjs
node experiments/necklace_premise_nuts_theorem.mjs run \
  --request tasks/necklace-premise-nuts-theorem-20261125/checks/registered-request.json
```

- 一つ目は実装Aのtest（89件）である。群は、照合点、数、恒等式、語の定義、余地、無限の列の有限の面、組、回転とコイン、一様、独立なコイン、check が形だけでないこと・不正な入力・決定性・select-holdout・コマンド、である。
- 照合点の群は、二つの提案が一致した値を再現する。`cf` でない四件（`iid-np:n=4`、`mech-rat:p=2:q=5:n=3`、`mech-cyc:k=1`、`unif:a=0:b=1:n=2`）は、一件ぶんのバイト。`cf` の二件（`cf:C=1:n=6:M=8`、`cf:C=2:n=4:M=6`）は、採用案が足した六つのキーを除いた形のバイト（足した形の値は、提案Bだけの値で、参考として照合する）。登録した探索の53件は、同じく六つのキーを除いた形で、一件ごとの値と、53件を並べた `results_sha256`（`454ebdd5040e19abb7d4b31994b505de8b3b2e9e87d13ccaca8e712ad41ffc59`）。`select-holdout` は、設計のままの候補に戻した形で、でたらめな二つの種の出力のSHA-256。
- 二つ目は、登録した121件を計算し直して、artifact の `results` と `results_sha256` に一致するかを調べる。
- **二つの実装の一致を確かめる手順.** 四つ目の出力の `results_sha256` を、artifact の `results_sha256` と照合する。実装Aの値は `ec123eada8affa80a91a652066926066b80a6084d276218a2f5b4e72cc86d5d9` である。照合は Commander が行う。一致しない場合は、この文書の冒頭の状態は成り立たない。
- 終了コードは、0（全ての check が `true` か `"not_applicable"`）、1（`false` の check がある。出力は全部書く）、2（入力が不正）である。
- `./scripts/run-checks.sh`（既存の回帰）は変更しない。新しい検査は、上の別のコマンドで実行する。

### 8.4 未調整holdoutの手続き

結果は、この文書には書かない。手続きは、Design Contract の8.3節から8.5節と、採用案の2.5節のとおりである。

1. 実装Aと実装B、二つのtest、artifact、この文書、意味対象表、Task Contract、Design Contract、採用案、登録した条件の、11個のファイルのSHA-256を封印する。
2. 種は、封印したハッシュから決める（パスを昇順に並べ、`necklace-premise-nuts-theorem-holdout-v1\n` の後に各行 `<パス> <sha256>\n` を続けた文字列のSHA-256）。種は封印の内容から一意に決まり、後から検算できる。ただし、封印の前にファイルを変えれば種も変わるので、この方式は、選び直しが無かったことの証明にはならない。
3. 15の層の候補（合わせて282,041個）から、`sha256(種 + ":" + ラベル)` が小さい順に、合わせて25件を選ぶ（`select-holdout`）。層は、語（$C=1$ の余地 $2n-4$ と、$n+\lfloor n/3\rfloor$ の前後。$C=2$、$C=3$）、回転（無理数の小・中・大、有理数の分子が奇数と偶数、周期ネックレス）、一様（全域、広い区間、狭い区間、小さい $n$）、負の対照である。採用案の変更により、$C=1$ の候補は $n\ge49$、有理数の候補は $(p,q)=(1,368)$ を除き、全域の候補は $n\in\{37,38,39\}$ である。
4. 合格条件は、封印したファイルが変わっていないこと、二つの実装の `select-holdout` の出力が、封印のときも開封のときもバイトで一致すること、25件の全てで二つの実装が終了コード0で終わり `false` の check が無く、`"not_applicable"` が適用の条件どおりであること、二つの実装の `results_sha256` が一致すること、である。一件でも満たさない場合は、不合格として記録し、条件、合格条件、封印したファイルは変えない。
5. 命題から決まる項目を、合格条件に入れる。$C=1$ の余地 $2n-4$ の層では、`long_extension_forces_balanced_prefix`、`short_extension_forces_balanced_prefix`、`stabilization_matches_formula` が `true`。余地 $n+\lfloor n/3\rfloor$ の前後の層では、`stabilization_matches_formula` が `true`（$M\ge\sigma(n)$ なら `stabilization` は $\sigma(n)$、$M=\sigma(n)-1$ なら `"not_found"`）で、$M\ge n+\lfloor n/3\rfloor$ の条件では `short_extension_forces_balanced_prefix` が `true`。$C=2$、$C=3$ の層では、`window_difference_within_short_bound` が、適用される条件で `true`。有理数の層では、`coin.components` が、分子が奇数なら `"1"`、偶数なら `"2"`。周期ネックレスの層では、`cyclic_family_recovered` が `true`。
6. 基準のrisk、列の数（$C=2,3$）、次が決まらない確率は、記録するだけで、合否に使わない。
7. holdoutは、証明した式を別の条件で厳密に計算し直すもので、統計的な再現ではない。確かめるのは、実装の誤りと、命題の条件の書き誤りが無いことである。二つの実装は同じ設計と同じ照合点を読んで書かれるので、設計の読み違いは、二つの一致では見つからない。その部分と、計算で確かめる方法が無い命題（無限の列についての命題）と、足した命題（K2 の3′、6、7、K4 の2′、K10 の補足）は、Reviewerの独立の導き直しが受け持つ。
8. 事前登録は `results/necklace_premise_nuts_theorem_holdout_preregistration.json`、結果は `results/necklace_premise_nuts_theorem_holdout_result.json` に、Commander が書く。

## 9. 証明していないこと、主張しないこと

証明していないこと:

- $C\ge2$ の最良の余地（証明したのは、余地 $n+\lfloor n/3\rfloor$ での上界 $B_C$ と、余地 $2n-4$ での上界 $\lfloor3C/2\rfloor$ である）。$C\ge3$ で、余地 $n+\lfloor n/3\rfloor$ のときの最良の上界。
- $C\ge4$ で、窓の差の上界 $\lfloor3C/2\rfloor$ に、無限の列で届くか（$C=2,3$ は、例で届く）。
- $C\ge2$ の列の数の式、増え方の率、定常な過程の全体の形。
- 組の過程のriskの式（5.3節の式は、値の観察である。証明したのは下界 $\frac18$ だけ）。
- 個数、個数と直前の一個、連の長さの基準に対する一般の命題。個数の基準のriskの極限。次が決まらない確率の式と極限。傾きの分布が一様でない場合の値。
- $R_H(n)$ が減る速さ（証明するのは上界だけ）。
- 六値のサイコロ（三色以上）、三人以上で分ける場合、現実の列。
- 二次でない無理数の傾きの厳密な計算（命題は全ての傾きについて証明するが、計算で確かめるのは、有理数と二次の無理数だけである）。
- 無限の列についての命題の、計算による確認（K2 の2、K3 の1、K4、K6 の無理数の部分、K7 の1は、解析の導出だけである）。
- 足した命題（K0 の5、K2 の3′・6・7、K4 の2′、K10 の補足）の、独立の評価。この文書は、証明を書き、有限の範囲を計算で確かめたが、Reviewer の導き直しは、まだ受けていない。
- 既存研究に、同じ命題が在るかどうか（原文は取得していない）。

主張しないこと:

- Necklace Splitting の定理（分け方が在ること）だけから、予測が出たこと。位相の定理（Borsuk–Ulam）を証明に使ったこと。
- Necklaceならではの優位、固有性、新規性、世界で初めてということ。
- 傾き（回転数）の分布が、仮定から決まること。「次が決まらない」が「五分五分」であること。
- 観測した有限の列が中央公平であれば、族に入っていると分かること。傾きが有理数の片側の列が、いつも回転で作る列になること。面の首飾りが中央公平であること（回転コイン族で中央公平なのは、反転の首飾りである）。
- 既存の定理の六項目の判定が変わったこと。項目2を満たしたこと。周期を持たない族で、統合形が証明済みであること（本人の判断に残す）。
- 独立なコインの次の一回を $\frac12$ より良く当てること。列の全体を使う予測を上回ること。過去が未来を因果的に変えること。
- 定常性を外しても、回転の仕組みが出ること（片側の列だけでは、傾きが無理数の場合に限る）。
- 止めた枝の計画（4次元の実験、未開封のデータ）の再開、またはその結果の書き換え。
- 現実の列が、この族に近いかどうか。
