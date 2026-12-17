"""Lowering formal limits."""

from __future__ import annotations
from ....ast_nodes import (
    BinOp,
    Call,
    CompilationUnit,
    EvolveExpr,
    Expr,
    LitInt,
    OpExpr,
    StateBind,
    SuzukiPolicy,
    Var,
)
from ..circuit import Circuit, Gate
from ..trotter import TrotterError
from .capabilities import EVOLUTION_TARGET_UNSUPPORTED, EvolutionTargetProfile
from .allocation import _rejected_target_circuit


def formal_limit_capability_reject(
    unit: CompilationUnit,
    target_profile: EvolutionTargetProfile | None = None,
) -> Circuit | None:
    """Preserve a written formal Limit and reject it before target allocation."""
    explicit_source_names = {
        source.name
        for statement in (unit.main.body.stmts if unit.main is not None else ())
        if isinstance(statement, StateBind)
        and isinstance(statement.expr, Call)
        and isinstance(statement.expr.callee, Var)
        and statement.expr.callee.name == "Realize"
        for key, source in (statement.expr.kwargs or ())
        if key == "source" and isinstance(source, Var)
    }
    explicit_limit_spans = {
        (statement.expr.span.line, statement.expr.span.col)
        for statement in (unit.main.body.stmts if unit.main is not None else ())
        if isinstance(statement, StateBind)
        and statement.names
        and statement.names[0] in explicit_source_names
        and isinstance(statement.expr, Call)
        and isinstance(statement.expr.callee, Var)
        and statement.expr.callee.name == "Limit"
    }

    def walk(value):
        if isinstance(value, Call) and isinstance(value.callee, Var):
            if value.callee.name == "Limit":
                if (value.span.line, value.span.col) in explicit_limit_spans:
                    return None
                method = target_profile.limit_realization_method if target_profile else None
                order = target_profile.limit_order if target_profile else None
                steps = target_profile.limit_steps if target_profile else None
                error_budget = target_profile.limit_error_budget if target_profile else None
                provenance = {
                    "source_span": value.span,
                    "source_transform": "Limit product of infinitesimal steps",
                    "state_shape": "Operator",
                    "realization_kind": "rejected",
                    "realization_policy": "finite_policy_required",
                    "approximation_order_or_null": None,
                    "approximation_steps_or_null": None,
                    "error_budget_or_null": None,
                    "resource_estimate_or_null": None,
                    "capability_rejection_or_null": "EVOLUTION_REALIZATION_REQUIRED",
                    "reason": "missing_finite_realization",
                    "source_node_id": f"ast:{value.span.line}:{value.span.col}",
                }
                if method is not None or order is not None or steps is not None:
                    provenance.update(
                        {
                            "limit_method": method,
                            "limit_order": order,
                            "limit_steps": steps,
                            "limit_error_budget": error_budget,
                        }
                    )
                return _rejected_target_circuit(
                    "EVOLUTION_REALIZATION_REQUIRED", provenance
                )
        if isinstance(value, (list, tuple)):
            for item in value:
                result = walk(item)
                if result is not None:
                    return result
        elif hasattr(value, "__dict__"):
            for child in vars(value).values():
                result = walk(child)
                if result is not None:
                    return result
        return None

    return walk(unit.main.body if unit.main is not None else None)


def _limit_source_for_bind(
    bind: StateBind,
    binds: list[StateBind],
    source_operator_env: dict[str, OpExpr],
) -> Call | None:
    ev = bind.expr
    if not (isinstance(ev, EvolveExpr) and ev.body is not None):
        return None
    result = ev.body.result
    if not (isinstance(result, BinOp) and isinstance(result.lhs, Var)):
        return None
    source = source_operator_env.get(result.lhs.name)
    if isinstance(source, Call) and isinstance(source.callee, Var) and source.callee.name == "Limit":
        return source
    if isinstance(source, Call) and isinstance(source.callee, Var) and source.callee.name == "Realize":
        for key, value in source.kwargs or ():
            if key == "source" and isinstance(value, Var):
                formal = source_operator_env.get(value.name)
                if isinstance(formal, Call) and isinstance(formal.callee, Var) and formal.callee.name == "Limit":
                    return formal
    return None


def _realize_call_for_bind(
    bind: StateBind, source_operator_env: dict[str, OpExpr]
) -> Call | None:
    ev = bind.expr
    if not (isinstance(ev, EvolveExpr) and ev.body is not None):
        return None
    result = ev.body.result
    if not (isinstance(result, BinOp) and isinstance(result.lhs, Var)):
        return None
    source = source_operator_env.get(result.lhs.name)
    if isinstance(source, Call) and isinstance(source.callee, Var):
        if source.callee.name == "Realize":
            return source
    return None


def _profile_from_realize(
    realize: Call, target: EvolutionTargetProfile
) -> EvolutionTargetProfile:
    values = dict(realize.kwargs or ())

    def literal(name: str):
        return getattr(values.get(name), "value", None)

    return EvolutionTargetProfile(
        suzuki_order=target.suzuki_order,
        suzuki_steps=target.suzuki_steps,
        realization_mode=target.realization_mode,
        resource_budget_qubits=target.resource_budget_qubits,
        capability_limitations=target.capability_limitations,
        register_mapping=target.register_mapping,
        limit_realization_method=literal("method"),
        limit_order=literal("order"),
        limit_steps=literal("steps"),
        limit_error_budget=literal("error_budget"),
    )


def _limit_formula_parts(limit: Call) -> tuple[Expr, Expr] | None:
    if len(limit.args) != 1:
        return None
    formula = limit.args[0]
    if not (isinstance(formula, BinOp) and formula.op == "^"):
        return None
    value = formula.lhs
    if isinstance(value, BinOp) and value.op == "-":
        value = value.rhs
    if not (isinstance(value, BinOp) and value.op == "/"):
        return None
    numerator = value.lhs
    if not (isinstance(numerator, BinOp) and numerator.op == "*"):
        return None
    left = numerator.lhs
    if not (isinstance(left, BinOp) and left.op == "*"):
        return None
    h_term = left.rhs
    duration = numerator.rhs
    if not isinstance(h_term, Var):
        return None
    return h_term, duration


def _lower_formal_limit(
    bind: StateBind,
    limit: Call,
    qubit_of: dict[str, int],
    alloc,
    op_env: dict[str, OpExpr],
    scalars: dict[str, float],
    profile: EvolutionTargetProfile,
) -> tuple[list[Gate], dict[str, object]]:
    from .evolution_circuit import _lower_evolve_under

    parts = _limit_formula_parts(limit)
    if parts is None:
        raise TrotterError(
            EVOLUTION_TARGET_UNSUPPORTED,
            "formal Limit has no supported finite product shape",
        )
    h_term, duration = parts
    result = bind.expr.body.result  # type: ignore[union-attr]
    assert isinstance(result, BinOp) and isinstance(result.rhs, Var)
    order = 1 if profile.limit_realization_method == "product" else profile.limit_order
    assert profile.limit_steps is not None
    policy_span = limit.span
    synthetic = EvolveExpr(
        seeds=[result.rhs],
        times=1,
        body=None,
        span=limit.span,
        duration=duration,
        hamiltonian=h_term,
        suzuki=SuzukiPolicy(
            order=LitInt(value=order or 1, span=policy_span),
            steps=LitInt(value=profile.limit_steps, span=policy_span),
            tolerance=None,
            error_mode=None,
            span=policy_span,
        ),
    )
    synthetic_bind = StateBind(
        names=bind.names,
        expr=synthetic,
        span=bind.span,
        ty=bind.ty,
    )
    gates = _lower_evolve_under(
        synthetic_bind, qubit_of, alloc, op_env, scalars
    )
    provenance = {
        "source_span": limit.span,
        "source_transform": "Limit product of infinitesimal steps",
        "state_shape": "State",
        "realization_kind": "approximate",
        "realization_policy": "finite_limit",
        "limit_method": profile.limit_realization_method,
        "limit_order": order,
        "limit_steps": profile.limit_steps,
        "limit_error_budget": profile.limit_error_budget,
        "approximation_order_or_null": order,
        "approximation_steps_or_null": profile.limit_steps,
        "error_budget_or_null": profile.limit_error_budget,
        "resource_estimate_or_null": {
            "qubits": max(qubit_of.values(), default=-1) + 1,
            "gates": len(gates),
        },
        "capability_rejection_or_null": None,
    }
    return gates, provenance
