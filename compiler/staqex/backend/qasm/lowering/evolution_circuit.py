"""Lowering evolution circuit."""

from __future__ import annotations
import re
from ....ast_nodes import (
    BinOp,
    Call,
    EvolveExpr,
    LitFloat,
    LitInt,
    OpExpr,
    StateBind,
    Span,
    SuzukiPolicy,
    Var,
)
from ....ast_nodes import OpBin, OpBinder
from ..circuit import Circuit, Gate
from ..trotter import (
    TrotterError,
    compile_hamiltonian,
    eval_time_expr,
    suzuki_gates,
    resolve_suzuki_order,
    resolve_suzuki_steps,
)
from .capabilities import (
    QASM_TROTTER_STEPS_REQUIRED,
    EVOLUTION_TARGET_UNSUPPORTED,
    EVOLUTION_MAPPING_MISSING,
    EvolutionTargetProfile,
)
from .formal_limits import _limit_formula_parts
from .allocation import _rejected_target_circuit, _rejected_resource_budget_circuit


def _lower_explicit_evolve(
    bind: StateBind,
    qubit_of: dict[str, int],
    alloc,
    op_env: dict[str, OpExpr],
    scalars: dict[str, float],
    profile: EvolutionTargetProfile,
) -> list[Gate]:
    ev = bind.expr
    assert isinstance(ev, EvolveExpr) and ev.body is not None
    result = ev.body.result
    if not (isinstance(result, BinOp) and result.op == "*"):
        raise TrotterError(
            EVOLUTION_TARGET_UNSUPPORTED,
            "explicit QPU lowering requires `propagator * state`",
        )
    propagator = result.lhs
    if isinstance(propagator, Var):
        propagator = op_env.get(propagator.name)
    if not (
        isinstance(propagator, Call)
        and isinstance(propagator.callee, Var)
        and propagator.callee.name == "exp"
        and len(propagator.args) == 1
    ):
        raise TrotterError(
            EVOLUTION_TARGET_UNSUPPORTED,
            "QPU lowering requires a canonical explicit exponential propagator",
        )
    exponent = propagator.args[0]
    if not (
        isinstance(exponent, BinOp)
        and exponent.op == "/"
        and isinstance(exponent.lhs, BinOp)
        and exponent.lhs.op == "*"
        and isinstance(exponent.lhs.lhs, BinOp)
            and exponent.lhs.lhs.op == "*"
    ):
        raise TrotterError(
            EVOLUTION_TARGET_UNSUPPORTED,
            "QPU lowering requires `exp(-i * H * duration / hbar)`",
        )
    signed_i = exponent.lhs.lhs.lhs
    if not (
        isinstance(signed_i, BinOp)
        and signed_i.op == "-"
        and isinstance(signed_i.rhs, Var)
        and signed_i.rhs.name == "i"
        and isinstance(signed_i.lhs, LitFloat)
        and signed_i.lhs.value == 0.0
    ):
        raise TrotterError(
            EVOLUTION_TARGET_UNSUPPORTED,
            "QPU lowering refuses an exponential whose written phase is not `-i`",
        )
    if not (isinstance(exponent.rhs, Var) and exponent.rhs.name == "hbar"):
        raise TrotterError(
            EVOLUTION_TARGET_UNSUPPORTED,
            "QPU lowering requires the written denominator `hbar`",
        )
    hamiltonian = exponent.lhs.lhs.rhs
    duration = exponent.lhs.rhs
    policy_span = Span(line=ev.span.line, col=ev.span.col)
    policy = SuzukiPolicy(
        order=LitInt(value=profile.suzuki_order, span=policy_span),
        steps=LitInt(value=profile.suzuki_steps, span=policy_span),
        tolerance=None,
        error_mode=None,
        span=policy_span,
    )
    lowered = EvolveExpr(
        seeds=[result.rhs],
        times=1,
        body=None,
        span=ev.span,
        duration=duration,
        hamiltonian=hamiltonian,
        suzuki=policy,
    )
    lowered_bind = StateBind(
        names=bind.names,
        expr=lowered,
        span=bind.span,
        ty=bind.ty,
    )
    return _lower_evolve_under(lowered_bind, qubit_of, alloc, op_env, scalars)


def _explicit_target_rejection(
    bind: StateBind,
    binds: list[StateBind],
    source_operator_env: dict[str, OpExpr],
    profile: EvolutionTargetProfile,
) -> Circuit | None:
    """Preflight typed mapping and budget before any QPU allocation."""
    ev = bind.expr
    assert isinstance(ev, EvolveExpr) and ev.body is not None
    result = ev.body.result
    propagator_name = result.lhs.name if isinstance(result, BinOp) and isinstance(result.lhs, Var) else None
    propagator = next(
        (b.expr for b in binds if propagator_name and b.names == [propagator_name]),
        None,
    )
    h_name = None
    if (
        isinstance(propagator, Call)
        and isinstance(propagator.callee, Var)
        and propagator.callee.name == "Realize"
    ):
        source_name = next(
            (value.name for key, value in propagator.kwargs or ()
             if key == "source" and isinstance(value, Var)),
            None,
        )
        formal = source_operator_env.get(source_name or "")
        if isinstance(formal, Call) and isinstance(formal.callee, Var) and formal.callee.name == "Limit":
            parts = _limit_formula_parts(formal)
            h_name = parts[0].name if parts and isinstance(parts[0], Var) else None
    elif isinstance(propagator, Call) and propagator.args:
        exponent = propagator.args[0]
        if isinstance(exponent, BinOp) and isinstance(exponent.lhs, BinOp):
            h_term = exponent.lhs.lhs.rhs if isinstance(exponent.lhs.lhs, BinOp) else None
            h_name = h_term.name if isinstance(h_term, Var) else None
    source_h = source_operator_env.get(h_name or "")
    binder = _find_operator_binder(source_h)
    if binder is None:
        return None
    domain = binder.domain
    start = getattr(getattr(domain, "start", None), "value", None)
    end = getattr(getattr(domain, "end", None), "value", None)
    qubits = int(end - start + 1) if isinstance(start, (int, float)) and isinstance(end, (int, float)) else 0
    domain_text = f"{int(start)}..{int(end)}" if qubits else "unknown"
    mapping = profile.register_mapping or {}
    acting_register = mapping.get(binder.kind)
    estimate = {"qubits": qubits, "gates": max(qubits, 1)}
    provenance = {
        "source_span": bind.span,
        "source_transform": "exp(-i * H * duration / hbar) * State",
        "state_shape": "State",
        "realization_kind": "rejected",
        "realization_policy": "approximate_suzuki",
        "binder_kind": binder.kind,
        "binder_domain": domain_text,
        "bound_symbols": [binder.variable],
        "acting_register": acting_register or "missing",
        "operator_family": "PauliSum",
        "register_mapping": acting_register or "missing",
        "approximation_order_or_null": profile.suzuki_order,
        "approximation_steps_or_null": profile.suzuki_steps,
        "error_budget_or_null": None,
        "resource_estimate_or_null": estimate,
        "resource_budget": {"qubits": profile.resource_budget_qubits},
        "capability_rejection_or_null": None,
    }
    mapping_match = (
        re.fullmatch(r"q\[(\d+)\.\.(\d+)\]", acting_register)
        if acting_register
        else None
    )
    mapping_covers_domain = bool(
        mapping_match
        and qubits
        and int(mapping_match.group(1)) == int(start)
        and int(mapping_match.group(2)) == int(end)
    )
    if not mapping_covers_domain:
        provenance["capability_rejection_or_null"] = EVOLUTION_MAPPING_MISSING
        return _rejected_target_circuit(EVOLUTION_TARGET_UNSUPPORTED, provenance)
    if profile.resource_budget_qubits is not None and qubits > profile.resource_budget_qubits:
        return _rejected_resource_budget_circuit(
            EVOLUTION_TARGET_UNSUPPORTED,
            f"required {qubits} qubits exceeds target budget {profile.resource_budget_qubits}",
            provenance={
                "reason": "resource_budget_exceeded_before_allocation",
                "source_evidence": {
                    "source_node_id": f"ast:{bind.span.line}:{bind.span.col}",
                    "required_qubits": qubits,
                    "resource_budget_qubits": profile.resource_budget_qubits,
                },
                "target_plan": None,
            },
        )
    return None


def _find_operator_binder(expr: OpExpr | None) -> OpBinder | None:
    if isinstance(expr, OpBinder):
        return expr
    if isinstance(expr, OpBin):
        return _find_operator_binder(expr.lhs) or _find_operator_binder(expr.rhs)
    return None


def _generic_explicit_provenance(
    bind: StateBind, rejection: str
) -> dict[str, object]:
    return {
        "source_span": bind.span,
        "source_transform": "explicit operator * state",
        "state_shape": "State",
        "realization_kind": "rejected",
        "realization_policy": "target_capability_required",
        "approximation_order_or_null": None,
        "approximation_steps_or_null": None,
        "error_budget_or_null": None,
        "resource_estimate_or_null": None,
        "capability_rejection_or_null": rejection,
        "reason": rejection,
        "source_node_id": f"ast:{bind.span.line}:{bind.span.col}",
    }


def _explicit_provenance(
    bind: StateBind, reason: str, source_transform: str
) -> dict[str, object]:
    provenance = _generic_explicit_provenance(bind, reason)
    provenance["source_transform"] = source_transform
    provenance["reason"] = reason
    return provenance


def _lower_evolve_under(
    bind: StateBind,
    qubit_of: dict[str, int],
    alloc,
    op_env: dict[str, OpExpr],
    scalars: dict[str, float],
) -> list[Gate]:
    """Lower `state (…)= evolve (…) under H for t` via first-order Pauli Trotter."""
    ev = bind.expr
    assert isinstance(ev, EvolveExpr) and ev.hamiltonian is not None
    names = bind.names
    # Ensure seed wires exist (allocate |0⟩ idle if missing).
    site_qubits: list[int] = []
    for i, name in enumerate(names):
        if name in qubit_of:
            site_qubits.append(qubit_of[name])
        elif i < len(ev.seeds) and isinstance(ev.seeds[i], Var):
            src = ev.seeds[i].name
            if src in qubit_of:
                q = qubit_of[src]
            else:
                q = alloc(src)
            qubit_of[name] = q
            site_qubits.append(q)
        else:
            site_qubits.append(alloc(name))
    n_qubits = len(site_qubits)
    if ev.duration is None:
        raise TrotterError(
            "QASM_TROTTER_BAD_TIME",
            "hamiltonian evolve requires `under H for t`",
        )
    t = eval_time_expr(ev.duration, scalars)
    terms = compile_hamiltonian(
        ev.hamiltonian,  # type: ignore[arg-type]
        env=op_env,
        scalars=scalars,
        n_qubits=n_qubits,
    )
    if ev.suzuki is None:
        raise TrotterError(
            QASM_TROTTER_STEPS_REQUIRED,
            "emitting QASM for `evolve ... under H for t` requires an "
            "explicit step-count policy. Add `using Suzuki(order = 2, "
            "steps = N)` for an exact step count, or `using Suzuki(order = "
            "2, tolerance = X, error = Bound | EmpiricalEstimate)` for an "
            "error-bound-derived count.",
        )
    resolved_steps = resolve_suzuki_steps(ev.suzuki, terms, t, scalars)
    order = resolve_suzuki_order(ev.suzuki.order, scalars)
    return suzuki_gates(
        terms, t, site_qubits, steps=resolved_steps, order=order
    )
