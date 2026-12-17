"""Binder lowering indices."""

from __future__ import annotations
from typing import Any, Mapping
from ..ast_nodes import Call, OpBin, OpBinder, OpCall, OpExpr, OpIndexed, OpLit, OpPauli, OpVar
from ..second_quantization import SecondQuantizationMappingError, jordan_wigner_map
from .bounds import _INDEX_ACCESSORS, _INDEX_ACCESS_ERROR, _Context
from .arrays import _peel_indexed, _lookup_tensor


def _resolve_index(expr: OpExpr, context: _Context) -> int | None:
    if isinstance(expr, OpVar) and expr.name in context.bindings:
        return context.bindings[expr.name]
    if isinstance(expr, OpCall) and expr.name in _INDEX_ACCESSORS:
        if len(expr.args) != 1:
            return None
        index = _resolve_index(expr.args[0], context)
        return _resolve_accessor(expr.name, index, context)
    if isinstance(expr, OpLit):
        return int(expr.value)
    return None


def _resolve_accessor(
    name: str, index: int | None, context: _Context
) -> int | None:
    if index is None:
        return None
    if name == "next":
        return index + 1
    if name != "wrap" or context.domain_start is None or context.domain_end is None:
        return None
    width = context.domain_end - context.domain_start + 1
    return context.domain_start + (index + 1 - context.domain_start) % width


def _resolve_bound_index(expr: OpExpr, bindings: Mapping[str, int]) -> int | None:
    if isinstance(expr, OpVar) and expr.name in bindings:
        return bindings[expr.name]
    if isinstance(expr, OpLit):
        return int(expr.value)
    return None


def _lower_metadata_expr(expr: OpExpr, context: _Context) -> Any:
    if isinstance(expr, OpBin):
        return {
            "kind": "Binary",
            "operator": expr.op,
            "left": _lower_metadata_expr(expr.lhs, context),
            "right": _lower_metadata_expr(expr.rhs, context),
        }
    if isinstance(expr, OpIndexed):
        index = _resolve_index(expr.index, context)
        if not isinstance(expr.base, OpPauli):
            return {
                "kind": "Indexed",
                "base": _lower_metadata_expr(expr.base, context),
                "index": (
                    {"kind": "Index", "value": index}
                    if index is not None
                    else {"kind": "Expression"}
                ),
            }
        if index is None:
            raise ValueError(_INDEX_ACCESS_ERROR)
        if index < 0 or (
            context.register_size is not None and index >= context.register_size
        ):
            raise IndexError(index)
        return {"kind": "Pauli", "name": expr.base.kind, "site": index}
    if isinstance(expr, OpLit):
        return {"kind": "Scalar", "value": expr.value}
    if isinstance(expr, OpVar):
        return {"kind": "Reference", "name": expr.name}
    if isinstance(expr, OpCall):
        return {
            "kind": "Call",
            "name": expr.name,
            "args": [_lower_metadata_expr(arg, context) for arg in expr.args],
        }
    if isinstance(expr, OpBinder):
        return {
            "kind": "Binder",
            "binder": expr.kind,
            "variable": expr.variable,
            "body": "symbolic",
        }
    raise ValueError("binder body is outside the accepted Pauli slice")


def _lower_executable_expr(expr: OpExpr, context: _Context) -> OpExpr:
    """Materialize the accepted binder slice as executable Operator AST."""
    from .expansion import _lower_binder_ast

    from .operators import _contains_second_quantized, _contains_pauli, _substitute_indices

    if _contains_second_quantized(expr) and not _contains_pauli(expr):
        substituted = _substitute_indices(expr, context.bindings)
        try:
            mapped, _ = jordan_wigner_map(substituted, span=expr.span)
            return mapped
        except SecondQuantizationMappingError as error:
            raise ValueError(error.message) from error
    if isinstance(expr, OpBin):
        return OpBin(
            op=expr.op,
            lhs=_lower_executable_expr(expr.lhs, context),
            rhs=_lower_executable_expr(expr.rhs, context),
            span=expr.span,
        )
    if isinstance(expr, OpIndexed):
        root, index_exprs = _peel_indexed(expr)
        if isinstance(root, OpVar) and root.name in context.arrays:
            indices: list[int] = []
            for index_expr in index_exprs:
                index = _resolve_index(index_expr, context)
                if index is None:
                    raise ValueError(_INDEX_ACCESS_ERROR)
                indices.append(index)
            try:
                value = _lookup_tensor(context.arrays[root.name], indices)
            except IndexError as error:
                raise IndexError(error.args[0] if error.args else 0) from error
            return OpLit(value=value, span=expr.span)
        index = _resolve_index(expr.index, context)
        if index is None:
            raise ValueError(_INDEX_ACCESS_ERROR)
        if index < 0 or (
            context.register_size is not None and index >= context.register_size
        ):
            raise IndexError(index)
        if isinstance(expr.base, OpPauli):
            return OpPauli(kind=expr.base.kind, site=index, span=expr.base.span)
        raise ValueError("indexed operator is not executable yet")
    if isinstance(expr, OpLit):
        return OpLit(value=expr.value, span=expr.span)
    if isinstance(expr, OpVar):
        return expr
    if isinstance(expr, OpCall):
        raise ValueError("operator helper calls are not executable yet")
    if isinstance(expr, OpBinder):
        return _lower_binder_ast(expr, context)
    raise ValueError("binder body is outside the accepted Pauli slice")
