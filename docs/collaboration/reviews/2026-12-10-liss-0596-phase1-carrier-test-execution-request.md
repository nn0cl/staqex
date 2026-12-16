# LISS-0596 Phase 1 Red scope extension — carrier-composition test

## Review Target

- Artifact: accepted Phase 0 carrier-test path amendment and this execution request.
- Current phase: Phase 1 Red; original bounded execution was approved and is in progress.
- Requested approval: execute the one-path Phase 1 Red scope extension below.
- Approval type: phase.
- Approved scope: update the existing carrier-composition candidate builder so it derives the exact LISS-0596 reader-wrapper shape over the previously accepted LISS-0595 projection.
- Implementation allowed: no. Tests, support and fixture evidence only; no production source changes.
- Post-review required: same-context review and separate Phase 1 Red acceptance; renewed Phase 2 implementation approval remains a distinct gate.
- Execution batch ID: none.

## Exact additional path

- `tests/test_liss_0593_guard_composition_red.py`

The file was already dirty before this task. Its accepted Phase 0 starting
SHA-256 is `a62768026943c68bf550721c9085517c4a616bd23357a00da259b1e835f03dde`.
The Phase 1 extension must preserve all content from that starting state and
record the resulting attributable diff. No other path is added by this
extension.

## Bounded test-only changes

1. Extend the `g_liss0595_support()` candidate builder to layer the exact
   LISS-0596 `with_predecessor_projection` wrapper over the accepted
   LISS-0595 expected bytes. The candidate must account for the wrapper on
   both `readonly_bytes` and `parser_bytes`, plus the exact LISS-0596
   `production_paths` / copy-closure additions already present in the approved
   support paths.
2. Preserve the existing G01/G05/G07 and F09 assertions, node IDs, positive
   pre/post copied-root cases, and stale/mutation negative controls. Change
   only the expected candidate composition required to express the reviewed
   new support bytes; do not weaken the actual readers or replace exact-byte
   checks with broad acceptance.
3. Keep the current exact LISS-0595 candidate hash and predecessor carrier
   bytes independently asserted. The new LISS-0596 candidate must be derived
   from the pre-approved starting carrier bytes plus the named projection,
   then verified against the actual LISS-0596 support candidate hash.
4. Preserve the current 26-entry predecessor public inventory assertion;
   LISS-0596 evidence artifacts remain separately returned by the explicit
   `new_test_paths()` successor projection.

## Verification after execution

- Run the focused G01/G05/G07/F09 carrier-composition nodes and the LISS-0596
  focused suite; list only the declared C03/C05/C07/C08/C10 Reds.
- Rerun the affected LISS-0590–0594 consumer cohort, including copied-root
  positive and negative cases. Compare all failures with the recorded
  pre-amendment run (419 passed / 10 failed).
- Verify the original file SHA and the single-file attributable diff, all
  carrier candidate hashes, `git diff --check`, Active-Red lifecycle, and
  spec verification.
- Report focused and inherited counts separately with tested HEAD,
  worktree state, Python 3.12.6 / platform, and any remaining failures.
- Root blocking suite runs after the amended Phase 1 consumer closure is
  reviewable; any later commit requires all blocking checks at that commit SHA.

## Decision

- [ ] Approved — execute only the additional test path and bounded changes above
- [ ] Needs revision
- [ ] Rejected

If the selection buttons are missing, reply in chat with: `Phase 1追加範囲を承認`.
