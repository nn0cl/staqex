# LISS-0596 Phase 1 correction — reject duplicate old-owner bodies

## Decision record

- Current phase: Phase 1 Red accepted; a test-oracle gap was found before Phase 2.
- Requested approval type: AI-delegated Phase 1 correction execution under the
  human LISS-0596 refactor-only grant.
- Implementation permission: none. Production source, fixtures, behavior
  assertions and blocking-suite definitions are excluded.
- Review isolation: `same_context` under `docs/collaboration/runtime-routing.toml`.
- Post-review: re-review and re-accept the corrected Phase 1 Red result before
  the separate Phase 2 implementation decision.
- Delivery: commit, push, PR, CI delivery and merge remain excluded.

## Finding and correction

The accepted `assert_exact_owner_layout()` checks for one exact body at its new
owner and detects a duplicate implementation in the facade class. It does not
reject the same method definition remaining as a module-level function in its
previous owner. The accepted requirement is one exact owner across the
successor tree, so Phase 2 could otherwise pass while leaving duplicate
implementations behind.

Add an exact check using `method_owners_before_addon` for all 54 moved methods:
the previous owner module must no longer define the function. Add one synthetic
successor negative control that copies a moved exact AST body back to its
previous module and confirms the structural oracle rejects it. Keep all
accepted hashes, owner IDs, method names, fixtures, public/private behavior
assertions, and current four expected Red IDs unchanged.

## Exact path boundary and pre-edit hashes

Only these test paths may change:

| Path | Pre-edit SHA-256 |
|---|---|
| `tests/liss_0596_guard_support.py` | `ec698d74a4e9fefb0355a2db3def0f7ca624e0f8fe988f63a6dfd686be602221` |
| `tests/test_liss_0596_residual_body_split_red.py` | `56ed4a6d7def98ffb65c3b4cfa79b962af012b6014661c468eb13519874fec75` |

The current Phase 1 acceptance evidence and lifecycle records are read-only
until the correction is reviewed. Any additional required path is a stop
condition for a new bounded design.

## Verification

- Run the exact added duplicate-owner negative control and the focused LISS-0596
  suite. Preserve the same four expected structural Reds.
- Rerun full inherited `tests/test_liss_059[0-4]*.py`, adjacent
  LISS-0584/0585/0587/0588/0589, spec and lifecycle checks, syntax/import/cycle
  checks, and `git diff --check` before re-accepting Phase 1.
- Keep expected Red/pass outcomes separate. Do not begin implementation in this
  correction.

## AI-delegated decision

- Phase 1 correction execution is approved on 2026-12-14 under the human grant,
  after same-context review of this exact two-file change and both pre-edit
  hashes.
- Phase 1 acceptance and Phase 2 implementation remain separate recorded
  decisions.
