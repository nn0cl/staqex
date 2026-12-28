# Review Summary: LISS-0613

Isolation: `same_context`, weaker than `separate_context`. Not an Adjudicator approval.

Re-read: the Issue, the spec, `wire_moves.py`, the `evolution_ops.py` and `calls.py` changes.

| Finding | Disposition |
| --- | --- |
| Moving every `Evolve` seed breaks arithmetic bodies that keep the seed | narrowed to gate bodies, approved by the Adjudicator |
| A `fn` call body failed at `times 2` (introduced by LISS-0611) | applied, test first |
| A gate that does not touch a seed still moved it | applied, test first |
| A `let` before the final gate left the `times 2` failure | applied: the `let` restriction was dropped; differs from the approved wording |
| A gate or call bound by `let` inside the body is not covered | open, recorded in the Issue |
| A gate on a non-seed `State` fails at the second step (since LISS-0612) | open, recorded in the Issue; the added test now uses `times 1` |
| A2 `inspect` no longer lists `route` after `phase` takes it | accepted, intended |

Tests added after the Phase 1 review: four cases in two functions. No reviewed assertion was changed.

Next: push and PR need the Adjudicator's instruction. LISS-0611, 0612 and 0613 should merge together.
