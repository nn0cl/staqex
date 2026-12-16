# Scope amendment request — LISS-0596 additional owner modules

## Decision requested

Approve expanding the existing LISS-0596/WP-0176 responsibility inventory to
allow a Phase 0 design for additional exact owner paths below. This does not
approve implementation. Phase 0 acceptance, Phase 1 execution/review, Phase 2,
Phase 3 and final verification remain separate AI-delegated gates under the
existing refactor-only grant.

## Why the amendment is needed

Phase 2 and the required Phase 3 size disposition identify multiple cohesive
responsibilities over the approximate 300-physical-line goal. The current exact
17-path inventory has no unused destination path. The task grant explicitly
requires human approval before adding production paths. Keeping all remaining
logic in the current modules would leave the main cognitive-load objective
unmet; mechanically forcing unrelated responsibilities into existing files
would create poor ownership.

## Proposed bounded path additions

The Phase 0 design will confirm or narrow each candidate before any test edit.
The candidates are exact paths, not a wildcard:

- `compiler/staqex/parsing/dirac.py` — bra/ket, inner/outer product and Dirac
  expression grammar extracted from `parsing/expressions.py`.
- `compiler/staqex/parsing/evolution.py` — evolution and superposition grammar
  extracted from `parsing/expressions.py`.
- `compiler/staqex/parsing/operator_domains.py` — static index endpoints,
  binder domains and set-comprehension grammar extracted from
  `parsing/operators.py`.
- `compiler/staqex/parsing/scientific_workflow.py` — workflow-field parsing and
  related validation extracted from `parsing/scientific.py`.
- `compiler/staqex/parsing/type_references.py` — type-reference and generic
  bound grammar extracted from `parsing/top_level.py`.
- `compiler/staqex/typechecking/array_bindings.py` — float/bool array and
  partial-index binding checks extracted from `typechecking/dimensions.py`.
- `compiler/staqex/typechecking/operator_domains.py` — operator indexing,
  binder-domain and domain validation extracted from
  `typechecking/operators.py`.
- `compiler/staqex/typechecking/units.py` — unit conversion and dimensional
  inference helpers extracted from `typechecking/inference.py`.

Phase 0 must validate that each proposed split has a coherent reason to change,
record exact method and symbol ownership, imports/private consumers, diagnostics
and ordering, and set a disposition for the 1,007-line Parser facade and
1,132-line TypeChecker facade. It may remove a candidate path if evidence shows
that splitting it adds indirection. It may not add an unlisted path without a
new scope amendment.

## Invariants and exclusions

- Preserve runtime behavior, public API/class identity, diagnostics, error
  timing, ordering, imports and dependency direction.
- Retain all existing tests and negative controls. Structural owner oracles may
  be amended only in a reviewed Phase 0/1 correction with behavior and consumer
  coverage preserved.
- Do not remove features, legacy logic or tests as part of this amendment.
- No changes to the upstream `llm-project-template` repository.
- No commit, push, PR or merge authority is requested.

## Current evidence

- Phase 2 focused LISS-0596: 109/109.
- LISS-0584 boundary: 6/6; affected carrier consumers: 6/6.
- Inherited LISS-0590–0594: 807/807; spec: 161/161.
- CI-equivalent root blocking: 3,628/3,628.
- Results were run on dirty worktree HEAD `7a8a38c5802e7356f85119e3eca194802e3bfef0`,
  Darwin 27.2.0 arm64, CPython 3.12.6, pytest 9.0.3. Commit-SHA rerun is still
  required after a final commit.
- Phase 3 review: same-context, weaker than separate-context; no source edits
  made during this review.
