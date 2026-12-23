# LISS-0606 Phase 1 補正・移行テスト再レビュー

[仕様](../../specs/legacy-name-retirement.md)・[依存調査](2026-12-18-liss-0606-phase2-dependency-audit.md)・[Issue](../../issues/LISS-0606-legacy-retirement-audit.md)・[Trace](../traces/2026-12-18-liss-0606-legacy-audit.md)

## 範囲と判定条件

人間が既存14件と0606の2件の範囲追加・補正実行・再レビューを承認。基準 fc468cbf2431bd2264d27ca31fb03c54b23fee24 の未コミット作業ツリー。macOS、CPython 3.12.6、pytest 9.0.3。実行host、再レビューsame_context。別コンテキストより独立性が低い。AI委任なし。仕様C01–C06、受入れ済みR1–R3、調査記録、テスト差分と実行結果を再読した。

- C01・C04　現行テスト9件を移行。finite_binder と binder_lowering の4関数、assemblyの呼出順・回数と例外、pipelineのParser・ParseError・ユニタリ検査を対象にした。生成コード・コールド起動を含む。
- C01　31ファイル79箇所はソース入力、呼出位置、観測した解決先集合を固定。独立したPythonで旧名を拒否し、実行経路のテストと基準生成を実施。未知入力、未観測、旧名混入、異なる解決先を拒否する。子プロセスすべての追跡や外部入力への一般化はしていない。行位置を含むため正当な移動も再照合が必要。
- パス照合だけの5件は入力を固定し、現行の実行時importとは別に管理。0604_historyのみ修正。0590・0591 guard_support、0604_ast_support、0583 repair_boundary_migration は変更不要。ファイル不在で成立するとは判断しない。C06は旧8ファイルを含む現行構成を保護する。
- C02・C03・C05　現行の公開型、動作、保存復元は0606で検査。過去の絞り込み条件や旧名での復元は固定版から実行。0593の3件と0604の332定義・6実体を保全。固定版の補助不足と単独起動時の定義順を修正。
- C06・継承検査　移行で過去の指紋検査が失敗。0604と0606の基準内容が同じ6件と、基準が違う0593の1件を分離。対象ごとの移行後バイト列が一致する場合だけGitの元データを返す。既存期待値は維持。追記の負例も検査。
- 構造　0606試験455行、補助320行。既存の厳密なファイル一覧と今回の2件の境界を維持。動的観測と履歴実行は別関数。製品変更なし。

## 承認対象のSHA-256

|ファイル|SHA-256|
|---|---|
|tests/liss_0604_history.py|c3e0df88bc17b4005a4ffc06f2ca8108c0c7502ad819d0f43912bfe210263fd5|
|tests/liss_0606_retirement_support.py|de4f3c374b8ff3a808d62be2d26af378f2cd1142037011902ebeb5cd6e1a4009|
|tests/test_finite_binder_compatibility_facade.py|2bd6d30b918f6c9c6eb30bf101dc8ad7ad81f4713108810857ecd103b7080e0d|
|tests/test_liss_0445_consumer_migration_red.py|8e4e4f8430c75377fe92a66a4f533f28bb46c2aae5e483ccef8ecfeb6e6c6484|
|tests/test_liss_0582_public_import_repair_red.py|74d3c544f1ad4d521bd4483732e68160d06bb50a66a7fe9f605469defa5cc4f0|
|tests/test_liss_0591_consumers_red.py|f3a3955a0158050d82e002ff62b7059cebda8aebd06454b43ccb8f062c2d93c2|
|tests/test_liss_0592_boundary_red.py|0956b66a49ae77c13f1cfc48d5af166b57dd93c1050b27b22f734f708bb747f8|
|tests/test_liss_0592_serialization_red.py|afd4da14ee1ab0e964fed6fcc4457d04d8e6fbfb248387219d5833328db2aeab|
|tests/test_liss_0593_pure_families_red.py|792206621aab587e3851de831d028472adc4babddb5ddd1b1f764dede9b6872b|
|tests/test_liss_0594_unitarity_family_red.py|cc661bf36c622cd9fd93bb3b24a74b2c46281835f14d50e0c29aaffc0378fc5e|
|tests/test_liss_0604_legacy_migration.py|2b89cd989397854cf1023631df162e9862630e9b615dfa8b7fec62399b86ae57|
|tests/test_liss_0606_legacy_retirement.py|a19a823f4320bc43bd5cfe842ab1c9bf424a601458f98a969b40708cc624e9aa|

## 検証と判断依頼

重点は0606と変更した9試験ファイルで350件成功。補正途中の058x・059x・0605関連実行は1,488成功・10失敗。P10、R06、F09前後、G01/G06、G07前後、F04復元3件の失敗IDを修正後に再実行し10件成功（755.57秒）。重複を合算しない。関連1,498件の最終状態での一括再実行と全blocking検証は未実施。除外登録なし。差分・文書・テストのライフサイクル検査は成功。

再レビューで確認した指摘は解消。2026-12-18 人間がPhase 1補正済みテストと再レビュー結果を受入れ。受入れ時に上記12件のSHA-256一致と旧8ファイルの基準版とのバイト一致を確認。Phase 2再開、Phase 3不在予行、削除判断、コミット・外部配送は含めない。削除候補の確定には物理パス依存、外部利用と切戻しの評価が残る。
