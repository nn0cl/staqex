"""Observation: eligibility."""

from __future__ import annotations
from ...ast_nodes import Expr, Measure, StateBind
from typing import Any
from ..joint import Joint
from .liveness import expr_free_vars as _expr_free_vars
from .liveness import expr_has_inspect as _expr_has_inspect
from .wire_moves import binds_projection, is_moved_away


def _main_deferred_eligible(stmts: list[Any]) -> bool:
    """ADR 0140: StateBind* + terminal Measure only (no inspect/snapshot/ops)."""
    if not stmts:
        return False
    measure_i: int | None = None
    for i, stmt in enumerate(stmts):
        if isinstance(stmt, Measure):
            if measure_i is not None:
                return False
            measure_i = i
            continue
        if not isinstance(stmt, StateBind):
            return False
        if not _is_deferred_state_bind(stmt):
            return False
    return measure_i is not None and measure_i == len(stmts) - 1


def _is_deferred_state_bind(stmt: StateBind) -> bool:
    if stmt.ty is not None and stmt.ty.name != "State":
        return False
    # ADR 0180: untyped classical/Operator/object binds are not State binds.
    if stmt.ty is None and not stmt.via_state_keyword:
        return False
    # inspect / snapshot force a read boundary (ADR 0030 / 0029).
    if _expr_has_inspect(stmt.expr):
        return False
    # LISS-0614: skipping a projection would leave its source readable.
    if binds_projection(stmt.expr):
        return False
    return True


def _deferred_bind_cone(

    pending: list[StateBind],
    measure_expr: Expr,
    *,
    extra_needed: set[str] | None = None,
) -> set[str]:
    needed = _expr_free_vars(measure_expr)
    if extra_needed:
        needed |= set(extra_needed)
    changed = True
    while changed:
        changed = False
        for bind in pending:
            if needed.intersection(bind.names):
                fv = _expr_free_vars(bind.expr)
                if not fv <= needed:
                    needed |= fv
                    changed = True
    return needed


def _apply_measure_tracing_out(context, joint: Joint, stmt: Measure) -> Joint:
    """ADR 0173: Born partial-trace leftovers before terminal measure."""
    for name in stmt.tracing_out:
        if not is_moved_away(context, joint, name):
            joint = joint.trace_out(name)
    return joint
