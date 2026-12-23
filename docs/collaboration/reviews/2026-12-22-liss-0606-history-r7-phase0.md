# LISS-0606 R7 Phase 0 設計・受入れ記録

Feature Path。人間の承認済み範囲はC06・O09・H05–H07と関連履歴検査の調査・設計。[仕様 R7-01–09](../../specs/legacy-name-retirement.md) と最大5ファイルの修復方針を2026-12-22に人間がPhase 0で受入れ。実装不可。Red実行、テストレビュー・受入れ、Greenは別判断。委任・実行バッチなし。host / same_context。製品境界、技術選択、ADRに変更なし。

## 根拠と変更候補

[R6予行](2026-12-21-liss-0606-history-r6-phase3-absence-review.md)の親を基準とする。テスト配下の既存5ファイルを上限とし、下記以外の変更が必要なら再設計。行番号は親の位置。

|段階|tests/ 以下|責務と照合先|
|---|---|---|
|Red|test_liss_0606_legacy_retirement.py|421・489行付近の完全コピー検査だけを局所分離。C01の集合・動的参照とC06の変異検出を維持。|
|Red|test_liss_0590_operator_guard_migration_red.py|55行のコピー元選択だけ。0588・0589の旧ASTを対象に既存historical_astを利用。通常経路の実ファイル、既存除外2件、全assertionを維持。|
|Red|test_liss_0606_history.py|294行の切替前後の入力準備、失敗診断、3群の正負対照。内側に外側の許可を渡さない。|
|Green|liss_0596_guard_support.py|1561行付近で暗黙に外側ROOTを再読取する依存をなくす。検証済み比較入力を明示的に受け取れるようにし、既存呼出しは既定動作を維持。|
|Green|liss_0606_history.py|0593 historical_carrier_bytesから呼ばれるprior_operator_testでO09の既知差分だけを逆変換。認証関数は変更しない。|

O09の現行SHA-256は 7c7f57a747b7d93a6ae15e2269a905c85f5bedf6953d167c6b6414ac8403026f で0591 baselineと一致。0591 historical_test_bytes、0592 old_migration、0593 historical_carrier_bytes、0596の合成と既存fixtureを読取専用で照合する。候補SHAはRedで独立固定する。既存比較がこの経路を通らない場合に広域の読取を置き換えない。

## 判定と引継ぎ

対象は予行と履歴入力だけ。通常の旧名不在拒否、現行製品と外部利用は変更対象外。copied-root-inventory-isolationはコピーへの権限非継承、migration-boundaryは世代別入力の固定、coverage-authority-boundaryは実際の比較到達と失敗理由の照合で適用する。既存15 IDの再現を編集前に採取し、入力準備だけで通る項目を人為的に失敗させない。Green用の未達条件と区別する。今回の確認は読取経路、既存SHA、文書整合のみ。テスト再実行なし。

再開時は[作業記録](../traces/2026-12-18-liss-0606-legacy-audit.md)、仕様、親SHA、作業差分を確認する。判断対象は5ファイル上限、検査強度の維持、二段階の再検証。次はPhase 1 Red実行の承認待ち。対象は上表のRed 3件とR7-08の再現・対照。実行後のレビューと受入れを要する。
