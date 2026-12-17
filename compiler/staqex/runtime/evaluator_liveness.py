"""Evaluator: liveness."""

from __future__ import annotations
from typing import Any
from ..ast_nodes import Call, Expr, Hole, Var
from .joint import Joint
from .evaluation import liveness as _liveness_evaluation


def _is_library_user_call(self, expr: Expr) -> bool:
    """True when `expr` is a Call to a known measure-free library `fn`.

    LISS-0201: Partial formation (`f(…, _)`) is not an executed Call — it
    only captures arguments. Interprocedural Trace-Out must not drop those
    closed-over caller coordinates.
    """
    if not isinstance(expr, Call):
        return False
    if not isinstance(expr.callee, Var):
        return False
    if any(isinstance(a, Hole) for a in expr.args):
        return False
    return expr.callee.name in self.funs


def _main_interproc_trace_eligible(cls, stmts: list[Any]) -> bool:
    """ADR 0158: skip mains with inspect / snapshot (same family as ADR 0140)."""
    return _liveness_evaluation.main_interproc_trace_eligible(stmts)


def _stmts_live_vars(cls, stmts: list[Any]) -> set[str]:
    """Free-var union of subsequent main stmts (thin live-out, ADR 0158)."""
    return _liveness_evaluation.stmts_live_vars(stmts)


def _trace_out_dead_caller_coords(
    self,
    joint: Joint,
    live_out: set[str],
    result_names: list[str],
) -> Joint:
    """ADR 0158: drop caller axes absent from post-Call free-var live-out."""
    return _liveness_evaluation.trace_out_dead_caller_coords(
        joint, live_out, result_names
    )
