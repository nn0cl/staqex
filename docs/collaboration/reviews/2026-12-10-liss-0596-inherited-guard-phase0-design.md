# LISS-0596 inherited-reader compatibility Phase 0 design

## Decision requested

- Current phase: Phase 0 inherited-guard compatibility investigation.
- Requested approval: accept this bounded Phase 0 amendment design only.
- Approval type: scope / Phase 0 acceptance.
- Implementation allowed: no. Test changes require separate Phase 1 Red execution approval; implementation requires reviewed Red acceptance and renewed Phase 2 approval.
- Post-review required: yes; same-context review, human acceptance, Phase 1 execution/review/acceptance, renewed Phase 2, Phase 3, and final verification remain distinct.
- Existing Phase 2 path set: unchanged. This amendment defines the compatibility tests/projections needed before retrying it.

## Design finding

The Phase 2 source attempt passed the focused LISS-0596 suite (60/60) but failed inherited and root verification. The historic readers preserve earlier LISS-0590–0593 shapes and now encounter additional moved bodies in facades and family modules. LISS-0593's F06 also requires an exact production path inventory and frozen bytes for every earlier production path. Public module capture detects three newly imported module-level method symbols unless the facade binds them privately. One existing source rule uses the substring `from ..typecheck`, which also matches `from ..typechecking.context`; implementation should use an absolute context import so the family remains inward-facing without changing that test.

## Exact production projection covered

The already accepted Phase 2 source set remains authoritative. The live LISS-0596 projection must identify these 17 changed production paths:

- Facades: `compiler/staqex/typecheck.py`, `compiler/staqex/parser.py`.
- TypeChecker owner modules: `compiler/staqex/typechecking/calls.py` (new), `context.py`, `declarations.py`, `dimensions.py`, `evolution.py`, `inference.py`, `operators.py`, `statements.py` (new).
- Parser owner/context modules: `compiler/staqex/parsing/context.py`, `expressions.py`, `operators.py`, `recovery.py`, `scientific.py`, `statements.py`, `top_level.py`.

Every other compiler path remains byte-identical to the accepted base. The two new TypeChecker paths are the only new production paths. Existing owner modules retain exact unique method ownership and only the approved import changes needed for their moved bodies.

## Compatibility rules

1. Store exact predecessor bytes for the 15 existing changed owner/context modules in the LISS-0596 fixture set; keep the two new module paths absent in the predecessor projection.
2. Validate the live LISS-0596 shape before returning predecessor bytes to older readers. The projection must remove only the exact accepted imports/wrappers/moved body additions and preserve rejection of any unrelated source mutation, missing owner, duplicate body, or extra module.
3. Compose projections in predecessor order: LISS-0596 source projection, then the relevant LISS-0590 operator inverse, LISS-0591 primary-parser inverse, LISS-0592 ParseError serialization inverse, and LISS-0593 semantic source projection. Return each predecessor reader's original bytes and historical path inventory unchanged.
4. Add the two exact new production paths to the LISS-0593 F06 successor inventory only for a validated LISS-0596 post-shape. Keep its predecessor `production_paths` result stable.
5. Bind the three non-private moved module method names through private facade aliases: `check_access_bounds`, `parse_module_info`, and `type_of`. Extend the LISS-0596 alias oracle to allow only these exact aliases and the existing constructor-port alias. This preserves the old public module manifest.
6. Import the TypeChecker shared context with `compiler.staqex.typechecking.context` so the existing dependency guard does not mistake the package name for a facade dependency.
7. Preserve existing dirty LISS-0593/0594 worktree edits as separate inputs; do not absorb or rewrite them without their existing authorization and exact carrier evidence.

## Phase 1 Red amendment path set

The proposed exact test/support paths are:

- `tests/liss_0590_guard_support.py`
- `tests/liss_0591_guard_support.py`
- `tests/liss_0592_guard_support.py`
- `tests/liss_0593_guard_support.py`
- `tests/test_liss_0593_pure_families_red.py` (F06 exact successor path projection)
- `tests/liss_0596_guard_support.py`
- `tests/test_liss_0596_residual_body_split_red.py`
- `tests/fixtures/liss_0596/baseline.json`
- 15 new immutable predecessor module snapshots for the existing changed owner/context modules listed above
- one new carrier snapshot for `tests/test_liss_0593_pure_families_red.py`; existing carrier snapshots remain immutable and use exact candidate-byte projections
- `docs/testing/active-red-tests.toml` phase metadata only, synchronized at the separately approved phase transition

No test/guard file outside that set is proposed for editing. The currently dirty LISS-0593/0594 support and test files remain untouched; their present carrier composition is an explicit Phase 1 precondition to recheck.

## Proposed acceptance scenarios

- C07: exact 17-path live successor inventory, with only the two declared new paths added and exact owner-module shape checks.
- C08: each predecessor reader returns its exact old facade/module bytes after the LISS-0596 projection; copied-root pre/post compositions preserve distinct shapes.
- C09: negative controls reject missing/extra production paths, mutated owner method/signature/import, altered historical source bytes, and unapproved carrier bytes without hiding unrelated mutations.
- C10: public module exports and identities remain identical; only the exact three private facade aliases are accepted.
- Existing C01–C06 and all inherited test IDs remain unchanged in meaning and continue to run against real source/copy consumers.

The exact fixture inventory, candidate hashes, and per-reader test node IDs must be frozen in the Phase 1 request after the proposed source snapshots and byte projections are mechanically derived. No test or source edit is authorized by this Phase 0 acceptance.

## Verification gates

After separately approved Phase 1 execution and review: focused LISS-0596, affected LISS-0590–0594 consumers, all inherited consumers, exact source/path projections, public export capture, Active-Red lifecycle, spec verification, and root blocking suite. Report focused and all-blocking separately with tested SHA/worktree state, Python/platform, failures and exclusions. Any later commit requires all blocking checks rerun at that exact commit SHA.

## Decision

- [x] Accepted — Phase 0 design only; user replied “続けて” to the design acceptance request on 2026-12-10.
- [ ] Needs revision
- [ ] Rejected

This acceptance authorizes no Phase 1 edits or execution. The separate Phase 1
Red approval request is recorded in
[`2026-12-10-liss-0596-inherited-guard-phase1-red-request.md`](2026-12-10-liss-0596-inherited-guard-phase1-red-request.md).
