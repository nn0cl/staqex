# LISS-0606 R6 Phase 1 Red 実行記録

2026-12-20、Feature Path、host実行、same_contextレビュー予定。[設計](2026-12-20-liss-0606-history-r6-phase0.md)と[受入条件](../../specs/legacy-name-retirement.md)に基づき、人間が受入試験作成・既存検査の入力準備修正を承認。レビュー・受入れ・Phase 2・削除・配送は未承認。補助3件、製品、旧8件、fixture、Active-Red一覧を変更していない。テストレビュー未実施。

## 対照と制約

- R6-01–03、08。R5確定版を一時cloneで展開し、対象10件の現物だけを重ねた独立の親から共有cloneを作成。単独（AST）と全件の削除差分をGitで独立照合。4項目の申告と別に LISS_0606_REHEARSAL_HOST_FILE で外部JSONを渡す案を試験化。host/common/parent/pathsを親で先に固定しroot/headを結合。親と複製の各helperを別の隔離プロセスから読む。保護元情報の欠落・6項目の不一致を対照とする。
- R6-04–06。初回のBとの照合と、二次コピーの追記・削除を区別。0592 dependency_root、0593の旧定義読取と全量一覧、0596 C09変異前の新規ディレクトリ、0604の変異前入力のみを調整。複製後の再補充なし。0591、0592、0593、0596、0604の代表検査を実clone内で実行。
- R6-07。C01は0593の2件、0596と0604の各1件の完全パス・全バイトが一致する場合だけR5入力に戻して元の集約値と比較。別パス、切詰め、追記、改行差を検査。実際の動的観測は現物を使い、元のサイトと解決先を維持。子への環境継承は既存のまま。C01自体も複製内の実行に含めた。
- R6-09は後続ゲート。実SHAの全blocking、9構成、外部影響と未使用判定を今回の結果から推定しない。既存の300行超ファイルは既存検査と同居する範囲で変更し、新規ファイル禁止を維持。テスト隔離のためのGit commit-treeは一時cloneのみ。

## 実行結果

基準 1ccb75fd049f0e7223349fa3bd2b3876132b1297、未コミット、macOS、Python 3.12。ローカル証跡 /private/tmp/r606red.vAt8ZQaQ。pytest -q --tb=short。R5重点187と前回9構成の旧パスFileNotFoundErrorのIDを重複排除したprior 220件。初回211成功9失敗。動的import行番号を維持するよう入力準備の定義位置を変更し、C01の厳密な投影を追加。最終結果は6分割の0*.xmlと新規new.xml。prior.xmlは初回のみ。新規は0606の2試験ファイルを -k test_r6_ で選択。選択外108件は既存組で実行。

|対象|成功|失敗|準備エラー・skip|
|---|---:|---:|---:|
|既存220（重点187中184成功・3失敗を含む）|213|7|0|
|新規38|18|20|0|
|合計258|231|27|0|

新規の親照合は成功し複製側でroot拒否2件。初回履歴取得2件、実consumer 8組×2構成の16件でもroot拒否を観測。後段の改変・欠落検出は未到達。拒否対照14件は現状の一律拒否でも通るため、Greenで正常対照と対にして判定する。C01投影対照4件は成功。保護元そのもののHEAD移動、別の有効なGit保護元へのすり替え、共有worktreeの実物は新規負例で独立に再現していない。レビューで補強要否を確認する。

既存失敗は新規Redと区別する。0591 P10、0593 F09/G07各2件が0592_guard_migration_redの変更を拒否（5件）。0593 G01と0606 C01 familyが0593_pure_families_redの固定比較で失敗（2件）。H08とC01動的検査は再実行成功。tests/liss_0591_guard_support.py、tests/liss_0593_guard_support.py、tests/liss_0604_history.pyは現範囲外。固定比較を緩めず、レビューで移行箇所と追加範囲の要否を判断する。次はPhase 1 Redテストレビュー実施承認。実装再開不可。

## SHA-256（変更前 → 試験候補）

- tests/test_liss_0592_guard_migration_red.py
  `4524a168dc8e94d001e115fa116d8793a0cdf72e9e74300764c5798a986f5cea` → `fc7805027e4d226a12f89c07f1d7c25e164ca2152c096a789d88e72b2cbe94b0`
- tests/test_liss_0593_guard_composition_red.py
  `6b5021bf6cba776ac9a036562df0eaef9f7a96ddc58baa68e7b0b5caa887a0dc` → `09f30bd1399c7d448a9ad45209846072b363cea73bbc3ab7a719fe116878a048`
- tests/test_liss_0593_pure_families_red.py
  `792206621aab587e3851de831d028472adc4babddb5ddd1b1f764dede9b6872b` → `5d914e016f321bcfb4bb7412bd3a54aa552f95e3ee6227ba6bac83b8f8bca120`
- tests/test_liss_0596_residual_body_split_red.py
  `ebff564a1126d6d1c07b06b2a76f0dcac4561fd6a14634e93454cb827db41af4` → `f3e84ade41f6d86c4f865f69c83e50396cb2c0a3b863f6cd0879b7acc4c74e26`
- tests/test_liss_0604_legacy_migration.py
  `2b89cd989397854cf1023631df162e9862630e9b615dfa8b7fec62399b86ae57` → `2482a86224ab067414027449fcf7b9c89347c55a446ade898dfbd0d2c250068a`
- tests/test_liss_0606_history.py
  `3c2a71165c972c765b9be9feb704092bb6765c3cc479f41acbbda1eed41d67fa` → `33eaad2f4abe80bfc4f31f1abcf84d9415519bf481aa364ba5d203dcdfabe3a5`
- tests/test_liss_0606_legacy_retirement.py
  `463839d4b5038b6aceb2e5a1b51bcd4dee5781334cbd800a6c1188ec40ebca2a` → `76a11fcd45231ef6a38041b5f0a1a06bc1221f749c82d2470425dc4628b0686d`
