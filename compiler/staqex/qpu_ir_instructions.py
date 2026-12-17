"""Qpu ir: instructions."""

from __future__ import annotations
from types import MappingProxyType
from typing import Any
from .ast_nodes import Call, CompilationUnit, LitFloat, LitInt, Measure, Var
from .scientific_semantic_ir import ScientificSemanticIR
from .qpu_ir_provenance import _attach_canonical_provenance
from .qpu_ir_fourier import _qft_instructions, _cqft_instructions


def _gate_name(
    expr: Any, param_bindings: dict[str, str] | None = None
) -> tuple[str, str | float | None] | None:
    from .qpu_ir import QPU_GATE_OPCODES

    if isinstance(expr, Var) and expr.name.upper() in QPU_GATE_OPCODES:
        return expr.name.upper(), None
    if isinstance(expr, Call) and isinstance(expr.callee, Var):
        name = expr.callee.name.upper()
        if name in {"RX", "RY", "RZ"} and len(expr.args) == 1:
            arg = expr.args[0]
            if isinstance(arg, (LitInt, LitFloat)):
                return name, float(arg.value)
            if isinstance(arg, Var):
                binding = (param_bindings or {}).get(arg.name, arg.name)
                return name, binding
    return None


def _instruction_projection(
    unit: CompilationUnit, semantic_ir: ScientificSemanticIR
) -> tuple[QpuInstruction, ...]:
    """Lower canonical QPU operation intents without re-reading the AST."""
    from .qpu_ir import QpuInstruction

    projection = semantic_ir.qpu_projection
    if projection is None:
        return ()
    if projection.projection_error is not None:
        return ()
    instructions: list[QpuInstruction] = []
    for operation in projection.operations:
        provenance = MappingProxyType(operation.provenance_map())
        if operation.kind == "gate" and operation.opcode is not None:
            instructions.append(
                QpuInstruction(
                    opcode=operation.opcode,
                    qubits=operation.qubits,
                    parameter=operation.parameter,
                    provenance=provenance,
                )
            )
        elif operation.kind == "measure":
            instructions.append(
                QpuInstruction("Measure", qubits=operation.qubits, provenance=provenance)
            )
        elif operation.kind == "qft" and operation.size is not None:
            span = type("CanonicalSpan", (), {
                "line": provenance.get("line", 0),
                "col": provenance.get("col", 0),
            })()
            instructions.extend(
                _qft_instructions(
                    operation.size,
                    inverse=operation.inverse,
                    span=span,
                    source=str(provenance.get("source", "qft")),
                    target_offset=operation.target_offset,
                )
            )
        elif operation.kind == "cqft" and operation.size is not None:
            span = type("CanonicalSpan", (), {
                "line": provenance.get("line", 0),
                "col": provenance.get("col", 0),
            })()
            instructions.extend(
                _cqft_instructions(
                    operation.size,
                    control=(
                        operation.control
                        if operation.control is not None
                        else operation.size
                    ),
                    inverse=operation.inverse,
                    span=span,
                    source=str(provenance.get("source", "cqft")),
                    target_offset=operation.target_offset,
                )
            )
    return _attach_canonical_provenance(tuple(instructions), semantic_ir)
