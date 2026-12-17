"""Qpu ir: registers."""

from __future__ import annotations
from types import MappingProxyType
from typing import Any, Mapping
from .ast_nodes import CompilationUnit, ScientificScopeDecl, StateBind
from .scientific_semantic_ir import ScientificSemanticIR


def _hilbert_shape(
    unit: CompilationUnit, semantic_ir: ScientificSemanticIR | None = None
) -> Mapping[str, Any]:
    system = _multi_register_system(unit)
    if system is not None:
        registers = system.registers
        logical_qubits = sum(width for _name, width in registers)
        shape = MappingProxyType(
            {
                "logical_qubits": logical_qubits,
                "hilbert_dimension": 2**logical_qubits,
            }
        )
        return shape
    if semantic_ir is not None and semantic_ir.qpu_projection is not None:
        logical_qubits = semantic_ir.qpu_projection.logical_qubits
        if semantic_ir.qpu_projection.projection_error is not None:
            return MappingProxyType({"logical_qubits": logical_qubits, "hilbert_dimension": None})
        if logical_qubits:
            return MappingProxyType(
                {
                    "logical_qubits": logical_qubits,
                    "hilbert_dimension": 2**logical_qubits,
                }
            )
    if unit.main is None:
        return MappingProxyType({"logical_qubits": 0})
    for stmt in unit.main.body.stmts:
        if isinstance(stmt, StateBind) and stmt.ty is not None and stmt.ty.name == "QubitRegister":
            if stmt.ty.args and stmt.ty.args[0].name.isdigit():
                return MappingProxyType({"logical_qubits": int(stmt.ty.args[0].name)})
    return MappingProxyType({"logical_qubits": 0})


def _multi_register_projection(unit: CompilationUnit) -> Mapping[str, Any] | None:
    system = _multi_register_system(unit)
    if system is None:
        return None
    offset = 0
    logical_registers: list[dict[str, Any]] = []
    logical_qubits: list[dict[str, Any]] = []
    for name, width in system.registers:
        logical_registers.append({"name": name, "width": width, "offset": offset})
        for local_index in range(width):
            logical_qubits.append(
                {
                    "logical_register": name,
                    "logical_index": local_index,
                    "flat_index": offset + local_index,
                }
            )
        offset += width
    return MappingProxyType(
        {
            "acting_space": f"RegisterSet<{system.name}>",
            "logical_registers": logical_registers,
            "logical_qubits": logical_qubits,
            "tensor_order": [name for name, _width in system.registers],
            "tensor_order_provenance": {
                "source": "system register declaration order",
                "registers": [name for name, _width in system.registers],
            },
        }
    )


def _multi_register_system(unit: CompilationUnit) -> ScientificScopeDecl | None:
    """Return the sole declared static system shape, if one exists."""
    systems = [
        declaration
        for declaration in unit.decls
        if isinstance(declaration, ScientificScopeDecl)
        and declaration.kind == "system"
        and declaration.registers
    ]
    if len(systems) > 1:
        # Multiple system declarations require a future explicit composition
        # contract; selecting one would be an implicit fallback.
        return None
    return systems[0] if systems else None
