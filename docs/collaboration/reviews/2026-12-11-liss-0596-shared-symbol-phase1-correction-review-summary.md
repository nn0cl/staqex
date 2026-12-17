# Review Summary — LISS-0596 shared-symbol Phase 1 correction

## Review packet

- Scope: review and accept the test-only Phase 1 correction aligning the
  structural oracle with the accepted `SHARED_SYMBOL_OWNERS` inventory. No
  product source changed.
- Canonical documents: LISS-0596 spec and Issue, WP-0176, the 2026-12-11
  refactor-only grant, the Phase 1 correction request, verification policy,
  source-code-quality guidance, runtime routing and process lessons.
- Changed files: the exact paths enumerated in the correction request. The
  production tree and 15 immutable predecessor snapshots remain untouched.
- Findings and dispositions:
  - The old C01/C05 projection treated original module-level declaration
    locations as immutable, contradicting Phase 0's explicit shared-symbol
    destinations. Replaced location-only acceptance with exact owner AST,
    unique definition, owner import and facade re-export checks. Applied.
  - Preserved `Ty` and `ParseError` object identity, facade-qualified
    `__module__`, `Ty` pickle round-trip, and `ParseError` constructor fields,
    `args`, and pickle restoration. Added to C01. Applied.
  - Synthetic successor and predecessor projections now move and restore the
    pinned shared declarations along with methods. Inherited readers exercise
    these projections through their actual entrypoints. Applied.
  - Reviewer found one tautological binding assertion and an imprecise path
    inventory in the request. Replaced the assertion with an explicit
    no-unlisted-bindings check, enumerated every correction path, and reran
    focused, inherited and all-blocking suites. Applied.
  - `Parser` remains the facade's sole live cursor owner. The accepted nested
    parser constructor port remains an expected Phase 1 Red. Applied.
  - No accepted behavior assertion, fixture, exclusion or blocking suite was
    weakened or removed. No production path or architecture boundary was
    added.
- Blockers: none for Phase 1 correction acceptance. Phase 2 implementation
  remains unauthorized until a renewed packet is reviewed and accepted.
- Verification:
  - Focused:
    `python3.12 -m pytest -q tests/test_liss_0596_residual_body_split_red.py --tb=short`
    — 77 passed, 10 expected Red failures, 0 unexpected failures.
  - Expected Reds: C01 `Ty` owner and `ParseError` owner (2); C03 method
    ownership and shared-symbol ownership (2); C05 constructor-port contract
    (4); C07 exact 17-path successor inventory (1); C10 existing private
    facade aliases (1). C08/C09 historical projection and malformed-successor
    controls pass.
  - Focused projection controls:
    `python3.12 -m pytest -q tests/test_liss_0596_residual_body_split_red.py -k 'facade_projection or shared_compatibility_symbols or c09_inherited_reader' --tb=short`
    — 41 passed.
  - Inherited consumers:
    `python3.12 -m pytest -q tests/test_liss_059[0-4]*.py --tb=short`
    — 807 passed.
  - All-blocking:
    `python3.12 -m pytest tests/ -q --ignore=tests/test_liss_0596_residual_body_split_red.py --tb=short`
    — 3,628 passed. The active Phase 1 Red module is reported separately;
    this is the declared exclusion, not an unassessed failure.
  - Spec verification: `python3.12 tests/spec_verification/run_all.py` —
    161/161 passed.
  - `python3 scripts/check-test-lifecycle.py`,
    `python3 scripts/check-document-lifecycle.py`, `git diff --check`, and
    Python 3.12 syntax compilation passed.
- Tested HEAD and environment: branch `codex/liss-0596-residual-bodies`, HEAD
  `91f0f7a1268536095ec6f15130004f36201d7709`, dirty worktree. macOS 27.2.1
  arm64, CPython 3.12.6, pytest 9.0.3. The support/test artifact hashes are
  pinned below; all-blocking and inherited runs were repeated after the final
  test-support correction.
- Artifact SHA-256:
  - `tests/test_liss_0596_residual_body_split_red.py`:
    `3264d223281726804140b9ab0880defb1eb8d0e99944d6898c62f3b195ac9df0`
  - `tests/liss_0596_guard_support.py`:
    `27e73348b546b3fad51b0720d5f17922fabc0467dace2da80acfe6e2595c9ccc`
  - Request:
    `3fe54f369f247fb22475d41ad35cc9cb5a5b0e92ed6c1e7b622a543a94261f91`
- New/resolved failures: the 10 named Phase 1 Reds are implementation gaps
  specified by accepted C01/C03/C05/C07/C10 contracts. No unexplained or
  newly introduced failures remain. Earlier test-support review findings were
  corrected before these final runs.
- Spec-to-change mapping: C01 now checks same-object public facade bindings and
  serialization metadata; C03 checks exact unique ownership for all 195
  methods and the shared-symbol inventory; C05 checks exact owner imports and
  facade projection; C08 restores exact predecessor declarations in live and
  copied roots; C09 rejects missing, duplicate, altered and unreviewed shared
  owners through historical readers; C10 and the T/P behavioral contracts
  remain unchanged.
- Consumer and structure disposition: inherited LISS-0590–0594 readers pass
  807/807. This is a test-only correction, so source line counts and the
  approximately 300-line dispositions are unchanged. Existing named context
  and family modules remain the only shared owners.
- Effective review route: `same_context`, weaker than `separate_context`.
  Reviewer role re-read the Phase 0 owner map, correction request, test/support
  changes, phase records and deterministic output. No review model override is
  configured.
- Process lessons applied: shared global ownership is checked with methods;
  exact facade aliases are included in the import oracle; copied-root
  generators synthesize both source generations; invalid successors fail
  closed. The reusable shared-global lesson is recorded in the process log.
- Next approval required: AI-delegated Phase 2 implementation approval under
  the grant, after the corrected Red hashes and exact 17 production paths are
  frozen in a renewed packet. Commit, push, PR, CI delivery and merge remain
  outside the grant.

## Decision

- AI-delegated Phase 1 shared-symbol correction acceptance: accepted
  2026-12-11 under the LISS-0596 refactor-only grant.
- Implementation permission: no. Phase 2 requires a renewed, separately
  reviewed AI-delegated decision against these accepted artifact hashes.

## Evidence links

- Canonical Register:
  `docs/specs/typechecker-parser-residual-body-split.md`
- Representative Trace:
  `docs/collaboration/traces/2026-12-11-qpex-refactor-autonomy-template-sync.md`
- Detailed Evidence:
  `2026-12-11-liss-0596-shared-symbol-phase1-correction-request.md`,
  `2026-12-11-liss-0596-inherited-reader-phase1-review-summary.md`,
  `2026-12-11-liss-0596-phase2-implementation-review-summary.md`
