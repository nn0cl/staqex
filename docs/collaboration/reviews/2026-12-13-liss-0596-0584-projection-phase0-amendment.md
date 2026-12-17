# LISS-0596 Phase 0 amendment — preserve mutations in inherited facade projection

## Review target

- Scope: repair the historical TypeChecker facade projection used by the
  existing LISS-0584 boundary consumer after LISS-0596 moves implementation
  bodies out of `typecheck.py`.
- Current phase: Phase 0 correction design.
- Decision type: AI-delegated Phase 0 acceptance under the human LISS-0596
  refactor-only grant.
- Implementation permission: no; Phase 1 is a separate decision.
- Post-review requirement: review and accept the Phase 1 correction before
  resuming Phase 2.

## Evidence and failure boundary

On 2026-12-13, root blocking verification at dirty worktree based on HEAD
`7a8a38c5` completed with 3,734 passed and three failures. All failures are
LISS-0584's `test_boundary_detects_unapproved_typechecker_changes` mutation
controls (`unrelated-body`, `numeric-signature`, and `new-state`). They fail
while the LISS-0596 helper validates the deliberately mutated AST as though it
were a pristine successor facade. The unchanged positive boundary and allowed
numeric-body control pass. Individually rerunning the three nodes reproduced
all three failures.

The actual consumer is `tests/liss_0590_guard_support.py::restore_typechecker_tree`,
which composes LISS-0596's `predecessor_facade_tree` before applying the
LISS-0590 inverse. Both support files are in the accepted 15-path Phase 1
test/support inventory. No production path or test module needs to change.

## Accepted correction design

Keep the default `predecessor_facade_tree` strict for ordinary callers and
malformed-successor rejection. Add an explicit mutation-preserving projection
mode for the LISS-0584 test consumer only. Before projecting, validate the live
candidate root against the complete accepted LISS-0596 successor shape. Build
the immutable predecessor projection from that validated live candidate, then
carry AST deltas from the caller's supplied tree into the predecessor tree.
This preserves intentional test mutations to method bodies, signatures, and
new class declarations instead of silently restoring them away. Existing
moved method bodies and shared declarations still come from the accepted
immutable predecessor evidence. Do not weaken `source_shape`, facade
ownership, exact 195 method hashes, imports, shared-symbol checks, or
malformed-candidate rejection.

The consumer call site must make the mutation-preserving mode explicit and
must first confirm that its candidate bytes equal the validated live root.
Other readers retain strict projection behavior. Because `liss_0590_guard_support.py`
is itself an exact historical carrier, update the existing LISS-0596 carrier
SHA projection in `tests/liss_0593_guard_support.py` to admit only the revised
exact bytes; do not relax carrier validation or rewrite predecessor evidence.

## Exact Phase 1 write set

- `tests/liss_0590_guard_support.py`
- `tests/liss_0596_guard_support.py`
- `tests/liss_0593_guard_support.py` (exact carrier SHA projection only)
- Phase-record synchronization only in:
  `docs/issues/LISS-0596-typechecker-parser-residual-body-split.md`,
  `docs/work-plans/WP-0176-responsibility-split-batch-program.md`,
  `docs/specs/typechecker-parser-residual-body-split.md`, and
  `docs/testing/active-red-tests.toml`.
- This Phase 0 artifact and its Phase 1 execution/review records.

All code/test-support paths are already inside the accepted Phase 1 inventory.
No new path is added to the human-approved grant. No production code, test
module, fixture, baseline, manifest assertion, or unrelated dirty carrier may
change.

## Acceptance checks

- The three existing LISS-0584 mutation nodes become Green without changing
  their assertions or files.
- The unmodified LISS-0584 positive boundary and accepted numeric-body control
  remain passing; signature, unrelated-body, and new-state mutations remain
  detectable.
- LISS-0596 focused and inherited suites pass; all accepted owner, hash,
  facade, shared-symbol, relative-import, and malformed-successor controls
  remain strict.
- Spec/lifecycle checks pass. Root all-blocking is run after Phase 1 review and
  acceptance and compared against the 3,734/3 baseline.

## Process lessons applied

- `successor-reader-fallback-must-fail-closed`: keep strict validation as the
  default; historical projection must not accept malformed successor roots.
- `shared-global-ownership-needs-structural-oracle`: use exact accepted owner
  evidence and retain same-object facade projections.
- `phase1-carrier-generator-is-a-real-consumer`: exercise the actual composed
  LISS-0590 reader rather than a synthetic helper-only path.
- `split-consumer-inventory-must-validate-exact-successors`: validate the
  complete live successor before projecting an older reader view.
- `internal-refactor-boundary-vs-architecture-gate`: this correction changes
  only internal test-support projection behavior within the already approved
  path inventory; it does not alter product behavior or expand architecture.

## AI-delegated Phase 0 decision

- [x] Accepted on 2026-12-13 under the human LISS-0596 grant after same-context
  design review.
- Scope: exact existing Phase 1 support paths above. The initial two-file
  correction exposed six inherited failures because the revised LISS-0590
  carrier SHA was not registered in the LISS-0593 projection. This amendment
  adds only that exact carrier-hash projection; pre-edit LISS-0590 bytes remain
  pinned in the execution record, and the LISS-0593 pre-edit SHA is recorded
  in the Phase 1 extension.
- Implementation permission: no; Phase 1 correction execution must be
  recorded separately.
- Next action: AI review and approval of Phase 1 Red/support-only execution,
  then implement only the accepted helper projection.
