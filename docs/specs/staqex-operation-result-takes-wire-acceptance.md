# Acceptance: an operation's result takes over its wire (LISS-0612)

Plan approved by the Adjudicator on 2026-12-28. Basis: ADR 0168.
`phase` and `project` were removed from scope with the Adjudicator's approval
on 2026-12-28: existing programs read their source again.

```gherkin
Feature: binding an operation to a new name does not change its physics

  Scenario Outline: later interference is kept
    Given a State
    When <operation> is bound to a new name and followed by gates that interfere
    Then the result equals the deterministic value of the same-name form

    Examples:
      | operation                          |
      | hadamard                           |
      | identity apply                     |
      | grover_diffuse                     |
      | a pipe into hadamard               |
      | cnot, on its target                |
      | capply, ocapply, toffoli, on target |
      | a two-wire apply, on its first wire |

  Scenario: a renamed source cannot be read
    Given a source renamed by hadamard, cnot or walk_shift
    When it is read again
    Then execution fails saying that it was moved

  Scenario: borrowing operations keep their source
    Given a State
    When Math.* or arithmetic is bound to a new name
    Then the source can still be measured
```
