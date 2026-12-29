# Acceptance: reading an undefined coordinate is an error (LISS-0616, item 2)

Proposed 2026-12-30, not yet approved. Requested by the Adjudicator: make an
undefined name a runtime error.

## Scope

Evaluator behavior when an operation reads a source coordinate that no row of a
non-vacuum joint holds. Out of scope: a new static diagnostic, the other items of
LISS-0616, and reading a name moved into a call (LISS-0614).

```gherkin
Feature: an operation never turns an undefined name into an empty result

  Scenario Outline: the source name was never defined
    When a program applies <operation> to an undefined name
    Then execution fails saying "unbound coordinate" and the name

    Examples:
      | operation               |
      | Math.sin, sin, sqrt     |
      | map and the map method  |
      | project                 |
      | path_phase              |

  Scenario: the source was discarded
    Given a coordinate removed by trace_out
    When an operation reads it
    Then execution fails saying "unbound coordinate" and the name

  Scenario: a joint method is given a missing source
    Given a non-vacuum joint
    When map_coord, project_coord, rename_coord or phase_copy names a missing source
    Then it raises ValueError saying "unbound coordinate" and the name

  Scenario: a vacuum joint stays vacuum
    Given an empty joint
    When one of those methods is called
    Then the result is empty without an error
```
