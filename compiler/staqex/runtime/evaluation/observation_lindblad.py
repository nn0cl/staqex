"""Observation: lindblad."""

from __future__ import annotations
from ...ast_nodes import Call, Expr, ListExpr, Var
from ..matrix import Matrix
from ..mixed_state import matrix_from_list


def _resolve_lindblad_jumps(context, expr: Expr, n_qubits: int) -> list[Matrix]:
    if isinstance(expr, ListExpr):
        if expr.items:
            raise context._kernel_error(
                "non-empty Lindblad jumps must use JumpSet([RawMatrix(...)])"
            )
        return []
    if not isinstance(expr, Call) or context._call_name(expr) != "JumpSet":
        raise context._kernel_error("Lindblad jump input must be JumpSet or an empty list")
    if len(expr.args) != 1 or not isinstance(expr.args[0], ListExpr):
        raise context._kernel_error("JumpSet requires a finite list")
    jumps: list[Matrix] = []
    for item in expr.args[0].items:
        if isinstance(item, Var):
            if item.name not in context.operators:
                raise context._kernel_error(
                    f"SYMBOLIC_JUMP_LOWERING_REQUIRED: jump `{item.name}` "
                    "must resolve to an Operator"
                )
            try:
                jumps.append(context._compile_lindblad_operator(item.name, n_qubits))
            except ValueError as exc:
                raise context._kernel_error(str(exc)) from exc
            continue
        if not isinstance(item, Call) or context._call_name(item) != "RawMatrix":
            raise context._kernel_error("JumpSet entries must be explicit RawMatrix values")
        if len(item.args) != 1:
            raise context._kernel_error("RawMatrix requires a finite square numeric matrix")
        try:
            matrix = matrix_from_list(item.args[0])
        except ValueError as exc:
            raise context._kernel_error(str(exc)) from exc
        jumps.append(matrix)
    return jumps


def _resolve_lindblad_hamiltonian(context, expr: Expr, n_qubits: int) -> Matrix:
    from ..unitaries import named_gate_matrix

    if isinstance(expr, Var) and expr.name in context.operators:
        try:
            return context._compile_lindblad_operator(expr.name, n_qubits)
        except ValueError as exc:
            raise context._kernel_error(str(exc)) from exc
    if isinstance(expr, Var):
        matrix = named_gate_matrix(expr.name)
        if matrix is not None:
            return matrix
    raise context._kernel_error("source Lindblad MVP requires a resolvable Hamiltonian")


def _compile_lindblad_operator(context, name: str, n_qubits: int) -> Matrix:
    from ..hamiltonian import compile_hamiltonian

    return compile_hamiltonian(
        context.operators[name],
        env=context.operators,
        scalars=context.scalars,
        n_qubits=n_qubits,
    )
