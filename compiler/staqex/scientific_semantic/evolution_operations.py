"""Scientific semantic evolution operations."""

from __future__ import annotations
from typing import TYPE_CHECKING, Any
from ..ast_nodes import BinOp, Call, EvolveExpr, LitFloat, LitInt, StateBind, Var
from ..backend.qasm.trotter import (
    TrotterError,
    compile_hamiltonian,
    eval_time_expr,
    resolve_suzuki_order,
    resolve_suzuki_steps,
)
from ..finite_binder import lower_finite_binder_operators
from ..backend.qasm.trotter import suzuki_gates
from ..stdlib.prelude import PRELUDE_CONSTANTS
from .model import CanonicalQpuOperation, ScientificSemanticIR
from .provenance import _source_node_id_for_span


_SUZUKI_OPCODE_MAP = {
    "h": "H",
    "x": "X",
    "y": "Y",
    "z": "Z",
    "rx": "RX",
    "ry": "RY",
    "rz": "RZ",
    "cx": "CX",
}


def _canonical_suzuki_operations(
    gates: Any,
    expr: EvolveExpr,
    source_id: str,
) -> list[CanonicalQpuOperation]:
    """Attach the stable canonical provenance shared by Suzuki projections."""
    provenance = (
        ("line", expr.span.line),
        ("col", expr.span.col),
        ("source", "Evolve.Suzuki"),
        ("source_node_id", source_id),
    )
    return [
        CanonicalQpuOperation(
            kind="gate",
            provenance=provenance + (("comment", gate.comment),),
            source_node_id=source_id,
            opcode=_SUZUKI_OPCODE_MAP[gate.name],
            qubits=gate.qubits,
            parameter=gate.angle,
        )
        for gate in gates
        if gate.name in _SUZUKI_OPCODE_MAP
    ]


def _finite_evolution_operations(
    unit: Any,
    core: ScientificSemanticIR,
    *,
    register_sizes: dict[str, int],
) -> list[CanonicalQpuOperation]:
    """Derive finite Suzuki gates before the QPU consumer boundary.

    This is source-to-canonical projection work: the QPU consumer receives
    only the returned operations and never re-reads the AST. The accepted
    `using Suzuki(...)` surface is finite already; this helper does not infer
    a policy or create a Realize boundary.
    """
    if unit.main is None:
        return []
    op_env = {
        stmt.names[0]: stmt.expr
        for stmt in unit.main.body.stmts
        if isinstance(stmt, StateBind)
        and stmt.ty is not None
        and stmt.ty.name == "Operator"
        and len(stmt.names) == 1
    }
    from .assembly import lower_finite_binder_operators

    lowered_binders, _ = lower_finite_binder_operators(unit)
    op_env.update(lowered_binders)
    scalars: dict[str, float] = {name: float(value) for name, value in PRELUDE_CONSTANTS.items()}
    for stmt in unit.main.body.stmts:
        if (
            isinstance(stmt, StateBind)
            and stmt.ty is not None
            and stmt.ty.name in {"Float", "Int"}
            and len(stmt.names) == 1
            and isinstance(stmt.expr, (LitFloat, LitInt))
        ):
            scalars[stmt.names[0]] = float(stmt.expr.value)
    result: list[CanonicalQpuOperation] = []

    def _operator_from_exp(source: Any) -> Any | None:
        """Recover the declared Hamiltonian from a source-visible exp form."""
        if not (
            isinstance(source, Call)
            and isinstance(source.callee, Var)
            and source.callee.name == "exp"
            and len(source.args) == 1
        ):
            return None

        def find_operator(expr: Any) -> Any | None:
            if isinstance(expr, Var) and expr.name in op_env:
                return op_env[expr.name]
            if isinstance(expr, BinOp):
                return find_operator(expr.lhs) or find_operator(expr.rhs)
            return None

        return find_operator(source.args[0])

    def _explicit_realize_operations(
        expr: EvolveExpr,
        source_id: str,
    ) -> list[CanonicalQpuOperation]:
        if expr.body is None or not isinstance(expr.body.result, BinOp):
            return []
        if expr.body.result.op != "*" or not isinstance(expr.body.result.lhs, Var):
            return []
        realize = op_env.get(expr.body.result.lhs.name)
        if not (
            isinstance(realize, Call)
            and isinstance(realize.callee, Var)
            and realize.callee.name == "Realize"
        ):
            return []
        values = dict(realize.kwargs or ())
        if getattr(values.get("method"), "value", None) != "suzuki":
            return []
        order = getattr(values.get("order"), "value", None)
        steps = getattr(values.get("steps"), "value", None)
        if not isinstance(order, int) or order not in {2, 4}:
            return []
        if not isinstance(steps, int) or steps <= 0:
            return []
        source_name = getattr(values.get("source"), "name", None)
        hamiltonian = _operator_from_exp(op_env.get(source_name))
        if hamiltonian is None:
            return []
        n_qubits = max(1, len(expr.seeds))
        try:
            terms = compile_hamiltonian(
                hamiltonian,
                env=op_env,
                scalars=scalars,
                n_qubits=n_qubits,
            )
            gates = suzuki_gates(
                terms,
                1.0,
                tuple(range(n_qubits)),
                steps=steps,
                order=order,
            )
        except (TrotterError, ValueError, TypeError):
            return []
        return _canonical_suzuki_operations(gates, expr, source_id)

    for stmt in unit.main.body.stmts:
        if (
            isinstance(stmt, StateBind)
            and isinstance(stmt.expr, EvolveExpr)
            and stmt.expr.explicit_transform
        ):
            result.extend(
                _explicit_realize_operations(
                    stmt.expr,
                    _source_node_id_for_span(core, stmt.expr.span),
                )
            )
            continue
        if not (
            isinstance(stmt, StateBind)
            and isinstance(stmt.expr, EvolveExpr)
            and stmt.expr.hamiltonian is not None
            and stmt.expr.suzuki is not None
            and stmt.expr.duration is not None
        ):
            continue
        expr = stmt.expr
        source_id = _source_node_id_for_span(core, expr.span)
        try:
            n_qubits = max(1, len(expr.seeds), register_sizes.get("register", 0))
            terms = compile_hamiltonian(
                expr.hamiltonian,
                env=op_env,
                scalars=scalars,
                n_qubits=n_qubits,
            )
            duration = eval_time_expr(expr.duration, scalars)
            order = resolve_suzuki_order(expr.suzuki.order, scalars)
            steps = resolve_suzuki_steps(expr.suzuki, terms, duration, scalars)
            gates = suzuki_gates(
                terms,
                duration,
                tuple(range(len(expr.seeds))),
                steps=steps,
                order=order,
            )
        except (TrotterError, ValueError, TypeError):
            continue
        result.extend(_canonical_suzuki_operations(gates, expr, source_id))
    return result
