"""Binder lowering operators."""

from __future__ import annotations
from typing import Any, Mapping
from ..ast_nodes import OpBin, OpCall, OpExpr, OpIdentity, OpIndexed, OpLit, OpPauli, OpVar
from ..kernel_literals import RELATIONAL as _GUARD_OPERATORS
from .bounds import _Context
from .indices import _resolve_index, _resolve_bound_index


def _fold_operator_terms(
    terms: list[OpExpr], kind: str, span: Any, acting_space: int | None = None
) -> OpExpr:
    # LISS-0226: nested empty `Sigma` contributes additive zero, not an
    # undetermined OpIdentity sibling inside a non-empty outer sum.
    if kind == "Sigma":
        terms = [
            term
            for term in terms
            if not (isinstance(term, OpIdentity) and term.kind == "Sigma")
        ]
    if not terms:
        return OpIdentity(kind=kind, acting_space=acting_space, span=span)
    result = terms[0]
    operator = "+" if kind == "Sigma" else "*"
    for term in terms[1:]:
        result = OpBin(op=operator, lhs=result, rhs=term, span=span)
    return result


def _contains_second_quantized(expr: OpExpr) -> bool:
    if isinstance(expr, OpIndexed):
        return isinstance(expr.base, OpVar) and expr.base.name in {"create", "annihilate"}
    if isinstance(expr, OpBin):
        return _contains_second_quantized(expr.lhs) or _contains_second_quantized(expr.rhs)
    # LISS-0370: a call wrapping a second-quantized atom (e.g.
    # adjoint(create[i])) must still route through the Jordan-Wigner
    # binder-lowering path, mirroring the existing OpBin recursion.
    if isinstance(expr, OpCall):
        return any(_contains_second_quantized(arg) for arg in expr.args)
    return False


def _contains_pauli(expr: OpExpr) -> bool:
    if isinstance(expr, OpPauli):
        return True
    if isinstance(expr, OpIndexed):
        return _contains_pauli(expr.base)
    if isinstance(expr, OpBin):
        return _contains_pauli(expr.lhs) or _contains_pauli(expr.rhs)
    return False


def _substitute_indices(expr: OpExpr, bindings: Mapping[str, int]) -> OpExpr:
    if isinstance(expr, OpIndexed):
        index = _resolve_bound_index(expr.index, bindings)
        if index is None:
            raise ValueError("indexed operator requires a static binder index")
        return OpIndexed(
            base=expr.base,
            index=OpLit(value=index, span=expr.index.span),
            span=expr.span,
        )
    if isinstance(expr, OpBin):
        return OpBin(
            op=expr.op,
            lhs=_substitute_indices(expr.lhs, bindings),
            rhs=_substitute_indices(expr.rhs, bindings),
            span=expr.span,
        )
    # LISS-0370: a call wrapping an indexed atom (e.g. adjoint(create[i]))
    # must have its binder index substituted too, mirroring OpBin.
    if isinstance(expr, OpCall):
        return OpCall(
            name=expr.name,
            args=[_substitute_indices(arg, bindings) for arg in expr.args],
            span=expr.span,
        )
    return expr


def _static_value(expr: OpExpr, context: _Context) -> int:
    # LISS-0373: defer to the already-general `_resolve_index` (which
    # also resolves `next(...)`/`wrap(...)` index accessors) instead of
    # the narrower `_resolve_bound_index`, so a `where` guard accepts
    # the same index-accessor shapes an indexed operator body already
    # does (e.g. `Z[next(i)]`).
    value = _resolve_index(expr, context)
    if value is None:
        raise ValueError("where guard must use static binder indices")
    return value


def _guard_matches(guard: OpExpr | None, context: _Context) -> bool:
    if guard is None:
        return True
    if isinstance(guard, OpBin) and guard.op == "||":
        return _guard_matches(guard.lhs, context) or _guard_matches(
            guard.rhs, context
        )
    if isinstance(guard, OpBin) and guard.op == "&&":
        return _guard_matches(guard.lhs, context) and _guard_matches(
            guard.rhs, context
        )
    if not isinstance(guard, OpBin) or guard.op not in _GUARD_OPERATORS:
        raise ValueError("unsupported where guard")
    lhs = _static_value(guard.lhs, context)
    rhs = _static_value(guard.rhs, context)
    return {
        "<": lhs < rhs,
        "<=": lhs <= rhs,
        ">": lhs > rhs,
        ">=": lhs >= rhs,
        "==": lhs == rhs,
        "!=": lhs != rhs,
    }[guard.op]
