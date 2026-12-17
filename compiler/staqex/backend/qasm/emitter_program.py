"""Emitter: program."""

from __future__ import annotations
from ...qpu_ir import QpuProgram
from ...scientific_semantic_ir import MIXTURE_PROJECTION_REJECTION_CODE
from .circuit import Circuit, Gate
from .router import route_circuit
from .emitter_rejections import _empty_rejection_circuit, _projection_rejection
from .emitter_rendering import _QASM_GATE_NAMES


def emit_qpu_program(
    self,
    program: QpuProgram,
    *,
    parameter_values: dict[str, float] | None = None,
) -> EmitResult:
    """Consume the immutable provider-neutral QPU IR directly."""
    from .emitter import EmitResult

    validation_error = self._validate_canonical_qpu_program(program)
    if validation_error is not None:
        projection_error = str(program.get("projection_error", ""))
        if projection_error.startswith("E_ALGORITHM_PLAN_CANONICAL_PROVENANCE"):
            source_node_id = next(
                (
                    node.node_id
                    for node in getattr(program.get("canonical_semantic_ir"), "nodes", ())
                    if node.kind == "Limit"
                ),
                "",
            )
            return EmitResult(
                qasm="",
                notes=validation_error.notes,
                ok=False,
                circuit=_empty_rejection_circuit(
                    "E_QPU_CANONICAL_PROJECTION_UNAVAILABLE",
                    provenance={
                        "reason": "missing_finite_realization",
                        "source_node_id": source_node_id,
                        "target_plan": None,
                    },
                ),
            )
        if projection_error.startswith(
            "E_QPU_CANONICAL_PROJECTION_UNAVAILABLE:"
            "semantic_operation_projection_unavailable"
        ):
            _code, _separator, reason = projection_error.partition(":")
            source_node_ids = tuple(
                str(source_node_id)
                for source_node_id in program.get(
                    "projection_error_source_node_ids", ()
                )
            )
            return _projection_rejection(
                validation_error.notes,
                "E_QPU_CANONICAL_PROJECTION_UNAVAILABLE",
                provenance={
                    "reason": reason,
                    "source_node_id": source_node_ids[0]
                    if source_node_ids
                    else "",
                    "source_node_ids": source_node_ids,
                    "target_plan": None,
                },
            )
        if projection_error.startswith(f"{MIXTURE_PROJECTION_REJECTION_CODE}:"):
            _code, _separator, reason = projection_error.partition(":")
            canonical = program.get("canonical_semantic_ir")
            mixture = next(
                (
                    node
                    for node in getattr(canonical, "nodes", ())
                    if node.kind == "WhenExpr"
                ),
                None,
            )
            branch_ids = tuple(
                node.node_id
                for node in getattr(canonical, "nodes", ())
                if node.kind == "WhenArm"
                and mixture is not None
                and node.node_id in mixture.child_source_node_ids
            )
            provenance = {
                "reason": reason,
                "target_plan": None,
                "source_node_id": mixture.node_id if mixture is not None else "",
                "branch_source_node_ids": branch_ids,
                "source_span": {
                    "line": mixture.provenance.line if mixture is not None else 0,
                    "col": mixture.provenance.col if mixture is not None else 0,
                },
            }
            return _projection_rejection(
                validation_error.notes,
                MIXTURE_PROJECTION_REJECTION_CODE,
                provenance=provenance,
            )
        return validation_error
    shape = program["hilbert_shape"]
    n_qubits = int(shape.get("logical_qubits", 0)) or 1
    resolved_values = dict(parameter_values or {})
    declared_parameters = {
        str(item.get("name")) for item in program.get("parameters", ())
    }
    gates: list[Gate] = []
    for instruction in program["instructions"]:
        if instruction.opcode == "Measure":
            gates.append(
                Gate(
                    "measure",
                    instruction.qubits or (0,),
                    bits=(0,),
                    comment="terminal measure",
                )
            )
            continue
        name = _QASM_GATE_NAMES.get(instruction.opcode)
        if name is None:
            return EmitResult(
                qasm="",
                notes=[
                    "E_QPU_UNSUPPORTED_CAPABILITY: "
                    f"opcode `{instruction.opcode}` is not supported by OpenQASM"
                ],
                ok=False,
                circuit=_empty_rejection_circuit(
                    "E_QPU_UNSUPPORTED_CAPABILITY",
                    provenance={
                        "reason": "unsupported_opcode",
                        "source_node_id": instruction.provenance.get("source_node_id", ""),
                        "target_plan": None,
                    },
                ),
            )
        angle = instruction.parameter if name in {"rx", "ry", "rz"} else None
        if isinstance(angle, str) and angle in resolved_values:
            angle = float(resolved_values[angle])
        elif isinstance(angle, str) and angle not in declared_parameters:
            reason = "parameter_unresolved"
            return EmitResult(
                qasm="",
                notes=[
                    f"QASM_ROTATION_ANGLE_UNRESOLVED: {reason}: {angle}"
                ],
                ok=False,
                circuit=_empty_rejection_circuit(
                    "QASM_ROTATION_ANGLE_UNRESOLVED",
                    provenance={
                        "reason": reason,
                        "source_node_id": instruction.provenance.get(
                            "source_node_id", ""
                        ),
                    },
                ),
            )
        gates.append(
            Gate(
                name,  # type: ignore[arg-type]
                instruction.qubits,
                angle=angle,
                comment=str(
                    instruction.provenance.get(
                        "comment", f"QPU IR {instruction.opcode}"
                    )
                ),
            )
        )
    logical = Circuit(n_qubits=n_qubits, n_bits=1, gates=gates)
    circ = route_circuit(logical, self._resolve_topo(n_qubits)) if self.route else logical
    declared = list(program.get("parameters", ()))
    symbolic = [
        param
        for param in declared
        if param["name"] not in resolved_values
    ]
    return EmitResult(
        qasm=self.render(circ, parameters=symbolic),
        notes=list(circ.notes),
        ok=True,
        circuit=circ,
    )
