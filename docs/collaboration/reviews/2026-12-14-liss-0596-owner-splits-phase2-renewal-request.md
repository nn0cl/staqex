# LISS-0596 owner-split add-on — Phase 2 renewal review request

## Design intake

[DESIGN CHECK]
- Scope: complete the accepted 53 method moves into the eight exact owner
  modules, retaining `_operator_index_type` at its original module-global
  injection seam. Preserve all 195 exact AST hashes and the full compatibility
  contract.
- Evidence: Phase 1 correction accepted; focused 113/113, O03/O04 84/84 and
  F06 1/1 passed. The earlier inherited failures and their cause/resolution are
  recorded in the Phase 1 correction Review Summary.
- Write set: same exact 17 production paths in the prior reviewed Phase 2
  request. No additional production path or test/fixture change is authorized.
- Current phase: Phase 2 Green verification and result review.
- Requested approval type: AI renewal of implementation approval under the
  task-local LISS-0596 refactor-autonomy grant.
- Implementation permission: yes, the same 17 paths only; no behavior change.
- Post-review: rerun focused/inherited/adjacent/all-blocking and result review,
  then Phase 3 refactor review and final verification as separate gates. No
  delivery operation is included.
- Routing: same_context review per `runtime-routing.toml`; limitation recorded.
- Corrected Phase 1 artifact hashes:
- `tests/test_liss_0596_residual_body_split_red.py` — `ab13fbcd2715e26473e90a25f66bf9ec613579578c39b9f1883f98497ee5dec0`
- `tests/liss_0596_guard_support.py` — `49ccb737a3bc607d6a33ab04c0a21ff2ae534f6194a7a64eaf4778696f087c98`
- `tests/fixtures/liss_0596/baseline.json` — `a36f17558c5f2e0e50e0cd34c397e0afe67007153b04f2307e1f5f51ef967514`
- `tests/test_liss_0593_pure_families_red.py` — `c3fbf5867cfb8055b840952ffad29527cbe3c9b2a8a8a9c53c489d5f28522c2c`
