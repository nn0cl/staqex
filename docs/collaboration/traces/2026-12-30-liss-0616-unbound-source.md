# LISS-0616 item 2: undefined source

- Date: 2026-12-30
- Request: the Adjudicator asked to make an undefined name a runtime error.
- Current phase: Phase 2 Green, approved by the Adjudicator. Tests unchanged.
- Spec: [acceptance](../../specs/staqex-unbound-source-acceptance.md) (not yet approved)
- Issue: LISS-0616 (record on PR #650).
- Result on 15850930, Python 3.12.6: 12 failed, 6 passed (guards).
- Not covered: a static diagnostic; `interfer(zzz, ...)` already fails with another message.

## Next Safe Action

- Ask for Phase 3.
