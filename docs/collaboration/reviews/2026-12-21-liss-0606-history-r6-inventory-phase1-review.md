# LISS-0606 R6 I01–I10 Phase 1 Red テストレビュー

2026-12-21、Feature Path。人間が承認した対象はレビュー実施のみ。**要補正、受入れ保留**。同一コンテキストで担当を切り替えて再読。runtime-routing.toml は host / same_context、追加ルーティング指定なし。別コンテキストより独立性は弱い。委任・実装許可なし。

[仕様](../../specs/legacy-name-retirement.md)・[14件の設計時基準](2026-12-21-liss-0606-history-r6-inventory-phase0.md)・[5試験の候補SHAと実行結果](2026-12-21-liss-0606-history-r6-inventory-phase1-red.md)・[Trace](../traces/2026-12-18-liss-0606-legacy-audit.md)。変更5件、実行記録、JUnit、readiness、copied-root-inventory-isolationの教訓を再確認。

## 判定と補正依頼

1. R1（I09、要補正）。tests/test_liss_0606_history.py:898–942 の実行先と期待classname/nameは同じ INVENTORY_NODES に由来する。通常の隔離親でO07の選択値のみF06に一時変更。実JUnitはF06の1件だがO07呼出が成功した。現在の表の5項目は正しい。今後の同数置換を拒否できるよう、5つのキーと完全IDの対応を選択表とは独立に固定し、欠落、余剰、重複、入替え、モジュール違いの負例を設ける。既存A04の27 IDには足さない。
2. R2（I09、要補正）。同関数は終了値とskippedだけを検査する。実F06のXMLにfailure、error、skippedを個別追加し、終了0の模擬結果で照合すると先頭2件を通過させた。通常のpytestが終了0で失敗したという観測ではない。既存check_consumer同様に3要素全てと終了値を独立検証し、正常1件との対照を固定する。
3. R3（I04、補強推奨）。同ファイル945行以降の追記後のSHA不一致はハッシュの変化だけを示す。実F06の拒否は前回の一時診断 negative.py で確認済み。通常の専用複製内で同一パスの内容だけを変更し、実F06が一覧照合後の指定パスのdigestで失敗すること、復元後の成功を恒久テストにする。共有親は編集しない。

## 照合結果

- macOS、Python 3.12.6、pytest 9.0.3、codex/liss-0606-legacy-retirement-audit、1ccb75fd049f0e7223349fa3bd2b3876132b1297 上の未コミット候補。実行記録の14 SHA一致。保存JUnitの再集計で319 ID一致、291成功・28失敗。従前2失敗は1解消・1継続、既存成功から14失敗、追加13失敗。skip・準備エラーなし。実施中のRedを除外しない。
- 今回はI02・I07・A04の重点18件を再実行し18成功。0596の一時合成先で旧1件欠損はFileNotFoundError、余分なPythonファイルは一覧で拒否。I01・I02・I06・I08について追加の阻害指摘なし。I03・I05の旧semantic読取と共有一覧、I07の0590/0593変更に対する既存固定比較はRedとして継続。0596の負例は先行エラーにより未到達。比較緩和不可。I10の全blocking・実SHA・全9構成は後続。319件の全再実行は今回実施していない。
- ローカル証跡 /tmp/r6review.I3ZURDxP の recheck.xml、check.log、extra.log、id2/selection.py、id2/output、id2/wrong_id/inventory.xml、id2/{failure,error,skipped}/inventory.xml。製品、試験、補助、旧8件に変更なし。実装構造・新規依存の変更なし。
- 次はPhase 1の試験1件（tests/test_liss_0606_history.py）内でR1–R3をまとめて補正、再実行、再レビューする承認。既存14件内。再レビュー後の受入れ、Phase 2、削除、配送は別判断。
