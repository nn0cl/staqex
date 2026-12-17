# LISS-0596 Phase 2 Green — renewed implementation request

## Design and readiness

- Scope: move the accepted TypeChecker/Parser residual method and shared-
  declaration responsibilities to their accepted owners while preserving
  observable behavior and compatibility.
- Current phase: Phase 2 Green renewal review.
- Approval type: AI-delegated implementation decision under the human
  LISS-0596 refactor-only grant.
- Human grant: LISS-0596 on `codex/liss-0596-residual-bodies`; phase and
  implementation decisions are delegated for this Issue only. Commit, push,
  PR, CI dispatch, and merge are excluded.
- Implementation permission requested: yes, only after the same-context
  review below, for exactly the 17 production paths listed below.
- Phase 1 accepted: AI accepted on 2026-12-11 under the grant. Review Summary:
  [Phase 1 corrections](2026-12-11-liss-0596-method-hash-oracle-phase1-review-summary.md).
- Readiness: `implementation-readiness.md` reviewed. Accepted tests and
  bounded owner map exist; production paths are the already accepted
  `typechecking/` and `parsing/` families. No technology/dependency or new
  architecture decision is proposed.
- Applicable lessons: preserve the exact accepted relative-import targets;
  hash AST snapshots only under CI-pinned CPython 3.12; validate historical
  and successor roots separately; fail closed on malformed successor trees;
  retain class identity, facade metadata, private aliases, and constructor
  registration; stop on unexplained failures or path expansion.

## Accepted Phase 1 inputs (freeze during implementation)

| Artifact | SHA-256 |
|---|---|
| `tests/liss_0590_guard_support.py` | `f5707973bd683a05c95960bb18918509a152c16255136f8d7bab478e5d91861b` |
| `tests/liss_0591_guard_support.py` | `20bb8b022cad88c91536e39bc52730b0b1fb04db8d53bdb9798efa04ca56a197` |
| `tests/liss_0592_guard_support.py` | `17151693f245430d703c4bb0c87584558e529e6fa86ebf3e25d21d393c997446` |
| `tests/liss_0593_guard_support.py` | `1c788a811de94c2019658dab70912d139a263625cdbd4d24253ab902abacfef5` |
| `tests/liss_0596_guard_support.py` | `55979a22e86775e7ab3db96c422220e6d37ab73d38a3c1e3c4fc8a6cdf833ff7` |
| `tests/test_liss_0596_residual_body_split_red.py` | `8f7433377b7cbea36cb64cc9f6cf937f79938eb17ffa63045b98ac74cbfa0908` |
| `tests/fixtures/liss_0596/baseline.json` | `291c7528b8c3f11b53a44bc6b0e3d75cfa806e227e3512bd1179d9738390a836` |
| `docs/testing/active-red-tests.toml` | `c8dc8947738efda19c60dc49c9a935f1d5133d8bfbb1fe972c2820ab544ef2f1` |

All 15 immutable predecessor snapshots remain byte-identical to accepted base
`d79fd9cf7eaaf705c5d97d76c2ec1a34657d10d4`. The four pre-existing dirty
LISS-0593/0594 carriers remain untouched. `compiler/staqex/` has no diff from
the accepted base; the implementation has not started.

Accepted Phase 1 result, tested at dirty HEAD
`91f0f7a1268536095ec6f15130004f36201d7709`, CPython 3.12.6 / pytest 9.0.3:
focused LISS-0596 92 passed / ten declared structural Reds; inherited
LISS-0590–0594 807/807; all-blocking root 3,628/3,628 excluding the Active-Red
module; spec 161/161; lifecycle and syntax/diff checks pass. The baseline
fixture is unchanged. AST hashes are validated on Python 3.12, the CI-pinned
runtime; 3.14/3.15 exploratory runs are not comparable acceptance evidence.

## Exact production write set

- Facades: `compiler/staqex/typecheck.py`, `compiler/staqex/parser.py`.
- TypeChecker owners: `compiler/staqex/typechecking/context.py`,
  `declarations.py`, `dimensions.py`, `evolution.py`, `inference.py`,
  `operators.py`, and new `calls.py`, `statements.py`.
- Parser owners: `compiler/staqex/parsing/context.py`, `expressions.py`,
  `operators.py`, `recovery.py`, `scientific.py`, `statements.py`,
  `top_level.py`.

Only these 17 paths may change. Keep byte-identical:
`typechecking/__init__.py`, `typechecking/operator_context.py`,
`parsing/__init__.py`, `parsing/cursor.py`, and `parsing/operator_context.py`.
Tests, helpers, fixtures, manifests, guards, Issues, specs, ADRs, and other
compiler files are frozen during Phase 2.

## Constraints and stop conditions

- Implement the accepted 195-method ownership inventory and C01–C10,
  T01–T06, P01–P06 contracts. Move complete bodies; do not leave
  `_legacy_*` copies behind facades or add speculative utility modules.
- Preserve public/private identities, class metadata/serialization, live
  TypeChecker/Parser state, diagnostics, callback/override behavior, error
  timing, traversal/order, token consumption, recovery, and exact resolved
  import targets.
- Preserve nine accepted method-relative-import projections, the exact
  `_call_op_name` shared-helper projection, three private facade aliases, and
  the Parser constructor registration port.
- Aim for about 300 physical lines per source file, counting implementation
  behind facades. Record cohesive exceptions with size and responsibility;
  new modules should normally remain below 1,200 lines.
- Stop and return to the Adjudicator if semantics/API/diagnostics change, a
  consumer is unknown, verification fails unexpectedly, a test/fixture must
  change, an extra path is needed, or WP-0175 repair is required.

## Verification and post-review

Run focused LISS-0596, actual public/private consumer and import/identity
smoke, inherited LISS-0590–0594, adjacent regression, spec, lifecycle,
syntax/structure, and all-blocking suites separately under Python 3.12. Report
the ten accepted Red nodes separately from all passing compatibility checks.
Review Phase 2 results and accept them before the separate Phase 3 Refactor
review. Final verification and delivery remain later gates. Final commit
requires all blocking suites rerun at its exact SHA.

## Decision

- [x] AI-delegated Phase 2 implementation approved under the LISS-0596 grant
  on 2026-12-11; see the linked Review Summary.
- Implementation permission: yes, limited to the exact 17 production paths.
- Post-review required: yes; review/approval before edits, then Phase 2 result
  review/acceptance, Phase 3, and final verification remain distinct.
