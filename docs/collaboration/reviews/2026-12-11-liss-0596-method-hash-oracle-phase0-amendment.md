# LISS-0596 immutable method-hash oracle amendment — superseded

## Design check

- Scope: investigate the apparent 195 method AST hash mismatch.
- Finding: the baseline hashes were generated under the CI interpreter, Python
  3.12.6. `ast.dump` output differs across CPython minor versions.
- Current status: the proposed baseline rewrite was superseded before Phase 1
  fixture modification. The accepted map is correct under Python 3.12.6.
- Approval type requested: Phase 0 acceptance for a bounded Phase 1 Red
  correction.
- Production implementation permission: no.
- Ambiguity boundary: none found. The source snapshots, owner-name set, and
  AST serialization rule are already pinned by the accepted LISS-0596 baseline.
- Routing: deterministic local Python checks; same-context review if routing
  does not provide an isolated reviewer.

## Evidence

`tests/liss_0596_guard_support.py::original_method_ast_hashes()` parses the
immutable snapshots and hashes `ast.dump(..., include_attributes=False)` for
each of the 195 methods. On CPython 3.12.6, all 195 hashes match the accepted
baseline. On 3.14.8 and 3.15.2, all 195 differ because the interpreter AST dump
representation changed. The same version effect explains the initial
LISS-0590 observation: its recorded AST hash matches the pinned fixture under
Python 3.12.6; no LISS-0590 defect or file change is indicated.

The immutable source fixtures and all accepted hash values are preserved. The
temporary CPython 3.14-derived values were discarded; the baseline returned to
SHA-256 `291c7528b8c3f11b53a44bc6b0e3d75cfa806e227e3512bd1179d9738390a836`.
The Phase 1 check is run under the repository's declared CI runtime, Python
3.12, rather than rewriting accepted evidence to match a different interpreter.

## Proposed Phase 1 path set (withdrawn)

1. `tests/fixtures/liss_0596/baseline.json` — replace only
   `method_ast_sha256` values with the independently recomputed values from the
   immutable snapshots.
2. `tests/liss_0596_guard_support.py` — update only `BASELINE_SHA256` and make
   the baseline-hash comparison callable with an explicit record, preserving
   the existing snapshot-derived computation.
3. `tests/test_liss_0596_residual_body_split_red.py` — add exact negative
   controls proving one altered, missing, or extra method hash is rejected.

The already accepted shared-helper relative-import correction remains limited
to these test/support paths and does not authorize any other fixture change.
No product source, immutable source snapshot, owner inventory, method body,
facade contract, inherited carrier, unrelated baseline field, or production
path may change.

## Acceptance and verification contract

- Recompute exactly 195 hashes from the pinned snapshots and require the key
  set to equal `method_owners` exactly.
- Preserve every `source_sha256`, method owner, method count, and all other
  baseline fields.
- Reject changed, missing, and extra hash entries with focused negative
  controls; verify the existing exact source-snapshot SHA checks still pass.
- Run LISS-0596 focused tests and report structural Reds separately from
  unexpected failures; run inherited LISS-0590–0594 consumers, all-blocking,
  spec verification, lifecycle, syntax, and diff checks.
- Review and accept the Phase 1 result before any renewed Phase 2 decision.

## Decision

- [x] Phase 0 amendment accepted by the Adjudicator on 2026-12-11.
- [ ] Approved with comments
- [ ] Rejected
- [ ] Needs revision

## Disposition

The Adjudicator accepted this investigation/design proposal on 2026-12-11.
Subsequent interpreter comparison showed its premise was false. The AI
superseded the proposed baseline edit; no LISS-0590 paths changed, and the
LISS-0596 baseline was restored before Phase 1 verification under Python 3.12.
