# LISS-0607 Phase 3 Review (responsibility-split evaluation)

2026-12-25. The human approved performing Phase 3. Isolation is `same_context` (weaker than a separate context). The comparison baseline is the candidate that passed Phase 2 all-blocking (second run in `2026-12-24-liss-0607-full-blocking-verification.md`).

## Re-read subjects

LISS-0607, the R1 acceptance specification, `docs/collaboration/source-code-quality.md`, the R1 delta and 3 new files under `compiler/staqex/`, `tests/liss_0607_history.py`, `tests/test_liss_0607_history_boundary_red.py`, the R1 example.

## Changes made

- Separated the R1-specific "name the unnamed terminal Z readout with the observable" handling from `host.py::prepare_local_submit` and moved it to `local_iteration_sampling.py::bind_unnamed_z_readout`. The Host side keeps only re-execution of the compiled source and assignment of execution_id.
- `local_iteration.py` applies the naming only to the default submit (handling of a caller-supplied submit is unchanged).
- History pinned values: updated the SHA-256 of 3 files in `tests/liss_0607_history.py`. Assertions, fixtures and the target file list are unchanged.

## Consumer inventory

|Subject|Consumers|
|---|---|
|`prepare_local_submit`|`local_iteration.py` only (new in this candidate, unreleased)|
|`bind_unnamed_z_readout`|`local_iteration.py` only|
|`run_local_iteration`|lazy-import facade in `workflow.py`, R1 tests (`getattr`), `examples/host/local_iteration/run.py`|
|`select_z_sample` / `measure_point` / `make_point` / `sample_seed`|only within `local_iteration*.py`|
|`read_checkpoint` / `write_checkpoint`|`local_iteration.py` only|
|`_bind_angle_parameter` / `ExecutionContext`|only within `execution.py`|

The search is a static name search. Coverage of dynamic loading is not guaranteed. No public imports added or removed. No `host.py` → `local_iteration*` dependency is created; `local_iteration_sampling` → `host.Job` is added.

## Line counts and split judgement

|File|Lines (before→after)|Judgement|
|---|---|---|
|`host.py`|430→424|Retain. The R1 addition is 17 generic lines. The overrun comes from existing parts|
|`runtime/evaluation/execution.py`|494→494|Retain (below)|
|`local_iteration.py`|166→166|Retain. Config validation, iteration state and execution order are easier to read together|
|`local_iteration_sampling.py`|64→84|Retain. Within the responsibility of trial measurement and readout validation|
|`local_iteration_checkpoint.py`|55→55|Retain|
|`workflow.py`|186→186|Retain (facade only)|

The angle binding in `execution.py` (about 24 lines and a Protocol) could be extracted as a separate responsibility. However, the accepted boundary test pins the file list, so moving it requires changing the test's target list. The file would still exceed 300 lines after the move, so it is retained this time. Follow-up: a human decides whether to open a separate issue for splitting the whole of `execution.py` (owner: Adjudicator; deadline: decide before R1 is merged).

## Compatibility checks

- Ran the example with seeds 17 / 41 / 103 before and after the change; output JSON is byte-identical.
- Resumed, after the change, a checkpoint interrupted at 3 trials before the change; byte-identical to the pre-change complete run (seed 17).
- 63 cases of R1 acceptance, adjacent (hybrid workflow, local observation, workflow surface) and 0607 history boundary pass.

## Findings and disposition

- Acceptance specification 6 (reproduction from an installed distribution, CI on the release candidate SHA) is unverified. Outside Phase 3; a post-commit task.
- The arguments of `workflow.run_local_iteration(**options)` cannot be read from the facade. Retained this time because the implementation's explicit arguments in `local_iteration.run_local_iteration` validate them.
- Blockers: none (all-blocking result below).

## Next approval needed

An instruction to commit. This review permits no commit, push or PR.

## All-blocking result

- Status: **passed**. Tested: `f10f9dfd` + uncommitted candidate (dirty, provisional). SHA-256 list identical before and after (SHA of the list `79a5ad69d8fb687e85f018f9ea89970fa437d6be66f0326282b577df27df2bd2`).
- 2026-12-25 08:53:29 – 10:45:06 JST, macOS arm64, Python 3.12.6, pytest 9.0.3. Commands are the same as in the 2026-12-24 record.
- 13 CI-equivalent steps exit 0, specification 161/161, pytest 4,143/4,143 pass (0 fail, error or skip; no additional exclusions).
- Evidence: `/private/tmp/claude-501/s/074613133686/scratchpad/full-run3/` (temporary). pytest.log `e3055356e9ea57b4c20cf9a2fb2e427e8732bab0e046cd441af5c5f8cc647d42`, pytest.xml `4c7a8c96ea0dd2876722b75d23a6c8ef6f263b6168c3c5b4c83babb8425094a2`, spec.log `2cfd717140c051efb95a4a7a767f7adf2d6e41eea61cf7b495ced0f6585113fa`.
- Full Green: **yes** (limited to this uncommitted candidate and local environment. Document changes after verification, including this addition, are not included. CI and rerun after commit not done).
