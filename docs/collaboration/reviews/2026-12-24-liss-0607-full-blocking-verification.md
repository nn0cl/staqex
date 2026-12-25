# LISS-0607 All-Blocking Verification Record (after acceptance of the additional correction Phase 1)

- Scope: all-blocking (with focused and adjacent breakdown)
- Status: **failed** (2 of 4,143 failed)
- Tested SHA and tree/dirty state: `f10f9dfd719b39cb3eca34fbb1e4c80f413ff488` + uncommitted candidate (dirty). The SHA-256 list of changed and untracked files is identical before and after the run (SHA of the list itself `b7f175a5fff168f442a3127d07583c3a308c220f4b22ad995b9fd179e02c9403`). Provisional because uncommitted.
- Baseline SHA and comparable environment: `f10f9dfd`, same machine and Python. Only the 2 failed cases were run on the baseline; no whole baseline run.
- Command and working directory: repository root. The 13 repository-sanity steps of `.github/workflows/ci.yml` (PR-only contract-change omitted, `/tmp` output redirected to the scratchpad), `python3 tests/spec_verification/run_all.py`, `python3 -m pytest tests/ -q -rfE --tb=short` (with active-Red ignore arguments, registered entries=0).
- OS, runtime and dependency versions: macOS (Darwin 27.3.0) arm64, Python 3.12.6, pytest 9.0.3. Not run on CI (Linux etc.).
- Start/end time, exit code: 2026-12-24 13:30:21 – 15:22:00 JST. 13 steps and specification verification exit 0, pytest exit 1.
- Total, failures, errors, skipped/excluded: pytest 4,143 cases, 4,141 pass / 2 fail / 0 error / 0 skip. Specification 161/161. Distribution verification (steps 8 and 13) pass.
- Failure IDs, new/resolved failures: 2 new (both pass on the baseline).
  - `tests/test_liss_0594_unitarity_family_red.py::test_follow_on_stays_outside_the_26_path_semantic_cohort[liss_0591_guard_support]`
  - same `[liss_0593_guard_support]`
- Root causes and affected/unassessed suites: the subprocess in the copied tree raised `ImportError: cannot import name 'liss_0607_history'`. `g_stage` in `tests/test_liss_0593_guard_composition_red.py` did not copy the helper newly imported by `tests/liss_0596_guard_support.py`. The earlier correction added the copy inside only one test of that file, so it did not reach this test, which uses `g_stage` from another file.
- Exclusions and human disposition: no additional exclusions.
- Evidence location tied to tested SHA: `/private/tmp/claude-501/s/074613133686/scratchpad/full-run1/` (temporary; may disappear). SHA-256: pytest.log `01d98a70e49b39e01df357f479e90725bbc325b78ed6032fdb865fee0fab7dfc`, pytest.xml `9d0dd30cbcd41b6fcb66d86ee439ee0401af3d5d610160eba66f9a01574c6d34`, spec.log `2cfd717140c051efb95a4a7a767f7adf2d6e41eea61cf7b495ced0f6585113fa`.
- Breakdown (from JUnit of the same run):
  - focused (R1 acceptance `test_liss_0607_local_iteration_red`): 23/23 pass
  - adjacent (history and guard families): 0606 history 237/237, 0606 retirement 54/54, 0607 history boundary 25/25, 0593 composition 242/242, 0594 unitarity 33/35
- Consumer inventory, before/after imports, private symbols, dynamic-loading limits: unknown (not inventoried in this run; handled in Phase 3).
- Acceptance clause → change → test mapping: see `2026-12-24-liss-0607-history-four-test-phase1-red.md`.
- Assertion/fixture/exclusion/behavior changes and disposition: same (accepted).
- Structure exceedances: not evaluated (Phase 3).
- Review routing evidence, availability and budget gaps: review same_context. No separate-context review.
- Full Green established: **no**

## Second run (re-verification after the fix)

The record above is the first result. The current result is in this section.

- Status: **passed**
- Fix (tests only): moved the helper copy from the G03 test into `g_stage` in `test_liss_0593_guard_composition_red.py`, and followed with the reviewed delta in `test_liss_0606_legacy_retirement.py` and the pinned SHAs in `test_liss_0606_history.py`.
- Tested SHA and tree/dirty state: `f10f9dfd` + uncommitted candidate (dirty, provisional). SHA-256 list identical before and after (SHA of the list `e9abc96f38108f49deabd5fbc1bda31fff85f454890193d14ce0ec33bb8ea8ab`).
- Prior check: the 4 files 0593 composition, 0594, 0606 retirement and 0607 boundary 356/356 pass; 9 cases of 0606 history using pinned values pass.
- Command, environment: same as the first run.
- Start/end time, exit code: 2026-12-24 17:27:54 – 19:17:29 JST. 13 steps, specification verification and pytest all exit 0.
- Total, failures, errors, skipped/excluded: pytest 4,143/4,143 pass, 0 fail / 0 error / 0 skip. Specification 161/161. No additional exclusions.
- Failure IDs: none (the 2 of the first run are resolved).
- Breakdown: R1 acceptance 23/23, 0606 history 237/237, 0606 retirement 54/54, 0607 boundary 25/25, 0593 composition 242/242, 0594 unitarity 35/35.
- Evidence: `/private/tmp/claude-501/s/074613133686/scratchpad/full-run2/` (temporary). pytest.log `6124968cc059c851b0a76354e866bb97fa0c37926b23d2655cfa4af67d575870`, pytest.xml `65917b9af255f0a3f391f70710f377b8c67b7e56b67f096a033774280ca663a3`, spec.log `2cfd717140c051efb95a4a7a767f7adf2d6e41eea61cf7b495ced0f6585113fa`.
- Full Green established: **yes** (limited to this uncommitted candidate and local environment. Document changes after verification, including this addition, are not included. CI and rerun after commit not done).
