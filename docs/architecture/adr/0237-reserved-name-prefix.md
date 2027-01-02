# ADR 0237: Names that start with `__` are reserved

## Status

Accepted by the Adjudicator on 2027-01-01 with the
[acceptance specification](../../specs/staqex-reserved-name-prefix.md)
(LISS-0630). Phase 1 Red approved the same day.

## Context

The compiler and the simulator create names that start with `__`, among them the
wires of register elements. They live in the same namespace as source names, and
the lexer accepts them from source. A source name can therefore take over a
register element, and the simulator and the emitted QASM then disagree
([LISS-0630](../../issues/LISS-0630-source-name-overwrites-register-element.md)).

## Decision

1. An identifier in source that starts with `__` is a hard diagnostic,
   `RESERVED_NAME_PREFIX`, wherever it appears: declared or only referenced, in
   an entry file or an imported module.
2. The check is made by the lexer, so no kind of declaration needs a rule of its
   own.
3. A single leading underscore and `__` inside a name stay allowed.

## Alternatives

- Reject only `__register_` and `__foreach_`. Leaves the other internal names,
  and each new one needs a new rule.
- Give internal names a spelling the lexer cannot produce. Stronger, but changes
  the wire names pinned by F01 and ADR 0236.

## Consequences

- A program that used such a name stops compiling. No `.sqx` file in the
  repository does.
- Internal names can rely on the prefix
  ([LISS-0626](../../issues/LISS-0626-steps-omit-foreach-register-elements.md)).
