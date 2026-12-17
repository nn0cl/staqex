"""Binder lowering arrays."""

from __future__ import annotations
from typing import Any, Sequence
from ..ast_nodes import (
    CompilationUnit,
    ListExpr,
    LitFloat,
    LitInt,
    OpExpr,
    OpIndexed,
    OpLit,
    OpVar,
    StateBind,
)


def _literal_tensor(expr: Any) -> Any | None:
    """Convert nested ListExpr / numeric lits into nested Python lists."""
    if isinstance(expr, (LitInt, LitFloat)):
        return float(expr.value)
    if isinstance(expr, ListExpr):
        items = [_literal_tensor(item) for item in expr.items]
        if any(item is None for item in items):
            return None
        return items
    return None


def _collect_float_arrays(unit: CompilationUnit) -> dict[str, Any]:
    """Extract `Float[N]… name = […]` literals and partial aliases."""
    arrays: dict[str, Any] = {}
    if unit.main is None:
        return arrays
    for stmt in unit.main.body.stmts:
        if not (
            isinstance(stmt, StateBind)
            and stmt.ty is not None
            and stmt.ty.name == "Float"
            and len(stmt.ty.args) >= 1
            and len(stmt.names) == 1
        ):
            continue
        name = stmt.names[0]
        if isinstance(stmt.expr, ListExpr):
            values = _literal_tensor(stmt.expr)
            if values is not None:
                arrays[name] = values
            continue
        if isinstance(stmt.expr, OpIndexed):
            root, index_exprs = _peel_indexed(stmt.expr)
            if not isinstance(root, OpVar) or root.name not in arrays:
                continue
            indices: list[int] = []
            ok = True
            for index_expr in index_exprs:
                if not isinstance(index_expr, OpLit):
                    ok = False
                    break
                indices.append(int(index_expr.value))
            if not ok:
                continue
            try:
                arrays[name] = _slice_tensor(arrays[root.name], indices)
            except IndexError:
                continue
    return arrays


def _peel_indexed(expr: OpExpr) -> tuple[OpExpr, list[OpExpr]]:
    indices: list[OpExpr] = []
    cur: OpExpr = expr
    while isinstance(cur, OpIndexed):
        indices.append(cur.index)
        cur = cur.base
    indices.reverse()
    return cur, indices


def _lookup_tensor(data: Any, indices: Sequence[int]) -> float:
    cur: Any = data
    for index in indices:
        if not isinstance(cur, list) or index < 0 or index >= len(cur):
            raise IndexError(index)
        cur = cur[index]
    if isinstance(cur, list):
        raise ValueError("indexed coefficient is not fully applied")
    return float(cur)


def _slice_tensor(data: Any, indices: Sequence[int]) -> Any:
    """Return the subtensor after applying a proper prefix of indices."""
    cur: Any = data
    for index in indices:
        if not isinstance(cur, list) or index < 0 or index >= len(cur):
            raise IndexError(index)
        cur = cur[index]
    return cur
