"""Hir analysis control flow."""

from __future__ import annotations
from dataclasses import field
from ..ast_nodes import Call, MatchStmt, MeasureExpr, ResetStmt, StateBind, Var
from .model import _LINEAR_DUPLICATE_USE
from .linear_state import _LinearUseState, _linear_diag, _linear_root
from .expression_uses import _mark_linear_var_use


def _check_finiteize_continuous_reuse(
    stmt: StateBind, state: _LinearUseState
) -> dict | None:
    """ADR 0204 Decision 5 / LISS-0401: a `Continuous` root may be consumed
    by `finiteize` at most once (`CH-field-fork` deferred). The generic
    Call-argument consumption path (`_mark_linear_var_use`) does not
    detect reuse of an already-consumed root by design -- it only adds to
    a set, silently on duplicates -- so this dedicated check closes that
    gap specifically for `finiteize`'s first argument, mirroring
    `_check_reset_stmt`'s pattern of a small pre-check ahead of the
    generic consumption call.
    """
    expr = stmt.expr
    if not isinstance(expr, Call) or not expr.args:
        return None
    if not isinstance(expr.callee, Var) or expr.callee.name != "finiteize":
        return None
    first = expr.args[0]
    if not isinstance(first, Var):
        return None
    root = _linear_root(first.name, state.aliases)
    if root in state.consumed:
        return _linear_diag(
            _LINEAR_DUPLICATE_USE,
            stmt.span,
            f"`finiteize` reuses already-consumed Continuous root `{root}`",
        )
    return None


def _check_reset_stmt(stmt: ResetStmt, state: _LinearUseState) -> dict | None:
    """LISS-0390 (ADR 0199 Amendment): `reset wire` requires `wire` to
    already be a known local root in this dynamic-lane scope (introduced
    or aliased earlier); resetting an unknown name fails closed. Marking
    consumed (mirroring the Controller-measure treatment) is safe for the
    same reason: this checker does not yet re-inspect consumed roots for
    duplicate use, so a later measure/reset/apply of the same wire is not
    spuriously rejected -- the wire is genuinely usable again (the
    evaluator physically reinitializes it, LISS-0390 Decision 7).

    Extracted (LISS-0394) so the same check applies verbatim whether
    `reset` appears at the top level of a dynamic-lane scope or inside a
    `match` arm of that same scope.
    """
    root = _linear_root(stmt.target, state.aliases)
    if root not in state.introduced and stmt.target not in state.aliases:
        return _linear_diag(
            "DYN_RESET_UNKNOWN_WIRE",
            stmt.span,
            f"reset of unknown wire `{stmt.target}`",
        )
    state.consumed.add(root)
    return None


def _is_controller_measure_stmt(stmt: object) -> bool:
    """LISS-0387 (ADR 0200 Decision 4) shape: `Controller<T> = measure
    wire`. Extracted (LISS-0395) so the same recognition applies verbatim
    whether the bind appears at the top level of a dynamic-lane scope or
    inside a `match` arm of that same scope.
    """
    return (
        isinstance(stmt, StateBind)
        and stmt.ty is not None
        and stmt.ty.name == "Controller"
        and isinstance(stmt.expr, MeasureExpr)
        and isinstance(stmt.expr.expr, Var)
    )


def _consume_controller_measure_wire(stmt: StateBind, state: _LinearUseState) -> None:
    """Marks the measured wire consumed (LISS-0387 Decision 4 rationale:
    the wire is not physically dead -- it may still be gated/applied to
    inside `match` arms -- but nothing later in this pass re-inspects a
    consumed root for duplicate use, so marking it here is safe).
    """
    wire_root = _linear_root(stmt.expr.expr.name, state.aliases)
    state.consumed.add(wire_root)


def _analyze_dynamic_lane_match(stmt: MatchStmt, state: _LinearUseState) -> list[dict]:
    """LISS-0394: check every arm of a dynamic-lane `match` against the
    shared enclosing `state` (arms are mutually-exclusive continuations
    of the same scope, not independent nested scopes -- see this
    function's caller in `_analyze_block` for why a seeded-recursion
    design was rejected).
    """
    diags: list[dict] = []
    for arm in stmt.arms:
        diags.extend(_analyze_dynamic_lane_arm_stmts(arm.body.stmts, state))
    return diags


def _analyze_dynamic_lane_arm_stmts(
    stmts: list[object], state: _LinearUseState
) -> list[dict]:
    """Process one `match` arm's statements against the shared `state`.
    Mirrors exactly the statement kinds
    `evaluator.py::_run_dynamic_arm_body` executes for arm bodies (LISS-0395
    unified that function with the top-level dynamic-qpu-block dispatcher,
    so arm bodies now run the same vocabulary as the block top level, at
    any nesting depth): Controller-measure (LISS-0395, dedicated -- mirrors
    the top-level `_analyze_block` treatment exactly), `ResetStmt`
    (LISS-0390, dedicated), nested `MatchStmt` (recursion). Bare
    `ExprStmt`/`Call` stays untracked here, same as everywhere else in this
    checker. A generic `StateBind` that is *not* Controller-measure-shaped
    is intentionally left unhandled, matching the top-level
    `_analyze_block`'s own scope (this checker does not track arbitrary
    quantum-carrier binds inside dynamic-lane scopes at all, top level
    included).
    """
    diags: list[dict] = []
    for stmt in stmts:
        if _is_controller_measure_stmt(stmt):
            _consume_controller_measure_wire(stmt, state)
            continue
        if isinstance(stmt, ResetStmt):
            diag = _check_reset_stmt(stmt, state)
            if diag is not None:
                diags.append(diag)
            continue
        if isinstance(stmt, MatchStmt):
            diags.extend(_analyze_dynamic_lane_match(stmt, state))
            continue
    return diags
