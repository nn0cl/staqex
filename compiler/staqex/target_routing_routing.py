"""Target routing: routing."""

from __future__ import annotations
from typing import Mapping
from .target_routing_diagnostics import _empty_schedule, _infeasible
from .target_routing_layout import _adjacency, _shortest_path, _apply_physical_swap


def _native_supported(kind: str, native_operations: tuple[str, ...]) -> bool:
    if kind in native_operations:
        return True
    if kind == "h":
        return "rz" in native_operations and "sx" in native_operations
    return False


def _native_target(kind: str, native_operations: tuple[str, ...]) -> str:
    if kind in native_operations:
        return kind
    return "sx+rz"


def _route_two_qubit(
    *,
    operation: LogicalOperation,
    mapping: dict[str, int],
    graph: Mapping[int, set[int]],
    swap_counter: list[int],
) -> tuple[InsertedOperation, ...] | None:
    from .target_routing import InsertedOperation

    left_id = operation.resources[0].logical_id
    right_id = operation.resources[1].logical_id
    path = _shortest_path(graph, mapping[left_id], mapping[right_id])
    if path is None:
        return None
    if len(path) <= 2:
        return ()

    insertions: list[InsertedOperation] = []
    for index in range(len(path) - 1, 1, -1):
        left, right = path[index - 1], path[index]
        pair = (min(left, right), max(left, right))
        swap_counter[0] += 1
        insertions.append(
            InsertedOperation(
                operation_id=f"swap.{swap_counter[0]}",
                kind="swap",
                physical_pair=pair,
                justification_ids=(operation.operation_id,),
            )
        )
        _apply_physical_swap(mapping, left, right)
    return tuple(insertions)


def _route_operations(
    *,
    operations: tuple[LogicalOperation, ...],
    resources: tuple[LogicalResourceId, ...],
    layout: LayoutResult,
    snapshot: TargetSnapshot,
    pipeline_id: str,
) -> RoutingResult | TargetPipelineResult:
    from .target_routing import InsertedOperation, RoutingResult

    working_map = dict(layout.mapping)
    graph = _adjacency(snapshot)
    insertions: list[InsertedOperation] = []
    swap_counter = [0]
    for operation in operations:
        if len(operation.resources) < 2:
            continue
        routed = _route_two_qubit(
            operation=operation,
            mapping=working_map,
            graph=graph,
            swap_counter=swap_counter,
        )
        if routed is None:
            return _infeasible(
                pipeline_id=pipeline_id,
                code="TARGET_TOPOLOGY_INFEASIBLE",
                message="no connectivity path for two-qubit operation",
                layout=layout,
                routing=RoutingResult(
                    stage="routing",
                    insertions=tuple(insertions),
                    logical_resources=resources,
                    provenance=("routing", "topology-reject"),
                ),
                schedule=_empty_schedule(snapshot.timing_resolution),
            )
        insertions.extend(routed)
    return RoutingResult(
        stage="routing",
        insertions=tuple(insertions),
        logical_resources=resources,
        provenance=("routing", "deterministic-v1"),
    )
