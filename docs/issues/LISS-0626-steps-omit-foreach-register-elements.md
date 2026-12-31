# LISS-0626: `inspect --steps` omits the elements of a `foreach` register

- Status: proposed; fact check pending. Found 2026-12-31 while implementing the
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

Nothing wrong is shown; the table is absent and the reason text does not say
that a register is the cause.

## Cause

Unverified: the `__` prefix is used both for internal values and for register
elements that the source declares.

## Adjudicator decision points

Whether, when, and in which issue to show register elements.
