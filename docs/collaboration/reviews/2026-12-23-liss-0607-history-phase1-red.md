# LISS-0607 履歴検査の補正 Phase 1 Red

2026-12-23。Feature Path。人間の「では続けて」を、[受入済み補足仕様](2026-12-23-liss-0607-history-phase0.md)に列挙した次フェーズの作成・実行指示として扱った。基準 f10f9dfd、macOS arm64、Python 3.12.6。製品実装とプロジェクト規則案はこの作業で編集していない。

|対象|確認点|結果|
|---|---|---|
|test_liss_0607_history_boundary_red.py|v0.2.0のGit複製、現行R1、明示した元を持つ複製。過去向け結果の集合・bytes、現行ファイルを変えないこと、誤った元、余分・欠落・改変・旧名復活|9件は補助実装待ち。旧実物・候補・欠落などの準備を通過し、目的の判定の前で停止|
|test_liss_0583_guard_migration_red.py|旧実行モジュールの固定SHA-256を保持し、そのパスだけ旧世代の読取りを指定。他の隣接ファイルとContextの固定比較を保持|15成功、補助未実装1、共有Contextが現行候補のままの失敗1|
|test_liss_0588_closed_consumers_red.py|実際の単一・タプル束縛とDiracを、読み込んだ実装ファイルとAST引数の同一性で照合。欠落を無関係な呼出しで置換しても拒否。演算結果とスカラーの検査を維持|5成功|
|元のR1受入テスト|前回受入れたSHAと23件の挙動を維持|23成功|

合計54件、43件成功、11件失敗、収集エラー・スキップなし。4ファイルを python3.12 -m pytest -q --tb=short で実行し、その後0583と0588を最終差分で個別再実行。同じIDで結果を照合。失敗11件のうち10件は補助未実装、1件はContext固定比較の差。異常対照の拒否そのものは未検証。補助入口と診断の形、複製の由来、維持した旧検査をテストレビューで確認する。全blockingの再実行はGreenの検証対象。

## 対象SHA-256

    254fa33aa8c200ce68c482f36f92aa9bbe43210f7cc65c2b95c4f45039a3193d  tests/test_liss_0607_history_boundary_red.py
    aac2ba492e5654cfb91b79ac7e50a9b912833c32c27c53053c6d2d03f3300226  tests/test_liss_0583_guard_migration_red.py
    8349bde95ce8feb7af3bec32c74086a886238dc536ec4b253ca0fc751512c79b  tests/test_liss_0588_closed_consumers_red.py
    3505426a9f3743673dfc48be972a9e7cf2652afc3aee08ace5a3b5396112ab3a  tests/test_liss_0607_local_iteration_red.py
