# Acceptance: `fn` calls move States and keep phase (LISS-0611)

Approved by the Adjudicator on 2026-12-28, including the trace-out item and the runtime error for a moved argument. Basis: ADR 0168 (a State-returning call moves its input root).

```gherkin
Feature: calling a fn on a State does not change its physics

  Scenario: Z applied through a fn is visible after H
    Given a State in |+> and a measure-free fn that applies Z
    When the call result is bound to the same or a new name, H is applied and it is measured
    Then the value is 1
    And this holds whether the fn returns apply(Z, x) directly or through a local
    And whether or not the parameter name equals the argument name

  Scenario: an identity fn keeps the phase of |->
    Given a State in |->
    When it passes through a fn that returns its parameter, then H and Measure
    Then the value is 1

  Scenario: arguments follow their parameters
    Given two caller States whose names are the fn's parameter names in swapped order
    When the fn returns its second parameter
    Then the result is the value of the second argument

  Scenario: callee names are isolated
    Given a caller State whose name equals a parameter or a callee-local name
    When the fn is called with a different argument
    Then the caller State is unchanged

  Scenario: an unused callee local does not erase phase
    Given a fn with an unused local |0> that applies Z to its parameter
    When it is called on |+>, then H and Measure
    Then the value is 1

  Scenario: tracing out an independent coordinate keeps the rest
    Given a joint that factorizes into the traced coordinate and the rest
    When the coordinate is traced out
    Then the amplitudes of the rest are unchanged up to a global phase

  Scenario: tracing out an entangled coordinate is unchanged
    Given a joint that does not factorize
    When the coordinate is traced out
    Then the masses and amplitudes are those of the current diagonal reduction

  Scenario: a moved argument cannot be read
    Given a State that was passed to a State-returning fn
    When it is read again
    Then execution fails with an error naming the coordinate
```

Calls with a classical result borrow their arguments, as before.
