# LISS-0596 Phase 0 amendment: Parser nested-constructor port

## Review Target

- Artifacts: accepted [LISS-0596 specification](../../specs/typechecker-parser-residual-body-split.md),
  accepted [post-split C05 amendment](2026-12-07-liss-0596-phase0-post-split-shape-amendment.md),
  and [ADR 0229](../../architecture/adr/0229-parser-nested-constructor-port.md).
- Current phase: Phase 0 boundary amendment accepted; Phase 1 Red execution approval pending.
- Requested approval: accept the exact nested Parser constructor-port API and dependency direction below.
- Approval type: Architecture / Phase 0 acceptance.
- Approved scope: specify the constructor registration API used by the two scientific parsing methods in LISS-0596.
- Implementation allowed: no. No source or test edits are authorized by this design acceptance.
- Post-review required: yes; a bounded Phase 1 Red correction, review, and Adjudicator acceptance precede renewed Phase 2 implementation approval.
- Execution batch ID: `WP-0176-LISS-0596-core-facades`.
- Baseline: `d79fd9cf7eaaf705c5d97d76c2ec1a34657d10d4`.

## Design intake

[DESIGN CHECK]
- Scope and expected behavior: relocated scientific parser methods create nested parsers through the one public Parser class.
- Specifications and files inspected: LISS-0596 spec, previous Phase 0 C05 amendment, Phase 1 correction request/review, `parser.py`, `parsing/context.py`, `parsing/scientific.py`, and `parsing/__init__.py`.
- Component boundaries: `parser.py` owns the public class; `parsing/context.py` owns only the constructor port; `parsing/scientific.py` consumes it.
- Applicable constraints: preserve all 195 method AST hashes, nine relative-import rules, Parser identity/module metadata, and a single parser-state owner.
- Decisions and ambiguities: names and lifecycle rules are fixed below. The factory binding does not own parser state.
- Included and omitted context: the two nested-Parser call sites and import order are included; other parsing responsibilities and runtime behavior are unchanged.
- Task routing: architecture design reviewed in the current context; tests and production code remain separate AT-TDD phases.
- Input/output evidence: deterministic AST, import identity, factory-registration, and nested-parse checks.
- Verification plan: document/spec and lifecycle consistency now; after separate Phase 1 approval, focused Red, inherited consumer, root blocking, spec, lifecycle, and diff checks.

## Accepted constructor-port contract

- `parsing.context.register_parser_constructor(factory)` registers the public
  facade's Parser constructor. Re-registering that same callable is
  idempotent. Registering a different callable raises `RuntimeError`; the
  active registration cannot be replaced or reset.
- `parsing.context.create_nested_parser(tokens)` calls the registered
  constructor with the original token list and returns that constructor's
  Parser instance. Before registration it raises `RuntimeError` with a clear
  diagnostic.
- `parser.py` registers its `Parser` class once after the class definition,
  importing the registration function under a private alias.
- `parsing/scientific.py` imports `create_nested_parser as Parser`. The two
  moved method bodies remain AST-identical to their immutable source evidence.
- The port functions are internal and are not re-exported from
  `parsing.__init__`. They do not store tokens, cursor position, diagnostics,
  or parser results.
- Exact production destinations stay inside the already accepted LISS-0596
  path set: `parsing/context.py`, `parsing/scientific.py`, and `parser.py`.

## Why this boundary

The current source has two nested Parser construction sites in scientific
parsing. Their accepted method bodies are exact-hash pinned, so rewriting
`Parser(...)` as a different method call would add another AST normalization
exception. Importing the public class into the successor creates a circular
dependency during package initialization. A single registered constructor
port keeps those method bodies unchanged and leaves class and mutable parse
state ownership in the facade.

The effective route is `same_context` under `runtime-routing.toml`. The
applicable lesson `split-guard-dual-source-projection` is honored: preserve the
immutable source snapshots and test the live successor separately. No private
user data or external model payload is involved.

## Required Phase 1 Red correction if separately approved

Exact test paths:

1. `tests/test_liss_0596_residual_body_split_red.py`
2. `tests/liss_0596_guard_support.py`

The correction should cover:

- pre-registration failure and clear error;
- same-factory idempotent registration and rejection of a different factory;
- facade registration identity and preservation of `Parser.__module__`;
- both nested-constructor call sites returning the facade's Parser type;
- exact C05 allowance for `register_parser_constructor` from
  `parsing/context.py`, with no wildcard or unrelated imports;
- the unchanged exact method AST hashes for the 195 accepted bodies.

Expected pre-implementation Red consists of the established single C03
missing-owner structural failure plus the newly named missing constructor-port
contract assertions. These must be reported as separate expected Red nodes;
all unrelated failures remain blocking. The existing Active-Red manifest
continues to point at the same consolidated test file.

This amendment does not authorize Phase 1 test changes or Phase 2 source code.
Request Phase 1 Red execution approval separately, then conduct review and
human acceptance before renewing Phase 2 implementation approval.

## Decision

- [x] Accepted — the Adjudicator replied `実施して。推奨案受け入れ` on
  2026-12-10, accepting the recommended named port contract in this amendment.
- [ ] Accepted with comments
- [ ] Rejected
- [ ] Needs revision
