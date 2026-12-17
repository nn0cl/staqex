# LISS-0596 Phase 2 Green implementation renewal

## Decision and readiness

- Current phase: Phase 2 Green implementation.
- Approval type: AI-delegated implementation approval under the
  2026-12-11 LISS-0596 refactor-autonomy grant.
- Human grant: this Issue/branch only; phase and implementation decisions may
  be recorded by the AI. No delivery authority is included.
- Implementation permission requested: yes, only for the exact 17 production
  paths below. No test, fixture, manifest, guard, issue/spec, or other compiler
  path may be edited during implementation.
- Phase 1 prerequisite: accepted under the grant on 2026-12-11; see the
  [Phase 1 Review Summary](2026-12-11-liss-0596-inherited-reader-phase1-review-summary.md).
- Readiness: `docs/architecture/implementation-readiness.md` reviewed.
  Accepted Red exists; placement is within the existing TypeChecker and Parser
  family modules; no new technology/dependency is selected; consumer and
  blocking suites are declared in the accepted Phase 2 request and this
  amendment.
- Process lessons applied: label structural Reds separately from passing
  characterizations; validate distinct pre/post roots; preserve immutable
  snapshots; fail closed for invalid successor candidates while retaining
  partial historical roots; keep exact method ownership and private consumer
  checks.

## Accepted Phase 1 inputs (freeze during implementation)

| Artifact | SHA-256 |
|---|---|
| `tests/liss_0590_guard_support.py` | `f5707973bd683a05c95960bb18918509a152c16255136f8d7bab478e5d91861b` |
| `tests/liss_0591_guard_support.py` | `20bb8b022cad88c91536e39bc52730b0b1fb04db8d53bdb9798efa04ca56a197` |
| `tests/liss_0592_guard_support.py` | `17151693f245430d703c4bb0c87584558e529e6fa86ebf3e25d21d393c997446` |
| `tests/liss_0593_guard_support.py` | `1c788a811de94c2019658dab70912d139a263625cdbd4d24253ab902abacfef5` |
| `tests/liss_0596_guard_support.py` | `3bd22a0d4c1ebad7632a5e3c86babfb8be55779cb42b2a164ded457c5992f85c` |
| `tests/test_liss_0596_residual_body_split_red.py` | `e299bb922ee3b53a785b7210d5d896d8b4a2fccfcd54250795c757fb25203571` |
| `tests/fixtures/liss_0596/baseline.json` | `291c7528b8c3f11b53a44bc6b0e3d75cfa806e227e3512bd1179d9738390a836` |
| `docs/testing/active-red-tests.toml` | `2f2814ed4ea7a06ec09a4cb69db30c9a42b8eb065762e58d02391617e49624f6` |

The 15 immutable predecessor snapshots remain byte-identical to accepted base
`d79fd9cf7eaaf705c5d97d76c2ec1a34657d10d4`. Four pre-existing dirty
LISS-0593/0594 carriers are preserved inputs; they are outside the Phase 2
write set.

Accepted Phase 1 result: focused LISS-0596 73 passed / seven expected Red
failures (C03 1, C05 4, C07 1, C10 1); C08/C09 compatibility controls pass.
Inherited LISS-0590–0594 cohort: 807/807. All-blocking suite, excluding the
active Red module: 3,628/3,628. Spec verification 161/161; lifecycle and
`git diff --check` pass. Environment: macOS 27.2.1 arm64, CPython 3.12.6,
pytest 9.0.3. Tested dirty HEAD: `91f0f7a1268536095ec6f15130004f36201d7709`.

## Exact production write set

- Facades: `compiler/staqex/typecheck.py`, `compiler/staqex/parser.py`.
- TypeChecker owners: `compiler/staqex/typechecking/context.py`,
  `declarations.py`, `dimensions.py`, `evolution.py`, `inference.py`,
  `operators.py`, and new `calls.py`, `statements.py`.
- Parser owners: `compiler/staqex/parsing/context.py`, `expressions.py`,
  `operators.py`, `recovery.py`, `scientific.py`, `statements.py`,
  `top_level.py`.

These are the original 17 mutable Phase 2 paths. Five other previously named
paths remain byte-identical: `typechecking/__init__.py`,
`typechecking/operator_context.py`, `parsing/__init__.py`,
`parsing/cursor.py`, and `parsing/operator_context.py`. The only new production
paths are `typechecking/calls.py` and `typechecking/statements.py`.

## Constraints and stop conditions

- Implement only the accepted 195-method owner inventory and C01–C10,
  T01–T06, P01–P06 contracts. Move complete bodies; do not leave `_legacy_*`
  implementations behind facades or create speculative `utils.py`/
  `common.py` layers.
- Preserve public/private identities, state ownership, callback and override
  behavior, diagnostics, AST mutation/order, error timing, token consumption,
  recovery, and all accepted tests byte-for-byte.
- Preserve all nine relative-import target/name/alias/order constraints and
  only the three accepted private facade aliases plus the constructor alias.
- Target about 300 physical lines per file. Cohesive exceptions are allowed
  when splitting would add indirection; files above 300 require a recorded
  reason, and methods above 150 lines require a cohesion explanation. No
  numeric source-structure routing threshold is configured.
- New implementation modules should normally stay below 1,200 lines.
- Stop and return to the Adjudicator if a behavior/API/diagnostic change,
  unknown consumer, unexplained failure, test weakening, additional path, new
  architecture/technology choice, or WP-0175 fix is required.

## Verification and post-review

Run separately: focused LISS-0596; actual public/private TypeChecker and Parser
consumers and import/identity smoke; inherited LISS-0590–0594 consumers;
adjacent regression; Active-Red lifecycle; spec verification; syntax/structure
checks; and the full blocking suite. Report all failures against the accepted
baseline. Phase 2 review/acceptance, Phase 3 Refactor/review, and final
verification remain separate AI-delegated decisions under the grant. Every
final commit requires all blocking suites rerun at that exact SHA. Commit,
push, PR, CI dispatch, and merge are excluded.

## Decision

- [x] AI-delegated Phase 2 implementation approval — approved 2026-12-11
  under the LISS-0596 grant after same-context review. Only the 17 paths above
  may be edited. Tests/support/fixtures/manifests are frozen. Phase 2 review,
  Phase 3, final verification, and delivery remain separate.
- [ ] Needs revision
- [ ] Rejected

Review evidence: [Phase 2 renewal Review Summary](2026-12-11-liss-0596-phase2-implementation-review-summary.md).
