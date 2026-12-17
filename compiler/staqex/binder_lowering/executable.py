"""Binder lowering executable."""

from __future__ import annotations
from typing import Any, Mapping
from ..ast_nodes import CompilationUnit, OpBin, OpBinder, OpExpr, StateBind
from .bounds import _BINDER_KINDS, _Context, _register_sizes, _register_size, _domain_bounds
from .arrays import _collect_float_arrays
from .expansion import _lower_binder_ast
from .metadata import lower_finite_binders


def lower_finite_binder_operators(
    unit: CompilationUnit,
    *,
    host_arrays: Mapping[str, Any] | None = None,
) -> tuple[dict[str, OpExpr], list[dict[str, Any]]]:
    """Lower accepted finite binders into execution-ready Operator AST values.

    Inspection metadata is produced by ``lower_finite_binders`` separately;
    this function only supplies the executable representation consumed by the
    simulator and QASM lowering paths.
    """
    if unit.main is None:
        return {}, []
    arrays = dict(_collect_float_arrays(unit))
    if host_arrays:
        arrays.update(host_arrays)
    lowered: dict[str, OpExpr] = {}
    diagnostics: list[dict[str, Any]] = []
    for stmt in unit.main.body.stmts:
        if not (
            isinstance(stmt, StateBind)
            and stmt.ty is not None
            and stmt.ty.name == "Operator"
        ):
            continue
        if not _contains_binder(stmt.expr):
            continue
        try:
            lowered[stmt.names[0]] = _lower_operator_expr(
                stmt.expr, unit, arrays=arrays
            )
        except (IndexError, ValueError):
            # qpu_ir_diagnostics is the authoritative validation path; an
            # invalid binder must not replace the original AST here.
            continue
    return lowered, diagnostics


def _lower_operator_expr(
    expr: OpExpr,
    unit: CompilationUnit,
    *,
    arrays: Mapping[str, Any] | None = None,
) -> OpExpr:
    """Recursively lower finite sums while preserving ordinary operators."""
    array_map = arrays or {}
    register_sizes = _register_sizes(unit)
    if not _contains_binder(expr):
        return expr
    if isinstance(expr, OpBinder):
        if expr.kind not in _BINDER_KINDS:
            raise ValueError(f"unsupported binder `{expr.kind}`")
        register_size = _register_size(unit)
        start, end, _descending = _domain_bounds(
            expr.domain, bindings={}, register_sizes=register_sizes
        )
        context = _Context(
            {},
            register_size,
            arrays=array_map,
            register_sizes=register_sizes,
        )
        if end < start or start < 0 or end < 0:
            return _lower_binder_ast(expr, context)
        if register_size is not None and end >= register_size:
            raise IndexError(end)
        return _lower_binder_ast(expr, context)
    if isinstance(expr, OpBin):
        return OpBin(
            op=expr.op,
            lhs=_lower_operator_expr(expr.lhs, unit, arrays=array_map),
            rhs=_lower_operator_expr(expr.rhs, unit, arrays=array_map),
            span=expr.span,
        )
    return expr


def _contains_binder(expr: OpExpr) -> bool:
    if isinstance(expr, OpBinder):
        return True
    if isinstance(expr, OpBin):
        return _contains_binder(expr.lhs) or _contains_binder(expr.rhs)
    return False
