"""Scientific semantic operation inputs."""

from __future__ import annotations
from typing import TYPE_CHECKING, Any
from ..ast_nodes import Call, StateBind, Var


def _operation_inputs(unit, core, register_sizes, parameter_bindings):
    for stmt in unit.main.body.stmts:
        if (
            isinstance(stmt, StateBind)
            and stmt.ty is not None
            and stmt.ty.name == "QubitRegister"
            and stmt.names
            and stmt.ty.args
            and stmt.ty.args[0].name.isdigit()
        ):
            register_sizes[stmt.names[0]] = int(stmt.ty.args[0].name)
        if (
            isinstance(stmt, StateBind)
            and stmt.ty is not None
            and stmt.ty.name == "Param"
            and stmt.names
            and isinstance(stmt.expr, Call)
            and isinstance(stmt.expr.callee, Var)
            and stmt.expr.callee.name == "parameter"
            and stmt.expr.args
            and hasattr(stmt.expr.args[0], "value")
        ):
            parameter_bindings[stmt.names[0]] = str(stmt.expr.args[0].value)

    def source_node_id(span: Any) -> str:
        matches = [
            node.node_id
            for node in core.nodes
            if node.provenance[1] == getattr(span, "line", 0)
            and node.provenance[2] == getattr(span, "col", 0)
        ]
        return matches[-1] if matches else ""

    def provenance(span: Any, source: str) -> tuple[tuple[str, Any], ...]:
        return (
            ("line", getattr(span, "line", 0)),
            ("col", getattr(span, "col", 0)),
            ("source", source),
            ("source_node_id", source_node_id(span)),
        )
    return source_node_id, provenance
