# LISS-0604 AST compatibility decision and handoff

## Current state

Feature Path, codex/liss-0604-legacy-migration at 699ee028. The human
approved Phase 1 and bounded AI decisions through final verification for
eight owners. Phase 2 AST substep blocked by an observable regression.
No Phase 2 acceptance, deletion, commit or delivery. Post-review required.
Review same_context, implementation host, model identifiers empty.

## Completed and verification

CPython 3.12.6 Darwin arm64, repository root. Run python3.12 -m pytest -q
tests/test_liss_0604_legacy_migration.py. Trial 12 pass / 7 pending Reds.
The seven were the other owners. 244 adjacent tests passed in 184.93s
(12:53–12:56 JST) across 0550 secondary core, 0590 and 0591 ownership,
0592 boundary, 0593 pure families and 0596 residual body split.
The old pickle references, representative values, type hints and alias
identity passed. A separate fresh-process comparison caught a gap:

    from compiler.staqex import ast_nodes as public, ast_nodes_legacy as old
    import inspect
    classes = [v for v in vars(public).values()
               if isinstance(v, type) and v.__module__ == old.__name__]
    assert len(classes) == 103
    for cls in classes:
        inspect.getsource(cls)

Baseline 103 successes. Trial 103 OSErrors because the compatibility shim
rewrote __module__ to a file containing imports only. The new test also
pins that name, so it requires reviewed correction. The packaging probe
loads compiler.staqex eagerly and cannot alone prove isolated import order.
Restored production from the verified base after checking trial bytes.
103 successes after restoration, no production diff. Current focused 10 pass /
9 expected failures. Full blocking and final verification not run. External
pickle files and external callers not inspected. No zero-use claim.

## Changed files and decision requested

The six test files and rationale are listed in the [trace](../traces/2026-12-17-liss-0604-legacy-migration.md).
The inventory, issue, WP-0176 and Phase 0 documents remain in the workspace.
Ignore the unrelated template changes and predecessor marker.

Request a bounded scope amendment for AST metadata only. Prefer authentic
defining modules for 103 classes. Retain old and public imports and identity,
old-to-new pickle loading, new round trips, get_type_hints and getsource.
New pickles would name the new modules and may not load on old versions.
If that direction is mandatory, retain the old ownership and defer AST
until a compatible serialization design is accepted. Do not fake source
locations. Before Green, revise M02/M03 and the exact candidate oracle,
test class source lookup by explicit baseline name, reject incorrect aliases
and rerun focused and inherited checks. Renew delegation explicitly. Keep
all eight files until separate human decision.

Decision 2026-12-17: human approved authentic AST owner metadata, old-to-new
compatibility and resumption of the LISS-0604 grant. The above stop is resolved.

## AST amendment results and handoff — 2026-12-17

The provisional shim above was superseded. Public import now uses ast_model.
The compatibility module only re-exports the public types. The recursive sums
and compilation unit are bound in the package after loading the seven families.
All 103 class sources and resolved annotations match the base after normalizing
the approved module names. Identity, fixed old class references, LitInt/Span
sample and new round trips pass. A fresh isolated process denied imports of
ast_nodes_legacy, imported all 125 syntactic AST consumers and round-tripped
103 class objects across protocols 0–5. This is not external-use clearance.
M08 status: retained for old payloads and tests. No deletion requested.

First full run: 14 failures in 0590/0591/0592 temporary copies lacking
ast_model. Reproduced via shared make_shape. Updated only test plumbing,
kept the predecessor digest, added the reviewed digest and a negative test
for overwrites. Rerun 15/15. No prior fixtures edited.

Final AST substep check: 13:27:55–13:56:45 JST, CPython 3.12.6 Darwin arm64,
699ee028 plus 18 byte-matched production/test files in isolated local clone
without the projection marker or template changes. python3.12 -m pytest
tests/ -q --tb=short (exit 1), 3767 passed, 7 failed, 0 skipped, 0 errors.
3752 existing pass including 931 LISS-059x cases. 15/22 focused LISS-0604
pass, only the seven non-AST owner checks remain Red. Spec 161/161, both
lifecycle checks pass. No commit. No final-SHA verification yet.
Production changes: compiler/staqex/ast_nodes.py, ast_nodes_legacy.py,
ast_model/{__init__,atoms,expressions,operators,types,statements,declarations,scientific}.py.
The eight test paths and allowed symbols are recorded in the trace.

## Human scope decision requested before further implementation

All remaining owners expose importable objects whose current qualified names
are embedded in pickle. CPython resolves class source via the recorded module.
Keeping the old module name after moving class definitions would repeat the
AST source lookup failure. For functions a source lookup can use the code
object but recording a new module also changes pickle paths.

| Owner | Classes | Functions |
|---|---:|---:|
| HIR | 5 | 39 |
| Finite binder | 1 | 40 |
| Quantum semantic IR | 33 | 28 |
| Scientific semantic | 0 | 28 |
| QASM lowering | 1 | 27 |
| Pipeline | 1 | 20 |
| Runtime when binding | 0 | 6 |

Request one bounded amendment and renewed delegation for these 229 objects
only. Preserve old and public imports, identity, signatures, annotations,
source lookup, old-to-new pickle loads and new round trips. Permit real
defining-module metadata and corresponding new pickle paths. No guarantee
that older versions can load new pickles. Preserve runtime patch points,
profile subclass identity and historical verification. Require delegated
Red corrections before Green, post-review and full verification. No deletion,
commit, delivery, behavior change or other public change authorized.
