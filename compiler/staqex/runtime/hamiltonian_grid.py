"""Hamiltonian: grid."""

from __future__ import annotations
from ..ast_nodes import (
    OpBin,
    OpExpr,
    OpGridQuad,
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
    momentum_grid_op,
    position_grid_op,
)
from .hamiltonian_atoms import _resolve_var


def _eval_grid(
    op: OpExpr,
    env: dict[str, OpExpr],
    scalars: dict[str, float],
    xs: list[float],
) -> Matrix:
    dim = len(xs)
    if isinstance(op, OpLit):
        return mat_scale(identity(dim), complex(op.value))
    # Context: bare X → x̂, P → p̂ = -i∂_x (ADR 0053)
    if isinstance(op, OpPauli) and op.kind == "X" and op.site is None:
        return position_grid_op(xs)
    if isinstance(op, OpQuadrature) and op.kind == "P":
        return momentum_grid_op(xs)
    if isinstance(op, OpGridQuad):
        if op.kind == "Xx":
            return position_grid_op(xs)
        if op.kind == "Px":
            return momentum_grid_op(xs)
        raise ValueError(f"unknown legacy grid quadrature `{op.kind}`")
    if isinstance(op, OpPauli):
        raise ValueError("only bare X (position) is valid with P on a Position grid")
    if isinstance(op, (OpNumber, OpQuadrature)):
        raise ValueError("Fock N/Q not valid in Position-grid H (use X and P)")
    if isinstance(op, OpVar):
        resolved = _resolve_var(op, env, scalars)
        if isinstance(resolved, float):
            return mat_scale(identity(dim), complex(resolved))
        return _eval_grid(resolved, env, scalars, xs)
    if isinstance(op, OpPow):
        base = _eval_grid(op.base, env, scalars, xs)
        acc = identity(dim)
        for _ in range(op.exp):
            acc = mat_mul(acc, base)
        return acc
    if isinstance(op, OpBin):
        if op.op == "+":
            return mat_add(
                _eval_grid(op.lhs, env, scalars, xs),
                _eval_grid(op.rhs, env, scalars, xs),
            )
        if op.op == "-":
            return mat_add(
                _eval_grid(op.lhs, env, scalars, xs),
                mat_scale(_eval_grid(op.rhs, env, scalars, xs), -1),
            )
        if op.op == "*":
            if isinstance(op.lhs, OpLit):
                return mat_scale(
                    _eval_grid(op.rhs, env, scalars, xs), complex(op.lhs.value)
                )
            if isinstance(op.rhs, OpLit):
                return mat_scale(
                    _eval_grid(op.lhs, env, scalars, xs), complex(op.rhs.value)
                )
            if isinstance(op.lhs, OpVar) and op.lhs.name in scalars:
                return mat_scale(
                    _eval_grid(op.rhs, env, scalars, xs),
                    complex(scalars[op.lhs.name]),
                )
            if isinstance(op.rhs, OpVar) and op.rhs.name in scalars:
                return mat_scale(
                    _eval_grid(op.lhs, env, scalars, xs),
                    complex(scalars[op.rhs.name]),
                )
            return mat_mul(
                _eval_grid(op.lhs, env, scalars, xs),
                _eval_grid(op.rhs, env, scalars, xs),
            )
    raise ValueError(f"cannot compile grid operator {type(op).__name__}")
