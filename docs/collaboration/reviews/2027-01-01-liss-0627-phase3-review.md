# LISS-0627 Phase 3 review

2027-01-01. The Adjudicator approved Phase 3. Isolation is `same_context`
(weaker than a separate context), from `runtime-routing.toml`. ADR 0236 and the
specification were accepted by the Adjudicator before Red; this review covers
the implementation. Review Summary only, not an approval record.

## Review packet

- Scope: 5fc254a9 to the Phase 3 commit, under `compiler/staqex/`.
- Canonical documents re-read: ADR 0236, the specification, the F01-F08 table,
  `verification-policy.md`, `source-code-quality.md`.
- Changed files: `register_wires.py`, `scientific_semantic/register_layout.py`,
  `scientific_semantic/operation_projection.py`,
  `runtime/evaluation/static_foreach.py`, `runtime/evaluation/liveness.py`,
  `backend/qasm/lowering/register_expansion.py`.
- Phase 3 change: the wire name of a `ForEach` element was chosen in two places;
  both now call `register_wires.foreach_wire_name`. No behavior change intended.
  No test, fixture or exclusion changed.

## Findings and dispositions

| # | Finding | Disposition |
|---|---|---|
| 1 | The same wire-name branch was written twice | applied (above) |
| 2 | R06 rejects only the spelling `State ... = apply(F, ...)` | not fixed: it changes behavior and needs a Red test. Recorded in LISS-0627 and fact checked by a separate context, which found more spellings; for the Adjudicator |
| 3 | A projection may now total more than 1024 qubits, since States follow the registers; only single registers are checked | out of scope: two registers could already exceed the total before this change. Not tested |
| 4 | A statement-form `apply` emits no gate, with or without `ForEach` | out of scope: predates this work and concerns no register rule; recorded as item 8 of LISS-0628 |
| 5 | Element wires are never dropped by caller cleanup | as designed (R01b); `inspect` and `run --seed 1` of the examples are unchanged |

## Spec to change

| Clause | Change |
|---|---|
| R01, R02, R03 | `foreach_wire_name`; bind only an absent wire |
| R01b | `trace_out_dead_caller_coords` keeps element wires |
| R04, R05 | `register_layout`, shifted evolution operations, offsets for `ForEach`, `qft`, `cqft` |
| R06 | `fourier_applied_to_states` (one spelling only, finding 2) |
| R07 | no layout without `ForEach` |

## Consumers

Static name search; dynamic loading is not covered.

| Symbol | Consumers |
|---|---|
| `execute_static_foreach` | installed as `Evaluator._run_foreach` by `compatibility.py`; LISS-0583 tests |
| `trace_out_dead_caller_coords` | `execution.py`, `observation_deferred.py`, the evaluator wrapper, LISS-0581 test |
| `_expand_registers` | `ast_circuit.py`, `dispatch.py` (import) |
| `_build_qpu_projection` | `assembly.py`, `qpu_projection.py` |

Cold imports of the six changed modules, `evaluator`, `pipeline` and `cli`
succeed. No public import removed.

## Structure

`liveness.py` 322 to 328 lines: retained, over the 300 goal before this change;
the addition belongs to caller cleanup. `operation_projection.py` 295: the
layout rules went to `register_layout.py` (76). Other changed files are under
80 lines. `review-change.py` reports module ownership as unknown for all.

## Verification

- At 894028ed, Python 3.12.6, macOS: 3279 passed, spec 161/161, sanity and PR
  checks passed.
- Phase 3 change, uncommitted: `tests/test_liss_0627_register_layout_red.py`
  and `tests/test_liss_058*.py`, 347 passed.
- All-blocking results for the Phase 3 commit are reported outside this file,
  so that recording them does not create an unverified commit.

## Blockers

Finding 2: R06 is not met for the other spellings.

## Second packet: R06b-R06d

2027-01-01, approved by the Adjudicator, `same_context`. Scope: 447d25dc to this
commit under `compiler/staqex/`.

- Refactor: the rejection rule moved from `register_layout.py` to
  `fourier_eligibility.py` (layout 44 lines, rule 61). No behavior change
  intended; no test changed. This closes finding 2 above for called
  constructors.
- Consumers: `fourier_used_beyond_declaration` and `has_foreach` are used by
  `operation_projection.py`, `register_layout.py` and `fourier_eligibility.py`
  only (static search).
- Finding A: a constructor named without a call passes the rule (ADR 0236
  decision 3 is not fully met). Not fixed: it needs a Red test. Recorded in
  LISS-0627, fact checked. For the Adjudicator.
- Finding B: a `|>` in `main` makes the simulator drop statement operations.
  Outside this change; recorded as LISS-0629.
- Finding C: functions of imported modules were not probed.
- Uncommitted refactor: 385 passed (LISS-0627, LISS-058*, `test_*qft*`);
  `inspect`, `emit-qasm` and `run --seed 1` of the 100 examples are unchanged.
  All-blocking results for the commit are reported outside this file.

## Third packet: constructors named without a call

2027-01-01, approved by the Adjudicator, `same_context`. Scope: dd84bc77 to
cf71bbf3, `fourier_eligibility.py` only.

- Re-read the diff against R06c and decision 3. No refactor: the fix replaced
  the call check and the name collection with one loop. 63 lines.
- Finding D: method and attribute spellings (`register.qft()`, `lib.qft`) still
  pass. Not fixed: it needs a Red test. Recorded in LISS-0627, fact checked. For
  the Adjudicator.
- Finding E: a user name equal to a constructor name (a `ForEach` element or a
  parameter called `qft`) makes emission refuse, although the program runs.
  Accepted over-rejection under decision 3.
- Finding F: two tracebacks outside this change, added to LISS-0621.
- No code change in this phase; the results of cf71bbf3 are 3308 passed, spec
  161/161, sanity and PR checks. All-blocking results for this commit are
  reported outside this file.

