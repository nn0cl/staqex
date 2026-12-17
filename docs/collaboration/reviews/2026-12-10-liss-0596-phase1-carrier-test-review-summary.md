# Review Summary — LISS-0596 Phase 1 Red carrier extension

## Review packet

- Scope: same-context review of the approved carrier-test Phase 1 extension and
  the already approved LISS-0596 Phase 1 test/support paths. No production
  source was edited.
- Canonical documents: accepted Phase 0 inherited-guard design, Phase 1 Red
  execution request and one-path extension request, LISS-0596 spec, verification
  policy, runtime routing, active-red registry, and the test/source artifacts
  listed below.
- Changed files attributable to the Phase 1 test work: `tests/liss_0590_guard_support.py`,
  `tests/liss_0591_guard_support.py`, `tests/liss_0592_guard_support.py`,
  `tests/liss_0593_guard_support.py`, `tests/liss_0596_guard_support.py`,
  `tests/test_liss_0593_guard_composition_red.py`,
  `tests/test_liss_0596_residual_body_split_red.py`,
  `tests/fixtures/liss_0596/baseline.json`, and the 15 declared predecessor
  snapshots. The active-red registry phase marker was updated under the
  approved phase-transition allowance.
- Findings and dispositions:
  - The G05 candidate preserves the exact LISS-0595 carrier SHA
    `b467e45bb436357d65307637e403759512c4985ee6844f9825f707b874b45cd7`, then
    derives the LISS-0596 candidate and matches live carrier SHA
    `20bb8b022cad88c91536e39bc52730b0b1fb04db8d53bdb9798efa04ca56a197`.
    Applied; exact-byte and mutation controls remain active.
  - The copied-root F09/G07 generators now compose the same successor layer
    used by the direct G05 check. Applied; pre/post copied-root positive and
    negative cases pass.
  - The one-path extension's recorded starting SHA was
    `a62768026943c68bf550721c9085517c4a616bd23357a00da259b1e835f03dde` and
    its current SHA is
    `f4babe20462fe361975cb78c01365e32f2cb008ac2bdbb93be58b5a0f53aea53`.
    The edits were made through bounded byte-anchor replacements. A mechanical
    reverse reconstruction did not reproduce the recorded starting SHA, so
    exact attribution against the dirty starting bytes remains unverified.
  - No production source diff is present. Product-structure budget dispositions
    are not applicable in this test-only phase; no lines of production code
    moved or changed.
- Remaining blockers:
  - Exact byte-for-byte attribution of the pre-existing dirty extension file
    cannot be independently reconstructed from its recorded hash alone.
- Verification result:
  - Focused LISS-0596: 61 passed, 9 failed exactly as declared: C03 (1), C05
    (4), C07 (1), C08 (2 parametrizations), and C10 (1). C09 negative
    controls pass. These are expected structural Red cases against the
    unimplemented production baseline.
  - Inherited LISS-0590–0594 consumer cohort: 429 passed, 0 failed. The
    comparable pre-amendment run had 419 passed / 10 failed; all 10 inherited
    failures were resolved, with 10 additional inherited cases now collected.
  - Root blocking suite excluding the intentionally failing LISS-0596 Red
    module: 3,628 passed in 629.59 seconds, 0 failures/errors.
  - Spec verification: 161/161 passed.
  - `git diff --check`: passed.
  - Active-Red lifecycle: `ACTIVE_RED_LIFECYCLE_OK entries=1` after the user
    separately authorized the Issue Status/Phase synchronization. The
    lifecycle check was rerun after that edit.
- Tested SHA/environment: HEAD `91f0f7a1268536095ec6f15130004f36201d7709`,
  dirty worktree; Python 3.12.6; macOS 27.2.0 arm64. These are provisional
  worktree results, not clean commit-SHA evidence. Product source diff is
  empty.
- New/resolved failures: inherited failures decreased from 10 to 0; no
  inherited suite failures remain. Nine focused structural Red failures are
  the exact declared Phase 1 gaps. Lifecycle mismatch is resolved; exact
  starting-file attribution remains a disclosed limitation. No other suite
  was left unassessed in the commands listed above.
- Spec-to-change mapping: C07 exact successor inventory; C08 predecessor byte
  projections and copied-root pre/post shapes; C09 mutation rejection; C10
  export/identity controls; inherited carrier composition for the accepted
  LISS-0590–0594 consumers. G01/G05/G07/F09 node IDs and assertion meanings
  were retained; candidate construction and its exact prefix digest changed
  only to account for the approved successor layer.
- Consumer compatibility: direct and copied-root historical consumers were
  exercised; the complete affected inherited cohort passed. Structure-budget
  measurement is not applicable because this phase makes no product-source
  change. The review used current host context because routing sets
  `same_context`; this is weaker than separate-context review.
- Process lessons applied: test-side carrier generators and copied-root
  stages are treated as real consumers; the exact previous carrier hash is
  independently asserted. The dirty-file overlap lesson is only partially
  evidenced because a byte snapshot was not retained, as stated above.
- Next approval required: separate Phase 1 Red acceptance. The Issue
  synchronization itself was approved and completed. The exact starting-byte
  attribution limitation is disclosed above for the Adjudicator's disposition.
  Implementation permission: none. Phase 2 requires renewed explicit
  implementation approval after Phase 1 acceptance.

## Evidence links

- Canonical Register: `docs/specs/typechecker-parser-residual-body-split.md`
- Representative Trace: `docs/collaboration/traces/2026-12-10-liss-0596-phase0-handoff.md`
- Detailed Evidence: `2026-12-10-liss-0596-phase1-carrier-test-execution-request.md`,
  `2026-12-10-liss-0596-phase0-carrier-test-scope-amendment.md`,
  `tests/test_liss_0593_guard_composition_red.py`, and
  `tests/test_liss_0596_residual_body_split_red.py`.
