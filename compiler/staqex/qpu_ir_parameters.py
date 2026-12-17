"""Qpu ir: parameters."""

from __future__ import annotations
from typing import Any, Mapping
from .ast_nodes import Call, CompilationUnit, LitInt, LitString, Measure, StateBind, Var
from .scientific_semantic_ir import ScientificSemanticIR


def _parameter_projection(unit: CompilationUnit) -> list[dict[str, str]]:
    from .parametric_binding import extract_circuit_parameters

    return [
        {"name": param.name, "domain": param.domain}
        for param in extract_circuit_parameters(unit)
    ]


def _parameter_binding_names(unit: CompilationUnit) -> dict[str, str]:
    """Map local `Param` variable names to external binding keys."""
    if unit.main is None:
        return {}
    names: dict[str, str] = {}
    for stmt in unit.main.body.stmts:
        if not isinstance(stmt, StateBind) or stmt.ty is None or stmt.ty.name != "Param":
            continue
        if len(stmt.names) != 1:
            continue
        local = stmt.names[0]
        binding = local
        if (
            isinstance(stmt.expr, Call)
            and isinstance(stmt.expr.callee, Var)
            and stmt.expr.callee.name == "parameter"
            and len(stmt.expr.args) == 1
            and isinstance(stmt.expr.args[0], LitString)
        ):
            binding = stmt.expr.args[0].value
        names[local] = binding
    return names


def _has_terminal_measure(unit: CompilationUnit) -> bool:
    return bool(
        unit.main is not None
        and any(isinstance(stmt, Measure) for stmt in unit.main.body.stmts)
    )


def _qft_projection(
    unit: CompilationUnit, semantic_ir: ScientificSemanticIR | None = None
) -> dict[str, Any] | None:
    from .qpu_ir import QFT_WIRE_ORDER

    if semantic_ir is None or semantic_ir.qpu_projection is None:
        return None
    operations = [
        {
            "operation": str(operation.provenance_map().get("source", operation.kind)),
            "source_node_id": operation.source_node_id,
            "size": operation.size,
            "inverse": operation.inverse,
            "control": operation.control,
            "target_offset": operation.target_offset,
        }
        for operation in semantic_ir.qpu_projection.operations
        if operation.kind in {"qft", "cqft"}
    ]
    if not operations:
        return None
    return {
        "operations": operations,
        "inverse_of": "qft",
        "wire_order": QFT_WIRE_ORDER,
    }


def _static_register_size(collection: Any, register_sizes: Mapping[str, int]) -> int | None:
    if isinstance(collection, Var):
        return register_sizes.get(collection.name)
    if isinstance(collection, Call) and isinstance(collection.callee, Var):
        if collection.callee.name == "register" and len(collection.args) == 1:
            arg = collection.args[0]
            if isinstance(arg, LitInt) and arg.value > 0:
                return arg.value
    return None
