# LISS-0594 Phase 1 Red structural-test re-review

## Review packet

- Scope: bounded correction of the Phase 1 structural ownership assertion.
- Canonical documents: [LISS-0594](../../issues/LISS-0594-unitarity-check-family-separation.md), [accepted U01–U10 spec](../../specs/unitarity-check-family-separation.md), [Phase 1 test](../../../tests/test_liss_0594_unitarity_family_red.py).
- Changed files: the Phase 1 test only for this correction; the process lesson was updated separately.
- Findings: global function-name counting confused Unitarity's `_op_name` with the unrelated `physical_axioms._op_name`; previous counting also missed nested definitions and tolerated duplicate `_children` ownership.
- Dispositions: fixed by scanning nested definitions, requiring one top-level Unitarity owner for each named helper, and declaring only the exact unrelated `physical_axioms.py` `_op_name` owner as a separate known owner. Destination module filenames remain unrestricted. The facade remains forbidden from owning nested or top-level implementation helper bodies.
- Remaining blockers: inherited LISS-0591/0592/0593 guards reject the authorized source split because their immutable baselines freeze the pre-split facade bytes and exact production path set. That is tracked as a separate Phase 0 compatibility supplement. Human acceptance of this corrected Phase 1 cohort remains pending.
- Verification result: 30 focused characterization and direct/adjacent consumer tests passed. The immutable pre-implementation source control produced the expected structural Red. Python compilation, Ruff on the changed source/test files, spec verification (161/161), Active-Red lifecycle, and `git diff --check` passed.
- Tested SHA/environment, focused versus all-blocking evidence: worktree based on HEAD `3a2b0bf71528108085ebdce8ce053d647fd5a330`, dirty; CPython 3.12.6, pytest 9.0.3, Darwin arm64. Focused only; all-blocking not run in this re-review.
- New/resolved failures, root causes, affected/unassessed suites and exclusions: no focused failure after correction. The initial broad run against the split worktree found 16 inherited copied-root variants failing frozen source-hash/path-inventory checks; initial missing-import failures were fixed and the final focused set passes. Guard suites have not been rerun after those import fixes, and the root blocking suite remains unassessed.
- Spec-to-change mapping and assertion/behavior changes: closes U03 by checking nested definitions and unique module-level ownership; no runtime assertion, fixture, exclusion, or test node was weakened or removed. Adds a specific disposition for the independent same-name helper.
- Consumer import compatibility and structural-budget dispositions: facade/pipeline, LISS-0411, LISS-0436 and LISS-0376 consumers pass. Structure remains destination-name independent. No source-structure budget is configured.
- Effective review route: `same_context`, weaker than separate-context review. Reviewer re-read the spec, issue, corrected test and output from disk. No separate-context review was requested by routing.
- Human acceptance of the exact corrected Phase 1 Red cohort was received on
  2026-12-01 for SHA-256
  `6a2d6e00d960161205185c36ae4de24a34d9ed23abfbf536b257aa270e767007`.
- Next approval required: LISS-0595 Phase 1 Red execution approval. The
  accepted Phase 0 proposal authorizes no guard/test edits by itself.

## Evidence links

- Representative trace: [LISS-0594 design and execution trace](../traces/2026-10-23-liss-0594-unitarity-family-design.md)
- Detailed compatibility design: [LISS-0595 guard-supplement spec](../../specs/unitarity-check-source-split-guard-compatibility.md)
