"""QASM3Emitter — Circuit → OpenQASM 3.0 text."""

from __future__ import annotations

from dataclasses import dataclass

from ...ast_nodes import (
    Call,
    CompilationUnit,
    EvolveExpr,
    FunDecl,
    OpBin,
    OpHop,
    OpIndexed,
    OpNumber,
    OpPow,
    OpQuadrature,
    OpVar,
    StateBind,
    Var,
)
from ...qpu_ir import (
    QpuProgram,
    build_qpu_ir,
    instruction_fingerprint,
    qpu_ir_diagnostics,
)
from ...scientific_semantic_ir import (
    MIXTURE_PROJECTION_REJECTION_CODE,
    ScientificSemanticIR,
)
from ...scientific_semantic_ir import build_scientific_semantic_ir, semantic_fingerprint
from ...resource_enforcement import enforce_optional_budget
from ...resource_profile import ResourceProfile, SimulationResourceEstimate
from .circuit import Circuit, Gate
from .lower import qudit_capability_reject
from .router import route_circuit
from .topology import Topology, grid, linear
from .emitter_preflight import _budget_rejection, _source_rejection
from .emitter_fallback import _projection_failure
from .emitter_inputs import (
    _source_scalar_bindings,
    _has_executable_canonical_instructions,
    _contains_var_named,
    _contains_fock_operator,
)
from .emitter_rejections import (
    _empty_rejection_circuit,
    _projection_rejection,
    _missing_canonical_input_rejection,
)
from . import (
    emitter_program as _program,
    emitter_rendering as _rendering,
    emitter_validation as _validation,
)
from .emitter_rendering import _QASM_GATE_NAMES


@dataclass
class EmitResult:
    qasm: str
    notes: list[str]
    ok: bool
    circuit: Circuit | None = None


class QASM3Emitter:
    def __init__(
        self,
        *,
        topology: str | Topology = "linear",
        route: bool = True,
        n_physical: int | None = None,
    ) -> None:
        self.topology_spec = topology
        self.route = route
        self.n_physical = n_physical

    def emit_unit(
        self,
        unit: CompilationUnit,
        *,
        semantic_ir: ScientificSemanticIR | None = None,
        resource_profile: ResourceProfile | None = None,
        resource_estimate: SimulationResourceEstimate | None = None,
    ) -> EmitResult:
        if semantic_ir is None:
            return _missing_canonical_input_rejection()
        if semantic_ir.source_unit_identity != id(unit):
            return EmitResult(
                qasm="",
                notes=[
                    "E_QPU_CANONICAL_PROVENANCE: supplied semantic IR does not "
                    "belong to the supplied compilation unit"
                ],
                ok=False,
                circuit=_empty_rejection_circuit("E_QPU_CANONICAL_PROVENANCE"),
            )
        main_body = getattr(getattr(unit, "main", None), "body", None)
        user_fn_names = {
            declaration.name
            for declaration in getattr(unit, "decls", ())
            if isinstance(declaration, FunDecl)
        }
        rejection = _source_rejection(unit, main_body, user_fn_names)
        if rejection is not None:
            return rejection
        rejection = _budget_rejection(unit, resource_profile, resource_estimate)
        if rejection is not None:
            return rejection
        semantic_ir = semantic_ir or build_scientific_semantic_ir(unit)
        interfer_node = next(
            (node for node in semantic_ir.nodes if node.meaning_kind == "interference"),
            None,
        )
        if interfer_node is not None:
            return EmitResult(
                qasm="",
                notes=[
                    "E_QPU_CANONICAL_PROJECTION_UNAVAILABLE: coherent "
                    "interference meaning has no approved finite projection."
                ],
                ok=False,
                circuit=_empty_rejection_circuit(
                    "E_QPU_CANONICAL_PROJECTION_UNAVAILABLE",
                    provenance={
                        "reason": "interference_projection_unavailable",
                        "source_node_id": interfer_node.node_id,
                        "target_plan": None,
                    },
                ),
            )
        canonical = build_qpu_ir(unit, semantic_ir)
        projection_error = canonical.get("projection_error")
        if str(projection_error).startswith(
            "E_QPU_CANONICAL_FINITE_EVOLUTION_UNSUPPORTED"
        ):
            reject_code = str(projection_error).split(":", 1)[0]
            return EmitResult(
                qasm="",
                notes=[str(projection_error)],
                ok=False,
                circuit=_empty_rejection_circuit(reject_code),
            )
        if (
            semantic_ir.explicit_evolution is not None
            and not any(node.kind == "Limit" for node in semantic_ir.nodes)
            and not _has_executable_canonical_instructions(canonical)
        ):
            return EmitResult(
                qasm="",
                notes=[
                    "E_QPU_CANONICAL_PROVENANCE: no executable canonical "
                    "evolution projection is available"
                ],
                ok=False,
                circuit=_empty_rejection_circuit(
                    "E_QPU_CANONICAL_PROVENANCE",
                    provenance={
                        "reason": "canonical_evolution_projection_unavailable",
                        "target_plan": None,
                    },
                ),
            )
        if (
            any(
                isinstance(statement, StateBind)
                and statement.ty is not None
                and statement.ty.name == "QubitRegister"
                for statement in getattr(main_body, "stmts", ())
            )
            and not _has_executable_canonical_instructions(canonical)
        ):
            return EmitResult(
                qasm="",
                notes=[
                    "E_QPU_CANONICAL_PROJECTION_UNAVAILABLE: no executable "
                    "canonical projection exists for the declared register."
                ],
                ok=False,
                circuit=_empty_rejection_circuit(
                    "E_QPU_CANONICAL_PROJECTION_UNAVAILABLE"
                ),
            )
        qpu_result = self._emit_from_qpu_ir_when_available(
            canonical,
            parameter_values=_source_scalar_bindings(unit),
        )
        if qpu_result is not None:
            return qpu_result
        return _projection_failure(unit, semantic_ir, canonical, main_body, user_fn_names)

    def emit_qpu_program(
        self,
        program: QpuProgram,
        *,
        parameter_values: dict[str, float] | None = None,
    ) -> EmitResult:
        """Consume the immutable provider-neutral QPU IR directly."""
        return _program.emit_qpu_program(self, program, parameter_values=parameter_values)

    _validate_canonical_qpu_program = staticmethod(_validation._validate_canonical_qpu_program)

    def _emit_from_qpu_ir_when_available(
        self,
        program: QpuProgram,
        *,
        parameter_values: dict[str, float] | None = None,
    ) -> EmitResult | None:
        if program.get("projection_error"):
            return self.emit_qpu_program(program, parameter_values=parameter_values)
        instructions = tuple(
            instruction
            for instruction in program.get("instructions", ())
            if instruction.opcode != "Measure"
        )
        if not instructions and not program.get("instructions"):
            return None
        return self.emit_qpu_program(program, parameter_values=parameter_values)

    _resolve_topo = _rendering._resolve_topo

    def render(
        self,
        circ: Circuit,
        *,
        parameters: list[dict[str, str]] | None = None,
    ) -> str:
        return _rendering.render(self, circ, parameters=parameters)

    _fmt_gate = _rendering._fmt_gate


def emit_openqasm3(
    unit: CompilationUnit,
    *,
    semantic_ir: ScientificSemanticIR | None = None,
    topology: str = "linear",
    route: bool = True,
) -> EmitResult:
    return QASM3Emitter(topology=topology, route=route).emit_unit(
        unit, semantic_ir=semantic_ir
    )
