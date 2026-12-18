# LISS-0606 Phase 2 移行確認と必須検査

2026-12-18 人間がPhase 2再開、移行確認、全blocking検証を承認。[仕様C01–C06](../../specs/legacy-name-retirement.md)・[受入れ記録](2026-12-18-liss-0606-phase1-migration-review.md)・[作業記録](../traces/2026-12-18-liss-0606-legacy-audit.md)。host実行、same_context確認。別コンテキストでのレビューなし。

## 判定

現行Python利用者の移行は確認済み。受入れ済み12ファイルのSHA-256一致、旧8ファイルは基準とバイト一致。Phase 2再開後の製品・試験変更なし。C01の対象31ファイル79箇所は入力と観測結果を固定。C02–C05で型、公開入口、実際の差し替え先、保存復元を確認。旧版の復元は固定版で検証。C06で後継の欠落・改変・追加を拒否。受入れ時の構造上の例外は変更なし。

未コミット状態では配布元検査が失敗するため、実ブランチの全Greenは保留。次はローカルコミットと実SHAでの全blocking再検証の承認。Phase 3の個別・一括不在予行、削除判断、外部配送は含まない。外部利用は未確認。

## 証跡

codex/liss-0606-legacy-retirement-audit、基準・HEAD fc468cbf2431bd2264d27ca31fb03c54b23fee24 + 未コミット差分。リポジトリ直下、macOS 27.2.1、Python 3.12.6、pytest 9.0.3。時刻は同日UTC。記録追記前の検証。ローカル一時ログ /private/tmp/green-phase2-606.nqYOLA5O（永続保存なし）。

|対象|時刻|結果・ログ|
|---|---|---|
|重点|05:03:31–05:05:04|python3.12 -m pytest -q で0606と移行した9試験ファイル、350成功、終了0、focused.xml|
|読み込み|05:03:59–05:04:09|python3.12 -IB reads.py reads.json、14成功、終了0、reads.log|
|全体|05:02:41–05:35:21|python3.12 -m pytest tests/ -q --junitxml=…、3,833成功、失敗・エラー・スキップ・除外0、終了0、root.xml|
|仕様|05:02:41–05:02:42|python3.12 tests/spec_verification/run_all.py、161/161、終了0、spec.log|
|未コミット複製|05:03:20–05:04:55|sanity.py、12項目成功、配布元の未コミット仕様書で停止、PR用1項目未実行、終了1、sanity.log|
|クリーンな一時複製|05:05:29–05:07:12|clean.py、Repository sanity 14/14、終了0、clean.log。テンプレート回帰21件と挙動基準3件を含む|

root.xmlで058x・059x・0605の関連1,498件を照合。補正途中の10失敗は全IDが成功。別集計は合算しない。Active-Red除外なし。基準単独の新規実行はしていない。差分検査成功。

CI設定のシェル検査を一時複製で実行。PR差分はローカル差分で代用。未コミット仕様書 docs/specs/legacy-name-retirement.md を配布スクリプトが拒否。複製内のみで同一内容を固定した検証用コミット 0064824a921b552b23cd6d0d48ee13a30c719ab8（tree bf1d842c8998a5dd1297da83cf1d9261b5e8973b）では成功。作業ブランチのコミットやリモートCIの結果ではない。

## 旧名の読み込みとファイル依存

0583・0593・0604・0606の6検査関数を対象に、旧名を禁止した親プロセスでopenを観測。旧名import要求0件。一方、次の検査・補助がファイルを直接参照した。網羅的な外部依存調査ではなく、削除可否は未判定。

|旧名|直接読んだテスト・補助|
|---|---|
|compiler.staqex.ast_nodes_legacy|liss_0596_guard_support.py, liss_0604_ast_support.py, liss_0606_retirement_support.py|
|compiler.staqex.backend.qasm.lowering.legacy|liss_0596_guard_support.py, liss_0604_history.py, liss_0605_history.py, liss_0606_retirement_support.py, test_liss_0604_legacy_migration.py|
|compiler.staqex.finite_binder_legacy|liss_0596_guard_support.py, liss_0604_history.py, liss_0605_history.py, liss_0606_retirement_support.py, test_liss_0604_legacy_migration.py|
|compiler.staqex.hir_legacy|liss_0596_guard_support.py, liss_0604_history.py, liss_0605_history.py, liss_0606_retirement_support.py, test_liss_0604_legacy_migration.py|
|compiler.staqex.pipeline_legacy|liss_0596_guard_support.py, liss_0604_history.py, liss_0605_history.py, liss_0606_retirement_support.py, test_liss_0583_repair_boundary_migration_red.py, test_liss_0604_legacy_migration.py|
|compiler.staqex.quantum_semantic_ir_legacy|liss_0596_guard_support.py, liss_0604_history.py, liss_0605_history.py, liss_0606_retirement_support.py, test_liss_0604_legacy_migration.py|
|compiler.staqex.runtime.evaluation.legacy_control_binding|liss_0596_guard_support.py, liss_0604_history.py, liss_0605_history.py, liss_0606_retirement_support.py, test_liss_0604_legacy_migration.py|
|compiler.staqex.scientific_semantic.legacy|liss_0593_guard_support.py, liss_0596_guard_support.py, liss_0605_history.py, liss_0606_retirement_support.py, test_liss_0593_pure_families_red.py, test_liss_0604_legacy_migration.py|
