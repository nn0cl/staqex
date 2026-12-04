"""Shared AST traversal helpers for static unitarity analysis."""

from __future__ import annotations

from typing import Iterator

from .ast_nodes import (
    Attr, BinOp, Call, Dirac, EvolveExpr, Expr, Inspect, Lambda, Pipe,
    TensorExpr, TupleExpr, UnaryNot, Var, WhenExpr,
)


def _op_name(expr: Call) -> str:
    cal = expr.callee
    if isinstance(cal, Var):
        return cal.name
    if isinstance(cal, Attr):
        return cal.name
    return ""


def _children(expr: Expr) -> Iterator[Expr]:
    if isinstance(expr, BinOp):
        yield expr.lhs
        yield expr.rhs
    elif isinstance(expr, Call):
        yield expr.callee
        yield from expr.args
    elif isinstance(expr, Attr):
        yield expr.obj
    elif isinstance(expr, Dirac):
        yield expr.arg
    elif isinstance(expr, Inspect):
        yield expr.expr
    elif isinstance(expr, UnaryNot):
        yield expr.expr
    elif isinstance(expr, Pipe):
        yield expr.lhs
        yield expr.rhs
    elif isinstance(expr, Lambda):
        yield expr.body
    elif isinstance(expr, TupleExpr):
        yield from expr.items
    elif isinstance(expr, TensorExpr):
        yield expr.left
        yield expr.right
    elif isinstance(expr, WhenExpr):
        yield expr.ctrl
        for arm in expr.arms:
            yield arm.body
    elif isinstance(expr, EvolveExpr):
        yield from expr.seeds
        if expr.duration is not None:
            yield expr.duration
        if expr.hamiltonian is not None:
            yield expr.hamiltonian
        if expr.body is not None:
            for lb in expr.body.lets:
                yield lb.expr
            yield expr.body.result
