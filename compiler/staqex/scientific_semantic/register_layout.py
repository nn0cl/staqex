"""Qubit layout of registers in the canonical QPU projection (ADR 0236).

The layout applies only to a main that contains a ForEach. Without one,
registers have no offsets and States keep starting at qubit 0.
"""

from __future__ import annotations
from collections.abc import Iterator
from dataclasses import dataclass, fields, is_dataclass, replace
from typing import Any

from ..ast_nodes import Call, ForEachStmt, OpCall, OpVar, StateBind, Var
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


def fourier_used_beyond_declaration(unit: Any) -> bool:
    """With ForEach, a register Fourier operator may only be declared.

    A declared operator emits its gates on the register qubits and nothing else
    about it is projected. So in a main with ForEach, a constructor anywhere but
    as the whole value of an ``Operator`` declaration in main, or a reference to
    a declared name, makes the projection unavailable (ADR 0236).
    """
    stmts = unit.main.body.stmts
    if not _has_foreach(stmts):
        return False
    declarations = {
        id(stmt.expr): stmt.names[0]
        for stmt in stmts
        if isinstance(stmt, StateBind)
        and stmt.ty is not None
        and stmt.ty.name == "Operator"
        and len(stmt.names) == 1
        and _called_name(stmt.expr) in _FOURIER_CONSTRUCTORS
    }
    referenced: set[str] = set()
    for node in _nodes(unit):
        if isinstance(node, (Var, OpVar)):
            referenced.add(node.name)
        called = node.name if isinstance(node, OpCall) else _called_name(node)
        if called in _FOURIER_CONSTRUCTORS and id(node) not in declarations:
            return True
    return not referenced.isdisjoint(declarations.values())


def _nodes(value: Any) -> Iterator[Any]:
    """Every AST node under ``value``, whatever its kind."""
    if is_dataclass(value):
        yield value
        for field in fields(value):
            yield from _nodes(getattr(value, field.name))
    elif isinstance(value, (list, tuple)):
        for item in value:
            yield from _nodes(item)
    elif isinstance(value, dict):
        for item in value.values():
            yield from _nodes(item)


def _has_foreach(stmts: list[Any]) -> bool:
    return any(isinstance(stmt, ForEachStmt) for stmt in stmts)


def _called_name(expr: Any) -> str | None:
    if isinstance(expr, Call) and isinstance(expr.callee, Var):
        return expr.callee.name
    return None
