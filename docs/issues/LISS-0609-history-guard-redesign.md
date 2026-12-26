# LISS-0609: stop historical comparisons from blocking unrelated changes

- Status: in progress. [ADR 0230](../architecture/adr/0230-historical-evidence-is-verified-at-pinned-commits.md) accepted 2026-12-27; [test classification](LISS-0609-test-classification.md) approved 2026-12-27.
- Priority P0 (blocks LISS-0608 and LISS-0104), size L. Architecture Path.

## Steps

1. Accept or revise ADR 0230. Done 2026-12-27.
2. Classify every affected test as keep, replace or remove, with the invariant it protects. Approved 2026-12-27.
3. Confirm the past proofs run at their pinned commits.
4. Apply the approved changes, then verify that a one-line compiler change passes the blocking suite and that behavior, consumer and retirement mutations are still rejected.

## Measurement

2026-12-26, main `daa38901` plus the LISS-0608 one-line change: 160 failed, 142 errors, 1662 passed. Files: `tests/test_liss_0583_guard_migration_red.py`, `0584_repair_boundary`, `0585`–`0592` guard, ownership and boundary tests, `0593`, `0596`, `0604`, `0606` and `0607` history tests. Control run of the same 302 tests without the change: 302 passed (31 min), so the one line causes all of them.

## Pinned evidence for past proofs (step 3)

Commit `daa38901` (main). CI run 51903690695 passed there: repository sanity, spec verification and kernel root suites, the last running `python3 -m pytest tests/ -q` with no excluded files and full history. To run the removed proofs again:

```bash
git worktree add --detach ../qpex-pinned daa38901
```

```bash
cd ../qpex-pinned && python3 -m pytest tests/test_liss_05[89]*.py tests/test_liss_060*.py -q
```

This is the last commit holding all reviewed layers, not each Issue's original merge.
