# LISS-0606 R6 Phase 1 Red A06・A07補正と再レビュー

2026-12-20、Feature Path、host / same_context。人間が[前回の指摘](2026-12-20-liss-0606-history-r6-phase1-rereview.md)の試験2件の補正・再実行・再レビューを承認。[A06・A07](../../specs/legacy-name-retirement.md)の指摘は解消。Red試験の受入れを推奨する。2026-12-20、人間が補正済みテストと再レビュー結果をPhase 1 Redとして受入れ。Phase 2実装は別承認。補助本体・製品・旧8件・固定資料は変更せず、コミットや配送も行っていない。

## 変更と独立対照

- A06。0593の履歴検査は一覧取得末尾、追加4行、コピーのループ、make_shape呼出しを連続する1か所として照合する。元の231行の固定値を維持。コピー後への同数移動の負例を追加した。再レビューでR5 Git原本を取得し、4行を外した先頭231行の全232挿入位置を独立に照合。元の180行目直後だけが一致した。C01の当該候補の全バイト照合も同期し、元の集約値を維持。
- A07。正規のR5とR6候補を先に検証し、R5原本に戻した段階で各置換元が一意か、変異前後が異なるか、6件すべてが異なるかを確認する。R6固有の部分変更も無変更を許さない。独立した一時入力で両世代とも正常入力が通り、各6件の改変が該当パスで拒否された。0604補助の候補SHA-256は2793dd8a8103fe2357e9b1d60272328e1c173c40c931a588a68fd8f88bbc808eのまま。候補を導入した状態での全件成功は未確認。
- copied-root-inventory-isolationの教訓を適用し、期待値は独立したGit原本と前回のJUnitを使用。既存の990行・674行のテストファイル内で今回の履歴検査と負例をまとめた。2件限定のためファイル分割は行っていない。

## 再実行

codex/liss-0606-legacy-retirement-audit、1ccb75fd049f0e7223349fa3bd2b3876132b1297 上の未コミット候補。macOS、Python 3.12.6、pytest 9.0.3。ローカル証跡 /private/tmp/r6a67-dir の参照先に prior、run.py、0*.xml、new.xml、independent を保存。python3.12 -B -m pytest -q --tb=short で既存220 IDを6組、test_r6_を67件実行。予備10件成功は重複集計しない。

|群|成功|Red|
|---|---:|---:|
|既存220（重点187は184成功・3失敗）|213|7|
|R6の従前64|22|42|
|A06・A07追加3|3|0|
|合計287|238|49|

前回284件のclassname、name、成否は全件一致。準備エラー・skipなし。既存7件は0592の固定比較5件と0593の後期版比較2件。R6の42件は親と複製の不一致2、拒否理由14、初回読取2、子16、共通ディレクトリ・別保護元・親移動4、比較一覧・世代別3、0604候補一致1。子の正常終了後の判定など未到達箇所はGreenで確認する。通常全blocking・9構成全件は後続の判断対象。旧ファイル削除の判断は含まない。

## 今回の補正前後のSHA-256

- tests/test_liss_0593_guard_composition_red.py
  `5459e3a1f5c9dd23c7a8bf0257ed6c06b0e38d5b8c0479f24dd1a241da2feee2` → `1d9bebe65b2600e840635cb45f4c2c3cc9b358afc21e38bab6144abb37757504`
- tests/test_liss_0606_legacy_retirement.py
  `9fdafe9ee38c9dcb2efc4da0656cbbefb6131bdaf5d3adac65f114b17bc69b6a` → `be11c23bc04b4bb6beb7ad0ccc3c7b6b909c809b6661d640336fd415e219223b`

## 受入れ対象

基準1ccb75fdの未コミット候補。受入れ時に再レビュー実行時の7件のSHA-256とJUnit 287件（238成功・49 Red）を照合。次はPhase 2 Green実装の承認判断。旧8件の削除は別判断。

```text
fc7805027e4d226a12f89c07f1d7c25e164ca2152c096a789d88e72b2cbe94b0  tests/test_liss_0592_guard_migration_red.py
1d9bebe65b2600e840635cb45f4c2c3cc9b358afc21e38bab6144abb37757504  tests/test_liss_0593_guard_composition_red.py
5d914e016f321bcfb4bb7412bd3a54aa552f95e3ee6227ba6bac83b8f8bca120  tests/test_liss_0593_pure_families_red.py
f3e84ade41f6d86c4f865f69c83e50396cb2c0a3b863f6cd0879b7acc4c74e26  tests/test_liss_0596_residual_body_split_red.py
2482a86224ab067414027449fcf7b9c89347c55a446ade898dfbd0d2c250068a  tests/test_liss_0604_legacy_migration.py
5ff79f1dd8d962ebd04b528141db963c507f74236ff5a5a88f3c2c1408ef5b42  tests/test_liss_0606_history.py
be11c23bc04b4bb6beb7ad0ccc3c7b6b909c809b6661d640336fd415e219223b  tests/test_liss_0606_legacy_retirement.py
```
