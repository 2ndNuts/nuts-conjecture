# 提案A — 未知回転形ナッツ定理: 出力の決め方、バイトの照合点、検証の進め方

Date: 2026-11-25 ／ 役割: PROPOSER A ／ task: unknown-rotation-nuts-theorem-20261125

[Design Contract](../design-contract.md)（読んだ版の SHA-256 は `5dff2e30e33b4d0c992b3d746af5c8d3ee05ad5817bdfd36191ddcc12108667d`）の命題、出力の形、check の定義は変えない。この提案は、設計が一つに決めていない所を一つに決め、小さい条件のバイトを示し、設計を独立に点検する。語は[意味対象表 v2](../../../referent-table-unknown-rotation-nuts-theorem-20261125.md)に従う。今回の定理は既存の定理の系であり、固有性と新規性は主張しない。存在公理（ナッツ予想は存在する）は共有するが、この定式化が正しいとは仮定していない。

裏づけに使った計算（以下、試作）は、Projectの外の一時フォルダで、分数だけで行った。Projectには何も残していない。証拠には数えない。計算した条件は10節に全部書く。

## 結論

1. **設計に、変える必要のある誤りは見つからなかった。** 命題 M0〜M12 を定義から導き直し、進め方の違う二つの試作で、探索の条件と、登録にも候補にも無い条件を計算した（2節）。設計への異議は無い。設計を変えない指摘が六つある。そのうち一つは、M12 の1 の定数が2倍ゆるいことである（結論の不等式と check は、そのままで正しい）。
2. **出力の決め方を52箇所で一つに決めた**（3節）。新しく割れ得る所は、`pieces` の数え方、支えの切れ目の入れ方、`horizon` で比べるもの、引き継ぐ決め方 R17 の読み替えである。
3. **照合点の三件**（4節）。SHA-256 は順に `7e993cb95f9774aa2d307d697f53c66c28e7fc0ba17158c034bdbf69e1adc2e2`、`8dc3d52bd1ed2406e9300b36b276b2b12275ae044e7027234b6bae4aa7dd889c`、`15e85a4937fab1236e1c1df1cb34807f13f7462df8c0ac583cbdc09e287dfaa7`。三件を並べた `run` の `results_sha256` は `078ae7d1d77b67209c67b1ba5de5eb046ea6b75bfd57b8f08239b6c03942bfcf`。値は手計算で確かめ、二つの試作でバイトが一致した。
4. **封印の前の照合に使う条件を七件挙げた**（5節）。封印の後に初めて通る分岐（深い `horizon`、内側に分数の無い区間、$n=2$ で全域でない条件、$a=0$ の負の対照、$n=40$ の大きさ、`"not_found"` で終了コード1になる道）を、候補の外の条件で先に通す。
5. **候補の数は、設計と同じだった**（6節）。層ごとに 9、1200、2368、3744、928、928、448、6028、3836、2。区間は548個、ラベルは19491個で、重複は無い。登録した44件とも重ならない。
6. **時間は足りる**（7節）。候補で最も重い条件（全域の族の $n=40$）と同じ大きさの、候補の外の条件で、試作A（Python）が57秒、試作B（Node）が10秒だった。登録した44件は、実装Aで1分半、実装Bで20秒ほどの見込みである。
7. **validation の27件と、9.4節の候補は、一件も計算していない。** validation と候補に出る区間は、全域の族を除いて、どの $n$ でも計算していない（10節）。

## 1. 提案の要約（PROPOSER の必須出力）

```yaml
proposal: >-
  出力の決め方を52箇所で一つに決め（3節）、小さい条件三件のバイト（4節）で二つの実装を縛る。
  計算の進め方は二つで変える（7節）。実装Aは、長方形を帯で切って列を伸ばし、支えの切れ目を定義どおりに判定する。
  実装Bは、直線で分けてから内点で定義 x_t=1{frac(Φ+tα)≥1/2} を評価し、支えの切れ目を凸包で求める。
  命題、出力の形、check の定義は変えない。
referent: >-
  観測するのは x_0..x_{n-1} と、既知の a、b、n。予測するのは次の一回 x_n の条件付き確率。
  全未来の分布は、十分性と最小性（状態を分ける未来の長さ）だけで使う。
  未来の区間のrisk、累積統計、公平な切れ目の位置、回転数そのものの推定の誤差は扱わない。
assumptions:
  - 族の法則（a と b、傾きと最初の位置の一様な選び方）を知っている。予測は真の法則のもとでの条件付き確率である
  - 偶然は傾きと最初の位置だけにある。区間の端は有理数で、計算は分数だけで行う
  - 状態を分ける未来の長さが96以下に収まること（証明ではなく、探索での見立て。9節）
mechanism: >-
  観測した列は、傾きと水位の組を一つの凸な多角形（候補の領域）に絞る。その上の一様分布が、次の一回の確率を決める。
  現在の面、個数、連の長さ、直近 k 個は、この多角形の一部しか持たない。
  改善は全て、過去が未知のパラメータを教えることによる。過去が未来を変える効果は無い。
baseline_delta: >-
  現在の面 B に切れ目の特徴 C を足す（V は足しても変わらない）。列の全体を使う予測と同じriskになり、
  それを上回らない。0.5 の固定値は比べる相手にしない。
evidence_for:
  - Design Contract 3節の命題（導き直して、誤りは見つからなかった。2節）と、literature/claims.md の行
  - 試作で、探索の17件と、登録にも候補にも無い条件（10節）の全てで、check が真か not_applicable（わざと選んだ「見つからない」条件を除く）。証拠には数えない
  - 試作で、Design Contract 15節の「導き直しで得た値」と、試算のメモの二つの表を再現（証拠には数えない）
evidence_against:
  - 列の全体を使う予測との差は0。状態は到達可能な列と一対一で、圧縮ではない（数は n^3 の程度で増える）。V は冗長
  - 全域の族の n≤2 と、全ての区間の n=1 では、現在の面の基準と同点
  - 連の長さの基準と同点になる条件がある（(1/10,1/8)、n=10 で、どちらも 1/18。試作では、ほかの狭い区間でも同点が出た）
  - 独立な公平コインでは、どの特徴を足しても改善は0。四枚を見れば、全域の族は独立なコインと区別できる
  - 六項目の2は部分的、3は条件つき（判断は Reviewer と本人に残る）
test: >-
  登録した44件で、方法Eと方法Fの一致（checks）と、二つの実装の results_sha256 の一致を見る。
  4節の三件は、二つの実装のtestがバイトで再現する。封印の後は、9.4節の22件で同じことを見る。
  合否に使う狭義の比較は、strict_over_face_matches_theorem だけである。
failure_meaning: >-
  check が偽なら、その命題の式か実装のどちらかが誤りである。二つの実装の不一致は、出力の決まりの読み違いか実装の誤りである。
  horizon が not_found なら、探す範囲（96）の見立てが外れただけで、M3（有限の h がある）は棄却されない。
  どの失敗も、ナッツ予想の存在公理の合否ではない（9.3節）。
risks:
  - 漏れ。特徴に x_n が混ざること（負の対照と、情報の締切のtestで見る）
  - 事後選択。封印の前にファイルを変えれば種も変わること（設計9.3節のとおり、記録で補う）
  - 複雑性。多角形の切り方、支えの切れ目の端の扱い、浮動小数点の混入（試作で一度起きた。2.3節の6）
  - 誤読。「証明済み」を統合形の合格と読むこと、全域の族を独立なコインと区別できないと読むこと
  - 二人のCoderが同じ照合点を読むので、照合点の誤りは両方に入ること（9.1節）
```

## 2. 設計の独立の点検

### 2.1 確かめ方

- 導き直し: 族の定義と P0 だけから、M0〜M12 の結論を自分で導いた。設計の「証明の方針」は、導いた後で照らした。
- 計算: 進め方の違う二つの試作を書き、出力のバイトを突き合わせた。試作A（Python）は、$(\alpha,\Phi)$ の長方形を帯で切り、支えの切れ目を定義どおりに判定する。試作B（Node）は、直線で分けてから内点で定義を評価し、支えの切れ目を凸包で求め、分点を漸化式で並べる。7.1節の分け方と同じである。
- 範囲: 10節。探索の17件と、登録にも候補にも無い4063件（照合点の二件を含む）。そのうち、二つの試作の両方で計算した852件（探索の17件を含む）は、全部バイトが一致した。残りは、試作Bだけで計算した。

### 2.2 命題ごとの結果

| 命題 | 導き直しの結果 | 計算で見た範囲（試作。証拠には数えない） |
| --- | --- | --- |
| M0 | 一致。鏡映は、$\psi+j\beta$ が整数でない所（確率1）で成り立つ | $(0,\frac14)$ と $(\frac14,\frac12)$ の $n=10$ で、列の数、`face`、`markov_k`、`BV`、列の全体のriskが同じ。`count`、`count_face`、`run` は違う |
| M1 | 一致。3 の「balanced なら出る」は、$L(\beta)\le\psi<U(\beta)$ からそのまま $w(\beta)>0$ が出る（2.3節の4） | 全域の族の $n\le11$ の全ての二値列で、valid と balanced が一致。全ての条件で、一つの列に部分が一つ、$(B,C)$ が一対一 |
| M2 | 一致。**区間の端が分母の小さい分数に重なっても、式は変わらない。** 数えるのは $(2a,2b)$ の内側の分数だけで、端の分数は、その隣の区切りの間（$n$ 種類）に何も足さない。$q=1$ が出ないのは $(2a,2b)\subset(0,1)$ だからである。内側の分数 $p/q$ をまたぐ列がちょうど $q$ 種類であることには、$w$ が凹であること（両側で正なら、その点でも正）と連続であること（その点で正なら、両側でも正）の両方を使う | 式と全列挙の一致を、全ての条件で確かめた。端が重なる例: $(\frac15,\frac25)$ の $n=6$（端の分母5が $n-1$ 以下）、$(\frac16,\frac13)$、$(\frac14,\frac12)$、$(\frac13,\frac12)$ の $n\le10$。負の対照の $2^n-N_{a,b}(n)$ も一致 |
| M3 | 一致。2 は、未来の列が確率1で過去の列を決めること（傾きは反転の頻度の極限、水位は上限の式、あとは一歩ずつ戻す）から出る。上限の式 $\psi_n=\sup_i\{D_i-(i-1)\beta\}$ は、$D_i=\lfloor\psi_n+(i-1)\beta\rfloor$ から確かめた。3 は、$h$ で分かれれば $h+1$ でも分かれること（周辺分布）を足すと、最小の $h$ が探し方に依らないことまで言える | 全域の族の $n=1..10$ で、状態を分ける未来の長さが $3,3,3,2,2,3,4,5,6,7$（設計15節と同じ）。$n=12$ で9。要る長さの大きさは、2.3節の5 |
| M4 | 一致。折れ点の分母が $n$ まで上がるのは、$\beta-v=0$ と $u=1-\beta$ の解（分母 $n-j$、$j=0$ で $n$）による | 方法Eと台形則の一致を、全ての条件の全ての列で確かめた |
| M5 | 一致。$\int_{(k-1)/k}^1(k\beta-k+1)\,d\beta=\frac1{2k}$。$\kappa_2=\frac{1+4a}{2}$（$a+b=\frac12$）は、$\int_{4a}^{2-4a}g=1-16a^2$ から | `pair_law_closed_form` と `lag_independence_matches_theorem` が全ての条件で真。$(\frac1{41},\frac{39}{82})$ で $\kappa_2=\frac{45}{82}$。全域の族の長さ5で、`01010` が $\frac1{16}$、`00011` が $\frac1{24}$、`00010` が0（設計13節と同じ） |
| M6 | 一致 | 全ての条件で真。全域の族の $n=3..8$ で `markov_3` が $\frac29$ |
| M7 | 一致。4 の $D(a,b)$ は、$a$ についての二階微分が $-16(b+3a)<0$ で凹。$D(0,b)$ と $D(\frac14,b)$ の因数分解も合う。3 の不等式は、$n=1,2$ の全域の族で等号になる | $n=2$ で全域でない691条件の全部で狭義、全域の $n\le2$ と全ての $n=1$ で同点。$(\frac1{10},\frac18)$ で $R_H(5)=\dots=R_H(12)=\frac1{18}$（設計の境界の例と同じ）。3 の上界は、小数で成り立つことを見ただけ |
| M8 | 一致。$\lvert\rho_\ell\rvert\le\frac{1}{4(b-a)\ell}$ は、三角波の原始関数が $[-\frac14,\frac14]$ に収まることから | 二次のモーメントの式が全ての条件で一致。頻度の上界は、小数で成り立つことを見ただけ（$M=1$ で等号） |
| M9〜M11 | 一致（P0 と M1 の4） | 全ての条件で真。負の対照は、全ての区分でちょうど半分 |
| M12 | 1 は、結論は正しいが、定数が2倍ゆるい（2.3節の1）。2 と 3 は一致 | 七つの区間の $n=2..9$ で、差の最大は、中点で $(n-1)(b-a)$ の 0.219 倍（$\frac14$ 以下）、端の点で $\frac12$ 倍（等号が出る） |

10.4節の check の適用の条件に、誤りは見つからなかった。`"not_applicable"` になる組み合わせは、3節の C1 に書く。9.4節の層どうしの重なりは、6節に書く（重なりは無い）。

### 2.3 設計を変えない指摘

1. **M12 の1 の定数.** $w=1-(\max_j\delta_j-\min_j\delta_j)$ で、最大と最小の $\beta$ についての傾きは、どちらも $[0,n-1]$ にある。したがって $w$ の傾きの絶対値は $n-1$ 以下で、$P_\alpha(h)=\frac12w_+(2\alpha)$ の Lipschitz 定数は $n-1$ である（設計の $2(n-1)$ は、$u$ と $v$ を別々に見積もった値）。よって $\lvert P_{a,b}(h)-P_{\alpha_0}(h)\rvert\le\frac12(n-1)(b-a)$、中点なら $\frac14(n-1)(b-a)$ まで言える。設計の不等式（$(n-1)(b-a)$ と $\frac12(n-1)(b-a)$）は正しく、check `point_limit_law_bound` も定義のままでよい。定理の文書に、どちらの定数を書くかを決めればよい。
2. **引き継ぐ決め方 R17 の読み替え.** 前の採用案の R17 は、「`full_history_risk_nonincreasing` と `markov_risk_matches_shorter_history` が使う $R_H(k)$ は閉じた式の値」と決めていた。今回は $R_H(k)$ の閉じた式が無いので、方法Eの `risk_by_length[k]` を使う（3節の C5）。
3. **鏡映で同じになる基準.** 設計10.5節の四つ（列の数、`face`、`markov_k`、`full_history`）に加えて、`BV` のriskも同じになる（奇数の時刻のコインを反転すると、$(B,V)$ の区分が区分ごとに写る）。test に足してよい。
4. **M1 の3 の証明で注意が要る所.** 「等号になる制約が高々一つなので内点がある」という段は要らない。注意が要るのは、Proposition 2.1.17 の「Sturm 列の部分語」から、「下側の力学的な語 $\lfloor\psi+j\beta\rfloor$ の先頭」へ移る段である（8.3節）。
5. **状態を分ける未来の長さを決めるもの.** 設計14節の8は「$\frac{1}{2(b-a)}$ と $n$ の程度」と見ている。試作では、区間の幅だけでは決まらなかった。幅の広い $(\frac{10}{41},\frac{20}{41})$ でも、$n=7,12$ で39になる（端の $2a=\frac{20}{41}$ が $\frac12$ のすぐ隣にある）。$(0,\frac7{41})$ も38になる。候補と同じ形で、分母だけを41と43に替えた区間の全部（502個。候補の外）で $n=2,7,12$ を計算したところ、最大は分母より1小さい値（41で40、43で42）で、見つからない条件は無かった。候補の分母は37以下なので、最大は36前後の見込みで、設計の結論（96で足りる）は変わらない。変わるのは、深くなる条件が、狭い区間に限らないことである。候補で最も狭い区間は幅 $\frac1{74}$ で、二つある（$(\frac9{37},\frac{19}{74})$ と $(\frac{18}{37},\frac12)$）。幅 $\frac1{200}$ の $(\frac{99}{400},\frac{101}{400})$ では、$n\ge4$ で96までに見つからない（5節で、この道を通す条件に使う）。
6. **浮動小数点の混入.** 試作Aで、Python の `max(w, 0) / 2` が、$w$ が負のときに `0 / 2`（float の `0.0`）になり、和が float になって check の一つが偽になった。設計の誤りではなく、試作の書き方の誤りである。実装Aでは、JSONを書く所で、整数と `Fraction` 以外の値を拒むことを勧める（8.1節の群1）。

### 2.4 二通りに読める箇所

どれも、設計の例の値か、引き継ぐ決め方から、一つに決まる。決め方は3節の番号で引く。

| 箇所 | 二つの読み | 決め方 |
| --- | --- | --- |
| `enumeration.pieces` | 長さ $n$ の部分か、次の一回まで伸ばした部分か。何を一つと数えるか | E1。設計の例（$n=3$ で `"8"`）から、長さ $n$ |
| 支えの切れ目 | 「$I$ の正の長さの部分」の $I$ を $(2a,2b)$ で切る前にとるか後にとるか。端の一点で触れる切れ目を入れるか | S2。切った後の $I$。一点で触れるだけなら入れない |
| `state.count` と三つの check | 列の数、$(B,C)$ の種類の数、式の値のどれとどれを比べるか | S5、C3 |
| `minimality.horizon` | コインの列の分布で比べるか、反転の列の分布で比べるか | H1。コインの列。全域の族の $n=1$ では、反転で比べると二つの状態が永久に分かれないが、設計の値は3である |
| `risk_by_length[0]` | 定数 $\frac14$ を置くか、$x_0$ の法則から計算するか | E4。値はどちらでも $\frac14$ |
| $R_H(k)$ を使う check | 閉じた式（R17）か、方法Eか | C5 |
| `closed_forms` のキー | 前の設計のように `markov_k` を入れるか | F1。設計の例の三つだけ |
| 長さ $n$ か $n+1$ か | `one_convex_piece_per_history` などが見る列の長さ | C2 |
| `point_limit_law_bound` の和 | 到達可能な列の上か、全ての二値列の上か | C8。値はどちらでも同じ |
| `selection` の `c` | 最初の位置か、個数か | Q2。最初の位置（$c<n$ のものだけ） |
| 負の対照の `predictors` | `none` を入れるか | Z2。入れない（設計7節の「対象の基準」と、前の採用案の C1） |

### 2.5 設計への異議

無い。命題、出力の形、check の定義、9.4節の候補は、そのままでよい。

## 3. 出力の決め方

Design Contract 10.2〜10.4節で、注意深い二人が違うバイトを出し得る箇所と、その決め方。前の採用案から引き継ぐ決め方（I1〜I5、N1、N3〜N5、R3〜R5、R7、R16、R17、C1、C2、S1〜S3）は、今回のキーに読み替えて、この表に含めた。記号は Design Contract 2節のとおり。表の中の `\|` は、縦棒の一文字を表す。

| 番号 | 割れ得る点 | 決め方 |
| --- | --- | --- |
| I1 | 入力のキー | 全体は `cases` と `schemaVersion`（文字列 `"1"`）だけ。一件は、二つの族とも `family, label, split, a, b, n` の六つ（前の設計の `features` は無い）。`a` と `b` は `num` と `den` だけを持つオブジェクトで、ほかの値は全て文字列。余分なキー、欠けたキー、型の違い、JSONとして読めない入力は終了コード2。`cases` が空の配列なら、`results` は `[]` で終了コード0 |
| I2 | 整数の文字列 | `0` か、先頭が0でない数字の並びに、負のときだけ `-` を付けたもの。`+3`、`03`、`-0`、空白つき、JSONの数値は終了コード2 |
| I3 | `family`、`split`、`label` | `family` は `unknown_rotation` か `iid_control`。`split` は `exploration`、`validation`、`holdout` のどれか。`label` は空でない印字できるASCII（0x20〜0x7E）で、中身は解釈しない（値と合っているかも調べない）。重複は終了コード2 |
| I4 | 分数と範囲 | 分母が1以上でなければ終了コード2。既約に直してから、$0\le a<b\le\frac12$ と $n\ge1$ を厳密な比較で調べ、外れたら終了コード2。出力の `a`、`b` は既約の形 |
| I5 | 検査と出力の順 | 全ての条件を先に検査する。一件でも不正なら、標準出力には何も書かない。`results` の並びは `cases` の並び。大きさの上限は設けない |
| N1 | 正規のJSON | Pythonの `json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True)` と同じバイト。Nodeは、キーを `Object.keys(o).sort()` の順に並べて自分で書く。標準出力は、その後に改行を一つ |
| N2 | 厳密な数 | 全部 `{"den":"…","num":"…"}`（既約、分母は正、0は `{"den":"1","num":"0"}`）。$\mathbb Q(\sqrt d)$ の形は無い |
| N3 | 整数の文字列にする項目 | `n`、`enumeration.histories`、`enumeration.pieces`、`state.count`、`state.expected_count`、`classes`、`closed_forms.state_count`、状態の表の `B` と、`floor`・`ceiling` の中の $j$ と $F_j$、`selection` の `s, c, M`、数のときの `horizon`、`atoms`、`invalid_prefixes` |
| N4 | 分数にする項目 | `a`、`b`、`derived.mean_beta`、`enumeration.total_probability`、状態の表の `beta_lo, beta_hi, p, w`、`risk_by_length` の要素、`brier`、予測の表の `p, w`、`closed_forms.face`、`closed_forms.lag` の要素、`gap`、`second_moment` |
| N5 | ダイジェストの対象 | `table_sha256` は、全部の行を並べた配列の正規のJSON（改行なし）のSHA-256で、`table_inline` に依らない。`results_sha256` は配列 `results`。末尾の改行は、ダイジェストに入れない |
| K1 | `unknown_rotation` の一件のキー | 最上位は `a, b, checks, closed_forms, comparisons, derived, enumeration, family, label, minimality, n, predictors, risk_by_length, selection, split, state` の16個。`derived` は `full_family, mean_beta`（$a+b$）。`enumeration` は `histories, pieces, total_probability`。`state` は `count, expected_count, table, table_inline, table_sha256`。`minimality` は `horizon`。足さず、省かない |
| K2 | `iid_control` の一件のキー | `a, atoms, b, checks, family, invalid_prefixes, label, n, predictors, split` の10個。`predictors` の値は `all_half, brier, classes` |
| E1 | 一つの部分と `pieces` | 一つの部分は、長方形 $[a,b]\times[0,1]$ の中で、$\lfloor2(\Phi+t\alpha)\rfloor$（$t=0..n-1$）の並びが同じ点の集まりで、面積が正のもの。`pieces` は、その数（長さ $n$ まで）。切る順序や、帯で切るか直線で分けるかに依らない |
| E2 | `histories`、`total_probability` | `histories` は、方法Eで確率が正の長さ $n$ の列の数。列の確率は、その列になる部分の面積の和を $b-a$ で割った値。`total_probability` は、その和 |
| E3 | 面積が0の部分 | 捨てる（面積を厳密に0と比べる）。辺を共有する二つの部分は、別の部分である |
| E4 | `risk_by_length` | $R_H(k)=\sum P(h1)P(h0)/P(h)$（和は長さ $k$ の列 $h$。$k=0..n$）。$k=0$ は空の列で、$x_0$ の法則から $\frac14$ になる。全部、方法Eの値 |
| S1 | 傾きの範囲 | $F_j$ は列の反転の数（$F_0=0$）。$\beta_{lo}=\max\bigl(2a,\max_{i<j}\frac{F_j-F_i-1}{j-i}\bigr)$、$\beta_{hi}=\min\bigl(2b,\min_{i<j}\frac{F_j-F_i+1}{j-i}\bigr)$（$0\le i<j\le n-1$）。$\beta_{lo}<\beta_{hi}$ のときだけ valid。$n=1$ は $(2a,2b)$。$w(\beta)>0$ を全ての組について書き下した形で、設計2節の $I$ と同じ集合である |
| S2 | 支えの切れ目 | 切れ目 $j$ の直線 $F_j-j\beta$ が最大になる $\beta$ の範囲は $[\max_{i>j}\frac{F_i-F_j}{i-j},\ \min_{i<j}\frac{F_j-F_i}{j-i}]$（該当する $i$ が無い側は $-\infty$、$+\infty$）。これと $(\beta_{lo},\beta_{hi})$ の重なりの長さが正のとき、かつそのときに限り、$j$ を底の支えに入れる。天井の支えは、範囲 $[\max_{i<j}\frac{F_j-F_i}{j-i},\ \min_{i>j}\frac{F_i-F_j}{i-j}]$ で同じ判定をする。一点で触れるだけの切れ目は入れない。例: $(\frac14,\frac12)$、$n=3$ の列 `001` は $I=(\frac12,1)$ で、切れ目2の範囲 $(-\infty,\frac12]$ は端の一点でしか触れないので、`floor` は `[["0","0"]]` だけになる（全域の族では `[["0","0"],["2","1"]]`）。同じことだが、底の支えは点 $(j,F_j)$ の上側の凸包の頂点、天井の支えは下側の凸包の頂点のうち、範囲が $I$ と正の長さで重なるものである |
| S3 | $C_n$ が同じとは | valid の値は、$(\beta_{lo},\beta_{hi},\text{底の支えの並び},\text{天井の支えの並び})$ の四つ組。四つが全部同じときだけ同じ。invalid は一つの値 |
| S4 | 状態の表の行 | 到達可能な列ごとに一行。キーは `B, beta_hi, beta_lo, ceiling, floor, history, p, w`。`B` は $x_{n-1}$（`"0"` か `"1"`）。`floor` と `ceiling` は `[["j","F_j"],…]` を $j$ の整数としての昇順（天井も $F_j+1$ ではなく $F_j$ を書く）。`p` は $P(x_n=1\mid\text{列})$、`w` は列の確率（どちらも方法E）。行は `history` の文字列の昇順 |
| S5 | `state.count`、`expected_count` | `count` は、到達可能な列の上での $(B,C)$ の種類の数。`expected_count` は M2 の式の値（`closed_forms.state_count` と同じ値） |
| S6 | `table_inline` | $n\le8$ なら `true` で `table` に全部の行、$n>8$ なら `false` で `table` は `[]` |
| P1 | `predictors` のキー | `none, face, count, count_face, run`、`markov_k`（$k\in\{1,2,3,5,8\}$ で $k\le n$）、`BV, BC, BVC, full_history`。最後の三つは `brier` と `classes` だけ。ほかは `brier, classes, table` |
| P2 | 予測の表の行と `key` | 行は `{"key","p","w"}`。重みが正の区分だけを載せ、`key` のバイトの昇順に並べる（数としては並べない。`c=10` は `c=2` より前）。`key` は、`none` が `""`、`face` が `B=<x_{n-1}>`、`count` が `c=<表の数>`、`count_face` が `c=<表の数>\|B=<x_{n-1}>`、`run` が `B=<x_{n-1}>\|r=<連の長さ>`、`markov_k` が $x_{n-k}..x_{n-1}$ を左から書いた文字列、`BV` が `B=<x_{n-1}>\|c20=<c_{2,0}>\|c21=<c_{2,1}>`。数は十進で、0を詰めない |
| P3 | 連の長さ、$V_n$ | 連の長さは、末尾から同じ面が続く個数（$x_{n-1}$ を含めて数える。1以上 $n$ 以下）。$c_{2,0}$ は偶数の時刻、$c_{2,1}$ は奇数の時刻（$t<n$）の表の数。$n=1$ では $c_{2,1}=0$ |
| P4 | `brier`、`classes`、区分 | `brier` は $\sum w\,p(1-p)$（方法Eの重み）。`classes` は重みが正の区分の数。`BC` の区分は $(B,C)$、`BVC` は $(B,c_{2,0},c_{2,1},C)$、`full_history` は列 |
| F1 | `closed_forms` のキー | `state_count`（整数の文字列）、`face`（$(a+b)(1-a-b)$）、`lag`（$\kappa_1,\dots,\kappa_n$ の配列）の三つだけ。`"not_applicable"` になる項目は無い |
| Q1 | `comparisons` | `none, face, count, count_face, run`、`markov_k`（$k$ の昇順）、`BV` の順に、全部を載せる。要素のキーは `baseline, gap, strict`。`gap` は $R(\text{基準})-R(B,C)$（方法Eの値どうし）。`BC, BVC, full_history` は載せない |
| Q2 | `selection` | $s=1..4$、$c=0..s-1$ のうち $c<n$ のものを、$(s,c)$ の整数としての昇順に並べる（$n\ge4$ なら10個、$n=3$ は9個、$n=2$ は7個、$n=1$ は4個）。要素のキーは `M, c, s, second_moment`。`c` は規則の最初の位置。`M` は $\#\{t<n:\ t\equiv c\ (\mathrm{mod}\ s)\}$。`second_moment` は、方法Eの長さ $n$ の列の法則での $E[(S_M-\frac M2)^2]$ |
| H1 | `horizon` で比べるもの | 状態は、長さ $n$ の到達可能な列。状態 $s$ の「続く $h$ 枚の分布」は、長さ $h$ のコインの並び $y$（確率が正のもの）から $P(sy)/P(s)$ への対応（方法E）。反転の列ではなく、コインの列 $(x_n,\dots,x_{n+h-1})$ で比べる |
| H2 | 返す $h$ | $1\le h\le96$ のうち、全ての状態の分布が互いに違う最小の $h$（十進の文字列）。「違う」は、対応が一致しないこと（並びの集合か、どれかの確率が違う。厳密な分数で比べる）。$h$ で全部が違えば $h+1$ でも全部が違うので、探し方（一つずつ、二分）に依らない。範囲に無ければ `"not_found"`。$n>12$ は計算せず、`"not_computed"` |
| C1 | `checks` のキーと適用 | `unknown_rotation` は23個、`iid_control` は5個を、いつも全部出す。`"not_applicable"` になるのは次の場合だけで、ラベルではなく値で決める。`full_family_pairs_and_triples_uniform` と `full_family_baseline_values`: 全域の族でない。`full_family_four_not_independent`: 全域の族でない、または $n<3$。`future_laws_separate_states`: $n>12$。負の対照の `valid_iff_balanced`: 全域の族でない。全域の族とは、既約にした `a` が0、`b` が $\frac12$ のこと。ほかの check は、いつも真偽を出す |
| C2 | check が見る列の長さ | `total_probability_is_one`、`one_convex_piece_per_history`、`complement_symmetry` は長さ $n$ の列。`pair_law_closed_form`、`lag_independence_matches_theorem`、`full_family_four_not_independent` は $x_0..x_n$ の法則（長さ $n+1$ まで）。`full_family_pairs_and_triples_uniform` は $x_0..x_K$（$K=\min(n,12)$）の法則で、全ての二枚と三枚について、全ての並びの確率が $\frac14$、$\frac18$ であること |
| C3 | 数を比べる check | `state_count_matches` は `histories` と `expected_count` の一致。`bc_bijective` は、`state.count` と `histories` の一致と、全ての列で $C$ が valid であること |
| C4 | 方法Eと方法Fを比べる check | `history_probability_matches` と `flip_formula_matches` は、長さ $n$ の到達可能な列の全部で比べる。方法Eの反転の確率は $P(\text{列の後に }x_{n-1}\text{ と違う面})/P(\text{列})$。`pair_law_closed_form` の不等式は、方法Eの値で $\lvert1-2\kappa_\ell\rvert\le\frac{1}{4(b-a)\ell}$ |
| C5 | riskを比べる check | 全部、方法Eの値どうしを比べる。$R_H(k)$ は `risk_by_length[k]`（R17 の読み替え）。`no_predictor_beats_full_history` は `predictors` の全部のキーが対象。`state_risk_equals_full_history` は、`BC`、`BVC`、`full_history` の三つが `risk_by_length[n]` に等しいこと。`full_history_risk_nonincreasing` は $k=0..n-1$（$n=1$ でも $R_H(1)\le R_H(0)$ を調べる）。`strict_over_face_matches_theorem` は `risk_by_length[n]` と `face` の `brier` |
| C6 | `selection_second_moment_matches` | `selection` の全部の要素で、方法Eの平均が $\frac M2$、`second_moment` が $\frac14\sum_{i,j<M}\rho_{s\lvert i-j\rvert}$（$\rho_0=1$、$\rho_\ell=1-2\kappa_\ell$、$\kappa_\ell$ は閉じた式）。全域の族では、加えて $\frac M4$ |
| C7 | `full_family_four_not_independent` | 並びは `0` から始める（`0101…`、長さ $k+1$、$k=1..n$）。符号の積の期待値は、長さ4の列の法則から |
| C8 | `point_limit_law_bound` | 差の不等式も、$\frac12w_+(a+b)$ の和も、長さ $n$ の到達可能な列の上でとる |
| C9 | `future_laws_separate_states` | `horizon` が数なら `true`、`"not_found"` なら `false`（終了コード1）、`"not_computed"` なら `"not_applicable"` |
| Z1 | 負の対照の数え方 | 長さ $n$ の全ての列 $2^n$ 個と、次の一回の2通りを全部数える。`atoms` は数えた原子の数。特徴は、列と `a`、`b` だけから計算する。`invalid_prefixes` は $C_n$ が invalid の列の数 |
| Z2 | 負の対照の `predictors` | `face, count, count_face, run`、`markov_k`（$k\le n$）、`BV, BC, BVC, full_history`。`none` は入れない。`classes` は空でない区分の数。`BC` は $(B,C)$ で、invalid は $B$ ごとに一つの区分。`BVC` は $(B,c_{2,0},c_{2,1},C)$ で、invalid は $(B,V)$ ごとに一つの区分。`all_half` は、その基準の全ての区分で、次が表の原子がちょうど半分であること。`brier` は $\sum(\text{区分の原子の数}/\text{atoms})\,p(1-p)$ |
| Z3 | 負の対照の check | `all_prefixes_kept` は `atoms` が $2^{n+1}$。`every_bucket_exactly_half` は全ての基準の `all_half`。`every_risk_is_quarter` は全ての基準の `brier` が $\frac14$。`invalid_count_matches_formula` は `invalid_prefixes` が $2^n-N_{a,b}(n)$。`valid_iff_balanced` は、$2^n$ 個の全部の列で、valid であることと、反転の列 $f_1..f_{n-1}$ が balanced であること（同じ長さのどの二つの窓でも、1の数の差が1以下。全ての窓を定義どおりに調べる。$n=1$ の空の列は balanced）が一致すること |
| X1 | `run` の出力と終了コード | `{"results":[…],"results_sha256":"…","schemaVersion":"1"}`。0: 全部の check が `true` か `"not_applicable"`。1: `false` がある（出力は全部書く。Nodeは `process.exit()` を呼ばず、`process.exitCode` を設定して終わる）。2: 入力が不正（標準出力は空、標準エラーに一行） |
| X2 | `write-artifact`、`check-artifact` | 前の採用案の S2 と同じ（`{"meta":…,"results":…,"results_sha256":…,"schemaVersion":"1"}` を N1 の形で書く。`meta` は照合の対象外）。`check-artifact` は、計算し直した `results` と `results_sha256` がファイルと一致し、`false` の check が無ければ0、そうでなければ1 |
| L1 | `select-holdout` の出力 | `{"cases":[…],"schemaVersion":"1"}` を N1 の形で書く。一件は `a, b, family, label, n, split`（`split` は `holdout`）で、そのまま `run` の入力になる。種が小文字の十六進64桁でなければ終了コード2 |
| L2 | 候補の区間 | $D\in\{23,29,31,37\}$、$m=\frac{D-1}2$。$1\le i<j\le m$ の $(\frac iD,\frac jD)$ を、$4(j-i)\ge D$ なら `unk-wide`、そうでなくて $8(j-i)\ge D$ なら `unk-mid`、残りを `unk-narrow` に入れる。`unk-edge0` は $(0,\frac jD)$（$1\le j\le m$）、`unk-edgehalf` は $(\frac iD,\frac12)$（$1\le i\le m$）、`unk-sym` は $(\frac iD,\frac{D-2i}{2D})$（$i\ge1$、$4i<D$）。`unk-small` と `iid-unk` は、この六つの層の区間の全部（548個） |
| L3 | ラベルと `family` | `unk:a=<a>:b=<b>:n=<n>`。`iid-unk` と `iid-unk-full` の層は `iid-unk:a=<a>:b=<b>:n=<n>` で、`family` は `iid_control`。ほかの層の `family` は `unknown_rotation`。`<a>`、`<b>` は既約の `p/q`、0は `0`、$\frac12$ は `1/2`。`<n>` は十進 |
| L4 | 選び方と並び | 層ごとに、`sha256(seed_hex + ":" + label)`（ASCII）の十六進の文字列の昇順に並べ、先頭から件数ぶんをとる。同じ値なら `label` の昇順（層の中でラベルは重複しない）。出力は、9.4節の表の層の順（`unk-full`、`unk-wide`、`unk-mid`、`unk-narrow`、`unk-edge0`、`unk-edgehalf`、`unk-sym`、`unk-small`、`iid-unk`、`iid-unk-full`）で、層の中はハッシュの昇順 |
| T1 | `strict` | `gap` が正のときだけ `true`。厳密な比較で決める。0 は `false` |
| T2 | 分点の重なり | $2a$、$2b$ が分母 $n$ 以下の分数に等しいとき、分点は一つに数える（集合にしてから並べる） |
| T3 | 並べ替えの鍵 | `key`、`history`、`label` は文字列のバイトの昇順。`selection` の $(s,c)$ と、支えの $j$ は整数としての昇順。JSONのキーは N1 |

## 4. バイトの照合点

三件とも、Design Contract の定義から手で計算し、進め方の違う二つの試作の出力と照合した。`split` は三件とも `exploration`。下のJSONは、3節の決め方に従った `results` の一件ぶんの正規の形で、一行がそのままバイトである（末尾の改行なし）。

### 4.1 入力

```json
{"cases":[{"a":{"den":"1","num":"0"},"b":{"den":"2","num":"1"},"family":"unknown_rotation","label":"unk:a=0:b=1/2:n=3","n":"3","split":"exploration"},{"a":{"den":"5","num":"1"},"b":{"den":"5","num":"2"},"family":"unknown_rotation","label":"unk:a=1/5:b=2/5:n=3","n":"3","split":"exploration"},{"a":{"den":"1","num":"0"},"b":{"den":"2","num":"1"},"family":"iid_control","label":"iid-unk:a=0:b=1/2:n=3","n":"3","split":"exploration"}],"schemaVersion":"1"}
```

### 4.2 `unk:a=0:b=1/2:n=3`

$\beta$ は $(0,1)$ で一様。反転の列 $f_1f_2$ ごとに候補の領域の面積は $\frac14$ で、列の確率は $\frac14\div(4\cdot\frac12)=\frac18$。

| 反転 | $F_0F_1F_2$ | 領域（$0<\beta<1$） | $I$ | 底の支え | 天井の支え | 次に反転する部分の面積 | 反転の確率 | 列（$B$、$p$） |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 00 | 0,0,0 | $\psi<1-2\beta$ | $(0,\frac12)$ | (0,0) | (2,0) | $\frac1{12}$ | $\frac13$ | `000`（0、$\frac13$）、`111`（1、$\frac23$） |
| 01 | 0,0,1 | $\max(0,1-2\beta)\le\psi<1-\beta$ | $(0,1)$ | (0,0)、(2,1) | (1,0) | $\frac1{12}$ | $\frac13$ | `110`（0、$\frac13$）、`001`（1、$\frac23$） |
| 10 | 0,1,1 | $1-\beta\le\psi<\min(1,2-2\beta)$ | $(0,1)$ | (1,1) | (0,0)、(2,1) | $\frac16$ | $\frac23$ | `100`（0、$\frac23$）、`011`（1、$\frac13$） |
| 11 | 0,1,2 | $\psi\ge2-2\beta$ | $(\frac12,1)$ | (2,2) | (0,0) | $\frac16$ | $\frac23$ | `010`（0、$\frac23$）、`101`（1、$\frac13$） |

- risk: `none`、`face`、`markov_1`、`markov_2` が $\frac14$。`run` が $\frac{17}{72}$。`count`、`count_face`、`markov_3`、`BV`、`BC`、`BVC`、列の全体が $\frac29$。$R_H(0..3)=\frac14,\frac14,\frac14,\frac29$。
- $\kappa_1=\kappa_2=\kappa_3=\frac12$。選んだ $M$ 個の二次のモーメントは $\frac M4$。
- `horizon` は3。$h=1$ では分布が2種類、$h=2$ では6種類（`001` と `100`、`011` と `110` が同じ分布）、$h=3$ で8種類になる。
- check は23個とも `true`。

```json
{"a":{"den":"1","num":"0"},"b":{"den":"2","num":"1"},"checks":{"bc_bijective":true,"complement_symmetry":true,"face_risk_closed_form":true,"flip_formula_matches":true,"full_family_baseline_values":true,"full_family_four_not_independent":true,"full_family_pairs_and_triples_uniform":true,"full_history_risk_nonincreasing":true,"full_history_risk_positive":true,"future_laws_separate_states":true,"history_probability_matches":true,"lag_independence_matches_theorem":true,"markov_risk_matches_shorter_history":true,"no_predictor_beats_full_history":true,"one_convex_piece_per_history":true,"pair_law_closed_form":true,"point_limit_law_bound":true,"selection_second_moment_matches":true,"state_count_matches":true,"state_count_polynomial_bound":true,"state_risk_equals_full_history":true,"strict_over_face_matches_theorem":true,"total_probability_is_one":true},"closed_forms":{"face":{"den":"4","num":"1"},"lag":[{"den":"2","num":"1"},{"den":"2","num":"1"},{"den":"2","num":"1"}],"state_count":"8"},"comparisons":[{"baseline":"none","gap":{"den":"36","num":"1"},"strict":true},{"baseline":"face","gap":{"den":"36","num":"1"},"strict":true},{"baseline":"count","gap":{"den":"1","num":"0"},"strict":false},{"baseline":"count_face","gap":{"den":"1","num":"0"},"strict":false},{"baseline":"run","gap":{"den":"72","num":"1"},"strict":true},{"baseline":"markov_1","gap":{"den":"36","num":"1"},"strict":true},{"baseline":"markov_2","gap":{"den":"36","num":"1"},"strict":true},{"baseline":"markov_3","gap":{"den":"1","num":"0"},"strict":false},{"baseline":"BV","gap":{"den":"1","num":"0"},"strict":false}],"derived":{"full_family":true,"mean_beta":{"den":"2","num":"1"}},"enumeration":{"histories":"8","pieces":"8","total_probability":{"den":"1","num":"1"}},"family":"unknown_rotation","label":"unk:a=0:b=1/2:n=3","minimality":{"horizon":"3"},"n":"3","predictors":{"BC":{"brier":{"den":"9","num":"2"},"classes":"8"},"BV":{"brier":{"den":"9","num":"2"},"classes":"8","table":[{"key":"B=0|c20=0|c21=0","p":{"den":"3","num":"1"},"w":{"den":"8","num":"1"}},{"key":"B=0|c20=0|c21=1","p":{"den":"3","num":"2"},"w":{"den":"8","num":"1"}},{"key":"B=0|c20=1|c21=0","p":{"den":"3","num":"2"},"w":{"den":"8","num":"1"}},{"key":"B=0|c20=1|c21=1","p":{"den":"3","num":"1"},"w":{"den":"8","num":"1"}},{"key":"B=1|c20=1|c21=0","p":{"den":"3","num":"2"},"w":{"den":"8","num":"1"}},{"key":"B=1|c20=1|c21=1","p":{"den":"3","num":"1"},"w":{"den":"8","num":"1"}},{"key":"B=1|c20=2|c21=0","p":{"den":"3","num":"1"},"w":{"den":"8","num":"1"}},{"key":"B=1|c20=2|c21=1","p":{"den":"3","num":"2"},"w":{"den":"8","num":"1"}}]},"BVC":{"brier":{"den":"9","num":"2"},"classes":"8"},"count":{"brier":{"den":"9","num":"2"},"classes":"4","table":[{"key":"c=0","p":{"den":"3","num":"1"},"w":{"den":"8","num":"1"}},{"key":"c=1","p":{"den":"3","num":"2"},"w":{"den":"8","num":"3"}},{"key":"c=2","p":{"den":"3","num":"1"},"w":{"den":"8","num":"3"}},{"key":"c=3","p":{"den":"3","num":"2"},"w":{"den":"8","num":"1"}}]},"count_face":{"brier":{"den":"9","num":"2"},"classes":"6","table":[{"key":"c=0|B=0","p":{"den":"3","num":"1"},"w":{"den":"8","num":"1"}},{"key":"c=1|B=0","p":{"den":"3","num":"2"},"w":{"den":"4","num":"1"}},{"key":"c=1|B=1","p":{"den":"3","num":"2"},"w":{"den":"8","num":"1"}},{"key":"c=2|B=0","p":{"den":"3","num":"1"},"w":{"den":"8","num":"1"}},{"key":"c=2|B=1","p":{"den":"3","num":"1"},"w":{"den":"4","num":"1"}},{"key":"c=3|B=1","p":{"den":"3","num":"2"},"w":{"den":"8","num":"1"}}]},"face":{"brier":{"den":"4","num":"1"},"classes":"2","table":[{"key":"B=0","p":{"den":"2","num":"1"},"w":{"den":"2","num":"1"}},{"key":"B=1","p":{"den":"2","num":"1"},"w":{"den":"2","num":"1"}}]},"full_history":{"brier":{"den":"9","num":"2"},"classes":"8"},"markov_1":{"brier":{"den":"4","num":"1"},"classes":"2","table":[{"key":"0","p":{"den":"2","num":"1"},"w":{"den":"2","num":"1"}},{"key":"1","p":{"den":"2","num":"1"},"w":{"den":"2","num":"1"}}]},"markov_2":{"brier":{"den":"4","num":"1"},"classes":"4","table":[{"key":"00","p":{"den":"2","num":"1"},"w":{"den":"4","num":"1"}},{"key":"01","p":{"den":"2","num":"1"},"w":{"den":"4","num":"1"}},{"key":"10","p":{"den":"2","num":"1"},"w":{"den":"4","num":"1"}},{"key":"11","p":{"den":"2","num":"1"},"w":{"den":"4","num":"1"}}]},"markov_3":{"brier":{"den":"9","num":"2"},"classes":"8","table":[{"key":"000","p":{"den":"3","num":"1"},"w":{"den":"8","num":"1"}},{"key":"001","p":{"den":"3","num":"2"},"w":{"den":"8","num":"1"}},{"key":"010","p":{"den":"3","num":"2"},"w":{"den":"8","num":"1"}},{"key":"011","p":{"den":"3","num":"1"},"w":{"den":"8","num":"1"}},{"key":"100","p":{"den":"3","num":"2"},"w":{"den":"8","num":"1"}},{"key":"101","p":{"den":"3","num":"1"},"w":{"den":"8","num":"1"}},{"key":"110","p":{"den":"3","num":"1"},"w":{"den":"8","num":"1"}},{"key":"111","p":{"den":"3","num":"2"},"w":{"den":"8","num":"1"}}]},"none":{"brier":{"den":"4","num":"1"},"classes":"1","table":[{"key":"","p":{"den":"2","num":"1"},"w":{"den":"1","num":"1"}}]},"run":{"brier":{"den":"72","num":"17"},"classes":"6","table":[{"key":"B=0|r=1","p":{"den":"2","num":"1"},"w":{"den":"4","num":"1"}},{"key":"B=0|r=2","p":{"den":"3","num":"2"},"w":{"den":"8","num":"1"}},{"key":"B=0|r=3","p":{"den":"3","num":"1"},"w":{"den":"8","num":"1"}},{"key":"B=1|r=1","p":{"den":"2","num":"1"},"w":{"den":"4","num":"1"}},{"key":"B=1|r=2","p":{"den":"3","num":"1"},"w":{"den":"8","num":"1"}},{"key":"B=1|r=3","p":{"den":"3","num":"2"},"w":{"den":"8","num":"1"}}]}},"risk_by_length":[{"den":"4","num":"1"},{"den":"4","num":"1"},{"den":"4","num":"1"},{"den":"9","num":"2"}],"selection":[{"M":"3","c":"0","s":"1","second_moment":{"den":"4","num":"3"}},{"M":"2","c":"0","s":"2","second_moment":{"den":"2","num":"1"}},{"M":"1","c":"1","s":"2","second_moment":{"den":"4","num":"1"}},{"M":"1","c":"0","s":"3","second_moment":{"den":"4","num":"1"}},{"M":"1","c":"1","s":"3","second_moment":{"den":"4","num":"1"}},{"M":"1","c":"2","s":"3","second_moment":{"den":"4","num":"1"}},{"M":"1","c":"0","s":"4","second_moment":{"den":"4","num":"1"}},{"M":"1","c":"1","s":"4","second_moment":{"den":"4","num":"1"}},{"M":"1","c":"2","s":"4","second_moment":{"den":"4","num":"1"}}],"split":"exploration","state":{"count":"8","expected_count":"8","table":[{"B":"0","beta_hi":{"den":"2","num":"1"},"beta_lo":{"den":"1","num":"0"},"ceiling":[["2","0"]],"floor":[["0","0"]],"history":"000","p":{"den":"3","num":"1"},"w":{"den":"8","num":"1"}},{"B":"1","beta_hi":{"den":"1","num":"1"},"beta_lo":{"den":"1","num":"0"},"ceiling":[["1","0"]],"floor":[["0","0"],["2","1"]],"history":"001","p":{"den":"3","num":"2"},"w":{"den":"8","num":"1"}},{"B":"0","beta_hi":{"den":"1","num":"1"},"beta_lo":{"den":"2","num":"1"},"ceiling":[["0","0"]],"floor":[["2","2"]],"history":"010","p":{"den":"3","num":"2"},"w":{"den":"8","num":"1"}},{"B":"1","beta_hi":{"den":"1","num":"1"},"beta_lo":{"den":"1","num":"0"},"ceiling":[["0","0"],["2","1"]],"floor":[["1","1"]],"history":"011","p":{"den":"3","num":"1"},"w":{"den":"8","num":"1"}},{"B":"0","beta_hi":{"den":"1","num":"1"},"beta_lo":{"den":"1","num":"0"},"ceiling":[["0","0"],["2","1"]],"floor":[["1","1"]],"history":"100","p":{"den":"3","num":"2"},"w":{"den":"8","num":"1"}},{"B":"1","beta_hi":{"den":"1","num":"1"},"beta_lo":{"den":"2","num":"1"},"ceiling":[["0","0"]],"floor":[["2","2"]],"history":"101","p":{"den":"3","num":"1"},"w":{"den":"8","num":"1"}},{"B":"0","beta_hi":{"den":"1","num":"1"},"beta_lo":{"den":"1","num":"0"},"ceiling":[["1","0"]],"floor":[["0","0"],["2","1"]],"history":"110","p":{"den":"3","num":"1"},"w":{"den":"8","num":"1"}},{"B":"1","beta_hi":{"den":"2","num":"1"},"beta_lo":{"den":"1","num":"0"},"ceiling":[["2","0"]],"floor":[["0","0"]],"history":"111","p":{"den":"3","num":"2"},"w":{"den":"8","num":"1"}}],"table_inline":true,"table_sha256":"abf3c7efc9a7c70e435a1a35008e57b5998a3c3ae812566dbfbd59f0a87d303d"}}
```

この文字列（7829バイト）のSHA-256: `7e993cb95f9774aa2d307d697f53c66c28e7fc0ba17158c034bdbf69e1adc2e2`

### 4.3 `unk:a=1/5:b=2/5:n=3`

$\beta$ は $(\frac25,\frac45)$ で一様。列の確率は、領域の面積を $4(b-a)=\frac45$ で割った値。領域の式と支えは4.2節と同じで、$\beta$ の範囲だけが違う。

| 反転 | $I$ | 領域の面積 | 列の確率 | 次に反転する部分の面積 | 反転の確率 | 列（$B$、$p$） |
| --- | --- | --- | --- | --- | --- | --- |
| 00 | $(\frac25,\frac12)$ | $\frac1{100}$ | $\frac1{80}$ | $\frac1{100}$ | 1 | `000`（0、1）、`111`（1、0） |
| 01 | $(\frac25,\frac45)$ | $\frac3{20}$ | $\frac3{16}$ | $\frac{19}{300}$ | $\frac{19}{45}$ | `110`（0、$\frac{19}{45}$）、`001`（1、$\frac{26}{45}$） |
| 10 | $(\frac25,\frac45)$ | $\frac3{20}$ | $\frac3{16}$ | $\frac7{50}$ | $\frac{14}{15}$ | `100`（0、$\frac{14}{15}$）、`011`（1、$\frac1{15}$） |
| 11 | $(\frac12,\frac45)$ | $\frac9{100}$ | $\frac9{80}$ | $\frac2{75}$ | $\frac8{27}$ | `010`（0、$\frac8{27}$）、`101`（1、$\frac{19}{27}$） |

- 列の数は $2(3+1\cdot\varphi_{a,b}(2))=8$（$(\frac25,\frac45)$ の内側の、分母2の分数は $\frac12$ の一つ）。
- $\kappa_1=\frac35$、$\kappa_2=\frac34$、$\kappa_3=\frac13$。$R(\mathrm{face})=\frac6{25}$。$R_H(0..3)=\frac14,\frac6{25},\frac{21}{128},\frac{131}{810}$（設計15節と同じ）。`count` は $\frac{779}{3510}$、`count_face` は $\frac{2363}{10800}$、`run` は $\frac{787}{4800}$。
- 二次のモーメントは、$(s,c)=(1,0)$ が $\frac14(3+4\rho_1+2\rho_2)=\frac3{10}$（$\rho_1=-\frac15$、$\rho_2=-\frac12$）、$(2,0)$ が $\frac14(2+2\rho_2)=\frac14$、$M=1$ の七つが $\frac14$。
- `horizon` は1。八つの状態の $p$ が全部違う。
- check は、全域の族だけの三つが `"not_applicable"`、残りの20個が `true`。

```json
{"a":{"den":"5","num":"1"},"b":{"den":"5","num":"2"},"checks":{"bc_bijective":true,"complement_symmetry":true,"face_risk_closed_form":true,"flip_formula_matches":true,"full_family_baseline_values":"not_applicable","full_family_four_not_independent":"not_applicable","full_family_pairs_and_triples_uniform":"not_applicable","full_history_risk_nonincreasing":true,"full_history_risk_positive":true,"future_laws_separate_states":true,"history_probability_matches":true,"lag_independence_matches_theorem":true,"markov_risk_matches_shorter_history":true,"no_predictor_beats_full_history":true,"one_convex_piece_per_history":true,"pair_law_closed_form":true,"point_limit_law_bound":true,"selection_second_moment_matches":true,"state_count_matches":true,"state_count_polynomial_bound":true,"state_risk_equals_full_history":true,"strict_over_face_matches_theorem":true,"total_probability_is_one":true},"closed_forms":{"face":{"den":"25","num":"6"},"lag":[{"den":"5","num":"3"},{"den":"4","num":"3"},{"den":"3","num":"1"}],"state_count":"8"},"comparisons":[{"baseline":"none","gap":{"den":"1620","num":"143"},"strict":true},{"baseline":"face","gap":{"den":"4050","num":"317"},"strict":true},{"baseline":"count","gap":{"den":"5265","num":"317"},"strict":true},{"baseline":"count_face","gap":{"den":"32400","num":"1849"},"strict":true},{"baseline":"run","gap":{"den":"129600","num":"289"},"strict":true},{"baseline":"markov_1","gap":{"den":"4050","num":"317"},"strict":true},{"baseline":"markov_2","gap":{"den":"51840","num":"121"},"strict":true},{"baseline":"markov_3","gap":{"den":"1","num":"0"},"strict":false},{"baseline":"BV","gap":{"den":"1","num":"0"},"strict":false}],"derived":{"full_family":false,"mean_beta":{"den":"5","num":"3"}},"enumeration":{"histories":"8","pieces":"8","total_probability":{"den":"1","num":"1"}},"family":"unknown_rotation","label":"unk:a=1/5:b=2/5:n=3","minimality":{"horizon":"1"},"n":"3","predictors":{"BC":{"brier":{"den":"810","num":"131"},"classes":"8"},"BV":{"brier":{"den":"810","num":"131"},"classes":"8","table":[{"key":"B=0|c20=0|c21=0","p":{"den":"1","num":"1"},"w":{"den":"80","num":"1"}},{"key":"B=0|c20=0|c21=1","p":{"den":"27","num":"8"},"w":{"den":"80","num":"9"}},{"key":"B=0|c20=1|c21=0","p":{"den":"15","num":"14"},"w":{"den":"16","num":"3"}},{"key":"B=0|c20=1|c21=1","p":{"den":"45","num":"19"},"w":{"den":"16","num":"3"}},{"key":"B=1|c20=1|c21=0","p":{"den":"45","num":"26"},"w":{"den":"16","num":"3"}},{"key":"B=1|c20=1|c21=1","p":{"den":"15","num":"1"},"w":{"den":"16","num":"3"}},{"key":"B=1|c20=2|c21=0","p":{"den":"27","num":"19"},"w":{"den":"80","num":"9"}},{"key":"B=1|c20=2|c21=1","p":{"den":"1","num":"0"},"w":{"den":"80","num":"1"}}]},"BVC":{"brier":{"den":"810","num":"131"},"classes":"8"},"count":{"brier":{"den":"3510","num":"779"},"classes":"4","table":[{"key":"c=0","p":{"den":"1","num":"1"},"w":{"den":"80","num":"1"}},{"key":"c=1","p":{"den":"117","num":"76"},"w":{"den":"80","num":"39"}},{"key":"c=2","p":{"den":"117","num":"41"},"w":{"den":"80","num":"39"}},{"key":"c=3","p":{"den":"1","num":"0"},"w":{"den":"80","num":"1"}}]},"count_face":{"brier":{"den":"10800","num":"2363"},"classes":"6","table":[{"key":"c=0|B=0","p":{"den":"1","num":"1"},"w":{"den":"80","num":"1"}},{"key":"c=1|B=0","p":{"den":"36","num":"25"},"w":{"den":"10","num":"3"}},{"key":"c=1|B=1","p":{"den":"45","num":"26"},"w":{"den":"16","num":"3"}},{"key":"c=2|B=0","p":{"den":"45","num":"19"},"w":{"den":"16","num":"3"}},{"key":"c=2|B=1","p":{"den":"36","num":"11"},"w":{"den":"10","num":"3"}},{"key":"c=3|B=1","p":{"den":"1","num":"0"},"w":{"den":"80","num":"1"}}]},"face":{"brier":{"den":"25","num":"6"},"classes":"2","table":[{"key":"B=0","p":{"den":"5","num":"3"},"w":{"den":"2","num":"1"}},{"key":"B=1","p":{"den":"5","num":"2"},"w":{"den":"2","num":"1"}}]},"full_history":{"brier":{"den":"810","num":"131"},"classes":"8"},"markov_1":{"brier":{"den":"25","num":"6"},"classes":"2","table":[{"key":"0","p":{"den":"5","num":"3"},"w":{"den":"2","num":"1"}},{"key":"1","p":{"den":"5","num":"2"},"w":{"den":"2","num":"1"}}]},"markov_2":{"brier":{"den":"128","num":"21"},"classes":"4","table":[{"key":"00","p":{"den":"16","num":"15"},"w":{"den":"5","num":"1"}},{"key":"01","p":{"den":"8","num":"5"},"w":{"den":"10","num":"3"}},{"key":"10","p":{"den":"8","num":"3"},"w":{"den":"10","num":"3"}},{"key":"11","p":{"den":"16","num":"1"},"w":{"den":"5","num":"1"}}]},"markov_3":{"brier":{"den":"810","num":"131"},"classes":"8","table":[{"key":"000","p":{"den":"1","num":"1"},"w":{"den":"80","num":"1"}},{"key":"001","p":{"den":"45","num":"26"},"w":{"den":"16","num":"3"}},{"key":"010","p":{"den":"27","num":"8"},"w":{"den":"80","num":"9"}},{"key":"011","p":{"den":"15","num":"1"},"w":{"den":"16","num":"3"}},{"key":"100","p":{"den":"15","num":"14"},"w":{"den":"16","num":"3"}},{"key":"101","p":{"den":"27","num":"19"},"w":{"den":"80","num":"9"}},{"key":"110","p":{"den":"45","num":"19"},"w":{"den":"16","num":"3"}},{"key":"111","p":{"den":"1","num":"0"},"w":{"den":"80","num":"1"}}]},"none":{"brier":{"den":"4","num":"1"},"classes":"1","table":[{"key":"","p":{"den":"2","num":"1"},"w":{"den":"1","num":"1"}}]},"run":{"brier":{"den":"4800","num":"787"},"classes":"6","table":[{"key":"B=0|r=1","p":{"den":"8","num":"3"},"w":{"den":"10","num":"3"}},{"key":"B=0|r=2","p":{"den":"15","num":"14"},"w":{"den":"16","num":"3"}},{"key":"B=0|r=3","p":{"den":"1","num":"1"},"w":{"den":"80","num":"1"}},{"key":"B=1|r=1","p":{"den":"8","num":"5"},"w":{"den":"10","num":"3"}},{"key":"B=1|r=2","p":{"den":"15","num":"1"},"w":{"den":"16","num":"3"}},{"key":"B=1|r=3","p":{"den":"1","num":"0"},"w":{"den":"80","num":"1"}}]}},"risk_by_length":[{"den":"4","num":"1"},{"den":"25","num":"6"},{"den":"128","num":"21"},{"den":"810","num":"131"}],"selection":[{"M":"3","c":"0","s":"1","second_moment":{"den":"10","num":"3"}},{"M":"2","c":"0","s":"2","second_moment":{"den":"4","num":"1"}},{"M":"1","c":"1","s":"2","second_moment":{"den":"4","num":"1"}},{"M":"1","c":"0","s":"3","second_moment":{"den":"4","num":"1"}},{"M":"1","c":"1","s":"3","second_moment":{"den":"4","num":"1"}},{"M":"1","c":"2","s":"3","second_moment":{"den":"4","num":"1"}},{"M":"1","c":"0","s":"4","second_moment":{"den":"4","num":"1"}},{"M":"1","c":"1","s":"4","second_moment":{"den":"4","num":"1"}},{"M":"1","c":"2","s":"4","second_moment":{"den":"4","num":"1"}}],"split":"exploration","state":{"count":"8","expected_count":"8","table":[{"B":"0","beta_hi":{"den":"2","num":"1"},"beta_lo":{"den":"5","num":"2"},"ceiling":[["2","0"]],"floor":[["0","0"]],"history":"000","p":{"den":"1","num":"1"},"w":{"den":"80","num":"1"}},{"B":"1","beta_hi":{"den":"5","num":"4"},"beta_lo":{"den":"5","num":"2"},"ceiling":[["1","0"]],"floor":[["0","0"],["2","1"]],"history":"001","p":{"den":"45","num":"26"},"w":{"den":"16","num":"3"}},{"B":"0","beta_hi":{"den":"5","num":"4"},"beta_lo":{"den":"2","num":"1"},"ceiling":[["0","0"]],"floor":[["2","2"]],"history":"010","p":{"den":"27","num":"8"},"w":{"den":"80","num":"9"}},{"B":"1","beta_hi":{"den":"5","num":"4"},"beta_lo":{"den":"5","num":"2"},"ceiling":[["0","0"],["2","1"]],"floor":[["1","1"]],"history":"011","p":{"den":"15","num":"1"},"w":{"den":"16","num":"3"}},{"B":"0","beta_hi":{"den":"5","num":"4"},"beta_lo":{"den":"5","num":"2"},"ceiling":[["0","0"],["2","1"]],"floor":[["1","1"]],"history":"100","p":{"den":"15","num":"14"},"w":{"den":"16","num":"3"}},{"B":"1","beta_hi":{"den":"5","num":"4"},"beta_lo":{"den":"2","num":"1"},"ceiling":[["0","0"]],"floor":[["2","2"]],"history":"101","p":{"den":"27","num":"19"},"w":{"den":"80","num":"9"}},{"B":"0","beta_hi":{"den":"5","num":"4"},"beta_lo":{"den":"5","num":"2"},"ceiling":[["1","0"]],"floor":[["0","0"],["2","1"]],"history":"110","p":{"den":"45","num":"19"},"w":{"den":"16","num":"3"}},{"B":"1","beta_hi":{"den":"2","num":"1"},"beta_lo":{"den":"5","num":"2"},"ceiling":[["2","0"]],"floor":[["0","0"]],"history":"111","p":{"den":"1","num":"0"},"w":{"den":"80","num":"1"}}],"table_inline":true,"table_sha256":"7202f9d6b5e019d8baf835169d91a8bfe7b0751fafdfc74113e6d7620b793205"}}
```

この文字列（8045バイト）のSHA-256: `8dc3d52bd1ed2406e9300b36b276b2b12275ae044e7027234b6bae4aa7dd889c`

### 4.4 `iid-unk:a=0:b=1/2:n=3`

原子は $2^4=16$ 個。長さ3の列は8個とも valid（反転の列は長さ2で、どれも balanced）。区分の数は、`face` 2、`count` 4、`count_face` 6、`run` 6、`markov_1` 2、`markov_2` 4、`markov_3` 8、`BV` 8、`BC` 8、`BVC` 8、`full_history` 8。check は5個とも `true`。

```json
{"a":{"den":"1","num":"0"},"atoms":"16","b":{"den":"2","num":"1"},"checks":{"all_prefixes_kept":true,"every_bucket_exactly_half":true,"every_risk_is_quarter":true,"invalid_count_matches_formula":true,"valid_iff_balanced":true},"family":"iid_control","invalid_prefixes":"0","label":"iid-unk:a=0:b=1/2:n=3","n":"3","predictors":{"BC":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"8"},"BV":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"8"},"BVC":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"8"},"count":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"4"},"count_face":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"6"},"face":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"2"},"full_history":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"8"},"markov_1":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"2"},"markov_2":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"4"},"markov_3":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"8"},"run":{"all_half":true,"brier":{"den":"4","num":"1"},"classes":"6"}},"split":"exploration"}
```

この文字列（1130バイト）のSHA-256: `15e85a4937fab1236e1c1df1cb34807f13f7462df8c0ac583cbdc09e287dfaa7`

### 4.5 三件をこの順に並べた入力に対する `run`

- `results_sha256`: `078ae7d1d77b67209c67b1ba5de5eb046ea6b75bfd57b8f08239b6c03942bfcf`
- 標準出力の全体（`{"results":[4.2,4.3,4.4],"results_sha256":"…","schemaVersion":"1"}` と末尾の改行。17125バイト）のSHA-256: `a0827677456eff7d261c8b463a9ba0d9a0c071907f479dd90bafe6912462165b`
- 終了コードは0。

### 4.6 値ではなく、決め方に依る項目

確率、risk、列の数、`horizon` の値は、手計算と二つの試作が一致しており、不確かな項目は無い。次の項目は、3節の決め方が変われば変わる。もう一つの提案とバイトが割れた場合は、ここから調べるとよい。

- `enumeration.pieces`（E1）、`state.count`（S5）、`table_sha256` の対象（N5）。
- `floor` と `ceiling` に入れる切れ目（S2）。4.2節の `001` の `ceiling` が `[["1","0"]]` だけであること（切れ目0と2は、$I=(0,1)$ の端の一点で触れるだけ）は、設計10.3節の例と合う。区間の端が $(0,1)$ の内側の分数に重なる場合（$(\frac14,\frac12)$、$n=3$ など）は、三件には出ないので、8.2節に四件目の値を置いた。
- `closed_forms` のキーの集合（F1）、`comparisons` に `none` と `BV` を入れて `full_history` を入れないこと（Q1）、`selection` の要素の数（Q2）。
- `horizon` をコインの列で比べること（H1）。4.3節の値1は、反転の列で比べると変わる。
- 負の対照に `none` を入れないこと（Z2）。

## 5. 封印の前の照合に使う条件

七件を提案する。どれも、登録した44件にも、9.4節の候補にも無い（分母が 41、82、400、1000 の区間）。二つの試作で計算し、バイトが一致した。`split` は `exploration` とした。Commanderは、二つの実装の出力のバイトを比べる。右端のSHA-256は、試作の出力の一件ぶんの値で、参考である（採用する決め方が3節と違えば変わる）。終了コードが違うので、入力を二つに分ける。

入力A（六件。終了コード0を期待する）:

```json
{"cases":[{"a":{"den":"41","num":"10"},"b":{"den":"41","num":"20"},"family":"unknown_rotation","label":"unk:a=10/41:b=20/41:n=12","n":"12","split":"exploration"},{"a":{"den":"41","num":"1"},"b":{"den":"41","num":"2"},"family":"unknown_rotation","label":"unk:a=1/41:b=2/41:n=5","n":"5","split":"exploration"},{"a":{"den":"41","num":"1"},"b":{"den":"82","num":"39"},"family":"unknown_rotation","label":"unk:a=1/41:b=39/82:n=2","n":"2","split":"exploration"},{"a":{"den":"1","num":"0"},"b":{"den":"41","num":"3"},"family":"iid_control","label":"iid-unk:a=0:b=3/41:n=7","n":"7","split":"exploration"},{"a":{"den":"1000","num":"1"},"b":{"den":"1000","num":"499"},"family":"unknown_rotation","label":"unk:a=1/1000:b=499/1000:n=40","n":"40","split":"exploration"},{"a":{"den":"1000","num":"1"},"b":{"den":"1000","num":"499"},"family":"iid_control","label":"iid-unk:a=1/1000:b=499/1000:n=15","n":"15","split":"exploration"}],"schemaVersion":"1"}
```

入力B（一件。終了コード1を期待する）:

```json
{"cases":[{"a":{"den":"400","num":"99"},"b":{"den":"400","num":"101"},"family":"unknown_rotation","label":"unk:a=99/400:b=101/400:n=4","n":"4","split":"exploration"}],"schemaVersion":"1"}
```

| 条件 | 封印の後に初めて通る分岐 | 試作の値 | 一件ぶんのSHA-256（参考） |
| --- | --- | --- | --- |
| `unk:a=10/41:b=20/41:n=12` | 未来の長さを深く探す道を、幅の広い区間で通す。候補の `unk-small` には、端が $\frac12$ のすぐ隣にある区間（$(\frac9{37},\frac j{37})$ など。$2a=\frac{18}{37}$）があり、登録した探索の条件（最大9）より深くなる見込みである。実装Bの二分は、長さ76まで伸ばす | 200列、`horizon` 39。試作Aで13秒、試作Bで9秒 | `a00ee5a368b4e9ff97a4681f40095c8e53dc8fee41f547b09977ce816d2c61de` |
| `unk:a=1/41:b=2/41:n=5` | 分母 $n-1$ 以下の分数を内側に一つも含まない区間（列の数が $2n$）。登録した全域でない条件は $n\ge6$ で、`unk-small` は $n\ge2$ | 10列、全部の列で $I=(\frac2{41},\frac4{41})$、`horizon` 9 | `5852a8f8a2e118bc6bb0e42662a8021e3b7440c73d5fa8aa7116543716b14557` |
| `unk:a=1/41:b=39/82:n=2` | $n=2$ で全域でない条件（`strict_over_face_matches_theorem` の「$n=2$ で全域でない」の側。登録の $n=2$ は全域だけ）。$a+b=\frac12$ で `face` が $\frac14$ のまま、差がごく小さい厳密な比較になる。分母が $2D$ の `b` | 4列、$R_H(2)=\frac{1665}{6724}<\frac14$、`horizon` 2 | `5a577fd45d5c939ecf25f7a009243509c350fe20f5c9ccbc678169c2be2df8fa` |
| `iid-unk:a=0:b=3/41:n=7` | 負の対照で、$a=0$ かつ $b<\frac12$ の区間（登録の負の対照には無い）。$n<8$ で `markov_8` が無いキーの集合（登録の負の対照は $n\ge8$、`iid-unk` は $n\ge6$） | invalid 114、`BC` 16、`BVC` 42 | `223abf28224230e477dc3390ddc5d45c72a843c0fc21e69d71f201e7db8589c2` |
| `unk:a=1/1000:b=499/1000:n=40` | 大きさ。候補で最も重い全域の族の $n=40$ と同じ程度（登録の最大は $n=34$）。桁の多い分数の出力 | 12980列。試作Aで57秒、試作Bで10秒 | `e69495a14fe10278e3b420f54cb51cc6681277f0b81c962e5b97b79d1f50b01f` |
| `iid-unk:a=1/1000:b=499/1000:n=15` | 大きさ。`iid-unk-full` の $n=15$ と同じ（登録の最大は $n=13$） | 原子 65536、invalid 32076 | `bab3097193de65dfa9a3dfbc17651d633ebe979cdaa088b9b6bfb54a5257fb49` |
| `unk:a=99/400:b=101/400:n=4`（入力B） | `horizon` が `"not_found"` になる道。96まで探し切り、`future_laws_separate_states` が `false`、終了コード1で、出力は全部書く。holdoutで見立てが外れた場合に通る道である | 12列、`"not_found"`。試作Aで1.3秒 | `effb0251bcb94187c8e27efc8be10904244c014de36da82d338d2bda94da1a7e` |

- 入力Aの `results_sha256`（試作。参考）: `5eefb034160dcc036cc853ba03be6afa4aa040dc6a0bbe7ed43eccd4f85157d1`。深い `horizon` を狭い区間でも通したい場合は、`unk:a=10/41:b=21/82:n=12`（44列、`horizon` 40、試作Aで0.4秒）を足せる。
- 選び方の照合: `select-holdout` を、でたらめな種（`0` を64個、`f` を64個）で二つの実装に実行させ、出力のバイトを比べる。選ばれた条件は計算しない。試作（二通りに書いた）の出力のSHA-256（末尾の改行なし）は、`0` の種が `8fe10e405a1cc24ce6643567feddc4e1ebb61b349e01d35c0fb890bf3e7427ad`（3191バイト）、`f` の種が `034586ca237f455f866ea6fe9294a7e936ef26ad6ddc570750596fd963845365`（3187バイト）だった。
- 登録した44件のうち、探索の17件を登録の順に並べた入力の `results_sha256` は、試作では `6d12ed04751c1ac9424ba4ad02af88fe8cd1087d039dd805851e7da7196ef159` だった（参考）。

## 6. 9.4節の候補の数の数え直し

条件は計算していない。ラベルを二通りに書いて並べ（Python と Node）、数とバイトが一致した。

| 層 | 区間の数（$D=23,29,31,37$ の順） | $n$ の数 | 候補の数 | 設計 |
| --- | --- | ---: | ---: | ---: |
| `unk-full` | 1 | 9 | 9 | 9 |
| `unk-wide` | 15+21+28+36=100 | 12 | 1200 | 1200 |
| `unk-mid` | 21+34+38+55=148 | 16 | 2368 | 2368 |
| `unk-narrow` | 19+36+39+62=156 | 24 | 3744 | 3744 |
| `unk-edge0` | 11+14+15+18=58 | 16 | 928 | 928 |
| `unk-edgehalf` | 11+14+15+18=58 | 16 | 928 | 928 |
| `unk-sym` | 5+7+7+9=28 | 16 | 448 | 448 |
| `unk-small` | 548 | 11 | 6028 | 6028 |
| `iid-unk` | 548 | 7 | 3836 | 3836 |
| `iid-unk-full` | 1 | 2 | 2 | 2 |

- 区間の総数は $100+148+156+58+58+28=548$ で、設計と同じ。件数の合計は22。
- 数え方: $m=\frac{D-1}2$ は $11,14,15,18$。差 $d=j-i$ の組は $m-d$ 個ある。`unk-wide` は $d\ge\lceil D/4\rceil$（$6,8,8,10$ 以上）、`unk-narrow` は $d<D/8$（$2,3,3,4$ 以下）、`unk-mid` はその間。三つを合わせると $\binom m2$ の和 $55+91+105+153=404$ になる。`unk-sym` は $i\le5,7,7,9$。
- ラベルは全部で19491個で、重複は無い。層どうしで区間が重ならない理由は次のとおり。$D$ は素数なので、$\frac iD$ は既約で、$D$ が違えば分数も違う。`unk-wide`、`unk-mid`、`unk-narrow` は $d$ の条件が排他的。`unk-edge0` は $a=0$、`unk-edgehalf` は $b=\frac12$ で、ほかの層は $0<a$、$b<\frac12$。`unk-sym` の $b=\frac{D-2i}{2D}$ は分母が $2D$ で（$D-2i$ は奇数で、$D$ と互いに素）、$\frac jD$ の形にならない。`unk-small` は $n\le12$、ほかの `unk` の層は $n\ge13$。負の対照はラベルの頭が違う。
- 登録した44件と同じラベルは無い。登録した13個の区間と同じ区間も無い。鏡映 $(\frac12-b,\frac12-a)$ で写した区間が、登録の区間やほかの候補になることも無い（`unk-sym` の28個は、鏡映で自分自身に写る）。
- 全域の族の候補（`unk-full` の $n$ と、`iid-unk-full` の $n=14,15$）は、登録した $n$（`unk` は $1..8,12,16,30,34$、負の対照は $8,12,13$）と重ならない。
- ハッシュの並べ方は3節の L4。でたらめな種での出力のSHA-256は5節に書いた。
- 候補で最も狭い区間は幅 $\frac1{74}$ で、$(\frac9{37},\frac{19}{74})$（`unk-sym`）と $(\frac{18}{37},\frac12)$（`unk-edgehalf`）の二つである。

## 7. 二つの実装の進め方と、時間

### 7.1 分け方

同じ誤りが両方に入りにくいように、部分ごとに、片方を定義に近い進め方、もう片方を別の進め方にする。出力の決まり（3節）は同じである。試作A、試作Bは、この分け方で書いた。

| 部分 | 実装A（Python。Coder A） | 実装B（Node。Coder B） |
| --- | --- | --- |
| 方法E: 列を一枚伸ばす | 帯で切る（設計8節の書き方）。部分ごとに、頂点での $2(\Phi+t\alpha)$ の最小と最大から、重なる帯 $[m,m+1]$ だけを選び、半平面二つで切る。コインは $m$ の偶奇 | 直線で分ける。部分を、直線 $2(\Phi+t\alpha)=m$（最小と最大の間にある整数 $m$）で分け、分けた部分ごとに、内点（頂点の平均）で定義 $x_t=\mathbf 1\{\mathrm{frac}(\Phi+t\alpha)\ge\frac12\}$ をそのまま評価する。帯の番号の偶奇は使わない |
| 方法E: 状態を分ける未来の長さ | $h=1$ から一つずつ伸ばし、初めて全部が違う $h$ を返す | $h=1,2,4,\dots,64,96$ と倍に伸ばし、初めて全部が違った所から二分する（$h$ で違えば $h+1$ でも違うことを使う） |
| 特徴 $C_n$: 支えの切れ目 | 定義どおり（3節の S2 の範囲の重なり） | 点 $(j,F_j)$ の上側と下側の凸包の頂点と、隣の辺の傾きから |
| 方法F1: 状態の数 | 式のとおり（$\varphi_{a,b}(q)$ は、分子を全部試して数える） | 証明の形（分母 $n-1$ 以下の内側の分数を Farey 列の漸化式で並べ、$(m+1)n-\sum q_k$ の2倍） |
| 方法F2: 分点 | 分母ごとに分子を並べ、集合にしてから並べ替える | Farey 列の漸化式 |
| 方法F3: $\kappa_\ell$ | 原始関数の式 | $[2a\ell,2b\ell]$ を整数の点で区切り、区間ごとに台形で足す |
| 数 | `fractions.Fraction` | `BigInt` の組 |

- 定義そのものではない進め方には、小さい条件で定義どおりの計算と一致することを、test に入れる（8.1節の群15）。実装Aは「重なる帯だけを試す」と「値が0の区間を飛ばす台形則」、実装Bは「凸包」「二分」「漸化式」である。試作では、どれも一致した。
- 速くするためだけの工夫は、二つだけ要る。一つは、帯（または直線）を、部分の頂点での最小と最大から選ぶこと。全部の $m=0..t+1$ を試すと、試す帯の数が $t$ に比例して増える（$n=40$ の最後の一枚で42本。選べば2本前後で済む）。もう一つは、台形則で、列の傾きの範囲 $[\beta_{lo},\beta_{hi}]$ の外の分点を飛ばすこと（設計8節が認めている。範囲の外では被積分関数が0で、$\beta_{lo}$ と $\beta_{hi}$ は必ず分点である）。飛ばさないと、試作Aの $n=16$ で、台形則だけで0.2秒が3.3秒になった。
- `full_family_pairs_and_triples_uniform` は、$x_0..x_K$ の法則（長さ $K+1\le13$ の列）から数える。長さ $n+1$ の列の全部から数えると、遅くなるだけで値は同じである。
- 実装Bの二分は、幅の広い区間では、要る長さの2倍近くまで伸ばしてから戻る。全域の族の $n=12$ では長さ28までで、試作Bで0.6秒。7.2節の最も重い形では長さ76までで、9秒。10分の目安に対しては問題にならない。気になる場合は、実装Bも一つずつ探してよい（どちらの探し方でも同じ値になることは、test の群15で確かめる）。

### 7.2 実測

試作のまま（上の二つのほかに、速くする工夫は無い）。Python 3.12.15、Node v24.13.0、この作業の計算機（Apple M2 Pro）。条件は、最後の行を除いて、登録にも候補にも無い。どの条件でも、二つの試作のバイトが一致した。

| 条件 | 何の代わりか | 列の数 | 試作A（Python） | 試作B（Node） |
| --- | --- | ---: | ---: | ---: |
| `unk` $(\frac1{1000},\frac{499}{1000})$、$n=40$ | 候補で最も重い条件（全域の族の $n=40$） | 12980 | 57秒 | 10秒 |
| 同、$n=32$ | 登録で最も重い条件（全域の族の $n=30,34$） | 6652 | 21秒 | 3.7秒 |
| 同、$n=24$ | — | 2812 | 5.8秒 | 1.1秒 |
| `unk` $(0,\frac{20}{41})$、$n=28$ | `unk-edge0` の上限 | 4456 | 11秒 | 1.6秒 |
| `unk` $(\frac1{41},\frac12)$、$n=28$ | `unk-edgehalf` の上限 | 4400 | 11秒 | 1.6秒 |
| `unk` $(\frac1{41},\frac{20}{41})$、$n=24$ | `unk-wide` の上限 | 2800 | 5.7秒 | 1.1秒 |
| `unk` $(\frac5{41},\frac9{41})$、$n=28$ | `unk-mid` の上限 | 950 | 2.4秒 | 0.4秒 |
| `unk` $(\frac1{41},\frac2{41})$、$n=36$ | `unk-narrow` の上限 | 634 | 2.4秒 | 0.5秒 |
| `unk` $(\frac{10}{41},\frac{21}{82})$、$n=28$ | `unk-sym` の上限 | 108 | 0.3秒 | 0.1秒 |
| `unk` $(\frac{10}{41},\frac{21}{82})$ と $(0,\frac1{82})$、$n=12$ | `unk-small` で未来の長さが深い場合（どちらも `horizon` 40） | 44、24 | 0.4秒、0.2秒 | 0.2秒 |
| `unk` $(\frac{10}{41},\frac{20}{41})$、$n=12$ | `unk-small` で、幅が広く、未来の長さが深い場合（`horizon` 39。この層で最も重い形） | 200 | 13秒 | 9秒 |
| `unk` $(\frac{99}{400},\frac{101}{400})$、$n=4$ | 96まで探し切る場合（狭い区間） | 12 | 1.3秒 | 0.3秒 |
| `iid-unk` $(\frac1{1000},\frac{499}{1000})$、$n=15$ | `iid-unk-full` の $n=15$ | $2^{15}$ | 5.9秒 | 0.6秒 |
| `iid-unk` 同、$n=13$ | 登録の負の対照の $n=13$ | $2^{13}$ | 1.2秒 | 0.2秒 |
| 登録した探索の17件（合わせて） | — | — | 3.4秒 | 0.8秒 |

試作Aの $n=40$ の内訳は、全列挙が11秒、特徴と表が40秒（支えの切れ目を、列ごとに $n^2$ 回の分数の比較で求めている）、台形則が8秒である。$(\frac{10}{41},\frac{20}{41})$ の13秒は、ほぼ全部が未来の長さの探索（長さ51までの全列挙）で、試作Bの9秒は、二分のために長さ76まで伸ばす分である。

### 7.3 見込み

- 登録した44件: 実装Aで1分半ほど、実装Bで20秒ほど。重いのは全域の族の $n=30$ と $n=34$ で、合わせて試作Aの45秒ほどに当たる。validationの条件そのものは計算していないので、同じ大きさの条件からの見積もりである。
- holdoutの22件: 最も重い組み合わせ（`unk-full` が $n=39,40$、ほかの層が上限の $n$、`unk-small` の三件が上の最も重い形）でも、実装Aで5分以内、実装Bで2分以内。
- 設計が引き継ぐ目安（各実装で10分以内）に収まる。速くする工夫を足す必要は無い。
- 状態を分ける未来の長さは、候補の $n\le12$ で、最大36前後の見込みである（2.3節の5）。96まで探し切る場合の時間は、区間の幅で大きく違う。狭い区間では1秒ほどで終わる。幅の広い区間で96まで見つからない場合（候補では起きない見込み）は、長さ108までの全列挙になり、実装Aで数分かかる。

## 8. test の一覧と、証明で注意が要る箇所

### 8.1 test

二つの実装で、同じ群の名前を使う。実装Bのtestは、実装Aの成果物を読まない。

| 群 | 内容 |
| --- | --- |
| 1 数 | 分数の既約化、負の数の床と天井（$\lfloor-\frac72\rfloor=-4$）、桁の多い整数。実装Bは、`BigInt` の割り算（0へ向けて切り捨てる）を床に直す関数。実装Aは、JSONを書く関数が、整数と `Fraction` 以外（float）を受け取ると失敗すること |
| 2 正規のJSON | キーの順（`B`、`beta_hi`、`beta_lo`、`ceiling`、`floor`、`history`、`p`、`w`。`BC`、`BV`、`BVC`、`count`。`M`、`c`、`s`、`second_moment`）、空の `key`、末尾の改行、ダイジェスト |
| 3 照合点 | 4節の三件のバイトとSHA-256、`table_sha256`、三件を並べた `results_sha256` |
| 4 正常系 | 探索の条件の一部で、check が全て `true` か `"not_applicable"`。8.2節の値 |
| 5 境界 | $n=1$（$I=(2a,2b)$、支えは切れ目0だけ、`selection` は4個）、$n=2$、$n=3$。$a=0$。$b=\frac12$。全域の族。$a+b=\frac12$ で全域でない区間（$(\frac15,\frac3{10})$）。内側に分数を含まない狭い区間（$(\frac1{41},\frac2{41})$、$n=5$）。端が分数に重なる区間（$(\frac16,\frac13)$ は $2a=\frac13$）。支えが $I$ の端の一点で触れる例（$(\frac14,\frac12)$、$n=3$）。$n=9$（`table` が `[]` で、`table_sha256` は全部の行）。$n=13$（`horizon` が `"not_computed"`） |
| 6 不可能な入力 | $a<0$、$b>\frac12$、$a=b$、$a>b$、$n$ が `0`、`-1`、`03`、JSONの数値。分母が `0`、`-2`。知らない `family`、知らない `split`、空の `label`、`label` の重複、余分なキー（`features`）、欠けたキー、`schemaVersion` が `"2"`。どれも終了コード2で、標準出力は空。既約でない分数（$\frac2{10}$、$\frac4{10}$）は受け付け、出力は既約 |
| 7 決定性 | 同じ入力で二回実行し、バイトが同じ |
| 8 情報の締切 | 特徴の関数の引数が、列と `a`、`b` だけであること。同じ列に違う $x_n$ を続けても、特徴が同じであること |
| 9 方法Eと方法Fの素朴な再計算 | testの中に、本体の部品を使わない短い計算を書く: $(\beta,\psi)$ の平面で、制約 $F_j\le\psi+j\beta<F_j+1$ を一本ずつ足して反転の列を伸ばす（設計15節の二通り目の計算）。$n\le6$ で、列の確率と次の反転の確率が、本体の方法E、方法Fと一致すること |
| 10 鏡映 | $(a,b)$ と $(\frac12-b,\frac12-a)$ で、列の数、`face`、`markov_k`、`BV`、`full_history` のriskと `risk_by_length` が同じ。$(0,\frac14)$ と $(\frac14,\frac12)$ の $n=10$ では、`count`、`count_face`、`run` は違う |
| 11 負の対照 | 設計7節。特徴に $x_n$ を混ぜた版をtestの中で作ると、`every_bucket_exactly_half` が `false` になる。8.2節の数 |
| 12 check が形だけでないこと | 閉じた式に別の $(a,b)$ を渡すと、`state_count_matches`、`history_probability_matches`、`flip_formula_matches`、`face_risk_closed_form`、`pair_law_closed_form` が `false` になる |
| 13 `select-holdout` | 層ごとの候補の数と件数（6節）、区間548、ラベル19491で重複なし。同じ種で二回実行してバイトが同じ。出力が `run` の入力の検査を通ること（計算はしない） |
| 14 コマンド | 終了コード0、1（$(\frac{99}{400},\frac{101}{400})$、$n=4$。出力は全部書かれる）、2。実装Aは `check-artifact` |
| 15 進め方の照合 | 実装A: 重なる帯だけを試す版と、$m=0..t+1$ を全部試す版。値が0の区間を飛ばす台形則と、飛ばさない台形則。実装B: 凸包の支えと、定義どおりの支え。二分で探した `horizon` と、一つずつ探した `horizon`。漸化式の分点と、分母ごとに並べた分点 |
| 16 未来の長さ | 全域の族の $n=3$ で、分布の種類が $h=1,2,3$ の順に 2、6、8。8.2節の `horizon` の値 |

### 8.2 期待値に使える値

試作の値である。Coderは、導き直したうえで、test の期待値に使ってよい。どれも、探索の条件か、登録にも候補にも無い条件である。

| 条件 | 値 |
| --- | --- |
| 全域の族、`unk` | 列の数は $n=1..10$ で $2,4,8,16,28,48,72,108,152,208$、$n=12$ で356、$n=16$ で836。`horizon` は $n=1..10$ で $3,3,3,2,2,3,4,5,6,7$、$n=12$ で9。$n=4$ は `count` $\frac7{32}$、`count_face` $\frac5{24}$、`run` $\frac{67}{288}$、`BV` $\frac3{16}$ |
| 全域の族、`iid-unk` | invalid は $n=1..11$ で $0,0,0,0,4,16,56,148,360,816,1776$。`BC` の区分は $2,4,8,16,30,50,74,110,154,210,274$、`BVC` は $2,4,8,16,30,56,96,140,194,260,336$ |
| $(\frac15,\frac25)$ | 列の数は $n=1..6$ で $2,4,8,14,22,32$、$n=10$ で100。`horizon` は $n=1..6$ で $1,1,1,2,3,4$、$n=10$ で5。$R_H(4)=\frac{3079613}{19918080}$。`run` は $n=3..6$ で $\frac{787}{4800}$。負の対照の $n=8$ は invalid 198、`BV` 40、`BC` 60、`BVC` 98 |
| $(\frac1{10},\frac18)$ | $n=10$ で22列、`horizon` 7。$R_H(1..5)=\frac{279}{1600},\frac{99}{620},\frac{117}{880},\frac9{130},\frac1{18}$ で、$R_H(5..12)$ は全部 $\frac1{18}$。$n=10$ の `run` も $\frac1{18}$ |
| $(0,\frac14)$、$(\frac14,\frac12)$ | $n=10$ で106列、`horizon` 7。$(0,\frac14)$ の `count` は $\frac{1188839}{5392800}$ |
| $(\frac15,\frac3{10})$ | $n=9$ で40列、`horizon` 5 |
| $(\frac14,\frac12)$、$n=3$ | 6列（`000` と `111` は出ない）。`001`: $I=(\frac12,1)$、`floor` `[["0","0"]]`、`ceiling` `[["1","0"]]`、$p=\frac13$、$w=\frac18$。`010`: `floor` `[["2","2"]]`、`ceiling` `[["0","0"]]`、$p=\frac23$、$w=\frac14$。`011`: `floor` `[["1","1"]]`、`ceiling` `[["2","1"]]`、$p=0$、$w=\frac18$。残りの三つは、全部のコインを反転した列で、$p$ は1から引いた値。`horizon` は2。$R_H(0..3)=\frac14,\frac3{16},\frac16,\frac16$。`split` を `exploration` とした一件ぶんのSHA-256は `51d898cb4aa212bbda6e4ad81c3a4184ae3fb02647d8f7ebad4eb9a0c28c967e`（6764バイト。S2 の端の扱いを縛る四件目の照合点として使える） |
| $(\frac{99}{400},\frac{101}{400})$ | $n=3$ で `horizon` 2。$n=4$ で12列、`"not_found"` |
| $(\frac{10}{41},\frac{20}{41})$、$(\frac1{41},\frac2{41})$、$(\frac1{41},\frac{39}{82})$、`iid-unk` $(0,\frac3{41})$ | 5節の表 |

### 8.3 定理の文書で、証明に注意が要る箇所

| 箇所 | 書き方 |
| --- | --- |
| M0 | 半開の向きを最初に固定する（表の領域は $[\frac12,1)$）。鏡映は、$\psi+j\beta$ が整数になる点（面積0）を除いて成り立つ、と書く。定常性は、$\alpha$ を固定してから言う |
| M1 の3（全域） | Proposition 2.1.17 が与えるのは「ある Sturm 列の部分語」である。そこから「無理数の $\beta\in(0,1)$ と $\psi\in[0,1)$ で、$f_j=\lfloor\psi+j\beta\rfloor-\lfloor\psi+(j-1)\beta\rfloor$ の先頭に出る」へ移るのに、二つの段が要る。部分語を先頭に移す切片のずらし（$\psi$ を $\mathrm{frac}(\rho+k\beta)$ に替える）と、上側の力学的な語（切り上げで定義する語）の場合の扱い（有限の窓の中で整数に当たる点は高々一つなので、切片を少し下げれば、下側の語の同じ窓になる）。出れば $L(\beta)\le\psi<U(\beta)$ なので、$w(\beta)>0$ はそのまま出る。$0^m$ と $1^m$ も balanced で、傾きが0や1に近い語の部分語として出る |
| M2 | $q=1$ が和に出ないのは $(2a,2b)\subset(0,1)$ だからである、と書く。端の分数は数えない。「区切りの間ごとに $n$ 種類」は、$F_j(\psi)$ が $\psi$ について広義に増え、$n-1$ 個の相異なる点で一つずつ上がることから。「$p/q$ をまたぐ列が $q$ 種類」は、$w$ の凹性（両側で正なら、その点でも正）と連続性（その点で正なら、両側でも正）の両方を書く |
| M3 の2 | 「違う分布」ではなく、「重なりの無い集合に乗る分布」まで言う。未来から $\beta$、$\psi_n$、$x_n$ を復元し、一歩戻して $B$ と $\psi_{n-1}$ を得る式を書く。成り立つのは確率1の集合の上である（$\beta$ が無理数） |
| M3 の3 | 有限の $h$ があることは証明する。96以下であることは証明しない（計算で見るだけ）。$h$ で分かれれば $h+1$ でも分かれることを一文で書く |
| M4 の3 | 折れ点の分母は、$u,v,w$ では $n-1$ 以下、被積分関数では $n$ 以下（$\beta-v=0$ と $u=1-\beta$ の解）。分点の分母を $n$ までとる理由である |
| M5 の2 | 相異なる三つの時刻について書く。一枚、二枚、三枚の符号の積の期待値が全部0であることから、八つの並びの確率が $\frac18$ になることを、式で書く |
| M7 の3 | 対数の底は2。$N_{a,b}(n+1)\le(n+1)^3$ は $n\ge1$ で使う。$h_2(\pi)\ge4\pi(1-\pi)$ を明示する。$n=1,2$ の全域の族で等号になるので、不等号を狭義にしない |
| M7 の4 | 三つの場合（$b\le\frac14$、$a\ge\frac14$、$a<\frac14<b$）を分ける。三つ目で、$D(a,b)$ が $a$ について凹であること（二階微分が $-16(b+3a)$）を書き、$b=\frac12$ の辺で、$a=0$ だけが0になることを確かめる。P0 の「狭義になる条件」を、$f_1$ と $f_2$ の独立に言い換える段を省かない |
| M8 | 二次のモーメントの上界の対数の因子（$H_{M-1}$）を落とさない。$M=k^2$ に沿った和が収束すること、間の $M$ の埋め方、規則が可算個であることを、それぞれ一文で書く。強い形（全ての $\Phi$）は注にとどめる |
| M12 の1 | 定数を、設計のとおり（$(n-1)(b-a)$ と $\frac12(n-1)(b-a)$）に書くか、半分の値（2.3節の1）に書くかを決める。どちらでも check は真である |
| M6、M9〜M11 | P0 を引く所で、基準の情報が特徴の情報の関数であることを、基準ごとに確かめる（`count` と `run` は $(B,C)$ の関数ではないが、列の関数である。比べる相手は列の全体に置く） |

## 9. リスクと、追加の検証

### 9.1 リスク

| リスク | 見立て | 手当て |
| --- | --- | --- |
| 二人のCoderが同じ照合点を読むので、照合点に誤りがあれば両方に入る | 低。三件とも手計算で確かめ、進め方の違う二つの試作が一致した | 二つの提案のバイトをCommanderが比べる。Reviewerの一人が、4.3節の一件を、提案を見ずに設計から導き直す |
| 支えの切れ目の端の扱い（S2）のうち、区間の端が内側の分数（$\frac12$ など）に重なる場合が、照合点の三件には出ない | 低。端が0と1の場合は、4.2節に出ている | 8.1節の群5に、$(\frac14,\frac12)$、$n=3$ の表（8.2節）を入れる。登録した探索の条件（$(\frac14,\frac12)$、$(0,\frac14)$ の $n=10$ など）でも、二つの実装の不一致として出る |
| holdoutで `horizon` が `"not_found"` になる | 低。候補と同じ形で分母を41と43に替えた502個の区間（候補の外）では、最大が40と42で、見つからない条件は無かった。候補の分母は37以下である | 5節の入力Bで、この道を封印の前に通しておく。起きた場合は、設計のとおり不合格として記録する |
| 封印の後に初めて通る分岐（小さい $n$ の全域でない条件、内側に分数の無い区間、深い `horizon`、$n=40$ の大きさ、$a=0$ の負の対照） | 中 | 5節の条件で先に通す |
| 浮動小数点の混入（Python の整数どうしの割り算、`max(分数, 0)` が整数の0を返すこと） | 中。試作で一度起きた | 8.1節の群1。JSONを書く所で型を調べる |
| Node の `BigInt` の割り算が0へ向けて切り捨てること、`process.exit()` で標準出力が切れること | 低 | 8.1節の群1、3節の X1 |
| 3節の行が多く、実装の途中で見落とす | 中 | testの群3（照合点）を最初に通す |
| 定理の文書が封印の対象で、封印の後に誤りが見つかる | 中 | Reviewerの評価は holdout の後だが、8.3節の箇所は、封印の前にCommanderが読む |

### 9.2 必要な追加の検証

1. 採用の前に、二つの提案の照合点のバイトと、候補の数を、Commanderが比べる。割れた場合は、4.6節の項目から原因を探す。
2. 封印の前の照合（5節の入力A、入力B、でたらめな種での `select-holdout`）。
3. Reviewerの一人が、4.3節（$(\frac15,\frac25)$、$n=3$）を、この提案の表を見ずに設計から導き直す。
4. validationで check が偽になった場合の扱いを、実行の前に確かめておく（設計9.2節: 原因を記録して直す。条件は入れ替えない）。`horizon` が `"not_found"` になった場合も同じである。
5. 定理の文書の M12 の1 の定数と、M1 の3 の二つの段（8.3節）を、封印の前に確かめる。
6. `./scripts/run-checks.sh` は、この提案の段階では実行していない（未実施）。提案はコードも結果も変えず、このコマンドは `web/` の build などで Project の中にファイルを作り得るので、書いてよいファイルを一つに限る指示を優先した。実装の後にCommanderが実行する。この環境では、ブラウザを使う検査が実行ファイルの不足で止まることが分かっている。同じ状態なら、止まった検査を BLOCKED として報告する。
7. 定理の文書の「機械検証」の節に、状態を分ける未来の長さの範囲（96）の根拠として、幅の広い区間でも深くなること（2.3節の5）を足す。

### 9.3 FAIL したときに、何が棄却され、何が棄却されないか

| 起きたこと | 棄却されるもの | 棄却されないもの |
| --- | --- | --- |
| 方法Eと方法Fを比べる check が偽（`history_probability_matches`、`flip_formula_matches`、`state_count_matches`、`pair_law_closed_form` など） | その命題の式（M2、M4、M5）か、実装のどちらか。どちらかは、Reviewerの導き直しで決める | ほかの命題。存在公理 |
| `strict_over_face_matches_theorem` が偽 | M7 の4 の条件の書き方か、実装 | M7 の1〜3。特徴が列の全体と同じriskになること |
| `valid_iff_balanced` が偽（$n=12..15$） | M1 の3 の全域の部分（balanced との同値）か、$C_n$ の実装 | 全域でない族の命題（I が空かどうかだけを使う） |
| `future_laws_separate_states` が偽（`"not_found"`） | 「96までに見つかる」という見立てだけ | M3（有限の $h$ がある。$h$ の上界は主張していない） |
| 負の対照の check が偽 | 実装（特徴に次の一回が混ざっている）。支持の証拠にはしない | — |
| 二つの実装の `results_sha256` が合わない | 出力の決まりの読み方の一致、または片方の実装 | 命題そのもの（check が両方で真なら） |
| holdoutで一件でも不合格 | 今回の版の「封印の後に再現した」という主張。条件、合格条件、封印したファイルは変えない | 解析の証明と、登録した条件での一致。やり直すなら、古い結果を残して新しい版にする |

どの場合も、ナッツ予想の存在公理の合否ではない。全部が合格しても、言えるのは、この族について命題が成り立ち、実装が式どおりであることまでである。固有性、新規性、統合形の六項目の2と3の判定、現実の列への当てはめは、合格しても出てこない。

## 10. 試作で計算した条件

全部、Projectの外の一時フォルダで、分数だけで計算した（小数は、上界の確認と表示にだけ使った）。この節の計算は、提案の裏づけであって、証拠には数えない。重なりを除いた件数は、探索の17件と、登録にも候補にも無い4063件である。

| 区分 | 条件 |
| --- | --- |
| 照合点 | `unk:a=0:b=1/2:n=3`、`unk:a=1/5:b=2/5:n=3`、`iid-unk:a=0:b=1/2:n=3` |
| 登録した探索の17件（9.2節） | `unk` 全域の $n=1..8,12,16$、$(\frac15,\frac25)$・$(\frac1{10},\frac18)$・$(0,\frac14)$・$(\frac14,\frac12)$ の $n=10$、$(\frac15,\frac3{10})$ の $n=9$、`iid-unk` 全域と $(\frac15,\frac25)$ の $n=8$ |
| 登録にも候補にも無い条件: 全域の族 | `unk` の $n=9,10$。`iid-unk` の $n=1..7,9,10,11$（$n=6,9$ は下の掃引と重なる） |
| 同: 分母が $3,4,5,6,8,10,12,16,17,19,20$ の区間の掃引 | $0\le\frac iD<\frac jD\le\frac12$ の全部の区間（187個。全域の族と、探索の区間 $(0,\frac14)$、$(\frac14,\frac12)$、$(\frac15,\frac25)$、$(\frac15,\frac3{10})$ を含む）で、`unk` の $n=1..10$ と `iid-unk` の $n=3,6,9$ |
| 同: 個別の区間 | $(\frac1{41},\frac2{41})$、$(\frac{10}{41},\frac{21}{82})$、$(\frac1{100},\frac1{50})$、$(\frac9{40},\frac{11}{40})$、$(\frac{99}{400},\frac{101}{400})$ で `unk` の $n=1..9$ と `iid-unk` の $n=1,2,5,7$。上の掃引の区間のうち13個でも `iid-unk` の $n=1,2,5,7$。$(\frac1{10},\frac18)$ の $n=12$。$(\frac15,\frac25)$ の $n=1..9$ |
| 同: 5節と7節の条件 | $(\frac{99}{400},\frac{101}{400})$ の $n=3,4,12$。$(\frac{10}{41},\frac{20}{41})$ の $n=3,4,12$。$(\frac{10}{41},\frac{21}{82})$ の $n=12,28$ と `iid-unk` の $n=12$。$(\frac1{41},\frac2{41})$ の $n=5,36$。$(\frac1{41},\frac{39}{82})$ の $n=2$。$(\frac{20}{41},\frac12)$ の $n=2,12$。$(\frac5{41},\frac9{41})$ の $n=28$。$(\frac1{41},\frac{20}{41})$ の $n=12,24$。$(0,\frac{20}{41})$ と $(\frac1{41},\frac12)$ の $n=28$。$(0,\frac1{82})$ と $(0,\frac7{41})$ の $n=12$。$(\frac1{1000},\frac{499}{1000})$ の $n=24,32,40$ と `iid-unk` の $n=13,15$。`iid-unk` $(0,\frac3{41})$ の $n=7$。$(\frac14,\frac12)$ の $n=3$（8.2節のSHA-256） |
| 同: 未来の長さの見立て | 候補と同じ形で、分母だけを41と43に替えた区間の全部（$(\frac iD,\frac jD)$、$(0,\frac jD)$、$(\frac iD,\frac12)$、$(\frac iD,\frac12-\frac iD)$。240個と262個）で、`unk` の $n=2,7,12$。試作Bだけで計算し、check が全部真か `"not_applicable"` であることと、`horizon` の値を見た |
| 列の法則だけ | M12 の定数の確認に、全域、$(\frac15,\frac25)$、$(\frac1{10},\frac18)$、$(0,\frac14)$、$(\frac15,\frac3{10})$、$(\frac9{40},\frac{11}{40})$、$(\frac16,\frac13)$ の $n=2..9$。全域の族の長さ5、6の列の法則（4.2節の `horizon` の確認） |
| ラベルを並べて数えただけ | 9.4節の候補の全部。でたらめな種二つでの選び方（選ばれた条件は計算していない） |

- **計算していないもの**: 9.2節の validation の27件と、9.4節の候補。validation と候補に出る区間は、全域の族を除いて、どの $n$ でも計算していない。全域の族は、`unk` を $n\le16$（$n=1..8,12,16$ は探索、$9,10$ は登録の外）、`iid-unk` を $n\le11$ までしか計算していない。$n=12$ の `horizon` のために、全域の族の長さ21までの列の法則は計算した（試作Bは二分のために長さ28まで）。riskは長さ16までしか計算していない。
- 候補と同じ大きさの時間は、分母が 41、82、1000 の区間で測った。
- 読んでいないもの: もう一人の提案と作業用のフォルダ、偏差帯形の実装とtestのコード、`checks/commander_tools.py`。
- 書いたファイルは、この提案の一つだけである。
