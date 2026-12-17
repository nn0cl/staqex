"""Lowering allocation."""

from __future__ import annotations
from ....ast_nodes import (
    BinOp,
    Call,
    Coin,
    CompilationUnit,
    Dirac,
    EvolveExpr,
    ForEachStmt,
    KetLit,
    StateBind,
    Var,
    WhenExpr,
)
from ....ast_nodes import OpBin, OpBinder
from ..circuit import Circuit
from .capabilities import EVOLUTION_TARGET_UNSUPPORTED, EvolutionTargetProfile
from .gate_patterns import _static_register_size


def register_resource_budget_reject(
    unit: CompilationUnit,
    target_profile: EvolutionTargetProfile | None,
) -> Circuit | None:
    """Reject statically allocatable qubits before lowering allocates wires."""
    if target_profile is None or target_profile.resource_budget_qubits is None:
        return None
    if unit.main is None:
        return None
    binds_by_name = {
        stmt.names[0]: stmt.expr
        for stmt in unit.main.body.stmts
        if isinstance(stmt, StateBind) and len(stmt.names) == 1
    }

    def references_binder(value: object) -> bool:
        if isinstance(value, Var):
            bound = binds_by_name.get(value.name)
            return isinstance(bound, OpBinder) or (
                isinstance(bound, OpBin)
                and (references_binder(bound.lhs) or references_binder(bound.rhs))
            )
        if isinstance(value, OpBinder):
            return True
        if isinstance(value, OpBin):
            return references_binder(value.lhs) or references_binder(value.rhs)
        if isinstance(value, (BinOp, Call)):
            fields = (value.lhs, value.rhs) if isinstance(value, BinOp) else (
                value.args,
                value.kwargs or (),
            )
            return any(references_binder(item) for item in fields)
        if isinstance(value, (list, tuple)):
            return any(references_binder(item) for item in value)
        return False

    # The finite binder path owns its own domain/mapping/budget estimate.  Do
    # not let the generic state preflight replace that more precise evidence.
    for stmt in unit.main.body.stmts:
        if not (
            isinstance(stmt, StateBind)
            and isinstance(stmt.expr, EvolveExpr)
            and stmt.expr.explicit_transform
            and stmt.expr.body is not None
            and isinstance(stmt.expr.body.result, BinOp)
        ):
            continue
        result = stmt.expr.body.result
        source = binds_by_name.get(result.lhs.name) if isinstance(result.lhs, Var) else None
        if isinstance(source, Call) and isinstance(source.callee, Var) and source.callee.name == "exp":
            if references_binder(source.args[0]) if source.args else False:
                return None
    register_sizes: dict[str, int] = {}
    required = 0
    evidence: dict[str, object] | None = None
    for stmt in unit.main.body.stmts:
        if not (
            isinstance(stmt, StateBind)
            and stmt.ty is not None
            and stmt.ty.name == "QubitRegister"
            and len(stmt.ty.args) == 1
            and len(stmt.names) == 1
        ):
            continue
        size = getattr(stmt.ty.args[0], "name", "")
        if not str(size).isdigit():
            continue
        register_sizes[stmt.names[0]] = int(size)
        required += int(size)
        evidence = {
            "source_node_id": f"ast:{stmt.span.line}:{stmt.span.col}",
            "required_qubits": required,
        }
    for stmt in unit.main.body.stmts:
        if isinstance(stmt, ForEachStmt):
            size = _static_register_size(stmt.collection, register_sizes)
            if size is not None and not (
                isinstance(stmt.collection, Var)
                and stmt.collection.name in register_sizes
            ):
                required += size
                evidence = {
                    "source_node_id": f"ast:{stmt.span.line}:{stmt.span.col}",
                    "required_qubits": required,
                }
        if not isinstance(stmt, StateBind) or len(stmt.names) != 1:
            continue
        if stmt.ty is not None and stmt.ty.name == "QubitRegister":
            continue
        if isinstance(stmt.expr, (KetLit, Coin, Dirac, WhenExpr)):
            required += 1
            evidence = {
                "source_node_id": f"ast:{stmt.span.line}:{stmt.span.col}",
                "required_qubits": required,
            }
    if required <= target_profile.resource_budget_qubits:
        return None
    return _rejected_resource_budget_circuit(
        EVOLUTION_TARGET_UNSUPPORTED,
        f"required {required} qubits exceeds target budget {target_profile.resource_budget_qubits}",
        provenance={
            "reason": "resource_budget_exceeded_before_allocation",
            "source_evidence": evidence,
            "target_plan": None,
        },
    )


def _rejected_target_circuit(code: str, provenance: dict[str, object]) -> Circuit:
    provenance = dict(provenance)
    return Circuit(
        n_qubits=0,
        n_bits=0,
        gates=[],
        notes=[f"{code}: target realization rejected before allocation"],
        reject_code=code,
        provenance=provenance,
    )


def _rejected_resource_budget_circuit(
    code: str,
    message: str,
    *,
    provenance: dict[str, object] | None = None,
) -> Circuit:
    """Reject before allocation without leaking partial target evidence."""
    return Circuit(
        n_qubits=0,
        n_bits=0,
        gates=[],
        notes=[f"{code}: {message}"],
        reject_code=code,
        provenance=provenance,
        allocation_started=False,
        allocated_qubits=(),
        partial_program=None,
    )
