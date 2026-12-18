# LISS-0606 旧8モジュールの廃止判定

## Metadata

- Local issue ID: LISS-0606
- Status: Phase 2 commit verification
- Phase: Feature Path / Phase 2 Green (provisional)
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
