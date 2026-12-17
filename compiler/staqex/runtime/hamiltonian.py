"""Compile Operator AST → dense Hamiltonian matrix (real hbar, ADR 0195)."""

from __future__ import annotations

from typing import Sequence

from ..ast_nodes import (
    OpBin,
    OpExpr,
    OpGridQuad,
    OpHop,
    OpIdentity,
    OpIndexed,
    OpLit,
    OpNumber,
    OpPauli,
    OpPow,
    OpQuadrature,
    OpVar,
)
from .matrix import (
    Matrix,
    embed_pauli,
    eye,
    identity,
    mat_add,
    mat_mul,
    mat_scale,
    momentum_grid_op,
    momentum_op,
    number_op,
    pauli1,
    position_grid_op,
    position_op,
)
from .hamiltonian_atoms import _builtin_op_atom, _resolve_var
from .hamiltonian_qubits import _eval_qubits
from .hamiltonian_fock import _hop_matrix, _eval_fock
from .hamiltonian_grid import _eval_grid
from . import hamiltonian_dimensions as _dimensions


def hop_basis_dim(
    op: OpExpr,
    env: dict[str, OpExpr],
    scalars: dict[str, float] | None = None,
) -> int:
    """Minimal site-basis dimension implied by `hop(i,j)` (max index + 1)."""
    return _dimensions.hop_basis_dim(op, env, scalars)


def op_n_qubits(
    op: OpExpr,
    env: dict[str, OpExpr],
    scalars: dict[str, float] | None = None,
) -> int:
    """Infer space size: >0 qubits, 0 Fock, -1 position grid."""
    return _dimensions.op_n_qubits(op, env, scalars)


def op_space(
    op: OpExpr,
    env: dict[str, OpExpr],
    scalars: dict[str, float] | None = None,
) -> str:
    """Return `fock` | `grid` | `qubit` for an Operator polynomial.

    Context rule (ADR 0053):
    - Fock: `N` / `Q` (and `P` with them), or tight-binding `hop(i,j)`
    - Position grid: bare `X` (no site) with `P`, no `Y`/`Z`/`N`/`Q`/sites
    - Qubit: Pauli `X,Y,Z,I` (optional sites)
    """
    return _dimensions.op_space(op, env, scalars)


def compile_hamiltonian(
    op: OpExpr,
    *,
    env: dict[str, OpExpr],
    scalars: dict[str, float] | None = None,
    n_qubits: int | None = None,
    fock_dim: int | None = None,
    grid_xs: Sequence[float] | None = None,
) -> Matrix:
    scalars = scalars or {}
    if n_qubits is None:
        nq = op_n_qubits(op, env, scalars)
    else:
        nq = n_qubits
    if nq == 0:
        dim = fock_dim if fock_dim is not None else 4
        return _eval_fock(op, env, scalars, dim)
    if nq < 0:
        if grid_xs is None:
            raise ValueError("grid Hamiltonian requires grid_xs abscissae")
        return _eval_grid(op, env, scalars, list(grid_xs))
    return _eval_qubits(op, env, scalars, nq)
