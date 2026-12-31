"""Scientific semantic operation projection."""

from __future__ import annotations
from typing import TYPE_CHECKING, Any
from ..ast_nodes import Call, EvolveExpr, ExprStmt, ForEachStmt, KetLit, Measure, StateBind, Var
from ..backend.qasm.trotter import TrotterError, eval_time_expr
from ..stdlib.prelude import PRELUDE_CONSTANTS
from .model import CanonicalQpuOperation, CanonicalQpuProjection, ScientificSemanticIR
from .operation_inputs import _operation_inputs
from .limits import (
    QPU_PROJECTION_MAX_QUBITS,
    MIXTURE_PROJECTION_REJECTION_CODE,
    MIXTURE_PROJECTION_REJECTION_REASON,
)
from .evolution_operations import _finite_evolution_operations
from .fourier_eligibility import fourier_used_beyond_declaration
from .register_layout import register_layout, shift_qubits


def _build_qpu_projection(unit: Any, core: ScientificSemanticIR) -> CanonicalQpuProjection:
    """Build the first canonical QPU operation slice from source structure."""
    register_sizes: dict[str, int] = {}
    parameter_bindings: dict[str, str] = {}
    operations: list[CanonicalQpuOperation] = []
    if unit.main is None:
        return CanonicalQpuProjection(0, ())

    source_node_id, provenance = _operation_inputs(unit, core, register_sizes, parameter_bindings)

    for stmt in unit.main.body.stmts:
        if not (
            isinstance(stmt, StateBind)
            and isinstance(stmt.expr, Call)
            and isinstance(stmt.expr.callee, Var)
            and stmt.expr.callee.name in {"inner", "outer"}
        ):
            continue
        operations.append(
            CanonicalQpuOperation(
                kind="unsupported",
                provenance=provenance(stmt.expr.span, stmt.expr.callee.name),
                source_node_id=source_node_id(stmt.expr.span),
            )
        )

    layout = register_layout(unit.main.body.stmts, register_sizes)
    operations.extend(
        shift_qubits(
            _finite_evolution_operations(unit, core, register_sizes=register_sizes),
            layout.state_base,
        )
    )

    gate_names = {"H", "X", "Y", "Z", "S", "T", "CX", "RX", "RY", "RZ"}
    state_qubits: dict[str, int] = {}
    next_state_qubit = layout.state_base
    for stmt in unit.main.body.stmts:
        if isinstance(stmt, StateBind) and stmt.names:
            state_name = stmt.names[0]
            if isinstance(stmt.expr, KetLit):
                qubit = state_qubits.setdefault(state_name, next_state_qubit)
                next_state_qubit = max(next_state_qubit, qubit + 1)
                prep = {"+": ("H",), "1": ("X",), "-": ("X", "H")}.get(
                    stmt.expr.label
                )
                for opcode in prep or ():
                    operations.append(
                        CanonicalQpuOperation(
                            kind="gate",
                            provenance=provenance(stmt.span, f"KetLit.{opcode}"),
                            source_node_id=source_node_id(stmt.span),
                            opcode=opcode,
                            qubits=(qubit,),
                        )
                    )
            elif (
                isinstance(stmt.expr, Call)
                and isinstance(stmt.expr.callee, Var)
                and stmt.expr.callee.name == "apply"
                and len(stmt.expr.args) == 2
                and isinstance(stmt.expr.args[1], Var)
            ):
                target = stmt.expr.args[1].name
                qubit = state_qubits.get(target)
                gate_expr = stmt.expr.args[0]
                opcode: str | None = None
                parameter: str | float | None = None
                if isinstance(gate_expr, Var) and gate_expr.name.upper() in gate_names:
                    opcode = gate_expr.name.upper()
                elif isinstance(gate_expr, Call) and isinstance(gate_expr.callee, Var):
                    candidate = gate_expr.callee.name.upper()
                    if candidate in {"RX", "RY", "RZ"} and len(gate_expr.args) == 1:
                        opcode = candidate
                        arg = gate_expr.args[0]
                        try:
                            parameter = eval_time_expr(
                                arg,
                                {name: float(value) for name, value in PRELUDE_CONSTANTS.items()},
                            )
                        except (TrotterError, ValueError, TypeError):
                            if isinstance(arg, Var):
                                parameter = parameter_bindings.get(arg.name, arg.name)
                if qubit is not None and opcode is not None:
                    operations.append(
                        CanonicalQpuOperation(
                            kind="gate",
                            provenance=provenance(stmt.span, "apply"),
                            source_node_id=source_node_id(stmt.span),
                            opcode=opcode,
                            qubits=(qubit,),
                            parameter=parameter,
                        )
                    )
                    state_qubits[state_name] = qubit
            elif (
                isinstance(stmt.expr, Call)
                and isinstance(stmt.expr.callee, Var)
                and stmt.expr.callee.name == "cnot"
                and len(stmt.expr.args) == 2
                and all(isinstance(arg, Var) for arg in stmt.expr.args)
            ):
                control = state_qubits.get(stmt.expr.args[0].name)
                target = state_qubits.get(stmt.expr.args[1].name)
                if control is not None and target is not None:
                    operations.append(
                        CanonicalQpuOperation(
                            kind="gate",
                            provenance=provenance(stmt.span, "cnot"),
                            source_node_id=source_node_id(stmt.span),
                            opcode="CX",
                            qubits=(control, target),
                        )
                    )
                    state_qubits[state_name] = target
            elif (
                isinstance(stmt.expr, Call)
                and isinstance(stmt.expr.callee, Var)
                and stmt.expr.callee.name == "capply"
                and len(stmt.expr.args) == 3
                and all(isinstance(arg, Var) for arg in (stmt.expr.args[0], stmt.expr.args[2]))
            ):
                control = state_qubits.get(stmt.expr.args[0].name)
                target = state_qubits.get(stmt.expr.args[2].name)
                gate_expr = stmt.expr.args[1]
                opcode = None
                if isinstance(gate_expr, Var) and gate_expr.name.upper() in {"X", "Z"}:
                    opcode = {"X": "CX", "Z": "CZ"}[gate_expr.name.upper()]
                if control is not None and target is not None and opcode is not None:
                    operations.append(
                        CanonicalQpuOperation(
                            kind="gate",
                            provenance=provenance(stmt.span, "capply"),
                            source_node_id=source_node_id(stmt.span),
                            opcode=opcode,
                            qubits=(control, target),
                        )
                    )
                    state_qubits[state_name] = target
        if isinstance(stmt, ForEachStmt):
            count = register_sizes.get(getattr(stmt.collection, "name", ""))
            if count is None:
                continue
            for index in range(count):
                for body_stmt in stmt.body.stmts:
                    if not isinstance(body_stmt, ExprStmt) or not isinstance(body_stmt.expr, Call):
                        continue
                    call = body_stmt.expr
                    if not (isinstance(call.callee, Var) and call.callee.name == "apply"):
                        continue
                    if len(call.args) != 2:
                        continue
                    gate_expr = call.args[0]
                    opcode: str | None = None
                    parameter: str | float | None = None
                    if isinstance(gate_expr, Var) and gate_expr.name.upper() in gate_names:
                        opcode = gate_expr.name.upper()
                    elif isinstance(gate_expr, Call) and isinstance(gate_expr.callee, Var):
                        candidate = gate_expr.callee.name.upper()
                        if candidate in {"RX", "RY", "RZ"} and len(gate_expr.args) == 1:
                            opcode = candidate
                            arg = gate_expr.args[0]
                            if hasattr(arg, "value"):
                                parameter = float(arg.value)
                            elif isinstance(arg, Var):
                                parameter = parameter_bindings.get(arg.name, arg.name)
                    if opcode is not None:
                        operations.append(
                            CanonicalQpuOperation(
                                kind="gate",
                                provenance=provenance(body_stmt.span, "ForEach.apply"),
                                source_node_id=source_node_id(body_stmt.span),
                                opcode=opcode,
                                qubits=(layout.offsets[stmt.collection.name] + index,),
                                parameter=parameter,
                            )
                        )
        elif isinstance(stmt, Measure):
            measured_qubit = (
                state_qubits.get(stmt.expr.name, 0)
                if isinstance(stmt.expr, Var)
                else 0
            )
            operations.append(
                CanonicalQpuOperation(
                    kind="measure",
                    provenance=provenance(stmt.span, "Measure"),
                    source_node_id=source_node_id(stmt.span),
                    qubits=(measured_qubit,),
                )
            )
        elif (
            isinstance(stmt, StateBind)
            and stmt.ty is not None
            and stmt.ty.name == "Operator"
            and isinstance(stmt.expr, Call)
            and isinstance(stmt.expr.callee, Var)
            and stmt.expr.callee.name in {"qft", "iqft"}
            and stmt.expr.args
        ):
            register = getattr(stmt.expr.args[0], "name", "")
            size = register_sizes.get(register)
            if size is not None and size <= QPU_PROJECTION_MAX_QUBITS:
                operations.append(
                    CanonicalQpuOperation(
                        kind="qft",
                        provenance=provenance(stmt.span, stmt.expr.callee.name),
                        source_node_id=source_node_id(stmt.span),
                        size=size,
                        target_offset=layout.offsets.get(register, 0),
                        inverse=stmt.expr.callee.name == "iqft",
                    )
                )
        elif (
            isinstance(stmt, StateBind)
            and stmt.ty is not None
            and stmt.ty.name == "Operator"
            and isinstance(stmt.expr, Call)
            and isinstance(stmt.expr.callee, Var)
            and stmt.expr.callee.name in {"cqft", "ciqft"}
            and len(stmt.expr.args) == 2
        ):
            control_name = getattr(stmt.expr.args[0], "name", "")
            target_name = getattr(stmt.expr.args[1], "name", "")
            control_size = register_sizes.get(control_name)
            size = register_sizes.get(target_name)
            if (
                control_size == 1
                and size is not None
                and control_size + size <= QPU_PROJECTION_MAX_QUBITS
            ):
                operations.append(
                    CanonicalQpuOperation(
                        kind="cqft",
                        provenance=provenance(stmt.span, stmt.expr.callee.name),
                        source_node_id=source_node_id(stmt.span),
                        size=size,
                        control=layout.offsets.get(control_name, 0),
                        control_width=control_size,
                        target_offset=layout.offsets.get(target_name, control_size),
                        inverse=stmt.expr.callee.name == "ciqft",
                    )
                )
    logical_qubits = max(
        sum(register_sizes.values()),
        next_state_qubit,
        max(
            (
                layout.state_base + len(stmt.expr.seeds)
                for stmt in unit.main.body.stmts
                if isinstance(stmt, StateBind)
                and isinstance(stmt.expr, EvolveExpr)
            ),
            default=0,
        ),
    )
    projection_error = None
    if any(size > QPU_PROJECTION_MAX_QUBITS for size in register_sizes.values()):
        projection_error = (
            "E_QPU_RESOURCE_UNSUPPORTED: canonical QPU projection exceeds "
            f"{QPU_PROJECTION_MAX_QUBITS} logical qubits"
        )
    elif any(operation.kind == "unsupported" for operation in operations):
        projection_error = (
            "E_QPU_CANONICAL_PROJECTION_UNAVAILABLE:"
            "semantic_operation_projection_unavailable"
        )
    elif fourier_used_beyond_declaration(unit):
        projection_error = (
            "E_QPU_CANONICAL_PROJECTION_UNAVAILABLE:register_fourier_operator_use"
        )
    elif any(node.kind == "WhenExpr" for node in core.nodes):
        projection_error = (
            f"{MIXTURE_PROJECTION_REJECTION_CODE}:"
            f"{MIXTURE_PROJECTION_REJECTION_REASON}"
        )
    return CanonicalQpuProjection(logical_qubits, tuple(operations), projection_error)
