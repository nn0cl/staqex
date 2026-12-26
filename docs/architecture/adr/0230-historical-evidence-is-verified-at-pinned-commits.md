# ADR 0230: Historical evidence is verified at pinned commits, not against the live tree

## Status

Accepted by the Adjudicator on 2026-12-27. Acceptance authorizes no test or code change by itself; see Decision 3.

## Context

The responsibility-split and retirement Issues (LISS-0583 to LISS-0607) proved that each move preserved behavior by comparing the working tree with fixed source bytes. Those comparisons stayed in the blocking suite. Each later change must therefore add another reviewed layer that restores the older bytes; `tests/liss_0607_history.py` requires every other file under `compiler/staqex/` to equal release `f10f9dfd`.

Measured on 2026-12-26: one changed line in `compiler/staqex/compilation/entrypoints.py` on main `daa38901`, running `tests/test_liss_05[7-9]*.py` and `tests/test_liss_060*.py`, gave 160 failures and 142 errors (1662 passed, 1 h 20 min).

## Dependency Adoption Evidence

Not applicable.

## Decision

1. A proof that a past change preserved source or behavior is verified at the commit where it was reviewed. It is not required of later trees.
2. The blocking suite keeps only invariants that must hold for every future tree: behavior, public and private consumer imports, serialization, error boundaries, module ownership, and absence of retired modules.
3. A test that requires unrelated live source to equal fixed bytes is removed from the blocking suite. Each removal is listed with the invariant that replaces it, or the reason none is needed, and approved by the Adjudicator before the test changes.
4. The pinned commit and command for each past proof are recorded so it can be run again.

## Alternatives

- Add a reviewed layer per change (current practice). Keeps every comparison; cost and test edits grow with each change.
- Keep the comparisons but exempt files listed in a manifest. Smaller edits per change, but the manifest approves anything added to it.
- Delete the historical tests. Simplest, but loses the recorded way to re-run the proofs.

## Consequences

- Ordinary compiler changes no longer require edits to history tests.
- The blocking suite no longer detects an unreviewed edit to a file merely because its bytes differ. Code review and behavior tests must cover that.
- Past proofs stop being re-checked on every run.

## Open questions

- Whether each historical suite runs unchanged at its pinned commit. Not yet tried.
- Which live invariants are currently covered only by a byte comparison. The [test classification](../../issues/LISS-0609-test-classification.md) answers this before any removal.
