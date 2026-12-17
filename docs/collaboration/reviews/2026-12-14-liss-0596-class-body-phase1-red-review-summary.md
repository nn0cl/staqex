# Review Summary — LISS-0596 class-body Phase 1 Red

## Review packet

- Scope: Phase 1 test, fixture, and guard correction for the approved 16-path class-body split. Production implementation remains outside this review.
- Canonical documents: [LISS-0596 specification](../../specs/typechecker-parser-residual-body-split.md), [Phase 0 design](2026-12-14-liss-0596-class-body-split-phase0-design.md), [execution record](2026-12-14-liss-0596-class-body-phase1-red-execution.md), [verification policy](../verification-policy.md), [runtime routing](../runtime-routing.toml).
- Changed files: LISS-0596 Red test/support/baseline; two pinned class-body source snapshots; LISS-0593 consumer-count projection, its composition test digest, and the execution record.
- Findings and dispositions:
  1. The old function-owner map and new mixin-owner map overlap for 193 names. **Applied:** synthetic generation now keeps the original implementation in its existing module owner and projects the current facade forwarding descriptor into the mixin owner. The two snapshots pin that second layer.
  2. Initial AST hashes were produced with a different host Python AST version. **Applied:** recomputed the 206 method hashes and both coordinator hashes under CPython 3.12.6; support checks pin the snapshot SHA and recompute the AST hashes.
  3. An inherited facade negative control attempted to mutate `type_of`, which is among methods moved to a mixin. **Applied:** the control now mutates the still-facade-owned constructor signature. It remains a negative signature-integrity check.
  4. The LISS-0593 suite pins the exact digest of its carrier test. **Applied:** updated that digest for the accepted Phase 1 count-projection change; the dedicated integrity test passes.
- Blockers: none for Phase 1 Red acceptance. Phase 2 source changes are not included or implied by this acceptance.
- Verification result:
  - Focused: `python3.12 -m pytest -q tests/test_liss_0596_residual_body_split_red.py` — 115 passed and the single expected C09 missing-owner Red; exit 1, as designed.
  - Synthetic/copy projection: R02/C08 — 3 passed.
  - Inherited: `python3.12 -m pytest -q tests/test_liss_0593_pure_families_red.py tests/test_liss_0593_guard_composition_red.py` — 339 passed, exit 0.
  - Spec verification — 161/161. Active-Red lifecycle — pass. `py_compile` and `git diff --check` — pass.
- Tested SHA/environment: dirty worktree at `7a8a38c5802e7356f85119e3eca194802e3bfef0`; Darwin 27.2.0 arm64, CPython 3.12.6, pytest 9.0.3. These are worktree results; no all-blocking root-suite or commit-SHA verification was performed.
- New/resolved failures: the initial R02/C08 errors came from conflating historical function owners with mixin descriptor owners; fixed and rerun. The initial inherited-suite digest failure was fixed and the full inherited command rerun successfully. No failures remain unexplained in the executed Phase 1 scope. Other root-suite tests are unassessed in this phase.
- Spec-to-change mapping: exact 16-path inventory and single-owner controls (K01/K05); forwarding descriptor and relative-import snapshot pinning (K01/K03); historical successor and copied-root projections (K05); consumer-count layer updates preserve the later 41-path inventory. No product assertions were removed or weakened. One negative-control target changed to a still-facade-owned method for the reason above.
- Consumer compatibility and structure: the synthetic successor exercises the previous function-owner layer plus the new mixin descriptor layer, including copied-root consumers. Actual production consumers and behavior compatibility remain Phase 2/3 verification work. No source-size disposition is claimed in Phase 1.
- Effective review route: `same_context`, required by `runtime-routing.toml`; this is weaker isolation than a separate-context reviewer. I re-read the Phase 0 design, execution record, changed test/support/fixture material, and deterministic outputs from disk. No separate model or review isolation was available. No routing or verification-policy exception was used.
- Phase 1 disposition: accepted by AI under the task-local refactor autonomy grant after this same-context review.
- Next gate: Phase 2 implementation was separately approved by AI under the grant; see [Phase 2 implementation decision](2026-12-14-liss-0596-class-body-phase2-implementation-decision.md). No human authorization for delivery operations is implied.

## Evidence links

- Canonical Register: [LISS-0596](../../issues/LISS-0596-typechecker-parser-residual-body-split.md)
- Representative Trace: [WP-0176 batch trace](../traces/2026-12-04-wp-0176-batch-model-proposal.md)
- Detailed Evidence: [Phase 1 execution record](2026-12-14-liss-0596-class-body-phase1-red-execution.md)
