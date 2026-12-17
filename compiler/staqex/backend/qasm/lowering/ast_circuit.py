"""Lowering ast circuit."""

from __future__ import annotations
from ....ast_nodes import (
    Call,
    Coin,
    CompilationUnit,
    Dirac,
    EvolveExpr,
    FunDecl,
    KetLit,
    LitInt,
    Measure,
    StateBind,
    Var,
    WhenExpr,
)
from ..circuit import Circuit, Gate
from ..trotter import TrotterError
from .static_environment import _static_environment
from .register_expansion import _expand_registers
from .capabilities import (
    QASM_FUNCTION_CALL_UNSUPPORTED,
    _QASM_FUNCTION_CALL_UNSUPPORTED_MESSAGE,
    QASM_ROTATION_ANGLE_UNRESOLVED,
    QASM_EVOLVE_UNTIL_UNSUPPORTED,
    _QASM_EVOLVE_UNTIL_UNSUPPORTED_MESSAGE,
    EVOLUTION_TARGET_UNSUPPORTED,
    _EVOLUTION_TARGET_UNSUPPORTED_MESSAGE,
    EvolutionTargetProfile,
)
from .formal_limits import (
    _limit_source_for_bind,
    _realize_call_for_bind,
    _profile_from_realize,
    _lower_formal_limit,
)
from .evolution_circuit import (
    _lower_explicit_evolve,
    _explicit_target_rejection,
    _lower_evolve_under,
)
from .allocation import _rejected_target_circuit
from .gate_patterns import _dirac_bit, _unitary_gate_name, _rotation_angle
from .dag_circuit import _reject_mixture_projection


def _from_ast_patterns(
    unit: CompilationUnit,
    *,
    target_profile: EvolutionTargetProfile | None = None,
) -> Circuit | None:
    if unit.main is None:
        return None
    stmts = unit.main.body.stmts
    binds = [s for s in stmts if isinstance(s, StateBind)]
    measures = [s for s in stmts if isinstance(s, Measure)]
    if not measures:
        return None

    op_env, source_operator_env, scalars = _static_environment(unit, binds)

    # Target realization must be completely preflighted before the static
    # forEach elaboration below can allocate logical qubits.
    if target_profile is not None:
        for bind in binds:
            if isinstance(bind.expr, EvolveExpr) and bind.expr.explicit_transform:
                target_rejection = _explicit_target_rejection(
                    bind, binds, source_operator_env, target_profile
                )
                if target_rejection is not None:
                    return target_rejection

    # Map state names → logical qubit ids as we allocate
    qubit_of: dict[str, int] = {}
    gates: list[Gate] = []
    next_q = 0
    notes: list[str] = []
    evolution_provenance: dict[str, object] | None = None
    reject_code: str | None = None

    def alloc(name: str) -> int:
        nonlocal next_q
        if name not in qubit_of:
            qubit_of[name] = next_q
            next_q += 1
        return qubit_of[name]

    def reject(code: str, message: str) -> Circuit:
        notes.append(f"{code}: {message}")
        return Circuit(
            n_qubits=0,
            n_bits=0,
            gates=[],
            notes=notes,
            reject_code=code,
            provenance={
                "reason": "lowering_rejected_before_allocation",
                "reject_code": code,
                "target_plan": None,
            },
            allocation_started=False,
            allocated_qubits=(),
            partial_program=None,
        )

    reject_code = _expand_registers(binds, stmts, notes, gates, alloc, reject_code)

    user_fn_names = {d.name for d in unit.decls if isinstance(d, FunDecl)}

    for b in binds:
        if b.ty is not None and b.ty.name in {"Operator", "Float", "Int"}:
            continue
        if (
            isinstance(b.expr, Call)
            and isinstance(b.expr.callee, Var)
            and b.expr.callee.name in user_fn_names
        ):
            return reject(
                QASM_FUNCTION_CALL_UNSUPPORTED,
                _QASM_FUNCTION_CALL_UNSUPPORTED_MESSAGE,
            )
        if isinstance(b.expr, EvolveExpr) and b.expr.explicit_transform:
            if b.expr.until_predicate is not None:
                return reject(
                    QASM_EVOLVE_UNTIL_UNSUPPORTED,
                    _QASM_EVOLVE_UNTIL_UNSUPPORTED_MESSAGE,
                )
            if target_profile is None:
                return reject(
                    EVOLUTION_TARGET_UNSUPPORTED,
                    _EVOLUTION_TARGET_UNSUPPORTED_MESSAGE,
                )
            try:
                realization_order = target_profile.suzuki_order
                realization_steps = target_profile.suzuki_steps
                limit_source = _limit_source_for_bind(b, binds, source_operator_env)
                if limit_source is not None:
                    realize_call = _realize_call_for_bind(b, source_operator_env)
                    realize_profile = (
                        _profile_from_realize(realize_call, target_profile)
                        if realize_call is not None
                        else target_profile
                    )
                    if realize_profile.limit_realization_method == "product":
                        return _rejected_target_circuit(
                            EVOLUTION_TARGET_UNSUPPORTED,
                            {
                                "source_span": limit_source.span,
                                "source_transform": "Limit product of infinitesimal steps",
                                "state_shape": "State",
                                "realization_kind": "rejected",
                                "realization_policy": "explicit_realize",
                                "limit_method": "product",
                                "approximation_order_or_null": None,
                                "approximation_steps_or_null": realize_profile.limit_steps,
                                "error_budget_or_null": realize_profile.limit_error_budget,
                                "limit_steps": realize_profile.limit_steps,
                                "limit_error_budget": realize_profile.limit_error_budget,
                                    "capability_rejection_or_null": "EVOLUTION_PRODUCT_NOT_UNITARY_QPU",
                                "resource_estimate_or_null": None,
                            },
                        )
                    t_gates, evolution_provenance = _lower_formal_limit(
                        b, limit_source, qubit_of, alloc, op_env, scalars, realize_profile
                    )
                    realization_order = evolution_provenance["limit_order"]
                    realization_steps = evolution_provenance["limit_steps"]
                else:
                    t_gates = _lower_explicit_evolve(
                        b, qubit_of, alloc, op_env, scalars, target_profile
                    )
                gates.extend(t_gates)
                notes.append(
                    "explicit evolution realization: approximate "
                    f"Suzuki S{realization_order} "
                    f"steps={realization_steps}; "
                    f"resource_estimate=gates~{len(t_gates)}, "
                    f"qubits~{max(next_q, 1)}"
                )
                if target_profile.capability_limitations:
                    notes.append(
                        "target capability limitations: "
                        + ", ".join(target_profile.capability_limitations)
                    )
                if (
                    target_profile.resource_budget_qubits is not None
                    and next_q > target_profile.resource_budget_qubits
                ):
                    return reject(
                        EVOLUTION_TARGET_UNSUPPORTED,
                        "explicit evolution exceeds the target profile qubit budget",
                    )
            except TrotterError as e:
                return reject(e.code, e.message)
            continue
        if isinstance(b.expr, EvolveExpr) and b.expr.hamiltonian is not None:
            if b.expr.until_predicate is not None:
                return reject(
                    QASM_EVOLVE_UNTIL_UNSUPPORTED,
                    _QASM_EVOLVE_UNTIL_UNSUPPORTED_MESSAGE,
                )
            try:
                t_gates = _lower_evolve_under(
                    b, qubit_of, alloc, op_env, scalars
                )
                gates.extend(t_gates)
            except TrotterError as e:
                return reject(e.code, e.message)
            continue
        if isinstance(b.expr, EvolveExpr) and b.expr.explicit_transform:
            if b.expr.until_predicate is not None:
                return reject(
                    QASM_EVOLVE_UNTIL_UNSUPPORTED,
                    _QASM_EVOLVE_UNTIL_UNSUPPORTED_MESSAGE,
                )
            return reject(
                EVOLUTION_TARGET_UNSUPPORTED,
                _EVOLUTION_TARGET_UNSUPPORTED_MESSAGE,
            )
        if isinstance(b.expr, Coin):
            return _reject_mixture_projection(
                source_span=b.span,
                source_transform="Coin() mixture",
                source_node_id=f"ast:{b.span.line}:{b.span.col}",
            )
        if isinstance(b.expr, KetLit):
            q = alloc(b.name)
            lab = b.expr.label
            if lab == "+":
                gates.append(Gate("h", (q,), comment=f"|+⟩ on {b.name}"))
            elif lab == "1":
                gates.append(Gate("x", (q,), comment=f"|1⟩ on {b.name}"))
            elif lab == "-":
                gates.append(Gate("x", (q,), comment=f"|-⟩ prep X"))
                gates.append(Gate("h", (q,), comment=f"|-⟩ prep H"))
            else:
                notes.append(f"|{lab}⟩ on {b.name} ≈ |0⟩ idle / multi-qubit later")
            continue
        if isinstance(b.expr, Call) and isinstance(b.expr.callee, Var) and b.expr.callee.name == "cnot":
            if len(b.expr.args) == 2 and all(isinstance(a, Var) for a in b.expr.args):
                ctrl_n = b.expr.args[0].name
                tgt_n = b.expr.args[1].name
                if ctrl_n not in qubit_of:
                    notes.append(f"cnot ctrl `{ctrl_n}` unbound")
                    continue
                ctrl = qubit_of[ctrl_n]
                if tgt_n in qubit_of:
                    tgt = qubit_of[tgt_n]
                else:
                    tgt = alloc(tgt_n)
                qubit_of[b.name] = tgt
                gates.append(Gate("cx", (ctrl, tgt), comment=f"cnot {ctrl_n}→{tgt_n}"))
                continue
        if isinstance(b.expr, Call) and isinstance(b.expr.callee, Var) and b.expr.callee.name == "apply":
            gate_nm = _unitary_gate_name(b.expr.args[0]) if b.expr.args else None
            if (
                gate_nm in {"x", "y", "z", "h", "s", "t", "rx", "ry", "rz"}
                and len(b.expr.args) == 2
                and isinstance(b.expr.args[1], Var)
            ):
                src = b.expr.args[1].name
                if src not in qubit_of:
                    notes.append(f"apply target `{src}` unbound")
                    continue
                q = qubit_of[src]
                qubit_of[b.name] = q
                ang = (
                    _rotation_angle(b.expr.args[0], scalars)
                    if gate_nm in {"rx", "ry", "rz"}
                    else None
                )
                if gate_nm in {"rx", "ry", "rz"} and ang is None:
                    reject_code = QASM_ROTATION_ANGLE_UNRESOLVED
                    notes.append(
                        f"{QASM_ROTATION_ANGLE_UNRESOLVED}: apply({gate_nm}(…)) "
                        "angle is not a closed classical scalar"
                    )
                    continue
                gates.append(
                    Gate(
                        gate_nm,  # type: ignore[arg-type]
                        (q,),
                        angle=ang,
                        comment=f"apply({gate_nm}, {src})",
                    )
                )
                continue
        if isinstance(b.expr, Call) and isinstance(b.expr.callee, Var) and b.expr.callee.name == "capply":
            # capply(ctrl, U, tgt) with single control
            if len(b.expr.args) == 3 and isinstance(b.expr.args[0], Var) and isinstance(
                b.expr.args[2], Var
            ):
                u = _unitary_gate_name(b.expr.args[1])
                ctrl_n = b.expr.args[0].name
                tgt_n = b.expr.args[2].name
                if ctrl_n not in qubit_of or tgt_n not in qubit_of:
                    notes.append(f"capply unbound wires `{ctrl_n}`/`{tgt_n}`")
                    continue
                ctrl, tgt = qubit_of[ctrl_n], qubit_of[tgt_n]
                qubit_of[b.name] = tgt
                if u == "x":
                    gates.append(Gate("cx", (ctrl, tgt), comment=f"capply X {ctrl_n}→{tgt_n}"))
                elif u == "z":
                    gates.append(Gate("cz", (ctrl, tgt), comment=f"capply Z {ctrl_n}→{tgt_n}"))
                else:
                    notes.append(f"capply({u}) not mapped to QASM yet")
                continue
        if isinstance(b.expr, Call) and isinstance(b.expr.callee, Var) and b.expr.callee.name == "expect":
            notes.append(f"expect(...) on `{b.name}` is classical — skipped in QASM")
            continue
        if isinstance(b.expr, WhenExpr) and isinstance(b.expr.ctrl, Var):
            ctrl_name = b.expr.ctrl.name
            if ctrl_name not in qubit_of:
                notes.append(f"when ctrl `{ctrl_name}` unbound; reject mixture")
            return _reject_mixture_projection(
                source_span=b.span,
                source_transform="when mixture",
                source_node_id=f"ast:{b.span.line}:{b.span.col}",
            )
        if isinstance(b.expr, Dirac) or isinstance(b.expr, LitInt):
            q = alloc(b.name)
            val = _dirac_bit(b.expr)
            if val == 1:
                gates.append(Gate("x", (q,), comment=f"dirac(1) {b.name}"))
            else:
                notes.append(f"dirac(0) on {b.name} = |0⟩ (idle)")
            continue

    # interfer nodes: RZ on involved qubits (phase kick heuristic)
    # handled via DAG path primarily

    m = measures[0]
    if isinstance(m.expr, Var) and m.expr.name in qubit_of:
        q = qubit_of[m.expr.name]
    elif qubit_of:
        q = next(reversed(list(qubit_of.values())))
        notes.append("measure fallback: last allocated qubit")
    else:
        q = alloc("_m")
        gates.append(Gate("h", (q,), comment="empty program fallback"))

    gates.append(Gate("measure", (q,), bits=(0,), comment="terminal measure"))
    n_q = max(next_q, 1)
    return Circuit(
        n_qubits=n_q,
        n_bits=1,
        gates=gates,
        notes=notes,
        reject_code=reject_code,
        provenance=evolution_provenance,
    )
