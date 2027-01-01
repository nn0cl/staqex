# LISS-0621: `run` and `inspect` end in a Python traceback on some official examples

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

2026-12-30, separate context (subagent) on the branch at 240468a2 and on
`origin/main` 7e0c3017. It received the records, specifications and code. It ran
no test suite and prototyped no fix. "Accepted" means the static checker reports
no hard diagnostic. Paths are relative to `compiler/staqex/`.

**Confirmed on both trees**, on all 100 `.sqx` files; every traceback
file passes `check`. Causes: the four `AssertionError` cases come from
`cli_local.py:123` removing `Measure` while the plan still takes the deferred
path (`observation_deferred.py:135`; reproducible with `a |> f` in three
statements); `compose.sqx` has no `main` (`observation_deferred.py:39`);
`cmd_inspect` does not catch `KernelError`, unlike `inspect --steps`. LISS-0608
noted these without fixing them.

Proposed (not approved), total S: run a stripped `main` statement by statement;
report a missing `main`; catch `KernelError`; add an example smoke test.

## Added 2027-01-01 (not reproduced by the parent context)

Seen at cf71bbf3 by the separate context that checked a
[LISS-0627](LISS-0627-foreach-blocks-share-register-wires.md) gap: `inspect`
ends in the same `AssertionError` on a program with an uncalled plain `fn`,
while `run` succeeds; and a program with an H1 `theory` block and no
`experiment` block raises `AssertionError` in `h1_authoring.py` inside
`compile_source` instead of reporting a diagnostic.

## Partly fixed (2027-01-01)

[LISS-0629](LISS-0629-pipe-in-main-drops-statements.md), once merged, removes
the four `AssertionError` cases and the `compose.sqx` `AttributeError`. The
`inspect` tracebacks from uncaught `KernelError` and the H1 `theory` assertion
remain. The status of this issue is unchanged.

