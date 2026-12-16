# LISS-0596 inherited-consumer Phase 0 scope amendment request

## Review target

- Artifact: accepted [LISS-0596 specification](../../specs/typechecker-parser-residual-body-split.md), [Issue](../../issues/LISS-0596-typechecker-parser-residual-body-split.md), [WP-0176](../../work-plans/WP-0176-responsibility-split-batch-program.md), and accepted [Phase 0 inherited-reader design](2026-12-10-liss-0596-inherited-guard-phase0-design.md).
- Current phase: Phase 2 Green is in progress; implementation has not passed inherited-consumer verification.
- Requested approval: approve a bounded Phase 0 scope amendment to diagnose and specify a test-only inherited-consumer correction before Phase 2 resumes.
- Approval type: scope + Phase 0 acceptance.
- Approved scope requested: LISS-0596 on branch `codex/liss-0596-residual-bodies`; only the exact test/support paths listed below and corresponding issue/spec/trace lifecycle records.
- Implementation allowed: no. No test, fixture, production, or lifecycle edits are authorized by this request.
- Post-review required: yes. Human scope/Phase 0 acceptance, separate Phase 1 Red execution approval, review/acceptance, and renewed Phase 2 approval remain required.
- Refactor autonomy grant: the original human grant for LISS-0596 only; this packet requests a bounded amendment and does not expand the grant by itself.

## What changed and why it matters

The Phase 2 implementation passed the focused LISS-0596 suite (103 passed), but the inherited LISS-0590–0593 cohort completed with **746 passed and 61 failed** on 2026-12-13. The run used CPython 3.12.6 and pytest 9.0.3 at committed HEAD `91f0f7a1268536095ec6f15130004f36201d7709` plus the dirty candidate worktree. The failures cluster as follows:

- LISS-0590: 24 O03/O04 instrumentation cases, 11 O09 guard/projection cases, and 2 ownership/frozen-source cases.
- LISS-0591: 9 copied-root cases and 2 ownership/frozen-source cases.
- LISS-0592: 2 parser ownership/frozen-source cases and 4 copied-root cases.
- LISS-0593: 6 composition/copy cases and 1 frozen-source case.

Representative failures were rerun individually. They show four distinct compatibility gaps:

1. O03/O04 replace `compiler.staqex.typecheck.Ty`, while the relocated operator implementation resolves its `Ty` binding in the owner module. The object-identity and exception assertions did not observe the relocated binding.
2. The LISS-0596 predecessor projection copies `compiler/staqex` but omits the parent package marker `compiler/__init__.py`, so an inherited frozen-path reader raises `FileNotFoundError`.
3. A partial copied-root fixture can be mistaken for a complete LISS-0596 candidate and sent through strict whole-tree projection, although the reader is meant to exercise an intentionally partial historical root.
4. The LISS-0593 parser dependency copier includes the two LISS-0596-only TypeChecker successor modules in parser-only/predecessor shapes, causing the positive/negative shape assertions to fail.

These failures are not accepted as test noise. They prevent Phase 2 completion and may conceal real consumer regressions. The command was `python3.12 -m pytest tests/test_liss_059[0-4]*.py -q`; exit code 1, 807 collected, 61 failed, 746 passed in 669.75s. No root all-blocking suite has been run. The node list was obtained from the local pytest cache; that cache is not durable evidence, so the affected IDs must be re-collected and recorded during any approved correction run.

## Proposed bounded Phase 0 amendment

Specify a test-only compatibility correction that:

1. Applies historical projection only to a positively identified, complete LISS-0596 successor. Preserve strict rejection of malformed complete candidates; let known partial copied roots exercise their own declared historical reader without whole-tree projection.
2. Reconstruct predecessor roots with all required package context, including parent `__init__.py` files, while retaining exact immutable LISS-0596 predecessor snapshots and all unrelated files.
3. Compose the LISS-0590–0593 predecessor readers in order and route each historical assertion through the appropriate projection. Do not change historical source snapshots, public contracts, algorithm assertions, exclusions, or test node meaning.
4. Build parser-only/predecessor dependency roots from the predecessor inventory. Include LISS-0596 successor modules only for the positively validated post shape. Preserve missing/extra/mutation controls.
5. Retarget only O03/O04's instrumentation hook to the relocated owner binding while retaining the assertions for two distinct constructed values, propagation of factory exceptions, and the named operator call site. This is a test-observer adjustment, not permission to change production behavior. If the public `typecheck.Ty` monkeypatch is determined to be a compatibility contract, stop and request architecture/scope approval instead of changing that test target.
6. Add direct LISS-0596 regression cases for complete-successor versus partial-root classification and parser-only/pre/post dependency closure, without weakening any accepted controls.

No production path, public API, behavior, fixture baseline, or accepted assertion is authorized to change. Any finding that the existing assertions cannot be preserved must return to the Adjudicator before edits.

## Exact proposed Phase 1 path boundary

- `tests/liss_0590_guard_support.py`
- `tests/test_liss_0590_operator_behavior_red.py`
- `tests/test_liss_0590_operator_guard_migration_red.py`
- `tests/test_liss_0590_operator_ownership_red.py`
- `tests/liss_0591_guard_support.py`
- `tests/test_liss_0591_guard_migration_red.py`
- `tests/test_liss_0591_ownership_red.py`
- `tests/liss_0592_guard_support.py`
- `tests/test_liss_0592_boundary_red.py`
- `tests/test_liss_0592_guard_migration_red.py`
- `tests/liss_0593_guard_support.py`
- `tests/test_liss_0593_guard_composition_red.py`
- `tests/test_liss_0593_pure_families_red.py`
- `tests/liss_0596_guard_support.py`
- `tests/test_liss_0596_residual_body_split_red.py`
- Phase lifecycle metadata in `docs/issues/LISS-0596-typechecker-parser-residual-body-split.md`, `docs/work-plans/WP-0176-responsibility-split-batch-program.md`, `docs/specs/typechecker-parser-residual-body-split.md`, `docs/testing/active-red-tests.toml`, and the LISS-0596 trace.

No fixture or production file is proposed. If exact candidate-byte evidence requires a new fixture, request another bounded amendment before creating it.

## Verification contract for a future Phase 1 correction

- Preserve and run all existing affected node IDs; add exact complete-successor, partial-root, parser-only/pre/post, and negative mutation controls.
- Confirm that all prior assertions and exclusions remain unchanged except the O03/O04 observer binding target described above; publish before/after assertion inventory for review.
- Run focused LISS-0596, affected LISS-0590–0593 cohorts, the full inherited cohort, spec/lifecycle checks, and root all-blocking separately after Phase 1 review/acceptance and renewed Phase 2.
- Report environment, exact source/test hashes, full failures, and tested worktree/commit SHA. Any later commit requires every blocking check at that commit SHA.

## Adjudicator checklist

- [ ] The bounded correction stays within the LISS-0596 human refactor grant.
- [ ] The exact Phase 1 paths and exclusions are acceptable.
- [ ] The O03/O04 owner-binding observer change preserves the intended assertion contract; otherwise stop and redesign.
- [ ] Phase 0 amendment is accepted without granting Phase 1 execution or implementation permission.

## Decision

- [x] Approved — user replied `続けて` on 2026-12-13 to the unique pending Phase 0 scope-amendment request. This accepts only the bounded design and paths above; Phase 1 Red execution remains a separate gate.
- [ ] Approved with comments
- [ ] Rejected
- [ ] Needs revision
