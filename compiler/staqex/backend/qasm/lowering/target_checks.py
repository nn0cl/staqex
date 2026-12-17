"""Lowering target checks."""

from __future__ import annotations
from ....ast_nodes import (
    BinOp,
    Call,
    Coin,
    CompilationUnit,
    EvolveExpr,
    OpExpr,
    StateBind,
    TypeRef,
    Var,
    WhenExpr,
)
from ....ast_nodes import OpBin, OpBinder
from ..circuit import Circuit
from ....scientific_semantic.limits import (
    MIXTURE_PROJECTION_REJECTION_CODE,
    MIXTURE_PROJECTION_REJECTION_REASON,
)
from .capabilities import (
    QASM_EVOLVE_UNTIL_UNSUPPORTED,
    EVOLUTION_TARGET_UNSUPPORTED,
    EvolutionTargetProfile,
    UNSUPPORTED_LOCAL_DIMENSION,
    _UNSUPPORTED_LOCAL_DIMENSION_MESSAGE,
    _QUDIT_TYPE_NAMES,
)
from .evolution_circuit import _generic_explicit_provenance, _explicit_provenance
from .allocation import _rejected_target_circuit


def _type_ref_mentions_qudit(ref: TypeRef | None) -> bool:
    if ref is None:
        return False
    if ref.name in _QUDIT_TYPE_NAMES:
        return True
    return any(_type_ref_mentions_qudit(arg) for arg in ref.args)


def qudit_capability_reject(unit: CompilationUnit) -> Circuit | None:
    """Reject units that declare qudit carriers before qubit QASM lowering."""
    if unit.main is None:
        return None
    for stmt in unit.main.body.stmts:
        if isinstance(stmt, StateBind) and _type_ref_mentions_qudit(stmt.ty):
            return Circuit(
                n_qubits=0,
                n_bits=0,
                gates=[],
                notes=[_UNSUPPORTED_LOCAL_DIMENSION_MESSAGE],
                reject_code=UNSUPPORTED_LOCAL_DIMENSION,
                provenance={
                    "reason": "unsupported_local_dimension",
                    "source_node_id": f"ast:{stmt.span.line}:{stmt.span.col}",
                    "target_plan": None,
                },
                allocation_started=False,
                allocated_qubits=(),
                partial_program=None,
            )
    return None


def explicit_evolution_capability_reject(
    unit: CompilationUnit,
    target_profile: EvolutionTargetProfile | None,
) -> Circuit | None:
    """Reject before allocation so unsupported evolution cannot leak a
    partially lowered circuit."""
    if unit.main is None:
        return None
    binds_by_name = {
        stmt.names[0]: stmt.expr
        for stmt in unit.main.body.stmts
        if isinstance(stmt, StateBind) and len(stmt.names) == 1
    }
    def has_binder(expr: object) -> bool:
        if isinstance(expr, OpBinder):
            return True
        if isinstance(expr, OpBin):
            return has_binder(expr.lhs) or has_binder(expr.rhs)
        return False

    def exponential_hamiltonian_has_binder(expr: Call) -> bool:
        """Inspect only operator bindings referenced by this exponential."""
        if not expr.args:
            return False

        def walk(value: object) -> bool:
            if isinstance(value, Var):
                bound = binds_by_name.get(value.name)
                return has_binder(bound)
            if isinstance(value, (list, tuple)):
                return any(walk(item) for item in value)
            if isinstance(value, (BinOp, Call)):
                fields = (value.lhs, value.rhs) if isinstance(value, BinOp) else (
                    value.args,
                    value.kwargs or (),
                )
                return any(walk(item) for item in fields)
            return False

        return walk(expr.args[0])
    for stmt in unit.main.body.stmts:
        if not (
            isinstance(stmt, StateBind)
            and isinstance(stmt.expr, EvolveExpr)
            and stmt.expr.explicit_transform
        ):
            continue
        if stmt.expr.until_predicate is not None:
            return _rejected_target_circuit(
                QASM_EVOLVE_UNTIL_UNSUPPORTED,
                _generic_explicit_provenance(stmt, "until_requires_dynamic_target"),
            )
        result = stmt.expr.body.result if stmt.expr.body is not None else None
        source_name = result.lhs.name if isinstance(result, BinOp) and isinstance(result.lhs, Var) else None
        source_expr = binds_by_name.get(source_name or "")
        state_name = result.rhs.name if isinstance(result, BinOp) and isinstance(result.rhs, Var) else None
        state_expr = binds_by_name.get(state_name or "")
        if (
            isinstance(source_expr, Call)
            and isinstance(source_expr.callee, Var)
            and source_expr.callee.name == "exp"
            and not exponential_hamiltonian_has_binder(source_expr)
        ):
            explicit_finite_policy = target_profile is not None and (
                target_profile.suzuki_order != 2
                or target_profile.suzuki_steps != 1
                or target_profile.limit_realization_method is not None
                or target_profile.limit_order is not None
                or target_profile.limit_steps is not None
                or target_profile.limit_error_budget is not None
            )
            if not explicit_finite_policy:
                return _rejected_target_circuit(
                    "E_QPU_CANONICAL_FINITE_EVOLUTION_UNSUPPORTED",
                    _explicit_provenance(
                        stmt,
                        "finite_projection_unavailable",
                        "exp(-i * H * duration / hbar)",
                    ),
                )
        if isinstance(state_expr, WhenExpr):
            return _rejected_target_circuit(
                MIXTURE_PROJECTION_REJECTION_CODE,
                _explicit_provenance(
                    stmt,
                    MIXTURE_PROJECTION_REJECTION_REASON,
                    "Coin/Mix/when mixture",
                ),
            )
        if isinstance(source_expr, OpExpr) and getattr(source_expr, "op", None) == "*":
            left_value = getattr(getattr(source_expr, "lhs", None), "value", None)
            if isinstance(left_value, (int, float)) and left_value not in {1, -1}:
                return _rejected_target_circuit(
                    "E_QPU_UNSUPPORTED_CAPABILITY",
                    _explicit_provenance(stmt, "non_unitary_target", "mathematical operator product"),
                )
        if target_profile is None:
            return _rejected_target_circuit(
                EVOLUTION_TARGET_UNSUPPORTED,
                _generic_explicit_provenance(stmt, "target_profile_required"),
            )
        if target_profile.realization_mode != "approximate":
            return _rejected_target_circuit(
                EVOLUTION_TARGET_UNSUPPORTED,
                _generic_explicit_provenance(stmt, "unsupported_realization_mode"),
            )
    return None
