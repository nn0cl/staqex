# LISS-0596 owner-split add-on — Phase 2 Green review request

## Design intake

[DESIGN CHECK]
- Scope and expected behavior: move the accepted 54 method bodies into the
  eight Phase 0/1 owners; preserve their 195-member accepted AST/signature
  inventory, existing facade binding behavior, public/private consumers,
  diagnostics, ordering and runtime semantics.
- Specifications and files inspected: accepted 2026-12-14 Phase 0 design and
  review, Phase 1 execution/correction summaries, exact owner inventory,
  facade assignments/imports, context protocols, source modules, current Issue,
  spec, WP, Active-Red manifest and verification policy.
- Component boundaries and candidates: eight sibling parser/typechecker owner
  modules; public `Parser`/`TypeChecker` remain the compatibility facades.
- Constraints: exactly the 25 successor production paths in the accepted
  baseline; implementation write set is the 17 paths enumerated below. No
  behavior/API/diagnostic/spec/technology/dependency changes. Keep
  `_payload_for_dim` and `_promote` in `typechecking/inference.py`.
- Decisions/ambiguities: preserve the exact 54 method ASTs; facade imports
  remain the only binding surface. Any discovered dependency requiring an
  unlisted production path stops implementation and triggers scope review.
- Context: current LISS-0596 Phase 1 acceptance, Phase 0 design, process
  lessons (complete old/new owner uniqueness, fail-closed successor readers,
  pinned CPython AST hashes, status synchronization). Unrelated dirty files
  remain untouched.
- Routing: implementation `host`, review `same_context` per runtime routing;
  this is an in-session review and carries that limitation.
- Evidence contract: rerun exact AST/owner/path guards; focused Parser and
  TypeChecker consumer checks; inherited and adjacent suites; lifecycle/spec,
  import/cycle, source-size and all-blocking verification.

## Approval record

- Human grant: task-local LISS-0596 behavior-preserving refactor autonomy,
  including AI decisions at in-scope phase gates; delivery operations remain
  outside scope.
- Current phase: Phase 2 Green review, after accepted Phase 1 Red.
- Requested approval type: AI implementation approval under that grant.
- Implementation permission: yes, only after this same-context review, for the
  exact 17 mutable production paths below.
- Post-review requirement: independent Phase 2 result review/acceptance,
  Phase 3 refactor review, and final all-blocking verification are separate
  delegated gates. No commit, push, PR, or merge is included.
- Tested tree before implementation: HEAD `7a8a38c5802e7356f85119e3eca194802e3bfef0` with a dirty worktree.
- Phase 1 expected Reds: C03 exact owner map, R01 exact 25-path inventory,
  R03 one exact owner for 54 bodies, and C07 exact changed-path projection;
  these remain expected until the implementation.

## Accepted Phase 1 evidence

- Focused test: 109 passed / 4 expected Reds.
- Inherited LISS-0590–0594: 807 passed.
- Adjacent LISS-0584/0585/0587/0588/0589: 317 passed.
- Lifecycle, compileall, invisible Unicode (2,842 text files), and diff checks:
  passed. The exact Phase 1 files are pinned here:
- `tests/test_liss_0596_residual_body_split_red.py` — `8450ae31b64312543980b218f74a18c19418bd12f6f6a19b844fcd607c010601`
- `tests/liss_0596_guard_support.py` — `a12eff91fe0703450c544e8cddec4367e607995bb72c090bb4ffb47c600e1b4c`
- `tests/fixtures/liss_0596/baseline.json` — `7236e82494f339d6e767e4acbc7f6dc765cd9cfbe3c2a82a5ea3f02523dc0fbf`

## Production inventory at review

The accepted 25-path successor inventory is rehashed here. New owners must be
created where marked ABSENT; existing paths must retain their current dirty
worktree bytes until the implementation edits their declared responsibilities.
- `compiler/staqex/typecheck.py`: PRESENT 92e02a6cd66dd5f8a5c6625d860a87cb1bbaf178d488f638e2bf77a467762a74
- `compiler/staqex/parser.py`: PRESENT 1cdedafcf7502a109790b1f6bcee16c72b914255cb54fd19c6da8f62d4bb0dab
- `compiler/staqex/typechecking/context.py`: PRESENT 7c3019c97b3acee459a310a388c77074f5ce88fa274f835ecf27fa492832845e
- `compiler/staqex/typechecking/declarations.py`: PRESENT 5b0e4bb5f4b101dceb975a1c81b54499f4617a892edb445ac17dab92001a1d75
- `compiler/staqex/typechecking/dimensions.py`: PRESENT 23d873b3f000a629b21ea372c1c6bb469a413369f2aa024ec0c226bf58b6ee0d
- `compiler/staqex/typechecking/evolution.py`: PRESENT 740dc1c7e7efbc46259f309350505492a79b6e1757f863787de8f0d379d36f68
- `compiler/staqex/typechecking/inference.py`: PRESENT 3ab3a8454ce97692d246f20f07465b3796619b310b520af627cffccdc2b109dc
- `compiler/staqex/typechecking/operators.py`: PRESENT 552821ae43805d0573acb1f5d54dbe560bf0ebb924e7b63e62399983fb882964
- `compiler/staqex/typechecking/calls.py`: PRESENT 98d41302e42fb6d005829e697bfa0baacd23884f7eb762aa5a26d97535e69f71
- `compiler/staqex/typechecking/statements.py`: PRESENT 4aa53d123bec86feb9094e6e11def68f17187ac0603d735942841a321293c5e9
- `compiler/staqex/parsing/context.py`: PRESENT 92f9149090d847cdb6edb4017bf8b35f5072f00b3a2fb69c06d8dd9bc155d77b
- `compiler/staqex/parsing/expressions.py`: PRESENT 36b3a48275998a174e73c597d51fec62c3284c46f7cf0662bda2d00fb1b01962
- `compiler/staqex/parsing/operators.py`: PRESENT 599ca202a0b603886bc795026c9fa98fadc29ea486d12a720054f3354b569204
- `compiler/staqex/parsing/recovery.py`: PRESENT 58c6aef5e6af4a3b130e76abc594fea4d173270929e484521ed03d12c0da5eee
- `compiler/staqex/parsing/scientific.py`: PRESENT 8d09e123c546d3a4c617e56e8d43d09635cda95d3094783e5a2b1ef84c13ee8a
- `compiler/staqex/parsing/statements.py`: PRESENT 09604e2443ce6f2ac3707366d3f19b3880402d88b88130c7ab755fefb7b1f307
- `compiler/staqex/parsing/top_level.py`: PRESENT 98abcd9983c7963e4e0b3e3cdad7a2093ed5814577984bff11c81a9723d52d93
- `compiler/staqex/parsing/dirac.py`: ABSENT
- `compiler/staqex/parsing/evolution.py`: ABSENT
- `compiler/staqex/parsing/operator_domains.py`: ABSENT
- `compiler/staqex/parsing/scientific_workflow.py`: ABSENT
- `compiler/staqex/parsing/type_references.py`: ABSENT
- `compiler/staqex/typechecking/array_bindings.py`: ABSENT
- `compiler/staqex/typechecking/operator_domains.py`: ABSENT
- `compiler/staqex/typechecking/units.py`: ABSENT

## Exact implementation write set (17 paths)

- `compiler/staqex/parser.py` — `1cdedafcf7502a109790b1f6bcee16c72b914255cb54fd19c6da8f62d4bb0dab`
- `compiler/staqex/typecheck.py` — `92e02a6cd66dd5f8a5c6625d860a87cb1bbaf178d488f638e2bf77a467762a74`
- `compiler/staqex/parsing/expressions.py` — `36b3a48275998a174e73c597d51fec62c3284c46f7cf0662bda2d00fb1b01962`
- `compiler/staqex/parsing/operators.py` — `599ca202a0b603886bc795026c9fa98fadc29ea486d12a720054f3354b569204`
- `compiler/staqex/parsing/scientific.py` — `8d09e123c546d3a4c617e56e8d43d09635cda95d3094783e5a2b1ef84c13ee8a`
- `compiler/staqex/parsing/top_level.py` — `98abcd9983c7963e4e0b3e3cdad7a2093ed5814577984bff11c81a9723d52d93`
- `compiler/staqex/parsing/dirac.py` — `ABSENT`
- `compiler/staqex/parsing/evolution.py` — `ABSENT`
- `compiler/staqex/parsing/operator_domains.py` — `ABSENT`
- `compiler/staqex/parsing/scientific_workflow.py` — `ABSENT`
- `compiler/staqex/parsing/type_references.py` — `ABSENT`
- `compiler/staqex/typechecking/dimensions.py` — `23d873b3f000a629b21ea372c1c6bb469a413369f2aa024ec0c226bf58b6ee0d`
- `compiler/staqex/typechecking/operators.py` — `552821ae43805d0573acb1f5d54dbe560bf0ebb924e7b63e62399983fb882964`
- `compiler/staqex/typechecking/inference.py` — `3ab3a8454ce97692d246f20f07465b3796619b310b520af627cffccdc2b109dc`
- `compiler/staqex/typechecking/array_bindings.py` — `ABSENT`
- `compiler/staqex/typechecking/operator_domains.py` — `ABSENT`
- `compiler/staqex/typechecking/units.py` — `ABSENT`

The remaining eight paths in the production inventory are read-only during
Phase 2. Every Phase 1 test/support/fixture and historical carrier is also
read-only. Move only the 54 accepted definitions, update only their facade
imports/aliases, and avoid regenerating any AST hash. Reuse existing contexts;
no new global state, compatibility behavior, external dependency or import
cycle. If import binding identity, runtime behavior, a guard invariant, or an
out-of-scope path is implicated, stop and record the finding.

## Verification gates

1. Focused LISS-0596 has zero failures after implementation and exact owner /
   signature/decorator/docstring/AST checks pass for all 195 methods.
2. Existing facade aliases, private hooks, callbacks, override behavior,
   nested-parser construction and diagnostics pass consumer smoke.
3. Inherited 807 and adjacent 317 cohorts pass; spec and lifecycle checks pass.
4. Import-cycle/cold-import checks and source line-count dispositions are
   recorded for implementation owners and facades; files over 300 lines receive
   a responsibility-based explanation.
5. Run the repository all-blocking command with exclusions taken from the
   manifest. Report focused and all-blocking results separately. Final
   commit-SHA verification remains required after any later commit.

## Review decision

This packet is reviewed in the same context because routing specifies
`same_context`. The review must record the exact allowed paths, the Phase 1
hashes above, and whether the bounded implementation can proceed. Human
approval is separate from test/CI success; this step is the AI-delegated
in-scope decision only.
