# LISS-0616 item 2: undefined source

- Date: 2026-12-30
- Request: the Adjudicator asked to make an undefined name a runtime error.
- Current phase: Phase 3, approved by the Adjudicator.
- Spec: [acceptance](../../specs/staqex-unbound-source-acceptance.md) (not yet approved)
- Issue: LISS-0616 (record on PR #650).
- Result on 15850930, Python 3.12.6: 12 failed, 6 passed (guards).
- Not covered: a static diagnostic; `interfer(zzz, ...)` already fails with another message.

## Phase 3 review

Review isolation: `same_context` (weaker than `separate_context`). Re-read: the
diff 56669e21..1db9e443, the spec, the new tests, `errors.py`. No code change:
nothing in the diff needed restructuring.

| Finding | Disposition |
|---|---|
| `project zzz onto P` and `interfer(zzz, ...)` fail with other messages; the spec's `project` row is met only for the label form | Open: the Adjudicator decides whether to widen the fix or narrow the spec. Neither gives an empty result. |
| `rename_coord("nope", "nope")` returns the joint unchanged | Open: not reached from a program as far as checked. |
| `KernelError` now lives in `runtime/errors.py`; `evaluation/errors.py` imports it, so existing imports get the same class | Accepted. |

`scripts/review-change.py`: module ownership is not configured, so that
assessment is unknown. `joint.py` is 479 lines (467 before), already over the
~300-line guideline; splitting it is left to a refactor Issue.

## Next Safe Action

- Decide on the open findings; push and PR on request.
