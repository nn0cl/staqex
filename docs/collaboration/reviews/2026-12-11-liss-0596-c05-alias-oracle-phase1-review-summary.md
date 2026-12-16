# Review Summary — LISS-0596 C05/C10 alias-oracle Phase 1 correction

## Review packet

- Scope: same-context review and AI-delegated Phase 1 Red acceptance under the
  LISS-0596 grant. This review covers only the C05/C10 alias-oracle correction.
- Canonical documents reread: accepted LISS-0596 spec, accepted C05/C10 Phase 0
  amendment, execution request, Phase 2 path packet, Issue/WP grant, current
  handoff, verification policy and runtime routing.
- Corrected paths: `tests/liss_0596_guard_support.py` adds exactly the three
  C10 owner/alias entries; `tests/test_liss_0596_residual_body_split_red.py`
  adds three positive and three alternate-alias rejection controls. Phase
  records reflect the active correction. No production source or baseline
  fixture changed.
- Findings and dispositions:
  - Each allowlisted import resolves to the exact Phase 0 owner and alias.
    Disposition: applied as specified.
  - Each alternate alias is rejected by the existing unapproved-alias guard.
    Disposition: negative controls pass.
  - Existing C10 public-export and object-identity assertions were not edited;
    Phase 1 changes are additive and preserve the nine pre-existing Red nodes.
    Disposition: accepted.
  - All nine request pre-edit hashes matched before edits. Grant/phase record
    changes were then reflected in the request's current digest table.
- Blockers for this Phase 1 correction: none; post-review verification passed.
  Phase 2 remains inactive until the accepted inherited-reader Phase 1
  correction is completed and reviewed. Any required scope expansion returns
  to the Adjudicator.
- Focused verification: `python3.12 -m pytest -q
  tests/test_liss_0596_residual_body_split_red.py` on Python 3.12.6 / pytest
  9.0.3: 67 passed, 9 expected declared Reds, 0 unexpected failures (exit 1
  because this is Red). The nine are C03 owner layout (1), C05 constructor
  contract (4), C07 successor inventory (1), C08 predecessor projection (2),
  and C10 runtime identity (1). All six added C05 positive/negative controls
  pass. Post-review checks on the same dirty HEAD: inherited LISS-0590–0594
  cohort `python3.12 -m pytest -q tests/test_liss_059[0-4]*.py` passed
  807/807 (289.08s); root `python3.12 -m pytest tests/ -q
  --ignore=tests/test_liss_0596_residual_body_split_red.py --tb=short` passed
  3,628/3,628 (640.03s); `python3.12 tests/spec_verification/run_all.py`
  passed 161/161. Active-Red lifecycle, document lifecycle, `git diff
  --check`, and `.agents`/`.claude` skill mirror also pass.
- Environment comparison: an exploratory run under `.venv` Python 3.14.8
  reported 66 passed / 10 failed; the extra failure was the baseline method-AST
  hash oracle. Production source and immutable snapshot SHA-256 values match.
  The required/requested Python 3.12.6 run produced the expected nine Reds.
  Record the 3.14 result as an environment-specific divergence; do not change
  or weaken the oracle. Further multi-version testing is outside this request.
- Tested tree: branch `codex/liss-0596-residual-bodies`, HEAD
  `91f0f7a1268536095ec6f15130004f36201d7709`, dirty; macOS 27.2.1 arm64,
  CPython 3.12.6, pytest 9.0.3. Corrected test SHA-256:
  `88150cb347cee04ed5269796e8e29ef4fa532eda80db6a337ec0a7c96b457009`;
  support SHA-256:
  `3020bef4f9e614a578ea3dfe13c0cd84c0f46d4d9d1d5f5cc763b0d6d0104545`.
  No commit-SHA claim is made.
- No new failures appeared in inherited, root, spec, lifecycle or mirror
  checks. The 807-test inherited cohort differs from the historical 429-case
  cohort by command scope, so those counts are not directly compared. The
  root count matches the previous 3,628 passing baseline. The separate
  template regression suite is not part of this LISS result.
- Spec-to-change mapping: C10 requires the exact three private facade aliases;
  C05 allows only their exact owner/alias pairs. The added controls establish
  both acceptance and rejection. No assertion was weakened, removed, or
  excluded. The immutable baseline fixture is read-only.
- Consumer compatibility / structure: no production consumer or source file
  changed; structural budget is not applicable to this Phase 1 test correction.
- Effective review route: `same_context`, weaker than `separate_context`; the
  reviewer role re-read repository artifacts and deterministic output. Review
  model is unset; implementation route is host.
- Process lessons applied: `acceptance-import-aliases-must-match-oracle`,
  `phase1-carrier-generator-is-a-real-consumer`,
  `phase-approval-path-overlaps-dirty-carriers`, and `red-contract-scope`.
  Exact aliases/owners are pinned, existing carrier projections and controls
  remain, current dirty hashes were captured, and Red counts were separated.
- Decision: **AI-delegated Phase 1 Red accepted on 2026-12-11** under the
  Issue/WP grant. Post-review inherited/root/spec verification passed. This is
  not a human Adjudicator approval and does not authorize product
  implementation. Next, execute the separately specified inherited-reader
  Phase 1 correction under the same Issue grant.

## Evidence links

- Canonical: [LISS-0596 specification](../../specs/typechecker-parser-residual-body-split.md).
- Representative trace: [LISS-0596 handoff](../traces/2026-12-10-liss-0596-phase0-handoff.md).
- Detailed evidence: [Phase 0 amendment](2026-12-11-liss-0596-c05-alias-oracle-amendment.md),
  [Phase 1 request](2026-12-11-liss-0596-c05-alias-oracle-phase1-request.md),
  [refactor-autonomy policy](../refactor-autonomy-policy.md).
