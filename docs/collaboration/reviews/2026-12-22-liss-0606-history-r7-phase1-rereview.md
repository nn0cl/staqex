# LISS-0606 R7 Phase 1 Red R1・R2 再レビュー

2026-12-22 Feature Path。**人間がR1・R2補正済みテストと再レビュー結果を受入れ済み**。受入れ時に下記3件のSHA-256一致を確認。委任・バッチなし。Greenと削除・配送は未承認。

## 対象・判定

[仕様](../../specs/legacy-name-retirement.md)、[初回指摘](2026-12-22-liss-0606-history-r7-phase1-review.md)、[実行記録](2026-12-22-liss-0606-history-r7-phase1-red.md)、[trace](../traces/2026-12-18-liss-0606-legacy-audit.md)と補正後のtest_liss_0606_history.py、C06のcheck_complete_copy、認証・比較処理、JUnitを再読。host / same_context、独立レビューより分離が弱い。追加隔離条件・モデル指定なし。

- R1（R7-05/06）適用済み。同じ固定構成で明示入力と既定の集合を比較。3パスごとに欠落・変更、余分なパス、同数置換を検査。AssertionErrorの引数を単一タプル（semantic、原因、対象パス）として照合。同数置換は欠落を先に診断するテスト上の取り決め。内側のbuilderだけを変更した場合も従来の形状拒否を要求。既定呼出しで同じ変更の拒否を実測。比較関数に無関係な例外と別パスの例外を返させた8種類×2対照を全件検出し、入力差分も確認。
- R2（R7-01）適用済み。実際に認証した複製を使い、検査中の両変数不在と実関数への委譲を観測。正常・例外時の呼出し数と復元、元の再認証、別root拒否の理由を照合。各変数の退避を片方ずつ抑止した2対照を検出。合計18対照はテスト自体の検査であり実装の成功数には含めない。
- 補正対象はtests/test_liss_0606_history.pyのみ。既存の検査IDと固定比較、製品・旧8件は維持。1273行の検査ファイルは今回の1ファイル制約のため分割を見送り。製品の公開契約、依存方向に変更なし。追加指摘なし。

## 実行証跡

macOS arm64、Python 3.12.6、pytest 9.0.3。e1aa873c5aa75874279e04254ffe3ef14ea57ba5＋未コミットのR7テスト3件。複製専用親 7560cd6ca44f027456bf8eeb0c2ee629bf3dad81。各複製で候補と全bytes一致、clean。ローカル一時証跡 /private/tmp/r7fix.TG9FhYzh のcheck.py、controls.log、after*.xml、retry*.xml、隣接JUnit。候補SHA-256は次の通り。

- d4cd5053e90c0da820e82e7bbba610b83787aebb12103dca945fa76189da1bdb  tests/test_liss_0590_operator_guard_migration_red.py
- 4f68a95b8ffa12bae16235b8c6d7fb39e86cad1918060f34c7e16b0a591b946a  tests/test_liss_0606_history.py
- b08413ee3a03ef468cbe4fe24aef0c7f93a47fe8cf02a55a63a758e3e963ba8f  tests/test_liss_0606_legacy_retirement.py

|重点構成|一時HEAD|成功|Red|
|---|---|---:|---:|
|通常|作業ツリー|10|20|
|hir|42566275f31715d10c7011f4366c1e246970df10|10|20|
|AST|82cbdae3822407d765bb150d88afc43fe4141cfa|10|20|
|semantic|5729654b96457c42eba423f4f0723480668c34b5|10|20|
|全不在|f0fbf898beb62c04b1d030f90585950098118774|10|20|

各構成で従前23 IDの結果は一致。追加7 IDはすべて未実装引数のRed。内訳は既存9形状と入力対照等10件がsemantic_evidence未実装で停止、O09逆変換が1件。隣接41 IDは重複を除き40成功、0592 R06の固定比較1件がRedで前回と一致。選択内のskip・準備エラーなし。除外追加なし。

R7-09全blockingと全9構成は未実施。Greenでは19件が引数受付を越えて入力検証・内側の実測まで到達し、O09と0592も既存の期待値を維持して成功することを確認する。次はPhase 2 Greenの実装承認。対象はtests/liss_0596_guard_support.pyとtests/liss_0606_history.pyの2件。
