"""Qubit layout of registers in the canonical QPU projection (ADR 0236).

The layout applies only to a main that contains a ForEach. Without one,
registers have no offsets and States keep starting at qubit 0.
"""

from __future__ import annotations
from dataclasses import dataclass, replace
from typing import Any

from ..ast_nodes import Call, ForEachStmt, StateBind, Var
from .model import CanonicalQpuOperation

_FOURIER_CONSTRUCTORS = {"qft", "iqft", "cqft", "ciqft"}


@dataclass(frozen=True)
class RegisterLayout:
    offsets: dict[str, int]
    state_base: int


def register_layout(stmts: list[Any], register_sizes: dict[str, int]) -> RegisterLayout:
    """Give registers consecutive qubits in declaration order."""
    if not _has_foreach(stmts):
        return RegisterLayout({}, 0)
    offsets: dict[str, int] = {}
    next_qubit = 0
    for name, size in register_sizes.items():
        offsets[name] = next_qubit
        next_qubit += size
    return RegisterLayout(offsets, next_qubit)


def shift_qubits(
    operations: list[CanonicalQpuOperation], base: int
) -> list[CanonicalQpuOperation]:
    """Move operations numbered from 0 to start at ``base``."""
    return [
        replace(operation, qubits=tuple(qubit + base for qubit in operation.qubits))
        for operation in operations
    ]


def fourier_applied_to_states(stmts: list[Any]) -> bool:
    """A register Fourier operator applied to States, in a main with ForEach.

    Its gates sit on the register qubits, not on the qubits of those States.
    """
    if not _has_foreach(stmts):
        return False
    fourier_operators = {
        stmt.names[0]
        for stmt in stmts
        if isinstance(stmt, StateBind)
        and stmt.names
        and _called_name(stmt.expr) in _FOURIER_CONSTRUCTORS
    }
    return any(
        isinstance(stmt, StateBind)
        and _called_name(stmt.expr) == "apply"
        and stmt.expr.args
        and isinstance(stmt.expr.args[0], Var)
        and stmt.expr.args[0].name in fourier_operators
        for stmt in stmts
    )


def _has_foreach(stmts: list[Any]) -> bool:
    return any(isinstance(stmt, ForEachStmt) for stmt in stmts)


def _called_name(expr: Any) -> str | None:
    if isinstance(expr, Call) and isinstance(expr.callee, Var):
        return expr.callee.name
    return None
