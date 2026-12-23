# LISS-0606 Phase 3 旧8モジュール不在予行

## 判定

**削除判断に進めるファイルは0/8。** 現行の実行経路で旧名のロードは観測しなかった。現在実行する履歴検査が旧ファイルを必要とする。全構成とも必須検査を通過できず、Phase 3の完了判定を保留する。製品・試験・固定資料の変更、物理削除、配送は行っていない。

[Issue](../../issues/LISS-0606-legacy-retirement-audit.md)・[仕様 C01–C08](../../specs/legacy-name-retirement.md)・[M08](../../specs/legacy-owner-migration.md)・[実行記録](../traces/2026-12-18-liss-0606-legacy-audit.md)・[Phase 2の読み取り元一覧](2026-12-18-liss-0606-phase2-verification.md)。2026-12-18、人間がレビューと9構成の予行を承認。host実行、same_context再読。独立レビューより隔離は弱い。委任なし。

## 比較条件

基準は 5faaec8c52b130a9619ef12736d4cf12027bae82。作業ブランチの実SHA検証で全3,833件、重点350件、旧名禁止14件、仕様161件、Repository sanity 14項目が成功。旧失敗10件を含む関連1,498件も成功。未コミット時の配布元拒否は解消。実SHA検証時の基準ファイルと試験内容を維持した。

macOS 27.2.1、Python 3.12.6、pytest 9.0.3。各一時複製は基準を親とし、対象パスだけが存在しないGitツリーをチェックアウト。各ルートで python3.12 -m pytest tests/ -q --tb=line とJUnit XML、python3.12 tests/spec_verification/run_all.py、CI設定のRepository sanityを実行。PR用差分は基準と各複製で比較。全構成で仕様161/161とsanity 14/14、終了0。全pytestは基準と同じ3,833 ID、スキップ・除外なし、終了1。ログはローカル一時保管で永続性なし。

## 予行結果

旧名は compiler.staqex 配下。各行の「影響」は失敗＋エラー。エラーは準備段階を含み、検査本体を評価できない場合がある。重複するので行を合算しない。

|旧名|成功|失敗|エラー|影響|影響した試験ファイル数|
|---|---:|---:|---:|---:|---:|
|8件一括|3516|149|168|317|21|
|ast_nodes_legacy|3552|139|142|281|20|
|hir_legacy|3547|144|142|286|20|
|finite_binder_legacy|3547|144|142|286|20|
|quantum_semantic_ir_legacy|3547|144|142|286|20|
|pipeline_legacy|3520|145|168|313|21|
|scientific_semantic.legacy|3543|148|142|290|20|
|backend.qasm.lowering.legacy|3547|144|142|286|20|
|runtime.evaluation.legacy_control_binding|3547|144|142|286|20|

## 参照と実行経路の区別

基準全3,143追跡ファイルを検索。下表は旧モジュールの名称（点区切り・パス）を含むファイル数。文書・固定資料は現行の実行回数に含めない。動的生成と補助経由の利用は文字列件数だけでは分からないため、実行結果と併用した。8件とも製品の直接importは0、観測した現行の旧名ロードは0。旧名による保存復元の証拠は固定版のみ。旧名別の定義参照数と代替入口はIssueの旧名別一覧と仕様の対応表を参照。

|旧名|試験コード|固定資料|文書|
|---|---:|---:|---:|
|ast_nodes_legacy|3|7|20|
|hir_legacy|2|5|20|
|finite_binder_legacy|2|5|15|
|quantum_semantic_ir_legacy|2|5|11|
|pipeline_legacy|3|9|31|
|scientific_semantic.legacy|4|7|19|
|backend.qasm.lowering.legacy|2|5|12|
|runtime.evaluation.legacy_control_binding|2|5|12|

- C02–C05のforward、reverse、behavior、events、values、controlsを新規プロセスで比較。戻り値、標準出力と標準エラーは基準と一致。禁止対照以外で旧名要求なし。テストによる意図的な禁止とは別に、各構成で無加工のimportを試し、欠落した当該名でModuleNotFoundErrorとなることを確認した。
- Gitソースアーカイブのcompiler一式とB01例を展開。各複製と展開先でコールド起動、無効入力拒否、CLI check、絶対パスのrun --seed 0（42）を確認。wheel配布設定は未検出。外部配布済み環境は確認していない。
- **既存の別問題**　READMEの相対パスでB01をrunすると基準版と全9構成で終了1、E_EVALUATOR_CANONICAL_AUTHORITY。runtime/evaluator_canonical.py の判定は絶対パスの.sqx等を受け付ける。今回の不在差分とは独立して、CLI入力の正規化と既存の拒否契約を別途検討する。判定の緩和はしていない。
- [ADR-0227](../../architecture/adr/0227-legacy-when-binding-module-boundary.md)はlegacy_control_binding.pyを実装先としている。現状はwhen_binding.pyが実装を持ち、compatibility.pyがEvaluator._bind_whenを配線する。旧ファイルは再公開のみ。LISS-0580の適用対象外の制御混合から旧ASTへのフォールバックと実関数の同一性を確認。旧ファイルの整理でこの実行経路は廃止しない。配置に関するADRの扱いを物理削除前に判断する。

## 検証用複製

一時ディレクトリ /private/tmp/phase3-0606.iFOwjGIs の番号別にroot.xml、root.log、inner.log、direct.log、spec.log、sanity.log、probes.jsonと終了記録を保管。複製SHAは一時検証用で作業ブランチには含めない。時刻は全pytestのUTC。

|番号|旧名|複製SHA|開始–終了|
|---|---|---|---|
|0|8件一括|7ec270558f58a0642acf095260abec7168a4c10e|07:00:02–07:14:10|
|1|ast_nodes_legacy|9f6993a0d2c774039e3b0acd72411c2ce802b726|07:00:02–07:22:47|
|2|hir_legacy|6ad107ddc2aff1ae0de9c40f9bf31dd9bf2a541e|07:00:02–07:18:46|
|3|finite_binder_legacy|5984df4037a8e0b58ffdd3d9bcaa0fbff5065744|07:00:02–07:18:45|
|4|quantum_semantic_ir_legacy|e75ce1522c62499d192939357931c2037100db1c|07:00:02–07:18:47|
|5|pipeline_legacy|211fcd72ccdb0ea97de218d4f38dc7cb2449d72a|07:00:02–07:14:14|
|6|scientific_semantic.legacy|6af9ea5ab31e2838a04c7b9cb7298f7ca942c932|07:00:02–07:18:48|
|7|backend.qasm.lowering.legacy|2fa7f7dc4e4a6e81607ca9395bb75c53e073d093|07:00:03–07:18:48|
|8|runtime.evaluation.legacy_control_binding|f2a67b805f01d9e8f337571d7e1ec257895f3ad5|07:00:05–07:18:49|

## 再レビュー結果と処置

旧名不在で失敗・エラーになったIDは9構成の和集合317件（21試験ファイル）。一括不在の317件と集合が一致し、共通部分は281件。独立した317個の機能障害を表す数字ではない。

1. 一括不在では315件が旧ファイルの読み取り失敗。例として[0584のF05](../../../tests/test_liss_0584_repair_boundary_red.py#L74)は0604のhistorical_bytesから[0605の読取処理](../../../tests/liss_0605_history.py#L163)を経てpipeline_legacy.pyを直接読む。残る2件はC06の意図した欠落拒否と、C01が起動した別プロセスの失敗。C01だけを再実行し、内部344件中8件が失敗することを確認した。内部のテストは317件に加算しない。C01の全経路を不在状態で確認できたとは扱わない。
2. AST単独では[project_files](../../../tests/liss_0604_ast_support.py#L130)が旧パス不在で戻り、旧ツリーとの比較に現行モデルが残る。244件が構成不一致、20件が比較の前段で同じ不一致を踏み期待した拒否理由まで到達せず、15件が直接読取失敗。残りはC01・C06。後継モデルを余分なファイルとして削除してはならない。
3. [0604のowner_paths](../../../tests/liss_0604_history.py#L251)と[0593のsource_shape](../../../tests/liss_0593_guard_support.py#L128)も現行ルートに旧ファイルを要求する。全構成でC06が保護対象の欠落を検出した。検査の目的は維持し、比較対象の世代を明確にする必要がある。

### 次の判断

**範囲追加とPhase 0設計の提案**　LISS-0606内で8件をまとめて扱う。上記の読取処理、0583–0596の影響した履歴検査、0604–0606の現行構成検査、関連する複製・配布・変更拒否検査の依存を追跡し、実際の変更対象を確定する。履歴を読む処理は固定Git版の専用ルートへ、現行検査は実ファイルへ分離する。旧パスの存在を比較の前提にせず、欠落を無条件で許容したり固定版で現行の改変を補ったりしない。旧版・現行版双方の欠落、改変、追加、混在を負例で検出し、全9通りを再試験する。今回の判定ではテスト編集・ADR改訂・削除を承認しない。

利用者が追うべき箇所は個々のテストよりも、どの時点のファイルを読むかを選ぶ処理。現行の読み取りと過去の再構成が同じ関数を通るため、パスの所在と失敗の起点が分かりにくい。今回はこの境界の変更を見送り、受入れ済み試験・構造予算の扱いを維持した。

### 外部影響と切戻し

全8件とも外部プロジェクトや利用者の保存物は未調査。旧名を直接指定するimport・モック、旧名を含む入れ子のpickle復元は破壊的影響を受け得る。現行名の保存復元や旧ASTの実行は引き続き維持する。本予行は独立複製のみで基準ツリーの復旧は不要。将来の削除後に問題があれば、削除と対応する検査変更を同じ単位で取り消し、上記基準の旧パス・後継・公開入口を復元して検証する。人間による削除判断は別途必要。
