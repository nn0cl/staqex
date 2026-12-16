# LISS-0596 Parser / TypeChecker class-body split — Phase 0 design

## Design intake

[DESIGN CHECK]
- Scope and expected behavior: Continue the behavior-preserving split of the
  `Parser` and `TypeChecker` class bodies. Move family adapters and the large
  unit coordinators behind responsibility modules so maintainers can inspect
  one syntax/typechecking concern at a time. Preserve parse/typecheck outputs,
  diagnostics, ordering, exceptions, public imports and mutable instance state.
- Specifications and files inspected: LISS-0596 spec/Issue/WP-0176; the
  2026-12-14 53-body Phase 3 and final-verification summaries; refactor
  autonomy and source-quality policies; runtime routing; verification policy;
  process lessons; `parser.py`, `typecheck.py`, their existing `parsing/` and
  `typechecking/` owners, LISS-0546/0547/0590–0594/0596 tests and guard support.
- Component boundaries, ports/adapters, and VO/DTO candidates: internal
  grammar-family and typechecking-family method owners. No external ports,
  technology, public data model, or application boundary is introduced.
- Applicable constraints: QPEx only; preserve public `Parser`, `TypeChecker`,
  `ParseError`, and `Ty` identity/module/pickle behavior; preserve instance
  state, callback/override behavior, private hooks already consumed, diagnostic
  order, error timing, and dependency direction. About 300 physical lines is a
  disposition target, not a mechanical threshold. No feature retirement,
  assertion weakening, WP-0175 repair, or delivery operation.
- Decisions, assumptions, and unresolved ambiguities: Phase 0 scope was
  approved by the Adjudicator for design of the next Parser/TypeChecker
  residual-body batch. This document proposes method-family mixins as a
  candidate because they retain a single public facade class and unchanged
  instance state while relocating method source. The resulting internal MRO
  and class-dictionary shape are observable through reflection; Phase 1 must
  characterize current consumers and pin which reflection behavior is a
  compatibility contract. If any public or behavior contract would change,
  stop for Adjudicator decision. The exact method owner map is in the tables
  below; tests/guards may be touched only through their later Phase 1 gate.
- Included and omitted AI context: Included current parser/typechecker
  methods, existing owner functions, identified production entrypoints and
  compatibility tests. Omitted unrelated dirty worktree paths, WP-0175 defects,
  upstream template, legacy retirement, and unverified speculative consumers.
- Task routing (model/assistant/tool): host agent; deterministic Python AST,
  symbol/import searches, line counts and test runners; same-context review
  (weaker than separate-context) per live routing.
- Input/output evidence contract: exact class method name/signature/descriptor
  and owner inventories, before/after consumer probes, deterministic test
  totals, SHA/environment and source-size dispositions.
- Verification plan: Phase 0 performs static inventory and lifecycle/spec
  checks only. Phase 1 adds reviewed structural/characterization tests and
  exact successor projections. Later phases run focused facade and real
  entrypoint consumers, inherited LISS-0590–0594 guards, adjacent regressions,
  spec/lifecycle checks, and all blocking suites separately. Final commit-SHA
  verification is mandatory.

## Scope and current phase

- Human scope approval: the Adjudicator approved Phase 0 design of the next
  Parser/TypeChecker residual-class-body batch on 2026-12-14. This is design
  scope only; it does not authorize Phase 1 edits or implementation.
- Issue / work plan: LISS-0596 / WP-0176, branch
  `codex/liss-0596-residual-bodies`.
- Current phase: Phase 0 design; implementation permission: no.
- Tested baseline: dirty worktree at HEAD
  `7a8a38c5802e7356f85119e3eca194802e3bfef0`; Darwin 27.2.0 arm64,
  CPython 3.12.6, pytest 9.0.3. No tests were run for this design.
- Current physical sizes: `parser.py` 1,012 lines; `typecheck.py` 1,135
  lines. Their class spans are 151–988 (`Parser`, 125 methods) and 116–1090
  (`TypeChecker`, 86 methods). `Parser.parse` spans 246 lines; `TypeChecker.check_unit`
  spans 582 lines. The latter two coordinators, not merely declaration count,
  dominate the remaining cognitive load.
- The eight-owner Phase 3 batch already completed its dirty-tree verification;
  its final summary is
  [`owner-splits final verification`](2026-12-14-liss-0596-owner-splits-final-verification-summary.md).
  This proposed batch is additive and does not alter that evidence.

## Current responsibilities and candidate ownership

### Parser

`Parser` is the single token-cursor and diagnostic-state owner. Existing
family functions already own much of the grammar work; the facade contains
112 short forwarding methods (349 source lines), a 246-line top-level parse
coordinator, cursor/lookahead behavior, compatibility aliases, and constructor
registration. The proposal moves method groups into private mixin modules while
keeping `Parser` as the public class defined/exported by `parser.py` and keeping
`__init__` as the sole cursor/state initializer.

| Candidate owner module | Responsibilities / current method families |
|---|---|
| `compiler/staqex/parsing/parser_declarations.py` | top-level declaration dispatch helpers, imports, visibility, function/class/interface/enum/struct/impl declarations, generic/type-reference facade methods |
| `compiler/staqex/parsing/parser_scientific.py` | H1/scientific/workflow declaration entrypoints and body helpers; delegates to current scientific owners |
| `compiler/staqex/parsing/parser_statements.py` | block, return, bind, foreach, measure/snapshot, reset/match, dynamic-QPU statement entrypoints |
| `compiler/staqex/parsing/parser_expressions.py` | precedence ladder, calls/arguments, when/evolution, Dirac helper entrypoints |
| `compiler/staqex/parsing/parser_operator_dsl.py` | operator-expression precedence and binder/domain entrypoints; the currently pinned `_operator_parse_error` descriptor and `_legacy_parse_operator_expression` binding remain on `Parser` unless consumer evidence supports an exact equivalent |
| `compiler/staqex/parsing/parser_cursor.py` | peek/check/advance/expect/span and dotted lookahead operations; cursor storage remains on `Parser` |
| `compiler/staqex/parsing/parser_unit.py` | top-level `parse` orchestration, split into ordered private steps only where Phase 1 characterization identifies stable seams; preserve exact token consumption and recovery order |

### TypeChecker

`TypeChecker` remains the sole mutable environment/diagnostic/type-result
owner. Existing family functions already own most individual rules, while the
facade has short forwarding methods plus a 582-line `check_unit` coordinator.
The proposal groups forwarding descriptors by their current owner and extracts
ordered unit phases from `check_unit`; state stays on the same checker object.

| Candidate owner module | Responsibilities / current method families |
|---|---|
| `compiler/staqex/typechecking/checker_declarations.py` | declaration, signature, method-body, impl-contract and access-check facade methods |
| `compiler/staqex/typechecking/checker_bindings.py` | assignment, dimensions, array/coefficient binding, semantic assignment and shape facade methods |
| `compiler/staqex/typechecking/checker_operators.py` | operator expression, index/domain, QFT, algebra and second-quantized facade methods; `_operator_index_type` stays at its current module-global `Ty` seam pending explicit equivalent consumer proof |
| `compiler/staqex/typechecking/checker_inference.py` | inference, calls, pipes, unit/evolution facade methods |
| `compiler/staqex/typechecking/checker_unit_setup.py` | ordered prelude seeding, declaration indexing, signature/effect registration and declared-body checking currently in `check_unit` |
| `compiler/staqex/typechecking/checker_operator_bindings.py` | the `Operator`-typed `StateBind` branch and its coercion/domain validation |
| `compiler/staqex/typechecking/checker_typed_bindings.py` | explicit Float/Bool arrays and named typed-family/class/enum/struct/host/register bindings |
| `compiler/staqex/typechecking/checker_state_bindings.py` | product bindings, general State binds, omitted-type handling, static-scalar registration and state-keyword validation |
| `compiler/staqex/typechecking/checker_unit.py` | small orchestration of setup, main parameters, statement dispatch, scientific collision pass and result return; this must remain below the target or receive a cohesive exception |

These are design candidates, not production authorization. Phase 1 must
confirm each path is cohesive and below/near the structure target; if a module
would merely relocate wrappers or create vague indirection, remove it from the
inventory before Phase 1 and record a disposition. No wildcard path rule is
proposed. Phase 1 must publish the exact final path allowlist and method map.

## Compatibility and consumer inventory

Required invariants and probes:

1. Preserve facade class objects, `__module__`, constructor signatures,
   instance `__dict__` shape, class constants and public imports. Explicitly
   compare `__mro__`, `__dict__` keys/descriptors, method signatures,
   `__qualname__`/`__module__`, binding, subclass resolution, monkeypatching,
   and pickle behavior before and after. Mixins necessarily add bases and
   relocate some methods out of the facade class dictionary; treat this as an
   intentional internal reflection delta only if the consumer inventory finds
   no contract depending on the old shape. If an existing public/compatibility
   contract depends on exact MRO or dictionary ownership, stop and design a
   preserving alternative before Phase 1.
2. Preserve direct descriptors observed by existing tests: `Parser`'s
   `_operator_parse_error` and operator-expression aliases, plus
   `TypeChecker._operator_index_type` and compatibility aliases. Preserve
   function-global seams used by current owner modules (`Ty`, `ParseError`,
   callbacks and injected failures) rather than assuming a facade alias is
   equivalent.
3. Preserve Parser token index, prior token, diagnostics, profile state,
   scientific bindings, norm-bar depth, commutator context, constructor port,
   nested parser creation, token consumption, error codes/spans and recovery.
4. Preserve TypeChecker environment, typed map, declaration metadata, effect
   context, array/register state, binder depth and static scalars; preserve
   diagnostic content/order, mutation timing, exception propagation and
   subclass/instance overrides.
5. Exercise actual production consumers: `access.py`, `modules.py`,
   `pipeline_legacy.py`, `hir_legacy.py`; direct test/support imports and
   private aliases; cold imports and pickling. Static search cannot prove
   reflective/dynamic consumers, so that residual risk remains stated.
6. Retain historical predecessor bytes and exact guard projections through
   LISS-0590–0594. Update only the explicitly accepted successor projection in
   Phase 1, with extra/missing/duplicate controls and real copied-root consumer
   runs. Do not regenerate frozen source fixtures or widen exclusions.

Named existing tests to preserve and extend in Phase 1 include
`test_liss_0546_typechecker_families_red.py`,
`test_liss_0547_parser_families_red.py`, all LISS-0590/0591/0592 ownership,
behavior, consumer and serialization tests, `test_liss_0594_unitarity_family_red.py`,
and `test_liss_0596_residual_body_split_red.py`. Search also found 76 parser,
typecheck, operator, scientific, unit and dimension-related test files; Phase
1 must inventory this list by symbol/behavior family rather than relying on
the count.

## Acceptance additions proposed

- K01: every moved class method/descriptor has one exact implementation owner;
  facade identity, name, module and constructor contract remain stable.
- K02: the sole parser cursor and typechecker mutable state remain owned by
  their public facade instances; no duplicate state or adapter business logic.
- K03: mixin/owner resolution preserves binding, subclass and instance
  overrides, aliases, errors, ordering and callback/global seams; any MRO or
  class-dictionary delta is enumerated, tested, and shown not to violate an
  existing compatibility contract before Phase 1 acceptance.
- K04: `parse` and `check_unit` preserve every existing observable result and
  failure, with phase-order tests around setup, declarations, state binds,
  statements and final validation.
- K05: exact source/test/guard path inventory; predecessor bytes immutable;
  malformed, missing, extra and duplicate-owner successors reject.
- K06: source-size assessment counts methods and implementation behind facades;
  each >300-line module has a reasoned responsibility disposition, including
  any cohesive coordinator exception.
- K07: focused facade/owner checks, real consumer smoke, inherited and
  adjacent suites, spec/lifecycle and all-blocking verification pass with no
  expanded exclusions; final commit-SHA verification is repeated.

## Process lessons applied

- `private-module-global-is-a-consumer-seam`: retain or explicitly test the
  existing `Ty`, `ParseError`, and callback monkeypatch points when moving
  forwarding descriptors.
- `moved-owner-imports-should-be-minimal`: owner/mixin modules import only
  referenced types and helpers; do not copy facade headers wholesale.
- `status-drift`: synchronize Issue, spec, WP, Active-Red and trace current
  phase fields in the same documentation update.
- `successor-reader-fallback-must-fail-closed` and
  `phase1-carrier-generator-is-a-real-consumer`: preserve historical projections
  and exercise actual copied-root consumers, including malformed controls.
- `phase-approval-path-overlaps-dirty-carriers`: record hashes for any dirty
  carrier/test path before a separately approved Phase 1 edit.

## Phase 0 design review decision

- Review route: `same_context`; this is weaker than a separate-context review.
- Phase 0 acceptance by AI: accepted after same-context review. The review
  findings and their dispositions are in
  [`Phase 0 Review Summary`](2026-12-14-liss-0596-class-body-split-phase0-review-summary.md).
- Phase 1 Red permission: the Adjudicator accepted the exact 16-path scope
  amendment on 2026-12-14. The AI separately approved Phase 1 Red execution
  under the original LISS-0596 grant; see the
  [execution record](2026-12-14-liss-0596-class-body-phase1-red-execution.md).
- Phase 1 Red write set is test/support/fixture only; production edits remain
  prohibited until the Red review and acceptance are complete.
- Phase 2 implementation permission: no.
- Commit/push/PR/CI delivery/merge permission: no.
