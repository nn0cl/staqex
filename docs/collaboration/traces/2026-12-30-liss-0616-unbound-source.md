# LISS-0616 item 2: undefined source

- Date: 2026-12-30
- Request: the Adjudicator asked to make an undefined name a runtime error.
- Current phase: Phase 1 Red. No production code.
- Spec: [acceptance](../../specs/staqex-unbound-source-acceptance.md) (not yet approved)
- Issue: LISS-0616 (record on PR #650).
- Result on 15850930, Python 3.12.6: 12 failed, 6 passed (guards).
- Not covered: a static diagnostic; `interfer(zzz, ...)` already fails with another message.

## Next Safe Action

- Review the spec and tests, then ask for Phase 2.
