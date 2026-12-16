# LISS-0596 Phase 2 Green — renewal after C08/C09 harness correction

## Review Target

- Artifact: implementation decision renewal against accepted post-shape Phase 1
  correction.
- Current phase: Phase 2 Green renewal review.
- Requested approval: AI-delegated Phase 2 implementation decision under the
  accepted human refactor-only grant.
- Approval type: implementation.
- Approved scope: complete the accepted 195-method and shared-symbol move in
  the same exact 17 production paths as the prior renewal.
- Implementation allowed: yes, only the 17 paths listed below. The current
  implementation candidate is already in those paths; Phase 2 verification
  may trigger in-scope fixes. No test/support/fixture/manifest changes,
  additional paths, WP-0175 repairs, commits, pushes, PRs, CI dispatch, or
  merges are authorized by this decision.
- Post-review required: yes; Phase 2 verification review/acceptance, Phase 3,
  and final verification remain separate.
- Refactor autonomy grant: LISS-0596 on
  `codex/liss-0596-residual-bodies`; the 2026-12-11 human grant and
  2026-12-13 accepted Phase 0 test-harness amendment.

## Accepted Phase 1 inputs

| Artifact | SHA-256 |
|---|---|
| `tests/liss_0596_guard_support.py` | `77e245e2bc6ac56e4484e5889508fa1135c534e5b20bfa10401fe6072d41e0af` |
| `tests/test_liss_0596_residual_body_split_red.py` | `7b54d5a0d98fe23f5f544771bec219a641ae05a0a0e43e694b9f8d3c8bfc6151` |
| `tests/fixtures/liss_0596/baseline.json` | `291c7528b8c3f11b53a44bc6b0e3d75cfa806e227e3512bd1179d9738390a836` |

Phase 1 Review Summary records 103/103 focused pass. The two source snapshots
remain unchanged at their recorded SHA-256 values; all 195 accepted hashes,
owner map, and relative-import targets remain pinned.

## Exact production write set

- Facades: `compiler/staqex/typecheck.py`, `compiler/staqex/parser.py`.
- TypeChecker owners: `compiler/staqex/typechecking/context.py`,
  `declarations.py`, `dimensions.py`, `evolution.py`, `inference.py`,
  `operators.py`, and new `calls.py`, `statements.py`.
- Parser owners: `compiler/staqex/parsing/context.py`, `expressions.py`,
  `operators.py`, `recovery.py`, `scientific.py`, `statements.py`,
  `top_level.py`.
- Keep byte-identical: `typechecking/__init__.py`,
  `typechecking/operator_context.py`, `parsing/__init__.py`,
  `parsing/cursor.py`, `parsing/operator_context.py`.

## Review findings and dispositions

- The current production candidate passes `source_shape()`, exact owner/hash
  layout, shared-symbol ownership, relative-import manifest, facade import
  smoke, compileall, and `git diff --check`.
- All 17 expected successor production paths are present; the five adjacent
  paths above match the accepted base byte-for-byte.
- The focused suite passes all 103 tests after the accepted Phase 1 correction.
  Broader inherited, adjacent, spec, and all-blocking evidence must be gathered
  after this decision and recorded before Phase 2 acceptance.
- Measured physical lines: TypeChecker facade 1,132; Parser facade 1,007;
  owner modules range 36–706. The 300-line goal is a disposition target, not
  an automatic split. Phase 3 must assess cohesive exceptions and improve
  readability/formatting of the extracted modules; no new owner path is
  authorized here.
- `scripts/review-change.py --base d79fd9cf7eaaf705c5d97d76c2ec1a34657d10d4`
  reports 15,843 changed lines / 45 files from the committed diff, but also
  reports the dirty worktree and two test modules as unknown. The measure is
  therefore incomplete and is not represented as a clean candidate diff.
  Runtime routing has no enabled large-change override and selects
  `same_context`; this review uses that route and discloses its weaker
  isolation.
- No behavior, public API, diagnostics, error timing, ordering, or consumer
  contract change is proposed. Stop if verification identifies a real
  behavior change, unknown consumer, required scope expansion, or unexplained
  failure.

## Verification after this decision

Run separately under CPython 3.12.6 / pytest 9.0.3:

1. Focused LISS-0596 (expected 103/103).
2. Inherited LISS-0590–0594 readers and adjacent consumer/regression cohort.
3. Spec and lifecycle checks.
4. All-blocking root suite, reporting it separately from focused results.
5. Syntax, owner/structure, import/identity smoke, and `git diff --check`.

Record tested HEAD plus dirty-worktree state, exact focused and all-blocking
results, all new/unresolved failures, and no exclusions. Do not mark Phase 2
complete until the review/acceptance decision follows this verification.

## Decision

- [x] AI-delegated Phase 2 implementation renewal approved on 2026-12-13
  under the human LISS-0596 grant, after same-context review of the accepted
  Phase 1 correction.
- Implementation permission: yes, exact 17 production paths only.
- Post-review required: yes; Phase 2 result acceptance before Phase 3.
