# Statements in `main` are never skipped

Status: approved 2027-01-01 for Phase 1 Red
([LISS-0629](../issues/LISS-0629-pipe-in-main-drops-statements.md)).

## Contract

The simulator has two ways to execute `main`: statement by statement, and a
deferred path that evaluates only the bindings the terminal `Measure` needs.

- Precondition of the deferred path: the statement list passes the existing
  deferral rule (only `State` bindings and one terminal `Measure`; no
  `Inspect` and no projection in a binding). The `callable` and
  `pure_transformation` families apply this rule, as `control_mixture` and
  `binder` already do. Local evolution keeps its own rule, which in addition
  now requires the terminal `Measure`.
- Result: the measured value is the one statement-by-statement execution gives.
  A binding nothing needs is not evaluated, so its error is not reported.
- Guarantee: a program that does not pass is executed statement by statement.
  No statement is skipped because of which functions are declared or whether
  `|>` appears.

## Acceptance

```gherkin
Scenario: R01 a declared function does not drop an apply statement
  Given an unused fn or class declaration
  And State x = |0>, apply(X, x), Measure x
  When the program is run
  Then the result is 1

Scenario: R02 a pipe does not drop an apply statement
  Given a binding that uses |> and an apply(X, x) statement
  When the program is run
  Then the result is 1

Scenario: R03 ForEach is executed or rejected
  Given an unused fn declaration
  And a ForEach body that does not act on its element
  When the program is run
  Then it fails with the error the same program gives without the function

Scenario: R04 a failing projection is not skipped
  Given a fn that main calls
  And a project whose result nothing reads and that fails without the function
  When the program is run
  Then it fails with the same error

Scenario: R05 Inspect output is not dropped
  Given a fn that main calls
  And an Inspect binding that nothing else reads
  When the program is run
  Then the Inspect output is written
  And a Snapshot statement in such a main writes its output

Scenario: R06 inspect ends without a traceback
  Given a main ending in Measure that declares a fn, uses |>, or only evolves
  When the program is inspected
  Then the joint state is printed without a traceback

Scenario: R07 a unit without main
  Given a source with declarations and no main
  When it is run or inspected
  Then it behaves the same with or without |>, without a traceback

Scenario: R08 deferral is kept where the rule holds
  Given a main with only State bindings using |> and a terminal Measure
  When the program is run
  Then the deferred path executes it
```

## Out of scope

- Reporting errors of bindings that nothing needs (a separate decision).
- Statement calls inside a `fn` body, which statement-by-statement execution
  rejects today.
- QASM emission of statement-form `apply`
  ([LISS-0628](../issues/LISS-0628-qasm-projection-defects-in-registers.md)).
- Catching `KernelError` in `inspect`
  ([LISS-0621](../issues/LISS-0621-example-tracebacks.md)).
