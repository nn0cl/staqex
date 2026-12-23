# LISS-0606 R6 Phase 1 Red補正実行記録

2026-12-20、Feature Path、host / same_context。人間が[A01–A08](2026-12-20-liss-0606-history-r6-phase0-amendment.md)の試験補正と再実行を承認。再レビュー未実施。次は再レビュー実施の判断。受入れ、補助実装、削除、配送を含まない。

## 実施内容

- A01–A02。保護元の別名、同一Git共通ディレクトリ、同一SHAの別ホスト、専用親のHEAD移動を検査。共通ディレクトリは一時cloneのcommondirを使って再現し、利用者の作業ツリーを共有していない。14負例は項目ごとに理由と対象を照合。外部記録なしの期待理由はanchor-missing、各項目の不一致はanchor-と項目名。実装前の応答は全てroot。親からの直接判定では共通ディレクトリの複製まで許可された。
- A03。独立したBのコピーで追記、削除、例外のfilenameと再補充なしを検査。2件成功。元の初回取得を含む2件はRedのまま。
- A04。R5のJUnitから8組27 IDを固定し、補足設計の独立指紋と照合。欠落・余剰・重複・同数置換・モジュール違い・skip・失敗・エラー・終了値の対照を含む10件成功。実際の子16件は未解消のため、全件成功時の照合は未到達。
- A05–A06。R5のGit原本から0604比較一覧を独立に取得。0592の追加と0592・0593の世代別比較は3件Red、変異2件成功。0593の先頭231行は候補235行から指定差分を一意に戻し、元の固定値、Git原本、変異対照で独立検証成功。G01本体は依然として先行失敗する。
- A07。0604のR5原本に2つの差分を適用したバイト列を試験内だけで構成。候補SHA-256は 2793dd8a8103fe2357e9b1d60272328e1c173c40c931a588a68fd8f88bbc808e。実ファイルはR5のままなので候補との一致はRed。一時入力の逆変換と不正入力対照は成功。C01の4入力中変更した0593 compositionのみ候補を更新。動的比較と既存の集約値を維持。
- A08。親に複写する既存11件の内容をGit原本と比較し、実差分が範囲内であることを確認。copied-root-inventory-isolationを適用。対象3ファイルは順に0593 composition 971行、0606 history 892行、0606 legacy retirement 647行。今回は新規ファイルを認めない範囲のため既存検査と同居。分割判断は別途必要。

## 実行結果

codex/liss-0606-legacy-retirement-audit、1ccb75fd049f0e7223349fa3bd2b3876132b1297 上の未コミット候補。macOS、Python 3.12.6、pytest 9.0.3。ローカル証跡 /private/tmp/r6a.J1r8CUgb。python3.12 -B -m pytest -q --tb=short、既存220はpriorとrun.pyで6分割、3ファイルの test_r6_ 64件はnew.xml。予備実行check.xmlは集計外。前回のJUnit 258 IDを全て確認。追加26 IDと合わせ284件、235成功・49失敗、準備エラー・skipなし。

|群|成功|Red|
|---|---:|---:|
|既存220（重点187は184成功）|213|7|
|前回のR6試験38|4|34|
|今回追加26|18|8|

[前回](2026-12-20-liss-0606-history-r6-phase1-review.md)の27失敗は継続。既存7件は0592の固定比較5件と0593の後期版比較2件。R6の20件は親・複製の不一致2、初回取得2、子16。成功からRedに変わった14件は拒否理由を強化した対照のみ。追加Redは共有判定1、ホスト差替え2、HEAD移動1、比較一覧1、世代別2、0604候補一致1。全blockingと9構成全件は後続ゲート。Green・削除可能の判定なし。

## 補正前後のSHA-256

- tests/test_liss_0593_guard_composition_red.py
  `09f30bd1399c7d448a9ad45209846072b363cea73bbc3ab7a719fe116878a048` → `5459e3a1f5c9dd23c7a8bf0257ed6c06b0e38d5b8c0479f24dd1a241da2feee2`
- tests/test_liss_0606_history.py
  `33eaad2f4abe80bfc4f31f1abcf84d9415519bf481aa364ba5d203dcdfabe3a5` → `5ff79f1dd8d962ebd04b528141db963c507f74236ff5a5a88f3c2c1408ef5b42`
- tests/test_liss_0606_legacy_retirement.py
  `76a11fcd45231ef6a38041b5f0a1a06bc1221f749c82d2470425dc4628b0686d` → `9fdafe9ee38c9dcb2efc4da0656cbbefb6131bdaf5d3adac65f114b17bc69b6a`
