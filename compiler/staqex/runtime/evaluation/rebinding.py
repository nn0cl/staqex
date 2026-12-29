"""Rebinding a live name keeps the old value unless nothing is lost (LISS-0614).

Writing a new value over a coordinate discards the old one, so the discard rule
of ADR 0234 applies first. A value computed from the old one in a way that can
be undone on the current support, such as ``x = x + 1``, replaces it in place.
"""

from __future__ import annotations

from collections.abc import Callable

from ...ast_nodes import Attr, BinOp, Call, Dirac, Expr, UnitConvert, Var, WhenExpr
from ...stdlib import math_ops
from ..environment import next_environment_name
from ..joint import Joint, World
from .context import EvaluatorContext
from .errors import KernelError
from .liveness import expr_free_vars, joint_coord_names
from .wire_moves import binds_projection

_PROBE = "__rebind_probe"


def prepare_rebinding(
    context: EvaluatorContext,
    joint: Joint,
    name: str,
    expr: Expr,
    bind: Callable[..., Joint],
) -> Joint:
    """Make it safe for ``expr`` to write ``name``.

    A value that does not read ``name`` discards the old one now. An update that
    cannot be undone keeps the old value as environment. Other forms that read
    ``name``, such as gates, handle their own operand.
    """
    if name.startswith("__") or name not in joint_coord_names(joint):
        return joint
    if name not in expr_free_vars(expr):
        return joint.trace_out(name)
    if not _computes_a_value(context, expr) or _is_reversible(context, joint, name, expr, bind):
        return joint
    return _keep_old_value(joint, name)


def _computes_a_value(context: EvaluatorContext, expr: Expr) -> bool:
    """True for forms that compute a classical function of each row."""
    if binds_projection(expr):
        return False
    if isinstance(expr, Call):
        callee = expr.callee
        if isinstance(callee, Attr):
            return callee.name == "map" or math_ops.known_math_op(callee.name)
        if not isinstance(callee, Var) or callee.name in context._function_environment():
            return False  # A user function takes over its argument itself.
        return callee.name == "map" or math_ops.known_math_op(callee.name)
    return isinstance(expr, (Var, BinOp, Attr, UnitConvert, Dirac, WhenExpr))


def _is_reversible(
    context: EvaluatorContext,
    joint: Joint,
    name: str,
    expr: Expr,
    bind: Callable[..., Joint],
) -> bool:
    """True when, with the other coordinates fixed, old values stay distinct."""
    probe = _probe_joint(joint, name)
    try:
        written = bind(context, probe, _PROBE, expr)
    except (KernelError, ArithmeticError, TypeError, ValueError):
        return False
    images = {
        (_key(w.assign, name, _PROBE), repr(w.assign[_PROBE])) for w in written.worlds
    }
    return len(written.worlds) == len(images) == len(probe.worlds)


def _probe_joint(joint: Joint, name: str) -> Joint:
    """One row for each value of ``name`` with each assignment of the others.

    Using every combination, not only the rows on the support, keeps a value
    that merely copies another coordinate from being mistaken for an update.
    """
    rows = [w.assign for w in joint.worlds if name in w.assign]
    values = list(dict.fromkeys(row[name] for row in rows))
    others = {
        _key(row, name): {k: v for k, v in row.items() if k != name} for row in rows
    }
    return Joint(
        worlds=[
            World(assign={**rest, name: value}, amp=1.0 + 0j)
            for rest in others.values()
            for value in values
        ]
    )


def _key(row: dict, *without: str) -> str:
    return repr(sorted((k, v) for k, v in row.items() if k not in without))


def _keep_old_value(joint: Joint, name: str) -> Joint:
    hidden = next_environment_name(joint.worlds)
    return Joint(
        worlds=[
            World(
                assign={**w.assign, hidden: w.assign[name]},
                amp=w.amp,
                coord_phase=dict(w.coord_phase),
            )
            for w in joint.worlds
            if name in w.assign
        ]
    )
