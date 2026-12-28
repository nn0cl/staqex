"""Scientific semantic source nodes."""

from __future__ import annotations
from typing import TYPE_CHECKING, Any
from ..ast_nodes import Call, EvolveExpr, StateBind, Var
from .model import SemanticNode, SemanticProvenance
from .products import _direct_product_children, _product_kind, _product_dimensions
from .roles import _role_for, _type_for, _intent_for, _meaning_kind, _state_role


def _collect_source_nodes(unit):
    nodes: list[SemanticNode] = []
    counter = 0
    source_node_ids: dict[int, str] = {}

    def is_quantum_exponential(call: Call) -> bool:
        if len(call.args) != 1:
            return False
        names: set[str] = set()

        def collect(value: Any) -> None:
            if isinstance(value, Var):
                names.add(value.name)
                return
            if isinstance(value, (tuple, list)):
                for item in value:
                    collect(item)
                return
            if hasattr(value, "__dataclass_fields__"):
                for field_name in value.__dataclass_fields__:
                    collect(getattr(value, field_name))

        collect(call.args[0])
        return "i" in names and len(names) >= 2

    def visit(value: Any, parent: str | None = None) -> None:
        nonlocal counter
        if value is None or isinstance(value, (str, int, float, bool, bytes)):
            return
        if isinstance(value, (tuple, list)):
            for item in value:
                visit(item, parent)
            return
        if not hasattr(value, "__dataclass_fields__"):
            return
        span = getattr(value, "span", None)
        counter += 1
        node_id = f"ssc:{counter}"
        source_node_ids[id(value)] = node_id
        name = type(value).__name__
        if isinstance(value, Call) and isinstance(value.callee, Var):
            if value.callee.name == "Limit":
                name = "Limit"
            elif value.callee.name == "exp" and is_quantum_exponential(value):
                name = "ExactExponential"
            elif value.callee.name in {"phase", "path_phase"}:
                name = "PhaseExpr"
            elif value.callee.name == "interfer":
                name = "InterferenceExpr"
        role = _role_for(name)
        child_start = len(nodes)
        for field_name in value.__dataclass_fields__:
            visit(getattr(value, field_name), node_id)
        children = tuple(node.node_id for node in nodes[child_start:])
        direct_children = _direct_product_children(value, source_node_ids)
        product_kind = _product_kind(value)
        if direct_children is not None:
            children = direct_children
        control_source_node_id = None
        branch_rules: tuple[tuple[tuple[str, Any], ...], ...] = ()
        phase_metadata: tuple[tuple[str, Any], ...] = ()
        branch_relationship: str | None = None
        if name == "WhenExpr":
            control_value = value.ctrl
            if isinstance(control_value, Var) and unit.main is not None:
                for statement in unit.main.body.stmts:
                    if (
                        isinstance(statement, StateBind)
                        and statement.names
                        and statement.names[0] == control_value.name
                    ):
                        control_value = statement.expr
                        break
            control_source_node_id = source_node_ids.get(id(control_value))
            branch_rules = tuple(
                (
                    ("pattern", arm.pat),
                    ("is_else", arm.is_else),
                    ("source_node_id", source_node_ids.get(id(arm), "")),
                )
                for arm in value.arms
            )
        is_interfer = (
            isinstance(value, Call)
            and isinstance(value.callee, Var)
            and value.callee.name == "interfer"
        )
        if is_interfer:
            operand_ids = tuple(source_node_ids.get(id(arg), "") for arg in value.args)
            children = operand_ids
            phase_metadata = (("phase_role", "relative_phase"), ("exactness", "exact"))
            branch_relationship = "coherent_operand_superposition"
        nodes.append(
            SemanticNode(
                node_id=node_id,
                kind=name,
                children=children,
                role_lane="quantum" if is_interfer else role,
                type=_type_for(name),
                dimensions=_product_dimensions(product_kind),
                exactness="exact"
                if name in {"Limit", "ExactExponential", "EvolveExpr"}
                else "unresolved",
                intent="interference" if is_interfer else _intent_for(name),
                provenance=SemanticProvenance(
                    "sqx",
                    getattr(span, "line", 0),
                    getattr(span, "col", 0),
                    node_id,
                ),
                meaning_kind="interference" if is_interfer else _meaning_kind(name),
                state_role="interference_state" if is_interfer else _state_role(name),
                child_source_node_ids=(direct_children or children),
                control_source_node_id=control_source_node_id,
                branch_rules=branch_rules,
                phase_metadata=phase_metadata,
                branch_relationship=branch_relationship,
                product_kind=product_kind,
            )
        )

    visit(unit)
    if not nodes:
        nodes.append(
            SemanticNode(
                "ssc:unit",
                "CompilationUnit",
                (),
                "mathematical",
                "Unit",
                "",
                "exact",
                "source",
                SemanticProvenance("sqx", 0, 0, "ssc:unit"),
            )
        )
    return nodes, source_node_ids
