"""Closed-expression probes used by static unitarity checks."""

from __future__ import annotations

from typing import Any

from .ast_nodes import (
    BinOp, Dirac, Expr, Lambda, LitBool, LitFloat, LitInt, LitString,
    UnaryNot, Var, WhenExpr,
)
from .unitarity_ast import _children


def _lambda_is_constant(fn: Expr) -> bool:
    if not isinstance(fn, Lambda):
        return False
    return not _mentions_name(fn.body, fn.param) and _is_closed_value(fn.body)


def _lambda_collapses_bits(fn: Expr) -> bool:
    """True if λ maps qubit labels 0 and 1 to the same closed value."""
    if not isinstance(fn, Lambda):
        return False
    try:
        v0 = _eval_lambda_bit(fn, 0)
        v1 = _eval_lambda_bit(fn, 1)
    except (TypeError, ValueError, ZeroDivisionError, KeyError):
        return False
    return v0 == v1


def _eval_lambda_bit(fn: Lambda, bit: int) -> Any:
    return _eval_closed_arith(fn.body, {fn.param: bit})


def _eval_closed_arith(expr: Expr, env: dict[str, Any]) -> Any:
    """Tiny closed evaluator for map-λ injectivity probes (Int/Float bits)."""
    if isinstance(expr, LitInt):
        return expr.value
    if isinstance(expr, LitFloat):
        return expr.value
    if isinstance(expr, LitBool):
        return expr.value
    if isinstance(expr, LitString):
        return expr.value
    if isinstance(expr, Dirac):
        return _eval_closed_arith(expr.arg, env)
    if isinstance(expr, Var):
        if expr.name not in env:
            raise KeyError(expr.name)
        return env[expr.name]
    if isinstance(expr, UnaryNot):
        return not bool(_eval_closed_arith(expr.expr, env))
    if isinstance(expr, BinOp):
        left_value = _eval_closed_arith(expr.lhs, env)
        right_value = _eval_closed_arith(expr.rhs, env)
        if expr.op == "+":
            return left_value + right_value
        if expr.op == "-":
            return left_value - right_value
        if expr.op == "*":
            return left_value * right_value
        if expr.op == "/":
            return left_value / right_value
        if expr.op == "==":
            return left_value == right_value
        if expr.op == "!=":
            return left_value != right_value
        if expr.op == "<":
            return left_value < right_value
        if expr.op == "<=":
            return left_value <= right_value
        if expr.op == ">":
            return left_value > right_value
        if expr.op == ">=":
            return left_value >= right_value
        raise ValueError(f"unsupported op {expr.op}")
    raise ValueError(f"unsupported expr {type(expr).__name__}")


def _mentions_name(expr: Expr, name: str) -> bool:
    if isinstance(expr, Var):
        return expr.name == name
    return any(_mentions_name(c, name) for c in _children(expr))


def _is_closed_value(expr: Expr) -> bool:
    return isinstance(expr, (LitInt, LitFloat, LitBool, LitString)) or (
        isinstance(expr, Dirac) and _is_closed_value(expr.arg)
    )


def _when_collapses(expr: WhenExpr) -> bool:
    """True if every arm body is the same closed literal (support collapse)."""
    vals: list[Any] = []
    for arm in expr.arms:
        body = arm.body
        if isinstance(body, Dirac):
            body = body.arg
        if not _is_closed_value(body):
            return False
        vals.append(_lit_value(body))
    return len(vals) >= 2 and len(set(vals)) == 1


def _is_numeric_lit(expr: Expr) -> bool:
    return isinstance(expr, (LitInt, LitFloat))


def _lit_value(expr: Expr) -> Any:
    if isinstance(expr, LitInt):
        return expr.value
    if isinstance(expr, LitFloat):
        return expr.value
    if isinstance(expr, LitBool):
        return expr.value
    if isinstance(expr, LitString):
        return expr.value
    if isinstance(expr, Dirac):
        return _lit_value(expr.arg)
    return None
