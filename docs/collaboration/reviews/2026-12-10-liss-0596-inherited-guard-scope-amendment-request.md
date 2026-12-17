# LISS-0596 inherited-guard compatibility amendment request

## Decision requested

- Current phase: Phase 2 Green stopped at an inherited-reader compatibility boundary.
- Requested approval: Phase 0 scope/design investigation for a bounded amendment that composes the LISS-0596 post-split source shape with the existing LISS-0590–0593 historical readers.
- Implementation permission: none. This request authorizes inventory/design only; test edits, guard edits, and source implementation remain separate gates.
- Post-review required: yes. Any amended Phase 1 Red needs separate execution approval, review, and acceptance. Phase 2 implementation must then be renewed against the accepted amendment.

## Evidence

- Branch: `codex/liss-0596-residual-bodies`.
- Source baseline: `91f0f7a1268536095ec6f15130004f36201d7709`; the uncommitted Phase 2 attempt has since been returned to baseline.
- Focused LISS-0596: 60 passed; owner AST, facade projection, API identity, compile consumer, and nested-parser cases pass.
- Inherited LISS-0590–0594 consumer cohort: 375 passed, 82 failed.
- Spec verification: 161/161 passed.
- Active-Red lifecycle: passed (`entries=1`).
- Root blocking suite: 3,502 passed, 120 failed, 6 errors. Failures include predecessor guard projections, public import/export manifests, and a family dependency check.
- Environment: Python 3.12.6, macOS arm64. Worktree is dirty, including four pre-existing unrelated LISS-0593/0594 test/support edits.

## Failure class

The inherited failures arise where predecessor readers assume their accepted successor is the newest live shape. Examples include the LISS-0590 reader requiring exactly one historical TypeChecker operator alias/factory, and the LISS-0591 reader requiring byte-exact `parsing/operators.py`. The accepted LISS-0596 ownership map adds facade imports/wrappers and moves additional methods into already-guarded successor modules. These readers reject that composition before the historical consumer behavior can be evaluated.

The Phase 2 packet explicitly excludes guards, tests, manifests, and other non-source paths. Weakening the readers or widening that path set during Phase 2 would violate the approved boundary.

## Proposed Phase 0 investigation boundary

Inventory the smallest exact set of inherited support modules and consumer assertions that must distinguish (a) immutable predecessor evidence from (b) the exact LISS-0596 live successor projection. Preserve each predecessor reader's historical byte projection and negative controls. Determine whether the amendment can be expressed solely in support projections plus bounded Active-Red regression tests, and enumerate every resulting test, support, fixture, and lifecycle path before proposing Phase 1.

Candidate readers to inspect from observed tracebacks:

- `tests/liss_0590_guard_support.py`
- `tests/liss_0591_guard_support.py`
- `tests/liss_0592_guard_support.py`
- `tests/liss_0593_guard_support.py`

No paths above are approved for editing by this request. The inventory must confirm the exact set, inherited consumers, test IDs, fixtures, and candidate-byte contracts first.

The Phase 0 investigation is complete. The proposed exact amendment boundary,
17-path production projection, legacy-reader composition order, alias contract,
and Phase 1 test/fixture paths are in the linked
[Phase 0 design](2026-12-10-liss-0596-inherited-guard-phase0-design.md).
The design changes no tests or production files.

## Alternatives

1. **Approve Phase 0 compatibility investigation (recommended):** define an exact historical/live projection amendment and test inventory; no edits or implementation yet.
2. **Keep the current Phase 2 boundary:** stop this batch and return the implementation attempt to baseline; record the inherited-reader conflict as a newly scoped follow-up task.

## Decision

- [x] Approved — Phase 0 compatibility investigation only; user selected this option on 2026-12-10.
- [ ] Keep current Phase 2 boundary and stop this batch
- [ ] Needs revision

The production attempt was returned to baseline with the user's explicit
approval. This Phase 0 decision authorizes inventory and design only; it does
not authorize test, fixture, guard, manifest, or production edits.
Acceptance of the linked Phase 0 design is a separate decision and does not
authorize Phase 1 execution.
