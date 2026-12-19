# LISS-0606 R5 Phase 1 Red 補正後の再レビュー

2026-12-19、Feature Path。人間が[前回の2指摘](2026-12-19-liss-0606-history-r5-phase1-review.md)に対する試験1ファイルの補正・再実行・再レビューを承認。**2指摘を解消。修正済みRed試験の受入れを推奨。** 受入れは人間の判断。Phase 2再開・実装、削除、コミット、配送は含まない。host / same_context、独立コンテキストより隔離は弱い。モデル指定・大規模変更の上書きなし。委任・batchなし。

## 対象と判定

[仕様H03・H04・R5-01–08](../../specs/legacy-name-retirement.md)、[設計](2026-12-19-liss-0606-history-r5-phase0.md)、[Red記録](2026-12-19-liss-0606-history-r5-phase1-red.md)、前回の指摘、実差分、0583・0585の入口、Bの0584 manifest、0591 Parserの複製条件、0596の照合、0606の観測と欠落検査、runtime-routingとレビュー手順を再読。基準5faaec8c52b130a9619ef12736d4cf12027bae82、codex/liss-0606-legacy-retirement-audit の未コミット作業ツリー。

- [tests/test_liss_0606_history.py](../../../tests/test_liss_0606_history.py) のみ補正。SHA-256 3c2a71165c972c765b9be9feb704092bb6765c3cc479f41acbbda1eed41d67fa。前回のもう1件 tests/test_liss_0606_legacy_retirement.py は 463839d4b5038b6aceb2e5a1b51bcd4dee5781334cbd800a6c1188ec40ebca2a のまま。補助3件と製品・旧8件は変更なし。497行は300行の目安を超える。今回は指定1ファイルに限り、入口・一覧・取得観測を別関数に集約。既存の観測補助と欠落検査を維持した。
- R5-06 解消。現物Bと入力R4の既存方向に加え、現物R4に対して入力Bと追記済みR4の両方で拒否理由と対象パスを照合。現物だけで受理する模擬処理を入力別に2通り試し、双方が検査で失敗した。実際の0596は不一致を正しく拒否し、その後の正規R4の照合が想定Red。
- R5-02 解消。独立一覧の教訓を適用。Bの固定資料と確認した後継一覧から0583は12件、0585はParser等を含む16件を照合。正常なコピーでパス集合、非リンク、全バイト一致を確認。コピー直後に余分な旧ASTを検出し、対象取得失敗時には同じ例外の伝播と未復元を検査。初回複製時の取得監視は既存の subprocess.check_output による git show B:path が対象。別の取得APIへ変更する場合は観測も再評価する。
- 入口ごとに旧ASTの混入、対象外Bの追加取得、Git失敗後の代替コピーを一時プロセスで模擬して6通りすべて検出。R5-06と合計8通り。模擬処理は作業ツリーへ保存していない。

## 検証と引継ぎ

Python 3.12.6 / pytest 9.0.3。リポジトリ直下で python3.12 -m pytest -q --tb=short に前回183 IDの一覧と追加2関数（各2入口）を指定した。187件中174成功、13想定Red、終了1。準備エラー・除外・スキップなし。JUnitの既存183 IDの合否と失敗メッセージ先頭行（一時パスを正規化）がすべて一致し、追加4件成功。R4継続4件、R5追加8件、C01の追加条件1件は未実装のまま。別実行で動的344件・31ファイル79箇所の解決先一致。全blocking・9構成予行は今回未実施。局所証跡 /private/tmp/h606r5fix.oPQSgWm6 の all.xml、all.log、replay.py、replay.log、dynamic.log。次はR4読取差分を含むR5補正済み試験の受入れ判断。その後、別承認でPhase 2実装と全blockingへ進む。
