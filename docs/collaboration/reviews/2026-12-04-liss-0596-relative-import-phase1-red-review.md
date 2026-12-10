# LISS-0596 relative-import Phase 1 Red correction review

## Review packet

- **Scope:** Correct C03's accepted exact-AST oracle for only the nine pinned
  relative-import level changes; preserve all other method AST checks.
- **Canonical documents:** [LISS-0596 specification](../../specs/typechecker-parser-residual-body-split.md),
  [Issue](../../issues/LISS-0596-typechecker-parser-residual-body-split.md),
  [WP-0176](../../work-plans/WP-0176-responsibility-split-batch-program.md),
  [Phase 0 amendment](2026-12-04-liss-0596-relative-import-phase0-amendment.md),
  [Phase 1 execution request](2026-12-04-liss-0596-relative-import-phase1-correction-request.md).
- **Changed files:** `tests/test_liss_0596_residual_body_split_red.py`,
  `tests/liss_0596_guard_support.py`,
  `tests/fixtures/liss_0596/baseline.json`; Issue phase/status metadata.
  No production source changed.
- **Findings and dispositions:**
  1. The baseline identifies exactly nine affected methods and pins source,
     destination, original/owner package, relative import level, module,
     imported names, aliases, and source order — **accepted by this review**.
  2. C03 validates the original manifest against immutable source evidence,
     permits only a one-level increase for those exact imports, checks equal
     absolute resolution with `importlib.util.resolve_name`, and normalizes
     only those levels before the original AST hash comparison — **accepted**.
  3. Added positive normalization cases cover all nine methods; a negative
     control rejects an altered import target — **accepted**.
  4. No fixture regeneration, production edit, broad AST normalization, or
     active-Red exclusion change was made — **closed by path/status inspection**.
- **Remaining blockers:** Adjudicator Phase 1 Red acceptance. The expected
  C03 ownership failure remains because `typechecking/calls.py` and
  `typechecking/statements.py` do not exist before implementation. Phase 2 is
  paused and requires renewed implementation approval after acceptance.
- **Verification result:** Focused module: 25 passed, one expected C03 failure.
  Root suite excluding the registered Active-Red module: 3,628 passed. Spec
  verification: 161/161. Active-Red lifecycle and `git diff --check`: passed.
- **Tested SHA/environment:** Base SHA
  `d79fd9cf7eaaf705c5d97d76c2ec1a34657d10d4`; dirty worktree, so evidence is
  provisional and not commit-SHA evidence. Python 3.12.6, macOS 27.2.0,
  arm64. Commands: `python3.12 -m pytest
  tests/test_liss_0596_residual_body_split_red.py -q --tb=short`;
  `python3.12 -m pytest tests/ -q
  --ignore=tests/test_liss_0596_residual_body_split_red.py --tb=short`;
  `python3.12 tests/spec_verification/run_all.py`;
  `python3.12 scripts/check-test-lifecycle.py`.
- **New/resolved failures and exclusions:** Compared with the prior root
  baseline, the root suite remains 3,628 passed / zero failures. The only
  focused failure is the intentionally active C03 Red. The Active-Red module
  is excluded from the root command and run separately; no other exclusions
  were used. No unassessed root cases were reported.
- **Spec-to-change mapping:** C03 exact-owner checks now tolerate only the nine
  accepted import-depth shifts while retaining exact AST equivalence after
  normalization. The added tests exercise the normalized candidate oracle
  without introducing a passing implementation owner, so the expected Red
  remains observable.
- **Consumers and structure:** The root suite exercises inherited consumers;
  the focused tests exercise live `compile_source` and Parser entrypoints.
  This is test-only work, so no source-structure budget or implementation-body
  disposition applies.
- **Review routing:** `same_context` per `runtime-routing.toml`; this is weaker
  than a separate-context review and does not replace Adjudicator acceptance.
  No separate reviewer/model switch was available. No large-change override
  was enabled.
- **Current next approval:** Phase 1 Red hash-oracle correction execution
  approval. After its review/acceptance, Phase 2 must be reapproved.

## Same-context reviewer result

- Re-read the specification amendment, execution request, changed test/support
  files, baseline manifest, review template, and recorded verification output
  from disk.
- No blocking defects found in the bounded correction. The normalizer rejects
  changed level, module, imported name, alias, ordering, or import count; the
  normalized method AST must still match its immutable original hash.
- Recommendation: accept Phase 1 Red. Do not infer Phase 2 permission.
- Lessons applied: preserve predecessor evidence and immutable snapshots;
  constrain projections to exact manifest-pinned successors; keep the
  Active-Red phase synchronized with its Issue.
- **Adjudicator decision:** accepted 2026-12-04 (`Phase 1 Redを受け入れる`).
  This accepted decision covered the relative-import correction only. Later
  Phase 2 verification found that all 195 original AST hash entries disagree
  with the pinned source snapshots, so the Phase 1 hash oracle is reopened for
  a separate bounded correction; see [hash-oracle correction request](2026-12-04-liss-0596-phase1-hash-oracle-correction-request.md).

## Evidence links

- Representative trace: [WP-0176 batch/model trace](../traces/2026-12-04-wp-0176-batch-model-proposal.md).
- Detailed evidence: [test support](../../../tests/liss_0596_guard_support.py),
  [Red tests](../../../tests/test_liss_0596_residual_body_split_red.py),
  [baseline manifest](../../../tests/fixtures/liss_0596/baseline.json).
