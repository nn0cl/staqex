# R1 Sweep and iteration of local quantum experiments

2026-12-23. Phase 0 acceptance specification based on main f10f9dfd. Accepted by the human on 2026-12-23; writing and running Phase 1 Red approved. Owned by [LISS-0607](../issues/LISS-0607-r1-reproducible-local-iteration.md).

## Current route and gaps

|Place|Confirmed evidence|Connection needed in R1|
|---|---|---|
|[WorkflowPlan](../../compiler/staqex/workflow.py)|Creates an immutable JobRequest from bindings and iterates on the result of the injected submit. The [iteration test](../../tests/test_hybrid_workflow_red.py) supplies mock Jobs|Connect real local execution to submit and verify observation ID, executed binding, budget and history|
|[Host local execution](../../compiler/staqex/host.py)|submit_source/submit_path run the Evaluator after compilation and obtain terminal measurement given seed and Host input. Evidence of a counting experiment connecting Workflow bindings to this entry point is unconfirmed|Match typed binding of the input angle and per-shot trials on the existing canonical route. Distinguish marginal from actual sample counts|
|[LocalObservationAdapter](../../compiler/staqex/observation_execution.py)|Values come from the injected source. The values of the [existing test](../../tests/test_local_observation_plan_execution_red.py) are a dedicated fake|Trace the source of values to actual terminal measurement and trial ID|
|[Workflow lifecycle](../../compiler/staqex/workflow_lifecycle.py)|The same-named WorkflowPlan is a different type. Evidence of connection from events and matching to iteration is unconfirmed|Reuse the existing identification principles; do not treat persistence or recovery as implicitly provided|

Keep the observation and immutability of the [existing iteration contract](staqex-hybrid-workflow.md). The new public route selects observation results strictly. The handling of the single unnamed measurement used by old callers is changed only after existing consumers and compatibility conditions are settled. Keep the Kernel's terminal measurement, the meaning of Semantic IR and the Host control boundary.

## Proposed acceptance conditions

1. **Real input and real measurement**　Apply RY(θ) to |0⟩ and terminally measure Z. Bind the angle in radians to the same Staqex source. Pass through the canonical compile and local execution route. Actual samples satisfy n₀+n₁=4,096 and the estimate is (n₀−n₁)/4,096. The theoretical value cos(θ) is used only by the verifier. Do not inject cos(θ) into execution results.
2. **Sweep and iteration**　The sweep measures 0, π/4, π/2, 3π/4 and π in order. The iteration searches from the midpoint of the interval [0,π] for the target ⟨Z⟩=0.5, increasing the angle if the estimate interval is above the target and decreasing it if below. The acceptance judgement is |estimate−0.5|+half-width ≤0.12. Inconclusive if the interval overlaps without meeting the acceptance condition. Record the results measured on the real route and check that the next point can be recomputed from them. Also check, with a negative case that replaces only the acceptable measurement result for the same starting binding and state, that the selected next point changes.
3. **Statistics and budget**　5 points and at most 8 iterations form one trial group; run 3 groups with master seeds 17, 41 and 103. Derive seeds from trial ID and shot number by a stable rule and keep them on resume. For binary Z use the Hoeffding two-sided half-width sqrt(2 ln(2×39/0.05)/4096), giving at least 95% simultaneous confidence over at most 39 comparisons in 3 groups. Match theoretical values of fixed points and conditional theoretical values of adaptive points against the intervals. Each group has at most 53,248 shots. If the budget is short, do not start the next trial, and distinguish reaching the limit from convergence or scientific refutation. The premise of the statistical judgement is independent shots and identical experimental conditions.
4. **Identity of results**　Update only from terminal results matching the declared observation ID and execution ID. Reordering multiple observations does not change the output. Reject missing, duplicate, sink-metadata contradiction and partial or failed results before producing the next point. With the example of limit 1, do not confuse the final measured parameter with the unexecuted next point. If the commit of a completed point is the final round, do not call the next-point computation.
5. **Interrupt and resume**　Verify identity of source, plan, version, execution conditions and observation definition, and store trial ID, binding, raw data, interval, state and stop reason. Completed trials are not resubmitted and are reflected once in budget and aggregation. Unconfirmed trials are not asserted as complete; provide steps and an example for recovering them as the same logical trial. Reject corrupted checkpoints and checkpoints of different settings.
6. **Release quality**　A third party reproduces the whole route from the installed distribution and bundled experiment. Under closed experimental conditions, confirm reference values, final parameters, history, stop reason, seed and uncertainty. Negative cases must detect double counting, unrelated observations, wrong seeds and fixed responses. Do not adjust numeric thresholds after seeing results. Run all-blocking, specification, distribution and CI on the actual SHA of the release candidate.

## Implementation candidates and verification entry

Candidates are `compiler/staqex/workflow.py`, `host.py`, `observation_execution.py` and Host-side helper modules needed for the resume responsibility. Red candidate is `tests/test_liss_0607_local_iteration_red.py`. The focused run proposal is `python3 -m pytest tests/test_liss_0607_local_iteration_red.py tests/test_hybrid_workflow_red.py tests/test_local_observation_plan_execution_red.py tests/test_workflow_surface_red.py -q`. The command for the distribution and the minimal expression showing angle binding in canonical source are Phase 0 review items. Paths and commands at this point are drafts.

## Dependency to R3

|Reused from R1|Added in R3|
|---|---|
|Typed binding, correspondence of results and next input|Multiple parameters, trial state, optimization method and convergence conditions|
|Observation ID, finite shots, raw data, error and resource limits|Pauli-term and basis-wise measurement, energy error accounting for covariance, applicability conditions of gradients|
|Execution history, budget, interrupt and resume|Lineage of each bond distance, initial value and final re-measurement|
|Verification by independent reference solutions|Exact diagonalization of the same model and particle-number subspace, independent reference curve, provenance of molecular data|

The local release of R3 does not assume real-device use of R2. The [current A03](../../examples/applied/A03_h2_vqe/README.md) is treated as a regression control of time evolution.
