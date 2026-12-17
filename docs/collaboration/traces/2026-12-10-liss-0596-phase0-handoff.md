# LISS-0596 Phase 1 Red carrier-extension handoff

## Current State

- Current phase: inherited-reader Phase 1 Red correction under the
  2026-12-11 LISS-0596 refactor-autonomy grant; C05/C10 correction accepted.
- User request: continue LISS-0596 after accepting the Phase 1 carrier
  extension.
- Scope now authorized: the accepted inherited-reader Phase 1 test/support/
  fixture path set; four pre-existing dirty carrier bytes are protected and
  hash-pinned. Phase 2 is not active until this Red is reviewed and accepted.
- Out of scope: production paths beyond the approved 17-path Phase 2 set,
  unrelated dirty LISS-0593/0594 work, WP-0175 defects, behavior/API changes,
  test weakening, scope expansion, architecture choices, commit, push, PR,
  delivery, and merge.

## Completed

- Decision: the user approved the Phase 1 carrier-test extension. Existing
  LISS-0595 carrier bytes remain independently pinned; the successor candidate
  derives the LISS-0596 projection.
- Verification on dirty HEAD `91f0f7a1268536095ec6f15130004f36201d7709`,
  Python 3.12.6 / macOS 27.2.0 arm64:
  - focused LISS-0596: 61 passed, 9 declared Red failures (C03 1, C05 4, C07
    1, C08 2, C10 1); C09 negative controls pass.
  - inherited LISS-0590–0594 cohort: 429 passed, 0 failed. Comparable
    pre-amendment run: 419 passed / 10 failed.
  - root blocking suite (excluding the intentional LISS-0596 Red module):
    3,628 passed in 629.59 seconds.
  - spec verification: 161/161 passed; `git diff --check` passed.
  - The user separately approved Issue Status/Phase synchronization. Lifecycle
    now passes: `ACTIVE_RED_LIFECYCLE_OK entries=1`.
- Same-context review summary:
  `docs/collaboration/reviews/2026-12-10-liss-0596-phase1-carrier-test-review-summary.md`.
- C05/C10 alias-oracle correction accepted under the grant: focused Red 67
  passed + 9 declared Reds; inherited tests 807/807; root blocking 3,628/3,628;
  spec 161/161. Detailed evidence:
  `docs/collaboration/reviews/2026-12-11-liss-0596-c05-alias-oracle-phase1-review-summary.md`.
- Product source diff is empty. Test candidate hashes: LISS-0595
  `b467e45bb436357d65307637e403759512c4985ee6844f9825f707b874b45cd7`,
  LISS-0596 `20bb8b022cad88c91536e39bc52730b0b1fb04db8d53bdb9798efa04ca56a197`.
- The extension file's initial SHA was recorded as `a62768026943c68bf550721c9085517c4a616bd23357a00da259b1e835f03dde`; its current SHA is
  `f4babe20462fe361975cb78c01365e32f2cb008ac2bdbb93be58b5a0f53aea53`. A
  mechanical reverse reconstruction did not recover the initial digest, so
  exact attribution against the pre-existing dirty bytes remains unverified.

## Changed Files

- Approved Phase 1 test/support paths: LISS-0590/0591/0592/0593/0596 guard
  support, LISS-0593 composition test, LISS-0596 Red test, baseline fixture,
  and 15 declared immutable predecessor snapshots.
- Phase transition metadata: `docs/testing/active-red-tests.toml`.
- Review/process evidence: the Phase 1 carrier-test Review Summary and
  `docs/collaboration/process-lessons-log.md`.
- Product source: unchanged.
- The LISS-0596 Issue Status/Phase fields were synchronized after separate
  user approval; no other Issue content was changed in that synchronization.

## Context Ledger

- Included: accepted Phase 0 predecessor projection, exact test-side carrier
  generators, the affected LISS-0590–0594 consumers, and all declared blocking
  suite evidence.
- Omitted: WP-0175 callback defects, production implementation, and unrelated
  source modules.
- Assumptions: current results are provisional because the worktree is dirty;
  a later commit requires fresh all-blocking verification at that commit SHA.
- Open decisions: Phase 2 implementation is approved but source edits are
  paused before start because the C05 allowlist rejects the three exact C10
  private aliases. A bounded Phase 0 amendment is under Adjudicator review;
  then Phase 1 correction, review/acceptance, and renewed Phase 2 approval are
  required.
- Review isolation: `same_context`, weaker than separate-context.
- Implementation isolation: `host`.
- Requested model identifiers: empty / capability class; no configured review
  model was available.

## Next Safe Action

- Execute the AI-delegated inherited-reader Phase 1 correction; preserve all
  accepted assertions and pre-existing carrier bytes. Review/accept the Red
  result under the grant before any Phase 2 decision.

## Blockers

- Exact byte-for-byte attribution to the dirty extension file's recorded
  starting SHA remains unverified.
