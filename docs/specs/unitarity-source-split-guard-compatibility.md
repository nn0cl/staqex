# LISS-0595 — Unitarity source-split guard compatibility (Phase 0 proposal)

Status: Phase 0 accepted 2026-12-01 (S01–S11); corrected Phase 1 Red accepted;
Phase 2 Green implementation in progress. Owner:
[LISS-0595](../issues/LISS-0595-unitarity-source-split-guard-compatibility.md).
Parent source change:
[LISS-0594](../issues/LISS-0594-unitarity-check-family-separation.md).

## Design note

### Scope and expected behavior

Allow the inherited LISS-0591, LISS-0592, and LISS-0593 read-only guard
consumers to recognize one exact, reviewed LISS-0594 source successor shape,
while preserving every historical snapshot, semantic test cohort, and
negative control. The public `compiler.staqex.unitarity_check.check_unitarity`
entry point and real pipeline import must remain usable.

This proposal is limited to source-inventory compatibility caused by the
approved LISS-0594 decomposition. It does not change unitarity behavior,
diagnostics, source algorithms, or predecessor semantics.

### Evidence inspected

- `tests/liss_0591_guard_support.py` and LISS-0591 B03/B07 consumers.
- `tests/liss_0592_guard_support.py` and LISS-0592 R06 consumers.
- `tests/liss_0593_guard_support.py` and LISS-0593 F09/G07 copied-root
  composition consumers.
- `tests/fixtures/liss_0591/baseline.json`,
  `tests/fixtures/liss_0592/baseline.json`, and
  `tests/fixtures/liss_0593/baseline.json`.
- The LISS-0594 Phase 1 test and the in-progress Phase 2 module inventory.

The predecessor fixtures pin `compiler/staqex/unitarity_check.py` to its
pre-split digest
`5b143ef91ee4513ed9514f915935f6f72b823bff04d28253cb7e7160d335c3ea` and
also freeze production path inventories. Their copied-root tests deliberately
reject edits to that path and additions outside the accepted path sets. The
first Phase 2 run reproduced failures in B03/B07, R06, F09, and G07. This is a
guard boundary conflict, not evidence of a runtime behavior regression.

### Proposed acceptance clauses S01–S11

| ID | Proposed condition |
|---|---|
| S01 | Preserve every predecessor baseline JSON, historical source fixture, digest, semantic cohort, and existing test node ID byte-for-byte. Do not regenerate old hashes. |
| S02 | Declare exactly one successor source inventory: the reviewed `unitarity_check.py` facade plus the six current implementation modules listed in LISS-0595. Pin every path and SHA-256 from the stable reviewed LISS-0594 source tree; no wildcard or future-file allowance. Revisit this clause if Phase 3 changes the source inventory. |
| S03 | Keep the original source evidence distinct from successor evidence. A pre-split copied root must contain the original single-file shape; a post-split root must contain the facade and every declared successor module. Assert each shape and file existence before invoking consumers. |
| S04 | Preserve historical read-only semantics: when a predecessor consumer requests a historical frozen path, it must receive the exact old evidence bytes. A successor projection may serve only the exact declared LISS-0594 paths and only after confirming the requested artifact exists. Never synthesize a missing successor from a snapshot or normalize unrelated bytes. |
| S05 | Compose production path inventory with only the exact successor modules required by S02. Reject an extra source path, a missing successor module, or a missing/renamed facade. Keep the historical inventory separately queryable and unchanged. |
| S06 | Retain the LISS-0594 public and production consumer path: import through `pipeline_legacy._analyze_unit` and the public facade, then verify direct diagnostics and the real pipeline compilation result. Private/helper imports found by static search must be enumerated; external and dynamic consumer limitations must be stated. |
| S07 | In both genuinely constructed pre- and post-split roots, run the real LISS-0591 B03/B07, LISS-0592 R06, and LISS-0593 F09/G07 consumers. Preserve their prior negative controls and call counts. Assert source shape and inventory independently before each consumer invocation. |
| S08 | Add persistent successor controls: reject each declared source path when missing or byte-mutated, reject an unexpected module path, reject edits to unrelated production files, and reject changes to historical fixtures/cohorts. Keep positives and negatives in the same actual read-only/copy consumers. |
| S09 | Preserve the already-declared single LISS-0594 follow-on test path. Reconcile GU01's exact test-artifact digest only after human acceptance of the corrected Phase 1 test. No second test path, wildcard, or historical-cohort expansion. |
| S10 | Avoid rewriting the historical frozen consumer-carrier snapshots. Any live support change must be an exact, reviewable successor composition with explicit raw substitution and before/after verification. Identify each live carrier to change only after the Phase 1 Red review establishes necessity. |
| S11 | At the supplement's final SHA, compare against the pre-supplement failure IDs, run focused and actual-consumer suites, adjacent regression, all inherited blocker suites, spec verification, and all declared blocking checks. Report SHA, dirty state, environment, counts, and new/resolved/unassessed failures separately. Human review and acceptance remain separate. |

### F06/F10 supplement — Phase 0 accepted (2026-12-04)

| ID | Proposed condition |
|---|---|
| S12 | F06 may add only the six exact LISS-0594 successor paths declared in `tests.liss_0591_guard_support.UNITARITY_SUCCESSORS`, and only after `unitarity_source_shape()` validates the complete post-split facade and pinned bytes. Historical production paths and their SHA checks remain unchanged; any additional path remains rejected. |
| S13 | F10 may recognize the exact LISS-0595 generated composition of `tests/liss_0591_guard_support.py` as the sole additional live carrier shape. Historical reads must still return the original LISS-0593 evidence bytes. Reject every other carrier byte sequence. |

The proposal and approval boundary are recorded in the [F06/F10 supplement request](../collaboration/reviews/2026-12-04-liss-0595-f06-f10-phase1-supplement-request.md). The Adjudicator accepted S12/S13 on 2026-12-04. Test edits remain gated on separate Phase 1 Red execution approval.

### Candidate implementation boundary (not approved)

- A new successor manifest or support record owns the exact S02 path/hash
  inventory. Existing historical baseline manifests remain unchanged.
- Existing composed read-only helpers may select the historical projection or
  the exact LISS-0594 successor projection based on an explicit source shape.
  A copied post root must prove all successor files are present before this
  selection.
- LISS-0594 tests may hold the supplemental pre/post guard cases in the
  already-declared module, subject to GU01's accepted digest being reconciled.
- The minimal live guard carriers to modify are unresolved until the Red
  cohort demonstrates which existing consumer APIs need a successor hook.
  No carrier is pre-authorized by this proposal.

### Ambiguities and stop conditions

- The six successor module names reflect the current in-progress Phase 2
  implementation. Phase 3 may propose a different grouping; the exact source
  manifest cannot be accepted until the source inventory is stable.
- The current GU supplement pins a specific LISS-0594 test artifact digest.
  Reconciliation must preserve historical digest evidence and the accepted
  test path contract; the exact record update needs Adjudicator acceptance.
- The phase plan must establish whether the successor projection is a
  separate isolated support function or composes through the existing 0593
  support helper. Do not introduce a broad generic source exception.
- If a predecessor semantic assertion needs to be weakened, a historical
  fixture/hash regenerated, a public contract changed, or an unlisted path
  admitted, stop and request a new scope/spec decision.

### Phase state and approvals

- Scope approval / Phase 0 design-start: explicitly received 2026-12-01.
- Phase 0 acceptance of the exact S01–S11 proposal: explicitly received
  2026-12-01.
- Phase 1 Red test execution: explicitly approved 2026-12-01 and executed in
  the already-declared test path. The initial cohort was accepted, then the
  S08 changed-file assertion was corrected under explicit limited approval.
  The corrected artifact SHA was accepted on 2026-12-01 and GU01 was
  reconciled to it per S09.
- Phase 2 guard implementation: separately approved on 2026-12-01 and now in
  progress. The approved scope is limited to exact source projection and path
  composition across the live predecessor guard consumers.
- LISS-0594 source Phase 2 implementation: separately approved 2026-12-01;
  its Green status remains blocked on this supplement and final verification.
