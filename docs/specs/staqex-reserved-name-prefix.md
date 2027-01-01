# Reserved name prefix

Status: proposed 2027-01-01 for
[LISS-0630](../issues/LISS-0630-source-name-overwrites-register-element.md),
with [ADR 0237](../architecture/adr/0237-reserved-name-prefix.md). Approved the
same day; implemented 2027-01-01. N01 was corrected with the Phase 2 approval:
`run` and `emit-qasm` print no line for any diagnostic.

## Acceptance

```gherkin
Scenario: N01 the reported program is rejected
  Given a program that declares State __register_reg_0 beside a register reg
  When check, run or emit-qasm is used
  Then the command fails with RESERVED_NAME_PREFIX and the name
  And check also reports the line of the name
  And nothing is simulated and no QASM is produced

Scenario: N02 every kind of declaration is covered
  Given a __ name as a State, a register, a ForEach variable, an Operator,
    a function name or a parameter
  When the program is compiled
  Then it has the hard diagnostic RESERVED_NAME_PREFIX

Scenario: N03 a reference alone is rejected
  Given a program that only reads an undeclared __ name
  When it is compiled
  Then it has the hard diagnostic RESERVED_NAME_PREFIX

Scenario: N04 an imported module is covered
  Given an entry file that imports a module which uses a __ name
  When the entry file is compiled
  Then compilation fails with RESERVED_NAME_PREFIX

Scenario: N05 other underscores stay allowed
  Given the names _u, a__b and u__
  When the program is compiled
  Then no RESERVED_NAME_PREFIX is reported

Scenario: N06 text that is not a name is unaffected
  Given __ inside a comment or a string
  When the program is compiled
  Then no RESERVED_NAME_PREFIX is reported
```

## Contract

After compilation succeeds, every name starting with `__` in the run or in the
emitted program was created by the compiler or the simulator.

## Measured with a prototype

At `c1f8eeee` in a scratch clone, Python 3.12.6: none of the 160 `.sqx` files
is rejected, `pytest tests/` 3336 passed, spec verification 161/161, and the
reported program is rejected by `check`, `run` and `emit-qasm`.

## Not covered

Names that reach the compiler without passing the lexer (an AST built by code).
Other collisions between internal names. The identifier table of
[the language specification](staqex-language-specification.md) section 2.1 is
updated with the implementation.
