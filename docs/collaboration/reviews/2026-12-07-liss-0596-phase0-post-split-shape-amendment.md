# LISS-0596 Phase 0 post-split source-shape amendment

## Review Target

- Artifacts: [accepted LISS-0596 specification](../../specs/typechecker-parser-residual-body-split.md),
  [accepted Phase 1 hash-oracle correction](2026-12-04-liss-0596-phase1-hash-oracle-correction-request.md),
  and [Phase 2 renewal request](2026-12-04-liss-0596-phase2-renewal-request.md).
- Current phase: Phase 0 amendment accepted 2026-12-09; Phase 1 Red correction
  execution approval is pending.
- Requested approval: accept the bounded post-split source-shape contract below.
- Approval type: Phase 0 acceptance / scope amendment.
- Approved scope if accepted: update C05 to distinguish immutable pre-split
  snapshots from the live post-split facade shape, then request a separate
  Phase 1 Red correction execution approval.
- Implementation allowed: no. Test edits, guard edits, and production edits
  are not authorized by this amendment acceptance.
- Post-review required: yes; Phase 1 execution, review/acceptance, and renewed
  Phase 2 implementation approval remain separate gates.
- Execution batch ID: `WP-0176-LISS-0596-core-facades`.
- Baseline: `d79fd9cf7eaaf705c5d97d76c2ec1a34657d10d4`.

## Evidence

The accepted C05 test currently asserts that `guard.source_shape()` is always
`"pre"` and that both live facade files byte-match their immutable snapshots.
After an authorized Phase 2 split, C03 correctly reports the owner layout as
`"post"`, so this C05 assertion fails even when all 195 bodies have moved to
their accepted owners. Phase 2 cannot modify accepted tests, so its Green gate
is currently unsatisfiable.

The Phase 2 attempt was reverted to the baseline before requesting this
decision. No production changes remain. The accepted test, support, and
baseline hashes remain unchanged:

- Test: `3c88bb48927a8756c0aee265817e807db6a109015bf8c8f275e7581e766bb2b0`
- Support: `6e985c01419ac2da5e3c16434aceca565495463bac595b26a5379117cfe9056c`
- Baseline: `6da2c7d09d42c19f947eb27f5b1aa1cd526d74ca7a97a325931434f38667208d`

## Proposed C05 post-split projection contract

1. Validate immutable evidence independently of the live tree: each source
   snapshot's SHA-256 must match the baseline's pinned `source_sha256` value.
2. Accept only the pre-split or reviewed post-split source shape. The pre shape
   still requires byte-identical live facades. The post shape must establish
   the exact 195 method owners through C03.
3. In post shape, every facade class-body node outside the 195 named owned
   methods must remain AST-identical to its immutable source node. Each moved
   method must still be reachable through the facade's class namespace, while
   its implementation body has exactly one top-level owner in the declared
   family module.
4. Preserve every original facade import unchanged. Permit only explicit,
   non-wildcard additions from the already accepted `typechecking/`, `parsing/`,
   and their `context.py` modules needed to bind moved methods and shared
   compatibility symbols. Do not permit new external imports or unrelated
   facade edits.
5. Keep the accepted nine relative-import normalizations exact. Preserve public
   `Ty` and `ParseError` import identity and module metadata. Any relocated
   shared symbol needed by moved methods must be listed with its accepted
   destination before Phase 1 Red execution.

## Exact support-symbol destination inventory proposed for acceptance

| Source symbol | Proposed destination |
|---|---|
| `Ty` | `typechecking/context.py` |
| `_call_op_name`, `TRIG_AND_TRANS`, `_CONTINUOUS_COMPATIBLE_OPS`, `_PAULI_ATOM_NAMES` | `typechecking/calls.py` |
| `_payload_for_dim`, `_promote` | `typechecking/inference.py` |
| `ParseError`, `_restore_parse_error` | `parsing/context.py` |
| `_SUPPORTED_SOURCE_VERSIONS` | `parsing/scientific.py` |
| `_OPERATOR_DSL_RESERVED_ATOMS`, `_ALGEBRA_EXPR_CALLEES` | `parsing/statements.py` |
| Nested `Parser` construction used by scientific parsing methods | `parsing/context.py` constructor port registered by the facade |

These moves remain within the Phase 2 production path set already listed in
the renewal request. This amendment does not authorize any implementation.

## Required follow-up gates

If accepted, Phase 1 Red correction execution must be separately authorized.
The correction will update only the accepted LISS-0596 test and support files,
preserve C03's single expected missing-owner Red before implementation, and
add positive/negative checks for the post-split projection. A same-context
review and Adjudicator acceptance are required before renewed Phase 2 approval.

## Decision

- [x] Accepted — Adjudicator replied `続けて` to this unique acceptance
  request on 2026-12-09. This accepts the Phase 0 amendment only.
- [ ] Accepted with comments
- [ ] Rejected
- [ ] Needs revision
