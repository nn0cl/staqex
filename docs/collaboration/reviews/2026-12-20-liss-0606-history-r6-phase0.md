# LISS-0606 R6 Phase 0 設計と受入れ記録

Feature Path、host / same_context。人間が調査と設計開始を承認。[R6-01–09](../../specs/legacy-name-retirement.md)と下記最大10ファイルの修復方針を2026-12-20に人間が受入れ。テスト実行・変更、実装、削除、配送は未承認。次はPhase 1 Redの実行判断。

## 根拠と判断

[前回予行](2026-12-20-liss-0606-history-r5-phase3-absence-review.md)の親1ccb75fdと9件のJUnitを再集計。今回は再実行なし。全構成で各168件の準備エラー。_check_identityは配置先を保護元とするため複製内で自己拒否し、そこだけ外しても親と複製HEADを比較してしまう。保護元から起動する検証者を独立させる。保護元の指定は検証者が管理する複製外の記録とし、対象の申告から逆算しない。親側も終了時に同じ組を再確認する。通常の未申告実行には権限を与えない。Git共有clone以外への一般化や悪意のあるホスト対策は対象外。

旧パスのFileNotFoundErrorは延べ283件、14関数。0591が72、0592が36、0593 pureが6、同compositionが24、0596が121、0604が24。一括だけでは19件。これらは実行ごとの観測数で、独立した欠陥数ではない。短縮ログに完全な呼出経路はなく、初回の読取位置はRedで確定する。copied-root-inventory-isolationの教訓を適用し、入力一覧はBと現行Gitから独立照合する。

## 変更候補の上限

すべて tests/ 内。新規ファイルなし。Phase 1で受入試験と既存検査の入力準備、Phase 2で補助の実装を分ける。

- test_liss_0606_history.py で実プロセス境界と負例を追加。test_liss_0606_legacy_retirement.py はC01の子への検証情報の伝達と必要な厳密投影のみ。
- test_liss_0592_guard_migration_red.py の dependency_root が0591からも使われる。0591本体は検証のみ。
- test_liss_0593_pure_families_red.py と test_liss_0593_guard_composition_red.py の履歴入力準備。full_guard_root は現行Git列挙だけでは不在項目が列挙されない。
- test_liss_0596_residual_body_split_red.py の変更前の写しと test_liss_0604_legacy_migration.py の test_remaining_history_requires_complete_migration の入力準備。
- liss_0606_history.py に保護元照合と初回履歴入力を集約。liss_0606_retirement_support.py は現行検査の呼出境界、liss_0596_guard_support.py は predecessor_source_root 周辺の履歴用写しに限定。

計10ファイル。実際の変更は再現できた最小限。既存の固定比較を移行する必要があれば、変更前後の対象バイトをレビュー時に提示する。別の比較元の変更が必要なら範囲を再判断する。既存fixture、製品、CI、旧8件は変更しない。実装後も配置差異と外部利用の不明点はH12で別途扱う。
