"""Lowering dag circuit."""

from __future__ import annotations
from ....ast_nodes import Coin, Span
from ....ir.dag import Dag
from ..circuit import Circuit, Gate
from ....scientific_semantic.limits import (
    MIXTURE_PROJECTION_REJECTION_CODE,
    MIXTURE_PROJECTION_REJECTION_REASON,
)
from .allocation import _rejected_target_circuit


def _from_dag(dag: Dag) -> Circuit:
    gates: list[Gate] = []
    notes = ["DAG heuristic lowering (no AST coin/when pattern)"]
    qmap: dict[int, int] = {}
    next_q = 0

    def q_for(nid: int) -> int:
        nonlocal next_q
        if nid not in qmap:
            qmap[nid] = next_q
            next_q += 1
        return qmap[nid]

    for n in dag.nodes:
        if n.kind == "coin":
            q = q_for(n.id)
            gates.append(Gate("h", (q,), comment=f"dag coin n{n.id}"))
        elif n.kind == "when":
            # CX if has ≥2 inputs (ctrl + body)
            if len(n.inputs) >= 2:
                c, t = q_for(n.inputs[0]), q_for(n.id)
                if c == t:
                    t = q_for(n.id + 10_000)  # force distinct
                gates.append(Gate("cx", (c, t), comment=f"dag when n{n.id}"))
            else:
                q = q_for(n.id)
                gates.append(Gate("rz", (q,), angle=0.0, comment=f"dag when rz n{n.id}"))
        elif n.kind == "interfer":
            for inp in n.inputs:
                q = q_for(inp)
                gates.append(Gate("rz", (q,), angle=0.0, comment=f"dag interfer phase n{n.id}"))
            q = q_for(n.id)
            gates.append(Gate("h", (q,), comment=f"dag interfer mix n{n.id}"))
        elif n.kind == "measure":
            src = n.inputs[0] if n.inputs else n.id
            q = q_for(src)
            gates.append(Gate("measure", (q,), bits=(0,), comment=f"dag measure n{n.id}"))

    if not any(g.name == "measure" for g in gates):
        q = 0 if next_q == 0 else next_q - 1
        if next_q == 0:
            next_q = 1
            gates.append(Gate("h", (0,), comment="dag empty"))
        gates.append(Gate("measure", (q,), bits=(0,)))

    return Circuit(n_qubits=max(next_q, 1), n_bits=1, gates=gates, notes=notes)


def _reject_mixture_projection(
    *,
    source_span: Span,
    source_transform: str,
    source_node_id: str,
) -> Circuit:
    """Reject a Coin/Mix realization without allocating target artifacts."""
    return _rejected_target_circuit(
        MIXTURE_PROJECTION_REJECTION_CODE,
        {
            "source_span": source_span,
            "source_transform": source_transform,
            "state_shape": "State",
            "realization_kind": "rejected",
            "realization_policy": "finite_projection_required",
            "capability_rejection_or_null": MIXTURE_PROJECTION_REJECTION_REASON,
            "reason": MIXTURE_PROJECTION_REJECTION_REASON,
            "source_node_id": source_node_id,
        },
    )
