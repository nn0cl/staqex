# Acceptance: discarding a coordinate keeps the state correct (LISS-0614)

Proposed 2026-12-28 under [ADR 0234](../architecture/adr/0234-discard-keeps-environment.md) (Accepted).
Approved 2026-12-29, including the change to the existing test listed below.
The prerequisite and Slice A are implemented (LISS-0614). Slice B is not: it is
implemented with LISS-0615, except that `grover_diffuse` already acts separately
per environment value.

## Scope

Simulator evaluation of finite-support joints. Out of scope: `DensityState`
bindings, QPU targets, compression of the environment, and a display of mixed
amplitudes.

"Bell pair" below means `State (x, y) = cnot(|+>, |0>)` in two named States.
Distributions are exact marginals, not sample counts.

## Slice A: discard

```gherkin
Feature: discarding a coordinate does not change the statistics of the rest

  Scenario Outline: one half of a Bell pair is discarded, then H is applied
    Given a Bell pair (x, y)
    When y is discarded by <route>
    And H is applied to x
    Then x measures 0 and 1 with probability 0.5 each

    Examples:
      | route                                   |
      | explicit trace_out                      |
      | return from a function                  |
      | liveness cleanup after a function call  |
      | reset in the dynamic lane               |
      | measure tracing_out                     |
      | rebinding the name y                    |

  Scenario: the remaining correlation survives
    Given a three-coordinate GHZ state
    When one coordinate is discarded
    Then the other two always agree
    And after H on both, the four outcomes are equally likely

  Scenario: discarding twice
    Given a three-coordinate GHZ state
    When two coordinates are discarded and H is applied to the third
    Then it measures 0 and 1 with probability 0.5 each

  Scenario: an independent coordinate is still removed
    Given a coordinate that is a product factor of the rest
    When it is discarded
    Then it leaves the joint and the other amplitudes keep their relative phases

  Scenario: the environment is not observable
    Given a discard of an entangled coordinate
    When variables, inspect, snapshot or inspect --steps report the state
    Then no environment coordinate appears

  Scenario: convergence still terminates
    Given an evolve-until body that discards an entangled coordinate
    When the retained state stops changing
    Then the loop ends as converged
```

## Prerequisite: project takes over its source

```gherkin
Feature: a projection leaves no second copy

  Scenario: the projected state stays pure
    Given a superposition psi
    When psi is projected, normalized under a new name and psi is discarded
    Then the new State keeps the relative amplitudes of the selected values

  Scenario: the source cannot be read again
    Given a State projected under a new name
    When the source is read
    Then execution fails saying that it was moved

  Scenario: the official constrained selection is unchanged
    Given examples/basics/B19_constrained_selection at seed 0
    Then the terminal selection is the same as before this change
```

## Slice B: operations after a discard

```gherkin
Feature: an operation does not add amplitudes across the environment

  Scenario Outline: reading a coordinate whose partner was discarded
    Given a Bell pair (x, y) with y discarded
    Then <reading> is <value>

    Examples:
      | reading          | value |
      | expect(X, x)     | 0     |
      | expect(Z, x)     | 0     |
      | occupation(x, 0) | 0.5   |

  Scenario Outline: evolving a coordinate whose partner was discarded
    Given an operand entangled with a discarded coordinate
    When <operation> is applied to the operand
    Then the result is the probability-weighted mixture of the results per environment value
    And the environment is kept

    Examples:
      | operation      |
      | grover_diffuse |
      | Fock evolution |
      | grid evolution |

  Scenario Outline: an operation that needs a pure operand
    Given operands entangled with a discarded coordinate
    When <operation> uses them
    Then execution fails with NON_PURE_OPERAND_ERROR naming the operands

    Examples:
      | operation |
      | interfer  |
      | inner     |
      | outer     |

  Scenario: programs that discard nothing are unchanged
    Given a program in which no entangled coordinate is discarded or rebound
    Then its results are the same as before this change
```

## Deferred

The same operations on an operand correlated with a *live* coordinate keep
their current behavior here; see "Not decided here" in ADR 0234.

## Existing test that must change

`test_trace_out_of_entangled_coordinate_is_unchanged`
(`tests/test_liss_0611_call_move_keeps_phase_red.py`) asserts the `sqrt(mass)`
amplitudes. Phase 1 replaces it with a check of the marginal and of the
retained environment. This needs the Adjudicator's approval.

## Documentation

The `trace_out` row of the language specification states the rule of ADR 0234.
