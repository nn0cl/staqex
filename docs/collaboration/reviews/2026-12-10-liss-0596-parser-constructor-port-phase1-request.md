# LISS-0596 Phase 1 Red correction: Parser constructor port

## Review Target

- Artifact: accepted [LISS-0596 specification](../../specs/typechecker-parser-residual-body-split.md),
  [accepted constructor-port Phase 0 amendment](2026-12-10-liss-0596-parser-constructor-port-phase0-amendment.md),
  and [ADR 0229](../../architecture/adr/0229-parser-nested-constructor-port.md).
- Current phase: Phase 1 Red correction; Phase 2 remains paused.
- Requested approval: authorize execution of the bounded constructor-port Red tests and C05 allowlist correction below.
- Approval type: Phase 1 execution approval.
- Approved scope if authorized: test/support changes to prove exact constructor registration and nested-parser compatibility.
- Implementation allowed: no. Production code and behavior changes are not authorized.
- Post-review required: yes; focused and blocking verification, same-context review, and separate Adjudicator acceptance precede renewed Phase 2 implementation approval.
- Execution batch ID: `WP-0176-LISS-0596-core-facades`.
- Baseline: `d79fd9cf7eaaf705c5d97d76c2ec1a34657d10d4`.

## Exact paths

1. `tests/test_liss_0596_residual_body_split_red.py`
2. `tests/liss_0596_guard_support.py`

No production source, fixture, baseline manifest, predecessor test/support,
or Active-Red manifest is in scope. If the accepted contract cannot be
expressed within these paths, stop and request a separate scope amendment.

## Authorized test correction if approved

- Pin the C05 facade import allowlist to include exactly the registration
  function `register_parser_constructor` from `parsing/context.py`; preserve
  all existing owner/symbol path checks and reject wildcard, external,
  unapproved-symbol, and altered-original imports.
- Add tests for the ADR 0229 API: unregistered construction fails clearly;
  registering the same callable twice is idempotent; registering a different
  callable fails; the facade's public Parser class is the registered
  constructor and keeps its module metadata.
- Add live consumer tests for both relocated nested-constructor use sites:
  H1 operator expression parsing and scientific-body declaration parsing
  must create instances of `compiler.staqex.parser.Parser` through the
  `create_nested_parser as Parser` successor binding.
- Keep the 195 method AST hashes, the nine relative-import normalizations,
  immutable source bytes, and all unrelated C05 assertions unchanged.
- Keep pre-implementation structural Red explicit: C03's two missing owner
  modules remain one expected structural failure; the newly added constructor
  API checks are separately named expected missing-port failures. Any other
  failure is unexpected and blocks acceptance.
- Do not edit product code, create dummy registration functions in production,
  weaken identity assertions, or advance implementation.

## Required verification and gates

If approved, run focused LISS-0596 tests and report each expected Red node
separately. Then run inherited consumer smoke, all-blocking root suites with
the Active-Red exclusion, spec verification, lifecycle, and `git diff
--check`. Record tested SHA, dirty status, Python/OS versions, and compare
failure IDs with the accepted Phase 1 baseline. Produce same-context review.
After review, request separate Phase 1 acceptance. Phase 2 implementation
approval must be renewed only after acceptance and is not included here.

## Adjudicator Checklist

- [ ] Phase 1 Red correction is the current phase.
- [ ] The two-path boundary and expected Red nodes are explicit.
- [ ] Constructor registration and identity scenarios cover ADR 0229.
- [ ] C05 additions are exact and do not weaken historical evidence checks.
- [ ] Implementation permission is explicitly denied.
- [ ] Post-review and Phase 1 acceptance are required before Phase 2 renewal.

## Decision

- [x] Approved — the Adjudicator accepted the Phase 1 Red correction on
  2026-12-10 after same-context review.
- [ ] Approved with comments
- [ ] Rejected
- [ ] Needs revision

## Accepted result

- Commit: `88909b2907ba6d4fe9eba3ea44ca88cb26069595`.
- Test SHA-256:
  `029a0abad58e781262057578d8af15f4956308e7a76ea6ed99cb2a993b3f6037`.
- Support SHA-256:
  `4839466b06b38371f97ec36e62315794c5b03cef2da806154f8a0fbad97e49cb`.
- Focused: 55 pass and the five declared C03/C05 Red cases. Inherited consumer
  cohort: 457 pass. Root blocking suite: 3,628 pass with the Active-Red test
  file excluded. Spec verification: 161/161. Lifecycle passed. These runs
  used HEAD `88909b2907ba6d4fe9eba3ea44ca88cb26069595` with accepted fixtures
  untracked, so they are not clean-tree commit-SHA verification.
- Staging pinned `source-parser.txt` revealed three trailing-whitespace lines
  under generic `git diff --check`. They are required by the accepted immutable
  source SHA and remain unchanged; no other whitespace findings were observed.
- Phase 2 implementation approval remains separate and is not implied by this
  acceptance.
