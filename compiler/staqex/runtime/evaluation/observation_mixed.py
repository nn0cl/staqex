"""Observation: mixed."""

from __future__ import annotations
from ...ast_nodes import Call, Expr, ReturnStmt, StateBind, Var
from ..joint import Joint
from ..lindblad import evolve_lindblad
from ..mixed_state import DensityStateValue, density_from_call


def _mixed_state_for_measure(context, expr: Expr) -> DensityStateValue | None:
    """Resolve a measure target to a DensityStateValue when applicable.

    LISS-0377: previously only bare ``Var`` names already present in
    ``mixed_states`` took the mixed path, so ``measure make()`` fell
    through to Joint vacuum measurement with an empty marginal.
    """
    if isinstance(expr, Var):
        return context.mixed_states.get(expr.name)
    if (
        not isinstance(expr, Call)
        or not isinstance(expr.callee, Var)
        or expr.args
    ):
        return None
    fun = context.funs.get(expr.callee.name)
    if (
        fun is None
        or fun.return_type is None
        or fun.return_type.name != "DensityState"
    ):
        return None
    domain = (
        fun.return_type.args[0].name if fun.return_type.args else "Unknown"
    )
    result_expr: Expr | None = fun.body.result
    if result_expr is None:
        for stmt in fun.body.stmts:
            if isinstance(stmt, ReturnStmt):
                result_expr = stmt.expr
                break
    if not isinstance(result_expr, Call):
        raise context._kernel_error("unsupported DensityState construction")
    try:
        return density_from_call(
            result_expr,
            domain=domain,
            scalars=context._float_scalars(context.scalars),
            ket_labels=context.ket_labels,
        )
    except ValueError as exc:
        raise context._kernel_error(str(exc)) from exc


def _resolve_measurement_kind(context, povm: Expr | None) -> str:
    if povm is None:
        return "ComputationalBasis"
    if isinstance(povm, Var) and povm.name in context.povms:
        return context.povms[povm.name][1]
    raise context._kernel_error("INVALID_POVM_EFFECT")


def _bind_povm(context, stmt: StateBind) -> None:
    if (
        isinstance(stmt.expr, Call)
        and context._call_name(stmt.expr) == "ComputationalBasis"
    ):
        domain = stmt.ty.args[0].name if stmt.ty and stmt.ty.args else "Unknown"
        context.povms[stmt.names[0]] = (domain, "ComputationalBasis")
        return
    raise context._kernel_error("INVALID_POVM_EFFECT")


def _bind_mixed_state(context, stmt: StateBind) -> None:
    if len(stmt.names) != 1 or stmt.ty is None:
        raise context._kernel_error("DensityState bind expects one name")
    domain = stmt.ty.args[0].name if stmt.ty.args else "Unknown"
    expr = stmt.expr
    if isinstance(expr, Call) and context._call_name(expr) == "DensityState":
        try:
            context.mixed_states[stmt.names[0]] = density_from_call(
                expr,
                domain=domain,
                scalars=context._float_scalars(context.scalars),
                ket_labels=context.ket_labels,
            )
        except ValueError as exc:
            raise context._kernel_error(str(exc)) from exc
        return
    if isinstance(expr, Call) and context._call_name(expr) == "lindblad":
        if len(expr.args) != 4 or not isinstance(expr.args[0], Var):
            raise context._kernel_error("lindblad requires a DensityState source")
        source = context.mixed_states.get(expr.args[0].name)
        if source is None:
            raise context._kernel_error("lindblad source must be a DensityState")
        # A declaration-only source contract may still carry unresolved
        # placeholders. Keep that path opaque; numerical lowering starts
        # only when all MVP inputs are explicit.
        if (
            isinstance(expr.args[1], Var)
            and expr.args[1].name not in context.operators
        ) or (
            isinstance(expr.args[2], Var)
        ) or (
            isinstance(expr.args[3], Var)
            and expr.args[3].name not in context.scalars
        ):
            context.mixed_states[stmt.names[0]] = DensityStateValue(
                matrix=[row[:] for row in source.matrix],
                domain=domain,
                operation="lindblad",
            )
            context.execution_lane = "cpu/simulator"
            return
        n_qubits = context._density_matrix_n_qubits(source.matrix)
        hamiltonian = context._resolve_lindblad_hamiltonian(expr.args[1], n_qubits)
        jumps = context._resolve_lindblad_jumps(expr.args[2], n_qubits)
        try:
            total_time = float(context._evaluate_value(expr.args[3], {}))
            evolved = evolve_lindblad(
                source.matrix,
                hamiltonian,
                jumps,
                total_time=total_time,
                dt=context.SOURCE_LINDBLAD_DT,
            )
        except (context._kernel_error, TypeError, ValueError, RuntimeError) as exc:
            raise context._kernel_error(str(exc)) from exc
        context.mixed_states[stmt.names[0]] = DensityStateValue(
            matrix=evolved,
            domain=domain,
            operation="lindblad",
        )
        context.execution_lane = "cpu/simulator"
        return
    if isinstance(expr, Call) and context._call_name(expr) == "apply":
        if len(expr.args) < 2 or not isinstance(expr.args[1], Var):
            raise context._kernel_error("mixed apply requires a DensityState source")
        source = context.mixed_states.get(expr.args[1].name)
        if source is None:
            raise context._kernel_error("mixed apply source must be a DensityState")
        context.mixed_states[stmt.names[0]] = source
        return
    raise context._kernel_error("unsupported DensityState construction")
