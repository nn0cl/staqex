# LISS-0596 inherited-consumer Phase 1 Red execution request

## Review target

- Artifact: accepted LISS-0596 specification and the 2026-12-13 inherited-consumer Phase 0 amendment.
- Current phase: Phase 1 Red correction design; the Phase 2 candidate remains unaccepted because inherited verification failed.
- Requested approval: AI-delegated Phase 1 Red execution under the human LISS-0596 refactor-only grant.
- Approval type: phase.
- Approved scope: only the 15 test/support files and lifecycle records listed below on `codex/liss-0596-residual-bodies`.
- Implementation allowed: no production implementation. Test and test-support corrections only.
- Post-review required: yes. Same-context review and Phase 1 acceptance are required before renewed Phase 2. Stop if the public facade `Ty` monkeypatch is found to be a supported compatibility contract or any assertion/fixture must be weakened.
- Refactor autonomy grant: human LISS-0596 grant; the user accepted the exact bounded scope/Phase 0 amendment on 2026-12-13. Production remains limited to the original 17 paths; this correction adds only the separately accepted test/support path inventory.

## Exact pre-edit artifact hashes

The reviewer must confirm these hashes immediately before editing. A mismatch invalidates this execution request.

| Path | SHA-256 |
|---|---|
| `tests/liss_0590_guard_support.py` | `f5707973bd683a05c95960bb18918509a152c16255136f8d7bab478e5d91861b` |
| `tests/test_liss_0590_operator_behavior_red.py` | `b32dae02ae0dac82f5402e1c861a44055fe4b04db0fcf00698305af00abde5f3` |
| `tests/test_liss_0590_operator_guard_migration_red.py` | `7c7f57a747b7d93a6ae15e2269a905c85f5bedf6953d167c6b6414ac8403026f` |
| `tests/test_liss_0590_operator_ownership_red.py` | `9e2d146750aa8217e876ccb0fbdadd382fc4d63e40a3997eae97a4e3866eabff` |
| `tests/liss_0591_guard_support.py` | `20bb8b022cad88c91536e39bc52730b0b1fb04db8d53bdb9798efa04ca56a197` |
| `tests/test_liss_0591_guard_migration_red.py` | `6994f0f3e70b6a88b5f90b795cb93366dce9eb93693809f85e6cebd256a4a606` |
| `tests/test_liss_0591_ownership_red.py` | `04d967380221caad8b83894ec5c05cd53317ce7339036129a1952f3bfc559eec` |
| `tests/liss_0592_guard_support.py` | `17151693f245430d703c4bb0c87584558e529e6fa86ebf3e25d21d393c997446` |
| `tests/test_liss_0592_boundary_red.py` | `b880602605f754675cdb6cd23aa9c5f8450ea32ad7ac513cc13f0ae3a6cfbf70` |
| `tests/test_liss_0592_guard_migration_red.py` | `4524a168dc8e94d001e115fa116d8793a0cdf72e9e74300764c5798a986f5cea` |
| `tests/liss_0593_guard_support.py` | `1c788a811de94c2019658dab70912d139a263625cdbd4d24253ab902abacfef5` |
| `tests/test_liss_0593_guard_composition_red.py` | `f4babe20462fe361975cb78c01365e32f2cb008ac2bdbb93be58b5a0f53aea53` |
| `tests/test_liss_0593_pure_families_red.py` | `41117e99726b5e0888d96b6f9ba07c2780a0c630eced3d7f0f4c456a459ee320` |
| `tests/liss_0596_guard_support.py` | `77e245e2bc6ac56e4484e5889508fa1135c534e5b20bfa10401fe6072d41e0af` |
| `tests/test_liss_0596_residual_body_split_red.py` | `7b54d5a0d98fe23f5f544771bec219a641ae05a0a0e43e694b9f8d3c8bfc6151` |

## Exact phase-record paths

Only these lifecycle records may be synchronized to this Phase 0 acceptance, Phase 1 correction, and its result:

- `docs/issues/LISS-0596-typechecker-parser-residual-body-split.md`
- `docs/work-plans/WP-0176-responsibility-split-batch-program.md`
- `docs/specs/typechecker-parser-residual-body-split.md`
- `docs/testing/active-red-tests.toml`
- `docs/collaboration/traces/2026-12-12-liss-0596-post-shape-harness-amendment.md`

The execution request and its Review Summary are the two review artifacts for this decision. No other document path is included.

## Correction contract

1. **Owner-binding observations (O03/O04).** Retarget the test instrumentation from `compiler.staqex.typecheck.Ty` to the relocated `compiler.staqex.typechecking.operators.Ty` binding, first asserting both bindings are the same original `Ty` object. Keep the exact object-identity/fresh-construction, exception-instance, call-site, event-order, and state-restoration assertions unchanged. This is only valid because the named runtime contract is the exported `Ty` identity and operator behavior; monkeypatch assignment to an internal facade global is not treated as a public API. If this assumption is challenged by the spec or consumer inventory, stop.
2. **Historical source projection.** Rebuild the temporary predecessor tree with its parent package context, including `compiler/__init__.py`, while retaining the exact 15 immutable source snapshots and removing only the two LISS-0596-only successor modules.
3. **Root classification.** Project only a positively identified LISS-0596 successor. Recognize the known partial copied-root shapes used by LISS-0590–0593 consumers without treating them as malformed full successors. Keep the direct complete-candidate validators strict; missing/extra owner and unrelated-mutation controls must continue to reject.
4. **Reader composition.** Route direct historical operator ownership and frozen-byte checks through LISS-0596 predecessor projection, then apply LISS-0590, LISS-0591, LISS-0592 and LISS-0593 inverses in the accepted order. Do not change frozen snapshots or their intended historical values.
5. **Parser dependency closure.** Correct `copy_parser_dependencies()` so parser-only/predecessor copies do not acquire unitarity successor files from the full live source tree, while the validated post shape retains the exact successor closure. Preserve G05's parser-only/pre/post and mutation assertions.
6. **New direct regression IDs.** Add three tests to the existing LISS-0596 Red module: C11 verifies parent package context survives a predecessor projection; C12 exercises an actual partial consumer root and a complete malformed successor through the real predecessor reader; C13 exercises parser-only/pre/post dependency copies and exact successor closure. Existing G05 remains an independent inherited oracle.

No production path, fixture, baseline hash, accepted assertion, exclusion, node meaning, or blocking suite may be weakened, removed, or rewritten. Existing dirty LISS-0593/0594 worktree data is protected; only the exact listed additive/projection edits are allowed. If candidate-byte evidence requires a fixture, stop and request another amendment.

## Process lessons applied

- Distinguish a validated complete successor from known partial historical roots using explicit shape evidence; retain strict rejection for malformed complete successors.
- Inventory and preserve each copied consumer's actual source closure; keep parser-only, predecessor and successor roots distinct.
- Build predecessor and successor evidence separately, then run the real inherited readers against each shape without rewriting historical snapshots.

## Execution plan and checks

- First add C11–C13 and run only those IDs to record their expected Red against the current support implementation.
- Apply the test/support corrections above without touching product code.
- Run the focused LISS-0596 suite and the entire affected/inherited command `python3.12 -m pytest tests/test_liss_059[0-4]*.py -q`; report new/resolved IDs against the recorded 61-failure baseline.
- Run spec and document/Active-Red lifecycle checks; verify all 15 allowed SHA changes and prove no out-of-scope path changed beyond the separately authorized phase/lifecycle records.
- Do not run the root all-blocking suite before review/acceptance and renewed Phase 2. After those gates, run focused, inherited, adjacent, all-blocking, spec and lifecycle checks separately.
- Record environment, tested HEAD plus dirty state, test IDs, failure comparison, hashes and evidence paths. After any final commit, rerun all blocking suites at that SHA.

## AI-delegated decision

- [x] Phase 1 Red execution approved by the AI under the human LISS-0596 grant on 2026-12-13. Same-context review confirmed the accepted O03/O04 contract is factory-exception timing and state/error behavior; it does not require monkeypatch assignment through the facade module. The exported `typecheck.Ty` identity is asserted before the observer is retargeted. All 15 pre-edit hashes matched. Approval is limited to the exact 15 test/support paths, five lifecycle paths, this request and its Review Summary.
- [ ] Needs revision
- [ ] Rejected

The decision is limited to test/support edits and checks in this request. It does not authorize Phase 2 implementation or renewal, Phase 3, commit, push, PR, CI delivery or merge.

## Delegation clarification (2026-12-13)

The sentence above that excluded Phase 1 acceptance was narrower than the
active human LISS-0596 grant, which delegates in-scope phase decisions to the
AI. The Adjudicator clarified that internal responsibility and private-
interface changes within the approved path inventory are not individual human
approval points. After the required same-context review, the AI may record
Phase 1 acceptance under that grant. Phase 2 renewal remains a separate
AI-delegated decision with its own evidence; this clarification does not expand
paths or authorize delivery.

The AI accepted this Phase 1 correction on 2026-12-13 under the active grant
after same-context review. See the linked [Phase 1 Review Summary](2026-12-13-liss-0596-inherited-consumer-phase1-review-summary.md) for hashes and verification evidence.
