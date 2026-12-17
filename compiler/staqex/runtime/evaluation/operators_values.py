"""Operators: values."""

from __future__ import annotations
from typing import Any, Mapping
from ...ast_nodes import SetComprehension, StateBind
from .values import evaluate_value
from ...continuous_lowering import GridHamiltonianRef


def lookup_set_comprehension_value(
    context, name: str
) -> tuple[tuple[Any, ...], int] | None:
    """LISS-0430: find `name`'s defining `Set name = { ... }` statement
    in `main()` and re-evaluate its comprehension directly. Set
    comprehensions are pure/deterministic (LISS-0429's own bound
    variable never touches per-World data), so re-evaluating here --
    rather than threading the live `Joint` through the whole Operator-
    resolution call chain just to read one already-computed,
    world-independent value back out of it -- gives the identical
    answer with far less invasive plumbing. Also returns the domain's
    own `n` (needed to materialize the empty-`F` identity below, since
    an empty `elements` tuple carries no pattern to infer it from)."""
    from ...ast_nodes import SetPowerDomain

    unit = context._compilation_unit()
    if unit is None or unit.main is None:
        return None
    for stmt in unit.main.body.stmts:
        if (
            isinstance(stmt, StateBind)
            and stmt.names == [name]
            and stmt.ty is not None
            and stmt.ty.name == "Set"
            and isinstance(stmt.expr, SetComprehension)
        ):
            elements = context._evaluate_set_comprehension(stmt.expr, {})
            domain = stmt.expr.domain
            width = (
                int(evaluate_value(context, domain.width, {}))
                if isinstance(domain, SetPowerDomain)
                else 0
            )
            return elements, width
    return None


def lower_operator_value(
    context,
    expr: Any,
    *,
    extra_arrays: Mapping[str, Any] | None = None,
    objects: Mapping[str, Any] | None = None,
) -> Any:
    """Resolve an Operator AST's remaining non-literal nodes (struct
    fields, nested Operator-returning calls, finite binders) via
    `resolve_operator_tree` (LISS-0407/LISS-0410 unifies what used
    to be several separate, bolted-on passes into one recursive
    resolver)."""
    from .operators import operator_array_context, resolve_operator_tree

    if expr is None or isinstance(expr, (GridHamiltonianRef, str)):
        return expr
    arrays = operator_array_context(context)
    if extra_arrays:
        arrays.update(extra_arrays)
    return resolve_operator_tree(context, expr, arrays=arrays, objects=objects)
