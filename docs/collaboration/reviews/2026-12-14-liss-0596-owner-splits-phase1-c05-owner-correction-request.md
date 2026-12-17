# LISS-0596 Phase 1 C05 owner correction request

## Design intake

[DESIGN CHECK]
- Scope: repair one accepted structural guard after Phase 2 candidate exposed
  that C05 located `_parse_scientific_body_declarations` only in its previous
  owner, `parsing/scientific.py`, though Phase 0/1 assigns it to
  `parsing/scientific_workflow.py`.
- Evidence: Phase 2 focused run produced 112 pass / one failure at
  `test_c05_scientific_successor_binds_nested_parser_to_the_context_port`.
  The new workflow owner imports the shared `create_nested_parser` port and
  retains the exact method AST; the oracle's fixed old-owner path is stale.
- Change: update `tests/liss_0596_guard_support.py` only so C05 checks each
  exact method in its accepted owner and checks `create_nested_parser as
  Parser` plus its call in both modules.
- Excluded: product code, test IDs/assertions, baseline AST hashes, fixtures,
  other support files, and all unlisted paths.
- Current phase: Phase 1 Red correction; Phase 2 product implementation is
  paused pending correction review/acceptance.
- Approval type: AI delegated Phase 1 correction execution under the user's
  task-local LISS-0596 refactor-autonomy grant.
- Implementation permission: no product implementation in this correction.
- Post-review: focused, inherited, adjacent and lifecycle verification; then
  AI review/acceptance before renewing Phase 2.
- Routing: same-context review per runtime routing; limitation will be stated.
