"""Qubit layout of registers in the canonical QPU projection (ADR 0236).

The layout applies only to a main that contains a ForEach. Without one,
registers have no offsets and States keep starting at qubit 0.
"""

from __future__ import annotations
from dataclasses import dataclass, replace
from typing import Any

from ..ast_nodes import ForEachStmt
from .model import CanonicalQpuOperation


@dataclass(frozen=True)
class RegisterLayout:
    offsets: dict[str, int]
    state_base: int


def register_layout(stmts: list[Any], register_sizes: dict[str, int]) -> RegisterLayout:
    """Give registers consecutive qubits in declaration order."""
    if not has_foreach(stmts):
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


def has_foreach(stmts: list[Any]) -> bool:
    return any(isinstance(stmt, ForEachStmt) for stmt in stmts)
