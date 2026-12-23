# LISS-0606 旧8モジュールの廃止判定

## Metadata

- Local issue ID: LISS-0606
- Status: History migration C08 retirement of all eight legacy modules approved, verification pending
- Phase: Feature Path / C08 retirement of all eight legacy modules approved, verification pending
- Type / priority: compatibility / P1
- Initial planning size: M
- Current planning size: M
- Owner: Codex host / human Adjudicator
- Branch: codex/liss-0606-legacy-retirement-audit
- Parent: [WP-0176](../work-plans/WP-0176-responsibility-split-batch-program.md)
- Depends on: LISS-0604、LISS-0605
- Specification: [C案と受入条件](../specs/legacy-name-retirement.md)、[M08 未使用検査](../specs/legacy-owner-migration.md)
- Evidence: [実行記録](../collaboration/traces/2026-12-18-liss-0606-legacy-audit.md)

## 判定

2026-12-18。main fc468cbf2431bd2264d27ca31fb03c54b23fee24。実装移行8/8、未使用確認0/8、削除可能0/8。外部の旧名importと保存済みデータの利用状況は全件不明。旧名を解決するテストと復元の依存は実在する。8ファイル合計251行。旧版の実装定義は残っていない。

## 旧名別の残存依存

compiler/staqex/ 相対。製品の静的import元と通常試験での旧名ロードは全行0。復元欄は旧名禁止時の失敗数 / 旧版の定義参照数。通常環境での復元失敗は全行0。テストはPythonの文字列候補ファイル数（うち直接import元）。履歴資料と文書は別集計で、参照ファイル数を示す。複数行の重複あり。

|旧名|行|移行先|復元|テスト|テスト資料|文書|
|---|---:|---|---:|---:|---:|---:|
|ast_nodes_legacy|3|ast_nodes|103/103|2 (0)|7|17|
|hir_legacy|49|hir_analysis|44/44|2 (0)|5|18|
|finite_binder_legacy|46|binder_lowering|41/41|3 (1)|5|13|
|quantum_semantic_ir_legacy|75|quantum_semantics|61/61|2 (0)|5|8|
|scientific_semantic/legacy|7|scientific_semantic/assembly|28/28|7 (1)|7|15|
|backend/qasm/lowering/legacy|35|backend/qasm/lowering/dispatch|28/28|2 (0)|5|9|
|pipeline_legacy|25|compilation|21/21|7 (3)|9|29|
|runtime/evaluation/legacy_control_binding|11|runtime/evaluation/when_binding|6/6|2 (0)|5|9|

[定義別の移行台帳](../collaboration/reviews/2026-12-17-liss-0604-post-migration.md)。旧パスを文字列で組み立てる検査もある。特に when_binding の旧名は履歴検査の文字列にも出現する。同名を含む登録関数への呼出しは旧モジュールのimportに含めない。

## C案　旧8モジュール名の互換保証を終了する計画

2026-12-18 人間がC案と旧8名のpickle復元・旧import保証の終了方針、Phase 0を承認。M08の未使用確認と削除前の人間判断を維持する。互換性変更を含むため、通常のリファクタ委任の対象外。人間の方針判断と個別ファイルの削除判断を分ける。

### 必要性と根拠

- fc468cbfまでのcompilerとscriptsに、pickleを直接使う保存・読込機能やプロセス並列化のための利用を確認できなかった。利用者のPythonコードや配布済みデータの有無は判定できない。ソース、CLI出力、QASM等の既存仕様は維持する。新しい保存形式や旧名リダイレクトは導入しない。
- 951e5426でPartialValueの定義移動時に保存名を維持し、342ea6ccでParseErrorの復元を修復。ebde7eb2では旧関数参照3件を固定。c92bbabaで旧8件の旧版→新版の互換性を明文化した。これらの履歴から要件を誰が最初に求めたかまでは断定しない。
- 終了候補は表の旧8名で記録されたPythonオブジェクトの復元保証に限定。現行名の往復、PartialValueの公開名、ParseErrorの例外・コピー・復元、legacyという語を含む実行機能は維持する。現行名の外側に旧型がネストされる保存物も影響する。
- 旧名の直接import、文字列ロード、再公開、モック、型の同一性は独立した判断項目。旧版pickleの扱いだけを変更してもファイル削除は不可。

### 実施順と受入条件

1. **方針決定**　対象8名の復元保証終了と旧名import終了はいずれも承認済み。既存の公開案内、外部利用者、配布範囲、保存物を確認し、不明分は明記して保留。必要な利用者には移行先の公開入口、廃止時期、旧環境での再生成・変換手順を提示する。明示判断後、M08、LISS-0593 F04、0604 M02/M03/M07、0605 D02と関連する仕様・ADRの適用範囲を照合し、変更する条項だけをレビューする。
2. **Phase 1 Red**　実装変更前に、新しい入口だけで成立するコンパイル、診断、実行、QASM、型同一性、パッチ先の呼出順と回数を固定。旧名を禁止した独立プロセスで未移行の利用箇所を検出する。旧経路を再導入した負例でも検査が失敗すること。旧版復元の終了は例外発生を必須とする仕様にはしない。
3. **Phase 2 移行**　旧8ファイルを残して先に利用者を移す。有限バインダーのprivate関数はfinite_binder、Parser・ParseError・ユニタリ検査はpipelineの現行入口と実際の呼出先を確認。科学意味解析の差し替えはassemblyで同じ呼出しを捕捉する。旧名が目的だった試験だけを承認済みの範囲で旧版複製に分離する。LISS-0593の保存済み3件、0604の332定義と6実体、過去の固定ハッシュを保全し、現行側の欠落・改変・余分なファイルの負例も維持する。
4. **Phase 3 廃止予行**　元ツリーを保持し、一時複製で各ファイル単独と8件同時に不在の構成を確認。新規プロセスでの起動、配布物、リポジトリ全体の参照、非対応入力、旧ASTへのフォールバックを確認。旧版複製専用の参照は別集計。現行側の依存がゼロになったものだけ、外部確認状況・残存リスク・切戻し方法とともに人間へ報告する。
5. **削除判断と最終検証**　明示承認されたファイルだけ削除。重点・関連テスト、全pytest、仕様検証、Repository sanity、差分検査を実SHAで再実施。未説明の差異、旧名への依存、未合意の互換性変更があれば停止し、対象ファイル・呼出側・検査を同じ単位で戻す。外部配送は別承認。

## Phase 1 Red レビュー

2026-12-18 新規2件の実行とレビュー、既存一覧の移行設計を人間が承認。[レビュー結果と設計](../collaboration/reviews/2026-12-18-liss-0606-phase1-red-review.md)。新規23成功、C01の1件がRed。初回は既存R06も新規2パス未登録により失敗。初回の受入れを保留。実装・削除は対象外。

2026-12-18 人間がR1–R3の範囲追加・修正・再レビューを承認。[R1–R3再レビュー](../collaboration/reviews/2026-12-18-liss-0606-phase1-rereview.md)でR06解消を確認。新規27成功、C01のみ想定Red。再レビュー時点では受入れ待ち。Phase 2と削除は別判断。

## 2026-12-18 Phase 1 Red acceptance

人間がR1–R3修正済みテストと再レビュー結果を受入れ。基準 fc468cbf、未コミットの対象3件は再レビュー記載のSHA-256と全件一致。CPython 3.12で新規28件と既存B08・R06を再実行し、29成功、test_c01_no_remaining_current_consumers のみ想定Red。旧名の参照候補14ファイルと動的な読み込み先の未確定26ファイルを分けて調べる。次は移行対象の確定。Phase 2実装・受入済みテストの変更・削除・配送の承認は含まない。

## 2026-12-18 Phase 2 依存調査

人間が調査・移行対象確定・実装を承認。[調査結果と引継ぎ](../collaboration/reviews/2026-12-18-liss-0606-phase2-dependency-audit.md)。14パスの移行と動的参照の検証に受入済み試験の変更が必要。C01のみRed。補正範囲の判断待ち。製品・試験・旧8ファイルは今回変更なし。

2026-12-18 LISS-0606のPhase 1補正・14件の範囲追加・C01修正・再レビューを人間が承認。[補正後の再レビュー](../collaboration/reviews/2026-12-18-liss-0606-phase1-migration-review.md)。重点350件成功、関連検査の既知失敗10件は再実行で全件成功。2026-12-18 人間が補正済みテストと再レビュー結果を受入れ。12件のSHA-256一致と旧8件の基準版との一致を確認。Phase 2再開を承認済み。旧8ファイルは保持。

2026-12-18 LISS-0606 [Phase 2検証](../collaboration/reviews/2026-12-18-liss-0606-phase2-verification.md)。全3,833件と仕様161件成功。配布元検査は未コミットの仕様書を拒否。同一内容のクリーンな一時複製で14項目成功。旧8ファイルの物理参照が残る。ローカルコミットと実SHAでの全blocking再検証を人間が承認。削除・配送は未承認。

2026-12-18 LISS-0606 実SHA 5faaec8c で全3,833件、仕様161件、sanity 14項目が成功。人間がPhase 3レビューと不在予行を承認。[全9構成の検証結果](../collaboration/reviews/2026-12-18-liss-0606-phase3-absence-review.md)。旧8ファイルを保持。実装移行8/8、未使用確認0/8、削除候補0/8。共有の履歴検査が現行の旧ファイルを必要とし、全構成で共通281件、一括不在で317件が不成功。次は履歴検査の一括移行範囲とPhase 0設計の判断。試験編集・削除・配送は含めない。

2026-12-18 LISS-0606 履歴検査の一括移行について、範囲追加とPhase 0設計開始を人間が承認。[H01–H12の判断資料](../collaboration/reviews/2026-12-18-liss-0606-history-phase0.md)。既存17件と新規2件を上限に、現行構成・固定版の履歴・予行を分離する案。2026-12-18 人間が履歴検査一括移行仕様H01–H12とPhase 0を受入れ。次はPhase 1 Red実行の承認。試験編集・削除は未承認。

2026-12-18 LISS-0606 履歴検査移行のPhase 1 Red実行と限定された既存検査の移行を人間が承認。[実行記録](../collaboration/reviews/2026-12-18-liss-0606-history-phase1-red.md)。新規59件中33件Red・26件成功、既存46件成功。次は試験レビュー。実装・削除は未承認。

2026-12-19 LISS-0606 [Phase 1 Redレビュー](../collaboration/reviews/2026-12-19-liss-0606-history-phase1-review.md)。人間の実施承認に基づき105件を再実行し前回と全ID・合否一致。追加対照で内部ID欠落、履歴取得元の取り違え、拒否理由の誤判定を検出。受入れ保留。次はR1–R3の試験限定修正・再実行・再レビューの判断。

2026-12-19 LISS-0606 [R1–R3再レビュー](../collaboration/reviews/2026-12-19-liss-0606-history-phase1-rereview.md)。承認済み試験3ファイルを補正。72成功・38想定Red。修正済み試験の受入れ待ち。実装・削除は未承認。

2026-12-19 LISS-0606 履歴検査一括移行。人間が[Phase 1 Red R1–R3修正済みテストと再レビュー結果](../collaboration/reviews/2026-12-19-liss-0606-history-phase1-rereview.md)を受入れ。基準 5faaec8c、対象3件のSHA-256一致。前回は72成功・38想定Red。今回は記録のみでテスト再実行なし。次はPhase 2 Green実装承認待ち。旧8ファイルの削除は別途人間が判断する。

2026-12-19 LISS-0606 [履歴検査 Phase 2検証・R4依頼](../collaboration/reviews/2026-12-19-liss-0606-history-phase2-r4-request.md)。補助実装と全blocking検証の人間承認を受け実施。固定後3894成功・3失敗。0583、0585、C01の読取変更は未実施。R4補正承認待ち。旧8件は維持。

2026-12-19 LISS-0606 [R4再レビュー](../collaboration/reviews/2026-12-19-liss-0606-history-r4-review.md)。人間が承認した3ファイルを補正、174件中170成功・4失敗。C01解消。複製先の欠落判定と0585の固定比較により受入れ保留。次はR5の範囲・設計判断。旧8ファイル維持。

2026-12-19 LISS-0606 [R5設計](../collaboration/reviews/2026-12-19-liss-0606-history-r5-phase0.md)。範囲と調査・設計開始を人間が承認。0583/0585原本と0604・0596の固定入力を照合。補助3件・試験2件を上限に提案。R5-01–08とPhase 0受入れ待ち。今回の試験実行・実装変更・削除なし。

2026-12-19 LISS-0606 人間が[R5-01–08と5ファイル限定方針](../collaboration/reviews/2026-12-19-liss-0606-history-r5-phase0.md)をPhase 0として受入れ。Phase 1 Red実行承認待ち。R4の4件は未解決。テスト変更・実装再開・旧8件の削除は含まない。

2026-12-19 LISS-0606 [R5 Phase 1 Red実行結果](../collaboration/reviews/2026-12-19-liss-0606-history-r5-phase1-red.md)。人間の承認により試験2ファイルだけを補正。183件中170成功、想定Red13（R4継続4・新規試験8・C01追加条件1）。動的344件は独立実行成功。次はテストレビュー実施承認。補助実装・旧8件は維持。

2026-12-19 LISS-0606 [R5 Phase 1 Redテストレビュー](../collaboration/reviews/2026-12-19-liss-0606-history-r5-phase1-review.md)。人間の実施承認により183件を再実行。170成功・13想定Red、前回の全ID・合否一致。R5-06逆方向の不一致とR5-02対象外混入の検出不足で受入れ保留。次は試験1ファイルの補正・再実行・再レビュー判断。

2026-12-19 LISS-0606 [R5 Red補正・再レビュー](../collaboration/reviews/2026-12-19-liss-0606-history-r5-phase1-rereview.md)。人間の承認により試験1ファイルを補正。187件中174成功・13想定Red。既存183件の結果一致、追加4件成功、誤動作8通りを検出。前回の指摘2件を解消し、補正済み試験の受入れ待ち。実装再開は別承認。

2026-12-19 LISS-0606 人間が[R5 Phase 1 Red補正済みテストと再レビュー結果](../collaboration/reviews/2026-12-19-liss-0606-history-r5-phase1-rereview.md)を受入れ。テスト2件と補助3件のSHA-256一致。前回は174成功・13想定Red。今回は記録のみ。次はPhase 2 Greenの補助3ファイル実装再開・全blocking検証の承認待ち。旧8件の削除は別途人間が判断する。

2026-12-19 LISS-0606 [R5 Phase 2 Green検証](../collaboration/reviews/2026-12-19-liss-0606-history-r5-phase2-verification.md)。人間が補助3件の実装再開・全blocking検証を承認。対象187件、通常全3910件、仕様161件、一時複製のsanity 14項目成功。次はローカルコミット・実SHA再検証の承認待ち。旧8件を維持。

2026-12-20 LISS-0606 R5。人間がローカルコミットと実SHAでの全blocking再検証を承認。検証結果はコミット後の実行記録で確認する。Phase 3の9構成予行、旧8件の削除、外部配送は含まない。

2026-12-20 LISS-0606 [R5 Phase 3レビュー・9構成予行](../collaboration/reviews/2026-12-20-liss-0606-history-r5-phase3-absence-review.md)。人間の承認で実施。親1ccb75fdは3910成功。一括不在で164失敗・168準備エラー。H11未達、旧8件維持。次は申告元識別と残存読取の一括調査・Phase 0設計の範囲判断。

2026-12-20 LISS-0606 [R6 Phase 0設計](../collaboration/reviews/2026-12-20-liss-0606-history-r6-phase0.md)。人間が調査・設計開始を承認。既存9構成の記録を照合。人間がR6-01–09と最大10ファイルの修復方針をPhase 0で受入れ。Phase 1 Red実行は別途承認待ち。

2026-12-20 LISS-0606 [R6 Phase 1 Red実行結果](../collaboration/reviews/2026-12-20-liss-0606-history-r6-phase1-red.md)。人間が受入試験作成と既存入力準備修正を承認。7試験ファイルを変更、258件中231成功、新規20失敗、既存7失敗。次はテストレビュー実施承認。旧8件維持。

2026-12-20 LISS-0606 [R6 Phase 1 Redレビュー・既存7失敗の調査](../collaboration/reviews/2026-12-20-liss-0606-history-r6-phase1-review.md)。人間の実施承認で再検証。258 IDの成否一致、231成功・27失敗。拒否理由、複製後変異、子のID照合、履歴固定比較の補正が必要。受入れ保留。次は0604履歴補助1件追加を含む最大11件のPhase 0補足設計判断。旧8件維持。

2026-12-20 LISS-0606 [R6 Phase 0補足設計](../collaboration/reviews/2026-12-20-liss-0606-history-r6-phase0-amendment.md)。人間が一括修復範囲、0604履歴補助を含む最大11件と設計開始を承認。同日、人間がA01–A08と最大11ファイルの修復方針を受入れ。Phase 1補正実行は別承認。旧8件維持。

2026-12-20 LISS-0606 [R6 Phase 1 Red補正と再実行](../collaboration/reviews/2026-12-20-liss-0606-history-r6-phase1-correction.md)。人間の承認で3試験ファイルを補正。前回258 IDを維持し26件追加、235成功・49失敗。次は再レビュー実施承認。旧8件維持。

2026-12-20 LISS-0606 [R6 A01–A08再レビュー](../collaboration/reviews/2026-12-20-liss-0606-history-r6-phase1-rereview.md)。人間の再レビュー実施承認。284件の成否一致、235成功・49失敗。A07の無変更となる負例を確認、A06の位置照合も補強推奨。受入れ保留。次は範囲内の試験2件の補正・再実行判断。旧8件維持。

2026-12-20 LISS-0606 [R6 A06・A07補正と再レビュー](../collaboration/reviews/2026-12-20-liss-0606-history-r6-a06-a07-rereview.md)。人間の承認で2試験ファイルを補正。前回284件の成否一致、追加3件成功。238成功・49 Red。指摘解消。人間が補正済みテストと再レビュー結果をPhase 1 Redとして受入れ。Phase 2 Green実装は別途承認待ち。旧8件維持。

2026-12-21 LISS-0606 [R6 Phase 2実装と全blocking](../collaboration/reviews/2026-12-21-liss-0606-history-r6-phase2-verification.md)。補助4件の実装を人間が承認。重点285/287、全件3975/3977成功。C01の単独・一括不在でO07とF06が失敗。Green未達。次は残存依存の範囲追加・Phase 0補足設計判断。旧8件維持。

2026-12-21 LISS-0606 [R6 O07・F06補足設計](../collaboration/reviews/2026-12-21-liss-0606-history-r6-inventory-phase0.md)。人間が調査・設計を承認。Phase 2は2失敗で中断中。同日、人間がI01–I10と最大14ファイルの修復方針をPhase 0で受入れ。設計時SHA-256は14/14一致。Phase 1実行は別判断。旧8件は維持。

2026-12-21 LISS-0606 [I01–I10 Phase 1 Red実行記録](../collaboration/reviews/2026-12-21-liss-0606-history-r6-inventory-phase1-red.md)。人間の実行承認に基づき5試験ファイルを変更。319件中291成功・28失敗。旧8件維持。次はテストレビュー実施承認。受入れとPhase 2再開は別判断。

2026-12-21 LISS-0606 [I01–I10 Redレビュー](../collaboration/reviews/2026-12-21-liss-0606-history-r6-inventory-phase1-review.md)。R1–R3の試験1ファイル補正・再実行・再レビュー承認待ち。受入れ保留。旧8件維持。

2026-12-21 LISS-0606 [I01–I10 R1–R3再レビュー](../collaboration/reviews/2026-12-21-liss-0606-history-r6-inventory-phase1-rereview.md)。承認された1試験ファイルを補正。追加13成功、重点332件中304成功・28 Red。既存319件の成否不変。同日、人間が補正済みRedと再レビュー結果を受入れ（試験SHA-256 cd59db8dfd2297a5ae5fc7be3902832a420c4828b5c71649aa914db14c53e2cd）。Phase 2 Green実装再開・全blocking検証の承認待ち。旧8件維持。

2026-12-21 LISS-0606 [I01–I10 Phase 2検証](../collaboration/reviews/2026-12-21-liss-0606-history-r6-inventory-phase2.md)。補助3件で19件解消、重点323/332、全体4013/4022。既存の読取元固定と競合。Phase 1試験1件の補正・再実行・再レビュー承認待ち。旧8件維持。

2026-12-21 LISS-0606 [0591・0604読取元固定の補正と再レビュー](../collaboration/reviews/2026-12-21-liss-0606-history-r6-reader-phase1-rereview.md)。承認済み試験1件を補正。重点325/336成功、既存332件の成否不変。別複製の候補で11失敗を含む21件成功。同日、人間が0591・0604読取元固定の補正済みRedと再レビュー結果を受入れ。補助3件のPhase 2実装再開・全blocking検証は別承認待ち。旧8件維持。

2026-12-21 LISS-0606 [読取元Phase 2検証](../collaboration/reviews/2026-12-21-liss-0606-history-r6-reader-phase2.md)。重点336件成功、全体4025/4026。11件解消、G05の旧版直接比較で新規1失敗。G05とC01の試験2件補正・再実行・再レビュー承認待ち。旧8件維持。

2026-12-21 LISS-0606 [G05・C01補正と再レビュー](../collaboration/reviews/2026-12-21-liss-0606-history-r6-g05-c01-phase1-rereview.md)。承認済み試験2件を補正し重点338/338成功。同日、人間がG05・C01の補正済み試験と再レビュー結果を受入れ。Phase 2 Greenの全blocking再検証は承認待ち。旧8件維持。

2026-12-21 LISS-0606 [G05・C01補正後のPhase 2 Green](../collaboration/reviews/2026-12-21-liss-0606-history-r6-g05-c01-green.md)。未コミット状態で重点338/338、全体4027/4027、仕様161/161、sanity 14/14成功。同日、ローカルコミットと実SHAでの全blocking再検証を人間が承認。全9構成の予行は別工程。旧8件維持。

2026-12-21 LISS-0606 [R6 Phase 3 予行結果](../collaboration/reviews/2026-12-21-liss-0606-history-r6-phase3-absence-review.md)。e1aa873c 通常4027件成功。9構成すべて不合格、一括4012成功・15失敗。C06・O09・H05–H07の一括修復範囲とPhase 0設計開始の判断待ち。旧8件はすべて維持。

2026-12-22 LISS-0606 [R7 Phase 0設計](../collaboration/reviews/2026-12-22-liss-0606-history-r7-phase0.md)。人間が3原因の一括調査・設計開始を承認。e1aa873c の読取経路とO09固定SHAを確認。仕様・設計書・Issue・WP・traceのみ更新。同日、人間がR7-01–09と最大5ファイルの修復方針をPhase 0で受入れ。Phase 1 Red実行は別途承認待ち。

2026-12-22 LISS-0606 [R7 Phase 1 Red実行記録](../collaboration/reviews/2026-12-22-liss-0606-history-r7-phase1-red.md)。人間が再現・3テストファイル補正・受入テスト作成を承認。e1aa873cで5構成再現、補正後各10成功13失敗、隣接40成功1失敗。テストレビュー実施承認待ち。Green・削除・配送なし。

2026-12-22 LISS-0606 [R7 Phase 1レビュー](../collaboration/reviews/2026-12-22-liss-0606-history-r7-phase1-review.md)。same_context。e1aa873c＋3テストで通常24件の結果一致。比較入力の拒否理由と環境変数退避の見逃しを再現。R1・R2のテスト1ファイル補正・再実行・再レビュー承認待ち。実装・削除なし。

2026-12-22 LISS-0606 [R7 Phase 1再レビュー](../collaboration/reviews/2026-12-22-liss-0606-history-r7-phase1-rereview.md)。人間承認の1ファイル補正と再実行を完了。R1・R2の見逃し対照18件を検出。5構成各10成功20 Red、隣接40成功1 Red。補正済みテストの受入れ待ち。実装・削除なし。

2026-12-22 LISS-0606 [R7 Phase 1 Red受入れ](../collaboration/reviews/2026-12-22-liss-0606-history-r7-phase1-rereview.md)。人間がR1・R2補正済みテストと再レビュー結果を承認。3 SHA一致。Phase 2 Greenの補助2ファイル実装は承認待ち。削除・配送なし。

2026-12-22 LISS-0606 [R7 Phase 2 Green](../collaboration/reviews/2026-12-22-liss-0606-history-r7-phase2-green.md)。人間承認の補助2件を実装。重点353、全体4042、仕様161、複製sanity14成功。5構成各30成功。ローカルコミットと実SHA検証の承認待ち。旧8件保持。

2026-12-22 LISS-0606 [R7 Phase 3レビュー](../collaboration/reviews/2026-12-22-liss-0606-history-r7-phase3-absence-review.md)。承認済みコミットb0dbe3c8で通常4042成功、全9構成36378成功。仕様・sanityも成功。予行指定なしではC06が各旧パスの現物を要求。旧8件を保持。R7最終検証は下記のとおり承認済み。

2026-12-22 LISS-0606 R7。人間が最終検証とレビュー記録コミットを承認。親 b0dbe3c8 の全9構成のJUnit再照合結果は一致。記録コミット後にそのSHAで全blockingを再検証する。結果のローカル一時保存先は /private/tmp/r7final.gCExTFHq 。旧8件の削除・配送は対象外。

2026-12-22 LISS-0606 [R7最終レビュー受入れ](../collaboration/reviews/2026-12-22-liss-0606-history-r7-phase3-absence-review.md)。人間が72475facの最終結果を受入れ。全4042件、仕様161件、sanity 14項目、5構成の重点150件が成功。旧8件保持。通常検査の移行設計は範囲承認待ち。削除・配送は未承認。

2026-12-22 LISS-0606 [R8通常検査の移行設計](../collaboration/reviews/2026-12-22-liss-0606-history-r8-phase0.md)。人間承認の範囲は調査・Phase 0設計開始。72475facの検査経路を静的確認。同日、人間がR8-01–11と既存4ファイルを上限とする修正方針をPhase 0で受入れ。Phase 1 Red実行は別途承認待ち。廃止宣言の実配置・その後、人間が旧8件の一括削除と宣言の同時配置を承認。

2026-12-22 LISS-0606 [R8 Phase 1 Red実行記録](../collaboration/reviews/2026-12-22-liss-0606-history-r8-phase1-red.md)。人間の実行承認に基づき既存テスト2ファイルを変更。既存95成功、新規5成功・37失敗（うち8件は前段停止）。隔離廃止後の既存49件で準備エラー2件あり。テストレビュー実施承認待ち。実装・削除なし。

2026-12-22 LISS-0606 [R8 Redテストレビュー](../collaboration/reviews/2026-12-22-liss-0606-history-r8-phase1-review.md)。受入れ保留。R1–R3のテスト1ファイル補正・再実行・再レビュー承認待ち。

2026-12-22 LISS-0606 [R8 R1–R3補正・再レビュー](../collaboration/reviews/2026-12-22-liss-0606-history-r8-phase1-r1-r3-review.md)。承認対象の履歴テスト1件を補正。既存95成功、R8は8成功・判定差31・前段停止11。申告付き履歴対照3成功。人間のRed受入れ待ち。実装・削除なし。

2026-12-22 LISS-0606 [R8 R1–R3補正済みRed受入れ](../collaboration/reviews/2026-12-22-liss-0606-history-r8-phase1-r1-r3-review.md)。人間が承認。テスト2件のSHA-256一致を再確認。Phase 2補助2ファイルの実装・全blocking検証承認待ち。削除は別判断。

2026-12-22 LISS-0606 [R8 Phase 2 Green](../collaboration/reviews/2026-12-22-liss-0606-history-r8-phase2-green.md)。承認済み補助2件を実装。廃止前・隔離廃止後とも4092成功、仕様161成功、隔離sanity 14成功。旧8件維持。ローカルコミット・実SHA再検証承認待ち。

2026-12-22 LISS-0606 R8。人間がローカルコミットと実SHAでの全blocking再検証を承認。廃止後の通常構成は隔離複製でのみ検証。旧8件は保持し、Phase 3と配送は別判断。

2026-12-23 LISS-0606 [R8 Phase 3と全9構成の予行](../collaboration/reviews/2026-12-23-liss-0606-history-r8-phase3-absence-review.md)。e492f762で廃止前・正規宣言後の実SHA検証成功。申告付き9構成は各4092成功、仕様161・sanity 14成功。外部利用不明、旧8件保持。最終検証承認待ち。

2026-12-23 LISS-0606 R8。人間が最終検証とレビュー記録のコミットを承認。親 e492f762 の申告付き9構成の検証記録を再照合、全36828件成功。文書のみのコミット後、実SHAと隔離廃止後の両構成で全blockingを再実行する。旧8件は保持。ローカル一時証跡 /private/tmp/r8final.QWqSccPz 。

2026-12-23 LISS-0606 [R8最終レビュー受入れ](../collaboration/reviews/2026-12-23-liss-0606-history-r8-phase3-absence-review.md)。人間が c3f53519 の最終結果を受入れ。実SHA・隔離廃止後とも全4092件、仕様161件、sanity 14件成功。外部利用不明。旧8件を保持し、削除判断待ち。

2026-12-23 LISS-0606 C08・R8-11。人間が旧8件すべての物理削除、docs/testing/legacy-retirement.toml の同時配置、全blocking再検証を承認。親 c3f53519 で検証済みの隔離子 0dfb7d34 と同じ8削除・1追加を適用。旧名の外部importと旧pickleの復元は保証対象外。切戻しは同じ8件を親から復元して宣言を同時に撤回し、全件再検証する。実SHAの検証証跡は /private/tmp/liss0606-retire.m8F5hcvV 。外部配送は未承認。
