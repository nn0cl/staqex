# LISS-0596 scope amendment request — TypeChecker operator helpers

## Request

Approve Phase 0 investigation and design for the 514-line
`compiler/staqex/typechecking/operators.py` responsibility boundary within
LISS-0596 / WP-0176.

This is design-only permission. It allows source/consumer/guard inventory and
an exact proposed Phase 1 path set. It does not allow production edits, test or
fixture edits, implementation, commits, or delivery. Any new production module
and inherited-guard correction paths must be enumerated in the reviewed Phase 0
result and separately authorized before Phase 1 execution.

## Evidence motivating the request

- The completed Parser/TypeChecker class-body batch passed 3,746/3,746
  all-blocking tests without exclusions after final source cleanup. Its dirty
  HEAD is `7a8a38c5802e7356f85119e3eca194802e3bfef0`.
- `compiler/staqex/parser.py` is now 246 lines and
  `compiler/staqex/typecheck.py` is 298 lines. All 16 added class-body owner
  modules are at or below 298 lines.
- The current next-largest previously moved owner is
  `compiler/staqex/typechecking/operators.py` at 514 lines.
- It contains a 283-line `_legacy_check_operator` decision walker and separate
  validation helpers for QFT calls, operator algebra, coefficient forms,
  second-quantized expressions, and register payloads. Phase 0 must determine
  cohesive ownership from call edges rather than assume one new module per
  named family.
- `_operator_index_type` must retain its `typechecking.operators` module-global
  seam: LISS-0590 consumers patch `Ty` there and inspect the live caller chain.
- LISS-0590, LISS-0591 and LISS-0596 historical readers currently pin exact
  source bytes and ownership for this file. Phase 0 must inventory all carriers,
  snapshots, copied-root builders, private imports, monkeypatches, and dynamic
  callers before proposing any path set.

## Boundaries

- Preserve public APIs, diagnostics, ordering, exceptions, type inference,
  module-global test seams, and current behavior.
- No feature deletion, behavior repair, dependency-direction change, or public
  contract change.
- Keep the existing LISS-0596 and WP-0176; do not create per-file Issues.
- About 300 physical lines is the disposition target. A cohesive owner may
  exceed it with an explicit reason; distinct responsibilities below it may
  still be split when this reduces cognitive load.
- Delivery remains outside this request and requires separate authorization.

## Requested approval type

Human scope approval for Phase 0 investigation/design only. No implementation
permission. A reviewed Phase 0 result will name every production and
test/support path proposed for Phase 1; the AI may then apply the task-local
phase-decision grant only within the newly approved inventory.

## Phase 0 result after human scope approval

Keep the recursive walker, index type factory and dispatch entrypoint in
`compiler/staqex/typechecking/operators.py`. Keep the original import paths
available to `typecheck.py` and `checker_operators.py` through explicit
re-exports. This preserves the caller-frame and module-global Ty probes used
by LISS-0590. Retain the roughly 320-line walker module as a cohesive exception.

Proposed new files under `compiler/staqex/typechecking/`:

- `operator_registers.py` owns the five register-set, QFT and coercion helpers
  beginning at lines 325, 333, 336, 503 and 506 of the design baseline.
- `operator_values.py` owns the nine expression classification, algebra and
  second-quantized validation functions beginning at lines 357 through 466.

Phase 1 proposed write set is `tests/test_liss_0596_residual_body_split_red.py`,
`tests/liss_0596_guard_support.py`, `tests/fixtures/liss_0596/baseline.json`
and `docs/testing/active-red-tests.toml`. Verify all fourteen single owners,
original import identity and descriptors, copied-root pre/post reconstruction,
missing/duplicate owner rejection, exact walker AST and live Ty replacement.
Run the unchanged LISS-0590–0594 historical consumers, adjacent operator
regressions, spec and full root suite. If a historical consumer requires
additional edits, inventory the concrete failing path before changing it.
Static inspection covers repository consumers. Dynamic external imports are
covered by preserving the original bindings. The Adjudicator accepted the Phase 0 design and the two named production
paths on 2026-12-15. Phase 1 execution is a separate delegated gate.

### Phase 1 correction boundary, 2026-12-15

Focused operator-helper Red has three expected failures for the absent owner
modules. The new structural test also requires one definition across all three
modules and compares normalized AST hashes against the accepted method map.
Static inspection found an additional hard boundary. LISS-0593 F06 enumerates
real compiler paths with git and pins 25 + 16 successor paths. Its count and
set equality cannot both pass with two additional files. Request scope for
tests/test_liss_0593_pure_families_red.py (F06 exact 43-path successor),
tests/test_liss_0593_guard_composition_red.py (carrier digest) and
tests/liss_0593_guard_support.py (exact historical carrier projection).
Preserve older 25/41-path layouts and extra/missing rejection. Phase 1
acceptance is pending. Production changes have not begun.

The Adjudicator approved the three LISS-0593 paths. F06 now requires both
named operator files together on top of the 41-path class-body layout, and
the composition test pins the revised F06 file digest.

Phase 1 copied-root probe passed on 2026-12-15. The test builds all 43 paths
in a temporary tree, verifies unique exact bodies, compares historical
operators.py bytes with the pinned predecessor fixture, and checks that the
two new files disappear in the projection. Removing or duplicating a
register helper failed the owner check as expected. The four helper tests
reported one pass and three expected Reds on the live tree (118 deselected).

Full focused Red verification on 2026-12-15 passed 119 of 122 cases in
140.04s. Only the three expected missing-owner cases failed. The actual
LISS-0591 production_paths reader accepts the current 41-path layer and
rejects the validated synthetic 43-path layer with "unexpected production
path". This affects the LISS-0591 ownership and LISS-0592 boundary consumers.
Request one additional test-support path, tests/liss_0591_guard_support.py,
to recognize the exact validated pair in production_paths while preserving
its historical return value and extra/missing controls. Its composition
generator and digest pins are in the already approved LISS-0593 paths.

The human approved the additional LISS-0591 support path. The live inventory
reader validates both helper owners and returns the original historical path
set. Its copied-root test passed for the 43-path successor and rejected extra
and missing entries. Existing P10, R06 and G05 consumer probes passed. The
previous carrier digest and new live digest are retained separately.

Phase 1 accepted by the human after the additional reader correction. On
2026-12-15 the focused rerun confirmed 119 passes and the three expected Reds
in 153.31s. AI-delegated Phase 2 approval covers the original operators.py
and the two accepted helper owners. Preserve the walker and re-export all
fourteen original helper bindings.

### 2026-12-16 Phase 2 verification and scope request

Dirty HEAD 7a8a38c5802e7356f85119e3eca194802e3bfef0. Focused suite 122/122,
spec 161/161. The root run stopped at its first failure after 2,256 passes.
O07 checked the historical facade and protected file digests successfully,
then its independent path allowlist rejected operator_registers.py and
operator_values.py. Subsequent tests remain unassessed by this run.

Request a Phase 1 scope extension for tests/test_liss_0590_operator_ownership_red.py
only. In O07, add the validated operator_helper_paths pair to the existing
allowlist. Preserve all historical hashes, the original-path inclusion and
the extra-path rejection. Update the live carrier digest in the previously
approved LISS-0593 support file while retaining its historical digest.
Recheck O07, its carrier consumers and the entire root suite before acceptance.

On 2026-12-16 the continuation instruction was applied to the pending O07
scope request. The live reader accepts the validated pair and the seven
LISS-0590 ownership tests passed. Full root verification then found 3,746
passes and four copied-root failures (F09/G07, both shapes). The generated
inventory now validates the same two modules. A targeted rerun passed F09
and exposed G07's use of the earlier O07 file digest. The staged reader now
also recognizes the exact new live digest only for that test path.

Final working-tree verification on 2026-12-16 passed all 3,750 tests in
1,676.66s with zero Active-Red exclusions, including both pre/post F09 and
G07 cases. Spec verification passed 161/161. The focused LISS-0596 suite
passed 122/122 after extraction. Tested dirty HEAD was
7a8a38c5802e7356f85119e3eca194802e3bfef0, CPython 3.12.6. Delegated
Phase 2 accepted. Phase 3 review retained the recursive walker and original
Ty lookup together in operators.py (341 lines). Register checks occupy 55
lines and value checks 159. No further production edits after verification.
Commit-SHA verification remains outstanding.
