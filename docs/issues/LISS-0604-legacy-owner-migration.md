# LISS-0604: legacy 8ファイルの実装移行・責務分割と影響調査

## Metadata

- Local issue ID: LISS-0604
- Status: Local commit authorized, SHA verification pending
- Phase: Phase 3 reviewed, worktree verification passed
- Type / priority: refactor / P1
- Initial planning size: XL
- Current planning size: XL
- Owner: Codex host / human Adjudicator
- Branch: codex/liss-0604-legacy-migration
- Parent: [WP-0176 Batch C](../work-plans/WP-0176-responsibility-split-batch-program.md)
- Depends on: PR #630 merged at 699ee028. No separate GitHub issue created.
- Specification: [M01–M08](../specs/legacy-owner-migration.md)
- Evidence: [移行前台帳](../collaboration/reviews/2026-12-17-liss-0604-inventory.md)
- Trace: [設計記録](../collaboration/traces/2026-12-17-liss-0604-legacy-migration.md)

## Summary and decisions

2026-12-17 人間が8ファイルの移行・分割・関連影響調査の Scope と Phase 0 設計開始を承認。
会話中の仮番号 LISS-0597 は af5a5e07 の関数宣言検査で使用済み。対象を変えず未使用番号を採用。
移行元の実処理を後継へ移し、利用者も移行する。副次影響は実際のシンボル利用で判定する。
旧ファイルの削除は含まない。2026-12-17 人間が Phase 0（M01–M08）を受入れ。Phase 1 実行とAI委任を承認。配送は未承認。

| 対象 | 移行 | 未使用確認 | 人間の削除判断 |
|---|---|---|---|
| AST | 103クラス移行済み | 旧pickle復元・テストに必要 | 未申請 |
| HIR | 未着手 | 参照あり | 未申請 |
| Finite binder | 未着手 | 参照あり | 未申請 |
| Quantum Semantic IR | 未着手 | 参照あり | 未申請 |
| Scientific Semantic | 未着手 | 参照あり | 未申請 |
| QASM lowering | 未着手 | 参照あり | 未申請 |
| Pipeline | 未着手 | 参照あり | 未申請 |
| Runtime control binding | 未着手 | 参照あり | 未申請 |

## AI Planning Records

### AIP-0604-001

- Status: accepted for Phase 0. Created 2026-12-17 by Codex host. Model and reasoning setting not pinned by repository.
- Phase 0 input: WP-0176, tracked compiler sources, test consumers, local rules. Excludes external data and unrelated dirty changes.
- Scope: 8 owners, 332 definitions and affected consumers. Host implementation route, same_context review.
- Planning estimate: 10k–30k input/output tokens for design, midpoint 20k. Low confidence due to dynamic consumers. No prior revision.
- Decision recorded: [Phase 0 acceptance](../collaboration/reviews/2026-12-17-liss-0604-phase0.md).

### LISS-0604 — 2026-12-17 human grant

Human authorized Phase 1 Red and AI-delegated approvals on
codex/liss-0604-legacy-migration through working-tree final verification.
M01–M08 and the inventory rule in docs/specs/legacy-owner-migration.md
bound the eight owners, their successors (about 300 physical lines each),
proven direct consumers, registration and affected tests. Require Red review
before Green, Phase 3 and final verification separately. Check private and
dynamic consumers, prior pickle bytes, negative controls, focused, adjacent,
root pytest, spec and lifecycle. Expires on completion or invalidation.
No deletion, weakening, public change, unrelated repair, commit or delivery.

First Red unit: tests/test_liss_0604_legacy_migration.py (new M01–M08
characterization and ownership probes) and tests/liss_0596_guard_support.py
(NEW_TESTS, exact path for the closed historical listing used by 0591/3/4).
Use pinned 699ee028, not HEAD. Keep all historical evidence and extra/missing
controls. No implementation before review.

AI-delegated approvals — Phase 1 review checkpoint. At 699ee028 with
test-only changes, CPython 3.12.6 macOS arm64, 8 expected ownership Reds,
61 pass incl. 0445, 0580, 0592 boundary, 0594 and finite-binder aliases.
Initial test mistakes: replaced only repr(dataclasses.MISSING) with its
stable name and asserted the specified 0445 evolution rejection. Baseline
class references and representative values pass. No exclusions. No Green
claim. Proceed with M06 controls and AST-family substep under the same grant.

Phase 0/1 structural correction approved before editing: verify AST-owner
relocation against pinned bytes. tests/liss_0604_ast_support.py (new fixed
source comparison), tests/test_liss_0604_legacy_migration.py (shape and
type-hint controls), tests/liss_0596_guard_support.py (exact inventory,
earlier readers and restored roots), tests/test_liss_0596_residual_body_split_red.py
(R01 and synthetic 43 paths), tests/test_liss_0593_pure_families_red.py
(F06 separate predecessor comparison), tests/test_liss_0593_guard_composition_red.py
(exact live F06 digest). Preserve original 49, 43, 41 path forms and
extra/missing/byte rejection. Product boundary under compiler/staqex:
ast_nodes_legacy.py, ast_nodes.py, ast_model/{__init__,atoms,expressions,
operators,types,statements,declarations,scientific}.py for all 103 AST
classes and Visibility/Expr/OpExpr/Stmt. No changes to unaffected importers.

AI-delegated approvals — AST Phase 1 accepted after same-context review.
9 explained Reds (8 implementation owners and missing AST package), 10 pass.
Exact ranges cover 103 classes and four aliases exactly once. All five M06
mutation controls reject. Public ast_nodes.py stays unchanged to retain
historical qualified names and forward references. The old module remains
a required compatibility bridge, not eligible for deletion. Phase 2 approved
for the eight ast_model files and ast_nodes_legacy.py only. No test edits in Green.
Outstanding ownership Reds are not exclusions or completion evidence.

2026-12-17 LISS-0604 Phase 2 AST trial stopped, delegation suspended.
Human compatibility decision required under refactor-autonomy-policy.
inspect.getsource failed for 103/103 public AST classes versus 0/103 at
699ee028. Trial withdrawn. No production diff, no deletion. Phase 1 tests
remain Red. See [AST review](../collaboration/reviews/2026-12-17-liss-0604-ast-metadata.md).

2026-12-17 LISS-0604: human accepted the AST metadata amendment and
renewed the bounded AI grant through final verification. Actual defining
modules for 103 AST classes only. Preserve both import paths and old-to-new
pickle loading. New-to-old pickle loading is not required. No deletion,
commit, delivery or unrelated contract change. Original scope/expiry applies.
AI-delegated approvals: Phase 0 amendment accepted, Phase 1 correction
authorized. Same test paths as above including tests/liss_0596_guard_support.py
for the ast_nodes.py historical projection. Require fresh source/annotation
checks, versioned serialization and an old-import block before Green.

AI-delegated approvals — revised Red accepted after re-review. At 699ee028
10 expected failures (eight owners, no model package, blocked old import)
and 11 passes including wrong-alias rejection. Count only named declarations,
not assignment to annotation namespaces. Exactly 107 definitions including
four aliases. Phase 2 approved for AST model, public facade and legacy
compatibility import. Test identities and negative controls frozen.

AI-delegated approvals — AST copy correction Phase 0/1. First full run
at 699ee028 plus AST edits: 3752 pass, 14 historical copy failures all
"missing AST model" and seven expected remaining owner Reds. 0590 make_shape
builds the shared targets for 0590/0591/0592. Add tests for copying the
eight validated siblings from the canonical tree only for typechecker
shapes, including conflicts and missing files. Authorized files:
tests/test_liss_0604_legacy_migration.py, tests/liss_0604_ast_support.py
(copy contract), tests/liss_0590_guard_support.py (make_shape) and
tests/liss_0593_guard_support.py (only an exact additional reviewed
digest for CARRIERS[0]). Preserve staged 0596 hash and all old controls.

AI-delegated approvals — M06 regression Red accepted: inherited make_shape
returned zero of eight model files. Existing drift must raise without overwrite.
Green authorized for the three test-support files, no production edits.

AI-delegated approvals — AST M06 copy repair and Phase 2 AST substep
accepted after 15/15 focused checks. Phase 3 AST review accepted: 103 classes
and four aliases in eight model files (31–204 lines), 116-line public facade
and three-line historical path. Old imports still required by saved data.
No retirement decision. No full LISS-0604 Green or final acceptance.
Isolated 699ee028 plus 18 paths: 3767 pass, seven pending owner Reds.
No previous failures remain outside those seven. The AST-only metadata grant
does not cover the remaining 41 classes and 188 functions. Stop before
changing those qualified paths under the compatibility rule. See the
2026-12-17 LISS-0604 AST metadata review for the requested group decision.

Human approval resumes LISS-0604 for all seven remaining owners, including definition metadata and old-to-new compatibility. AI Phase 0 accepts the remaining-owners inventory and authorizes Phase 1 M01–08 extension in tests/test_liss_0604_legacy_migration.py. Preserve all eight paths, no deletion or delivery.

AI Phase 1 review accepted 15 expected Red (7 body, 7 definition owner, 1 cold import), 15 pass. Phase 2 authorized for remaining-owners inventory. Keep original call signatures, old globals and binding patch points.

AI M06 Phase 0/1 correction. 168 pass, 12 failures at owner metadata, compatibility AST, pipeline bytes and inventory. Update only tests/{test_liss_0580_legacy_when_binding_red,liss_0583_guard_support,test_liss_0584_repair_boundary_red,liss_0593_guard_support,test_liss_0593_pure_families_red,test_liss_0593_guard_composition_red,liss_0596_guard_support,liss_0604_ast_support,liss_0604_history,test_liss_0604_legacy_migration}.py. Retain fixture bytes and negatives. Add exact post-shape projections pinned to reviewed file digests with missing and drift controls.

AI Phase 1 M06 accepted three missing-helper Reds plus inherited structural failures. Phase 2 projection authorized. Public import contracts, old globals, isolated successor smoke and binder patch counts already pass.

M06 AI test correction reviewed: synthetic migration root needs unchanged fingerprint.py alongside both semantic entrypoints. Copy that dependency, retain all assertions and mutations.

M06 Phase 0/1 delegated correction reviewed against test_o09_exact_four_carriers and inherited make_shape failures. tests/liss_0590_guard_support.py must accept exactly the revised R07 projection as well as the retained SHA. Pin this support revision in 0593. No other substitution. AI approves Green.

M06 AI Phase 0/1 G07 correction accepted. 248 passed before G07 pre failed its preserved protected-tests digest. The staged 0593 helper predates the 0580/0583/0584 carrier projections. Isolated replay identified these three exact files, restoring only those reviewed bytes passed unchanged R06 fingerprint. Authorize tests/test_liss_0593_guard_composition_red.py g_stage full roots only. Keep all negative cases and staged helper bytes.

M06 Phase 0/1 correction for tests/test_liss_0594_unitarity_family_red.py _source_shape. S05 reproduced missing owner modules because the historical flat root copies top-level files only. AI review accepts this Red and authorizes Green using exact historical_bytes for non-unitarity siblings only. Keep live unitarity hashes, path set, and full migration completeness checks unchanged.

AI Phase 2 accepted, Phase 3 review accepted, final worktree verification passed. Evidence in docs/collaboration/reviews/2026-12-17-liss-0604-post-migration.md. Focused 33, root 3785, spec 161/161. No retirement, commit or delivery authorized. Await commit permission and subsequent all-blocking verification on the resulting SHA before closure.

Human authorization received for the LISS-0604 local commit and all blocking checks on its SHA. Retain all eight compatibility paths. No delivery authorized.
