# Review Summary — LISS-0596 Phase 1 Red corrections

## Review packet

- Scope: preserve shared helper import semantics and hash-oracle integrity for
  the accepted 195-method inventory, with no product implementation.
- Canonical documents: LISS-0596 spec, accepted shared-helper Phase 0
  amendment, method-hash investigation (superseded design), Phase 1 execution
  records, refactor-autonomy policy and verification policy.
- Changed files: `tests/liss_0596_guard_support.py` and
  `tests/test_liss_0596_residual_body_split_red.py`. The LISS-0596 baseline
  fixture is unchanged at SHA-256
  `291c7528b8c3f11b53a44bc6b0e3d75cfa806e227e3512bd1179d9738390a836`.
  No product source or LISS-0590 file changed.
- Findings:
  1. `_call_op_name`'s owner projection allows only its one-level relative
     import change and proves the same resolved target, names, aliases, order,
     and count. Seven positive/negative controls pass.
  2. The 195 accepted method hashes match immutable source snapshots under
     CPython 3.12.6. Hash-map controls reject changed, missing and extra entries.
  3. The apparent LISS-0590 mismatch was interpreter-specific: CPython 3.12.6
     reproduces the recorded hash, while 3.14/3.15 `ast.dump` representations
     differ. The proposed fixture rewrite was superseded; no baseline values
     were retained from those exploratory runs.
- Dispositions: findings 1 and 2 applied within the test/support boundary;
  finding 3 closed by running the repository's CI-pinned Python 3.12 runtime.
  No accepted assertion or exclusion was weakened.
- Remaining blockers: none for Phase 1 review. The ten declared structural
  Red nodes remain until Phase 2.
- Verification result:
  - Focused LISS-0596 under Python 3.12.6: 92 passed, 10 expected structural
    Reds; no unexpected failures.
  - Shared-import and hash-oracle controls: 11 passed.
  - Inherited LISS-0590–0594 cohort: 807 passed.
  - All-blocking CI-equivalent root suite, excluding Active-Red LISS-0596:
    3,628 passed.
  - Spec verification: 161/161 passed.
  - Active-Red lifecycle, document lifecycle and targeted diff check passed.
- Tested SHA/environment: dirty worktree at HEAD
  `91f0f7a1268536095ec6f15130004f36201d7709`; macOS 27.2.0 arm64,
  CPython 3.12.6, pytest 9.0.3. Test/support artifact SHA-256:
  - support `55979a22e86775e7ab3db96c422220e6d37ab73d38a3c1e3c4fc8a6cdf833ff7`
  - test `8f7433377b7cbea36cb64cc9f6cf937f79938eb17ffa63045b98ac74cbfa0908`
- Failure comparison: the focused 92/10 state matches the accepted 82/10
  state plus ten new hash/import controls, all passing. Inherited C08 live-root
  and copied-root checks pass under CPython 3.12. The 3.14/3.15 exploratory
  mismatches are not used as acceptance evidence; all required checks use the
  repository CI version.
- Spec-to-change mapping: exact helper import depth normalization and exact
  195-hash inventory controls are added; no behavior assertions, fixtures,
  exclusions or product contracts were removed or relaxed.
- Consumer compatibility and structure: actual C08 inherited readers pass;
  live parser/compiler characterization remains among focused tests. No source
  module changed, so the 300-line structural disposition is not applicable.
- Review route: `same_context`, weaker than separate-context review, per live
  runtime-routing. Canonical artifacts and deterministic outputs were reread;
  no large-change override applies to this bounded test correction.
- Next approval required: renewed Phase 2 implementation decision under the
  human LISS-0596 refactor-only grant. No implementation permission is
  inferred here.

## AI-delegated decision

- [x] Phase 1 Red correction accepted by the AI on 2026-12-11 under the
  human LISS-0596 refactor-only grant.
- Basis: same-context review found no blocking test or contract defects;
  Python 3.12.6 focused, inherited, all-blocking, spec and lifecycle checks
  pass with only the ten accepted structural Reds.
- Isolation: `same_context`, weaker than separate-context review. Canonical
  artifacts and deterministic outputs were reread from disk.
- Implementation permission: no. Renewed Phase 2 review/approval is required.

## Evidence links

- Canonical register: [LISS-0596 Issue](../../issues/LISS-0596-typechecker-parser-residual-body-split.md)
- Trace: [qpex refactor autonomy/template sync](../traces/2026-12-11-qpex-refactor-autonomy-template-sync.md)
- Phase records: [shared-helper amendment](2026-12-11-liss-0596-shared-helper-import-phase0-amendment-request.md), [method-hash investigation](2026-12-11-liss-0596-method-hash-oracle-phase0-amendment.md), [Phase 1 execution](2026-12-11-liss-0596-method-hash-oracle-phase1-execution.md)
