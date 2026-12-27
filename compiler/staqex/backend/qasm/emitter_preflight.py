"""Emitter: preflight."""

from __future__ import annotations
from ...ast_nodes import Call, EvolveExpr, FunDecl, StateBind, Var
from ...phase_checks import (
    QASM_VALUE_PHASE_MESSAGE,
    QASM_VALUE_PHASE_UNSUPPORTED,
    has_value_specific_phase,
)
from ...resource_enforcement import enforce_optional_budget
from .lower import qudit_capability_reject
from .topology import grid
from .emitter_inputs import _contains_var_named, _contains_fock_operator
from .emitter_rejections import _empty_rejection_circuit


def _budget_rejection(unit, resource_profile, resource_estimate):
    from .emitter import EmitResult

    decision = enforce_optional_budget(
        resource_profile,
        resource_estimate,
        lane="qasm",
    )
    if decision is not None:
        if not decision.continue_execution:
            notes = [str(diagnostic.get("message", "")) for diagnostic in decision.diagnostics]
            return EmitResult(
                qasm="",
                notes=notes,
                ok=False,
                circuit=_empty_rejection_circuit(
                    "SIMULATOR_RESOURCE_ERROR",
                    provenance={
                        "reason": "resource_budget_exceeded_before_allocation",
                        "source_evidence": {
                            "logical_qubits": resource_estimate.logical_qubits,
                            "estimated_bytes": resource_estimate.estimated_bytes,
                            "memory_limit_bytes": resource_profile.simulator.memory_limit_bytes,
                        },
                        "target_plan": None,
                    },
                ),
            )
    rejected = qudit_capability_reject(unit)
    if rejected is not None:
        return EmitResult(
            qasm="",
            notes=list(rejected.notes),
            ok=False,
            circuit=rejected,
        )
    return None


def _source_rejection(unit, main_body, user_fn_names):
    from .emitter import EmitResult

    if has_value_specific_phase(unit):
        return EmitResult(
            qasm="",
            notes=[f"{QASM_VALUE_PHASE_UNSUPPORTED}: {QASM_VALUE_PHASE_MESSAGE}"],
            ok=False,
            circuit=_empty_rejection_circuit(QASM_VALUE_PHASE_UNSUPPORTED),
        )
    user_fn_returns = {
        declaration.name: declaration.return_type.name
        for declaration in getattr(unit, "decls", ())
        if isinstance(declaration, FunDecl) and declaration.return_type is not None
    }
    operator_bindings = {
        statement.names[0]: statement.expr
        for statement in getattr(main_body, "stmts", ())
        if (
            isinstance(statement, StateBind)
            and statement.ty is not None
            and statement.ty.name == "Operator"
            and len(statement.names) == 1
        )
    }
    if any(
        isinstance(statement, StateBind)
        and isinstance(statement.expr, Call)
        and isinstance(statement.expr.callee, Var)
        and statement.expr.callee.name in user_fn_names
        and user_fn_returns.get(statement.expr.callee.name) == "State"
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
    if any(
        _contains_fock_operator(expression)
        for expression in operator_bindings.values()
    ):
        return EmitResult(
            qasm="",
            notes=[
                "E_QPU_CANONICAL_PROJECTION_UNAVAILABLE: Fock and grid "
                "Hamiltonians have no OpenQASM qubit projection."
            ],
            ok=False,
            circuit=_empty_rejection_circuit(
                "E_QPU_CANONICAL_PROJECTION_UNAVAILABLE"
            ),
        )
    for statement in getattr(main_body, "stmts", ()):
        if not isinstance(statement, StateBind) or not isinstance(statement.expr, EvolveExpr):
            continue
        if statement.expr.hamiltonian is not None and statement.expr.suzuki is None:
            hamiltonian = statement.expr.hamiltonian
            if isinstance(hamiltonian, Var):
                hamiltonian = operator_bindings.get(hamiltonian.name, hamiltonian)
            if not _contains_var_named(hamiltonian, "N"):
                return EmitResult(
                    qasm="",
                    notes=[
                        "QASM_TROTTER_STEPS_REQUIRED: emitting QASM for "
                        "`evolve ... under H for t` requires an explicit "
                        "step-count policy. Add `using Suzuki(order = 2, "
                        "steps = N)` or an explicit tolerance policy."
                    ],
                    ok=False,
                    circuit=_empty_rejection_circuit("QASM_TROTTER_STEPS_REQUIRED"),
                )
        if statement.expr.until_predicate is not None:
            return EmitResult(
                qasm="",
                notes=[
                    "E_QPU_UNSUPPORTED_CAPABILITY: dynamic evolve-until is "
                    "not supported by the static QPU IR"
                ],
                ok=False,
                circuit=_empty_rejection_circuit("E_QPU_UNSUPPORTED_CAPABILITY"),
            )
    return None
