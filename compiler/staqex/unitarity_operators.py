"""Static Operator matrix and Hermiticity validation."""

from __future__ import annotations

from typing import Any

from .ast_nodes import Call, CompilationUnit, Expr, LitFloat, LitInt, OpBin, OpVar, Var
from .runtime.hamiltonian import compile_hamiltonian, op_n_qubits
from .runtime.matrix import mat_dag, mat_mul
from .runtime.unitaries import named_gate_matrix, rotation_gate_matrix
from .static_operator_resolution import resolve_static_operator

_EPS = 1e-8


def _check_apply_unitary(
    u_expr: Expr,
    n_wires: int,
    operators: dict[str, Any],
    scalars: dict[str, float],
    objects: dict[str, Any],
    unit: CompilationUnit,
    diags: list[dict[str, Any]],
    site: Expr,
) -> None:
    try:
        if isinstance(u_expr, Call) and isinstance(u_expr.callee, Var):
            op = u_expr.callee.name.lower()
            if op in {"rx", "ry", "rz"} and n_wires == 1 and len(u_expr.args) == 1:
                # Angle closedness checked at runtime; assume unitary shape
                theta = 0.0
                arg = u_expr.args[0]
                if isinstance(arg, (LitInt, LitFloat)):
                    theta = float(arg.value)
                elif isinstance(arg, Var) and arg.name in scalars:
                    theta = float(scalars[arg.name])
                mat = rotation_gate_matrix(op[1], theta)
                if not _is_unitary(mat):
                    diags.append(
                        {
                            "code": "NON_UNITARY_TRANSFORM_ERROR",
                            "line": site.span.line,
                            "col": site.span.col,
                            "message": f"`{op}(θ)` matrix is not unitary",
                        }
                    )
            return
        if not isinstance(u_expr, Var):
            return
        name = u_expr.name
        if name in operators:
            # LISS-0411: resolve struct-field coefficients before
            # op_n_qubits/compile_hamiltonian, which don't understand
            # OpAttr -- matches the live Evaluator's own resolution
            # (ADR 0206/LISS-0410), statically, with no runtime state.
            op_ast = resolve_static_operator(
                operators[name], unit=unit, operators=operators, objects=objects
            )
            nq = op_n_qubits(op_ast, operators, scalars)
            if nq == 0 or nq < 0:
                kind = "Fock" if nq == 0 else "grid"
                diags.append(
                    {
                        "code": "NON_UNITARY_TRANSFORM_ERROR",
                        "line": site.span.line,
                        "col": site.span.col,
                        "message": (
                            f"`apply`/`capply` cannot use {kind} Operator `{name}` "
                            f"as a gate unitary. Use `evolve … under {name}` for "
                            f"Schrödinger evolution, or a qubit unitary Operator."
                        ),
                    }
                )
                return
            if nq != n_wires:
                return
            mat = compile_hamiltonian(
                op_ast, env=operators, scalars=scalars, n_qubits=n_wires
            )
        else:
            mat = named_gate_matrix(name)
            if mat is None:
                return
            if n_wires != 1:
                return
        if not _is_unitary(mat):
            diags.append(
                {
                    "code": "NON_UNITARY_TRANSFORM_ERROR",
                    "line": site.span.line,
                    "col": site.span.col,
                    "message": (
                        f"`apply`/`capply` matrix for `{name}` is not unitary "
                        f"(U†U ≉ I). Use a unitary Operator or gate (Hadamard, Pauli, S, T)."
                    ),
                }
            )
    except (ValueError, TypeError, KeyError):
        return


def _check_hamiltonian_hermitian(
    name: str,
    op_ast: Any,
    operators: dict[str, Any],
    scalars: dict[str, float],
    objects: dict[str, Any],
    unit: CompilationUnit,
    diags: list[dict[str, Any]],
    site: Expr,
) -> None:
    try:
        # Coefficients such as `scale` may be dimensioned classical values
        # that are not represented in the static scalar table.  Give those
        # symbols a neutral numeric witness for the matrix-shape/Hermiticity
        # check; this must never be used for execution or magnitude analysis.
        witness_scalars = dict(scalars)
        def collect_coefficients(node: Any) -> None:
            if isinstance(node, OpVar):
                if node.name not in operators:
                    witness_scalars.setdefault(node.name, 1.0)
            elif isinstance(node, OpBin):
                collect_coefficients(node.lhs)
                collect_coefficients(node.rhs)
        collect_coefficients(op_ast)
        # LISS-0411: same struct-field resolution as _check_apply_unitary.
        op_ast = resolve_static_operator(op_ast, unit=unit, operators=operators, objects=objects)
        nq = op_n_qubits(op_ast, operators, witness_scalars)
        if nq == 0:
            mat = compile_hamiltonian(
                op_ast, env=operators, scalars=witness_scalars, n_qubits=0, fock_dim=4
            )
        elif nq < 0:
            xs = [-3.0 + i * (6.0 / 16) for i in range(16)]
            mat = compile_hamiltonian(
                op_ast,
                env=operators,
                scalars=witness_scalars,
                n_qubits=-1,
                grid_xs=xs,
            )
        else:
            mat = compile_hamiltonian(
                op_ast, env=operators, scalars=witness_scalars, n_qubits=nq
            )
        if not _is_hermitian(mat):
            diags.append(
                {
                    "code": "NON_UNITARY_TRANSFORM_ERROR",
                    "line": site.span.line,
                    "col": site.span.col,
                    "message": (
                        f"Hamiltonian `{name}` is not Hermitian (H† ≉ H); "
                        f"`evolve under H` would not be unitary."
                    ),
                }
            )
    except (ValueError, TypeError, KeyError):
        return


def _is_unitary(m: list[list[complex]]) -> bool:
    n = len(m)
    prod = mat_mul(mat_dag(m), m)
    for i in range(n):
        for j in range(n):
            target = 1.0 if i == j else 0.0
            if abs(prod[i][j] - target) > _EPS:
                return False
    return True


def _is_hermitian(m: list[list[complex]]) -> bool:
    n = len(m)
    for i in range(n):
        for j in range(n):
            if abs(m[i][j] - m[j][i].conjugate()) > _EPS:
                return False
    return True
