"""Binder lowering expansion."""

from __future__ import annotations
from ..ast_nodes import OpBin, OpBinder, OpCall, OpExpr, OpIdentity, OpIndexed
from .bounds import _INDEX_ACCESSORS, _Context, _domain_bounds
from .indices import _lower_executable_expr
from .operators import _fold_operator_terms, _guard_matches


def _binder_values(
    expr: OpBinder, context: _Context, *, apply_guard: bool = True
):
    start, end, descending = _domain_bounds(
        expr.domain,
        bindings=context.bindings,
        register_sizes=context.register_sizes,
    )
    if start < 0 or end < 0:
        raise ValueError("Index endpoint must be non-negative")
    if end < start:
        return
    register_size = context.register_size
    if register_size is not None and end >= register_size:
        raise IndexError(end)
    values = range(start, end + 1)
    if descending:
        values = reversed(list(values))
    for value in values:
        bindings = dict(context.bindings)
        bindings[expr.variable] = value
        binder_context = _Context(
            bindings,
            register_size,
            start,
            end,
            arrays=context.arrays,
            register_sizes=context.register_sizes,
            descending=False,
        )
        if not apply_guard or _guard_matches(expr.guard, binder_context):
            yield binder_context


def _lower_binder_ast(expr: OpBinder, context: _Context) -> OpExpr:
    start, end, _descending = _domain_bounds(
        expr.domain,
        bindings=context.bindings,
        register_sizes=context.register_sizes,
    )
    if start < 0 or end < 0:
        raise ValueError("Index endpoint must be non-negative")
    if end < start:
        return OpIdentity(
            kind=expr.kind,
            acting_space=context.register_size,
            span=expr.span,
        )
    terms = [
        _lower_executable_expr(expr.body, child)
        for child in _binder_values(expr, context)
    ]
    return _fold_operator_terms(
        terms, expr.kind, expr.span, acting_space=context.register_size
    )


def _candidate_count(expr: OpBinder, context: _Context) -> int:
    start, end, _descending = _domain_bounds(
        expr.domain,
        bindings=context.bindings,
        register_sizes=context.register_sizes,
    )
    if end < start or start < 0 or end < 0:
        return 0
    count = end - start + 1
    if isinstance(expr.body, OpBinder):
        child_context = next(
            iter(_binder_values(expr, context, apply_guard=False)), None
        )
        if child_context is None:
            return 0
        inner = _candidate_count(expr.body, child_context)
        return count * inner
    return count


def _retained_leaf_count(expr: OpBinder, context: _Context) -> int:
    total = 0
    for child in _binder_values(expr, context):
        if isinstance(expr.body, OpBinder):
            total += _retained_leaf_count(expr.body, child)
        else:
            total += 1
    return total


def _accessor_names(expr: OpExpr) -> list[str]:
    if isinstance(expr, OpCall):
        names = [expr.name] if expr.name in _INDEX_ACCESSORS else []
        for arg in expr.args:
            names.extend(_accessor_names(arg))
        return names
    if isinstance(expr, OpIndexed):
        return _accessor_names(expr.base) + _accessor_names(expr.index)
    if isinstance(expr, OpBin):
        return _accessor_names(expr.lhs) + _accessor_names(expr.rhs)
    if isinstance(expr, OpBinder):
        return _accessor_names(expr.body)
    return []
