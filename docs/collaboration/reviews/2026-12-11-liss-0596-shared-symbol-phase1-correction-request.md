# LISS-0596 shared-symbol Phase 1 Red correction

## Design check

- Scope: align the Phase 1 structural oracle with the already accepted
  `SHARED_SYMBOL_OWNERS` inventory for TypeChecker and Parser shared symbols.
- Expected behavior: move existing declarations to their accepted family
  owners and re-export the same objects from the existing facades; public and
  private consumer behavior, state ownership, diagnostics and ordering remain
  unchanged.
- Phase: Phase 1 Red correction only. No production implementation is
  authorized by this packet.
- Grant: the 2026-12-11 LISS-0596 refactor-only grant delegates bounded Phase
  1 corrections, review and acceptance on
  `codex/liss-0596-residual-bodies`.
- Exact files: `tests/test_liss_0596_residual_body_split_red.py`,
  `tests/liss_0596_guard_support.py`,
  `docs/issues/LISS-0596-typechecker-parser-residual-body-split.md`,
  `docs/specs/typechecker-parser-residual-body-split.md`,
  `docs/work-plans/WP-0176-responsibility-split-batch-program.md`,
  `docs/testing/active-red-tests.toml`,
  `docs/collaboration/process-lessons-log.md`, this request, and its
  Review Summary at
  `docs/collaboration/reviews/2026-12-11-liss-0596-shared-symbol-phase1-correction-review-summary.md`.
  No production path or immutable source snapshot may change.
- Design evidence: the accepted Phase 0 helper inventory already declares
  `Ty`, `ParseError`, `_restore_parse_error`, `_call_op_name`, `_payload_for_dim`,
  `_promote`, three TypeChecker constants, and three Parser constants and
  their destinations. `Parser` itself remains the sole facade-owned cursor
  state object; nested construction continues through the accepted constructor
  port.
- Context excluded: unrelated dirty LISS-0593/0594 carriers, WP-0175 defects,
  product behavior changes, public API changes, other compiler paths, commit,
  push, PR, CI delivery and merge.
- Verification: focused LISS-0596 Red; inherited LISS-0590–0594 readers and
  copied-root controls; public identity and exception serialization; spec,
  lifecycle, syntax and diff checks. Report expected structural Reds separately.
- Routing: host implementation, same-context reviewer, deterministic Python
  tests; no model override is configured.

## Correction design

The current C01/C05 oracle incorrectly treats the original location of shared
module-level definitions as an invariant, although Phase 0 assigns those
definitions to existing `context.py` and family modules. Replace location-only
checks with these exact contracts:

1. The facade exports the exact same `Ty` and `ParseError` class objects owned
   by `typechecking.context` and `parsing.context`. Their documented
   construction, formatting, exception fields, `args`, pickle restoration,
   and original facade-qualified `__module__` metadata remain covered.
2. Every original shared declaration listed in
   `SHARED_SYMBOL_OWNERS` has exactly one AST-equivalent definition in that
   owner module and no duplicate definition in either facade. `Parser` remains
   the one facade-owned class because it owns the live cursor.
3. Successor facade projection permits removal only of those pinned shared
   declarations, while preserving every other original module/class node and
   import. Added facade imports must resolve to the pinned owner and symbol.
4. Historical projections restore the exact original declarations. Synthetic
   successor roots include the same shared declarations, so inherited readers
   validate both source generations through their real entrypoints.
5. Negative controls reject a missing/duplicate shared owner, a changed owner
   AST, an unapproved moved declaration, and a facade import from the wrong
   owner. No assertion is removed or broadened to arbitrary source changes.

## Decision

- AI-delegated Phase 1 correction execution: approved under the existing grant
  at design intake. This is a test-oracle correction for an already accepted
  Phase 0 destination inventory, not a new production path or architecture
  decision. Same-context result review and acceptance are still required.
- Implementation permission: no. Production remains frozen until corrected
  Red tests are reviewed and accepted, followed by a renewed Phase 2 decision.
- Post-review required: yes; same-context review and separate Phase 1
  acceptance record are required before Phase 2 resumes.
