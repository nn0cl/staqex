# LISS-0609: stop historical comparisons from blocking unrelated changes

- Status: done (2026-12-27). Merged into main with [PR #639](https://github.com/nn0cl/staqex/pull/639) (merge commit `fab84194`) on the human's instruction, after its three CI checks passed. [ADR 0230](../architecture/adr/0230-historical-evidence-is-verified-at-pinned-commits.md) and the [test classification](LISS-0609-test-classification.md) were accepted 2026-12-27.
- Priority P0 (blocks LISS-0608 and LISS-0104), size L. Architecture Path.

## Steps

1. Accept or revise ADR 0230. Done 2026-12-27.
2. Classify every affected test as keep, replace or remove, with the invariant it protects. Approved 2026-12-27.
3. Confirm the past proofs run at their pinned commits. Done: see the pinned evidence below.
4. Apply the approved changes, then verify that a one-line compiler change passes the blocking suite and that behavior, consumer and retirement mutations are still rejected. Done: see the result below.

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

## Result (step 4)

At `f36fe400`, macOS arm64, Python 3.12.6: 13 repository sanity steps passed, spec verification 161/161, `pytest tests/` 3,119 passed in 6 min 33 s, PR-only trace check passed. The count was 4,143 before; the difference is the removed test functions and their parameter cases.

On the same test content: the LISS-0608 one-line compiler change passed all 940 tests of `test_liss_05[7-9]*` and `060*`; restoring a retired module, removing a public export, copying a moved body back into a facade and changing a rejection message key each failed.

CI on PR #639 at `7066858c`: repository sanity, spec verification and kernel root suites passed. Kernel root suites took 18 minutes.

Open after this Issue: LISS-0608 (CLI relative path) can proceed.

2026-12-27. Process review: one record gap. The [work trace](../collaboration/traces/2026-12-27-liss-0609-adr-0230.md) pointed to a result entry that was never added, and was merged that way; the entry is added with this closing change. No approval or phase deviation found. Disposition: fixed, no new lesson.
