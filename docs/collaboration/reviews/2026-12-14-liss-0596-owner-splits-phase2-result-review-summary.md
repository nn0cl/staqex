# Review Summary — LISS-0596 53-body owner-split Phase 2 result

## Decision

Phase 2 Green is accepted under the task-local refactor-autonomy grant after
same-context review. All 53 exact method bodies have their single declared new
owner; `_operator_index_type` remains at its previous owner after consumer
verification exposed its module-global `Ty` injection contract. No behavioral
body, public API, diagnostics, or accepted AST hash changed.

## Review findings and disposition

1. **Operator global replacement seam — corrected.** The first inherited run
   showed 24 O03/O04 failures when the moved `_operator_index_type` stopped
   resolving `typechecking.operators.Ty`. The Phase 0 owner amendment retained
   this exact method in `operators.py`. LISS-0590 O03/O04 then passed 84/84;
   the full all-blocking rerun passed.
2. **Successor inventory guard — corrected.** F06 now uses the exact validated
   LISS-0596 25-path successor set. A stale ancestor SHA was synchronized in
   the reviewed guard. F06 and its parent guard passed; the current root run
   passed 3,628/3,628.
3. **New owner import headers — apply in Phase 3.** The new modules inherited
   broad source-module imports, leaving many unused imports (roughly 20–40 per
   owner). Remove only unused imports from the eight new owner modules; preserve
   all method bodies, annotations actually evaluated, context-port imports and
   the explicit `_payload_for_dim`/`_promote` dependencies. Rerun exact structural
   and behavior suites.
4. **Structure budget — follow-on scope required.** New modules are all under
   300 lines. Remaining measurements are: `parser.py` 1,012, `typecheck.py`
   1,135, `parsing/expressions.py` 412, `parsing/scientific.py` 353,
   `parsing/top_level.py` 350, `typechecking/dimensions.py` 309,
   `typechecking/operators.py` 514, and `typechecking/inference.py` 327.
   The two facades remain compatibility-heavy and need a separate design for
   method-surface extraction that preserves class identity, binding and
   overrides. The 309–350 line cohesive grammar/inference owners are retained
   in this batch; `typechecking/operators.py` at 514 and both facades should be
   prioritized in the next Phase 0 amendment. No files above 300 are treated as
   silently compliant.

## Verification evidence

- Tested tree: HEAD `7a8a38c5802e7356f85119e3eca194802e3bfef0`, dirty worktree;
  no commit-SHA evidence.
- Environment: Darwin 27.2.0 arm64; CPython 3.12.6; pytest 9.0.3.
- Focused LISS-0596: `python3.12 -m pytest tests/test_liss_0596_residual_body_split_red.py -q --tb=short` — 113 passed, 0 failed (115.30s).
- Consumer compatibility: LISS-0590 operator behavior 84/84; LISS-0593 F06
  inventory guard 1/1; cold import smoke across 10 facade/new-owner modules
  passed.
- Adjacent LISS-0584/0585/0587/0588/0589: 317/317 (25.90s).
- All blocking: `python3.12 -m pytest tests/ -q --ignore=tests/test_liss_0596_residual_body_split_red.py --tb=short` — 3,628 passed, 0 failed, exit 0 (1,410.66s). The active LISS-0596 structural suite is covered separately above, not waived.
- Spec verification: 161/161, gate PASS.
- Active-Red/document lifecycle, invisible Unicode (2,842 text files),
  compileall, `git diff --check`: passed.
- Earlier comparable failure: 782/807 inherited pass and 25 fail before the
  two corrections; corrected cases now pass in their owner/guard suites and the
  full 3,628 blocking run. An earlier root run was interrupted and is not used
  as completion evidence; the final full run above supersedes it.
- Exclusion: only the active LISS-0596 focused test module is excluded from the
  CI-equivalent root command and is run separately as focused evidence.

## Phase decision

- Phase 1 correction: accepted with reviewed operator seam, successor
  inventory, and inherited hash amendments.
- Current phase: Phase 2 result accepted; Phase 3 Refactor review begins.
- Requested approval type: Phase 3 bounded refactor approval under the grant.
- Implementation permission: yes, remove unused imports only from the eight
  new owner modules listed in the accepted Phase 2 path set. Do not change
  methods, exports, production behavior, tests, fixtures or any other path.
- Post-review: rerun focused, consumer, adjacent and all-blocking tests; then
  final verification remains a separate gate. No commit/push/PR/merge.
- Review isolation: `same_context`, weaker than separate_context; no model
  override is configured.

## Exact measured path state

- `compiler/staqex/parser.py` — `1012 lines; SHA-256 `6a4f1850a93b0bc5220e57e5d4eac91b862f0299db6f02ff6d882c6848ae1bd3`
- `compiler/staqex/typecheck.py` — `1135 lines; SHA-256 `387703b353000b6a5f9fca79e528f3d1913cbd72bf872164364d4829994b945b`
- `compiler/staqex/parsing/expressions.py` — `412 lines; SHA-256 `f02d55a0eddee62488c8c825cd2bce1a4f131d5863b35d204f298562e1429c0a`
- `compiler/staqex/parsing/operators.py` — `269 lines; SHA-256 `8a03ab0261cf247f38184b9a977108ddc7ec709a6d19f67296ada09cb4a02ac8`
- `compiler/staqex/parsing/scientific.py` — `353 lines; SHA-256 `009c5df2f1bf926df0929b3da9d7621d4363515aa47510c692e387e3f31aabe4`
- `compiler/staqex/parsing/top_level.py` — `350 lines; SHA-256 `2e1ca4d08250bda524328ecd6cd5d85bfa57129ff209342fb53f99af637d9cb0`
- `compiler/staqex/parsing/dirac.py` — `101 lines; SHA-256 `8d6aaa832105737a419c2fcf77a14e96d726dab402a8435ff381878f79b6f4b1`
- `compiler/staqex/parsing/evolution.py` — `213 lines; SHA-256 `ef48219dbf86f947c7a2900f9e9ef5353702b9e7194d850351aa97e8dfed1412`
- `compiler/staqex/parsing/operator_domains.py` — `141 lines; SHA-256 `5010e1c4d84eec521129162c3136dc9c6ef1767d67403fe619d067a4a5bcd533`
- `compiler/staqex/parsing/scientific_workflow.py` — `150 lines; SHA-256 `6b78825ca4ef240df93d83ea8d41d26e37038ed525a9fe7dd4ba4a3c40feefea`
- `compiler/staqex/parsing/type_references.py` — `79 lines; SHA-256 `bdeb8b13ec408c255c06441da222a8c5931f88216632d2c73fa226c01eeac6cc`
- `compiler/staqex/typechecking/dimensions.py` — `309 lines; SHA-256 `a90d82e087eef6dbd705da17addea080946b752e7c4c9720015d74aa2ebf0f2a`
- `compiler/staqex/typechecking/operators.py` — `514 lines; SHA-256 `576e9e4587e0274de66f49ef78d0690cef089f4aa767d4ca0a779623176827ff`
- `compiler/staqex/typechecking/inference.py` — `327 lines; SHA-256 `7c02b4a91e21cd2669e40c3eaf868e07264fc79aa0056d2e855568bb3d72d5ed`
- `compiler/staqex/typechecking/array_bindings.py` — `244 lines; SHA-256 `cbd2a8b0b0ac4689a461ebc0da8e1a26633c3030228d95fe6d95cfda961907b1`
- `compiler/staqex/typechecking/operator_domains.py` — `131 lines; SHA-256 `4d554c865e26089fd2ae3f5d98d912966cba0e1addabbf4cee1cd3ef300e86b3`
- `compiler/staqex/typechecking/units.py` — `201 lines; SHA-256 `e90c368225ac127ee535d9387b78e9723de8df4485cce76a2f237dcf3522501a`

## Applied process lessons

- `status-drift`: synchronize Issue/spec/WP/Active-Red together and rerun
  lifecycle checks.
- `internal-refactor-boundary-vs-architecture-gate`: handle these in-scope
  private owner choices under the delegated grant; stop on external contract or
  path/dependency changes.
- `ast-dump-hash-is-interpreter-versioned`: CPython 3.12.6; preserve accepted
  method hashes.
- `shared-global-ownership-needs-structural-oracle`: keep `_payload_for_dim`
  and `_promote` in `inference.py` and verify facade aliases.
- `successor-reader-fallback-must-fail-closed`,
  `phase1-carrier-generator-is-a-real-consumer`, and
  `structural-guard-complete-ownership`: preserve exact predecessor projection,
  actual copied-root consumers, duplicate-owner rejection and the full path
  inventory.
- `operator-module-global-is-a-consumer-seam`: retain module-level monkeypatch
  points when existing tests exercise dynamic replacement through an owner
  module.
