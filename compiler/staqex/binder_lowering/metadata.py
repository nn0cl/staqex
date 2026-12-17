"""Binder lowering metadata."""

from __future__ import annotations
from typing import Any
from ..ast_nodes import CompilationUnit, OpBinder, OpExpr, OpVar, StateBind
from .bounds import (
    MAX_EXPANSION_TERMS,
    _BINDER_KINDS,
    IDENTITY_ACTING_SPACE_UNDETERMINED,
    _Context,
    _diagnostic,
    _register_sizes,
    _register_size,
    operator_declared_space,
    _is_site_free_identity,
    _domain_bounds,
)
from .indices import _lower_metadata_expr
from .expansion import _binder_values, _candidate_count, _retained_leaf_count, _accessor_names


def _operator_metadata(
    name: str, expr: OpExpr, unit: CompilationUnit
) -> tuple[dict[str, Any] | None, list[dict[str, Any]]]:
    if not isinstance(expr, OpBinder):
        return None, []
    if expr.kind not in _BINDER_KINDS:
        return None, []
    # Named semantic domains (e.g. Dimension sites) are not Index lowering.
    if isinstance(expr.domain, OpVar):
        return None, []
    register_sizes = _register_sizes(unit)
    register_size = _register_size(unit)
    try:
        start, end, _descending = _domain_bounds(
            expr.domain, bindings={}, register_sizes=register_sizes
        )
    except ValueError as error:
        return None, [
            _diagnostic(
                "BINDER_DOMAIN_ERROR",
                expr,
                str(error) or "binder domain is not a finite Index",
            )
        ]
    if start < 0 or end < 0:
        return None, [
            _diagnostic(
                "BINDER_DOMAIN_ERROR",
                expr,
                "Index endpoint must be non-negative",
            )
        ]
    if end < start:
        domain = {"start": start, "end": end, "inclusive": True}
        return (
            {
                "operator": name,
                "domain": domain,
                "expanded_terms": 0,
                "resource_check": "passed",
                "operator_tree": {"kind": "Identity", "identity": expr.kind},
                "provenance": {
                    "source_span": {"line": expr.span.line, "col": expr.span.col},
                    "binder_variable": expr.variable,
                    "domain": domain,
                    "expanded_terms": 0,
                    "retained_terms": 0,
                    "identity": expr.kind,
                    "resource_check": "passed",
                },
            },
            [],
        )
    context = _Context({}, register_size, register_sizes=register_sizes)
    count = _candidate_count(expr, context)
    if count > MAX_EXPANSION_TERMS:
        return None, [
            _diagnostic(
                "BINDER_RESOURCE_ERROR",
                expr,
                "finite binder expansion exceeds the Kernel resource budget",
            )
        ]
    if register_size is not None and end >= register_size:
        return None, [
            _diagnostic(
                "BINDER_DOMAIN_ERROR",
                expr,
                "inclusive binder range exceeds the static register shape",
            )
        ]
    terms: list[Any] = []
    try:
        for child in _binder_values(expr, context):
            terms.append(_lower_metadata_expr(expr.body, child))
    except IndexError:
        return None, [
            _diagnostic(
                "BINDER_INDEX_OUT_OF_BOUNDS",
                expr,
                "next(i) crosses the Open binder boundary",
            )
        ]
    except ValueError as error:
        return None, [
            _diagnostic(
                "BINDER_GUARD_UNSUPPORTED" if expr.guard is not None else "BINDER_DOMAIN_ERROR",
                expr,
                str(error),
            )
        ]
    domain = {"start": start, "end": end, "inclusive": True}
    operation = "Sum" if expr.kind == "Sigma" else "Product"
    return (
        {
            "operator": name,
            "domain": domain,
            "expanded_terms": count,
            "resource_check": "passed",
            "operator_tree": {"kind": operation, "terms": terms},
            "provenance": {
                "source_span": {"line": expr.span.line, "col": expr.span.col},
                "binder_variable": expr.variable,
                "binder_variables": list(expr.origin.variables) if expr.origin else [expr.variable],
                "desugared": expr.origin.desugared if expr.origin else False,
                "domain": domain,
                "expanded_terms": count,
                "retained_terms": _retained_leaf_count(expr, context),
                "accessors": _accessor_names(expr),
                "resource_check": "passed",
            },
        },
        [],
    )


def lower_finite_binders(
    unit: CompilationUnit,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    if unit.main is None:
        return {}, []
    lowered: dict[str, Any] = {}
    diagnostics: list[dict[str, Any]] = []
    for stmt in unit.main.body.stmts:
        if (
            isinstance(stmt, StateBind)
            and stmt.ty is not None
            and stmt.ty.name == "Operator"
        ):
            metadata, errors = _operator_metadata(stmt.names[0], stmt.expr, unit)
            diagnostics.extend(errors)
            if metadata is not None:
                lowered[stmt.names[0]] = metadata
    return lowered, diagnostics


def identity_acting_space_diagnostics(
    unit: CompilationUnit,
) -> list[dict[str, Any]]:
    """Validate empty-fold identities at an execution boundary."""
    lowered, _ = lower_finite_binders(unit)
    diagnostics: list[dict[str, Any]] = []
    if unit.main is None:
        return diagnostics
    for stmt in unit.main.body.stmts:
        if not (
            isinstance(stmt, StateBind)
            and stmt.ty is not None
            and stmt.ty.name == "Operator"
            and len(stmt.names) == 1
        ):
            continue
        metadata = lowered.get(stmt.names[0])
        is_identity = _is_site_free_identity(stmt.expr) or (
            metadata is not None
            and metadata.get("operator_tree", {}).get("kind") == "Identity"
        )
        if not is_identity or operator_declared_space(stmt.ty) is not None:
            continue
        provenance = metadata.get("provenance", {}) if metadata else {}
        line = provenance.get("source_span", {}).get("line", stmt.span.line)
        col = provenance.get("source_span", {}).get("col", stmt.span.col)
        diagnostics.append(
            {
                "code": IDENTITY_ACTING_SPACE_UNDETERMINED,
                "line": line,
                "col": col,
                "message": (
                    "cannot determine the space this identity acts on; "
                    "specify QubitRegister<N>, QutritRegister<N>, or "
                    "QuditRegister<D, N>"
                ),
            }
        )
    return diagnostics
