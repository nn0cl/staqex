# LISS-0596 C05/C10 alias-oracle Phase 1 Red correction request

## Review target and approval

- Accepted design: [Phase 0 C05/C10 alias-oracle amendment](2026-12-11-liss-0596-c05-alias-oracle-amendment.md), accepted by the Adjudicator on 2026-12-11.
- Current phase: Phase 1 Red correction execution authorized under the
  2026-12-11 LISS-0596 refactor-autonomy grant.
- Requested approval type: AI-delegated Phase 1 execution decision.
- Approved scope if accepted: modify the exact test/support paths and phase-transition records below; execute the focused and declared inherited/blocking verification.
- Implementation allowed: no. No product source change; Phase 2 requires corrected Phase 1 review/acceptance and a renewed implementation approval.
- Post-review required: same-context review and AI-delegated Phase 1
  acceptance under the grant.
- Branch / HEAD: `codex/liss-0596-residual-bodies` / `91f0f7a1268536095ec6f15130004f36201d7709`, dirty.

## Pre-edit evidence

Record exact starting hashes immediately before editing. Current observations:

| Path | Current SHA-256 |
|---|---|
| `tests/liss_0596_guard_support.py` | `e2413d6060a97f46cfd2e5aba131a93ce992bf1bbc77a44398c1170ff36ef4ac` |
| `tests/test_liss_0596_residual_body_split_red.py` | `eb815c5f3f445287e50cdc2f55b40d69918a4a4c6eb10d95d2e73b5db4871267` |
| `tests/fixtures/liss_0596/baseline.json` (read-only) | `291c7528b8c3f11b53a44bc6b0e3d75cfa806e227e3512bd1179d9738390a836` |
| `docs/testing/active-red-tests.toml` | `c31c5e1d42646dfc929e4447f65803434636888a039b5a00248fa0e84fb3b7a9` |
| LISS-0596 Issue | `f52a43d28a138481f391b246ae49d31aeae654851363d120e440a07db38b1ca1` |
| LISS-0596 spec | `e1ca182dedebc9479148adc93a445c8595bcb43149055f48aff6c53327c1fbe9` |
| WP-0176 | `bb8e502d944e4f054a29b79a04697aeb1084c34c83202b615fa8c976a3a8b501` |
| Phase 2 renewal Review Summary | `386d2269c5cf5edd7a1cd05810524b24a10675429e32b9f6f5064aba7a37629b` |
| Representative handoff | `642b079484beeeafd7d189a9e0a1a980c88d059e6e52b71c596306028d56a988` |

The Phase 1 Red execution verified all nine hashes before writing. The Issue,
spec, WP, Active-Red manifest, and handoff hashes above reflect the explicit
grant/phase synchronization made before the test edits. The baseline fixture
is explicitly read-only.

The Adjudicator authorized the LISS-0596 refactor-autonomy grant on
2026-12-11. Before execution the AI confirmed the nine target hashes below
matched the request's recorded values; after recording the grant in Issue/WP,
their current values will be refreshed immediately before test edits. No
source implementation is included.

## Exact allowed paths

Test/oracle edits:

- `tests/liss_0596_guard_support.py`: add only the three C10 exact alias entries to `APPROVED_FACADE_IMPORT_ALIASES`.
- `tests/test_liss_0596_residual_body_split_red.py`: add positive controls for the three exact owner/alias imports and negative controls for alternate aliases. Keep all accepted tests/assertions unchanged.

Phase transition and lifecycle synchronization:

- `docs/testing/active-red-tests.toml`: update only the LISS-0596 phase/review-condition metadata to the approved Phase 1 correction state.
- `docs/issues/LISS-0596-typechecker-parser-residual-body-split.md`
- `docs/specs/typechecker-parser-residual-body-split.md`
- `docs/work-plans/WP-0176-responsibility-split-batch-program.md`
- `docs/collaboration/reviews/2026-12-10-liss-0596-phase2-renewal-review-summary.md`
- `docs/collaboration/traces/2026-12-10-liss-0596-phase0-handoff.md`

The six phase/status records may receive only the corresponding current phase, approval-pending, and next-gate updates needed for lifecycle consistency. The existing Phase 2 decision remains historical evidence but is not executable until corrected Red is accepted and Phase 2 is renewed.

No fixture, source, predecessor guard, other test, or unrelated documentation path may change. No assertions may be weakened, renumbered, or excluded.

## Required controls and expected Red

Add two parameterized checks covering each exact pair:

1. `typechecking.declarations.check_access_bounds` imported as `_check_access_bounds` from the TypeChecker facade.
2. `typechecking.inference.type_of` imported as `_type_of` from the TypeChecker facade.
3. `parsing.top_level.parse_module_info` imported as `_parse_module_info` from the Parser facade.

Each exact alias must pass `assert_facade_projection` on the synthetic post-shape candidate; a different alias for the same owner symbol must fail with the alias-oracle rejection. Keep the C10 identity/public-export checks byte-for-byte and semantically unchanged.

The current focused baseline is 61 passed plus exactly nine declared Reds (C03 1, C05 4, C07 1, C08 2 parametrizations, C10 1). The six new alias controls should pass without source changes, yielding 67 passed plus the same nine declared Reds. Any changed Red count or unrelated failure is a blocker, not an expected result.

## Verification and reporting

Run separately and record actual SHA/tree state, environment, commands, counts, failures, exclusions and evidence:

1. Focused `tests/test_liss_0596_residual_body_split_red.py`.
2. Affected and inherited LISS-0590–0594 consumers (previous cohort: 429 passed).
3. Spec verification (previous cohort: 161/161).
4. Active-Red lifecycle, document lifecycle, and `git diff --check`.
5. Root blocking suite, excluding only the registered Active-Red test module (previous count: 3,628 passed).

The accepted dirty-file attribution limitation remains disclosed. Do not claim clean commit-SHA evidence; no commit is authorized. A later implementation requires review/acceptance of these corrected test hashes and renewed Phase 2 approval.

## Decision

- [x] AI-delegated approval — execute only this Phase 1 Red correction under
  the LISS-0596 grant, recorded 2026-12-11 after scope/hash review.
- [x] AI-delegated Phase 1 acceptance — 2026-12-11 after same-context review;
  corrected test SHA `88150cb347cee04ed5269796e8e29ef4fa532eda80db6a337ec0a7c96b457009`,
  support SHA `3020bef4f9e614a578ea3dfe13c0cd84c0f46d4d9d1d5f5cc763b0d6d0104545`.
- [ ] Needs revision.
- [ ] Rejected.

Reply fallback: `Phase 1 Red修正実行を承認`.
