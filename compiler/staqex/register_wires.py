"""Names of the compiler-internal wires that hold register elements (ADR 0236)."""

from __future__ import annotations

from .ast_nodes import ForEachStmt, Var

_PREFIX = "__register_"


def foreach_wire_name(stmt: ForEachStmt, index: int) -> str:
    """One wire per (register, index), whatever the loop variable is called.

    The direct-AST form `register(N)` has no register name; its wire is named
    by the loop variable.
    """
    if isinstance(stmt.collection, Var):
        return f"{_PREFIX}{stmt.collection.name}_{index}"
    return f"__foreach_{stmt.element}_{index}"


def is_element_wire(name: str) -> bool:
    return name.startswith(_PREFIX)
