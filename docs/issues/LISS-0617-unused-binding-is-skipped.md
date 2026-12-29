# LISS-0617: An unused binding that entangles is skipped on the terminal-Measure path

- Status: fact checked; awaiting the Adjudicator's decision
- Phase: none (no fix approved)
- Type: bug (suspected)
- Priority: to be decided
- Initial planning size: S
- Current planning size: S
- Owner or agent: Claude
- GitHub issue: none
- Parent issue: none
- Depends on: none
- Blocks: none
- Related branch: codex/liss-0614-discard-environment (records only)

## Observations

Observed 2026-12-30 on `origin/main` 7e0c3017 and on the LISS-0614 branch
16e92aea (Python 3.12.6, seed 0). The cause is unverified.

```staqex
package t
pub fn main() -> Unit {
    State c = |+>
    State t = |0>
    State b = cnot(c, t)
    State x = apply(H, c)
    Measure x
}
```

`Measure x` gives 0 with probability 1 on both trees. The static checker reports
`LINEAR_IMPLICIT_DISCARD` for `b`; the evaluator runs the program anyway.
The unused `cnot` does not appear to execute.

## Acceptance notes

Not defined.

## Adjudicator decision points

Whether, when, and in which issue to fix this.

## Fact check

2026-12-30, separate context (subagent) on the branch at 240468a2 and on
`origin/main` 7e0c3017. It received the records, specifications and code. It ran
no test suite and prototyped no fix. "Accepted" means the static checker reports
no hard diagnostic. Paths are relative to `compiler/staqex/`.

**Confirmed, and reachable from an accepted program** (also rerun by the
finder). Same on both trees. `cli run` also executes programs that `check` rejects
for implicit discard (`host.py:169`, `dynamic_fake_wire.py:37-43`).

Accepted form: `State (u, v) = cnot(c, t)` with `u`, `v` unused; `Measure x`
prints 0. Run statement by statement that program fails ("apply expects qubit
bits"), so the skip hides an invalid program. No accepted program that is valid
there and gives a different number was found.

Cause: `runtime/evaluation/observation_deferred.py:194` skips any bind outside
the `Measure` cone; `observation_eligibility.py:30-42` excludes only inspect and
projection; `hir_analysis/binding.py:127-151` introduces no linear roots for
multi-name call binds. ADR 0140 permits skipping pure unused binds, not ones
that move or entangle a wire.

Proposed (not approved): A, recommended, S-M: do not defer a `main` whose bind
takes or moves a wire. B, M: never skip State binds. C, M: track multi-name
binds in the checker (complements A).
