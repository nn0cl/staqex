# LISS-0606 R5 Phase 2 Green 検証記録

2026-12-19。Feature Path。人間が[補助3件の実装再開](2026-12-19-liss-0606-history-r5-phase0.md)と全blocking検証を承認。[受入れ済み試験](2026-12-19-liss-0606-history-r5-phase1-rereview.md)は変更していない。[R5-01–08](../../specs/legacy-name-retirement.md)の通常構成でGreen。host実行、same_context、独立レビュー・Phase 3は未実施。

## 変更

- tests/liss_0606_history.py は申告の取得と許可の検証を分離。直接の許可判定は別ルートを拒否し続ける。履歴読取時は申告元だけを再検証し、復活した対象を拒否。複製後の再読はローカルの改変・欠落をそのまま伝える。
- tests/liss_0604_history.py は0583・0585のR4の全バイトに対応する固定値を専用の集合に登録。該当パスと内容が一致する場合のみ従来の原本比較に渡す。既存のRETIREMENT_SHAとC01の指紋は維持。
- tests/liss_0596_guard_support.py は現物と入力の一致確認後、0585の承認済み内容について0604の原本とcarrier-04の一致を要求。carrier-16や他の比較は維持。
- 0606は239行。0604は315行、0596は2307行。後二者は履歴の許可一覧と比較を元の所有者に保つため、この限定修復では分割しない。0596の長さはPhase 3の可読性確認事項。compilerと旧8件に差分なし。

## 実行と比較

codex/liss-0606-legacy-retirement-audit、基準HEAD 5faaec8c52b130a9619ef12736d4cf12027bae82、未コミット。リポジトリ直下、macOS、Python 3.12.6、pytest 9.0.3。試験・補助5件は全件開始時と終了時に同一SHA-256。除外なし。

|検証|結果|
|---|---|
|前回RedのIDを単独再実行|13/13成功|
|前回のJUnitから独立抽出した対象ID|187/187成功。前回174成功・13失敗から全解消|
|参照元の確認|3補助の静的import 54箇所・20ファイル。新規Pythonプロセスで20件のimport成功|
|python3.12 -m pytest tests/ -q --tb=line|3910成功、失敗・エラー・スキップ0。2148.07秒。0583–0589、0591 P10・0592 R06、0593 F09/G07各pre/post、0596、0606を含む|
|JUnitのID比較|基準3833件と前回3897件に欠落なし。前回から履歴12件、旧名廃止1件の計13件追加|
|python3.12 tests/spec_verification/run_all.py|161/161成功|
|Repository sanity|配布テストのため、作業ツリーの変更25件を同一内容で反映した独立した一時複製でCIの14項目すべて成功。検証用HEAD 2cc57148a8b323a624de16337cb943142dd531aa。作業ブランチへのコミットなし|

一時証跡 /private/tmp/h606r5green.Hfo6j5ET の quick.xml、focused.xml、root.xml、spec.log、sanity.log、consumers、locked。検証記録と状態欄は実行後に追記。次の判断はローカルコミットと実SHAでの全blocking再検証。Phase 3での単独8通りと一括1通りの全件予行、外部利用と残存依存の報告、旧8件の削除判断は未実施。削除には別途人間の承認が必要。

## 検証対象 SHA-256

```
70b1d431cb8585953784b2527c16cdda6241cbc52a9807a96fdbf08d785ba9f3  tests/liss_0604_history.py
fc7a3a988c4742a5afe6fac3333bb4fd6d3f20ca1a82afc4e58fe84055bf29af  tests/liss_0606_history.py
83cbedb628f9c0e1730e32bdc2c3a4fa1092c676769ea3b98f4686d8ef58ebcb  tests/liss_0596_guard_support.py
3c2a71165c972c765b9be9feb704092bb6765c3cc479f41acbbda1eed41d67fa  tests/test_liss_0606_history.py
463839d4b5038b6aceb2e5a1b51bcd4dee5781334cbd800a6c1188ec40ebca2a  tests/test_liss_0606_legacy_retirement.py
```
