# LISS-0606 R6 Phase 2 実装と全blocking検証

2026-12-21、Feature Path、host / same_context。人間が[受入済みRed](2026-12-20-liss-0606-history-r6-a06-a07-rereview.md)から補助4件の実装と全blockingを承認。**Green未達**。[R6-08](../../specs/legacy-name-retirement.md)に従って範囲外依存を報告する。テストの変更、削除、コミット、配送は今回実施していない。

## 検証と照合

codex/liss-0606-legacy-retirement-audit、1ccb75fd049f0e7223349fa3bd2b3876132b1297 上の未コミット候補。macOS、Python 3.12.6、pytest 9.0.3。実行12月20日、結果確認12月21日。ローカル証跡 /private/tmp/r6green.IJHVKAg9 の go.py、locked、root.xml、0*.xml、other.xml、single.xml、all.xml、paths.log、spec.log、sanity.log、consumers、smoke.log。全件開始時と終了後の11ファイルSHA一致。受入済み7試験のSHA一致。記録類は実行後に更新した。

|検証|結果|
|---|---|
|重点287 ID|285成功・2失敗。既存220全成功（重点187を含む）、R6は65/67。Red 49件中47解消、従前成功238件は維持|
|python3.12 -B -m pytest tests/ -q --tb=line|3975成功・2失敗、準備エラー・skip・除外なし。4389.61秒。独立JUnit比較でR5の3910件と追加67件に一致。重点と全件の失敗IDは同じ|
|python3.12 tests/spec_verification/run_all.py|161/161成功|
|Repository sanity|未コミット23パスを反映した検証専用複製73ab0466d9de2ac62c6565ee7adff2e08086a994で14/14成功。作業ブランチのコミットではない|
|参照元|静的import 69箇所・21ファイル。各プロセスで全21件のimportと読取元照合に成功|

## 変更

- tests/liss_0606_history.py は外部記録と申告を照合し、保護元・共通ディレクトリ・共有cloneの参照先・親HEADを確認。Bの独立fixtureと現行予行を区別。任意の複製先へ履歴取得権限を移さない。
- tests/liss_0606_retirement_support.py は旧8件の完全パスを共通化。tests/liss_0604_history.py は受入れ済み候補に一致。0592と0593の比較世代を分離した。
- tests/liss_0596_guard_support.py は履歴作成時に新規専用領域へ対象を準備。現行一式の写しは承認された不在集合と全ファイルのバイト一致を要求し、履歴比較は申告元に限定。既存の写しには復元しない。補助は順に313、325、326、2337行。4件限定のため分割を行わず、責務別の整理は別判断。

## 残存依存と次の判断

test_r6_05_08_real_consumers_inside_clone の single（AST）とall（8件）で、C01の隔離子が各342成功・2失敗。親の通常C01は成功。複製の申告拒否を通過したことで、元の検査の依存が現れた。

1. tests/test_liss_0590_operator_ownership_red.py O07 は49行でreadonly比較後、50–64行で実ディスク上のPythonファイルに旧8件を含む集合を要求。単独は64行で失敗。一括では先に scientific_semantic/legacy.py を tests/liss_0590_guard_support.py:264 が直接読み、FileNotFoundError。0596の with_predecessor_projection からの呼出経路を確認。
2. tests/test_liss_0593_pure_families_red.py F06 は318行のGit一覧と353行の旧8件を含む集合の等価比較が両構成で失敗。続く全パスのハッシュ比較は未到達。
3. 同じ比較方針を使う tests/liss_0591_guard_support.py の production_paths にも旧8件を確認。0591・0592と過去版の固定比較への波及を次の調査対象とする。ここは静的な候補で、今回の2失敗に加算しない。

0590の検査は承認済み11件の外。0593も受入済み試験でPhase 2の編集対象外。実ファイルの再作成、一覧の差替えや検査の除外は行わない。次はO07・F06、後段の読取と関連する固定比較をまとめて調査する範囲追加・Phase 0補足設計の判断。実際の変更上限は設計時に確定。全9構成のPhase 3は未実施、旧8件維持。

## 検証した補助のSHA-256

- `150d3adbad7c050007cb3f03a3aa618c434dec6e660e23422789805c3c4025a4  tests/liss_0596_guard_support.py`
- `2793dd8a8103fe2357e9b1d60272328e1c173c40c931a588a68fd8f88bbc808e  tests/liss_0604_history.py`
- `26587d2266e20689f3e3024d944104f2f63c5545b05b7b10dd9b5d2c268b8acd  tests/liss_0606_history.py`
- `f4fbed368d73bd5a3517bb6c6adad2e154b8fc4f93724ac2de09ccdf381c983e  tests/liss_0606_retirement_support.py`
