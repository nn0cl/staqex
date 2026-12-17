"""Hamiltonian: fock."""

from __future__ import annotations
from ..ast_nodes import (
    OpBin,
    OpExpr,
    OpGridQuad,
    OpHop,
    OpLit,
    OpNumber,
    OpPauli,
    OpPow,
    OpQuadrature,
    OpVar,
)
from .matrix import (
    Matrix,
    identity,
    mat_add,
    mat_mul,
    mat_scale,
    momentum_op,
    number_op,
    position_op,
)
from .hamiltonian_atoms import _resolve_var


def _hop_matrix(dim: int, i: int, j: int) -> Matrix:
    """Dense |i⟩⟨j| on a `dim`-site basis."""
    if not (0 <= i < dim and 0 <= j < dim):
        raise ValueError(f"hop({i},{j}) out of range for dim={dim}")
    out = [[0j] * dim for _ in range(dim)]
    out[i][j] = 1 + 0j
    return out


def _eval_fock(
    op: OpExpr, env: dict[str, OpExpr], scalars: dict[str, float], dim: int
) -> Matrix:
    if isinstance(op, OpLit):
        return mat_scale(identity(dim), complex(op.value))
    if isinstance(op, OpNumber):
        return number_op(dim)
    if isinstance(op, OpHop):
        return _hop_matrix(dim, op.i, op.j)
    if isinstance(op, OpQuadrature):
        if op.kind == "Q":
            return position_op(dim)
        if op.kind == "P":
            return momentum_op(dim)
        raise ValueError(f"unknown quadrature `{op.kind}`")
    if isinstance(op, OpPauli):
        raise ValueError("Pauli not valid in Fock H (use N / Q / P / hop)")
    if isinstance(op, OpGridQuad):
        raise ValueError("Xx/Px not valid in Fock H (use grid evolve)")
    if isinstance(op, OpVar):
        resolved = _resolve_var(op, env, scalars)
        if isinstance(resolved, float):
            return mat_scale(identity(dim), complex(resolved))
        return _eval_fock(resolved, env, scalars, dim)
    if isinstance(op, OpPow):
        base = _eval_fock(op.base, env, scalars, dim)
        acc = identity(dim)
        for _ in range(op.exp):
            acc = mat_mul(acc, base)
        return acc
    if isinstance(op, OpBin):
        if op.op == "+":
            return mat_add(
                _eval_fock(op.lhs, env, scalars, dim),
                _eval_fock(op.rhs, env, scalars, dim),
            )
        if op.op == "-":
            return mat_add(
                _eval_fock(op.lhs, env, scalars, dim),
                mat_scale(_eval_fock(op.rhs, env, scalars, dim), -1),
            )
        if op.op == "*":
            if isinstance(op.lhs, OpLit):
                return mat_scale(
                    _eval_fock(op.rhs, env, scalars, dim), complex(op.lhs.value)
                )
            if isinstance(op.rhs, OpLit):
                return mat_scale(
                    _eval_fock(op.lhs, env, scalars, dim), complex(op.rhs.value)
                )
            if isinstance(op.lhs, OpVar) and op.lhs.name in scalars:
                return mat_scale(
                    _eval_fock(op.rhs, env, scalars, dim),
                    complex(scalars[op.lhs.name]),
                )
            if isinstance(op.rhs, OpVar) and op.rhs.name in scalars:
                return mat_scale(
                    _eval_fock(op.lhs, env, scalars, dim),
                    complex(scalars[op.rhs.name]),
                )
            return mat_mul(
                _eval_fock(op.lhs, env, scalars, dim),
                _eval_fock(op.rhs, env, scalars, dim),
            )
    raise ValueError(f"cannot compile Fock operator {type(op).__name__}")
