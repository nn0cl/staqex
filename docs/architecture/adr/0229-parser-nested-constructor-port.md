# ADR 0229: Parser nested-constructor port

## Status

Accepted — the Adjudicator accepted the recommended Phase 0 port design on
2026-12-10 with `実施して。推奨案受け入れ`. Implementation is not authorized
by this ADR acceptance.

## Context

LISS-0596 moves two scientific parsing methods to
`compiler/staqex/parsing/scientific.py`. Their accepted immutable AST bodies
call `Parser(...)` to parse nested token streams. Importing the public Parser
class into `parsing/scientific.py` would create a package/facade cycle, while
changing those method bodies would invalidate the accepted 195-method AST
oracle. The existing `ParserContext` protocol does not yet provide this
constructor capability.

## Dependency Adoption Evidence

Not applicable. This decision selects no dependency, provider, datastore, or
build/test tool.

## Decision

1. `compiler/staqex/parsing/context.py` owns two internal functions:
   `register_parser_constructor(factory)` and
   `create_nested_parser(tokens)`.
2. `register_parser_constructor` stores the facade's Parser constructor. A
   repeated registration of the same callable is idempotent; registration of
   a different callable raises `RuntimeError`. There is no reset or alternate
   active constructor.
3. `create_nested_parser(tokens)` delegates to the registered constructor. If
   no constructor has been registered, it raises `RuntimeError` with a clear
   message.
4. The public `Parser` class remains defined and owned by
   `compiler/staqex/parser.py`. After that class is defined, the facade imports
   `register_parser_constructor` under a private alias and registers the class.
   Its public identity and `__module__` remain unchanged.
5. `parsing/scientific.py` imports `create_nested_parser` as the local name
   `Parser`. The two accepted scientific method bodies therefore retain their
   exact AST while resolving nested parser creation through the registered
   facade class.
6. These functions remain internal and are not re-exported from
   `compiler.staqex.parsing`. The port carries no token cursor, diagnostics,
   parse result, or other mutable Parser state; each nested Parser instance
   continues to own its own existing state.
7. The design remains within the accepted LISS-0596 production path set. A
   Phase 1 Red correction must first test registration, identity, failure,
   and the accepted C05 import projection. Phase 1 review/acceptance and a
   renewed Phase 2 implementation approval remain separate gates.

## Consequences

Positive:

- Scientific methods can move without changing their reviewed AST bodies or
  importing the public facade during module initialization.
- The facade remains the sole owner of the public Parser class and constructs
  every nested parser instance.
- The registration boundary is explicit, deterministic, and limited to one
  constructor callable.

Negative:

- The parsing package has one module-level constructor binding. The facade
  must register before any moved scientific method is invoked.
- Direct use of the internal scientific successor before facade registration
  fails explicitly instead of silently constructing a second Parser type.

## Enforcement

Code review should reject:

- importing the public Parser class into `parsing/scientific.py`;
- changing the two moved method bodies solely to bypass this port;
- registering multiple or replaceable Parser implementations;
- moving cursor or diagnostic state into `parsing/context.py`;
- exporting the internal constructor port as a public parsing API;
- treating ADR acceptance as Phase 1 execution or Phase 2 implementation
  approval.

## Follow-up

- [LISS-0596](../../issues/LISS-0596-typechecker-parser-residual-body-split.md)
  and [its specification](../../specs/typechecker-parser-residual-body-split.md)
  define the bounded responsibility split.
- The constructor-port Phase 1 Red correction has been accepted and committed
  in `88909b2907ba6d4fe9eba3ea44ca88cb26069595`. The next gate is separate
  Phase 2 implementation approval; this ADR acceptance still does not grant
  implementation permission.
