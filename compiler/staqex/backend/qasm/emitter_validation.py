"""Emitter: validation."""

from __future__ import annotations
from ...qpu_ir import QpuProgram, instruction_fingerprint
from ...scientific_semantic_ir import semantic_fingerprint
from .emitter_rejections import _empty_rejection_circuit


def _validate_canonical_qpu_program(program: QpuProgram) -> EmitResult | None:
    """Reject caller-created or provenance-incomplete QPU projections."""
    from .emitter import EmitResult

    if program.get("semantic_schema") != "ssc-semantic-v1":
        message = "E_QPU_CANONICAL_PROVENANCE: missing Scientific Semantic IR schema"
    elif program.get("semantic_authority") != "scientific_semantic_ir":
        message = "E_QPU_CANONICAL_PROVENANCE: QPU IR is not owned by Scientific Semantic IR"
    elif program.get("projection_error"):
        message = str(program["projection_error"])
    else:
        canonical = program.get("canonical_semantic_ir")
        if canonical is None:
            message = "E_QPU_CANONICAL_PROVENANCE: canonical semantic IR body is missing"
            canonical = None
        elif tuple(node.node_id for node in canonical.nodes) != program.source_node_ids:
            message = "E_QPU_CANONICAL_PROVENANCE: source node IDs do not match canonical IR"
            canonical = None
        elif [node.provenance for node in canonical.nodes] != list(program["provenance"]):
            message = "E_QPU_CANONICAL_PROVENANCE: provenance does not match canonical IR"
            canonical = None
        elif semantic_fingerprint(canonical) != program.get("semantic_fingerprint"):
            message = "E_QPU_CANONICAL_PROVENANCE: canonical semantic body fingerprint mismatch"
            canonical = None
        if canonical is None:
            return EmitResult(
                qasm="",
                notes=[message],
                ok=False,
                circuit=_empty_rejection_circuit("E_QPU_CANONICAL_PROVENANCE"),
            )
        source_node_ids = set(program.source_node_ids)
        if instruction_fingerprint(tuple(program.get("instructions", ()))) != program.get(
            "instruction_fingerprint"
        ):
            message = (
                "E_QPU_CANONICAL_PROVENANCE: executable projection "
                "fingerprint mismatch"
            )
            return EmitResult(
                qasm="",
                notes=[message],
                ok=False,
                circuit=_empty_rejection_circuit("E_QPU_CANONICAL_PROVENANCE"),
            )
        canonical_operations = getattr(canonical.qpu_projection, "operations", ())
        finite_gate_projection = any(
            operation.kind == "gate"
            and operation.provenance_map().get("source") == "Evolve.Suzuki"
            for operation in canonical_operations
        )
        expected_gates = tuple(
            (
                operation.opcode,
                operation.qubits,
                operation.parameter,
                operation.provenance_map(),
            )
            for operation in canonical_operations
            if (
                operation.kind == "gate"
                and operation.opcode is not None
                and operation.provenance_map().get("source") == "Evolve.Suzuki"
            )
        )
        actual_gates = tuple(
            (
                instruction.opcode,
                instruction.qubits,
                instruction.parameter,
                dict(instruction.provenance),
            )
            for instruction in program.get("instructions", ())
            if (
                instruction.opcode != "Measure"
                and instruction.provenance.get("source") == "Evolve.Suzuki"
            )
        )
        if finite_gate_projection and expected_gates and actual_gates != expected_gates:
            message = (
                "E_QPU_CANONICAL_PROVENANCE: executable instructions do not "
                "match canonical gate operations"
            )
            return EmitResult(
                qasm="",
                notes=[message],
                ok=False,
                circuit=_empty_rejection_circuit("E_QPU_CANONICAL_PROVENANCE"),
            )
        expected_measurements = tuple(
            (
                "Measure",
                operation.qubits,
                operation.parameter,
                operation.provenance_map(),
            )
            for operation in canonical_operations
            if operation.kind == "measure"
        )
        actual_measurements = tuple(
            (
                instruction.opcode,
                instruction.qubits,
                instruction.parameter,
                dict(instruction.provenance),
            )
            for instruction in program.get("instructions", ())
            if instruction.opcode == "Measure"
        )
        if expected_measurements != actual_measurements:
            message = (
                "E_QPU_CANONICAL_PROVENANCE: executable measurements do not "
                "match canonical measurement operations"
            )
            return EmitResult(
                qasm="",
                notes=[message],
                ok=False,
                circuit=_empty_rejection_circuit("E_QPU_CANONICAL_PROVENANCE"),
            )
        missing = [
            instruction.opcode
            for instruction in program.get("instructions", ())
            if instruction.provenance.get("source_node_id") not in source_node_ids
        ]
        if not missing:
            return None
        message = (
            "E_QPU_CANONICAL_PROVENANCE: instruction lacks a canonical "
            f"source node ({', '.join(missing)})"
        )
    reject_code = (
        message.split(":", 1)[0]
        if str(message).startswith("E_")
        else "E_QPU_CANONICAL_PROVENANCE"
    )
    return EmitResult(
        qasm="",
        notes=[message],
        ok=False,
        circuit=_empty_rejection_circuit(reject_code),
    )
