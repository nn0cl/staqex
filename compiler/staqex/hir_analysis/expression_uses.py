"""Hir analysis expression uses."""

from __future__ import annotations
from ..ast_nodes import (
    Attr,
    BinOp,
    Call,
    EvolveExpr,
    Inspect,
    ListExpr,
    Pipe,
    StateBind,
    TensorExpr,
    TupleExpr,
    UnaryNot,
    Var,
    WhenExpr,
    SuperposeExpr,
)
from .linear_state import _LinearUseState, _linear_root


def _mark_linear_var_use(expr: object, state: _LinearUseState) -> None:
    if not isinstance(expr, Var):
        return
    root = _linear_root(expr.name, state.aliases)
    if root in state.introduced or expr.name in state.aliases:
        state.consumed.add(root)


def _expr_children(expr: object) -> tuple[object, ...]:
    """Return child expressions for LINEAR / when walks (LISS-0125).

    ``BinOp`` uses ``lhs``/``rhs``; ``TensorExpr`` uses ``left``/``right``.
    """
    if isinstance(expr, EvolveExpr):
        if not expr.explicit_transform or expr.body is None:
            return tuple(expr.seeds)
        return tuple(expr.seeds) + tuple(let.expr for let in expr.body.lets) + (expr.body.result,)
    if isinstance(expr, (WhenExpr, SuperposeExpr)):
        return (expr.ctrl, *(arm.body for arm in expr.arms))
    if isinstance(expr, Call):
        return tuple(expr.args)
    if isinstance(expr, BinOp):
        return (expr.lhs, expr.rhs)
    if isinstance(expr, TensorExpr):
        return (expr.left, expr.right)
    if isinstance(expr, Pipe):
        return (expr.lhs, expr.rhs)
    if isinstance(expr, Attr):
        return (expr.obj,)
    if isinstance(expr, Inspect):
        return (expr.expr,)
    if isinstance(expr, UnaryNot):
        return (expr.expr,)
    if isinstance(expr, (TupleExpr, ListExpr)):
        return tuple(expr.items)
    return ()


def _mark_all_linear_vars(expr: object, state: _LinearUseState) -> None:
    if isinstance(expr, WhenExpr):
        _consume_when_linear_uses(expr, state)
        return
    if isinstance(expr, Var):
        _mark_linear_var_use(expr, state)
        return
    for child in _expr_children(expr):
        _mark_all_linear_vars(child, state)


def _revive_explicit_evolve_outputs(
    stmt: StateBind, state: _LinearUseState
) -> None:
    """Reopen the linear carriers produced by an explicit Evolve bind.

    The written ``Operator * State`` operand is a move, but Evolve also
    produces the transformed carrier.  For an in-place bind the same root is
    therefore consumed and immediately revived; for renamed outputs a new
    output root is introduced after the input root is consumed.  This mirrors
    the existing in-place transform rule for gate/application calls and keeps
    terminal ``tracing_out`` valid for tuple-valued evolution.
    """
    expr = stmt.expr
    if not isinstance(expr, EvolveExpr) or expr.body is None:
        return
    result = expr.body.result
    if not isinstance(result, BinOp) or result.op != "*":
        return
    operand = result.rhs
    if isinstance(operand, TupleExpr):
        sources = operand.items
    else:
        sources = (operand,)
    if len(sources) != len(stmt.names):
        return
    for output, source in zip(stmt.names, sources):
        if not isinstance(source, Var):
            continue
        root = _linear_root(source.name, state.aliases)
        if output == source.name:
            state.consumed.discard(root)
            state.introduced[output] = stmt.span
            state.aliases[output] = output
            continue
        state.introduced[output] = stmt.span
        state.aliases[output] = output


def _consume_when_linear_uses(expr: object, state: _LinearUseState) -> None:
    """Consume linear roots used as ``when``/``mix`` or ``superpose`` scrutinee
    or arm values (Slice E; LISS-0320 extends this to `SuperposeExpr`)."""
    if isinstance(expr, (WhenExpr, SuperposeExpr)):
        _mark_linear_var_use(expr.ctrl, state)
        for arm in expr.arms:
            _mark_all_linear_vars(arm.body, state)
        return
    for child in _expr_children(expr):
        _consume_when_linear_uses(child, state)


def _consume_inspect_linear_uses(expr: object, state: _LinearUseState) -> None:
    """``inspect(x)`` uses ``x`` for linear lifetime (non-destructive view)."""
    if isinstance(expr, Inspect):
        _mark_all_linear_vars(expr.expr, state)
        return
    for child in _expr_children(expr):
        _consume_inspect_linear_uses(child, state)


def _revive_inplace_linear_rebinds(
    stmt: StateBind,
    state: _LinearUseState,
    move_call_names: frozenset[str],
    *,
    enclosing_bind_ty: str | None,
) -> None:
    """Undo consume for wires rebound by a transforming Call (LISS-0221/0228)."""
    from .binding import _call_moves_linear_args

    expr = stmt.expr
    if not isinstance(expr, Call):
        return
    if not _call_moves_linear_args(
        expr,
        state,
        move_call_names,
        enclosing_bind_ty=enclosing_bind_ty,
        is_bind_rhs=True,
    ):
        return
    wire_names = {
        arg.name for arg in expr.args if isinstance(arg, Var)
    }
    for name in stmt.names:
        if name not in wire_names:
            continue
        root = _linear_root(name, state.aliases)
        state.consumed.discard(root)
        state.introduced[name] = stmt.span
        state.aliases[name] = name
