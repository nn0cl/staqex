# Review Summary: LISS-0612

Isolation: `same_context`, weaker than `separate_context`. Not an Adjudicator approval.

Re-read: the Issue, the spec, the diff from the LISS-0611 head, `wire_moves.py`.

| Finding | Disposition |
| --- | --- |
| A bare `apply(X, q)` in a dynamic block moved `q` to a discard name | applied: discard names leave the wire in place |
| Renaming `phase` and `project` breaks programs that read the source | removed from scope, approved by the Adjudicator |
| The discard rule matches any name starting with `__` | accepted risk: a user binding with that prefix would keep the old name |
| Result bound to a control or coin name overwrites it as before | out of scope; unchanged behaviour |
| `Evolve` seeds still copy | recorded in the Issue |

Changed assertions: three LISS-0612 cases for `phase` and `project` were removed with approval. No assertion was weakened otherwise.

Next: push and PR need the Adjudicator's instruction.
