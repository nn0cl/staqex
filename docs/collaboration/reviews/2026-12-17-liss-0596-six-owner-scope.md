# LISS-0596 — six remaining mixed responsibilities

## Review target

Human scope amendment approved for Phase 0 and the bounded inventory below
on `codex/liss-0596-residual-bodies`. Delegated decisions and post-review evidence follow below. Proposal expires at
completion or invalidation of this LISS-0596 batch. Delivery is separate.

## Proposed production boundary under compiler/staqex

| Existing module | Physical lines | Proposed sibling | Responsibility |
|---|---:|---|---|
| parsing/expressions.py | 412 | expression_precedence.py | Pipe through power, preserving precedence and recursion |
| parsing/statements.py | 388 | bindings.py | Type-first, tuple and state bindings, RHS classification |
| parsing/scientific.py | 353 | h1_members.py | Theory members and experiment body, retaining nested parser hooks |
| parsing/top_level.py | 350 | module_headers.py | Package, import paths and module metadata |
| typechecking/inference.py | 327 | pipe_inference.py | Pipe expansion, call construction and errors |
| typechecking/dimensions.py | 309 | local_dimensions.py | Local dimension validation and carrier checks |

The 2,139 lines measure source files before extraction. Keep existing facade
and mixin bindings via explicit re-exports. Keep the 341-line recursive
operator owner together. Check below-target owners for overlap before adding
each sibling. Only create a sibling when the move reduces reading effort.

## Proposed test boundary and decision criteria

Include existing tests/test_liss_0590 through test_liss_0596 Python modules
and tests/liss_0590 through liss_0596 guard support modules only for direct
consumers of these moves, plus tests/fixtures/liss_0596/baseline.json and
docs/testing/active-red-tests.toml. Inventory exact touched paths before Red.
Keep prior fixture bytes and historical hashes. Exercise the 43-path shape,
the exact accepted successor set, missing and extra paths, duplicate owners,
real and generated copied-root readers. Verify source AST under Python 3.12,
relative imports, private callbacks, constructor aliases and injected globals.

Apply the existing human delegation to record Phase 0 acceptance, Red,
test review, Green, Phase 3 and final verification separately. Require
consumer smoke, adjacent regression, focused and full pytest, spec and
lifecycle checks. Stop for expanded paths, weakened coverage, unexplained
failures or observable changes. Include only source organization. WP-0175
repairs and legacy retirement require separate decisions.

## Decision

Human approved the six-owner scope and continued delegation on 2026-12-17.
AI Phase 0 accepted. Preserve _type_first_bind with its mutable vocabulary
and the nested Parser injection in scientific. The six groups have separate
grammar or validation responsibilities. Existing mixins retain import identity.
AI Phase 1 authorized for tests/liss_0596_guard_support.py and tests/
test_liss_0596_residual_body_split_red.py, test_liss_0593_pure_families_red.py,
test_liss_0593_guard_composition_red.py. Preserve the old 43-path roundtrip
and add 49-path checks. No baseline edits.

AI Red review accepted. Four operator controls passed, new live inventory
failed exactly 43 versus 49. Body hashes remain immutable. Negative controls
cover partial and extra files and duplicate definitions. AI Green approved
for the twelve production paths above only, with post-review required.

## Same-context review and final verification

Host implementation, same_context review per runtime-routing.toml, no
large_change override. Reviewed the twelve source paths, four test paths and
unchanged method hashes. AI Phase 2 accepted after Green. No new failures
relative to the 3,750-test predecessor. Consumer smoke includes the 42
0590/0591/0592 consumer cases, old module identity for all 34 functions,
and copied-root checks. Adjacent LISS-0590 through 0594 passed 807/807
(including those 42). LISS-0596 passed 123/123 including the five separately
rerun operator and six-owner controls. Counts are subsets of root pytest.

AI Phase 3 authorized and accepted after rereading the extracted owners.
Each sibling has a distinct grammar or type-checking responsibility.
Original files in table order now have 296, 301, 240, 271, 265, 209 lines.
Sibling counts are 143, 102, 124, 97, 76, 127. Keep statements at 301
to preserve shared vocabulary lookup. Re-exports and imports account for
the increased aggregate size. No further source or test edits needed.

AI final verification accepted for the working tree only. Root cwd,
dirty 7a8a38c5802e7356f85119e3eca194802e3bfef0, Darwin arm64 Python 3.12.6.
python3.12 -m pytest tests/ -q --tb=short --junitxml=/tmp/q596.xml passed
3751/3751 in 1741.71 seconds, zero exclusions. python3.12
tests/spec_verification/run_all.py passed 161/161. Test and document
lifecycle passed. Human subsequently approved local commits and all blocking checks on the resulting SHA. No delivery permission.
