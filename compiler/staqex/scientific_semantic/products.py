"""Scientific semantic products."""

from __future__ import annotations
from typing import TYPE_CHECKING, Any
from ..ast_nodes import OpBin, StateBind, TensorExpr
from .model import ScientificSemanticIR
from .provenance import _source_node_id_for_span


def _direct_product_children(
    value: Any, source_node_ids: dict[int, str]
) -> tuple[str, ...] | None:
    """Return direct source children for product-like semantic nodes."""

    if isinstance(value, OpBin):
        return (
            source_node_ids.get(id(value.lhs), ""),
            source_node_ids.get(id(value.rhs), ""),
        )
    if isinstance(value, TensorExpr):
        return (
            source_node_ids.get(id(value.left), ""),
            source_node_ids.get(id(value.right), ""),
        )
    return None


def _product_kind(value: Any) -> str | None:
    """Classify product structure without changing legacy meaning_kind."""

    if isinstance(value, OpBin) and value.op == "*":
        return "operator_product"
    if isinstance(value, TensorExpr):
        return "tensor_product"
    return None


def _product_dimensions(product_kind: str | None) -> str:
    """Expose unresolved tensor dimensions without claiming numeric closure."""

    if product_kind == "tensor_product":
        return "tensor[unknown,unknown]"
    return "unknown"


def _has_bounded_non_unitary_product(unit: Any, core: ScientificSemanticIR) -> bool:
    """Detect a direct scalar/Pauli Operator declaration, not Hamiltonian terms."""

    if unit.main is None:
        return False
    semantic_nodes = {node.node_id: node for node in core.nodes}
    for statement in unit.main.body.stmts:
        if (
            not isinstance(statement, StateBind)
            or statement.ty is None
            or statement.ty.name != "Operator"
            or not isinstance(statement.expr, OpBin)
            or statement.expr.op != "*"
        ):
            continue
        node_id = _source_node_id_for_span(core, statement.expr.span)
        node = semantic_nodes.get(node_id)
        if node is None or node.product_kind != "operator_product":
            continue
        operand_kinds = {type(statement.expr.lhs).__name__, type(statement.expr.rhs).__name__}
        if {"OpLit", "OpPauli"}.issubset(operand_kinds):
            return True
    return False
