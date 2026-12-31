"""Which programs with register Fourier operators can be projected (ADR 0236)."""

from __future__ import annotations
from collections.abc import Iterator
from dataclasses import fields, is_dataclass
from typing import Any

from ..ast_nodes import Call, OpCall, OpVar, StateBind, Var
from .register_layout import has_foreach

_FOURIER_CONSTRUCTORS = {"qft", "iqft", "cqft", "ciqft"}


def fourier_used_beyond_declaration(unit: Any) -> bool:
    """With ForEach, a register Fourier operator may only be declared.

    A declared operator emits its gates on the register qubits and nothing else
    about it is projected. So in a main with ForEach, a constructor named
    anywhere but as the whole value of an ``Operator`` declaration in main,
    called or not, or a reference to a declared name, makes the projection
    unavailable (ADR 0236).
    """
    stmts = unit.main.body.stmts
    if not has_foreach(stmts):
        return False
    declarations = [
        stmt
        for stmt in stmts
        if isinstance(stmt, StateBind)
        and stmt.ty is not None
        and stmt.ty.name == "Operator"
        and len(stmt.names) == 1
        and _called_name(stmt.expr) in _FOURIER_CONSTRUCTORS
    ]
    allowed = {id(stmt.expr.callee) for stmt in declarations}
    referenced: set[str] = set()
    for node in _nodes(unit):
        if not isinstance(node, (Var, OpVar, OpCall)):
            continue
        if node.name in _FOURIER_CONSTRUCTORS and id(node) not in allowed:
            return True
        referenced.add(node.name)
    return not referenced.isdisjoint(stmt.names[0] for stmt in declarations)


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


def _called_name(expr: Any) -> str | None:
    if isinstance(expr, Call) and isinstance(expr.callee, Var):
        return expr.callee.name
    return None
