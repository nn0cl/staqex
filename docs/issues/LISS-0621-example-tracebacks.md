# LISS-0621: `run` and `inspect` end in a Python traceback on some official examples

- Status: fact check pending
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
16e92aea (Python 3.12.6, seed 0). Causes are unverified.

Commands: `python -m compiler.staqex.cli <run|inspect> <file> --seed 0`, on
`origin/main`. Tracebacks ending without a diagnostic:

| File | Command | Error |
|---|---|---|
| A04 `main_hp_protein_folding.sqx` | inspect | `AssertionError` |
| A09 `main_qkd_corridor.sqx` | inspect | `AssertionError` |
| B17 `pipeline_pipe.sqx` | inspect | `AssertionError` |
| S01 `main_route_interference.sqx` | inspect | `AssertionError` |
| S01 `protocol/compose.sqx` | run, inspect | `AttributeError: 'NoneType' object has no attribute 'body'` |

`inspect` also prints a traceback where `run` prints a diagnostic (B19 missing
Host input, `rotation.sqx` missing angle, `main_fuel_search.sqx` max steps).
Some files may be modules that are not meant to run alone.

## Acceptance notes

Not defined.

## Adjudicator decision points

Whether, when, and in which issue to fix this.

## Fact check

Pending.
