# Review Summary: LISS-0611

Isolation: `same_context`, weaker than `separate_context`. Not an Adjudicator approval.

Re-read: the Issue, `docs/specs/staqex-fn-call-move-and-phase-acceptance.md`, the diff from `9fe8ccc6`, `frame_moves.py`, `trace_reduction.py`.

| Finding | Disposition |
| --- | --- |
| Uncoalesced duplicate rows would be summed coherently by the exact reduction | applied: fall back to the mass-based reduction |
| `inspect` and `Snapshot` of a moved name gave vacuum silently | applied: check in `_expr_marginal` |
| `evolve` seeds and `tracing_out` of a moved name are unchecked | out of scope: recorded in the Issue as not covered |
| Operation-level copies (`hadamard`, `phase`) still break interference | out of scope by Adjudicator decision; recorded |
| `examples/` differ from main in one last-digit mass in B16 `inspect` | accepted: floating-point rounding |
| Explicit trace-out now returns a global-phase-normalized result when factorizable | matches the approved spec |

Failure scenarios considered: nested calls, argument expressions, swapped and repeated arguments, result name equal to a live caller name, tuple return, classical parameter.

Changed assertions or exclusions: none; the tests are as reviewed in Phase 1.

Next approval requested: completion.
