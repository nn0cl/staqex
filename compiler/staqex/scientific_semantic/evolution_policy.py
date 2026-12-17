"""Scientific semantic evolution policy."""

from __future__ import annotations
from typing import TYPE_CHECKING, Any
from ..ast_nodes import EvolveExpr, LitFloat, LitInt, StateBind, Var
from ..backend.qasm.trotter import (
    TrotterError,
    compile_hamiltonian,
    eval_time_expr,
    resolve_suzuki_steps,
)
from ..stdlib.prelude import PRELUDE_CONSTANTS
from .model import ScientificSemanticIR
from .provenance import _source_node_id_for_span


def _build_lowering_policy(unit: Any, core: ScientificSemanticIR) -> dict[str, Any] | None:
    if unit.main is None:
        return None
    binds = [stmt for stmt in unit.main.body.stmts if isinstance(stmt, StateBind)]
    op_env: dict[str, Any] = {}
    scalars: dict[str, float] = {name: float(value) for name, value in PRELUDE_CONSTANTS.items()}
    evolves: list[EvolveExpr] = []
    for stmt in binds:
        if stmt.ty is not None and stmt.ty.name == "Operator" and len(stmt.names) == 1:
            op_env[stmt.names[0]] = stmt.expr
        elif stmt.ty is not None and stmt.ty.name in {"Float", "Int"} and len(stmt.names) == 1:
            if isinstance(stmt.expr, (LitFloat, LitInt)):
                scalars[stmt.names[0]] = float(stmt.expr.value)
        if isinstance(stmt.expr, EvolveExpr) and stmt.expr.suzuki is not None:
            evolves.append(stmt.expr)
    if not evolves:
        return None
    policy = evolves[0].suzuki
    assert policy is not None
    try:
        order = int(eval_time_expr(policy.order, scalars))
    except (TrotterError, TypeError, ValueError):
        return None
    if order not in {2, 4}:
        return None
    steps: int | None = None
    tolerance: float | None = None
    if isinstance(policy.steps, LitInt):
        steps = int(policy.steps.value)
    elif isinstance(policy.steps, Var):
        value = scalars.get(policy.steps.name)
        steps = int(value) if value is not None else None
    if isinstance(policy.tolerance, (LitInt, LitFloat)):
        tolerance = float(policy.tolerance.value)
    if steps is None and tolerance is not None:
        ev = evolves[0]
        if ev.duration is None or ev.hamiltonian is None:
            return None
        try:
            duration = eval_time_expr(ev.duration, scalars)
            terms = compile_hamiltonian(
                ev.hamiltonian,
                env=op_env,
                scalars=scalars,
                n_qubits=max(1, len(ev.seeds)),
            )
            steps = resolve_suzuki_steps(policy, terms, duration, scalars)
        except TrotterError:
            return None
    if steps is None:
        return None
    source_node_id = _source_node_id_for_span(core, evolves[0].span)
    return {
        "algorithm": "Suzuki",
        "order": order,
        "steps": steps,
        "error_mode": policy.error_mode if tolerance is not None else None,
        "tolerance_target": tolerance,
        "source_node_id": source_node_id,
        "source_span": (evolves[0].span.line, evolves[0].span.col),
        "provenance": {
            "source": "sqx",
            "line": evolves[0].span.line,
            "col": evolves[0].span.col,
            "source_node_id": source_node_id,
        },
    }


def _build_explicit_evolution(unit: Any, core: ScientificSemanticIR) -> dict[str, Any] | None:
    if unit.main is None:
        return None
    for stmt in unit.main.body.stmts:
        if not (
            isinstance(stmt, StateBind)
            and isinstance(stmt.expr, EvolveExpr)
            and stmt.expr.explicit_transform
        ):
            continue
        expr = stmt.expr
        source_node_id = _source_node_id_for_span(core, expr.span)
        return {
            "source_span": (expr.span.line, expr.span.col),
            "source_node_id": source_node_id,
            "provenance": {
                "source": "sqx",
                "line": expr.span.line,
                "col": expr.span.col,
                "source_node_id": source_node_id,
            },
            "source_node_kind": "EvolveExpr",
            "realization": "target_profile_required",
            "approximation_policy": "target_owned",
            "capability_decision": "deferred_to_target_lowering",
        }
    return None
