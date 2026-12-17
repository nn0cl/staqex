"""Evaluator: classical."""

from __future__ import annotations
from typing import Any, Callable
from ..ast_nodes import Expr, Lambda, LitBool, LitFloat, LitInt, LitString, SetComprehension
from .evaluation.errors import KernelError
from .evaluation.values import evaluate_value


def _eval_set_comprehension(
    self, expr: "SetComprehension", assign: dict[str, Any]
) -> tuple[Any, ...]:
    """`{ x In D : cond1, cond2, ... }` (LISS-0429) -- enumerates `D`
    (currently only `{0,1}^n`, matching the confirmed target design;
    a bare-range `D` is deliberately out of scope for this Issue),
    keeping only elements where every comma-separated condition
    (implicit conjunction) holds. Reuses `_eval_op_expr_classical`
    for conditions, the same leaf evaluator LISS-0424's classical
    Sigma/Pi/ForAll/Min already use."""
    from ..ast_nodes import SetPowerDomain

    domain = expr.domain
    if not isinstance(domain, SetPowerDomain):
        raise KernelError(
            "Set comprehension domain must be `{0,1}^n` (or a similar "
            "set-power literal) -- a bare-range domain is not yet "
            "supported"
        )
    width_raw = evaluate_value(self, domain.width, assign)
    n = int(width_raw)
    labels = tuple(domain.labels)

    import itertools

    matches: list[Any] = []
    for element in itertools.product(labels, repeat=n):
        local = dict(assign)
        local[expr.variable] = element
        if all(
            bool(self._eval_op_expr_classical(cond, local))
            for cond in expr.conditions
        ):
            matches.append(element)
    return tuple(matches)


def _as_unary_fn(self, fn: Expr) -> Callable[[Any], Any]:
    if isinstance(fn, Lambda):
        param = fn.param

        def f(v: Any) -> Any:
            return evaluate_value(self, fn.body, {param: v})

        return f
    raise KernelError("map/project fn must be a lambda (x -> expr)")


def _as_pred_fn(self, fn: Expr) -> Callable[[Any], bool]:
    f = self._as_unary_fn(fn)

    def p(v: Any) -> bool:
        r = f(v)
        return bool(r)

    return p


def _lit(self, expr: Expr) -> Any:
    if isinstance(expr, LitInt):
        return expr.value
    if isinstance(expr, LitFloat):
        return expr.value
    if isinstance(expr, LitBool):
        return expr.value
    if isinstance(expr, LitString):
        return expr.value
    raise KernelError("not a literal")
