# LISS-0596 owner-split Phase 0 amendment — operator binding seam

## Design intake

[DESIGN CHECK]
- Evidence: the 24 inherited LISS-0590 O03/O04 failures show established
  consumers patch `compiler.staqex.typechecking.operators.Ty` and assert that
  `_operator_index_type` resolves that module global at call time. Moving this
  method's unchanged body to `operator_domains.py` breaks that observable
  injection seam, even though the public facade path stays callable.
- Boundary decision: retain the single method `_operator_index_type` in its
  previous module `typechecking/operators.py`; move the other six operator
  domain methods to `typechecking/operator_domains.py`. The method body and AST
  hash remain unchanged. This is an owner-boundary adjustment within the same
  accepted 25-path inventory and 17-path implementation write set.
- Guard correction: extend the LISS-0596 owner test to assert 53 moved methods
  and the one explicit retained owner; extend the inherited LISS-0593 F06
  inventory to include the exact validated LISS-0596 successor path set.
- Scope: no new production path, test behavior requirement, product API,
  technology, or external dependency. Preserve the monkeypatch/callback
  behavior that the accepted LISS-0590 tests already exercise.
- Current phase: Phase 0 amendment review. Phase 2 is paused at the inherited
  regression failures; no further source edits until this amendment and its
  test correction are recorded.
- Requested approval type: AI architecture/owner-boundary decision and Phase 0
  amendment acceptance under the user's task-local refactor-autonomy grant.
- Implementation permission: this note alone authorizes no edits; the follow-on
  Phase 1 correction has a separate exact execution record below.
- Routing: same_context review per runtime routing; limitation acknowledged.
