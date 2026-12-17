"""Hamiltonian: qubits."""

from __future__ import annotations
from ..ast_nodes import (
    OpBin,
    OpExpr,
    OpGridQuad,
    OpIdentity,
    OpIndexed,
    OpLit,
    OpNumber,
    OpPauli,
    OpPow,
    OpQuadrature,
    OpVar,
)
from .matrix import Matrix, embed_pauli, eye, identity, mat_add, mat_mul, mat_scale, pauli1
from .hamiltonian_atoms import _resolve_var


def _eval_qubits(
    op: OpExpr, env: dict[str, OpExpr], scalars: dict[str, float], n: int
) -> Matrix:
    if isinstance(op, OpIdentity):
        if op.acting_space is None:
            raise ValueError(
                "IDENTITY_ACTING_SPACE_UNDETERMINED: cannot materialize an "
                "identity without an acting space"
            )
        if op.acting_space != n:
            raise ValueError("identity acting space does not match the target register")
        if op.kind == "Sigma":
            return mat_scale(eye(2**n), 0.0)
        return eye(2**n)
    if isinstance(op, OpLit):
        return mat_scale(eye(2**n), complex(op.value))
    if isinstance(op, OpPauli):
        site = 0 if op.site is None else op.site
        if n == 1 and op.site is None:
            return pauli1(op.kind)
        return embed_pauli(n, op.kind, site)
    if isinstance(op, OpIndexed):
        if not isinstance(op.base, OpPauli) or not isinstance(op.index, OpLit):
            raise ValueError("indexed qubit Pauli requires a literal site")
        site = int(op.index.value)
        if not (0 <= site < n):
            raise ValueError(f"Pauli site {site} out of range for {n} qubits")
        return embed_pauli(n, op.base.kind, site)
    if isinstance(op, OpNumber):
        raise ValueError("N is only valid in Fock Hamiltonians")
    if isinstance(op, OpQuadrature):
        raise ValueError("Q/P are only valid in Fock Hamiltonians")
    if isinstance(op, OpGridQuad):
        raise ValueError("Xx/Px are only valid in grid Hamiltonians")
    if isinstance(op, OpVar):
        resolved = _resolve_var(op, env, scalars)
        if isinstance(resolved, float):
            return mat_scale(eye(2**n), complex(resolved))
        return _eval_qubits(resolved, env, scalars, n)
    if isinstance(op, OpPow):
        base = _eval_qubits(op.base, env, scalars, n)
        acc = eye(2**n)
        for _ in range(op.exp):
            acc = mat_mul(acc, base)
        return acc
    if isinstance(op, OpBin):
        if op.op == "+":
            return mat_add(
                _eval_qubits(op.lhs, env, scalars, n),
                _eval_qubits(op.rhs, env, scalars, n),
            )
        if op.op == "-":
            return mat_add(
                _eval_qubits(op.lhs, env, scalars, n),
                mat_scale(_eval_qubits(op.rhs, env, scalars, n), -1),
            )
        if op.op == "*":
            if isinstance(op.lhs, OpLit):
                return mat_scale(
                    _eval_qubits(op.rhs, env, scalars, n), complex(op.lhs.value)
                )
            if isinstance(op.rhs, OpLit):
                return mat_scale(
                    _eval_qubits(op.lhs, env, scalars, n), complex(op.rhs.value)
                )
            if isinstance(op.lhs, OpVar) and op.lhs.name in scalars:
                return mat_scale(
                    _eval_qubits(op.rhs, env, scalars, n),
                    complex(scalars[op.lhs.name]),
                )
            if isinstance(op.rhs, OpVar) and op.rhs.name in scalars:
                return mat_scale(
                    _eval_qubits(op.lhs, env, scalars, n),
                    complex(scalars[op.rhs.name]),
                )
            return mat_mul(
                _eval_qubits(op.lhs, env, scalars, n),
                _eval_qubits(op.rhs, env, scalars, n),
            )
    raise ValueError(f"cannot compile operator node {type(op).__name__}")
