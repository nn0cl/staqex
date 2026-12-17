"""Provider-neutral QPU IR inspection projection (LISS-0019 MVP)."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import math
import struct
import unicodedata
from types import MappingProxyType
from typing import Any, Iterator, Mapping

from .ast_nodes import (
    BinOp,
    Call,
    CompilationUnit,
    DynamicQpuStmt,
    ExprStmt,
    ForEachStmt,
    EvolveExpr,
    LitFloat,
    LitInt,
    LitString,
    Measure,
    OpExpr,
    ScientificScopeDecl,
    StateBind,
    Var,
)
from .backend.qasm.trotter import (
    TrotterError,
    compile_hamiltonian,
    eval_time_expr,
    resolve_suzuki_order,
    resolve_suzuki_steps,
)
from .finite_binder import lower_finite_binders
from .scientific_semantic_ir import (
    ScientificSemanticIR,
    build_scientific_semantic_ir,
    semantic_fingerprint,
)
from .stdlib.prelude import PRELUDE_CONSTANTS
from .static_hilbert import MVP_MAX_LOGICAL_QUBITS
from .qpu_ir_fingerprint import (
    _length,
    _canonical_string,
    _canonical_float,
    _canonical_sequence,
    _canonical_mapping,
    _canonical_value,
    _instruction_fingerprint_payload,
)
from .qpu_ir_parameters import (
    _parameter_projection,
    _parameter_binding_names,
    _has_terminal_measure,
    _qft_projection,
    _static_register_size,
)
from .qpu_ir_provenance import (
    _provenance,
    _canonical_node_for_provenance,
    _attach_canonical_provenance,
)
from .qpu_ir_instructions import _gate_name, _instruction_projection
from .qpu_ir_fourier import (
    _qft_instructions,
    _cqft_instructions,
    _lift_basic_gate_under_control,
    _toffoli_basic,
    _controlled_phase_instructions,
    _swap_instructions,
)
from .qpu_ir_registers import (
    _hilbert_shape,
    _multi_register_projection,
    _multi_register_system,
)
from . import qpu_ir_fingerprint as _fingerprint

QPU_IR_KIND = "ProviderNeutralQpuIR"
QFT_WIRE_ORDER = "logical"
QPU_GATE_OPCODES = frozenset({"H", "X", "Y", "Z", "S", "T", "CX", "CZ", "RX", "RY", "RZ"})


class QpuCanonicalProjectionError(RuntimeError):
    """Raised when a QPU instruction cannot retain canonical source identity."""


@dataclass(frozen=True)
class QpuInstruction:
    """Immutable provider-neutral instruction in the first QPU vocabulary."""

    opcode: str
    qubits: tuple[int, ...] = ()
    parameter: str | float | None = None
    provenance: Mapping[str, Any] = MappingProxyType({})


@dataclass(frozen=True)
class QpuProgram(Mapping[str, Any]):
    """Immutable in-memory QPU IR root; not a serialization format."""

    values: Mapping[str, Any]

    @property
    def source_node_ids(self) -> tuple[str, ...]:
        """Compatibility-free provenance hook for the canonical projection."""
        return tuple(str(item) for item in self.values.get("source_node_ids", ()))

    def __getitem__(self, key: str) -> Any:
        return self.values[key]

    def __iter__(self) -> Iterator[str]:
        return iter(self.values)

    def __len__(self) -> int:
        return len(self.values)


def instruction_fingerprint(instructions: tuple[QpuInstruction, ...]) -> str:
    """Digest the executable projection using the canonical byte contract.

    The serializer is deliberately structural: instruction order and duplicate
    operations are significant, strings are NFC-normalized, and non-finite
    numeric values are rejected before an executable artifact can be
    fingerprinted.
    """
    return _fingerprint.instruction_fingerprint(instructions)


def _qpu_diagnostics(unit: CompilationUnit) -> list[dict[str, Any]]:
    if unit.main is None:
        return []
    diagnostics: list[dict[str, Any]] = []
    for stmt in unit.main.body.stmts:
        if isinstance(stmt, StateBind) and isinstance(stmt.expr, EvolveExpr):
            if stmt.expr.until_predicate is not None:
                diagnostics.append({
                    "code": "E_QPU_UNSUPPORTED_CAPABILITY",
                    "line": stmt.span.line,
                    "col": stmt.span.col,
                    "message": "dynamic evolve-until is not supported by the static QPU IR",
                })
        if isinstance(stmt, DynamicQpuStmt):
            diagnostics.append({
                "code": "E_QPU_UNSUPPORTED_CAPABILITY",
                "line": stmt.span.line,
                "col": stmt.span.col,
                "message": "dynamic QPU control is not supported by the static QPU IR",
            })
    return diagnostics


def build_qpu_ir(
    unit: CompilationUnit, semantic_ir: ScientificSemanticIR | None = None
) -> QpuProgram:
    """Build the immutable provider-neutral boundary without provider lowering."""
    semantic_ir = semantic_ir or build_scientific_semantic_ir(unit)
    canonical_operations = semantic_ir.qpu_projection.operations if semantic_ir.qpu_projection else ()
    projection_error_source_node_ids = tuple(
        operation.source_node_id
        for operation in canonical_operations
        if operation.kind == "unsupported"
    )
    measurement = {"terminal": any(operation.kind == "measure" for operation in canonical_operations)}
    if measurement["terminal"]:
        measurement["operation"] = "Measure"
    projection_error: str | None = (
        semantic_ir.qpu_projection.projection_error
        if semantic_ir.qpu_projection is not None
        else None
    )
    if projection_error is None and semantic_ir.projection_errors:
        projection_error = semantic_ir.projection_errors[0]
    if projection_error is not None:
        # A rejected projection is atomic: no executable or terminal
        # instruction may remain visible to direct QPU consumers.
        instructions = ()
    else:
        try:
            instructions = _instruction_projection(unit, semantic_ir)
        except QpuCanonicalProjectionError as exc:
            instructions = ()
            projection_error = f"E_QPU_CANONICAL_PROVENANCE: {exc}"
    projection = {
        "kind": QPU_IR_KIND,
        "semantic_schema": semantic_ir.schema,
        "semantic_authority": semantic_ir.authority,
        "semantic_relations": semantic_ir.relations,
        "canonical_semantic_ir": semantic_ir,
        "semantic_fingerprint": semantic_fingerprint(semantic_ir),
        "source_node_ids": tuple(node.node_id for node in semantic_ir.nodes),
        "provenance": [node.provenance for node in semantic_ir.nodes],
        "parameters": _parameter_projection(unit),
        "measurement": measurement,
        "hilbert_shape": _hilbert_shape(unit, semantic_ir),
        "instructions": instructions,
        "instruction_fingerprint": instruction_fingerprint(instructions),
        "projection_error": projection_error,
        "projection_errors": semantic_ir.projection_errors,
        "projection_error_source_node_ids": projection_error_source_node_ids,
        "binder_source_node_ids": semantic_ir.binder_source_node_ids,
        "binder_provenance": semantic_ir.binder_provenance,
    }
    multi_register = _multi_register_projection(unit)
    if multi_register is not None:
        projection.update(multi_register)
    qft = _qft_projection(unit, semantic_ir)
    if qft is not None:
        projection["qft"] = qft
    lowering_policy = semantic_ir.lowering_policy
    if lowering_policy is not None:
        projection["lowering_policy"] = lowering_policy
    explicit_evolution = semantic_ir.explicit_evolution
    if explicit_evolution is not None:
        projection["explicit_evolution"] = explicit_evolution
    binder_lowering = semantic_ir.binder_lowering
    if binder_lowering:
        projection["binder_lowering"] = binder_lowering
    return QpuProgram(MappingProxyType(projection))


def qpu_ir_diagnostics(
    unit: CompilationUnit,
    semantic_ir: ScientificSemanticIR | None = None,
) -> list[dict[str, Any]]:
    diagnostics = _qpu_diagnostics(unit)
    semantic_ir = semantic_ir or build_scientific_semantic_ir(unit)
    for code in semantic_ir.projection_errors:
        if not (
            code.startswith("BINDER_")
            or code.startswith("E_QPU_CANONICAL_")
            or code.startswith("E_ALGORITHM_PLAN_CANONICAL_PROVENANCE")
        ):
            continue
        diagnostic_code, _, reason = code.partition(":")
        diagnostic = {
            "code": diagnostic_code,
            "message": "canonical projection rejected this QPU capability",
        }
        if reason:
            diagnostic["reason"] = reason
        diagnostics.append(diagnostic)
    return diagnostics
