# AI Work Trace: LISS-0630 design

- Request: 2027-01-01, "fix 0630 first". Phase 0 only.
- Proposed: ADR 0237 and the reserved-name specification. Nothing approved.
- Included: the LISS-0630 record and its separate-context fact check, the lexer,
  the compile entry points. Omitted: providers, evaluator internals.
- The prototype (a diagnostic in `lexer_identifiers.py`, one entry in
  `HARD_CODES`) was made in a scratch clone and is not part of the branch.
- 2027-01-01: the Adjudicator approved the design and Phase 1 Red.

## Phase 1 Red

`tests/test_liss_0630_reserved_prefix_red.py`, Python 3.12.6, at the commit that
adds it: 11 failed, 19 passed.

- N01 (3): the command succeeds today (exit 0).
- N02 (6), N03, N04: no `RESERVED_NAME_PREFIX` diagnostic exists; the programs
  carry only advisory `QSEM_` codes.
- N05 (18) and N06 (1) pass today: guards that the rule must not reject them.
  N05 also shows that each N02 template compiles without a hard diagnostic.
- N04 precondition: the same two files with `_v` compile without a hard
  diagnostic (run separately).
- In the scratch prototype all 30 pass.
- Correction needed in N01: `run` and `emit-qasm` print no line number for any
  diagnostic, so the test asserts the line only for `check`.
- 2027-01-01: the Adjudicator approved Phase 2 with the N01 correction.

## Phase 2 Green

A lexer diagnostic in `lexer_identifiers.py` and one entry in `HARD_CODES`;
the identifier table of the language specification. Tests unchanged since Red:
30 passed.

- 2027-01-01: the Adjudicator approved Phase 3.

## Phase 3 Refactor

The diagnostic moved to `_report_reserved_name`; tests unchanged, 30 passed.
[Review](../reviews/2027-01-01-liss-0630-phase3-review.md), same context.

Verification: every blocking suite is run on the commit that adds this line
(Python 3.12.6, macOS); the counts are reported with the delivery.
