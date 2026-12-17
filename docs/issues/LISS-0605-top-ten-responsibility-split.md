# LISS-0605 上位10ファイルの責務分離とプロジェクト全体の影響対応

## Metadata

- Local issue ID: LISS-0605
- GitHub issue: ローカル管理。外部起票なし。
- Status: Local verification passed, delivery pending
- Phase: Feature Path / Final verification passed
- Type / priority: refactor / P1
- Initial planning size: XL
- Current planning size: XL
- Owner: Codex host / human Adjudicator
- Branch: `codex/liss-0605-top-ten-responsibility-split`
- Parent: [WP-0176 Batch D](../work-plans/WP-0176-responsibility-split-batch-program.md)
- Depends on: #631、#632 ともに main へ統合済み。基準 e775a268。
- Specification: [D01–D12](../specs/top-ten-responsibility-split.md)
- Evidence: [影響台帳](../collaboration/reviews/2026-12-17-liss-0605-impact.md)
- Trace: [Phase 0](../collaboration/traces/2026-12-17-liss-0605-intake.md)

## AIP-0605-001

2026-12-17 人間が上位10件の責務分析と一括範囲の設計を指示。影響先はプロジェクト全体。対象の合計は実行可能4,800行、物理6,625行。約300物理行を目標とし、単一関数の肥大化と登録経路の重複も評価する。

5単位を1件として扱う。A 字句・モジュール → B ルーティング → C QPU IR・QASM → D 実行時評価 → E CLI。先行して共通の比較環境と履歴検査の正負対照を確立する。設計上の編集境界は仕様の有界な依存規則。実施時は根拠を追記し、検査だけで済む利用者を区別する。既存型の定義元変更、仕様変更、旧窓口削除、無関係な修正は除外。判定はD01–D12とする。

## Adjudicator Decision Points

- 2026-12-17 人間が上位10ファイル、依存根拠に基づくプロジェクト全体の関連修正範囲、D01–D12をPhase 0で承認。その後の委任記録は末尾参照。
- AI委任の範囲は本Issueの仕様範囲内でPhase 1レビュー・受入れ、Phase 2実装、Phase 3、最終検証の判断と記録を委任する。各段階の判断を本票とWPに残す。完了・終了・失効条件で終了。既存の判定を弱める変更や説明不能な失敗は停止する。
- コミット、外部配送、削除は別判断。実装はRed受入れ後。

## AI-delegated approvals — LISS-0605

人間が Phase 1 Red の実行と Phase 1 レビューから最終検証までの AI 判断を明示承認。codex/liss-0605-top-ten-responsibility-split、基準 e775a268、D01–D12 と参照台帳に根拠を追記した関連変更のみ。約300物理行、公開契約と検査を維持。コミット・配送・削除を除外し、本件の完了・終了・失効で委任終了。host / same_context。実行開始時はテストのみ。

Phase 1 review: public entry points must retain their real module, signature and lookup location. Before acceptance refine the three new public ownership assertions to require a single forwarding return and a separate implementation, and check public function metadata. Retain private ownership, all comparison probes and frozen history. D11 add tests/liss_0605_history.py and inventory entry for exact source history, plus missing/extra/drift controls in the new test file.

Phase 1 Red accepted (same_context). tests/test_liss_0605_responsibilities.py 74f9a32717178ae230cf9b840b552740a8c3a0baf680c181c87218367d67f8b9 and tests/liss_0605_history.py 8668bcab29e123ff5aaeba5ff50092e33e23cbca0caed5ef40d94bba9dd66fbb. Ten expected ownership Reds, two differential import orders and four negative controls passed. Existing tests supply domain-specific checks. No product edits yet. Phase 2 Green authorized for inventoried siblings and entrypoints, preserving public function owners via explicit forwarding. The isolated Red root run excludes only the declared ten structural cases. No full Green claimed.

D11 delegated design / Phase 1 correction approved. Inherited run had 37 failures and 18 setup errors (382 passed) at evaluator anchors and fixed inventories. Preserve three original evaluator anchors. Check complete reviewed successor set, changed bytes and normalized evaluator before projecting to e775a268. Exercise live and corrupted copies before accepting adapter work. No changes to behavior or historical baseline hashes.

D11 correction Red reviewed and accepted (same_context, 16 passed, one missing ADDED_SHA). Missing, extra, changed owner/facade and changed inherited test have independent controls. Phase 2 adapter authorized for the listed paths only. Ten original structural Reds now pass.

D05/D08/D11 delegated correction. Red 8/200 from real C06/S06 caller filenames and S08 whole-AST/removed _lit anchor. Review accepted exact successor call sites and original S08 controls on verified predecessor bytes, with separate live mutation checks. Maintain all fixed 0589/0591 digests via exact inverse. Phase 2 resumes after this test migration.

D11 delegated Red correction accepted after reproduction. O09 sees the verified S08 migration as a byte change. S05 copies only top-level owners from the new tree into a historical flat root. Require exact source inventory before flat copy and only inverse the reviewed S08 digest. Preserve old 0593 carrier digests and add new reviewed 0590 digest. Phase 2 adapter correction authorized.

LISS-0605 Phase 2 verification pending local commit. Host implementation / same_context review. Root 3802 passed, zero exclusions, spec 161/161. Repository sanity 12/13. Template copy smoke refuses uncommitted docs/specs/top-ten-responsibility-split.md. No full Green, Phase 3 or final acceptance yet. Human local commit and SHA verification decision needed. See 2026-12-17-liss-0605-impact.md, D12 and review packet.

2026-12-18 LISS-0605 人間が対象82件のローカルコミットと実SHAでの全blocking再検証を承認。履歴付き複製で配布検査を含め再実行し、合格後に委任範囲内でPhase 3と最終検証を判定する。外部配送は含まない。

### AI-delegated approvals — LISS-0605 / 2026-12-18

2026-12-17のD01–D12委任と12-18のローカルコミット承認に基づく。対象は 50b08382aaaaa17682eb8a9f7fdd0faad1aef992、基準 e775a268。実装 host、レビュー same_context。この検証時点では外部配送は未承認。

1. Phase 2 Green 合格。未コミット仕様書による配布拒否は実SHAで解消。重点17件（新旧・正逆順の起動を含む）、隣接226件、全体3,802件、仕様161件、Repository sanity 13件が成功。各集合に重複あり。Phase 3を承認。
2. Phase 3 合格。対象63ソースとD12を照合。CLIの差し替え、QASMの入力順、評価器の登録順、履歴検査の正負対照を維持。型と可変状態・登録を持つevaluator.py 537行、統合入口modules.py 306行、コマンド登録cli.py 303行を例外として記録。最長174行の逐次出力は状態を共有する。target_routing_routing.py の命名重複は可読性の改善余地。追加変更なし、重点17件再合格。最終検証を承認。
3. 最終検証合格。変更のない同一SHAのコミット後検証を採用。履歴付きクリーン複製 /private/tmp/verify0605.tyooouvm/repo にて macOS 27.2.1 arm64、Python 3.12.6、pytest 9.0.3。01:19:46–01:50:52 JST、python3.12 -m pytest tests/ -q --tb=short --junitxml=../root.xml、失敗・エラー・スキップ・除外0。python3.12 tests/spec_verification/run_all.py、CIのPR専用を除く基本検査（配布、回帰21件、挙動基準3件を含む）、git diff --check HEAD^ HEAD も終了0。ログは複製の親に一時保存。検証の対象はローカルSHA。外部利用者、PRとマージ結果は未検証。記録の追加コミット時は全blocking再実行。

2026-12-18 人間がLISS-0605の検証記録コミット、実SHAでの全blocking再検証、push、PR作成、CI成功後のmainへのマージを承認。
