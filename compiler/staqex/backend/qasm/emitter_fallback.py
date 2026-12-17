"""Emitter: fallback."""

from __future__ import annotations
from ...ast_nodes import Call, StateBind, Var
from ...qpu_ir import qpu_ir_diagnostics
from .emitter_inputs import _has_executable_canonical_instructions
from .emitter_rejections import _empty_rejection_circuit


def _projection_failure(unit, semantic_ir, canonical, main_body, user_fn_names):
    from .emitter import EmitResult

    has_executable_instructions = _has_executable_canonical_instructions(canonical)
    if not has_executable_instructions:
        if any(
            isinstance(statement, StateBind)
            and statement.ty is not None
            and statement.ty.name == "QubitRegister"
            for statement in getattr(main_body, "stmts", ())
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
        if any(
            isinstance(statement, StateBind)
            and isinstance(statement.expr, Call)
            and isinstance(statement.expr.callee, Var)
            and statement.expr.callee.name in user_fn_names
            for statement in getattr(main_body, "stmts", ())
        ):
            return EmitResult(
                qasm="",
                notes=[
                    "QASM_FUNCTION_CALL_UNSUPPORTED: Emitting QASM for "
                    "function calls is currently unsupported. Please "
                    "inline the function logic manually."
                ],
                ok=False,
                circuit=_empty_rejection_circuit("QASM_FUNCTION_CALL_UNSUPPORTED"),
            )
    if has_executable_instructions:
        return EmitResult(
            qasm="",
            notes=[
                "E_QPU_CANONICAL_FINITE_PROJECTION_UNAVAILABLE: canonical "
                "instructions cannot be emitted without a matching projection"
            ],
            ok=False,
            circuit=_empty_rejection_circuit(
                "E_QPU_CANONICAL_FINITE_PROJECTION_UNAVAILABLE",
                provenance={
                    "reason": "canonical_instruction_projection_unavailable",
                    "target_plan": None,
                },
            ),
        )
    if canonical.get("lowering_policy") is not None or canonical.get(
        "binder_lowering"
    ):
        return EmitResult(
            qasm="",
            notes=[
                "E_QPU_CANONICAL_FINITE_PROJECTION_UNAVAILABLE: finite "
                "canonical projection produced no executable instructions"
            ],
            ok=False,
            circuit=_empty_rejection_circuit(
                "E_QPU_CANONICAL_FINITE_PROJECTION_UNAVAILABLE",
                provenance={
                    "reason": "canonical_instruction_projection_unavailable",
                    "target_plan": None,
                },
            ),
        )
    diagnostics = qpu_ir_diagnostics(
        unit,
        canonical.get("canonical_semantic_ir"),
    )
    if diagnostics:
        first = diagnostics[0]
        diagnostic_code = str(first.get("code", ""))
        if diagnostic_code.startswith("E_ALGORITHM_PLAN_CANONICAL_PROVENANCE"):
            diagnostic_code = "E_QPU_CANONICAL_PROJECTION_UNAVAILABLE"
        source_node_id = next(
            (
                node.node_id
                for node in semantic_ir.nodes
                if node.kind == "Limit"
            ),
            "",
        )
        return EmitResult(
            qasm="",
            notes=[str(first.get("message", first.get("code", "")))],
            ok=False,
            circuit=_empty_rejection_circuit(
                diagnostic_code or "E_QPU_UNSUPPORTED_CAPABILITY",
                provenance={
                    "reason": "missing_finite_realization"
                    if source_node_id
                    else "canonical_projection_rejected",
                    "source_node_id": source_node_id,
                    "target_plan": None,
                },
            ),
        )
    if canonical.get("explicit_evolution") is None:
        code = "E_QPU_CANONICAL_PROJECTION_UNAVAILABLE"
        message = (
            "E_QPU_CANONICAL_PROJECTION_UNAVAILABLE: no executable "
            "canonical QPU projection is available"
        )
    else:
        code = "E_QPU_CANONICAL_PROVENANCE"
        message = (
            "E_QPU_CANONICAL_PROVENANCE: no executable canonical "
            "ordinary-gate projection is available"
        )
    return EmitResult(
        qasm="",
        notes=[message],
        ok=False,
        circuit=_empty_rejection_circuit(code),
    )
