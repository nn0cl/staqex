# WP-0177 Development order toward releases that reproduce quantum experiments

2026-12-23 / baseline main f10f9dfd / Architecture Path, plan approved / initial and current size XL.
The human approved the plan and the start of Scope / Phase 0 design of R1 and R2 on 2026-12-23. The same day the human accepted the Phase 0 specifications of R1 and R2.

[Resume procedure and deliverables for Sol](../collaboration/handoffs/2026-12-23-wp-0177-sol.md) — R1 and R2 Phase 0 accepted.

## Goal and release order

Complete in Staqex everything from describing a physical model through observation, iteration, error evaluation and third-party reproduction. Following the [v1 goal](WP-0025-staqex-v1-north-star.md), the release units are below. Numbers are the recommended order and do not denote calendar years, versions or new approval gates.

|Order|Experiment and subject to release|Required premise|Deliverable used for the release judgement|
|---|---|---|---|
|R1|Sweep a single-qubit rotation angle locally and decide the next point from observed values|Existing Host and real simulator|Inputs, estimates and errors, iteration history, stop reason, a resumable experiment set|
|R2|Measure Bell and GHZ correlations on IBM Quantum Open Plan|Common result and statistics contracts, IBM real-device confirmation|Transpiled circuits, real jobs, raw measurement results and theoretical values, comparison with local|
|R3|Vary the H₂ bond distance and obtain the ground-energy curve with VQE|R1, independent physical reference values|VQE completed locally, convergence history, difference from reference and uncertainty|
|R4|Bring the same variational experiment to a real device and measure the effects of noise and execution resources|R2 + R3|Completed iteration on a real device, before and after circuit optimization, comparison before and after mitigation|
|R5|Reproduce the same experiment on another real device and a large-scale simulator|The corresponding R1–R4 contracts|Release additional devices and larger computation scale independently|
|R6|Evaluate resources and failure probability of logical circuits under error correction|Verified circuit and resource representation and code model|Verifiable estimates; separate measurement if execution is claimed|

**Shortest route**　First fix the minimal set of input, observation and evidence shared by R1 and R2. In parallel with R1 implementation, confirm IBM terms of use, current SDK, device capability and account-side constraints. Do not stop R3 while R2 waits for real devices. R2 and R3 can be released from whichever passes. Their integration is R4. Do not make R5's GPU etc., the Rust migration, additional providers or new generic syntax premises of the first version. R6 need not wait for R5 to complete.

## Acceptance proposals for the first 4 releases

### R1 Iterative computation, observables, statistics

- Reuse the [Host iteration contract](../specs/staqex-hybrid-workflow.md), [workflow](../specs/staqex-workflow-surface.md) and [measurement plan](../specs/staqex-v1-measurement-plan-and-shot-allocation.md). Keeping the Kernel's terminal measurement, the Host creates new requests from immutable experimental conditions and per-iteration bindings. No dependency on raw simulator internal state.
- The example is a single-qubit Y-axis rotation and Z observation. Sweep the angle, then search within an interval for an angle approaching the target from observations. The analytic value cos(θ) is used only for independent comparison. Store multiple points and seeds, finite shots and exact reference, estimation error and intervals.
- Distinguish convergence, iteration limit, total shot limit, interruption and failure. On resume, match inputs and stored results and prevent double execution and double aggregation of completed points. Check that replacing execution results also changes the next point.

### R2 IBM Quantum Open Plan

- Reuse the [IBM real-device plan](WP-0132-ibm-quantum-real-qpu.md) and [IBM route selection](../issues/LISS-0515-ibm-quantum-route-selection.md). They are separate from the scientific Workflow plan of the same number. Review the delta if the existing selection needs to change.
- Following the [common real-device contract](../specs/staqex-multi-provider-qpu-execution-contract.md), match inside the Host adapter the supported range of OpenQASM 3, current Sampler and Executor, device-specific instructions and connectivity, and bit order. IBM SDK and secrets stay outside the Kernel and artifacts.
- Designate the free instance explicitly. Stop submission if the plan, remaining quota, feasibility and grounds for the budget cannot be confirmed. Automatic switching to paid targets and implicit resubmission are forbidden. Real-device use is explicitly approved separately. Verify job ID storage, status query, result retrieval, cancellation, failure and matching after communication loss.
- Run Bell and 3-qubit GHZ on a real device. Also verify bit order with an asymmetric known input. Record correlations and uncertainty per measurement basis, and do not claim entanglement from Z-basis frequencies alone. Do not release on local substitutes or mock responses only.
- Reconfirm terms of use with [IBM plans](https://quantum.cloud.ibm.com/docs/en/ibm-quantum-platform/plans-overview) and the [Sampler specification](https://quantum.cloud.ibm.com/docs/en/ibm-quantum-compute/sampler-input-output) at design and execution time. Do not depend on time-limited quota or a fixed device.

### R3 A complete VQE

- Keep the time-evolution example of [A03](../../examples/applied/A03_h2_vqe/README.md) as a regression control. Fix the sources and regeneration steps of molecular structure, basis, electron count, units, nuclear repulsion term and integrals, and verify at multiple bond distances. Do not substitute coefficients or fixed angles fitted to a single known solution.
- Connect parameterized trial state, per-term measurement and aggregation of the Hamiltonian, classical optimization and convergence judgement. Limit gradient methods to applicable generators and match parameter shift against independent numerical differentiation. Reject unsupported differentiation explicitly.
- Match against exact diagonalization of the same model and particle-number subspace and a reference curve from an independent source. Separate model error from optimization and sampling error. Also report multiple initial values, final re-measurement with unused seeds, and non-convergence. Claiming real-device support starts from R4.
- The multi-layer QAOA and exhaustive-search comparison of [A05](../../examples/applied/A05_qaoa_portfolio/README.md) is a reuse target of the iteration feature. It is an independent follow-on experiment and does not delay the VQE release.

### R4 Iteration and reliability on a real device

Iterate the small VQE of the same model to completion on a real device. Distinguish it from single-shot final-point measurement. Record gate count, depth, connectivity and usage, and check preservation of meaning independently. State the noise model and calibration time, premises of mitigation, additional shots and variance, and present raw data alongside. Results that do not improve are also released. If it does not fit in the free quota, hold the real-device version and return budget changes to the human.

## Later independent releases

- R5a Multiple devices. Prioritizing the existing Braket route, match the same experiment, result normalization, capability differences and rejection conditions on real devices. List only proven targets.
- R5b Large-scale execution. Compare candidates such as GPU or tensor networks by memory, precision and speed. Record small-scale exact solutions, per-scale benchmarks, truncation error and execution target. CPU substitutes are not counted as GPU results.
- R6 Error correction. State the code, physical error model, logical error target, required physical qubit count and time. Match with small independent computations and separate estimation from execution.

## Quality conditions common to all releases

1. Before Red, fix per experiment the target input, unsupported range, reference solution, units, tolerance, confidence level, number of trials, stop conditions and resource limits. Treat excessive error as inconclusive and do not loosen thresholds after seeing results.
2. A third party can complete it in another environment from the distribution, inputs and steps. Store input hashes, versions, execution target, random conditions, shots, measurement results, analysis steps and history including failures. Real devices do not require the same random sequence; evaluate statistical consistency.
3. Verify normal, abnormal, boundary and interruption recovery on the real route. Release judgement by fake adapters, stubs, fixed responses or unauthorized fallback is forbidden. Do not list unfinished features in the support list of public API or examples.
4. Confirm focused, adjacent, all-blocking, specification, distribution and CI on the actual SHA of the release candidate. Attach use cases, limits, compatibility, rollback and reproduction data. Missing required evidence holds the release. Do not hide an experiment that is scientifically disappointing.

## Next work and authority

- R1 is the [dedicated Issue LISS-0607](../issues/LISS-0607-r1-reproducible-local-iteration.md) and [acceptance specification](../specs/staqex-r1-reproducible-local-iteration.md). One experiment verifies the connection of real measurement, identity of observations, budget and resume. The reuse table for R3 is in the same specification.
- R2 is [IBM route selection LISS-0515](../issues/LISS-0515-ibm-quantum-route-selection.md) and the [supplementary specification](../specs/staqex-ibm-open-plan-pilot.md). The first version uses job mode and proceeds with offline acceptance and a real-device test with confirmed device and quota.
- R1: [Phase 1 Red R1–R4 corrected tests accepted](../collaboration/reviews/2026-12-23-liss-0607-phase1-r1-r4-review.md), Phase 2 implemented, history-check Phase 0 supplementary specification accepted, correction Phase 1 Red H1–H4 accepted, correction Phase 2 implemented, all-blocking not passed, additional correction scope of 4 files approved, J01–J08 Phase 0 supplementary specification accepted, additional correction Phase 1 Red running. R2 handles the remaining selection and confirmation items along the IBM real-device plan, and execution of the adapter's Phase 1 Red is approved separately.

### AIP-WP-0177-001

2026-12-23, Codex host, first proposal. XL is the size of the whole program. The execution unit is Feature Path, boundary changes are Architecture Path. The subject this time is planning documents only. Decisions on new SDK, device designation, optimization method, numeric thresholds and release dates are not included. [Work record](../collaboration/traces/2026-12-23-wp-0177-experiment-releases.md).

2026-12-23. The human approved Phase 2 implementation and verification. [R1 implementation and history-check boundary](../collaboration/reviews/2026-12-23-liss-0607-phase2-history-boundary.md). Acceptance 23, adjacent 27 and specification 161 passed. Whole Green withheld because history checks are unresolved.

2026-12-23. [History-check correction Phase 1 Red execution record](../collaboration/reviews/2026-12-23-liss-0607-history-phase1-red.md). 43 of 54 passed, 10 early stops from the unimplemented helper, 1 fixed comparison failure of the shared Context.

2026-12-23. Performed the [history-check correction Phase 1 Red test review](../collaboration/reviews/2026-12-23-liss-0607-history-phase1-review.md). Acceptance withheld, awaiting approval of the H1–H4 correction of 2 test files.

2026-12-23. Performed the [history-check correction Red H1–H4 re-review](../collaboration/reviews/2026-12-23-liss-0607-history-phase1-h1-h4-review.md). Of 70 cases, 44 passed and 26 failed. The same day the human accepted the corrected Red.

2026-12-24. The human approved history helper implementation and all-blocking verification. Recorded the [history-check correction Phase 2 implementation, verification results and additional scope](../collaboration/reviews/2026-12-24-liss-0607-history-phase2-blockers.md). SHA-256 of the accepted tests matches. The whole Green verdict is made after the additional test correction.

2026-12-24. The human approved the additional correction scope of 4 test files and the start of the Phase 0 design. Wrote the [J01–J08 supplementary specification](../collaboration/reviews/2026-12-24-liss-0607-history-four-test-phase0.md). Size M, awaiting Phase 0 acceptance.

The human approved [Phase 0 acceptance of J01–J08](../collaboration/reviews/2026-12-24-liss-0607-history-four-test-phase0.md#phase-0-acceptance-and-phase-1-execution-request). Rematched the pre-correction SHA-256 of the 4 subject files. Next is approval to execute the additional correction Phase 1 Red.
