"""Hamiltonian: atoms."""

from __future__ import annotations
from ..ast_nodes import OpExpr, OpNumber, OpQuadrature, OpVar


def _builtin_op_atom(name: str, span) -> OpExpr | None:
    """ADR 0049 / 0041 atoms when no local Operator binding shadows them."""
    if name == "N":
        return OpNumber(span=span)
    if name == "Q":
        return OpQuadrature(kind="Q", span=span)
    if name == "P":
        return OpQuadrature(kind="P", span=span)
    return None


def _resolve_var(
    op: OpVar, env: dict[str, OpExpr], scalars: dict[str, float]
) -> OpExpr | float:
    if op.name in scalars:
        return scalars[op.name]
    if op.name in env:
        return env[op.name]
    builtin = _builtin_op_atom(op.name, op.span)
    if builtin is not None:
        return builtin
    raise ValueError(f"unbound Operator / scalar `{op.name}`")
