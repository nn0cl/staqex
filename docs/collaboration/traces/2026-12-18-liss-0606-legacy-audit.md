# LISS-0606 旧名依存の再検査

2026-12-18、Feature Path Phase 0、host / same_context。[Issueと判定](../../issues/LISS-0606-legacy-retirement-audit.md)。人間の事前判断条件とLISS-0604 M08を適用。LISS-0605の委任は引き継がない。

- main fc468cbf の履歴付き複製。移行前699ee028のcompilerをgit archiveで別途展開。両者を混ぜず、CPython 3.12の独立プロセスで検査した。既存の旧名ファイルは一切削除していない。
- 追跡3,133パスを対象に旧モジュール名、パス、親からのimportを検索。Pythonの関数内を含むimportをASTで絶対名に解決。テスト中の生成コード、動的import、履歴比較と文字列候補を照合。外部プロジェクトや非公開データは調査範囲外。
- tests/test_liss_0604_legacy_migration.py の OWNERS と observable を再利用。初期キャッシュに旧8件がないことを確認。通常時と全8名をsys.meta_pathで拒否した場合のゲート例、発展の拒否例、未定義名診断、QASM、seed 0のローカル実行の記録が一致。明示的な旧名importは拒否環境で8件とも失敗した。
- 移行前の144クラス・188関数を各々pickle化し、現行の通常環境で332/332復元。拒否時は332件とも当該旧名のModuleNotFoundError。実体6例 LitInt、HirSpan、_Context、SemanticId、CompileResult、EvolutionTargetProfile も通常時6/6、拒否時0/6。自前生成の試料だけを使用し、利用者の保存物は扱っていない。
- python3.12 -m pytest -q tests/test_liss_0604_legacy_migration.py tests/test_finite_binder_compatibility_facade.py tests/test_liss_0591_consumers_red.py tests/test_liss_0582_public_import_repair_red.py は92 passed。全体試験は未実施。実行コードとログは一時領域 /private/tmp/legacy606.5yOEDZ3v。旧名ロード禁止は物理削除に伴うパッケージ検出・配布の試験を代替しない。
- 適用した教訓は migration-boundary、copied-root-inventory-isolation、coverage-authority-boundary。通常経路の成功から旧版復元や外部の未使用を推定しない。次は互換性維持方式の設計判断。削除・テスト変更・外部配送なし。

## C案の設計追記

利用者からの依頼は計画作成まで。旧名を維持する案に代えて、復元保証とimport保証の終了を分けた提案をIssueへ記録した。現行契約と製品・検査は未変更。host / same_context。新規ADRの採択、移行実行、削除は未承認。

fc468cbfまでの完全履歴を対象に、compiler・scriptsのpickle関連の追加削除、Pythonのimport、multiprocessing・ProcessPoolExecutor利用候補、仕様とテストの導入履歴を検索した。追跡中の拡張子pkl、pickle、joblibのファイルは0件。tests/fixtures/liss_0593/baseline.json の legacy_callable_pickles はpickletoolsで命令を解析し、scientific_semantic.legacy の semantic_fingerprint、build_inspection、build_rejection の参照を確認。拡張子検索だけでは保存物の不存在は証明できない。LISS-0587のPartialValueとLISS-0592のParseErrorは独立した契約として維持する。旧名以外の機能に終了判断を波及させない。

## 2026-12-18 Phase 0 acceptance

人間が旧8名のpickle復元・import保証の終了方針とC案Phase 0を承認。直前の設計案に対する決定。[仕様](../../specs/legacy-name-retirement.md)にC01–C08を整理。migration-boundary、copied-root-inventory-isolation、phase-acceptance-boundaryに従い、旧版の証拠、現行利用者、物理削除判断を分離。製品、テスト、ADRは未変更。外部利用は不明。次は新規受入試験の実行承認。

## 2026-12-18 Phase 1 Red review

人間がRed実行、続いてテストレビュー・既存ファイル構成検査の移行設計を承認。[判定と再現結果](../reviews/2026-12-18-liss-0606-phase1-red-review.md)。same_contextでディスクから再確認。新規2件のSHAは実行時と同一。実ファイル一覧と合成一覧の差、文字列候補と稼働中の依存の区別、後継の固定範囲を確認した。copied-root-inventory-isolation、coverage-authority-boundary、phase-acceptance-boundaryを適用。R1–R3修正と再レビューが次の作業。テスト変更・実装・削除は未実施。

## 2026-12-18 Phase 1 Red R1–R3

人間が新規2件と0596の一覧2行の修正・再レビューを承認。[検証記録](../reviews/2026-12-18-liss-0606-phase1-rereview.md)。独立したGit履歴との一覧比較、未知の動的参照の保留、旧8パス保護を適用。same_contextで再確認。既存検査49件と関連310件が成功、新規27件成功・C01のみ想定Red。受入れ待ち。実装・旧ファイル削除は未承認。

## 2026-12-18 Phase 1 Red acceptance

人間がR1–R3修正済みテストと再レビュー結果を受入れ。基準 fc468cbf、未コミットの対象3件は再レビュー記載のSHA-256と全件一致。CPython 3.12で新規28件と既存B08・R06を再実行し、29成功、test_c01_no_remaining_current_consumers のみ想定Red。旧名の参照候補14ファイルと動的な読み込み先の未確定26ファイルを分けて調べる。次は移行対象の確定。Phase 2実装・受入済みテストの変更・削除・配送の承認は含まない。

## 2026-12-18 Phase 2 依存調査

人間が調査・移行対象確定・実装を承認。[調査結果と引継ぎ](../reviews/2026-12-18-liss-0606-phase2-dependency-audit.md)。14パスの移行と動的参照の検証に受入済み試験の変更が必要。C01のみRed。補正範囲の判断待ち。製品・試験・旧8ファイルは今回変更なし。

2026-12-18 LISS-0606のPhase 1補正・14件の範囲追加・C01修正・再レビューを人間が承認。[補正後の再レビュー](../reviews/2026-12-18-liss-0606-phase1-migration-review.md)。重点350件成功、関連検査の既知失敗10件は再実行で全件成功。2026-12-18 人間が補正済みテストと再レビュー結果を受入れ。12件のSHA-256一致と旧8件の基準版との一致を確認。Phase 2再開を承認済み。旧8ファイルは保持。

2026-12-18 LISS-0606 [Phase 2検証](../reviews/2026-12-18-liss-0606-phase2-verification.md)。全3,833件と仕様161件成功。配布元検査は未コミットの仕様書を拒否。同一内容のクリーンな一時複製で14項目成功。旧8ファイルの物理参照が残る。ローカルコミットと実SHAでの全blocking再検証を人間が承認。削除・配送は未承認。

2026-12-18 LISS-0606 実SHA 5faaec8c で全3,833件、仕様161件、sanity 14項目が成功。人間がPhase 3レビューと不在予行を承認。[全9構成の検証結果](../reviews/2026-12-18-liss-0606-phase3-absence-review.md)。旧8ファイルを保持。実装移行8/8、未使用確認0/8、削除候補0/8。共有の履歴検査が現行の旧ファイルを必要とし、全構成で共通281件、一括不在で317件が不成功。次は履歴検査の一括移行範囲とPhase 0設計の判断。試験編集・削除・配送は含めない。

2026-12-18 LISS-0606 履歴検査の一括移行について、範囲追加とPhase 0設計開始を人間が承認。[H01–H12の判断資料](../reviews/2026-12-18-liss-0606-history-phase0.md)。既存17件と新規2件を上限に、現行構成・固定版の履歴・予行を分離する案。2026-12-18 人間が履歴検査一括移行仕様H01–H12とPhase 0を受入れ。次はPhase 1 Red実行の承認。試験編集・削除は未承認。

2026-12-18 LISS-0606 履歴検査移行のPhase 1 Red実行と限定された既存検査の移行を人間が承認。[実行記録](../reviews/2026-12-18-liss-0606-history-phase1-red.md)。新規59件中33件Red・26件成功、既存46件成功。次は試験レビュー。実装・削除は未承認。

2026-12-19 LISS-0606 [Phase 1 Redレビュー](../reviews/2026-12-19-liss-0606-history-phase1-review.md)。人間の実施承認に基づき105件を再実行し前回と全ID・合否一致。追加対照で内部ID欠落、履歴取得元の取り違え、拒否理由の誤判定を検出。受入れ保留。次はR1–R3の試験限定修正・再実行・再レビューの判断。

2026-12-19 LISS-0606 [R1–R3再レビュー](../reviews/2026-12-19-liss-0606-history-phase1-rereview.md)。承認済み試験3ファイルを補正。72成功・38想定Red。修正済み試験の受入れ待ち。実装・削除は未承認。

2026-12-19 LISS-0606 履歴検査一括移行。人間が[Phase 1 Red R1–R3修正済みテストと再レビュー結果](../reviews/2026-12-19-liss-0606-history-phase1-rereview.md)を受入れ。基準 5faaec8c、対象3件のSHA-256一致。前回は72成功・38想定Red。今回は記録のみでテスト再実行なし。次はPhase 2 Green実装承認待ち。旧8ファイルの削除は別途人間が判断する。

2026-12-19 LISS-0606 [履歴検査 Phase 2検証・R4依頼](../reviews/2026-12-19-liss-0606-history-phase2-r4-request.md)。補助実装と全blocking検証の人間承認を受け実施。固定後3894成功・3失敗。0583、0585、C01の読取変更は未実施。R4補正承認待ち。旧8件は維持。

2026-12-19 LISS-0606 [R4再レビュー](../reviews/2026-12-19-liss-0606-history-r4-review.md)。人間が承認した3ファイルを補正、174件中170成功・4失敗。C01解消。複製先の欠落判定と0585の固定比較により受入れ保留。次はR5の範囲・設計判断。旧8ファイル維持。

2026-12-19 LISS-0606 [R5設計](../reviews/2026-12-19-liss-0606-history-r5-phase0.md)。範囲と調査・設計開始を人間が承認。0583/0585原本と0604・0596の固定入力を照合。補助3件・試験2件を上限に提案。R5-01–08とPhase 0受入れ待ち。今回の試験実行・実装変更・削除なし。

2026-12-19 LISS-0606 人間が[R5-01–08と5ファイル限定方針](../reviews/2026-12-19-liss-0606-history-r5-phase0.md)をPhase 0として受入れ。Phase 1 Red実行承認待ち。R4の4件は未解決。テスト変更・実装再開・旧8件の削除は含まない。

2026-12-19 LISS-0606 [R5 Phase 1 Red実行結果](../reviews/2026-12-19-liss-0606-history-r5-phase1-red.md)。人間の承認により試験2ファイルだけを補正。183件中170成功、想定Red13（R4継続4・新規試験8・C01追加条件1）。動的344件は独立実行成功。次はテストレビュー実施承認。補助実装・旧8件は維持。

2026-12-19 LISS-0606 [R5 Phase 1 Redテストレビュー](../reviews/2026-12-19-liss-0606-history-r5-phase1-review.md)。人間の実施承認により183件を再実行。170成功・13想定Red、前回の全ID・合否一致。R5-06逆方向の不一致とR5-02対象外混入の検出不足で受入れ保留。次は試験1ファイルの補正・再実行・再レビュー判断。

2026-12-19 LISS-0606 [R5 Red補正・再レビュー](../reviews/2026-12-19-liss-0606-history-r5-phase1-rereview.md)。人間の承認により試験1ファイルを補正。187件中174成功・13想定Red。既存183件の結果一致、追加4件成功、誤動作8通りを検出。前回の指摘2件を解消し、補正済み試験の受入れ待ち。実装再開は別承認。

2026-12-19 LISS-0606 人間が[R5 Phase 1 Red補正済みテストと再レビュー結果](../reviews/2026-12-19-liss-0606-history-r5-phase1-rereview.md)を受入れ。テスト2件と補助3件のSHA-256一致。前回は174成功・13想定Red。今回は記録のみ。次はPhase 2 Greenの補助3ファイル実装再開・全blocking検証の承認待ち。旧8件の削除は別途人間が判断する。

2026-12-19 LISS-0606 [R5 Phase 2 Green検証](../reviews/2026-12-19-liss-0606-history-r5-phase2-verification.md)。人間が補助3件の実装再開・全blocking検証を承認。対象187件、通常全3910件、仕様161件、一時複製のsanity 14項目成功。次はローカルコミット・実SHA再検証の承認待ち。旧8件を維持。

2026-12-20 LISS-0606 R5。人間がローカルコミットと実SHAでの全blocking再検証を承認。検証結果はコミット後の実行記録で確認する。Phase 3の9構成予行、旧8件の削除、外部配送は含まない。

2026-12-20 LISS-0606 [R5 Phase 3レビュー・9構成予行](../reviews/2026-12-20-liss-0606-history-r5-phase3-absence-review.md)。人間の承認で実施。親1ccb75fdは3910成功。一括不在で164失敗・168準備エラー。H11未達、旧8件維持。次は申告元識別と残存読取の一括調査・Phase 0設計の範囲判断。

2026-12-20 LISS-0606 [R6 Phase 0設計](../reviews/2026-12-20-liss-0606-history-r6-phase0.md)。人間が調査・設計開始を承認。既存9構成の記録を照合。人間がR6-01–09と最大10ファイルの修復方針をPhase 0で受入れ。Phase 1 Red実行は別途承認待ち。

2026-12-20 LISS-0606 [R6 Phase 1 Red実行結果](../reviews/2026-12-20-liss-0606-history-r6-phase1-red.md)。人間が受入試験作成と既存入力準備修正を承認。7試験ファイルを変更、258件中231成功、新規20失敗、既存7失敗。次はテストレビュー実施承認。旧8件維持。

2026-12-20 LISS-0606 [R6 Phase 1 Redレビュー・既存7失敗の調査](../reviews/2026-12-20-liss-0606-history-r6-phase1-review.md)。人間の実施承認で再検証。258 IDの成否一致、231成功・27失敗。拒否理由、複製後変異、子のID照合、履歴固定比較の補正が必要。受入れ保留。次は0604履歴補助1件追加を含む最大11件のPhase 0補足設計判断。旧8件維持。

2026-12-20 LISS-0606 [R6 Phase 0補足設計](../reviews/2026-12-20-liss-0606-history-r6-phase0-amendment.md)。人間が一括修復範囲、0604履歴補助を含む最大11件と設計開始を承認。同日、人間がA01–A08と最大11ファイルの修復方針を受入れ。Phase 1補正実行は別承認。旧8件維持。

2026-12-20 LISS-0606 [R6 Phase 1 Red補正と再実行](../reviews/2026-12-20-liss-0606-history-r6-phase1-correction.md)。人間の承認で3試験ファイルを補正。前回258 IDを維持し26件追加、235成功・49失敗。次は再レビュー実施承認。旧8件維持。

2026-12-20 LISS-0606 [R6 A01–A08再レビュー](../reviews/2026-12-20-liss-0606-history-r6-phase1-rereview.md)。人間の再レビュー実施承認。284件の成否一致、235成功・49失敗。A07の無変更となる負例を確認、A06の位置照合も補強推奨。受入れ保留。次は範囲内の試験2件の補正・再実行判断。旧8件維持。

2026-12-20 LISS-0606 [R6 A06・A07補正と再レビュー](../reviews/2026-12-20-liss-0606-history-r6-a06-a07-rereview.md)。人間の承認で2試験ファイルを補正。前回284件の成否一致、追加3件成功。238成功・49 Red。指摘解消。人間が補正済みテストと再レビュー結果をPhase 1 Redとして受入れ。Phase 2 Green実装は別途承認待ち。旧8件維持。

2026-12-21 LISS-0606 [R6 Phase 2実装と全blocking](../reviews/2026-12-21-liss-0606-history-r6-phase2-verification.md)。補助4件の実装を人間が承認。重点285/287、全件3975/3977成功。C01の単独・一括不在でO07とF06が失敗。Green未達。次は残存依存の範囲追加・Phase 0補足設計判断。旧8件維持。

2026-12-21 LISS-0606 [R6 O07・F06補足設計](../reviews/2026-12-21-liss-0606-history-r6-inventory-phase0.md)。人間が調査・設計を承認。Phase 2は2失敗で中断中。同日、人間がI01–I10と最大14ファイルの修復方針をPhase 0で受入れ。設計時SHA-256は14/14一致。Phase 1実行は別判断。旧8件は維持。

2026-12-21 LISS-0606 [I01–I10 Phase 1 Red実行記録](../reviews/2026-12-21-liss-0606-history-r6-inventory-phase1-red.md)。人間の実行承認に基づき5試験ファイルを変更。319件中291成功・28失敗。旧8件維持。次はテストレビュー実施承認。受入れとPhase 2再開は別判断。

2026-12-21 LISS-0606 [I01–I10 Redレビュー](../reviews/2026-12-21-liss-0606-history-r6-inventory-phase1-review.md)。R1–R3の試験1ファイル補正・再実行・再レビュー承認待ち。受入れ保留。旧8件維持。

2026-12-21 LISS-0606 [I01–I10 R1–R3再レビュー](../reviews/2026-12-21-liss-0606-history-r6-inventory-phase1-rereview.md)。承認された1試験ファイルを補正。追加13成功、重点332件中304成功・28 Red。既存319件の成否不変。同日、人間が補正済みRedと再レビュー結果を受入れ（試験SHA-256 cd59db8dfd2297a5ae5fc7be3902832a420c4828b5c71649aa914db14c53e2cd）。Phase 2 Green実装再開・全blocking検証の承認待ち。旧8件維持。

2026-12-21 LISS-0606 [I01–I10 Phase 2検証](../reviews/2026-12-21-liss-0606-history-r6-inventory-phase2.md)。補助3件で19件解消、重点323/332、全体4013/4022。既存の読取元固定と競合。Phase 1試験1件の補正・再実行・再レビュー承認待ち。旧8件維持。

2026-12-21 LISS-0606 [0591・0604読取元固定の補正と再レビュー](../reviews/2026-12-21-liss-0606-history-r6-reader-phase1-rereview.md)。承認済み試験1件を補正。重点325/336成功、既存332件の成否不変。別複製の候補で11失敗を含む21件成功。同日、人間が0591・0604読取元固定の補正済みRedと再レビュー結果を受入れ。補助3件のPhase 2実装再開・全blocking検証は別承認待ち。旧8件維持。

2026-12-21 LISS-0606 [読取元Phase 2検証](../reviews/2026-12-21-liss-0606-history-r6-reader-phase2.md)。重点336件成功、全体4025/4026。11件解消、G05の旧版直接比較で新規1失敗。G05とC01の試験2件補正・再実行・再レビュー承認待ち。旧8件維持。

2026-12-21 LISS-0606 [G05・C01補正と再レビュー](../reviews/2026-12-21-liss-0606-history-r6-g05-c01-phase1-rereview.md)。承認済み試験2件を補正し重点338/338成功。同日、人間がG05・C01の補正済み試験と再レビュー結果を受入れ。Phase 2 Greenの全blocking再検証は承認待ち。旧8件維持。

2026-12-21 LISS-0606 [G05・C01補正後のPhase 2 Green](../reviews/2026-12-21-liss-0606-history-r6-g05-c01-green.md)。未コミット状態で重点338/338、全体4027/4027、仕様161/161、sanity 14/14成功。同日、ローカルコミットと実SHAでの全blocking再検証を人間が承認。全9構成の予行は別工程。旧8件維持。

2026-12-21 LISS-0606 [R6 Phase 3 予行結果](../reviews/2026-12-21-liss-0606-history-r6-phase3-absence-review.md)。e1aa873c 通常4027件成功。9構成すべて不合格、一括4012成功・15失敗。C06・O09・H05–H07の一括修復範囲とPhase 0設計開始の判断待ち。旧8件はすべて維持。

2026-12-22 LISS-0606 [R7 Phase 0設計](../reviews/2026-12-22-liss-0606-history-r7-phase0.md)。人間が3原因の一括調査・設計開始を承認。e1aa873c の読取経路とO09固定SHAを確認。仕様・設計書・Issue・WP・traceのみ更新。同日、人間がR7-01–09と最大5ファイルの修復方針をPhase 0で受入れ。Phase 1 Red実行は別途承認待ち。

2026-12-22 LISS-0606 [R7 Phase 1 Red実行記録](../reviews/2026-12-22-liss-0606-history-r7-phase1-red.md)。人間が再現・3テストファイル補正・受入テスト作成を承認。e1aa873cで5構成再現、補正後各10成功13失敗、隣接40成功1失敗。テストレビュー実施承認待ち。Green・削除・配送なし。

2026-12-22 LISS-0606 [R7 Phase 1レビュー](../reviews/2026-12-22-liss-0606-history-r7-phase1-review.md)。same_context。e1aa873c＋3テストで通常24件の結果一致。比較入力の拒否理由と環境変数退避の見逃しを再現。R1・R2のテスト1ファイル補正・再実行・再レビュー承認待ち。実装・削除なし。

2026-12-22 LISS-0606 [R7 Phase 1再レビュー](../reviews/2026-12-22-liss-0606-history-r7-phase1-rereview.md)。人間承認の1ファイル補正と再実行を完了。R1・R2の見逃し対照18件を検出。5構成各10成功20 Red、隣接40成功1 Red。補正済みテストの受入れ待ち。実装・削除なし。

2026-12-22 LISS-0606 [R7 Phase 1 Red受入れ](../reviews/2026-12-22-liss-0606-history-r7-phase1-rereview.md)。人間がR1・R2補正済みテストと再レビュー結果を承認。3 SHA一致。Phase 2 Greenの補助2ファイル実装は承認待ち。削除・配送なし。

2026-12-22 LISS-0606 [R7 Phase 2 Green](../reviews/2026-12-22-liss-0606-history-r7-phase2-green.md)。人間承認の補助2件を実装。重点353、全体4042、仕様161、複製sanity14成功。5構成各30成功。ローカルコミットと実SHA検証の承認待ち。旧8件保持。

2026-12-22 LISS-0606 [R7 Phase 3レビュー](../reviews/2026-12-22-liss-0606-history-r7-phase3-absence-review.md)。承認済みコミットb0dbe3c8で通常4042成功、全9構成36378成功。仕様・sanityも成功。予行指定なしではC06が各旧パスの現物を要求。旧8件を保持。R7最終検証は下記のとおり承認済み。

2026-12-22 LISS-0606 R7。人間が最終検証とレビュー記録コミットを承認。親 b0dbe3c8 の全9構成のJUnit再照合結果は一致。記録コミット後にそのSHAで全blockingを再検証する。結果のローカル一時保存先は /private/tmp/r7final.gCExTFHq 。旧8件の削除・配送は対象外。

2026-12-22 LISS-0606 [R7最終レビュー受入れ](../reviews/2026-12-22-liss-0606-history-r7-phase3-absence-review.md)。人間が72475facの最終結果を受入れ。全4042件、仕様161件、sanity 14項目、5構成の重点150件が成功。旧8件保持。通常検査の移行設計は範囲承認待ち。削除・配送は未承認。

2026-12-22 LISS-0606 [R8通常検査の移行設計](../reviews/2026-12-22-liss-0606-history-r8-phase0.md)。人間承認の範囲は調査・Phase 0設計開始。72475facの検査経路を静的確認。同日、人間がR8-01–11と既存4ファイルを上限とする修正方針をPhase 0で受入れ。Phase 1 Red実行は別途承認待ち。廃止宣言の実配置・その後、人間が旧8件の一括削除と宣言の同時配置を承認。

2026-12-22 LISS-0606 [R8 Phase 1 Red実行記録](../reviews/2026-12-22-liss-0606-history-r8-phase1-red.md)。人間の実行承認に基づき既存テスト2ファイルを変更。既存95成功、新規5成功・37失敗（うち8件は前段停止）。隔離廃止後の既存49件で準備エラー2件あり。テストレビュー実施承認待ち。実装・削除なし。

2026-12-22 LISS-0606 [R8 Redテストレビュー](../reviews/2026-12-22-liss-0606-history-r8-phase1-review.md)。受入れ保留。R1–R3のテスト1ファイル補正・再実行・再レビュー承認待ち。

2026-12-22 LISS-0606 [R8 R1–R3補正・再レビュー](../reviews/2026-12-22-liss-0606-history-r8-phase1-r1-r3-review.md)。承認対象の履歴テスト1件を補正。既存95成功、R8は8成功・判定差31・前段停止11。申告付き履歴対照3成功。人間のRed受入れ待ち。実装・削除なし。

2026-12-22 LISS-0606 [R8 R1–R3補正済みRed受入れ](../reviews/2026-12-22-liss-0606-history-r8-phase1-r1-r3-review.md)。人間が承認。テスト2件のSHA-256一致を再確認。Phase 2補助2ファイルの実装・全blocking検証承認待ち。削除は別判断。

2026-12-22 LISS-0606 [R8 Phase 2 Green](../reviews/2026-12-22-liss-0606-history-r8-phase2-green.md)。承認済み補助2件を実装。廃止前・隔離廃止後とも4092成功、仕様161成功、隔離sanity 14成功。旧8件維持。ローカルコミット・実SHA再検証承認待ち。

2026-12-22 LISS-0606 R8。人間がローカルコミットと実SHAでの全blocking再検証を承認。廃止後の通常構成は隔離複製でのみ検証。旧8件は保持し、Phase 3と配送は別判断。

2026-12-23 LISS-0606 [R8 Phase 3と全9構成の予行](../reviews/2026-12-23-liss-0606-history-r8-phase3-absence-review.md)。e492f762で廃止前・正規宣言後の実SHA検証成功。申告付き9構成は各4092成功、仕様161・sanity 14成功。外部利用不明、旧8件保持。最終検証承認待ち。

2026-12-23 LISS-0606 R8。人間が最終検証とレビュー記録のコミットを承認。親 e492f762 の申告付き9構成の検証記録を再照合、全36828件成功。文書のみのコミット後、実SHAと隔離廃止後の両構成で全blockingを再実行する。旧8件は保持。ローカル一時証跡 /private/tmp/r8final.QWqSccPz 。

2026-12-23 LISS-0606 [R8最終レビュー受入れ](../reviews/2026-12-23-liss-0606-history-r8-phase3-absence-review.md)。人間が c3f53519 の最終結果を受入れ。実SHA・隔離廃止後とも全4092件、仕様161件、sanity 14件成功。外部利用不明。旧8件を保持し、削除判断待ち。

2026-12-23 LISS-0606 C08・R8-11。人間が旧8件すべての物理削除、docs/testing/legacy-retirement.toml の同時配置、全blocking再検証を承認。親 c3f53519 で検証済みの隔離子 0dfb7d34 と同じ8削除・1追加を適用。旧名の外部importと旧pickleの復元は保証対象外。切戻しは同じ8件を親から復元して宣言を同時に撤回し、全件再検証する。実SHAの検証証跡は /private/tmp/liss0606-retire.m8F5hcvV 。外部配送は未承認。
