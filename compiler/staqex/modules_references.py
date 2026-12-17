"""Modules: references."""

from __future__ import annotations
from typing import Any
from .ast_nodes import Attr, Call, CompilationUnit, FunDecl, Pipe, StateBind, Var


def _collect_free_call_names(expr: Any, out: set[str]) -> None:
    """Collect bare free-fn callee names used inside an expression tree.

    Includes Call callees and bare pipe stages (``seed |> dbl_priority``) so
    selective import can transitively link unary pipeline helpers (LISS-0299).
    """
    if expr is None:
        return
    if isinstance(expr, Call):
        if isinstance(expr.callee, Var):
            out.add(expr.callee.name)
        else:
            _collect_free_call_names(expr.callee, out)
        for a in expr.args:
            _collect_free_call_names(a, out)
        if getattr(expr, "kwargs", None):
            for _k, v in expr.kwargs or []:
                _collect_free_call_names(v, out)
        return
    if isinstance(expr, Pipe):
        _collect_free_call_names(expr.lhs, out)
        # Bare unary stage: `… |> free_fn` (rhs is Var, not Call).
        if isinstance(expr.rhs, Var):
            out.add(expr.rhs.name)
        else:
            _collect_free_call_names(expr.rhs, out)
        return
    if isinstance(expr, Attr):
        _collect_free_call_names(expr.obj, out)
        return
    if isinstance(expr, Var):
        # Do not treat free Var uses as callees (would pull param names).
        return
    for v in getattr(expr, "__dict__", {}).values():
        if isinstance(v, list):
            for it in v:
                _collect_free_call_names(it, out)
        else:
            _collect_free_call_names(v, out)


def _fun_body_free_call_names(fun: FunDecl) -> set[str]:
    """Names of free-fn Calls appearing in a FunDecl body (LISS-0295)."""
    from .ast_nodes import ReturnStmt, StateBind, AssignStmt, ExprStmt

    out: set[str] = set()
    for stmt in fun.body.stmts:
        if isinstance(stmt, ReturnStmt):
            _collect_free_call_names(stmt.expr, out)
        elif isinstance(stmt, StateBind):
            _collect_free_call_names(stmt.expr, out)
        elif isinstance(stmt, AssignStmt):
            _collect_free_call_names(stmt.value, out)
        elif isinstance(stmt, ExprStmt):
            _collect_free_call_names(stmt.expr, out)
        else:
            # Generic walk for less common stmt shapes.
            for v in getattr(stmt, "__dict__", {}).values():
                _collect_free_call_names(v, out)
    if fun.body.result is not None:
        _collect_free_call_names(fun.body.result, out)
    return out


def _expand_selective_with_transitive_funs(
    unit: CompilationUnit, allowed: set[str]
) -> set[str]:
    """Expand selective import names with same-unit free-fn callees (LISS-0295).

    ADR 0177 keeps the *entry* import list selective; sibling helpers needed to
    *execute* a selected free-fn are linked transitively from the same module
    so nested free-fn scores need not be inlined at the sample surface.
    """
    funs: dict[str, FunDecl] = {}
    for decl in unit.decls:
        if isinstance(decl, FunDecl):
            funs[decl.name] = decl
            q = decl.qualified_name
            if q != decl.name:
                funs[q] = decl
    expanded = set(allowed)
    frontier = set(allowed)
    while frontier:
        name = frontier.pop()
        fun = funs.get(name)
        if fun is None:
            continue
        for callee in _fun_body_free_call_names(fun):
            if callee in expanded:
                continue
            cfun = funs.get(callee)
            if cfun is None:
                continue
            # Only link helpers that would themselves be importable.
            if cfun.visibility not in {"public", "module", "package"}:
                continue
            expanded.add(callee)
            frontier.add(callee)
    return expanded


def _collect_entry_refs(unit: CompilationUnit) -> set[str]:
    refs: set[str] = set()

    def add_expr(expr: Any) -> None:
        if expr is None:
            return
        if isinstance(expr, Var):
            refs.add(expr.name)
            return
        if isinstance(expr, Attr):
            cur: Any = expr
            parts: list[str] = []
            while isinstance(cur, Attr):
                parts.append(cur.name)
                cur = cur.obj
            if isinstance(cur, Var):
                parts.append(cur.name)
                parts.reverse()
                refs.add(parts[0])
                refs.add(".".join(parts))
            add_expr(expr.obj)
            return
        if isinstance(expr, Call):
            add_expr(expr.callee)
            for a in expr.args:
                add_expr(a)
            return
        for v in getattr(expr, "__dict__", {}).values():
            if isinstance(v, list):
                for it in v:
                    add_expr(it)
            else:
                add_expr(v)

    if unit.main is not None:
        for stmt in unit.main.body.stmts:
            if isinstance(stmt, StateBind):
                add_expr(stmt.expr)
            else:
                add_expr(getattr(stmt, "expr", None))
                add_expr(getattr(stmt, "target", None))
                add_expr(getattr(stmt, "value", None))
    return refs
