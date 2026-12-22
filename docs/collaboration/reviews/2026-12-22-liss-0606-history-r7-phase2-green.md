# LISS-0606 R7 Phase 2 Green 実装と検証

2026-12-22、Feature Path、host / same_context。[仕様](../../specs/legacy-name-retirement.md) R7-01–09、[受入れ記録](2026-12-22-liss-0606-history-r7-phase1-rereview.md)、[作業記録](../traces/2026-12-18-liss-0606-legacy-audit.md)。人間が補助2ファイルの実装と全blocking検証を承認。作業ツリーの候補はGreen。実SHAでの再検証とPhase 3は未実施。

## 実装と範囲

- R7-05/06。0596のassert_successor_inventoryにキーワード専用の比較入力を追加。既定入力も同じ3パス・SHA比較を通す。欠落、余分、変更の順で原因とパスを返す。外側の入力は内側の実ファイルの形状検査後にだけ使用し、コピー経路でも渡す。認証・キャッシュ・実測の集合照合は維持。
- R7-03/04/07。0606のprior_operator_testでO09完全パスと候補SHAが一致するときだけ一意な2箇所を逆変換し、変更前のSHAを照合。O07の処理と既存の比較基準を維持。0591・0592のコピー、0593の履歴変換と0596の集合検査を含む隣接検査で確認。
- R7-01/02/08。受入れた3テストのSHAは不変。製品・旧8件・固定資料・除外設定は変更なし。既存の検査補助は2361行と363行。今回の2ファイル制限と履歴比較の境界を維持し、分割は対象外とした。

## 検証

macOS arm64、Python 3.12.6、pytest 9.0.3。codex/liss-0606-legacy-retirement-audit、e1aa873c5aa75874279e04254ffe3ef14ea57ba5 上の未コミット候補。実装SHA-256は以下の通り。

- 1c659f61140db726abb5ea6835b1cce4a3e6cbd09c26b2ef6fd9e1482e9de6b5  tests/liss_0596_guard_support.py
- 6954000e1d864ff296e51e71f9c48db1f892eb51117d5e6a5aa8d99b68c481ca  tests/liss_0606_history.py

|検証|結果|
|---|---|
|通常の重点・隣接|重点353/353（338＋追加15）、隣接41/41。全体の内数。既存Red 21 IDを全解消。C01隔離子は選択・各段階の344 ID固定照合に成功|
|構成別の重点|通常、hir、AST、semantic、全8不在で各30/30。テスト側5ファイルのみを載せた複製親 fbea4d06d1cf93846797ca8aa172e94f4124749e。各複製のHEADは下記証跡のrequest.jsonに記録|
|全体|python3.12 -B -m pytest tests/ の全収集IDを58グループで実行。全4042成功、全グループ終了値0。R6の4027 IDと追加15 IDに一致。新規失敗、除外、skip、準備エラーなし|
|仕様・固定入力|tests/spec_verification/run_all.py 161/161。読取元・改変拒否・6ファイル照合・旧8件保持のsmoke成功|
|CI Repository sanity|作業ツリーでは配布対象仕様書の未コミットを検出し13番目で停止。全差分15件のbytes一致を確認した一時複製 8d38fa98cda0e9ea9856d484f2d1c7d49581bfef で14/14成功。作業ブランチのコミット検証とは別扱い|

ローカル一時証跡 /private/tmp/r7green.xCYNQZpU のrun.py、groups.json、check.py、progress、各JUnit、spec.log、smoke.log、sanity.log、clean.log。実SHAで全blockingを再検証するにはローカルコミットの承認が必要。Phase 3で全9構成の全件予行とC07・H12を別途確認。旧8件の削除、外部配送は未承認。
