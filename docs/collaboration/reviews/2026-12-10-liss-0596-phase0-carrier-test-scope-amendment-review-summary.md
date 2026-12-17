# Review Summary — LISS-0596 carrier-test scope amendment

- Scope: same-context review of a Phase 0 path amendment request after Phase 1 exposed an omitted exact-carrier consumer.
- Canonical documents: accepted LISS-0596 Phase 0 design, Phase 1 execution request, `docs/specs/typechecker-parser-residual-body-split.md`, `docs/collaboration/verification-policy.md`, `docs/collaboration/runtime-routing.md`.
- Changed files: amendment request and this summary; no test or production source changes for this amendment.
- Findings:
  - The current Phase 1 path list does not include the consumer that constructs expected support-carrier bytes. Disposition: apply by adding only `tests/test_liss_0593_guard_composition_red.py` to the candidate scope, pending human acceptance.
  - The file already contains user worktree edits. Disposition: preserve; record its current SHA-256 and require a delta review against that exact content.
  - The new support-module import is rejected by an inverse-closure guard. Disposition: already closed within the existing approved `tests/liss_0593_guard_support.py` path, with only the exact LISS-0596 import permitted.
  - A Phase 0 acceptance cannot imply Phase 1 execution. Disposition: explicit separate execution approval required in the request.
- Remaining blockers: separate Phase 1 amendment execution approval; Phase 1 review/acceptance; renewed Phase 2 implementation approval.
- Verification result: request, evidence traces, exact paths, and dirty-file hash reread; no tests run for the amendment itself. Prior `git diff --check` passed.
- Tested SHA/environment: no single committed tested SHA; dirty worktree at HEAD `91f0f7a1268536095ec6f15130004f36201d7709`; Python 3.12.6 / macOS arm64.
- New/resolved failures: 10 inherited carrier/inverse-closure failures remain from the Phase 1 run; no production-source failure introduced.
- Spec-to-change mapping: only the C08 historical-reader/copy-root composition evidence and exact carrier projections; no assertion semantics or source behavior changes.
- Consumer compatibility and structure-budget disposition: production tree is unchanged. The new test path is required to keep existing copied-root consumers and carrier projections fail-closed.
- Effective review route: `same_context`, weaker than separate-context review; configured in `docs/collaboration/runtime-routing.toml`. No review model is configured.
- Process lessons applied: preserve pre-existing carrier bytes and inventory the actual reader/copy consumers before finalizing the test path closure.
- Next approval required: Phase 1 amendment execution approval only. No edits to the added test path are authorized until then.

## Evidence links

- Canonical Register: `docs/specs/typechecker-parser-residual-body-split.md`
- Detailed Evidence: `2026-12-10-liss-0596-inherited-guard-phase0-design.md`, `2026-12-10-liss-0596-inherited-guard-phase1-red-request.md`, `2026-12-10-liss-0596-phase0-carrier-test-scope-amendment.md`
