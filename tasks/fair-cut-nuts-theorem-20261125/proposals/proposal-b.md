---
task: fair-cut-nuts-theorem-20261125
role: Proposer B
status: SUBMITTED
date: 2026-11-25
design_contract: ../design-contract.md
design_contract_sha256: f05089b10eb381b0951377490b0ac4a78af6024dad8bfcae7c1faec07658393d
task_contract_sha256: 6d2b5ffa0b2dda92c8c41d03e62490cd5b5420b586b231c728eb572f4a56a5a6
semantic_source_sha256: 18dc8b6434de7b1b2ed35c1c93440f2528a6b37dadc87e3a5d3898d2a151b61e
registered_request_sha256: d8dc9f606498cf1265a70bdf46f74825f216111e0489571afcf7f26dc320690e
---

# 提案B — 公平切断形の定理（出力の決め方、照合点、設計の独立の点検）

この提案は、もう一人の提案を見ずに書いた。命題、出力の形、check の定義は変えていない。変えるべきと考えた点は、2.3節に「設計への異議」として分けた。試作の計算はProjectの外で、厳密な数（整数、分数、$\mathbb Q(\sqrt d)$ の元）だけを使って行った。試作の結果は証拠に数えない（11節）。実装とtestのコード、validation の条件、9.4節の候補の条件は、読んでも計算してもいない。

以下、[Design Contract](../design-contract.md) を「設計」、偏差帯形の Design Contract を「前の設計」、その採用案を「前の採用案」と呼ぶ。

## 0. 結論

1. **設計の命題 F0〜F10、10.4節の check の定義、9.4節の層の定義に、誤りは見つからなかった。** 確かめ方は二つである。定義からの導き直し（2.1節）と、進め方を変えて別々に書いた二つの試作（Python と Node）による計算である。登録した探索の31件と、validation と候補の外の18,080条件で、偽になった check は無い。二つの試作の出力は、突き合わせた延べ1,990件で、バイトまで同じだった。
2. **設計への異議は二件ある（2.3節）。** (a) 9.4節の候補のうち三件は、偏差帯形の holdout の条件と、回転数も観測の数も同じである。(b) 9.4節の「validation は $62\le q\le76$」は、`rot-cyc:k=48`（$q=192$）を落としている。同じ条件は除外の規則で除かれているが、同じ回転数の候補が五件残る。
3. **六項目の2と3は、どちらも「条件つき」より強くは書けない（3節）。** 項目2は、正準定義の式 $I(Y;C_n\mid B_n,V_n)>0$ が命題になっておらず、成り立たない条件が実際にある。この点は、設計の書き方より前に出すべきである。項目3は、文言どおりに読めば満たさない。
4. **出力の決め方は、4節の表の69箇所で一つに決めた。** 照合点四件の SHA-256 は次のとおりである（全文は5節）。

   | 条件 | 一件ぶんの SHA-256 |
   | --- | --- |
   | `rot-cyc:k=1` | `d7bf683302a542ac9b6dd0186231cf431f6f10153af579324e08d299ec1a15e4` |
   | `rot-rat:p=1:q=6:n=4` | `e8ef9e28c52d543de0ea6461bcfdaced6fded807f9b56124939cdf485aebecc5` |
   | `rot-alg:d=5:a=3/2:b=-1/2:n=2` | `ac2d1f66f512892894a27a2f9d0eb8d86aa18796631f3d44eea92b2597c3a95b` |
   | `iid-fc:n=4` | `f420ab68043f3131740f19c923a083a5edcf53dea1f6c61053a8ddb88b98ab43` |
   | この順に並べた `run` の `results_sha256` | `df7867ac6376b7f0a3ba6c8e9ebaa1bbc9d272158790345d0b4b2d30fa3d54e5` |

5. **9.4節の候補の数は、設計の値と全部一致した**（合計148,844。層どうしの重なりも、登録した91件との重なりも無い。7節）。
6. **時間は制約にならない。** 候補の外の、同じ大きさの条件で測ると、回転の一件は、最も重い大きさでも Python で4秒（円環の窓を差分で数えた場合。素朴に数えると24秒）、Node で2秒だった。負の対照の $n=22$（候補の最大 $n=20$ の4倍）は、Python で110秒、Node で36秒だった（8節）。

## 1. PROPOSER の必須出力

```yaml
proposal: >-
  設計の命題、出力の形、check の定義をそのまま採る。足すのは四つである。
  (1) 出力の決め方（4節。二つの実装が割れ得る69箇所）。(2) 四件のバイトの照合点と、
  登録した探索の31件の results_sha256（5節）。(3) 二つの実装の進め方の分け方（8節）。
  (4) 封印の後に初めて通る分岐を、封印の前に通す条件（6節）。
referent: >-
  観測するのは x_0..x_{n-1}（n=2h）。特徴は、半分の窓の偏りの並び D_n（h 個の整数）。
  予測するのは、次の一回 x_n の条件付き確率（Brier risk と log risk）。
  全未来の分布は、十分性と最小性の命題だけで使う。未来の区間、累積統計、未来の切れ目の位置は対象にしない。
assumptions: >-
  回転コイン族（回転数 α は既知で (0,1/2) に入る。最初の位置 Φ は一様で未知）。観測の数は偶数。
  予測は、真の法則のもとでの条件付き確率。計算で確かめるのは、有理数と二次の無理数の α だけ。
mechanism: >-
  過去が未来を変える効果は無い。過去が最初の位置 Φ を教える。D_n は、h 枚離れた二枚の差の並びと同じ情報で、
  回転の点が長さ η_h の二つの弧に入ったかどうかの記録である（F2）。記録が全部0でなければ、
  Φ の区画（＝観測した列）が一つに決まる（F3）。Necklace Splitting の定理（公平な分け方があること）は、予測の根拠に使わない。
baseline_delta: >-
  現在の面の基準 Q_face に D_n を足す。riskが狭義に下がるのは、hα が整数でないとき、かつそのときに限る（F7 の1）。
  μ_h≤2 なら、列の全体を使う予測と同じriskになり、それより下がらない（F7 の2と4）。
evidence_for: >-
  設計の命題を定義から導き直して、誤りを見つけなかった（2節）。二つの試作で、探索の31件と、
  validation と候補の外の18,080条件の全部の check が真だった。設計の15節の値は、計算できる範囲で全部再現した。
evidence_against: >-
  独立なコインでは改善が0（F10）。列の全体を使う予測は超えない（F7 の4）。D_n 単独が十分でない h は、
  どの無理数にも無限にある見込み（2.4節。私の導出で、評価を受けていない）。公平な切れ目の位置だけ（Z_n）では、
  現在の面に何も足さない条件がある。(B,V) の後で D_n が何も足さない条件もある（3節）。
  特徴は h 個の数の組で、向かい合う差と同じ情報である。
test: >-
  結果を見る前に固定した22件（9.4節）で、命題が条件を与える三つの比較と、層ごとの gap.condition の真偽を、
  二つの実装が厳密な値で再現するか。合否は設計の9.5節のとおり。
failure_meaning: >-
  holdout で check が偽になれば、棄却されるのは「実装が命題を正しく計算している」か「命題の条件の書き方が正しい」の
  どちらかである。どちらかは、偽になった check と条件から決める（10節）。存在公理は棄却されない。
risks: >-
  二つの実装が同じ決め方の表を読むので、表の読み違いは一致では見つからない。候補の三件は偏差帯形で開封済みである（2.3節）。
  未来の長さが 65536 までに見つからない条件が、候補にある可能性は残る（10節）。
```

## 2. 設計の独立の点検

### 2.1 確かめ方と結果

設計の全文を読んだうえで、各命題を、設計の「証明の方針」に頼らずに、設計の2節の定義から導き直し、あとで方針と比べた。計算は、次の二つの試作で行った（11節）。

- 試作P（Python）: 区画ごとに中点をとり、$\lfloor2(\Phi+t\alpha)\rfloor$ の偶奇でコインを決める。窓の表の数は、窓ごとに足す。未来の長さは、隣り合う二つの状態を合わせた開区間に区切りが初めて入るまでの長さから求める。
- 試作N（Node）: 区画ごとに中点をとり、定義 $\mathrm{frac}(\Phi+t\alpha)\ge\frac12$ をそのまま評価する。窓の表の数は累積和で求め、check の中で窓ごとに数え直す。未来の長さは、$L=2,4,8,\dots$ ごとに、弧と状態の関係を定義どおりに調べる。

| 命題 | 導き直しの結果 | 計算で確かめた範囲 |
| --- | --- | --- |
| F0 の1〜3 | 成り立つ。$P_k$ は、二倍の円の点 $\mathrm{frac}(-t\beta)$（$t<k$）の逆像で、$2\min(k,q_\beta)$ 個 | 全部の条件 |
| F0 の4 | 成り立つ。$c\in P_k$ なら $c+\frac12\in P_k$ なので、どの区画でも次のコインが決まる。そうでなければ、$c$ を含む区画と、その向かい側の区画の二つだけが寄与する。$k=1$ では $R_H(1)=\beta(1-\beta)$ になり、F0 の3と合う | 全部の条件（方法Eのriskと式の一致） |
| F0 の5 | 成り立つ。状態 $S$ の内側に入る未来の区画 $J$ をとれば、$J$ の列は $S$ で正の確率、ほかの状態で確率0。有理数では、連続する $q_\beta$ 個の時刻で格子の全部の点が出る（設計は $q_\alpha$ 個と書く。それでも正しい。$q_\alpha$ が偶数なら、$p_\alpha$ が奇数なので、半分の $q_\beta$ 個で足りる） | $n\le21$ で未来の長さが1024以下の条件の全部（未来の分布の全列挙） |
| F1 | 成り立つ。$T$ が奇数のとき、符号が変わる直前の位置で $\lvert d\rvert=1$ になり、その位置は $h-1$ 以下 | 族の列の全部と、長さ $2,4,\dots,14,22$ の全ての二値列 |
| F2 | 成り立つ。$\omega_h\le\frac12$ と $\omega_h>\frac12$ の四つの場合を、$z_s<\frac12$ と $z_s\ge\frac12$ に分けて確かめた。$\omega_h=\frac12$ と $\omega_h=0$ も式のとおり | 全部の条件。有理数では、回転の点が弧の端に乗る場合を含む |
| F3 | 成り立つ。確率0の例外は無い。回転数にも依らない | 全部の条件（全部0でない列の $D_n$ が互いに違う） |
| F4 の1〜3 | 成り立つ。点が重なる場合も、$P_h$ を集合として同じ式になる。$\eta_h=0$ では $\mu_h=\lvert P_h\rvert$ で、式は $D_n$ が1種類、$(B,D_n)$ が2種類を与える | 有理数15,024条件（$h>q_\beta$ を含む）と無理数3,056条件 |
| F4 の4 | 成り立つ。境目 $(2h-1)\alpha=\frac12$ では、すき間がちょうど $\eta_h$ になり、長いすき間に数えない | 適用できた1,317条件 |
| F4 の5、6 | 成り立つ。$q_\alpha\nmid h$ なら、$\eta_h$ は $\frac1{q_\alpha}$ の正の整数倍で、すき間 $\frac1{2q_\beta}$ 以上になる。6 は、最大のすき間が平均以上であること | 5 は、適用できた7,357条件。6 は導出だけ |
| F5 の1〜3 | 成り立つ。$(d)\Rightarrow(c)$ は、$\mu_h$ が偶数であること（全部0の列は、補数の列と組で出る）を使う。十分でないことは、違う分布の混合が、混ぜた全部と等しくはなれないことによる | 全部の条件 |
| F6 の1〜3 | 三つとも成り立つ（導出だけ）。1 は Dirichlet の鳩の巣の議論で、$\lVert q\alpha\rVert<\frac1N$ は狭義。2 は、$\lVert u\rVert\le\frac14$ なら $\lVert2u\rVert=2\lVert u\rVert$。3 は、満たさない二つの $h$ の差が $L$ 以上になること | 計算では確かめられない |
| F7 の1 | 成り立つ。$h\ge2$ で $\eta_h>0$ のとき、$q_\beta\ge2$ なので $\lvert P_h\rvert\ge4$。$h=1$ は、$\alpha<\frac14$、$=\frac14$、$>\frac14$ の三つの場合で $R_H(2)<\beta(1-\beta)$ | 全部の条件（$h\alpha$ が整数の510条件を含む） |
| F7 の2〜4 | 成り立つ。3 は前の定理の R5 の6に依る | $\mu_h\le2$ の16,564条件 |
| F8、F9 | 成り立つ。F9 の $V$ は、一周期の中の連続する $2k$ 個の表が、偶数の時刻と奇数の時刻に $k$ 個ずつ入るので定数 | 全部の条件。周期ネックレスは $k=1..11,97,200$ |
| F10 | 成り立つ。$s=h-1$ の組は、$e_{h-1}=0$ のとき $B$ が二通りなので4通り | $n=2,4,6,8,10,12,14,22$ |
| 10.4節の適用の条件 | 命題の仮定と合っている。`first_turn_formula` は $h\alpha\le\frac12$（等号を含む）、`rational_full_period_dichotomy` は $h\ge q_\beta$（等号を含む）、riskを列の全体や連の長さと比べる二つの check は $\mu_h\le2$。適用の外で check の中身が意味を失う場合と、適用の中で偽になる場合は、見つからなかった | 適用した回数は、`first_turn_formula` 1,317、`rational_full_period_dichotomy` 7,357、$\mu_h\le2$ の二つ 16,564、`future_laws_brute_force_agrees` 3,602、周期ネックレスの二つ 11。全部 `true` |
| 9.4節の層 | 層の不等式は、設計の言う条件と同値である（$\alpha=(\sqrt d-f)/c$ を入れて、正の両辺を二乗した形）。層の「命題から決まること」は、不等式から出る。層どうしの重なりは無い（7節） | 条件は計算していない |

設計の15節の値のうち、validation にも候補にも当たらない条件の値（$\alpha=(3-\sqrt5)/2$ の $n=2,10$ と満たさない $n$ の並び、$\frac38$、$\frac{311}{1009}$、$\frac{144}{377}$、$\frac16$、$\frac14$、$\frac18$、負の対照の区分の数）は、全部再現した。

### 2.2 誤りではないが、文書と実装で注意が要る点

1. **設計の10.3節の例の `"horizon":"32"` は、その条件の値ではない。** 例は $\alpha=(3-\sqrt5)/2$、$n=16$ の形をしている（`classes_C` 25、`classes_BC` 26、`histories` 32、`zero_histories` 8 は、私の値と同じである）。同じ条件の `horizon` は、私の二つの試作では `"16"` になる。設計は「例の値は形だけ」と書いているので誤りではないが、Coder が期待値に使わないように、採用案に書くことを勧める。
2. **F0 の5 の証明の言い方。** 無理数の場合の「$S$ の内側に区切りを二つとり、その間の弧をとる」は、先に $L$ を決め、$S$ の内側にある**隣り合う**二つの区切りの間の区画をとる、と書く必要がある（二つの区切りの間に、別の区切りが入り得る）。
3. **`bias_definition_consistent` は、数え方しだいで形だけになる。** 窓の表の数を $e_s$ から差分で作ると、$d(s+1)-d(s)=2e_s$ は必ず真になる。方法Eは、窓ごとに足すか、累積和から作る（4節の E5）。
4. **5節の表の「無理数の回転数で列の全体に届いた条件は無く」は、設計が使った五つの回転数についての観察である。** 私の掃引では、すき間の条件を満たす無理数の2,669条件のうち15条件で、$(B,s^*)$ が列の全体と同じriskになった（例: $\alpha=(\sqrt7-2)/5$、$n=8$）。定理の文書では、一般の傾向として書かない。
5. **`cyclic_fingerprint_correspondence` を定義どおりに数えると、$n^3$ に比例する。** 候補の最大（$k=199$、$n=796$）と同じ大きさで、Python の試作では20秒掛かった。始まりを一つ進めるごとに差分で更新すれば0.1秒である（前の設計の R3 が認めた数え方）。
6. **未来の長さが1024を超える条件は、$n\le21$ でも出る。** 候補の隣の族（$200\le d\le400$）の $n=16$ では、409組のうち2組で1024を超えた（2048と4096）。このとき `future_laws_brute_force_agrees` は `"not_applicable"` になる。登録した探索の31件は、この分岐を通らない（6節で通す）。

### 2.3 設計への異議

**異議1（9.4節。偏差帯形の条件との重なり）.** 候補のうち次の三件は、偏差帯形の `checks/holdout-request.json` の条件と、ラベル、回転数、観測の数が同じである。

| 層 | ラベル |
| --- | --- |
| `fc-irr-small` | `rot-irr:d=95:c=4:n=42` |
| `fc-irr-medium` | `rot-irr:d=34:c=5:n=78` |
| `fc-irr-large` | `rot-irr:d=149:c=3:n=314` |

- 根拠: 偏差帯形の `rot-irr` の層は同じ $(d,c)$ の族を使い、$n$ の範囲（16〜63、65〜159、161〜399）が偶数を含む。調べ方は、三つの request のファイルの回転数と $n$ を、候補のラベルの値と、分数として突き合わせた（条件は計算していない）。ほかに同じものは無い。偏差帯形の登録と、封印の前の照合の条件とは、一件も重ならない。
- 影響: この三件が選ばれると、基準の表（`none` から `BV` まで）、列の全体のrisk、列の数、未来の長さは、偏差帯形の出力の同じ項目と同じ定義なので、開封済みの値が再び出る（私は偏差帯形の結果のファイルを読んでいない。定義から言えることだけを書いている）。今回の特徴に固有の項目（`gap`、`C` から `BG`、`ablation`、`coarse`）は重ならない。
- 提案: 三つのラベルを、候補から名指しで除く。候補の数は、`fc-irr-small` 10,994、`fc-irr-medium` 18,239、`fc-irr-large` 45,599、合計148,841になる。除かない場合は、封印の記録に開示する。
- 参考: 同じ回転数で $n$ だけが違う候補は、偏差帯形の holdout の六つの $(d,c)$ について、`fc-irr-large` に119〜120件ずつ、`fc-irr-medium` に47〜48件ずつある。有理数では、$\frac{21}{244}$、$\frac{67}{274}$、$\frac{34}{265}$ に、合わせて18件ある。これらは別の条件で、除く必要は無いと考える。

**異議2（9.4節の説明の漏れ）.** 設計は「有理数の候補は $100\le q\le300$ で…validation は $62\le q\le76$」と書くが、validation の `rot-cyc:k=48` は $\alpha=\frac1{192}$ で、$q=192$ は候補の範囲に入る。同じ条件（$n=192$）は「$p=1$、$q$ が4の倍数、$n=q$」の除外で除かれている。同じ回転数の候補が五件残る。

`rot-rat:p=1:q=192:n=384`（`fc-rat-const`）、`rot-rat:p=1:q=192:n=194` と `n=386`（`fc-rat-full`）、`rot-rat:p=1:q=192:n=48` と `n=94`（`fc-rat-short`）。

- 提案: 説明を「同じ回転数と観測の数の組は無い。同じ回転数の候補が五件ある」に直す。または、$(p,q)=(1,192)$ を候補から除く（合計はさらに5減る）。どちらでも、合否には影響しない。

設計の命題、出力の形、check の定義への異議は無い。

### 2.4 足せる注（設計は変えない。評価を受けていない私の導出）

設計の12節は「すき間の条件を満たさない $h$ が、無理数の回転数ごとに無限にあるか」を、証明していないことに置く。次の二つから、**無限にある**ことが出ると考える。

- F4 の6 の対偶: $\eta_h<\frac1{2h}$ なら、すき間の条件を満たさない。
- $\alpha$ の連分数の、隣り合う二つの近似分数の分母 $q_k<q_{k+1}$ について、$q_k\lVert q_{k+1}\alpha\rVert+q_{k+1}\lVert q_k\alpha\rVert=1$ が成り立つ。二つとも $\lVert q\alpha\rVert\ge\frac1{2q}$ だとすると、左辺は $\frac{q_k}{2q_{k+1}}+\frac{q_{k+1}}{2q_k}$ 以上で、これは1より大きいので、合わない。したがって、どちらかの $h=q$ は $\eta_h<\frac1{2h}$ を満たす。

探索の値は、これと合う。$\alpha=(3-\sqrt5)/2$ で満たさない $h$ は $1,2,3,5,8,13,21,34,55$（$h\le64$）で、近似分数の分母 $2,3,5,8,13,21,34,55$ を全部含む。$\sqrt2-1$ では $1,2,3,5,12,17,29$ で、分母 $2,5,12,29$ を含む。

- これは $D_n$ 単独についての結果である。$(B,D_n)$ が十分でない $h$（$\mu_h\ge4$）が無限にあるかは、分からない。
- 連分数の等式は標準の事実だが、原文の行を取得していない。命題にするなら、対応表に行を足す必要がある。命題にしない場合も、定理の文書の「証明していないこと」の該当の行に、「$D_n$ 単独については、既知の事実から出る見込み」と注を付けることを勧める。Commander が決める。

### 2.5 二通りに読める箇所（4節で一つに決めた）

| 箇所 | 二つの読み | 決めた読み |
| --- | --- | --- |
| `coarse` の `equals_full` | riskが列の全体と同じ／区分の数が列の数と同じ | riskの一致（X4） |
| `comparisons` の `gap` の相手 | $R(B,D_n)$／$R(D_n)$／$R_H(n)$ | $R(B,D_n)$（X1。設計の文のとおり） |
| `minimality` と `cyclic_reproduction` の「状態」 | 到達可能な列／$(B,D_n)$ の区分 | 到達可能な列（M1） |
| `arc_rule_matches` の「全ての区画」 | $P_n$ の区画／$P_{n+1}$ の区画 | 方法Eが並べる $P_{n+1}$ の区画（4.2節） |
| `first_turn_formula` の「全部0の確率」 | 方法Eの値／方法Fの値 | 方法Fの値（4.2節。二つの一致は `zero_probability_closed_form` が見る） |
| `first_turn_formula` の適用の条件 | $h\alpha$ そのもの／その小数部分 | $h\alpha$ そのもの（4.3節） |
| `bias_definition_consistent` の $d(h)$ | 後半の窓から数える／$-d(0)$ と置く | 後半の窓から数える（4.2節。置けば、check が形だけになる） |
| $Z_n$ に $s=h$ を入れるか | 入れない／入れる | 入れない（P5。入れても区分は変わらない） |
| 負の対照の $n$ | 偶数に限る／奇数も受け付ける | 偶数に限る（I5） |
| 例に無いキー | 足さず省かない／便利なキーを足す | 足さず省かない（K1〜K3） |

## 3. 統合形の六項目の2と3についての見立て

結論を先に書く。設計の見込み（どちらも「条件つき」）は、証拠と釣り合っている。「満たす」と書く材料は無い。私の読みでは、正準定義（`research/nuts-conjecture.md` の N2、N3）の文言に照らすと、**どちらも満たさない**。先例（周期ネックレス形）の読み方に立てば通る部分があるが、その場合も、先例より弱い。

### 項目2（公平構造予測）

設計の材料に、足す点が三つ、言い過ぎと考える点が一つある。

**足す点1: 正準定義の式は、$(B,V)$ の後の差である。** N2 の式は $I(Y;C_n\mid B_n,V_n)>0$ で、設計はこれを「命題にしない」と書く。実際には、成り立たない条件がある。登録した探索の条件では、$\alpha=\frac16$ の $n=4$、$\alpha=\frac38$ の $n=6$、$\alpha=(3-\sqrt5)/2$ の $n=2$ で、`C_after_BV` が0である（$(B,V)$ だけで、列の全体と同じriskになる）。私の掃引では、$\mu_h\le2$ の無理数の2,830条件のうち226条件で0だった。どれも $n\le36$ で、$n$ が小さいほど多い（$n=2$ は48条件の全部）。$\mu_h\ge4$ の1,516条件では、556条件で0だった。したがって、N2 の式は「全ての $n$ で」という形の命題にはならない。大きい $n$ で成り立つかは、証明も反例も無い。定理の文書には、「命題にしない」に加えて、「成り立たない条件がある」と書くべきである。先例の周期ネックレス形では $V$ が定数だったので、この差は現れなかった。

**足す点2: 正準定義は「どの存在・位置・切断数・配分が未来分布を制約するのか」を求めている。** 今回の定理の答えは、「公平な切れ目の存在でも、位置でも、数でもなく、全ての切り方の偏りの値」である。位置だけ（$Z_n$）では、現在の面に何も足さない条件がある。私の掃引では、$h\ge2$ で $h\alpha$ が整数でない17,209条件のうち、$(B,Z_n)$ が現在の面と同じriskだったのが203条件、$(B,s^*)$ が同じだったのが4,804条件である。すき間の条件を満たす条件の中で、$(B,Z_n)$ が列の全体に届いたのは、有理数で12,416条件のうち8,829、無理数で2,669条件のうち1,905だった。設計はこの点を「満たさないと読める材料」の三つ目に置いている。私は、これを材料の一つではなく、定理が出した答えそのものとして、結論の側に書くことを勧める。

**足す点3: 通常の特徴と比べて、情報は多くない。少ない $n$ がある。** 隣どうしの差（反転の列）と現在の面は、法則を使わなくても、どの二値列でも列を決める。$D_n$（$h$ 枚離れた差）は、任意の二値列の上では列を決めず、族の中でも、すき間の条件を満たさない $h$ では決めない。2.4節の導出が正しければ、そのような $h$ は、どの無理数にも無限にある。補題（F3）の中身は、「この族では、$h$ 枚離れた差だけからでも、ほとんどの $h$ で列が戻る」ことであり、優位ではない。設計の「向かい合う差と同じ情報」「通常の特徴」という書き方は正しい。足りないのは、劣る $n$ があるという一点である。

**言い過ぎと考える点: 「満たすと読める材料」の三つ目（周期ネックレス形の先例）.** 先例で N2 を担ったのは、公平な切れ目の**位置**（指紋）であり、基準は現在の面で、$V$ は定数だった。今回、位置だけでは足りず、$V$ は定数でなく、十分になるのは偏りの値の全体である。先例と同じ読み方がそのまま通るのは、F9 の範囲（$\alpha=\frac1{4k}$）だけである。「今回の命題は、前の定理が欠いていた、無理数の回転数での半分の窓との対応を扱う」は正しいが、「同じ読み方で満たす」とまでは言えない。

**言い足りなくはない点.** 項目の前半（prefix-only の $C_n$ を、公平分割の構造から導く）について、$D_n$ が、二人・二色の定理の証明が0を探す関数そのものであること（F1）と、回転数を使わずに計算できることは、設計の書き方のとおりで、過不足が無い。項目の後半を「現在の面の後で、族についての定理として条件を示す」と読むなら、F7 の1が必要十分条件を与えており、この部分は欠けていない。

見立て: 「条件つき」。条件は、(i) 基準を現在の面と読むこと（$(B,V)$ と読めば満たさない）、(ii) 「公平分割構造」を、公平な切れ目の位置ではなく、全ての切り方の偏りの値まで広げて読むこと、(iii) 「定理拡張または系」を、Necklace Splitting の定理の系ではなく、族についての定理と読むこと、の三つである。三つとも採らなければ満たさない。

### 項目3（最小予測状態）

**一つ目の文（十分で最小）は、すき間の条件のもとで満たす。** ただし、次の三点が付く。

1. 条件を満たさない $h$ では、$D_n$ は十分でない。$\mu_h\ge4$ では $(B,D_n)$ も十分でない。私の掃引の $\mu_h\ge4$ の1,516条件では、全部で $R(B,D_n)>R_H(n)$ だった。$V$ を足した $(B,V,D_n)$ が列の全体に届いたのは、そのうち211条件である。項目の主語は三つ組 $(B_n,V_n,C_n)$ なので、三つ組が十分でない $n$ があることを、定理の文書に書く必要がある。
2. 最小性は、この族では中身が薄い。違う列は違う未来の分布を持つ（F0 の5）ので、最小の十分な状態は列そのものである。$D_n$ が最小なのは、列と一対一だからである。まとめることのできる列が一つも無いので、「これより粗くできない」は、どの一対一の書き方にも当てはまる。
3. $V$ は、状態に何も足さない（$\mu_h\le2$ では冗長）。$B$ も、$\mu_h=0$ では冗長である。

**二つ目の文（全履歴を一意に符号化するだけでは不合格）は、文言どおりに当たる。** 正準定義の N3 は、さらに「同じ未来分布を持つ履歴を統合し、低次元または有限記述の最小状態を得る必要がある」と書く。この族には統合できる履歴が無く、$D_n$ は $h$ 個の数の組なので、この要求は満たさない。前の定理の $(B,H)$ は、同じ区分を二つの数で書くので、次元の点では今回のほうが不利である（設計の指摘のとおり）。

**言い過ぎ、言い足りない所.** 設計の材料に誤りは無い。足すのは上の1（三つ組が十分でない $n$ があること）である。設計が、前の設計の「条件つきで満たす」ではなく「条件つき」で止めているのは、証拠に合っている。「任意の二値列の上では一意に符号化しない（$3^h$ 対 $4^h$）」は事実だが、項目が問うのは族の中での状態なので、不合格の文を外す材料としては弱い。

見立て: 「条件つき」。文言で読めば満たさない。実質（この族の最小の状態は列そのものである）で読めば、すき間の条件を満たす $n$ に限って満たすが、状態の数は減らず、次元は前の定理より大きい。

### 六項目のほかの項目

項目1は引き継ぎで、今回は何も足さない。項目4は、基準が現在の面と連の長さに限られる（個数、直近 $k$ 個、$(B,V)$ は値の報告）。項目5は、命題と check で覆われている。項目6は、実行で決まる。この四つについて、設計の書き方に足す点は無い。

## 4. 出力の決め方

前の採用案が拘束した決め方（I1〜I5、N1〜N5、R3〜R5、R7、R11、R12、R16、R17、C1、S1〜S3）を、今回の出力に合わせて書き直し、新しく割れ得る箇所を足した。表の中の `\|` は、縦棒の一文字を表す。

### 4.1 表

| 番号 | 割れ得る点 | 決め方 |
| --- | --- | --- |
| I1 | 入力のキー | 全体は `cases` と `schemaVersion`（`"1"`）だけ。回転は `family, label, split, alpha, n`、負の対照は `family, label, split, n`。余分なキー（`features`、負の対照の `alpha` を含む）、欠けたキー、文字列でない値は終了コード2 |
| I2 | 整数の文字列 | `0` か `-?[1-9][0-9]*`。JSONの数値、`+3`、`03`、`-0`、空白つきは終了コード2 |
| I3 | `family`、`split`、`label` | `family` は `rotation` か `iid_control`（`band` は知らない族として終了コード2）。`split` は `exploration`、`validation`、`holdout`。`label` は空でない印字できるASCII（0x20〜0x7E）で、中身は解釈しない。重複は終了コード2 |
| I4 | `alpha` | キーは `d, a, b`。分数のキーは `num, den` で、分母が0以下なら終了コード2。既約でなければ直して使い、出力の `alpha` も既約にする。$d\ge1$。$d=1$ は $b=0$ のときだけ、$d\ge2$ は平方因子が無く $b\ne0$ のときだけ受け付ける。$0<\alpha<\frac12$ は厳密な比較で調べる |
| I5 | `n` | 二つの族とも、2以上の偶数だけ。奇数、0、負は終了コード2（負の対照の特徴も $n=2h$ を使う） |
| I6 | 検査の順 | 全ての条件を先に検査する。一つでも不正なら、計算せず、標準出力に何も書かず、標準エラーに一行書いて終了コード2。JSONとして読めない、ファイルが読めない、知らないコマンドや引数も終了コード2 |
| I7 | 空の `cases` | 受け付ける。`results` は `[]`、`results_sha256` は `4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945`、終了コード0 |
| I8 | 並びと大きさ | `results` の並びは `cases` の並び。大きさの上限は設けない |
| N1 | 正規のJSON | Python の `json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)` と同じバイト。キーは符号位置の昇順（大文字が小文字より先）。標準出力は、その後に改行を一つ |
| N2 | 厳密な数の形 | 回転の一件の中は、全部 `{"a":分数,"b":分数}`（値は $a+b\sqrt d$）。$d=1$ でも `b` を省かず、`{"den":"1","num":"0"}` と書く。負の対照の中は、全部 `{"den":…,"num":…}`。`alpha` だけが `{"a":…,"b":…,"d":…}` |
| N3 | 分数 | 既約。分母は正。符号は分子に付ける。0は `{"den":"1","num":"0"}` |
| N4 | 整数の文字列にする項目 | `n`、`derived.h`、`derived.q_beta`（無理数は `"infinite"`）、`gap.long_gaps`、`gap.points`、`enumeration` の `classes_BC, classes_C, histories, zero_histories`、`closed_forms` の `classes_BC, classes_C, histories`、`predictors.*.classes`、状態の表の `B` と `D` の要素、`minimality.horizon`（数のとき）、`atoms` |
| N5 | 厳密な数にする項目 | `derived` の `beta, eta, omega`、`gap` の `max_gap, zero_probability`、`enumeration` の `total_probability, zero_probability`、`closed_forms` の `face, full_history`、`brier`、表の行の `p, w`、`comparisons` と `ablation` の `gap`、`coarse` の `gap_over_face, gap_to_full` |
| N6 | 真偽 | `derived.irrational`、`gap.condition`、`state.table_inline`、`strict`、`equals_full`、`strict_over_face`、`all_half`、check の値は、JSONの真偽。適用しない check は文字列 `"not_applicable"`。`null` とJSONの数値は、出力のどこにも出ない |
| N7 | ダイジェスト | `table_sha256` は全部の行の配列、`results_sha256` は配列 `results` の、正規のJSON（改行なし）のSHA-256（十六進、小文字）。照合点の「一件ぶんのSHA-256」は、その一件のオブジェクトの正規のJSON（改行なし）のSHA-256 |
| K1 | 回転の一件のキー | 16個: `ablation, alpha, checks, closed_forms, coarse, comparisons, derived, enumeration, family, gap, label, minimality, n, predictors, split, state`。`selection` は無い |
| K2 | 中のキー | `derived` は `beta, eta, h, irrational, omega, q_beta`。`gap` は `condition, long_gaps, max_gap, points, zero_probability`。`enumeration` は `classes_BC, classes_C, histories, total_probability, zero_histories, zero_probability`。`state` は `table, table_inline, table_sha256`。`closed_forms` は `classes_BC, classes_C, face, full_history, histories`。`minimality` は `horizon`。足さず、省かない |
| K3 | 負の対照の一件のキー | 7個: `atoms, checks, family, label, n, predictors, split`。`alpha`、`features`、`invalid_prefixes` は無い |
| D1 | `beta`、`h` | $\beta=2\alpha$。$h=n/2$ |
| D2 | `omega`、`eta` | $\omega_h=\mathrm{frac}(h\alpha)\in[0,1)$。$\eta_h$ は、$\omega_h\le\frac12$ なら $\omega_h$、そうでなければ $1-\omega_h$。$h\alpha$ が整数なら両方0 |
| D3 | `irrational`、`q_beta` | $d\ge2$ なら `true` と `"infinite"`。$d=1$ なら `false` と、既約の分母 $q_\alpha$ が偶数なら $q_\alpha/2$、奇数なら $q_\alpha$ |
| G1 | 点の集合 | $P_h$ は、$t=0..h-1$ の $\mathrm{frac}(-t\alpha)$ と $\mathrm{frac}(\frac12-t\alpha)$ から作り、厳密に等しい点を一つにまとめる。`points` はその数 |
| G2 | すき間 | 昇順に並べた隣どうしの差と、最大の点から1までの差（最小の点はいつも0）。数は `points` と同じ。$h=1$ では $\frac12$ が二つ |
| G3 | `max_gap` ほか | `max_gap` は最大のすき間。`long_gaps` は $g_i>\eta_h$（狭義）の数。`zero_probability` は、その $g_i-\eta_h$ の和（無ければ0）。`condition` は `max_gap` $\le\eta_h$ |
| G4 | $\eta_h=0$ のとき | `long_gaps` は `points` と同じ、`zero_probability` は1、`condition` は `false` |
| G5 | 使ってよい量 | $\alpha$ と $h$ だけ。方法Eの列挙の結果（$P_{n+1}$ の並び、列）を使わない |
| E1 | 区画 | $P_{n+1}$（$t=0..n$）の点を厳密に並べ、区画 $[b_i,b_{i+1})$（最後は $[b_{\max},1)$）ごとに $x_0..x_n$ を一つ決める。重みは区画の長さ |
| E2 | `histories`、`total_probability` | `histories` は $x_0..x_{n-1}$ の種類の数（区画の数ではない）。`total_probability` は区画の長さの和 |
| E3 | `zero_histories`、`zero_probability` | $d(0),\dots,d(h-1)$ が全部0の列の数と、その重みの和（無ければ0） |
| E4 | `classes_C`、`classes_BC` | 列の上での $D_n$、$(B,D_n)$ の値の種類の数 |
| E5 | 窓の表の数 | $c(s)$ は、窓ごとに足すか、累積和 $S_{s+h}-S_s$ で求める。$e_s$ から差分で作らない（2.2節の3） |
| T1 | 状態の表の行 | 列ごとに一行。キーは `B, D, history, p, w`。`history` の文字列の昇順（`0` が `1` より先） |
| T2 | `D` | $d(0),\dots,d(h-1)$ を、整数の文字列の配列で書く（長さ $h$。負は `"-2"`）。$d(h)$ は入れない |
| T3 | `p`、`w` | `w` は、その列を与える区画の長さの和。`p` は、そのうち $x_n=1$ の区画の長さの和を `w` で割った値 |
| T4 | 表を入れる条件 | $n\le34$ なら `table_inline` は `true` で、`table` は全部の行。$n\ge36$ なら `false` と `[]`。`table_sha256` は、いつも全部の行のダイジェスト |
| P1 | `predictors` のキー | `none, face, count, count_face, run`、`markov_k`（$k\in\{1,2,3,5,8\}$ で $k\le n$）、`BV` は `brier, classes, table` を持つ。`C, BC, BVC, BZ, BS, BG, full_history` は `brier, classes` だけ |
| P2 | 表 | 行のキーは `key, p, w`。重みが正の区分だけを載せる。行は `key` のバイトの昇順（`c=10` は `c=2` より前）。`classes` は区分の数 |
| P3 | `key` | `none` は空の文字列。`face` は `B=<b>`。`count` は `c=<表の数>`。`count_face` は `c=<表の数>\|B=<b>`。`run` は `B=<b>\|r=<連の長さ>`。`markov_k` は $x_{n-k}..x_{n-1}$ を左から。`BV` は `B=<b>\|c20=<…>\|c21=<…>`。数は十進で0を詰めない |
| P4 | 連の長さと $V_n$ | 連の長さは、末尾から同じ面が続く個数（$x_{n-1}$ を含む。1以上 $n$ 以下）。`c20` は偶数の時刻（$t=0,2,\dots$）の表の数、`c21` は奇数の時刻の表の数 |
| P5 | 区分の作り方 | `C` は $D_n$（$h$ 個の整数の組）。`BC` は $(B,D_n)$。`BVC` は $(B,c_{2,0},c_{2,1},D_n)$。`BZ` は $(B,Z_n)$ で、$Z_n=\{0\le s<h:\lvert d(s)\rvert\le1\}$ を位置の集合として使う。`BS` は $(B,\min Z_n)$。`BG` は $(B,\Sigma_n)$ で、$\Sigma_n=(\mathrm{sgn}\,d(s))_{0\le s<h}$。`full_history` は列。どれも $d(h)$ を使わない |
| P6 | `brier` | $\sum w\,p(1-p)$ を、区分の全部について足す（方法Eの重み） |
| P7 | 区分の鍵の作り方 | 組を文字列に連結して鍵にする場合は、座標の区切りと、$D_n$ の要素の区切りを別の文字にする（`-1,1` と `-11` を取り違えない）。出力には出ない |
| Q1 | `closed_forms.histories` | $2\min(n,q_\beta)$。無理数は $2n$ |
| Q2 | `classes_C`、`classes_BC` | Q1 の値から $\mu_h$ を引き、$\mu_h\ge1$ なら1を、$\mu_h\ge2$ なら2を足す。$\mu_h$ は `gap.long_gaps`。方法Eの値を使わない |
| Q3 | `face`、`full_history` | $\beta(1-\beta)$。F0 の4（$k=n$）: $c=\mathrm{frac}(-n\alpha)$ が $P_n$ の点なら0。そうでなければ、手前の点までの距離 $a$ と、先の点（無ければ1）までの距離 $b$ で $2ab/(a+b)$ |
| X1 | `comparisons` | `none, face, count, count_face, run`、`markov_k`（$k$ の昇順）、`BV` の順に、全部を載せる。キーは `baseline, gap, strict`。`gap` は $R(\text{基準})-R(B,D_n)$、`strict` は `gap` が正であること |
| X2 | `ablation` | `C_after_B, V_after_B, C_after_BV, V_after_BC` の順。キーは `gap, name, strict`。`strict` は `gap` が正であること |
| X3 | `coarse` | `BZ, BS, BG` の順。キーは `equals_full, feature, gap_over_face, gap_to_full, strict_over_face`。`gap_over_face` は $R(\mathrm{face})-R(X)$、`gap_to_full` は $R(X)-R(\mathrm{full\_history})$。`strict_over_face` は `gap_over_face` が正であること |
| X4 | `equals_full` | `gap_to_full` が0であること（riskの一致）。区分の数が `histories` と同じかどうかでは決めない |
| X5 | riskの出どころ | `comparisons`、`ablation`、`coarse` と、riskを比べる check は、方法Eのriskどうしを比べる。閉じた式を使うのは、`face_risk_closed_form` と `full_history_risk_closed_form` だけ |
| M1 | 状態 | `minimality` と F9 の「状態」は、長さ $n$ の到達可能な列である。$\Phi$ の円周の上では、$P_n$ の区画 |
| M2 | 分ける、の判定 | 未来の区切りを $D_L=\{\mathrm{frac}(-t\alpha),\mathrm{frac}(\frac12-t\alpha):n\le t<n+L\}$ とする。内側（両端を除く）に $D_L$ の点を持たない状態のどの二つも、$D_L$ が作る同じ弧（半開。円周をまたぐ弧を含む）に入らないとき、$L$ は状態を分ける |
| M3 | `horizon` の値 | $L\in\{2,4,\dots,65536\}$ のうち、分ける最小の $L$ の文字列。無ければ `"not_found"`。$d\ge2$ かつ $n>160$ なら、探さずに `"not_computed"` |
| M4 | 同じ値を与える進め方 | 隣り合う二つの状態（最後と最初も隣り合う）を合わせた開区間ごとに、未来の区切りが初めて入る時刻 $t$ を求める。$t-n+1$ の最大以上の、最小の2の冪（2以上）が `horizon`。区切りが二つの状態の境にちょうど乗る場合は、その一組の開区間だけに入ったと数える |
| M5 | 探す範囲 | 上限（65536）は、関数の引数にしておく（既定は65536。コマンドの引数は増やさない）。test が、小さい上限で `"not_found"` の道を通すため |
| C1 | `checks` のキー | 回転は23個、負の対照は5個を、いつも全部出す |
| C2 | 適用 | 4.3節の表のとおり、値で決める。ラベルを見ない。計算の成否で決めない。$\mu_h$ は `gap.long_gaps` |
| C3 | 真になる条件 | 4.2節の表のとおり |
| Z1 | 負の対照の `predictors` | `face, count, count_face, run`、`markov_k`（$k\le n$）、`BV, C, BC, BVC, BZ, BS, BG, full_history`。`none` は入れない。値のキーは `all_half, brier, classes` |
| Z2 | 原子 | 長さ $n$ の全ての列と、次の一回2通り。`atoms` は、実際に数えた原子の数 |
| Z3 | 区分 | 回転の一件と同じ特徴の関数（列だけを引数にとる）で作る。`classes` は空でない区分の数。列を一つも捨てない |
| Z4 | `all_half`、`brier` | `all_half` は、その予測の全部の区分で、次が表の原子の2倍が原子の数に等しいこと。`brier` は $\sum(\text{区分の原子}/\text{atoms})\,p(1-p)$ を分数で計算した値 |
| S1 | `run` と終了コード | 出力は `{"results":[…],"results_sha256":"…","schemaVersion":"1"}` と改行。終了コードは、`false` の check が一つでもあれば1（負の対照の check を含む。出力は全部書く）、無ければ0。Node は `process.exit()` を呼ばず、`process.exitCode` を設定する |
| S2 | `select-holdout` の出力 | `{"cases":[…],"schemaVersion":"1"}` と改行。並びは設計の9.4節の表の層の順で、層の中はハッシュの昇順。層の名前は出力に入れない。回転の一件のキーは `alpha, family, label, n, split`、負の対照は `family, label, n, split`。`split` は `holdout` |
| S3 | ラベル | `rot-irr:d=<d>:c=<c>:n=<n>`、`rot-cyc:k=<k>`、`rot-rat:p=<p>:q=<q>:n=<n>`、`iid-fc:n=<n>`。数は十進で0を詰めない |
| S4 | 候補の `alpha` | `rot-irr` は $a=-\lfloor\sqrt d\rfloor/c$ を既約にし、$b=1/c$。`rot-cyc` は $a=\frac1{4k}$、$b=0$、$d=1$、$n=4k$。`rot-rat` は $a=p/q$、$b=0$、$d=1$ |
| S5 | ハッシュと同点 | 入力は `seed_hex + ":" + label` のASCII。同じハッシュなら `label` の昇順。種が小文字の十六進64桁でなければ終了コード2 |
| S6 | 層の不等式 | 整数だけで調べる。$f=\lfloor\sqrt d\rfloor$ は整数の平方根。$400d\ge(c+20f)^2$、$4(n-1)^2d\lessgtr(c+2(n-1)f)^2$、$n^2d\lessgtr(c+nf)^2$。$n$ は4以上の偶数 |
| S7 | `write-artifact`、`check-artifact` | 前の採用案の S2 と同じ。`meta` は実装Aだけが書き、照合の対象にしない |

### 4.2 check が `true` になる条件

「全部の列」は、方法Eで出た長さ $n$ の列の全部を指す。

| 名前 | `true` になる条件 |
| --- | --- |
| `total_probability_is_one` | `enumeration.total_probability` が1 |
| `history_count_matches` | `enumeration.histories` が `closed_forms.histories` に等しい |
| `complement_symmetry` | 全部の列で、補数の列も出ていて、重みが同じ。かつ、$Z_n$ だけで作った区分の全部と、$s^*$ だけで作った区分の全部で、次が表の重みの2倍が区分の重みに等しい |
| `bias_definition_consistent` | 全部の列で、次の五つが成り立つ。$d(h)=-d(0)$（$d(h)$ は、後半の窓から数える）。$0\le s<h$ で $d(s+1)-d(s)=2e_s$。$\sum_{j<s}e_j-\sum_{j\ge s}e_j$ が $d(s)$ に等しい（$0\le s<h$）。$0\le s\le h$ で $d(s)$ と $T$ の偶奇が同じ。$Z_n$ が空でない |
| `arc_rule_matches` | 方法Eの区画（$P_{n+1}$ の区画）の全部について、左端と中点の二つの $\Phi$ で、$0\le s<h$ の全部で、$\mathrm{frac}(\Phi+s\alpha)$ が $A_+$、$A_-$ に入るかで決めた $e_s$ が、その区画の列の $x_{s+h}-x_s$ に等しい |
| `nonzero_bias_determines_history` | $D_n$ が全部0でない列の $D_n$ が、互いに全部違う |
| `zero_histories_are_squares` | 全部の列で、「$D_n$ が全部0」の真偽が、「前半 $x_0..x_{h-1}$ と後半 $x_h..x_{n-1}$ が同じ」の真偽と同じ |
| `zero_probability_closed_form` | `enumeration.zero_probability` が `gap.zero_probability` に等しく、`enumeration.zero_histories` が `gap.long_gaps` に等しく、`gap.long_gaps` が偶数 |
| `class_counts_match` | `enumeration` の `classes_C`、`classes_BC` が、`closed_forms` の同じ名前の値に等しい |
| `gap_condition_matches_bijection` | 「`gap.condition`」「`long_gaps` が0」「`zero_histories` が0」「`classes_C` が `histories` に等しい」の真偽が全部同じ。かつ、「`classes_BC` が `histories` に等しい」の真偽が「`long_gaps` が2以下」と同じ |
| `first_turn_formula` | $(2h-1)\alpha<\frac12$ なら、`gap.long_gaps` が2で、`gap.zero_probability` が $1-(4h-2)\alpha$。そうでなければ、`gap.long_gaps` が0 |
| `rational_full_period_dichotomy` | 「`gap.long_gaps` が0」の真偽が「$q_\alpha\nmid h$」と同じ。かつ、$q_\alpha\mid h$ なら `enumeration.classes_C` が1 |
| `face_risk_closed_form` | `predictors.face.brier` が `closed_forms.face` に等しい |
| `full_history_risk_closed_form` | `predictors.full_history.brier` が `closed_forms.full_history` に等しい |
| `state_risk_equals_full_history` | $R(\mathrm{BC})$ と $R(\mathrm{BVC})$ が $R(\mathrm{full\_history})$ に等しい。`long_gaps` が0なら、$R(\mathrm{C})$ も等しい |
| `strict_over_face_matches_theorem` | 「$R(\mathrm{BC})<R(\mathrm{face})$」の真偽が、「$\mathrm{frac}(h\alpha)\ne0$」の真偽と同じ |
| `strict_over_run_matches_theorem` | 「$R(\mathrm{BC})<R(\mathrm{run})$」の真偽が、「$\mathrm{frac}(1/\beta)\ne0$ かつ $n\ge2\lfloor1/\beta\rfloor+1$」の真偽と同じ |
| `no_predictor_beats_full_history` | `predictors` の全部（`none` を含む）で、riskが $R(\mathrm{full\_history})$ 以上 |
| `coarse_chain_holds` | $R_H\le R(\mathrm{BC})\le R(\mathrm{BZ})\le R(\mathrm{BS})\le R(\mathrm{face})$、$R(\mathrm{BC})\le R(\mathrm{BG})\le R(\mathrm{face})$、$R(\mathrm{BVC})\le R(\mathrm{BC})$、$R(\mathrm{BVC})\le R(\mathrm{BV})\le R(\mathrm{face})$ |
| `future_partition_separates_states` | `horizon` が数である（`"not_found"` なら `false`） |
| `future_laws_brute_force_agrees` | 状態ごとに、$(x_n,\dots,x_{n+L-1})$ の条件付き分布（未来の列と確率の組の集合）を全列挙で求める。$L$ が `horizon` のとき、全ての組で違う。かつ、`horizon` が4以上なら、$L$ がその半分のとき、同じ分布の組が一つ以上ある |
| `cyclic_reproduction` | `histories` が $4k$。$R(\mathrm{face})=\frac{2k-1}{4k^2}$。$R(\mathrm{BZ})$、$R(\mathrm{BS})$、$R(\mathrm{C})$、$R(\mathrm{BC})$、$R(\mathrm{run})$、$R(\mathrm{full\_history})$ が0。$R(\mathrm{BV})=R(\mathrm{face})$ |
| `cyclic_fingerprint_correspondence` | 全部の列で、次が成り立つ。$Z_n$ がちょうど一つの位置。観測した一周期を円環にして、始まり $u=0..4k-1$、長さ $2k$ の窓のうち表が $k$ 個のものが、ちょうど二つ。その二つの $u$ を $2k$ で割った余りが、どちらも $Z_n$ の位置に等しい。$0\le s<h$ で $e_s=1-2x_s$ |
| `all_prefixes_kept` | `atoms` が $2^{n+1}$ |
| `every_bucket_exactly_half` | `predictors` の全部で `all_half` が `true` |
| `every_risk_is_quarter` | `predictors` の全部で `brier` が $\frac14$ |
| `iid_class_counts_match` | `C` の `classes` が $3^h$、`BC` の `classes` が $4\cdot3^{h-1}$ |
| `necklace_bisection_exists` | 全ての二値列で $Z_n$ が空でない。かつ、$T$ が偶数の全ての列で、$d(s)=0$ となる $s$（$0\le s<h$）がある |

### 4.3 `"not_applicable"` になる条件（値による適用）

| 対象 | `"not_applicable"` になる条件 |
| --- | --- |
| `first_turn_formula` | $h\alpha>\frac12$（$h\alpha$ そのものを $\frac12$ と厳密に比べる。小数部分ではない） |
| `rational_full_period_dichotomy` | $d\ge2$、または $h<q_\beta$ |
| `state_risk_equals_full_history`、`strict_over_run_matches_theorem` | `gap.long_gaps` が2より大きい |
| `future_partition_separates_states`。このとき `horizon` は `"not_computed"` | $d\ge2$ かつ $n>160$ |
| `future_laws_brute_force_agrees` | $n>21$、または `horizon` が数でない、または1024より大きい |
| `cyclic_reproduction`、`cyclic_fingerprint_correspondence` | 「$d=1$、$\alpha$ の既約の分子が1、分母が4の倍数、$n$ が分母に等しい」でない。ラベルが `rot-rat` でも、この値なら適用する |

ほかの15個の check と、負の対照の5個は、いつも適用する。

## 5. バイトの照合点

四件とも、`split` は `exploration`。下の各行が、`results` の一件ぶんの正規のJSON（改行なし）である。二つの試作が、同じバイトを出した。$\sqrt5$ を $s$ と書く。

### 5.1 `rot-cyc:k=1`（$\alpha=\frac14$、$n=4$）

SHA-256: `d7bf683302a542ac9b6dd0186231cf431f6f10153af579324e08d299ec1a15e4`（8,826 バイト）

```json
{"ablation":[{"gap":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"name":"C_after_B","strict":true},{"gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"name":"V_after_B","strict":false},{"gap":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"name":"C_after_BV","strict":true},{"gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"name":"V_after_BC","strict":false}],"alpha":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"},"d":"1"},"checks":{"arc_rule_matches":true,"bias_definition_consistent":true,"class_counts_match":true,"coarse_chain_holds":true,"complement_symmetry":true,"cyclic_fingerprint_correspondence":true,"cyclic_reproduction":true,"face_risk_closed_form":true,"first_turn_formula":true,"full_history_risk_closed_form":true,"future_laws_brute_force_agrees":true,"future_partition_separates_states":true,"gap_condition_matches_bijection":true,"history_count_matches":true,"no_predictor_beats_full_history":true,"nonzero_bias_determines_history":true,"rational_full_period_dichotomy":true,"state_risk_equals_full_history":true,"strict_over_face_matches_theorem":true,"strict_over_run_matches_theorem":true,"total_probability_is_one":true,"zero_histories_are_squares":true,"zero_probability_closed_form":true},"closed_forms":{"classes_BC":"4","classes_C":"4","face":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"full_history":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"histories":"4"},"coarse":[{"equals_full":true,"feature":"BZ","gap_over_face":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"gap_to_full":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"strict_over_face":true},{"equals_full":true,"feature":"BS","gap_over_face":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"gap_to_full":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"strict_over_face":true},{"equals_full":true,"feature":"BG","gap_over_face":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"gap_to_full":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"strict_over_face":true}],"comparisons":[{"baseline":"none","gap":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"strict":true},{"baseline":"face","gap":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"strict":true},{"baseline":"count","gap":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"strict":true},{"baseline":"count_face","gap":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"strict":true},{"baseline":"run","gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"strict":false},{"baseline":"markov_1","gap":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"strict":true},{"baseline":"markov_2","gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"strict":false},{"baseline":"markov_3","gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"strict":false},{"baseline":"BV","gap":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"strict":true}],"derived":{"beta":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"eta":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"h":"2","irrational":false,"omega":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"q_beta":"2"},"enumeration":{"classes_BC":"4","classes_C":"4","histories":"4","total_probability":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"zero_histories":"0","zero_probability":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}}},"family":"rotation","gap":{"condition":true,"long_gaps":"0","max_gap":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"points":"4","zero_probability":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}}},"label":"rot-cyc:k=1","minimality":{"horizon":"2"},"n":"4","predictors":{"BC":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"4"},"BG":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"4"},"BS":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"4"},"BV":{"brier":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"classes":"2","table":[{"key":"B=0|c20=1|c21=1","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=1|c20=1|c21=1","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}}]},"BVC":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"4"},"BZ":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"4"},"C":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"4"},"count":{"brier":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"classes":"1","table":[{"key":"c=2","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}}}]},"count_face":{"brier":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"classes":"2","table":[{"key":"c=2|B=0","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"c=2|B=1","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}}]},"face":{"brier":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"classes":"2","table":[{"key":"B=0","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=1","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}}]},"full_history":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"4"},"markov_1":{"brier":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"classes":"2","table":[{"key":"0","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"1","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}}]},"markov_2":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"4","table":[{"key":"00","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"01","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"10","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"11","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}}]},"markov_3":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"4","table":[{"key":"001","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"011","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"100","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"110","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}}]},"none":{"brier":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"classes":"1","table":[{"key":"","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}}}]},"run":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"4","table":[{"key":"B=0|r=1","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=0|r=2","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=1|r=1","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=1|r=2","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}}]}},"split":"exploration","state":{"table":[{"B":"1","D":["-2","0"],"history":"0011","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"B":"0","D":["0","2"],"history":"0110","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"B":"1","D":["0","-2"],"history":"1001","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}},{"B":"0","D":["2","0"],"history":"1100","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}}}],"table_inline":true,"table_sha256":"7518658b5bc28789ac61e3273271a155b3bd57f0d48b3a368986ba2fbefda2c6"}}
```

手で確かめた値: 区切りは $0,\frac14,\frac12,\frac34$ で、列は `0011`、`0110`、`1100`、`1001`（どれも重み $\frac14$）。$D_4$ は順に $(-2,0)$、$(0,2)$、$(2,0)$、$(0,-2)$ で、$Z_4$ は $\{1\}$、$\{0\}$、$\{1\}$、$\{0\}$。次のコインは全部決まる。`horizon` は2（$t=4,5$ の区切りが、四つの格子点の全部になる）。

### 5.2 `rot-rat:p=1:q=6:n=4`（$\alpha=\frac16$、$n=4$）

SHA-256: `e8ef9e28c52d543de0ea6461bcfdaced6fded807f9b56124939cdf485aebecc5`（11,086 バイト）

```json
{"ablation":[{"gap":{"a":{"den":"9","num":"2"},"b":{"den":"1","num":"0"}},"name":"C_after_B","strict":true},{"gap":{"a":{"den":"9","num":"2"},"b":{"den":"1","num":"0"}},"name":"V_after_B","strict":true},{"gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"name":"C_after_BV","strict":false},{"gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"name":"V_after_BC","strict":false}],"alpha":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"},"d":"1"},"checks":{"arc_rule_matches":true,"bias_definition_consistent":true,"class_counts_match":true,"coarse_chain_holds":true,"complement_symmetry":true,"cyclic_fingerprint_correspondence":"not_applicable","cyclic_reproduction":"not_applicable","face_risk_closed_form":true,"first_turn_formula":true,"full_history_risk_closed_form":true,"future_laws_brute_force_agrees":true,"future_partition_separates_states":true,"gap_condition_matches_bijection":true,"history_count_matches":true,"no_predictor_beats_full_history":true,"nonzero_bias_determines_history":true,"rational_full_period_dichotomy":"not_applicable","state_risk_equals_full_history":true,"strict_over_face_matches_theorem":true,"strict_over_run_matches_theorem":true,"total_probability_is_one":true,"zero_histories_are_squares":true,"zero_probability_closed_form":true},"closed_forms":{"classes_BC":"6","classes_C":"6","face":{"a":{"den":"9","num":"2"},"b":{"den":"1","num":"0"}},"full_history":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"histories":"6"},"coarse":[{"equals_full":false,"feature":"BZ","gap_over_face":{"a":{"den":"18","num":"1"},"b":{"den":"1","num":"0"}},"gap_to_full":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}},"strict_over_face":true},{"equals_full":false,"feature":"BS","gap_over_face":{"a":{"den":"18","num":"1"},"b":{"den":"1","num":"0"}},"gap_to_full":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}},"strict_over_face":true},{"equals_full":true,"feature":"BG","gap_over_face":{"a":{"den":"9","num":"2"},"b":{"den":"1","num":"0"}},"gap_to_full":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"strict_over_face":true}],"comparisons":[{"baseline":"none","gap":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"strict":true},{"baseline":"face","gap":{"a":{"den":"9","num":"2"},"b":{"den":"1","num":"0"}},"strict":true},{"baseline":"count","gap":{"a":{"den":"12","num":"1"},"b":{"den":"1","num":"0"}},"strict":true},{"baseline":"count_face","gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"strict":false},{"baseline":"run","gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"strict":false},{"baseline":"markov_1","gap":{"a":{"den":"9","num":"2"},"b":{"den":"1","num":"0"}},"strict":true},{"baseline":"markov_2","gap":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}},"strict":true},{"baseline":"markov_3","gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"strict":false},{"baseline":"BV","gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"strict":false}],"derived":{"beta":{"a":{"den":"3","num":"1"},"b":{"den":"1","num":"0"}},"eta":{"a":{"den":"3","num":"1"},"b":{"den":"1","num":"0"}},"h":"2","irrational":false,"omega":{"a":{"den":"3","num":"1"},"b":{"den":"1","num":"0"}},"q_beta":"3"},"enumeration":{"classes_BC":"6","classes_C":"6","histories":"6","total_probability":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"zero_histories":"0","zero_probability":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}}},"family":"rotation","gap":{"condition":true,"long_gaps":"0","max_gap":{"a":{"den":"3","num":"1"},"b":{"den":"1","num":"0"}},"points":"4","zero_probability":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}}},"label":"rot-rat:p=1:q=6:n=4","minimality":{"horizon":"4"},"n":"4","predictors":{"BC":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"6"},"BG":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"6"},"BS":{"brier":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}},"classes":"4"},"BV":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"6","table":[{"key":"B=0|c20=1|c21=0","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=0|c20=1|c21=1","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=0|c20=2|c21=1","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=1|c20=0|c21=1","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=1|c20=1|c21=1","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=1|c20=1|c21=2","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}}]},"BVC":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"6"},"BZ":{"brier":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}},"classes":"4"},"C":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"6"},"count":{"brier":{"a":{"den":"12","num":"1"},"b":{"den":"1","num":"0"}},"classes":"3","table":[{"key":"c=1","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"3","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"c=2","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"3","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"c=3","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"3","num":"1"},"b":{"den":"1","num":"0"}}}]},"count_face":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"6","table":[{"key":"c=1|B=0","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"c=1|B=1","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"c=2|B=0","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"c=2|B=1","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"c=3|B=0","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"c=3|B=1","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}}]},"face":{"brier":{"a":{"den":"9","num":"2"},"b":{"den":"1","num":"0"}},"classes":"2","table":[{"key":"B=0","p":{"a":{"den":"3","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=1","p":{"a":{"den":"3","num":"2"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}}]},"full_history":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"6"},"markov_1":{"brier":{"a":{"den":"9","num":"2"},"b":{"den":"1","num":"0"}},"classes":"2","table":[{"key":"0","p":{"a":{"den":"3","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"1","p":{"a":{"den":"3","num":"2"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}}]},"markov_2":{"brier":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}},"classes":"4","table":[{"key":"00","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"3","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"01","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"10","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"11","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"3","num":"1"},"b":{"den":"1","num":"0"}}}]},"markov_3":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"6","table":[{"key":"000","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"001","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"011","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"100","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"110","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"111","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}}]},"none":{"brier":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"classes":"1","table":[{"key":"","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}}}]},"run":{"brier":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"classes":"6","table":[{"key":"B=0|r=1","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=0|r=2","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=0|r=3","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=1|r=1","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=1|r=2","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=1|r=3","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}}]}},"split":"exploration","state":{"table":[{"B":"1","D":["-1","-1"],"history":"0001","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"B":"1","D":["-2","0"],"history":"0011","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"B":"1","D":["-1","1"],"history":"0111","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"B":"0","D":["1","-1"],"history":"1000","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"B":"0","D":["2","0"],"history":"1100","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}},{"B":"0","D":["1","1"],"history":"1110","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"6","num":"1"},"b":{"den":"1","num":"0"}}}],"table_inline":true,"table_sha256":"11186c386c12d275ad8b9427534f5140878c51ef0a45ba707348fa6e34ffaa7b"}}
```

手で確かめた値: 列は `0001`、`0011`、`0111`、`1110`、`1100`、`1000`（どれも重み $\frac16$）。$P_2=\{0,\frac13,\frac12,\frac56\}$ で、すき間は $\frac13,\frac16,\frac13,\frac16$、$\eta_2=\frac13$ なので、長いすき間は無い（最初の一周の境目）。$(B,Z_4)$ の区分は4個で、risk は $\frac16$。`horizon` は4（$L=2$ では、区切り $0$ と $\frac12$ がまだ出ず、$[\frac56,1)$ と $[0,\frac16)$ が同じ弧に入る）。`rational_full_period_dichotomy` は、$h=2<q_\beta=3$ なので適用しない。

### 5.3 `rot-alg:d=5:a=3/2:b=-1/2:n=2`（$\alpha=(3-\sqrt5)/2$、$n=2$）

SHA-256: `ac2d1f66f512892894a27a2f9d0eb8d86aa18796631f3d44eea92b2597c3a95b`（9,058 バイト）

```json
{"ablation":[{"gap":{"a":{"den":"4","num":"-29"},"b":{"den":"4","num":"13"}},"name":"C_after_B","strict":true},{"gap":{"a":{"den":"4","num":"-29"},"b":{"den":"4","num":"13"}},"name":"V_after_B","strict":true},{"gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"name":"C_after_BV","strict":false},{"gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"name":"V_after_BC","strict":false}],"alpha":{"a":{"den":"2","num":"3"},"b":{"den":"2","num":"-1"},"d":"5"},"checks":{"arc_rule_matches":true,"bias_definition_consistent":true,"class_counts_match":true,"coarse_chain_holds":true,"complement_symmetry":true,"cyclic_fingerprint_correspondence":"not_applicable","cyclic_reproduction":"not_applicable","face_risk_closed_form":true,"first_turn_formula":true,"full_history_risk_closed_form":true,"future_laws_brute_force_agrees":true,"future_partition_separates_states":true,"gap_condition_matches_bijection":true,"history_count_matches":true,"no_predictor_beats_full_history":true,"nonzero_bias_determines_history":true,"rational_full_period_dichotomy":"not_applicable","state_risk_equals_full_history":true,"strict_over_face_matches_theorem":true,"strict_over_run_matches_theorem":true,"total_probability_is_one":true,"zero_histories_are_squares":true,"zero_probability_closed_form":true},"closed_forms":{"classes_BC":"4","classes_C":"3","face":{"a":{"den":"1","num":"-11"},"b":{"den":"1","num":"5"}},"full_history":{"a":{"den":"4","num":"-15"},"b":{"den":"4","num":"7"}},"histories":"4"},"coarse":[{"equals_full":false,"feature":"BZ","gap_over_face":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"gap_to_full":{"a":{"den":"4","num":"-29"},"b":{"den":"4","num":"13"}},"strict_over_face":false},{"equals_full":false,"feature":"BS","gap_over_face":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"gap_to_full":{"a":{"den":"4","num":"-29"},"b":{"den":"4","num":"13"}},"strict_over_face":false},{"equals_full":true,"feature":"BG","gap_over_face":{"a":{"den":"4","num":"-29"},"b":{"den":"4","num":"13"}},"gap_to_full":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"strict_over_face":true}],"comparisons":[{"baseline":"none","gap":{"a":{"den":"1","num":"4"},"b":{"den":"4","num":"-7"}},"strict":true},{"baseline":"face","gap":{"a":{"den":"4","num":"-29"},"b":{"den":"4","num":"13"}},"strict":true},{"baseline":"count","gap":{"a":{"den":"2","num":"9"},"b":{"den":"1","num":"-2"}},"strict":true},{"baseline":"count_face","gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"strict":false},{"baseline":"run","gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"strict":false},{"baseline":"markov_1","gap":{"a":{"den":"4","num":"-29"},"b":{"den":"4","num":"13"}},"strict":true},{"baseline":"markov_2","gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"strict":false},{"baseline":"BV","gap":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"strict":false}],"derived":{"beta":{"a":{"den":"1","num":"3"},"b":{"den":"1","num":"-1"}},"eta":{"a":{"den":"2","num":"3"},"b":{"den":"2","num":"-1"}},"h":"1","irrational":true,"omega":{"a":{"den":"2","num":"3"},"b":{"den":"2","num":"-1"}},"q_beta":"infinite"},"enumeration":{"classes_BC":"4","classes_C":"3","histories":"4","total_probability":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"zero_histories":"2","zero_probability":{"a":{"den":"1","num":"-2"},"b":{"den":"1","num":"1"}}},"family":"rotation","gap":{"condition":false,"long_gaps":"2","max_gap":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"points":"2","zero_probability":{"a":{"den":"1","num":"-2"},"b":{"den":"1","num":"1"}}},"label":"rot-alg:d=5:a=3/2:b=-1/2:n=2","minimality":{"horizon":"2"},"n":"2","predictors":{"BC":{"brier":{"a":{"den":"4","num":"-15"},"b":{"den":"4","num":"7"}},"classes":"4"},"BG":{"brier":{"a":{"den":"4","num":"-15"},"b":{"den":"4","num":"7"}},"classes":"4"},"BS":{"brier":{"a":{"den":"1","num":"-11"},"b":{"den":"1","num":"5"}},"classes":"2"},"BV":{"brier":{"a":{"den":"4","num":"-15"},"b":{"den":"4","num":"7"}},"classes":"4","table":[{"key":"B=0|c20=0|c21=0","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"1","num":"-1"},"b":{"den":"2","num":"1"}}},{"key":"B=0|c20=1|c21=0","p":{"a":{"den":"4","num":"5"},"b":{"den":"4","num":"-1"}},"w":{"a":{"den":"2","num":"3"},"b":{"den":"2","num":"-1"}}},{"key":"B=1|c20=0|c21=1","p":{"a":{"den":"4","num":"-1"},"b":{"den":"4","num":"1"}},"w":{"a":{"den":"2","num":"3"},"b":{"den":"2","num":"-1"}}},{"key":"B=1|c20=1|c21=1","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"1","num":"-1"},"b":{"den":"2","num":"1"}}}]},"BVC":{"brier":{"a":{"den":"4","num":"-15"},"b":{"den":"4","num":"7"}},"classes":"4"},"BZ":{"brier":{"a":{"den":"1","num":"-11"},"b":{"den":"1","num":"5"}},"classes":"2"},"C":{"brier":{"a":{"den":"4","num":"-17"},"b":{"den":"1","num":"2"}},"classes":"3"},"count":{"brier":{"a":{"den":"4","num":"3"},"b":{"den":"4","num":"-1"}},"classes":"3","table":[{"key":"c=0","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"1","num":"-1"},"b":{"den":"2","num":"1"}}},{"key":"c=1","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"1","num":"3"},"b":{"den":"1","num":"-1"}}},{"key":"c=2","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"1","num":"-1"},"b":{"den":"2","num":"1"}}}]},"count_face":{"brier":{"a":{"den":"4","num":"-15"},"b":{"den":"4","num":"7"}},"classes":"4","table":[{"key":"c=0|B=0","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"1","num":"-1"},"b":{"den":"2","num":"1"}}},{"key":"c=1|B=0","p":{"a":{"den":"4","num":"5"},"b":{"den":"4","num":"-1"}},"w":{"a":{"den":"2","num":"3"},"b":{"den":"2","num":"-1"}}},{"key":"c=1|B=1","p":{"a":{"den":"4","num":"-1"},"b":{"den":"4","num":"1"}},"w":{"a":{"den":"2","num":"3"},"b":{"den":"2","num":"-1"}}},{"key":"c=2|B=1","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"1","num":"-1"},"b":{"den":"2","num":"1"}}}]},"face":{"brier":{"a":{"den":"1","num":"-11"},"b":{"den":"1","num":"5"}},"classes":"2","table":[{"key":"B=0","p":{"a":{"den":"1","num":"3"},"b":{"den":"1","num":"-1"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"B=1","p":{"a":{"den":"1","num":"-2"},"b":{"den":"1","num":"1"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}}]},"full_history":{"brier":{"a":{"den":"4","num":"-15"},"b":{"den":"4","num":"7"}},"classes":"4"},"markov_1":{"brier":{"a":{"den":"1","num":"-11"},"b":{"den":"1","num":"5"}},"classes":"2","table":[{"key":"0","p":{"a":{"den":"1","num":"3"},"b":{"den":"1","num":"-1"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}},{"key":"1","p":{"a":{"den":"1","num":"-2"},"b":{"den":"1","num":"1"}},"w":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}}}]},"markov_2":{"brier":{"a":{"den":"4","num":"-15"},"b":{"den":"4","num":"7"}},"classes":"4","table":[{"key":"00","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"1","num":"-1"},"b":{"den":"2","num":"1"}}},{"key":"01","p":{"a":{"den":"4","num":"-1"},"b":{"den":"4","num":"1"}},"w":{"a":{"den":"2","num":"3"},"b":{"den":"2","num":"-1"}}},{"key":"10","p":{"a":{"den":"4","num":"5"},"b":{"den":"4","num":"-1"}},"w":{"a":{"den":"2","num":"3"},"b":{"den":"2","num":"-1"}}},{"key":"11","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"1","num":"-1"},"b":{"den":"2","num":"1"}}}]},"none":{"brier":{"a":{"den":"4","num":"1"},"b":{"den":"1","num":"0"}},"classes":"1","table":[{"key":"","p":{"a":{"den":"2","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}}}]},"run":{"brier":{"a":{"den":"4","num":"-15"},"b":{"den":"4","num":"7"}},"classes":"4","table":[{"key":"B=0|r=1","p":{"a":{"den":"4","num":"5"},"b":{"den":"4","num":"-1"}},"w":{"a":{"den":"2","num":"3"},"b":{"den":"2","num":"-1"}}},{"key":"B=0|r=2","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"1","num":"-1"},"b":{"den":"2","num":"1"}}},{"key":"B=1|r=1","p":{"a":{"den":"4","num":"-1"},"b":{"den":"4","num":"1"}},"w":{"a":{"den":"2","num":"3"},"b":{"den":"2","num":"-1"}}},{"key":"B=1|r=2","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"1","num":"-1"},"b":{"den":"2","num":"1"}}}]}},"split":"exploration","state":{"table":[{"B":"0","D":["0"],"history":"00","p":{"a":{"den":"1","num":"1"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"1","num":"-1"},"b":{"den":"2","num":"1"}}},{"B":"1","D":["-1"],"history":"01","p":{"a":{"den":"4","num":"-1"},"b":{"den":"4","num":"1"}},"w":{"a":{"den":"2","num":"3"},"b":{"den":"2","num":"-1"}}},{"B":"0","D":["1"],"history":"10","p":{"a":{"den":"4","num":"5"},"b":{"den":"4","num":"-1"}},"w":{"a":{"den":"2","num":"3"},"b":{"den":"2","num":"-1"}}},{"B":"1","D":["0"],"history":"11","p":{"a":{"den":"1","num":"0"},"b":{"den":"1","num":"0"}},"w":{"a":{"den":"1","num":"-1"},"b":{"den":"2","num":"1"}}}],"table_inline":true,"table_sha256":"914bfea21a9be61b0d0949c3c8cdf221c73ec5052b166be46f86356c5acb6a07"}}
```

手で確かめた値: 列は `00`、`01`、`10`、`11` で、重みは $\frac12-\alpha$、$\alpha$、$\alpha$、$\frac12-\alpha$。$D_2=(x_0-x_1)$ なので、`00` と `11` が全部0の列で、確率は $1-2\alpha=-2+s$。$R(\mathrm{C})=-\frac{17}{4}+2s$ は、設計の15節の値と同じで、$R(\mathrm{face})=-11+5s$ より大きい。$R_H(2)=-\frac{15}{4}+\frac74s$。`horizon` は2。

### 5.4 `iid-fc:n=4`

SHA-256: `f420ab68043f3131740f19c923a083a5edcf53dea1f6c61053a8ddb88b98ab43`（1,316 バイト）

```json
{"atoms":"32","checks":{"all_prefixes_kept":true,"every_bucket_exactly_half":true,"every_risk_is_quarter":true,"iid_class_counts_match":true,"necklace_bisection_exists":true},"family":"iid_control","label":"iid-fc:n=4","n":"4","predictors":{"BC":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"12"},"BG":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"12"},"BS":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"4"},"BV":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"12"},"BVC":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"16"},"BZ":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"6"},"C":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"9"},"count":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"5"},"count_face":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"8"},"face":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"2"},"full_history":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"16"},"markov_1":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"2"},"markov_2":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"4"},"markov_3":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"8"},"run":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"8"}},"split":"exploration"}
```

手で確かめた値: `C` は $3^2=9$、`BC` は $4\cdot3=12$。`BZ` は6（$Z_4$ は $\{0\}$、$\{1\}$、$\{0,1\}$ の三通りで、どれも $B$ が二通り）。`BVC` は16（$(c_{2,0},e_0)$ から $(x_0,x_2)$ が決まり、$(c_{2,1},e_1)$ から $(x_1,x_3)$ が決まる）。

### 5.5 四件を並べた `run` の出力

入力は、上の四件をこの順に並べたもの。`results_sha256` は `df7867ac6376b7f0a3ba6c8e9ebaa1bbc9d272158790345d0b4b2d30fa3d54e5`。標準出力の全体（末尾の改行を含む）のSHA-256は `9b2d269a2b31b0123e445172cd81ee1e52bbdb2d64ad3abbaccb01e209fcff8a`、終了コードは0。

### 5.6 読み方に依る項目（値が割れるなら、ここ）

| 項目 | この提案の値 | 割れ得る別の読み |
| --- | --- | --- |
| `horizon` | 2、4、2 | 状態を $P_{n+1}$ の区画と読む。有理数で $q_\alpha$ をそのまま書く |
| `first_turn_formula` | 三件とも `true`（$h\alpha=\frac12,\frac13,\alpha$ で、どれも $\frac12$ 以下） | $h\alpha=\frac12$ を適用の外にする |
| `rational_full_period_dichotomy` | `true`、`"not_applicable"`、`"not_applicable"` | $h>q_\beta$ のときだけ適用する（5.1節は $h=q_\beta=2$） |
| `future_laws_brute_force_agrees` | 三件とも `true` | `horizon` が2のときに適用しない |
| `coarse` の `equals_full` | 5.1節は三つとも `true`。5.2節は `BG` だけ `true`。5.3節は `BG` だけ `true` | 区分の数で決める（この四件では同じ値になる） |
| 負の対照の `classes` | `BZ` 6、`BS` 4、`BG` 12、`BV` 12、`BVC` 16、`count_face` 8、`run` 8 | $Z_n$ に $s=h$ を入れる（区分は変わらない） |

### 5.7 参考: 登録した探索の31件

登録の順に並べた `run` の `results_sha256` は `e3ff8c3ded032f52b2fa15068e8780998866bd43924a282b9d2ad59715358bf4`（二つの試作で同じ。終了コード0、偽の check は無い）。一件ごとのSHA-256は次のとおり。もう一人の提案に同じ値が無ければ、参考の値である。

| 番号 | 条件 | 一件ぶんの SHA-256 |
| ---: | --- | --- |
| 1 | `rot-alg:d=5:a=3/2:b=-1/2:n=2` | `ac2d1f66f512892894a27a2f9d0eb8d86aa18796631f3d44eea92b2597c3a95b` |
| 2 | `rot-alg:d=5:a=3/2:b=-1/2:n=8` | `6e002b2b6539f09860f8d4b0e9fc0c0347010166cbcbe55a844771f55ec43208` |
| 3 | `rot-alg:d=5:a=3/2:b=-1/2:n=10` | `e44868ac844528c61193d5129c6da6db0cc5484c989906fc08df4161995bbd35` |
| 4 | `rot-alg:d=5:a=3/2:b=-1/2:n=16` | `337a21b7216d4005124caf47cbbf3d1d79279c21981746ae9c093d992b07438f` |
| 5 | `rot-alg:d=5:a=3/2:b=-1/2:n=24` | `de0fb8f54317c150ff40451ba2f211e3dce9a8c04ef471e7fe910e3b13d47c5a` |
| 6 | `rot-alg:d=5:a=3/2:b=-1/2:n=64` | `8d72e27ab56e2db4e382d0d9a7af9f654df1c0dc13d7e778c161a382b9c3472c` |
| 7 | `rot-alg:d=2:a=-1:b=1:n=34` | `c6d7a188eee365079a45230f39852a7fdfaa8fc45abd57165561c27df71f9911` |
| 8 | `rot-alg:d=2:a=-1:b=1:n=40` | `f6024d53e8100ebe82e77a546f07a0973eb887a98738c4e49d4913c8d55df972` |
| 9 | `rot-alg:d=2:a=-1:b=1:n=58` | `7b79c8a4c263a32c084d1933edfbeebcd63901bc4ef0a4f7ba5685d3989b8499` |
| 10 | `rot-irr:d=2:c=4:n=18` | `8c1bdcada35a163937f27920d50f2cc70f697ce40019eb0b08c668f66028d045` |
| 11 | `rot-irr:d=2:c=4:n=30` | `a6297e79a4d9d010292bc8bfb613c7614078b7324bb54fe9b12278c93406c29c` |
| 12 | `rot-rat:p=144:q=377:n=8` | `926118e05fd52b4836d95f3167def926cee4ca648aa61c4588b591b1d2063b33` |
| 13 | `rot-rat:p=144:q=377:n=10` | `42333bac5bcfaeafa5b48315c34856dce37f7a95ae5e9b3a206f1e43c4252edc` |
| 14 | `rot-rat:p=144:q=377:n=16` | `80b83261b92ce3b83d9666a468657f2b329c628ead72739289582e56c5fa715f` |
| 15 | `rot-rat:p=144:q=377:n=24` | `f11673e1934d374a39e4f366035527602c728656be326791205921caa55849b9` |
| 16 | `rot-rat:p=144:q=377:n=64` | `7cc86cc9a23aba5635fe0ef9377e04b82c6640326e0c42215599cc14cf872db7` |
| 17 | `rot-cyc:k=1` | `d7bf683302a542ac9b6dd0186231cf431f6f10153af579324e08d299ec1a15e4` |
| 18 | `rot-cyc:k=2` | `ca2cf97ac2f5c65c6086a5112e6596bed0dfef77a6567ae7d23e3718f8e8ff77` |
| 19 | `rot-cyc:k=3` | `6fdd070a1ef04d2c8ef34b924761e6f9aec0a2e2eb58fa0166dfcd3c12ede63f` |
| 20 | `rot-cyc:k=4` | `cdcfcc4d58b37bc61f04fc0285f55698ba846f48e3c8b2e120a13b1960797621` |
| 21 | `rot-cyc:k=5` | `588c2401ad159de9c7ad424539cbb769c808efb52740442a1a76bea6599822a2` |
| 22 | `rot-cyc:k=6` | `55900886ef98494d62e558d8558f68e49c154e216054ca8be22a1622d13e2d41` |
| 23 | `rot-rat:p=1:q=3:n=6` | `017d4e86fb25906716b9c355eb7807e8a6dec72ec8ca711397012ca3144af445` |
| 24 | `rot-rat:p=1:q=4:n=8` | `b12c57ccf6e0382b7f59b887081fc4e13375e335f9a0790085fe63b48463a466` |
| 25 | `rot-rat:p=1:q=8:n=16` | `0b2f2a33558548e6a85c6d123fef5542323595eb6364e7c4803174c643765088` |
| 26 | `rot-rat:p=3:q=8:n=6` | `d11063f7170fb246e2afe7e25f4b7cfc8bd82286d62cdda4df43bc32dcfe9e0a` |
| 27 | `rot-rat:p=3:q=10:n=10` | `07f8a5f0285d8f6898564819fda3467778b507cfa9e1e6734e60bdde35d8daff` |
| 28 | `rot-rat:p=1:q=6:n=4` | `e8ef9e28c52d543de0ea6461bcfdaced6fded807f9b56124939cdf485aebecc5` |
| 29 | `rot-rat:p=311:q=1009:n=6` | `3f057c18b387dd18e101e57672736c7c18f0d67ab9852ef6718fda4c6397941a` |
| 30 | `iid-fc:n=8` | `f72b15ad0beec78238562b3bec9400d462cd3f3925afd4ba64736ba643a3f7fd` |
| 31 | `iid-fc:n=12` | `d07d08c4275b1d7d0e6b37e8ffd863039bc929e87a8fa22167eef9595c352002` |

## 6. 封印の前の照合に使う条件

どれも、登録した91件にも、9.4節の候補にも無い（候補の族の定義と、分数としての値の両方で確かめた）。二つの試作で計算し、下の「通す分岐」のとおりになることと、出力がバイトで同じになることを見た。

### 6.1 終了コード0を期待する11件（`checks/conformance-request.json`）

| 条件 | 封印の後に初めて通る分岐 |
| --- | --- |
| `rot-irr:d=211:c=5:n=400` | 無理数で $n>160$（`horizon` が `"not_computed"`、`future_partition_separates_states` が `"not_applicable"`）。候補の最大と同じ大きさ。$d$ が候補より大きい |
| `rot-irr:d=3:c=2:n=162` | 無理数で、160を超える最初の偶数 |
| `rot-irr:d=3:c=2:n=160` | 無理数で、`horizon` を探す最大の $n$（値は256） |
| `rot-alg:d=5:a=-2:b=1:n=4` | 無理数で、最初の一周の「満たす」側（$(n-1)\alpha>\frac12$ かつ $n\alpha<1$。`fc-irr-first-true` の形） |
| `rot-rat:p=1:q=28:n=28` | ラベルが `rot-rat` の周期ネックレスの条件（$k=7$）。二つの check を、値で適用する |
| `rot-rat:p=1:q=14:n=14` | $p=1$、$n=q$ だが、$q$ が4の倍数でない。周期ネックレスの check を適用しない（`fc-rat-full` に同じ形がある） |
| `rot-rat:p=1:q=5000:n=4` | $n\le21$ で `horizon` が1024より大きい（値は4096）。`future_laws_brute_force_agrees` が `"not_applicable"` |
| `rot-rat:p=1:q=1000:n=4` | $n\le21$ で `horizon` が大きい（値は512）。未来の分布の全列挙を、長い未来で通す |
| `rot-rat:p=149:q=301:n=1204` | 有理数の最大の大きさ（分母が奇数、$n=4q$。特徴は定数） |
| `rot-cyc:k=200` | 周期ネックレスの最大の大きさ（$n=800$） |
| `rot-irr:d=3:c=2:n=36` | 状態の表を出力に入れない最初の $n$（登録した条件は34と40） |

私の試作での `results_sha256` は `a45384e48df8f61736e117b99f8813c6e4f30e55003e0b0dd205333e850874ff`（参考）。時間は、Python の試作で30秒（うち20秒は、2.2節の5の数え方による）、Node の試作で9秒。

負の対照は入れない。候補の $n=18,20$ と登録の $n=16$ のほかに、新しい分岐が無いためである。大きさだけを通したい場合は、`iid-fc:n=22` が使える（8節の時間）。

### 6.2 終了コード1を期待する1件（`checks/conformance-notfound-request.json`）

| 条件 | 通す道 |
| --- | --- |
| `rot-rat:p=1:q=200000:n=4` | `horizon` が `"not_found"`、`future_partition_separates_states` が `false`、`future_laws_brute_force_agrees` が `"not_applicable"`、終了コード1、出力は全部書かれる |

理由: 回転が遅いので、未来の区切りが、隣り合う細い状態の組に届くまでに、およそ10万枚要る。私の試作での `results_sha256` は `6294f77d7da1c3e3cd3a5c63ab2875dccfabb58636a8f254c18797cf0791908b`（参考）。無理数で同じ道を通すなら `rot-alg:d=2:a=-1/200000:b=1/200000:n=4`（同じく `"not_found"`、終了コード1。`069f5d6d9db1011c0f6a472676b3c6870d081d06f4bd0f902b1c200d50f6ebfd`）。

### 6.3 でたらめな種での選び方

`select-holdout` を、種が `0` を64個と、`f` を64個の二通りで実行し、標準出力のバイトを比べる。選ばれた条件は計算しない。私の二つの試作では、標準出力（末尾の改行を含む）のSHA-256が、`0` のとき `0ea8e5085062914015b8368bc43811b65c256e0f5769d073655f902c2eb1722e`、`f` のとき `33cd96ee9b0676a466dfa32d7e9403e8c019fb4d3a8eccac51474f63b5dffed0` で、二つの試作で同じだった（参考。2.3節の異議で候補を除いても、除かれるラベルはこの二通りでは選ばれていないので、値は変わらない）。

## 7. 9.4節の候補の数の数え直し

条件は一件も計算していない。ラベルを作り、層を決める不等式を整数で調べただけである。二つの試作が、別々に数えて一致した。

| 層 | 件数 | 候補の数（設計） | 候補の数（数え直し） |
| --- | ---: | ---: | ---: |
| `fc-irr-first-false` | 2 | 301 | 301 |
| `fc-irr-first-true` | 2 | 484 | 484 |
| `fc-irr-small` | 3 | 10995 | 10995 |
| `fc-irr-medium` | 3 | 18240 | 18240 |
| `fc-irr-large` | 2 | 45600 | 45600 |
| `fc-cyc` | 2 | 91 | 91 |
| `fc-rat-const` | 2 | 20310 | 20310 |
| `fc-rat-full` | 3 | 28427 | 28427 |
| `fc-rat-short` | 2 | 24394 | 24394 |
| `iid-fc` | 1 | 2 | 2 |
| 合計 | 22 | 148844 | 148844 |

- $(d,c)$ の族は380組、有理数の $(p,q)$ は12,197組である。
- 無理数の最初の三つの層は、$n\le64$ の偶数（$n\ge4$）を、重なりも漏れも無く三つに分ける（$301+484+10995=380\times31$）。$\alpha\ge\frac1{20}$ なので、`fc-irr-first-false` は $n\le10$、`fc-irr-first-true` は $n\le18$ に収まる。
- ラベルは148,844個とも相異なる。層どうしで重ならない。
- 登録した91件とは、ラベルでも、回転数と観測の数の組でも、重ならない。同じ回転数で $n$ が違う候補は、2.3節の異議2の五件だけである。
- 偏差帯形の三つの request との重なりは、2.3節の異議1の三件である。
- 登録した入力（`registered-request.json`）の91件は、設計の9.2節の表のとおりである（exploration 31件、validation 60件）。ラベル、`alpha`、`n` の対応に食い違いは無い。
- 層の「命題から決まること」を、不等式から確かめた。`fc-irr-first-false` は $(2h-1)\alpha<\frac12$ なので $\mu_h=2$。`fc-irr-first-true` は $(2h-1)\alpha>\frac12$ かつ $h\alpha<\frac12$ なので $\mu_h=0$。`fc-rat-const` は $q_\alpha\mid h$。`fc-rat-full` は $h\ge q_\beta$ かつ $q_\alpha\nmid h$。`fc-rat-short` は $h<q_\beta$。

## 8. 二つの実装の計算の進め方の分け方と、時間

### 8.1 分け方

定義どおりの進め方は、速い側（Node）が受け持つ。実装Aは、同じ値を与える別の進め方を使い、それぞれについて、小さい条件で定義どおりの計算と一致することを test に入れる。

| 部分 | 実装A（Python） | 実装B（Node） | 分ける理由 |
| --- | --- | --- | --- |
| 列の全列挙（方法E） | 区切りを昇順に進み、越えた区切りに乗るコインを反転させる。最初の区画だけ中点で定義から作る。反転の前の値と、一周して最初の列に戻ることを、実行のたびに確かめる | 全部の区画で、中点から定義 $\mathrm{frac}(\Phi+t\alpha)\ge\frac12$ を評価する | 区切りの並べ方、半開の向き、重なる点の扱いの誤りが、片方にしか入らない |
| 窓の表の数 | 累積和 $S_{s+h}-S_s$ | 窓ごとに足す | 添字の誤り |
| 区切りの集合 $P_h$（方法F） | 定義どおり、$t<h$ の二点ずつ | 二倍の円の点 $\mathrm{frac}(-t\beta)$ を作り、半分にした点と、それに $\frac12$ を足した点 | $\frac12$ の対称性と、点の重なりの数え方 |
| 弧の規則（F2） | $\Phi$ を回して $z_s$ を作り、弧と比べる | 弧のほうを $-s\alpha$ だけ回して、$\Phi$ と比べる | 弧の端と、円周をまたぐ場合の扱い |
| $R_H(n)$ の閉じた式 | もとの円で、F0 の4 | 二倍の円の閾値 $\tau_j=1-\mathrm{frac}(j\beta)$ で、前の定理の R5 の3（$\frac{ab}{a+b}$） | 式の写し誤り |
| 未来の長さ | 4節の M4（開区間に初めて入る時刻） | 4節の M2 と M3（$L$ ごとに定義どおり） | 判定の読み違い |
| 未来の分布の全列挙 | $L$ 枚を一度並べ、半分の長さは切って集計し直す | $L$ と $L/2$ を別々に全列挙する | 集計の誤り |
| 円環の公平な窓（F9） | 始まりを進めるごとに差分で更新する | 窓ごとに足す | 巻きつきの添字 |
| 負の対照 | 列を整数のビットで持つ | 列を文字列で持つ | 特徴の関数の入力の形 |
| 数 | 整数の三つ組 $(p+q\sqrt d)/c$、または `fractions.Fraction` | `BigInt`（割り算が0へ向けて切り捨てることに注意する） | 符号と床関数 |

- 実装Aは、正規のJSONを書く関数で、整数、文字列、真偽、配列、辞書のほかの値（浮動小数点、`None`）を受け取ったら止まるようにする。
- 実装Bは、整数の計算を全部 `BigInt` で行う（入力の分母に上限が無い）。$2^{n+1}$ と $3^h$ も、比べる相手に合わせる。
- 速くするためだけの工夫は、円環の窓の差分の更新だけでよい。

### 8.2 試作で測った時間

この機械（macOS、Python 3.12.15、Node v24.13.0）で、一回ずつ測った壁時計の時間である。試作Pは整数の三つ組、試作Nは正規化つきの `BigInt` で、どちらも速くする工夫をしていない。探索の31件のほかは、どれも登録と候補の外の条件である。

| 条件 | 何の代わりか | 試作P | 試作N |
| --- | --- | ---: | ---: |
| 登録した探索の31件 | — | 0.35秒 | 0.29秒 |
| `rot-irr:d=3:c=2:n=144` | validation の無理数の最大（$n=144$） | 0.20秒 | 0.18秒 |
| `rot-rat:p=30:q=73:n=292` | validation の有理数の最大（$q=71$、$n=284$） | 0.19秒 | 0.15秒 |
| `rot-cyc:k=97` | validation の `rot-cyc:k=96` | 2.7秒 | 0.47秒 |
| `rot-irr:d=211:c=3:n=400` | `fc-irr-large` の最大 | 1.3秒 | 1.0秒 |
| `rot-irr:d=211:c=3:n=160` | `fc-irr-medium` の最大（`horizon` は128） | 0.25秒 | 0.21秒 |
| `rot-alg:d=2:a=-1/200000:b=1/200000:n=160` | $n=160$ で、未来の長さを65536まで探し切る場合 | 0.93秒 | 0.99秒 |
| `rot-rat:p=149:q=301:n=1204` | `fc-rat-const` の最大（$q=299$、$n=1196$） | 4.1秒 | 1.7秒 |
| `rot-rat:p=149:q=301:n=606` | `fc-rat-full` の最大 | 1.6秒 | 0.8秒 |
| `rot-cyc:k=200` | `fc-cyc` の最大（$k=199$） | 24秒（差分の更新なら約3.5秒） | 2.1秒 |
| `rot-rat:p=1:q=2040:n=20` | 未来の分布の全列挙の最大（$n\le21$、$L=1024$） | 0.47秒 | 2.2秒 |
| `iid-fc:n=14` | — | 0.44秒 | 0.16秒 |
| `iid-fc:n=22` | 候補の最大 $n=20$ の4倍の原子 | 110秒（メモリ1.3GB） | 36秒（メモリ1.0GB） |
| 小さい有理数1,725件（$q\le21$、$n\le50$） | — | 7.3秒 | 4.4秒 |

見込み:

- **登録した91件**は、各実装で30秒以内に終わる見込みである。validation の60件は計算していないので、同じ大きさの条件からの見積もりである（無理数25件は一件0.2秒以下、周期ネックレス4件は合わせて4秒以下、有理数30件は一件0.2秒以下、負の対照の $n=16$ は $n=14$ の4倍で2秒ほど）。
- **候補の中で最も重い条件**は、負の対照の $n=20$ である。$n=22$ の実測の4分の1として、Python で30秒、Node で10秒ほど、メモリは300MBほどである。区分ごとに数を辞書で持つ素朴な形で、この大きさである。回転の一件は、どの層でも5秒以内である。
- **未来の長さの探索**は、65536まで探し切っても1秒である。候補の隣の族（$200\le d\le400$ の409組）では、$n=160$ での最大が16384（要った枚数は13,983）、$n=64$ で8192、$n=16$ で4096だった。前の設計の下見（最大16384）と同じ水準である。
- 10分の目安に対して、余裕が大きい。holdoutの22件は、合わせて1分ほどの見込みである。

## 9. test の一覧と、証明に注意が要る箇所

### 9.1 test（二つの実装で、同じ名前の群を持つ）

| 群 | 内容 |
| --- | --- |
| 1 照合点 | 5.1〜5.4節の四件をバイトで再現する。四件を並べた `results_sha256`。採用案が載せれば、探索の31件の `results_sha256` |
| 2 正常系 | 登録した探索の31件で、全部の check が `true` か `"not_applicable"`。`"not_applicable"` の集合が、4.3節の表から値で決めたものと同じ |
| 3 境界 | $h=1$（$n=2$）。$\eta_h=0$（$\frac14$ の $n=8$、$\frac13$ の $n=6$）。$\eta_h=\frac12$（周期ネックレスと、$\frac3{10}$ の $n=10$）。点が重なる条件（$h>q_\beta$）。最初の一周の境目（$\frac16$ の $n=4$）。回転の点が弧の端に乗る有理数。$\mu_h=2$（$\frac38$ の $n=6$）。$\mu_h\ge4$（$(3-\sqrt5)/2$ の $n=10$）。$T$ が奇数の列の $Z_n$（`0001` は $Z=\{0,1\}$）。$n=34$ と $n=36$ の `table_inline` |
| 4 不可能な入力 | 4節の I1〜I6 の全部（$n$ が奇数、0、負、JSONの数値、先頭の0。$\alpha$ が $0$ と $\frac12$。$d=1$ で $b\ne0$。$d=4$、$d=12$。$d=2$ で $b=0$。分母が0と負。`family` が `band`。`features` つき。負の対照の `alpha`。`label` の重複と空。`schemaVersion` が `"2"`）。どれも終了コード2で、標準出力は空。既約でない分数は受け付け、出力の `alpha` は既約。空の `cases` は I7 のとおり |
| 5 数 | 前の採用案の七つの値（符号、床関数、逆数）。加えて、$\mathrm{frac}$ が $[0,1)$ に入ること、$\lfloor1/\beta\rfloor$ と $\mathrm{frac}(1/\beta)$（$\beta=3-\sqrt5$ で1と $-\frac14+\frac14\sqrt5$）、弧の端に等しい点の比較 |
| 6 決定性 | 同じ入力で、出力のバイトが同じ |
| 7 情報の締切 | 特徴の関数が、列だけを引数にとる。$x_n$ を変えても、特徴が変わらない。`gap` の計算に、列挙の結果を渡す引数が無い |
| 8 補題（未来の長さ） | 小さい条件（$n\le14$）で、$L=2,4,8,\dots$ の全部について、M2 の判定と、未来の分布の全列挙の判定が一致する。実装Aは、M4 の進め方と M2 の進め方の値が一致する。値: $\frac14$ の $n=4$ は2、$\frac16$ の $n=4$ は4、$(3-\sqrt5)/2$ の $n=2,8,10,16$ は $2,4,16,16$ |
| 9 終了コード1 | 探す範囲を2にして $\frac16$ の $n=4$ を計算する。`horizon` が `"not_found"`、`future_partition_separates_states` が `false`、`future_laws_brute_force_agrees` が `"not_applicable"`、終了コード1、出力は全部書かれる |
| 10 負の対照 | $n=2,4,6$ で、`C` と `BC` の区分の数が $3,9,27$ と $4,12,36$。特徴に $x_n$ を混ぜた版を test の中で作ると、`every_bucket_exactly_half` が `false` になる |
| 11 証明済みの値 | $k=1..6$ で、$R(\mathrm{face})=\frac{2k-1}{4k^2}$、$Z_n$ が $(k-\phi)\bmod2k$ の一点、`cyclic_*` が `true`。`rot-rat:p=1:q=28:n=28` でも適用される |
| 12 check が形だけでないこと | 閉じた式に別の $\alpha$ を渡すと、`face_risk_closed_form`、`full_history_risk_closed_form`、`zero_probability_closed_form`、`class_counts_match` が `false` になる。弧の規則に、$A_+$ と $A_-$ を入れ替えて渡すと `arc_rule_matches` が `false` になる |
| 13 素朴な再計算 | 有理数 $p/q$ で、$\Phi$ を格子の区画の中点 $\frac{2j+1}{4q}$（$0\le j<2q$）に置き、標準ライブラリの分数だけで、列、$D_n$、全部0の確率、区分の数、riskを作り直して、実装の出力と比べる |
| 14 導き直した値 | 設計の15節の値（$(3-\sqrt5)/2$ の $n=2,10$。$\frac38$ の $n=6$。$\frac{311}{1009}$ の $n=6$。$\frac{144}{377}$ の $n=2,4,16$。$\frac14$ の $n=8$、$\frac18$ の $n=16$）。私の試作でも同じ値だった |
| 15 並び | `count` の表で `c=10` が `c=2` より前。`run` の表で `r=10` が `r=2` より前。状態の表が `history` の昇順 |
| 16 `select-holdout` | 層ごとの候補の数（7節の表。異議を採れば、その後の数）。22件。層の順。登録した91件のラベルと重ならない。種の形が違えば終了コード2。6.3節の二つの値 |

### 9.2 定理の文書で、証明に注意が要る箇所

1. **F0 の1.** 「半円を重ねた共通部分は、空か一つの弧」は、弧が半開で、長さが $\frac12$ 以下であることを使う。同じ列の集合が一つの弧であることから、隣り合わない二つの区画が同じ列を与えないことを言う（区画が二つだけの $k=1$ も確かめる）。
2. **F0 の5.** 2.2節の2。有理数の場合は、連続する $q_\beta$ 個の時刻で格子の全部の点が出る（設計の $q_\alpha$ 個でも正しい）。計算の値もこれと合う（$\alpha=\frac1{800}$、$n=800$ の `horizon` は512で、$q_\beta=400$ 以上の最小の2の冪）。
3. **F2.** 四つの場合分けを全部書く。$\omega_h=\frac12$ で二つの弧が円周を覆うこと、$\omega_h=0$ で空になること、弧が半開であること。
4. **F3.** 手順1で「同じ弧に入る」から $0\le\delta<\eta_h$ を出す所（入れ替えを含む）。手順3で、$\delta<\frac12$ なので、コインが変わる位置が $\frac12$ か $1$ の手前の、長さ $\delta$ の半開の弧に限られること。手順4で、二点の距離が $\delta$ より**狭義に**小さいこと。
5. **F4 の1.** 遠い点の弧が届く所は、近い点の弧が覆っていること。$\eta_h=0$ の場合。$\eta_h=\frac12$ の場合（すき間は $\frac12$ 以下なので、残らない）。
6. **F4 の2.** 残った区間が、$P_{2h}$ の区画そのものであること（その区間は、列 $ww$ を与える $\Phi$ の全体である）。
7. **F5 の2.** 十分でない向きは、F0 の5と、違う分布の混合の議論が要る。$\mu_h$ が偶数であることを使う。
8. **F6.** 1 は、$K$ 歩で一周することと、$G_h$ が $h$ について増えないこと。3 は、「十分大きい $h$」の中での上密度であること。計算で確かめる方法は無い、と分けて書く。
9. **F7 の1.** 「弧が区画を含む」は、すき間の中で全部0でない部分が、ちょうどその弧であること（F4 の1）から出る。$q_\beta\ge2$。$h=1$ の三つの場合。
10. **F7 の3.** 前の定理の R5 の6を、$\mu_h\le2$ のときに $R(B,D_n)=R_H(n)$ で言い換えただけである、と書く。
11. **F9.** 線形の窓が巻きつかないこと。$T=2k$。二つの公平な始まりが $2k$ だけ離れていて、片方だけが $[0,2k)$ に入ること。
12. **六項目.** 3節の足す点（N2 の式が成り立たない条件、三つ組が十分でない $n$）を、設計の4節の材料に加えて載せるかは、Commander が決める。載せない場合も、「機械検証」の節に、探索で見た値として書く。

## 10. リスクと、必要な追加の検証

| リスク | 対応 |
| --- | --- |
| 二つの実装が、同じ決め方の表（4節）を読む。表の読み違いは、一致では見つからない | 照合点は、二人の提案者が別々に導いた値を Commander が比べる。Reviewer の一人に、5.2節か5.3節の一件を、提案を見ずに設計から導き直してもらう |
| 私の二つの試作は、同じ人が書いた。読み方は同じである | 進め方を変えた（2.1節）。コインの決め方、窓の数え方、riskの式、未来の長さの求め方が違う。読み方の独立は、もう一人の提案との照合が受け持つ |
| 候補の三件が、偏差帯形で開封済み | 2.3節の異議1。封印の前に Commander が決める |
| `horizon` が65536までに見つからない候補がある | 隣の族では最大16384だった（8.2節）。候補は計算していないので、起きないとは言えない。holdout で起きれば、設計の9.5節のとおり不合格として記録する。原因は「探す範囲が足りない」であり、命題 F0 の5 の反証ではない |
| 負の対照の $n=20$ で、メモリが足りない | 素朴な形で300MBほど。足りない環境では、区分ごとの数を配列で持つ |
| 定理の文書が封印の対象で、封印の後に誤りが見つかる | 前の二つの定理と同じ扱い（新しい版として封印からやり直す。軽い読み方の訂正は正誤表） |
| 計算では確かめられない命題（F6、F5 の4、F4 の6）が、一致でもholdoutでも確かめられない | Reviewer の独立の導き直しが受け持つ。2.4節の注を採る場合は、その導出も対象に入れる |

**FAIL したときに、何が棄却され、何が棄却されないか。**

| 起きたこと | 棄却されること | 棄却されないこと |
| --- | --- | --- |
| 二つの実装の `results_sha256` が違う | 少なくとも片方の実装が、決め方の表のとおりである、という主張 | 命題 |
| `nonzero_bias_determines_history`、`class_counts_match`、`zero_probability_closed_form`、`gap_condition_matches_bijection` が偽 | 補題（F3）、全部0の事象の式（F4）、同値（F5）のどれか。または、その実装 | 存在公理。前の二つの定理 |
| `strict_over_face_matches_theorem`、`strict_over_run_matches_theorem`、`state_risk_equals_full_history` が偽 | F7 の条件の書き方。または、その実装 | F3〜F5 |
| 層の `gap.condition` が、設計の9.5節の1と違う | F4 の4か5。または、層を決める不等式 | F3 |
| 負の対照の check が偽 | 特徴が $x_n$ を見ていない、という主張（実装の誤りとして扱う） | 命題 |
| `future_partition_separates_states` が偽 | 探す範囲（65536）が、その条件に足りる、という見立て | F0 の5（証明は、有限の $L$ があることだけを言う） |
| 全部が真 | — | 六項目の2と3の判定は、計算では決まらない。真であっても、「統合形を証明済み」は出ない |

必要な追加の検証: (1) Reviewer による照合点一件の導き直し。(2) 2.3節の二つの異議についての Commander の決定。(3) 2.4節の注を命題にする場合は、連分数の等式の原文の行。(4) 3節の「足す点」を定理の文書に載せる場合は、載せる値を実装の出力（`ablation` の `C_after_BV`、`coarse`）から取ること。

## 11. 試作で計算した条件の一覧

計算は、Projectの外の一時の場所で行った。Projectには、この提案のファイルのほかに何も書いていない。浮動小数点は使っていない。全部の計算の前に、条件を値で調べて、登録した validation の60件と、9.4節の候補の族（有理数は $100\le q\le300$ の全部、二次の無理数は $10\le d\le199$ の全部、$k=100..199$ の周期ネックレス、負の対照の $n=16,18,20$）に当たれば止める検査を通した。止まった条件（下の16件）は、計算していない。**以下は、どれも証拠に数えない。**

| 何のために | 条件 | 件数 |
| --- | --- | ---: |
| 照合点 | 5節の四件（`iid-fc:n=4` のほかの三件は、登録した探索の条件） | 4 |
| 登録した探索 | 設計の9.2節の exploration の全部 | 31 |
| 命題の点検（有理数） | 既約分数 $p/q$（$3\le q\le45$、$0<p/q<\frac12$。313個）で $n=2,4,\dots,96$。試作Pで全部の check | 15,024 |
| 命題の点検（無理数） | $\alpha=(\sqrt d-\lfloor\sqrt d\rfloor)/c$（$d\in\{2,3,5,6,7\}$、$c=1..9$ のうち $\alpha<\frac12$ の43個）と、$(3-\sqrt5)/2$、$2-\sqrt3$、$(2-\sqrt2)/4$、$(3-\sqrt7)/2$、$(\sqrt5-2)/4$ で、$n=2,4,\dots,128$。validation に当たる16件は除いた。$(\sqrt5-2)/4$ は、二つのラベルで二度計算している。試作Pで全部の check | 3,056 |
| $\mu_h\ge4$ の条件の再計算 | 上の二行のうち $\mu_h\ge4$ だった条件（$(B,V,D_n)$ と列の全体、`C_after_BV` の比較） | 1,516（再掲） |
| 二つの試作の突き合わせ | 既約分数 $3\le q\le21$ で $n=2,\dots,50$（1,725件）。無理数9個で $n=2,\dots,44$（198件）。どれも上の掃引に含まれる | 1,923（再掲） |
| 時間 | 8.2節の表の条件（`rot-irr:d=211:c=3` の $n=160,400$。`rot-irr:d=3:c=2:n=144`。`rot-rat:p=149:q=301` の $n=606,1204$。`rot-rat:p=30:q=73:n=292`。`rot-cyc:k=97,200`。`rot-alg:d=2:a=-1/200000:b=1/200000:n=160`。`rot-rat:p=1:q=2040:n=20`。`iid-fc:n=14,22`） | 12 |
| 封印の前の照合 | 6.1節の11件、6.2節の2件 | 13 |
| 負の対照の区分の数 | `iid-fc:n=2,4,6,10,14` | 5 |
| 設計の15節の値の確認 | `rot-rat:p=144:q=377:n=2` と `n=4` | 2 |
| 未来の長さだけ（riskも区分の数も見ていない） | $200\le d\le400$ の平方因子を持たない $d$ と $c\in\{2,3,4,5\}$ で $\alpha\ge\frac1{20}$ の409組について、$n=16,64,160$ | 1,227 |
| test の下見 | $\frac16$ の $n=4$ を、探す範囲2で。`iid-fc:n=4` を、特徴に $x_n$ を混ぜた版で。不正な入力24通り | — |
| 条件を計算していないもの | 9.4節の候補のラベルの列挙と、層ごとの数。でたらめな種二つでの選び方（選ばれた条件は計算していない）。偏差帯形の三つの request との、ラベルと値の突き合わせ。登録した91件の、ラベルと `alpha` と `n` の対応の確認 | — |

二つの試作の出力がバイトで同じだったのは、照合点4件、探索31件、突き合わせ1,923件、時間の12件、照合の13件、負の対照の5件、15節の値の2件の、延べ1,990件である。

計算していないもの: 登録した validation の60件。9.4節の候補の条件の全部。偏差帯形と未知回転形の、実装、test、結果のファイルは読んでいない。`./scripts/run-checks.sh` は実行していない（提案の段階では、Projectの検査を走らせない）。
