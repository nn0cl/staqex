"""Qpu ir: provenance."""

from __future__ import annotations
from types import MappingProxyType
from typing import Any, Mapping
from .ast_nodes import Measure
from .scientific_semantic_ir import ScientificSemanticIR


def _provenance(span: Any, source: str) -> Mapping[str, Any]:
    return MappingProxyType({"line": span.line, "col": span.col, "source": source})


def _canonical_node_for_provenance(
    provenance: Mapping[str, Any], semantic_ir: ScientificSemanticIR
) -> str | None:
    """Resolve a lowered instruction back to its source-derived node."""
    line = provenance.get("line")
    col = provenance.get("col")
    matches = [
        node.node_id
        for node in semantic_ir.nodes
        if node.provenance[1] == line and node.provenance[2] == col
    ]
    return matches[-1] if matches else None


def _attach_canonical_provenance(
    instructions: tuple[QpuInstruction, ...], semantic_ir: ScientificSemanticIR
) -> tuple[QpuInstruction, ...]:
    """Annotate every emitted instruction with its canonical source node."""
    from .qpu_ir import QpuCanonicalProjectionError, QpuInstruction

    attached: list[QpuInstruction] = []
    canonical_ids = {node.node_id for node in semantic_ir.nodes}
    for instruction in instructions:
        source_node_id = instruction.provenance.get("source_node_id")
        if source_node_id not in canonical_ids:
            source_node_id = _canonical_node_for_provenance(instruction.provenance, semantic_ir)
        if source_node_id is None:
            raise QpuCanonicalProjectionError(
                "instruction provenance does not resolve to a Scientific Semantic IR node"
            )
        provenance = dict(instruction.provenance)
        provenance["source_node_id"] = source_node_id
        if instruction.opcode != "Measure":
            provenance.setdefault("comment", f"canonical {instruction.opcode}")
        attached.append(
            QpuInstruction(
                opcode=instruction.opcode,
                qubits=instruction.qubits,
                parameter=instruction.parameter,
                provenance=MappingProxyType(provenance),
            )
        )
    return tuple(attached)
