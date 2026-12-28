# Acceptance: `phase` and `Evolve` results take over their wire (LISS-0613)

Plan approved by the Adjudicator on 2026-12-28. Basis: ADR 0168, ADR 0232.

```gherkin
Feature: binding phase or Evolve to a new name does not change its physics

  Scenario: physical phase under a new name
    Given a State in |+> and a phase of pi on |1>
    When the result is bound to a new name, H is applied and it is measured
    Then the value is 1

  Scenario: Evolve under a new name
    Given a State in |+> evolved once by Z under a new name
    When H is applied and it is measured while tracing out the seed
    Then the value is 1

  Scenario: repeated Evolve under a new name
    Given a State in |+> evolved twice by Z under a new name
    When H is applied and it is measured while tracing out the seed
    Then the value is 0

  Scenario: which Evolve seeds move
    Given an Evolve block whose result is a gate or State-returning fn call on a seed
    Then the result takes the seed's wire
    And a body whose result is arithmetic, or a call that does not touch the seed,
      leaves the seed readable

  Scenario: path_phase still makes a second path
    Given path_phase of pi on a State in |+>
    When the source and the result are combined by interfer
    Then the terms cancel as before

  Scenario: a renamed source cannot be read
    Given a source renamed by phase or Evolve
    When a gate is applied to it
    Then execution fails saying that it was moved
```
