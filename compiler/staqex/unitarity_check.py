"""Public entry point for static unitarity and isometry checks."""

from __future__ import annotations

from typing import Any

from .ast_nodes import CompilationUnit, Measure, Snapshot, StateBind
from .static_operator_resolution import collect_static_operator_context
from .unitarity_closed import _is_numeric_lit, _lit_value
from .unitarity_expression import _check_expr_unitarity
from .unitarity_lineage import (
    _check_measure_target,
    _expr_is_classical_scalar,
    _expr_is_quantum,
)

def check_unitarity(unit: CompilationUnit) -> list[dict[str, Any]]:
    diags: list[dict[str, Any]] = []
    if unit.main is None:
        return diags

    from .ast_nodes import FunDecl

    # LISS-0411: struct-of-literals constant folding (ADR 0206 completion
    # for this static-only pass -- no live Evaluator state exists here).
    _, _, objects = collect_static_operator_context(unit)

    operators: dict[str, Any] = {}
    from .stdlib.prelude import PRELUDE_CONSTANTS

    scalars: dict[str, float] = dict(PRELUDE_CONSTANTS)
    quantum: dict[str, bool] = {}  # coherent (incl. phase)
    strict: dict[str, bool] = {}  # ket / gates / interfer
    classical: dict[str, bool] = {}  # expect / Float scalars — not measurable
    for name in PRELUDE_CONSTANTS:
        classical[name] = True

    # Library functions: check Operator locals inside their own lexical scope.
    for decl in unit.decls:
        if not isinstance(decl, FunDecl):
            continue
        local_operators: dict[str, Any] = {}
        for stmt in decl.body.stmts:
            if not isinstance(stmt, StateBind):
                continue
            if stmt.ty is not None and stmt.ty.name == "Operator":
                if len(stmt.names) == 1:
                    local_operators[stmt.names[0]] = stmt.expr
                continue
            _check_expr_unitarity(
                stmt.expr, quantum, strict, local_operators, scalars, objects, unit, diags
            )

    for stmt in unit.main.body.stmts:
        if not isinstance(stmt, StateBind):
            if isinstance(stmt, Measure):
                _check_measure_target(stmt.expr, classical, diags)
                _check_expr_unitarity(
                    stmt.expr, quantum, strict, operators, scalars, objects, unit, diags
                )
            elif isinstance(stmt, Snapshot):
                _check_expr_unitarity(
                    stmt.expr, quantum, strict, operators, scalars, objects, unit, diags
                )
            continue
        if stmt.ty is not None and stmt.ty.name == "Operator":
            if len(stmt.names) == 1:
                operators[stmt.names[0]] = stmt.expr
            continue
        if (
            stmt.ty is not None
            and stmt.ty.name not in {"State", "Operator", "Delta"}
            and len(stmt.names) == 1
            and _is_numeric_lit(stmt.expr)
        ):
            scalars[stmt.names[0]] = float(_lit_value(stmt.expr))
            classical[stmt.names[0]] = True

        q = _expr_is_quantum(stmt.expr, quantum, strict_mode=False)
        s = _expr_is_quantum(stmt.expr, strict, strict_mode=True)
        is_class = _expr_is_classical_scalar(stmt.expr, classical)
        for n in stmt.names:
            quantum[n] = q
            strict[n] = s
            if is_class:
                classical[n] = True

        _check_expr_unitarity(
            stmt.expr, quantum, strict, operators, scalars, objects, unit, diags
        )

    return diags
