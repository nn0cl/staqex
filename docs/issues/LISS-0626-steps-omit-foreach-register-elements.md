# LISS-0626: `inspect --steps` omits the elements of a `foreach` register

- Status: proposed; fact checked. Found 2026-12-31 while implementing the
  amplitude display of [LISS-0104](LISS-0104-compiler-simulator-hardware-debugging.md).

## Observed

Branch `codex/liss-0104-amplitude-display` (from `548bd5b6`), Python 3.12.6,
`inspect <file> --steps`.

- `static_foreach.py` stores each register element as `__foreach_<name>_<n>`.
  The elements are in superposition in the rows.
- The step marginals skip names that start with `__`, so the elements are never
  shown. This is on `main`.
- With `--amplitudes`, the approved rule (rows that differ only in an unlisted
  value) withholds the table from the `foreach` on. Five of the 100 example
  files do: `main_quantum_attention_toy.sqx`, `main_mission_observatory.sqx`,
  `main_static_qpu_lane.sqx`, `main_qft_registers.sqx`,
  `main_burst_spectrum.sqx`.

The table is absent and the reason text does not say that a register is the
cause. Register elements can themselves be wrong:
[LISS-0627](LISS-0627-foreach-blocks-share-register-wires.md).

## Cause

The `__` prefix is used both for internal values and for register elements that
the source declares (confirmed below).

## Fact check

2026-12-31, separate context (subagent) at a59f1403 and `origin/main` 548bd5b6.

- Confirmed: the observations and the cause.
- Plain `inspect` lists the elements, so `--steps` differs from it. `--steps`
  also hides `__expr_stmt` and a user's own `State __u`.
- With `__foreach_*` listed (in memory only), all five files print tables.
- No specification read requires or forbids showing elements by name. F01 of
  `evaluator-static-foreach-elaboration.md` pins the wire names.
- Proposed: fix LISS-0627 first, then show elements with source labels such as
  `reg[0]`, in plain and step output, and decide the same way about other `__`
  names.

## Adjudicator decision points

Whether, when, and in which issue to show register elements.

## Design, 2027-01-01

- Proposed: [listing specification](../specs/staqex-register-element-listing.md),
  scenarios L01-L07. Not approved.
- Planning size: S. One presentation rule used by `cli_local.py` and
  `stage_observation.py`, with the label derived next to `register_wires.py`.
- Phases after approval: Red (`tests/test_liss_0626_register_listing_red.py`,
  each test run before Green is requested), Green, Refactor.
- Found during design:
  [LISS-0630](LISS-0630-source-name-overwrites-register-element.md),
  [LISS-0631](LISS-0631-register-in-user-function-stops.md).
