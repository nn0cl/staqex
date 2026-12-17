# LISS-0596 Phase 2 Green implementation renewal request

## Review Target

- Artifacts: [accepted specification](../../specs/typechecker-parser-residual-body-split.md),
  [LISS-0596 issue](../../issues/LISS-0596-typechecker-parser-residual-body-split.md),
  [accepted constructor-port Phase 1 request](2026-12-10-liss-0596-parser-constructor-port-phase1-request.md),
  [accepted ADR 0229](../../architecture/adr/0229-parser-nested-constructor-port.md),
  and the earlier [paused Phase 2 approval](2026-12-04-liss-0596-phase2-implementation-request.md).
- Updated: 2026-12-10 after acceptance of the constructor-port Phase 1 correction.
- Current phase: Phase 2 attempt stopped; Phase 0 inherited-guard compatibility investigation is authorized.
- Requested approval: authorize only the minimum production implementation for the accepted ownership map and compatibility contracts. Decision received.
- Approval type: Phase 2 implementation approval.
- Approved scope if accepted: exact production paths below, the accepted 195 method-owner map, and all Phase 1 acceptance clauses.
- Implementation allowed: the user approved the exact production path set on 2026-12-10. That attempt was returned to baseline after verification exposed predecessor guard conflicts; this approval does not authorize edits outside its path set or a renewed attempt.
- Post-review required: yes; Phase 2 Green review/acceptance, Phase 3 Refactor/review, final verification, commit, and delivery remain separate gates.
- Execution batch ID: `WP-0176-LISS-0596-core-facades`.
- Branch: `codex/liss-0596-residual-bodies`.
- Production source baseline: `d79fd9cf7eaaf705c5d97d76c2ec1a34657d10d4`.
- Accepted Phase 1 commit: `88909b2907ba6d4fe9eba3ea44ca88cb26069595`.

## Exact production path set

- Facades: `compiler/staqex/typecheck.py`, `compiler/staqex/parser.py`.
- TypeChecker: `compiler/staqex/typechecking/__init__.py`, `context.py`,
  `declarations.py`, `dimensions.py`, `evolution.py`, `inference.py`,
  `operator_context.py`, `operators.py`, and new `calls.py`, `statements.py`.
- Parser: `compiler/staqex/parsing/__init__.py`, `context.py`, `cursor.py`,
  `expressions.py`, `operator_context.py`, `operators.py`, `recovery.py`,
  `scientific.py`, `statements.py`, `top_level.py`.
- No test, fixture, manifest, guard, or other production path is included.

## Accepted Phase 1 evidence and constraints

- The accepted Phase 1 Red includes the exact 195 method AST oracle, nine
  normalized relative imports, the accepted pre/post facade projection, and
  the ADR 0229 constructor port tests and C05 allowlist. The accepted test
  SHA-256 is
  `029a0abad58e781262057578d8af15f4956308e7a76ea6ed99cb2a993b3f6037`; support
  SHA-256 is
  `4839466b06b38371f97ec36e62315794c5b03cef2da806154f8a0fbad97e49cb`; baseline
  fixture SHA-256 remains
  `6da2c7d09d42c19f947eb27f5b1aa1cd526d74ca7a97a325931434f38667208d`.
- User accepted this correction on 2026-12-10 after same-context review. On
  commit `88909b2907ba6d4fe9eba3ea44ca88cb26069595`, focused LISS-0596 had 55
  pass and five declared Red cases: one C03 missing-owner layout failure and
  four C05 constructor-port/binding failures. The inherited consumer cohort
  had 457 pass; root blocking had 3,628 pass excluding the Active-Red file;
  spec verification was 161/161; lifecycle passed. These runs used HEAD
  `88909b2907ba6d4fe9eba3ea44ca88cb26069595` with the accepted fixtures
  untracked, so they are not clean-tree commit-SHA evidence. Environment:
  Python 3.12.6, macOS arm64.
- Staging the immutable `tests/fixtures/liss_0596/source-parser.txt` reports
  exactly three generic `git diff --check` trailing-whitespace findings. These
  bytes are pinned source evidence and must remain unchanged. No other
  whitespace finding was reported; this limitation is disclosed rather than
  normalizing the accepted fixture.
- For the nine manifest-pinned relative imports, preserve each original
  absolute target. The moved `ImportFrom.level` increases by exactly one;
  module, imported names, aliases, and order stay exact. Do not edit or weaken
  the accepted normalization oracle.
- Keep facade identities, one mutable state owner, public/private hooks,
  diagnostics, error timing, ordering, and actual consumer behavior. Do not
  repair the unrelated WP-0175 callback defects or add speculative abstractions.
- Stop for a scope amendment if any required behavior, dependency, or file
  falls outside the accepted boundaries. Do not weaken tests to fit an
  implementation choice.
- Current gate: the approved Phase 2 attempt was exercised and returned to
  baseline. A separate Phase 0 compatibility-scope investigation is now
  authorized. No test, fixture, manifest, guard, or unrelated WP-0175 repair
  was changed by the attempt.
- The accepted Red still intentionally fails until the declared successor
  modules and constructor port exist; this request authorizes their Phase 2
  implementation in the closed path set above, not a change to tests, fixtures,
  guards, or unrelated WP-0175 defects.

## Verification required during Phase 2

Run focused LISS-0596 tests, actual production consumer smoke, adjacent
LISS-0590–0594 regressions, Active-Red lifecycle, spec verification, and the
CI root suite. Report focused and all-blocking results separately, with tested
SHA, dirty/clean status, Python/platform, commands, counts, failures and
exclusions. Compare against the accepted baseline. A passing focused suite is
not full Green. Any final commit requires all blocking suites rerun against
that exact SHA. Phase 3 review and final verification remain separate gates.

## Decision

- [x] Approved
- [ ] Approved with comments
- [ ] Rejected
- [ ] Needs revision
- Adjudicator decision: `Phase 2実装は承認` (2026-12-10).
- This approval authorizes only Phase 2 implementation; Phase 2 review,
  Phase 3, final verification, commit, push, PR, CI, and merge are separate.
