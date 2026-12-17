"""Operators: factories."""

from __future__ import annotations
from typing import Any
from ...ast_nodes import (
    Attr,
    Call,
    FunDecl,
    OpAttr,
    OpBinder,
    OpVar,
    ReturnStmt,
    StateBind,
    Var,
)
from .errors import KernelError
from ..op_attr_elaboration import (
    OpAttrElaborationError,
    materialize_op_attrs,
    materialize_op_scalar_vars,
)
from .values import evaluate_value
from .operators_values import lower_operator_value


def resolve_operator_factory_call(context, expr: Call, fun: FunDecl) -> Any:
    """Evaluate a `fn … -> Operator` Call into a materialized OpExpr.

    LISS-0297: object (struct/class) params bind under **parameter** names so
    ``return coeffs.congestion * Z[0]`` elaborates even when the caller
    passed a differently named outer object (``drive_h(k)``).
    """
    from .operators import operator_array_context, resolve_operator

    local_scalars: dict[str, float] = {}
    local_ops: dict[str, Any] = {}
    # Param-name → ClassInstance | StructValue for OpAttr elaboration.
    local_objects: dict[str, Any] = {}
    # Param-name → Float[N]… array (LISS-0407): closes the gap where a
    # Float[N] array threaded as a function parameter and indexed
    # inside that function's own `sum` binder body never reached the
    # binder-lowering pass (`cannot compile sparse Pauli for OpBinder`).
    local_arrays: dict[str, Any] = {}
    caller_arrays = operator_array_context(context)
    if len(expr.args) != len(fun.params):
        raise KernelError(
            f"`{fun.name}` expects {len(fun.params)} args, "
            f"got {len(expr.args)}"
        )
    for param, arg in zip(fun.params, expr.args):
        if param.ty is not None and param.ty.name == "Operator":
            continue
        if (
            param.ty is not None
            and param.ty.name == "Float"
            and len(param.ty.args) >= 1
            and isinstance(arg, Var)
            and arg.name in caller_arrays
        ):
            local_arrays[param.name] = caller_arrays[arg.name]
            continue
        # Object params (struct/class) — map under the parameter name.
        if isinstance(arg, Var) and arg.name in context._object_environment():
            local_objects[param.name] = context._object_environment()[arg.name]
            continue
        try:
            local_scalars[param.name] = float(evaluate_value(context, arg, {}))
        except (KernelError, TypeError, ValueError):
            if isinstance(arg, Var) and arg.name in context._scalar_environment():
                local_scalars[param.name] = float(context._scalar_environment()[arg.name])
    # Attr / classical eval frame: free-fn locals prefer param-bound objects.
    local_assign: dict[str, Any] = dict(local_objects)
    local_assign.update(local_scalars)
    attr_objects: dict[str, Any] = dict(context._object_environment())
    attr_objects.update(local_objects)

    def _fold_scalars_and_attrs(raw: Any) -> Any:
        folded = materialize_op_scalar_vars(
            raw,
            local_scalars,
            local_operators=local_ops,
        )
        try:
            folded = materialize_op_attrs(
                folded, attr_objects, operators=context._operator_environment()
            )
        except OpAttrElaborationError as exc:
            raise KernelError(str(exc)) from exc
        return folded

    def _materialize_op(raw: Any) -> Any:
        folded = _fold_scalars_and_attrs(raw)
        return lower_operator_value(context, folded, extra_arrays=local_arrays)

    for stmt in fun.body.stmts:
        if not isinstance(stmt, StateBind) or stmt.ty is None:
            continue
        if stmt.ty.name == "Operator" and len(stmt.names) == 1:
            # LISS-0410: resolve against this call's own param-name
            # object scope (attr_objects), not module-level
            # context._object_environment() -- a factory-local `Operator H = c.field *
            # ...` must see the callee's own parameter `c`.
            # LISS-0434: fold this call's own scalar params/struct
            # attrs (e.g. a width `n` used as a Sigma binder's own
            # `0..n-1` range bound, or `w.activity` as a per-term
            # coefficient inside the binder body, not just as an
            # already-built Operator's outer scale) BEFORE resolving
            # -- `_resolve_operator_expr` eagerly lowers the whole
            # binder (domain and body) in one static pass, which fails
            # closed on an unresolved name/OpAttr rather than
            # deferring; substituting first, the same way `body`/
            # `guard` are already substituted by `_map_op_tree`, avoids
            # that instead of only folding the (already-crashed)
            # result afterward.
            pre_folded = _fold_scalars_and_attrs(stmt.expr)
            raw = resolve_operator(
                context,
                pre_folded,
                objects=attr_objects,
                extra_arrays=local_arrays,
            )
            local_ops[stmt.names[0]] = _materialize_op(raw)
            continue
        if (
            stmt.ty.name
            not in {
                "State",
                "Operator",
                "Delta",
                "POVM",
                "DensityState",
                "QubitRegister",
            }
            and stmt.ty.name not in context._class_environment()
            and stmt.ty.name not in context._struct_environment()
            and stmt.ty.name not in context._enum_environment()
            and len(stmt.names) == 1
        ):
            # Closed globals, or Attr on a free-fn object param (local_objects).
            expr_closed = context._is_closed(stmt.expr)
            if (
                not expr_closed
                and isinstance(stmt.expr, Attr)
                and isinstance(stmt.expr.obj, Var)
                and stmt.expr.obj.name in local_objects
            ):
                expr_closed = True
            if not expr_closed:
                continue
            try:
                local_scalars[stmt.names[0]] = float(
                    evaluate_value(context, stmt.expr, local_assign)
                )
                local_assign[stmt.names[0]] = local_scalars[stmt.names[0]]
            except (KernelError, TypeError, ValueError):
                pass
    result = next(
        (stmt.expr for stmt in fun.body.stmts if isinstance(stmt, ReturnStmt)),
        fun.body.result,
    )
    if isinstance(result, (Var, OpVar)) and result.name in local_ops:
        return lower_operator_value(context, local_ops[result.name])
    if result is not None and not isinstance(result, (Var, OpVar)):
        return _materialize_op(result)
    return expr
