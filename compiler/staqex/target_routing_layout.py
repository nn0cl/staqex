"""Target routing: layout."""

from __future__ import annotations
from collections import deque
from typing import Mapping


def _snapshot_is_valid(snapshot: TargetSnapshot) -> bool:
    return bool(
        snapshot.snapshot_id
        and snapshot.profile_id
        and snapshot.schema_version
        and snapshot.physical_qubits
        and snapshot.timing_resolution
        and snapshot.max_logical_qubits > 0
        and snapshot.max_concurrent_measurements > 0
    )


def _adjacency(snapshot: TargetSnapshot) -> dict[int, set[int]]:
    graph: dict[int, set[int]] = {qubit: set() for qubit in snapshot.physical_qubits}
    for left, right in snapshot.connectivity:
        if left in graph and right in graph:
            graph[left].add(right)
            graph[right].add(left)
    return graph


def _shortest_path(
    graph: Mapping[int, set[int]], start: int, goal: int
) -> tuple[int, ...] | None:
    if start == goal:
        return (start,)
    queue: deque[tuple[int, ...]] = deque(((start,),))
    seen = {start}
    while queue:
        path = queue.popleft()
        node = path[-1]
        for neighbor in sorted(graph.get(node, ())):
            if neighbor in seen:
                continue
            nxt = path + (neighbor,)
            if neighbor == goal:
                return nxt
            seen.add(neighbor)
            queue.append(nxt)
    return None


def _apply_physical_swap(mapping: dict[str, int], left: int, right: int) -> None:
    logical_left = next(
        (logical for logical, physical in mapping.items() if physical == left),
        None,
    )
    logical_right = next(
        (logical for logical, physical in mapping.items() if physical == right),
        None,
    )
    if logical_left is not None:
        mapping[logical_left] = right
    if logical_right is not None:
        mapping[logical_right] = left


def _build_layout(
    resources: tuple[LogicalResourceId, ...],
    snapshot: TargetSnapshot,
    preferred: Mapping[str, int],
) -> LayoutResult:
    from .target_routing import LayoutResult

    mapping: dict[str, int] = {}
    used: set[int] = set()
    for resource in resources:
        if resource.logical_id in preferred:
            physical = preferred[resource.logical_id]
            mapping[resource.logical_id] = physical
            used.add(physical)
    for resource in resources:
        if resource.logical_id in mapping:
            continue
        for physical in snapshot.physical_qubits:
            if physical not in used:
                mapping[resource.logical_id] = physical
                used.add(physical)
                break
    return LayoutResult(
        stage="layout",
        mapping=mapping,
        profile_id=snapshot.profile_id,
        provenance=("layout", "snapshot:" + snapshot.snapshot_id),
    )
