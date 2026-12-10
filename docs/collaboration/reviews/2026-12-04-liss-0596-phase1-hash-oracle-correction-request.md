# LISS-0596 Phase 1 Red hash-oracle correction request

## Review Target

- Artifact: accepted [LISS-0596 specification](../../specs/typechecker-parser-residual-body-split.md),
  [corrected Phase 1 Red review](2026-12-04-liss-0596-relative-import-phase1-red-review.md),
  and [Phase 2 renewal request](2026-12-04-liss-0596-phase2-renewal-request.md).
- Current phase: Phase 1 Red correction required; Phase 2 paused after verification exposed invalid baseline hashes.
- Requested approval: execute the bounded correction to the C03 immutable-source AST hash oracle.
- Approval type: Phase 1 execution approval.
- Approved scope: derive all 195 method AST hashes from the accepted immutable facade snapshots and add a test that detects any manifest/snapshot mismatch.
- Implementation allowed: no.
- Post-review required: yes; same-context test review and Adjudicator acceptance, then a fresh Phase 2 implementation approval.
- Execution batch ID: `WP-0176-LISS-0596-core-facades`.
- Baseline: `d79fd9cf7eaaf705c5d97d76c2ec1a34657d10d4`.

## Exact paths

1. `tests/test_liss_0596_residual_body_split_red.py`
2. `tests/liss_0596_guard_support.py`
3. `tests/fixtures/liss_0596/baseline.json`

No production source, carrier, Active-Red manifest, or predecessor fixture is
included.

## Evidence prompting this correction

The accepted `source-typecheck.txt` and `source-parser.txt` bytes still match
the baseline's pinned source SHA-256 values. Recomputing
`sha256(ast.dump(method, include_attributes=False))` from those immutable
snapshots gives **0 matches out of 195** entries in
`method_ast_sha256`. Thus C03 fails every otherwise correctly moved body; its
earlier expected Red was only the missing-owner shape and did not exercise the
hash contract.

## Authorized correction

- Regenerate only `method_ast_sha256` from the accepted immutable source
  snapshots, using the exact hash function used by C03. Keep the 195
  method-owner entries, source snapshots, source hashes, carrier evidence,
  and all other baseline fields unchanged.
- Update the guard support so it independently derives each expected original
  method AST hash from the immutable snapshot and verifies the manifest value
  before matching successor owners.
- Add a test proving all 195 manifest hashes match the immutable source ASTs.
- Preserve the nine-method relative-import exception: only those pinned
  levels are normalized for successor comparison, and resolved targets,
  imported names, aliases, and order remain exact.
- Keep the pre-implementation Red to the single missing-owner C03 assertion.
  Do not create dummy successor functions or weaken owner uniqueness.
- Preserve baseline source/evidence SHA fields. Update the baseline digest
  constant in the support module to the regenerated baseline bytes.

## Required verification and next gates

After execution, record exact hashes for the three paths; run focused Red,
inherited consumer/root blocking checks, lifecycle, spec verification, and
`git diff --check`; report expected Red separately from unexpected failures.
Produce a same-context review. Do not resume Phase 2 until the Adjudicator
accepts the corrected Red and separately renews Phase 2 implementation
approval.

## Decision

- [ ] Approved
- [ ] Approved with comments
- [ ] Rejected
- [ ] Needs revision
