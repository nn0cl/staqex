# LISS-0606 R6 I01–I10 Phase 1 Red R1–R3再レビュー

2026-12-21、Feature Path。人間が[前回の指摘](2026-12-21-liss-0606-history-r6-inventory-phase1-review.md)の一括補正、再実行、再レビューを承認。**R1–R3解消、Red受入れを推奨**。今回求める判断は補正済み試験の受入れのみ。実装、コミット、削除、配送は含まない。受入れ後のPhase 2再開は別承認。

[仕様I04・I09](../../specs/legacy-name-retirement.md)、[初回319件](2026-12-21-liss-0606-history-r6-inventory-phase1-red.md)、[Trace](../traces/2026-12-18-liss-0606-legacy-audit.md)。runtime-routing.tomlのhost / same_context。役割を切り替えて試験、仕様、実行証跡を再読。別コンテキストより独立性は弱い。追加の分離条件なし。

## 対象と判定

変更は tests/test_liss_0606_history.py だけ。SHA-256 は 9ed9697c1cb8958b400f0f941002f403ca5417e9735cb31a4ecdac672f9dc3bd から cd59db8dfd2297a5ae5fc7be3902832a420c4828b5c71649aa914db14c53e2cd へ。ほかの13件は前回と同一。実行前後14件一致。補助、製品、既存の履歴資料、旧8件は維持。

- R1 解消。933行以降。実行先から独立した完全ID表と照合。欠落、余剰、重複、入替え、別モジュールの5対照。前回の選択表と一致し、全120順列のうち正しい1通りだけを受理。前回の実F06 XMLをO07として渡すと拒否。copied-root-inventory-isolationを適用。
- R2 解消。939行以降。単一ID、終了値、failure・error・skippedを個別に検証。7対照。前回の終了0模擬XMLを再投入し3種すべて拒否。正常なF06のXMLは受理。
- R3 解消。1017行以降。専用cloneでcompiler/README.mdだけに改行を追加し、F06本体の該当パスのdigest行で1件失敗することを検証。復元後の同一IDの成功と親・子のcleanを確認。将来F06のassert式を変えた場合は到達箇所の判定も再確認する。

## 再実行と残件

codex/liss-0606-legacy-retirement-audit、1ccb75fd049f0e7223349fa3bd2b3876132b1297 上の未コミット候補、macOS、Python 3.12.6、pytest 9.0.3。ローカル証跡 /tmp/i123.ZGP3S3Qq の before、sha、pre.xml、run.py、keys、各JUnit、compare.py。python3.12 -B -m pytest -q --tb=short で追加13件成功後、重点332件を分割実行。304成功・28失敗、skip・準備エラー・ID重複なし。既存319件は291成功・28失敗で成否の変化なし。追加13件は再度全成功。

既存Redの内訳は前回から継続の全不在C01 1件、既存固定比較と先行失敗14件、I01–I10追加時の13件。全不在C01子は342/344。semantic読取、0591の一覧、0590・0593の世代別固定比較が残る。先行失敗で未到達の負例はGreenで再確認。今回の補正に新たな阻害指摘なし。I10の全blocking、実SHA検証、全9構成は未実施。削除可否は未判定。

## Phase 1 Red 受入れ

2026-12-21、人間がI01–I10のR1–R3補正済み試験と再レビュー結果を承認。対象14件のSHA一致と保存済みJUnitの再集計を確認。28件のRedは未解消。Phase 2 Greenの実装再開と全blocking検証は別承認。旧8件は維持。
