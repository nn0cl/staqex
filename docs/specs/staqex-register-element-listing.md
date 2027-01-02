# Listing register elements

Status: proposed 2027-01-01 for
[LISS-0626](../issues/LISS-0626-steps-omit-foreach-register-elements.md). Not
approved; no test or code is written.

## Scope

How `inspect` names the elements of a `ForEach` register in its three outputs:
the final marginals, `--steps` and `--amplitudes`.

Only the displayed names change. Wire names
([ADR 0236](../architecture/adr/0236-register-element-layout.md), F01), what the
simulator computes, QASM and `run` are unchanged. Elements stay unnameable in
source; `reg[0]` is a label, not syntax.

## Rules

1. An element of the named register `reg` with index `i` is listed as `reg[i]`.
2. Elements of one register are listed together, by index as a number
   (`reg[2]` before `reg[10]`). They keep the place in the listing that their
   wire names have today: before the user's lower-case names.
3. Other names starting with `__` are not listed, in any of the three outputs.
   Today the final marginals list them; `--steps` does not.
4. A row of the amplitude table that differs only in such an unlisted value is
   still withheld, as now.

## Acceptance

```gherkin
Scenario: L01 plain inspect labels the elements
  Given a ForEach applying X over QubitRegister<2> reg
  When inspect runs
  Then reg[0] and reg[1] are listed with value 1 and mass 1
  And no listed name starts with __

Scenario: L02 steps list the elements from the ForEach block on
  Given the same program
  When inspect --steps runs
  Then the block of the declaration lists no element
  And the block of the ForEach lists reg[0] and reg[1]

Scenario: L03 the amplitude table has one column per element
  Given a ForEach applying H over QubitRegister<2> reg
  When inspect --steps --amplitudes runs
  Then the table has the columns reg[0] and reg[1] and four rows of amplitude 0.5

Scenario: L04 elements are ordered by index
  Given a ForEach over QubitRegister<11> reg
  When inspect runs
  Then reg[2] is listed before reg[10]

Scenario: L05 registers keep their own elements
  Given ForEach blocks over registers a and a_1
  When inspect runs
  Then a[0] and a_1[0] are listed

Scenario: L06 a call statement adds no internal name
  Given a main that calls a function as a statement
  When inspect runs
  Then no listed name starts with __

Scenario: L07 the simulated state is unchanged
  Given a program with a ForEach
  When it runs with and without inspect
  Then the terminal distribution is the same
```

## Observed on `ce647374`

- Plain `inspect` lists `__register_reg_0`; `--steps` lists no element, and
  `--amplitudes` withholds the table from the block after the `ForEach` on.
- With 11 elements, `__register_reg_10` is listed before `__register_reg_2`.
- A function call statement makes plain `inspect` list `__expr_stmt`
  ([LISS-0624](../issues/LISS-0624-inspect-lists-expression-statement-name.md)
  records the `trace_out` form) and makes the amplitude table withheld.
- Over the 100 `examples/**/*.sqx`, five files list elements. None lists any
  other `__` name. With elements listed (patched in memory only), no file
  withholds for an unlisted value, and 38 print a table (35 today).

## Open

- Rule 3 hides a user's own `State __u` too, and a source name can collide with
  a wire name
  ([LISS-0630](../issues/LISS-0630-source-name-overwrites-register-element.md),
  confirmed). Fix it first, by rejecting source names that start with `__`;
  rule 3 then hides compiler names only.
- Rule 4 still withholds the table after a function call statement.
