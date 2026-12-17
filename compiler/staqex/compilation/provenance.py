"""Compilation provenance."""

from __future__ import annotations
from typing import Any
from ..ast_nodes import Call, CompilationUnit, StateBind, EvolveExpr, Var


def _contains_explicit_evolve(unit: CompilationUnit) -> bool:
    """Return whether this unit uses the Phase 2 explicit Evolve surface.

    The source/type contract is implemented before target semantic lowering.
    Until the provider-neutral realization slice exists, its generic soft
    semantic obligations must not be misreported as source errors.
    """
    def walk(value: Any) -> bool:
        if isinstance(value, EvolveExpr):
            if value.explicit_transform:
                return True
            if value.body is not None and walk(value.body.result):
                return True
        if isinstance(value, (list, tuple)):
            return any(walk(item) for item in value)
        if hasattr(value, "__dict__"):
            return any(walk(child) for child in vars(value).values())
        return False

    return walk(unit.main.body if unit.main is not None else None)


def _formal_limit_provenance(unit: CompilationUnit) -> dict[str, Any] | None:
    """Retain the written formal Limit as a target-rejected source witness."""
    def walk(value: Any) -> dict[str, Any] | None:
        if isinstance(value, Call):
            if (
                isinstance(value.callee, Var)
                and value.callee.name == "Limit"
            ):
                return {
                    "source_span": value.span,
                    "source_transform": "Limit product of infinitesimal steps",
                    "state_shape": "Operator",
                    "realization_kind": "rejected",
                    "realization_policy": "finite_policy_required",
                    "approximation_order_or_null": None,
                    "approximation_steps_or_null": None,
                    "error_budget_or_null": None,
                    "resource_estimate_or_null": None,
                    "capability_rejection_or_null": "EVOLUTION_REALIZATION_REQUIRED",
                }
        if isinstance(value, (list, tuple)):
            for item in value:
                found = walk(item)
                if found is not None:
                    return found
        elif hasattr(value, "__dict__"):
            for child in vars(value).values():
                found = walk(child)
                if found is not None:
                    return found
        return None

    return walk(unit.main.body if unit.main is not None else None)


def _realize_provenance(unit: CompilationUnit) -> dict[str, Any] | None:
    if unit.main is None:
        return None
    bindings = {
        name: statement
        for statement in unit.main.body.stmts
        if isinstance(statement, StateBind)
        for name in statement.names
    }
    for realized_name, statement in bindings.items():
        expr = statement.expr
        if not (isinstance(expr, Call) and isinstance(expr.callee, Var)):
            continue
        if expr.callee.name != "Realize":
            continue
        kwargs = dict(expr.kwargs or ())
        source = kwargs.get("source")
        source_name = source.name if isinstance(source, Var) else None
        source_statement = bindings.get(source_name) if source_name else None
        source_expr = source_statement.expr if source_statement else None
        source_transform = (
            "Limit product of infinitesimal steps"
            if isinstance(source_expr, Call)
            and isinstance(source_expr.callee, Var)
            and source_expr.callee.name == "Limit"
            else "explicit operator realization"
        )
        def literal(name: str) -> Any:
            value = kwargs.get(name)
            return getattr(value, "value", None)

        return {
            "source_name": source_name,
            "realized_name": realized_name,
            "source_span": getattr(source_expr, "span", expr.span),
            "source_transform": source_transform,
            "method": literal("method"),
            "order": literal("order"),
            "steps": literal("steps"),
            "error_budget": literal("error_budget"),
            "realization_kind": "approximate",
            "realization_policy": "explicit_realize",
            "state_shape": "Operator",
            "approximation_order_or_null": literal("order"),
            "approximation_steps_or_null": literal("steps"),
            "error_budget_or_null": literal("error_budget"),
            "resource_estimate_or_null": None,
            "capability_rejection_or_null": None,
        }
    return None
