"""Scientific semantic provenance."""

from __future__ import annotations
from typing import TYPE_CHECKING, Any
from ..ast_nodes import Call, EvolveExpr, LitFloat, LitInt, StateBind, Var
from ..backend.qasm.trotter import TrotterError, eval_time_expr
from ..stdlib.prelude import PRELUDE_CONSTANTS
from .model import ScientificSemanticIR


def _source_node_id_for_span(core: ScientificSemanticIR, span: Any) -> str:
    matches = [
        node.node_id
        for node in core.nodes
        if node.provenance[1] == getattr(span, "line", 0)
        and node.provenance[2] == getattr(span, "col", 0)
    ]
    return matches[-1] if matches else ""


def _binder_source_node_ids(unit: Any, core: ScientificSemanticIR) -> tuple[str, ...]:
    if unit.main is None:
        return ()
    ids: list[str] = []
    for stmt in unit.main.body.stmts:
        if isinstance(stmt, StateBind) and stmt.ty is not None and stmt.ty.name == "Operator":
            node_id = _source_node_id_for_span(core, stmt.span)
            if node_id:
                ids.append(node_id)
    return tuple(dict.fromkeys(ids))


def _binder_provenance(
    unit: Any, core: ScientificSemanticIR
) -> tuple[tuple[tuple[str, Any], ...], ...]:
    if unit.main is None:
        return ()
    records: list[tuple[tuple[str, Any], ...]] = []
    for stmt in unit.main.body.stmts:
        if isinstance(stmt, StateBind) and stmt.ty is not None and stmt.ty.name == "Operator":
            node_id = _source_node_id_for_span(core, stmt.span)
            if node_id:
                records.append(
                    (
                        ("source", "sqx"),
                        ("line", stmt.span.line),
                        ("col", stmt.span.col),
                        ("source_node_id", node_id),
                    )
                )
    return tuple(records)


def _symbolic_operator_provenance(
    unit: Any, core: ScientificSemanticIR
) -> tuple[tuple[str, str, tuple[tuple[str, Any], ...]], ...]:
    """Retain source-derived operator aliases for compatibility views."""
    if unit.main is None:
        return ()
    records: list[tuple[str, str, tuple[tuple[str, Any], ...]]] = []
    for stmt in unit.main.body.stmts:
        if not (
            isinstance(stmt, StateBind)
            and stmt.ty is not None
            and stmt.ty.name == "Operator"
            and len(stmt.names) == 1
        ):
            continue
        node_id = _source_node_id_for_span(core, stmt.span)
        if node_id:
            records.append(
                (
                    stmt.names[0],
                    node_id,
                    (("line", stmt.span.line), ("col", stmt.span.col)),
                )
            )
    return tuple(records)


def _projection_errors(
    unit: Any,
    core: ScientificSemanticIR,
    binder_diagnostics: tuple[dict[str, Any], ...] = (),
) -> tuple[str, ...]:
    from .evolution_policy import _build_lowering_policy

    from .products import _has_bounded_non_unitary_product

    errors: list[str] = []
    if unit.main is None:
        return ()
    for stmt in unit.main.body.stmts:
        if (
            isinstance(stmt, StateBind)
            and isinstance(stmt.expr, Call)
            and isinstance(stmt.expr.callee, Var)
            and stmt.expr.callee.name == "Realize"
        ):
            values = dict(stmt.expr.kwargs or ())
            method = getattr(values.get("method"), "value", None)
            order = getattr(values.get("order"), "value", None)
            steps = getattr(values.get("steps"), "value", None)
            if method == "suzuki" and (
                not isinstance(order, int)
                or order not in {2, 4}
                or not isinstance(steps, int)
                or steps <= 0
            ):
                errors.append("E_QPU_CANONICAL_FINITE_EVOLUTION_UNSUPPORTED")
        if isinstance(stmt, StateBind) and isinstance(stmt.expr, EvolveExpr):
            if (
                stmt.expr.suzuki is not None
                and _build_lowering_policy(unit, core) is None
                and not (
                    stmt.expr.hamiltonian is not None
                    and stmt.expr.duration is not None
                )
            ):
                errors.append("E_QPU_CANONICAL_POLICY_UNRESOLVED")
    finite_evolutions = tuple(
        stmt
        for stmt in unit.main.body.stmts
        if (
            isinstance(stmt, StateBind)
            and isinstance(stmt.expr, EvolveExpr)
            and stmt.expr.hamiltonian is not None
            and stmt.expr.suzuki is not None
            and stmt.expr.duration is not None
        )
    )
    scalar_values: dict[str, float] = {
        name: float(value) for name, value in PRELUDE_CONSTANTS.items()
    }
    for stmt in unit.main.body.stmts:
        if (
            isinstance(stmt, StateBind)
            and stmt.ty is not None
            and stmt.ty.name in {"Float", "Int"}
            and len(stmt.names) == 1
            and isinstance(stmt.expr, (LitFloat, LitInt))
        ):
            scalar_values[stmt.names[0]] = float(stmt.expr.value)
    for stmt in finite_evolutions:
        try:
            order = int(eval_time_expr(stmt.expr.suzuki.order, scalar_values))
        except (TrotterError, TypeError, ValueError):
            order = 0
        if order not in {2, 4}:
            errors.append("E_QPU_CANONICAL_FINITE_EVOLUTION_UNSUPPORTED")
    if _has_bounded_non_unitary_product(unit, core):
        errors.append("E_QPU_UNSUPPORTED_CAPABILITY")
    errors.extend(str(item.get("code", "E_QPU_CANONICAL_BINDER_UNRESOLVED")) for item in binder_diagnostics)
    return tuple(dict.fromkeys(errors))


def _register_sizes(unit: Any) -> dict[str, int]:
    """Return statically declared register widths for projection validation."""
    if unit.main is None:
        return {}
    return {
        stmt.names[0]: int(stmt.ty.args[0].name)
        for stmt in unit.main.body.stmts
        if (
            isinstance(stmt, StateBind)
            and stmt.ty is not None
            and stmt.ty.name == "QubitRegister"
            and stmt.names
            and stmt.ty.args
            and stmt.ty.args[0].name.isdigit()
        )
    }
