"""Operators: methods."""

from __future__ import annotations
from typing import Any
from ...ast_nodes import AssignStmt, Attr, Call, OpLit, OpVar, ReturnStmt, StateBind, Var
from .errors import KernelError
from ..op_attr_elaboration import materialize_op_scalar_vars
from .values import evaluate_value
from .operators_projectors import _numeric_fields
from .operators_values import lower_operator_value


def resolve_operator_method_call(context, expr: Call) -> Any:
    """Evaluate `recv.method(…)` returning Operator (LISS-0139)."""
    callee = expr.callee
    if not isinstance(callee, Attr):
        return expr
    recv_expr = callee.obj
    method_name = callee.name
    inst = context._resolve_receiver_instance(recv_expr)
    if inst is None:
        raise KernelError(
            f"Operator method call requires a bound receiver "
            f"(got `{type(recv_expr).__name__}`)"
        )
    if getattr(inst, "class_name", None) is None:
        raise KernelError(
            f"Operator method `{method_name}` requires a class instance"
        )
    classes = context._class_environment()
    cls = classes.get(inst.class_name) or classes.get(inst.class_name.split(".")[-1])
    if cls is None:
        raise KernelError(f"unknown class `{inst.class_name}`")
    method = next((m for m in cls.methods if m.name == method_name), None)
    if method is None:
        raise KernelError(
            f"class `{inst.class_name}` has no method `{method_name}`"
        )
    if method.return_type is None or method.return_type.name != "Operator":
        raise KernelError(
            f"method `{method_name}` must return Operator for "
            f"`Operator … = recv.{method_name}(…)`"
        )
    # Evaluate method body with `this` = receiver; reuse factory scalar fold.
    prev_this = context._current_receiver()
    context._set_current_receiver(inst)
    try:
        local_scalars: dict[str, float] = {}
        local_ops: dict[str, Any] = {}
        # Seed scalars from instance fields (this.J → Float J pattern).
        for fname, fval in inst.fields.items():
            try:
                local_scalars[fname] = float(fval)
            except (TypeError, ValueError):
                pass
        if len(expr.args) != len(method.params):
            raise KernelError(
                f"`{method_name}` expects {len(method.params)} args, "
                f"got {len(expr.args)}"
            )
        for param, arg in zip(method.params, expr.args):
            if param.ty is not None and param.ty.name == "Operator":
                continue
            try:
                local_scalars[param.name] = float(evaluate_value(context, arg, {}))
            except (KernelError, TypeError, ValueError):
                if isinstance(arg, Var) and arg.name in context._scalar_environment():
                    local_scalars[param.name] = float(context._scalar_environment()[arg.name])
        for stmt in method.body.stmts:
            if isinstance(stmt, ReturnStmt):
                continue
            if isinstance(stmt, AssignStmt):
                context._execute_assignment(stmt)
                local_scalars.update(_numeric_fields(inst.fields))
                continue
            if not isinstance(stmt, StateBind) or stmt.ty is None:
                continue
            if stmt.ty.name == "Operator" and len(stmt.names) == 1:
                raw = stmt.expr
                # Resolve this.field / local Float into OpLit via scalars.
                local_ops[stmt.names[0]] = lower_operator_value(
                    context,
                    materialize_op_scalar_vars(
                        raw,
                        {**_numeric_fields(inst.fields), **local_scalars},
                        local_operators=local_ops,
                    ),
                )
                continue
            if stmt.ty.name == "Float" and len(stmt.names) == 1:
                try:
                    local_scalars[stmt.names[0]] = float(
                        evaluate_value(context, stmt.expr, {})
                    )
                except (KernelError, TypeError, ValueError):
                    pass
        result = next(
            (
                stmt.expr
                for stmt in method.body.stmts
                if isinstance(stmt, ReturnStmt)
            ),
            method.body.result,
        )
        field_scalars = _numeric_fields(inst.fields)
        merged = {**field_scalars, **local_scalars}
        if isinstance(result, (Var, OpVar)) and result.name in local_ops:
            return lower_operator_value(
                context,
                materialize_op_scalar_vars(
                    local_ops[result.name], merged, local_operators=local_ops
                ),
            )
        if result is not None and not isinstance(result, (Var, OpVar)):
            return lower_operator_value(
                context,
                materialize_op_scalar_vars(
                    result, merged, local_operators=local_ops
                ),
            )
        raise KernelError(
            f"method `{method_name}` did not return an Operator"
        )
    finally:
        context._set_current_receiver(prev_this)
