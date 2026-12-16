# AI-delegated Phase 1 Red — LISS-0596 class-body split

## Decision

Approved by the AI under the human LISS-0596 refactor-autonomy grant, after
the Adjudicator approved the exact 16 production paths in
[`class-body path-scope request`](2026-12-14-liss-0596-class-body-path-scope-request.md).
This decision authorizes only test/fixture/guard changes that define the Red
contract. It does not authorize production edits.

## Exact Phase 1 write set

Tests, support, and fixture:

- `tests/test_liss_0596_residual_body_split_red.py`
- `tests/liss_0596_guard_support.py`
- `tests/fixtures/liss_0596/baseline.json`
- `tests/fixtures/liss_0596/class-body-source-parser.txt`
- `tests/fixtures/liss_0596/class-body-source-typecheck.txt`
- `tests/test_liss_0593_pure_families_red.py`
- `tests/liss_0593_guard_support.py`
- `tests/test_liss_0593_guard_composition_red.py`

Phase and evidence records:

- `docs/collaboration/reviews/2026-12-14-liss-0596-class-body-phase1-red-execution.md`
- `docs/collaboration/reviews/2026-12-14-liss-0596-class-body-phase1-red-review-summary.md`
- `docs/issues/LISS-0596-typechecker-parser-residual-body-split.md`
- `docs/specs/typechecker-parser-residual-body-split.md`
- `docs/work-plans/WP-0176-responsibility-split-batch-program.md`
- `docs/collaboration/traces/2026-12-04-wp-0176-batch-model-proposal.md`
- `docs/testing/active-red-tests.toml`

Before-edit SHA-256 values were captured for all pre-existing test/support/
fixture paths:

| Path | Before-edit SHA-256 |
|---|---|
| `tests/test_liss_0596_residual_body_split_red.py` | `ab13fbcd2715e26473e90a25f66bf9ec613579578c39b9f1883f98497ee5dec0` |
| `tests/liss_0596_guard_support.py` | `49ccb737a3bc607d6a33ab04c0a21ff2ae534f6194a7a64eaf4778696f087c98` |
| `tests/fixtures/liss_0596/baseline.json` | `a36f17558c5f2e0e50e0cd34c397e0afe67007153b04f2307e1f5f51ef967514` |
| `tests/test_liss_0593_pure_families_red.py` | `c3fbf5867cfb8055b840952ffad29527cbe3c9b2a8a8a9c53c489d5f28522c2c` |
| `tests/liss_0593_guard_support.py` | `e1b9dcb6eebb0750b00c983acc427dddcd6c5b99617010368e1e7b02de16180a` |
| `tests/test_liss_0593_guard_composition_red.py` | `308c2de4c56673f36fc45200d51f05c177868a3bf05bb3b2b26c9552f88e8340` |

## Test intent

- Add exact facade-method-to-mixin ownership and duplicate/missing/extra-owner
  controls for the approved 16 module inventory.
- Characterize facade identity, state, constructor, descriptor, alias,
  subclass/instance override, callback, module-global seams, reflection,
  serialization and real Parser/TypeChecker consumers before implementation.
- Characterize ordered `Parser.parse` and `TypeChecker.check_unit` outcomes,
  diagnostics and error behavior using existing behavior suites plus narrowly
  named additional cases only where a compatibility seam is not already
  covered.
- Extend the synthetic successor builder and historical projection so the
  exact 41 production paths (the accepted 25 plus these 16) are synthesized
  and validated. Preserve the 25-path LISS-0593 historical layer when testing
  its own source/carrier projection; update only its exact later-layer count
  and carrier hashes as needed.
- Keep all current assertions, immutable predecessor bytes, and blocking test
  coverage. Expected Red is limited to the new class-body owner/layout checks;
  incidental collection errors, behavior failures, or unrelated guard failures
  are not accepted as intended Red.

## Phase state

- Current phase: Phase 1 Red execution.
- Requested approval type: AI-delegated Phase 1 decision under the existing
  human grant and exact path scope amendment.
- Implementation allowed: no.
- Post-review requirement: same-context test review, expected-Red comparison,
  consumer/inherited suite verification, and separate Phase 1 acceptance before
  Phase 2 can be considered.
- Test environment target: CPython 3.12.6 / pytest 9.0.3; record actual runtime,
  dirty HEAD, command, exit code and counts when executed.

## Baseline and exclusions

- Base commit: dirty worktree HEAD
  `7a8a38c5802e7356f85119e3eca194802e3bfef0`.
- Prior 53-body result: focused LISS-0596 113/113 and all-blocking
  3,628/3,628, separately recorded as provisional dirty-tree evidence.
- Active-Red exclusion remains limited to the registered
  `tests/test_liss_0596_residual_body_split_red.py`; it is run focused and is
  not waived.
- No production-source change, test deletion, assertion weakening, fixture
  regeneration, architecture/technology selection, commit or delivery is
  authorized by this decision.

## Phase 1 oracle details

- The 206 class-method AST hashes and the `parse` / `check_unit` coordinator
  hashes are derived from the immutable facade snapshots with CPython 3.12.6,
  matching the repository's recorded test environment. The test support
  recomputes and compares them at runtime; candidate mixin bodies may differ
  only by the one-level relative-import adjustment needed for their
  `compiler.staqex.parsing` or `compiler.staqex.typechecking` package. Import
  target, names, aliases, ordering, and the rest of each AST remain exact.
- Phase 1 Red is expected only from the new C09 owner-layout assertion while
  the 16 approved paths are absent. The partial-path negative control and all
  prior accepted C/T/R/F controls must pass.

## Phase 1 correction and verification result

- The first synthetic-consumer attempt exposed an oracle overlap: 193 methods
  appear in both the existing function-owner map and the new mixin-owner map.
  These describe two different layers. The old function owners retain the
  original implementation bodies; the new mixin owners receive the current
  facade forwarding descriptors. Two immutable current-facade snapshots were
  added under the approved fixture directory to pin that second layer.
- The 206 mixin-method AST hashes and coordinator hashes were regenerated
  with CPython 3.12.6. The earlier generation used the host `python3` AST
  format and was rejected. No product source changed.
- The inherited facade-mutation negative control now changes the constructor
  signature, since `type_of` is intentionally among the methods moved behind
  the new mixin boundary. Assertion strength is unchanged.
- Focused command, dirty HEAD `7a8a38c5802e7356f85119e3eca194802e3bfef0`:
  `python3.12 -m pytest -q tests/test_liss_0596_residual_body_split_red.py`;
  115 passed, one expected C09 Red, exit 1, 128.75 seconds.
- Synthetic R02/C08 projection command: 3 passed, exit 0, 70.70 seconds.
- Inherited LISS-0593 command:
  `python3.12 -m pytest -q tests/test_liss_0593_pure_families_red.py tests/test_liss_0593_guard_composition_red.py`;
  338 passed, one stale pinned digest failed, exit 1, 628.57 seconds. The
  updated digest-only integrity control was rerun separately and passed (1/1,
  0.15 seconds). The combined command was not rerun after this correction.
- Spec verification: 161/161 pass. Active-Red lifecycle passes with one
  registered entry. `py_compile` and `git diff --check` pass.
- Environment: Darwin 27.2.0 arm64, CPython 3.12.6, pytest 9.0.3. Worktree
  dirty; no all-blocking root-suite run was performed for this Phase 1 change.
- Phase 1 status remains under same-context review; no implementation has
  been performed or authorized by this execution record.
