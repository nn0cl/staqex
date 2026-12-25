# LISS-0607 履歴検査4ファイルのPhase 0補足仕様

2026-12-24。人間が[4ファイルの追加補正範囲](2026-12-24-liss-0607-history-phase2-blockers.md)とPhase 0補足設計の開始を承認。Feature Path、規模M。[R1受入仕様](../../specs/staqex-r1-reproducible-local-iteration.md)と[先行補足仕様](2026-12-23-liss-0607-history-phase0.md)を継承する。依存する既存の検査はLISS-0591、LISS-0593、LISS-0606。R2、製品コード、履歴補助モジュール、他のテスト、保護されたGit参照は今回の変更対象外。

## 受入条件 J01–J08

|ID|変更対象|受入条件|
|---|---|---|
|J01|`tests/test_liss_0607_history_boundary_red.py`|H3の `actual` を `set(valid)` として構築する1行だけを補正する。旧構成とR1構成の正常対照が成功し、余分・旧必須欠落・R1必須欠落の3件はそれぞれ異常入力の呼出しで拒否される。5つのnode ID、assertion、例外条件を維持する。|
|J02|`tests/test_liss_0593_guard_composition_red.py`|G05は実物の0591補助を世代別に厳密照合する。公開版は旧SHA `d881d729…`、現行版はレビュー対象として固定した `143b0800…`。現行版を検証した後にだけ公開Gitのbytesを旧SHAと比較し、実入口の `prior_inventory_reader` が対応する0596固定bytesを返すことも照合する。0593・0595・0596の生成器と既存の固定比較を維持。別パス、追記、改行変形、旧い誤候補を受け入れない。|
|J03|同上|G02・G04・G05・G07の複製準備は、その試験が指定した旧世代を固定入力から構成する。`g_stage` / `g_proposed_helper` の段階で旧生成器に使う入力を同世代のGit blobから取得し、必要な場合だけ明示した依存を配置する。parser-only／pre／postの区別、正確な実ファイルの存在、個別の欠落・改変、実消費者、診断を維持する。合成一覧のパッチは一覧の負例に限り、実Git一覧と実消費者の実行前に解除する。|
|J04|`tests/test_liss_0606_legacy_retirement.py`|R3の元の754→756→758件の集合比較を維持する。現行R1は758件に固定のR1追加3パスを足した761件と実Git一覧・実ファイルの両方で一致する。旧構成とR1構成を選ぶ手掛かりと実物を独立照合し、公開版・旧予行でR1追加がなくても旧一覧を検証する。余分、旧必須欠落、新3パスの各欠落と置換を拒否し、歴史一覧の実入口が同じ旧集合を返す。|
|J05|同上|C01の `PATH_READERS`、`READER_INPUTS`、`DYNAMIC_INPUTS`、`DYNAMIC_TARGETS` を維持する。0591補助とG05を含む0593テストの変更は、固定した公開版bytesにレビュー対象の限定差分を適用した期待候補を独立に組み立て、完全一致した場合だけ旧読取りへ渡す。旧経路にも元の固定値と負例を適用する。不完全な差分、他パス、および未承認な入力追加を拒否する。|
|J06|同上|C01の動的監査を実候補・隔離子プロセスで実行する。旧名の遮断、実行した子IDと件数、動的importサイトの全件捕捉、解決先の固定比較を維持。行移動が避けられない場合は、固定旧入力とレビュー対象差分から対応を明示し、実行時ファイル・行を照合してから旧座標で比較する。新規、未実行、未解決、旧名解決、または変更済みの宛先を拒否する。実行観測で期待値を更新しない。|
|J07|`tests/test_liss_0606_history.py`|`protected_parent` のR5→R7固定14パス、O09、固定B、親と複製の実Git検査を維持する。現行候補と公開版のテスト差分は、既存の変更6パスと今回の既存テスト3パス、追加3パスを、各集合とbytesで検証する。R5/R7再現にR1専用モジュールを入れず、差分6パスのうち旧複製に必要な入力には公開版Gitの固定bytesを使う。選択した旧親との差分を複製実物から再計測し、未知パス、追加された旧名、欠落、改変、別rootを拒否する。|
|J08|同上|元の個別8＋一括1の不在予行、R7の基準比較、R8の宣言・親/index/作業ツリー照合、旧名復活と子テストの完全実行を維持する。旧予行の積み込みに必要な補正は既存のfixture内に限定し、元の履歴座標とstageした内容を独立に照合する。過去のテストが失敗した場合は子IDと停止点を報告し、期待値・選択範囲を緩めない。|

J07の既存変更6パスは `liss_0591_guard_support.py`、`liss_0593_guard_support.py`、`liss_0596_guard_support.py`、`liss_0605_history.py`、`test_liss_0583_guard_migration_red.py`、`test_liss_0588_closed_consumers_red.py`。今回の既存テスト3パスはG05/C01/保護親の3ファイル。H3のテストは追加3パスのうち1件。旧R5の `protected_parent` が現在拒否する0583・0588テストと0605補助は、R5と公開版の間でその3ファイル自体に差分がないことを確認した。既存の親で現在の許可集合を単に拡張すると、その3ファイルを過去の親に混入させるため、J07では固定入力を選ぶ。

### 独立した固定根拠

公開版 `f10f9dfd719b39cb3eca34fbb1e4c80f413ff488`、R5 `1ccb75fd049f0e7223349fa3bd2b3876132b1297`、R7 `e1aa873c5aa75874279e04254ffe3ef14ea57ba5`、R8予行 `72475fac3b5f8eba0d693e97213717cab942995a`。現行一覧は `git ls-files --cached --others --exclude-standard -- tests` 相当、公開版は `git ls-tree -r --name-only <sha> tests`。公開版の758パスは現行にもすべてあり、現行の追加は `tests/liss_0607_history.py`、`tests/test_liss_0607_history_boundary_red.py`、`tests/test_liss_0607_local_iteration_red.py` のみ。

設計時点の編集対象4ファイルのSHA-256を固定する。補正後の期待bytesはPhase 1でレビューする。候補自身から期待値を採取しない。

```text
aeb76361467c7946aa30ab8a2975e01ce10e04bd6c028b7244fa88fe114eeac2  tests/test_liss_0607_history_boundary_red.py
93b1abe2d400608c1d150942c61d47bf0ec336295e22ed64bde36987c583d6ad  tests/test_liss_0593_guard_composition_red.py
716f4aca542bc626d6a5b488ee744330b986495978460b6498b811d8f04e15f1  tests/test_liss_0606_legacy_retirement.py
c30b79a01a9133e042fc757fba05b1cf6ce057bb9bb2f965e462dc035d0869b5  tests/test_liss_0606_history.py
```

0591補助の現行値は `143b08007bf1f87bdcfff75b12b8e76db9ba5d41cd10b5abd636655dbf36df92`、公開版は `d881d729c87e980fe67ee312330604266b64780ddeecdfc5a93dcff141ece6e9`。既存テストを含む入力に参照し合う固定値が生じる場合、一方の現行ハッシュをもう一方から再生成せず、固定Gitから独立に再構成した限定差分を検査する。

## 検証と再開条件

- Phase 1では承認された4ファイルだけを編集し、補正前後を同じ固定候補で比較する。H3の5件、G05実物、G02/G04/G05/G07の複製、R3とC01、保護親の子選択を分けて実行する。テスト修正で解消する失敗、異常対照の期待拒否、未解決の実装失敗を区別する。
- 次の全blockingでは、同一候補を固定した状態でCI相当のリポジトリ検査、`python3 -m pytest tests/ -q`、`python3 tests/spec_verification/run_all.py`、配布検証を行う。R1機能受入23件と隣接回帰を別に記録。除外ゼロ、子ID集合、実行環境、候補のSHAと差分を確認する。最終コミット後はその実SHAで再実行する。
- Phase 0の検証は作業ブランチでのGit一覧・固定bytes・AST読取りと文書検査。先行の重点84/87、継承10/10、仕様161/161は[既存の結果](2026-12-24-liss-0607-history-phase2-blockers.md)。今回の設計ではテストや製品を編集・実行していない。

## レビューと判断依頼

- 現フェーズはPhase 0補足設計。依頼は **J01–J08のPhase 0 acceptance**。承認済み範囲は4ファイルの調査と設計。実装権限はなし。テスト編集・実行は続くPhase 1の別判断、補正後のレビューと受入れも必要。
- レビューは `same_context`、実装は `host`。モデル指定、large-change上書き、バッチ、AI委任は適用なし。比較元をGitに固定し、現行と旧予行でテスト選択と観測を残す設計を再照合した。旧予行へのR1混入と現行のG05/C01監査の短絡を防止する条件をJ05–J08に記載。子テストが補正後にさらに内部で失敗する可能性は残る。4パス内では解消できない場合は根拠を記録して再提示する。
- 作業ブランチは `codex/wp-0177-experiment-releases`、HEADは `f10f9dfd`。変更は本補足仕様、LISS-0607、WP-0177、作業トレース、再利用するプロセス記録に限定。先の未コミット実装は[Phase 2記録](2026-12-24-liss-0607-history-phase2-blockers.md)から復元できる。

## Phase 0受入れとPhase 1実行依頼

人間がJ01–J08のPhase 0 acceptanceを承認。記録時点の作業ブランチは `codex/wp-0177-experiment-releases`、HEADは `f10f9dfd`。上記4ファイルの補正前SHA-256を再確認し、補足仕様本文は維持した。

- 次に求める判断は **Phase 1 Red実行承認**。対象は上表のテスト4ファイルの補正と、その候補を固定して行う該当ケース・隣接回帰の実行。
- 旧版とR1の正常対照、欠落・追加・改変の異常対照、実際の子テストIDと停止箇所を区別して記録する。補正済みテストは差分とSHA-256を添えてレビューし、受入れを求める。
- 製品コードと既存履歴補助モジュールの実装変更は別の判断。Phase 1実行には含まない。
