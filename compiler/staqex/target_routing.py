"""Provider-neutral target layout, routing, native translation, and scheduling.

Uses synthetic immutable TargetSnapshot fixtures. Does not import Physics IR,
Semantic IR, provider SDKs, or live capability ports (LISS-0099).
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Any, Mapping
from .target_routing_diagnostics import (
    _diagnostic,
    _empty_layout,
    _empty_routing,
    _empty_native,
    _empty_schedule,
    _infeasible,
)
from .target_routing_layout import (
    _snapshot_is_valid,
    _adjacency,
    _shortest_path,
    _apply_physical_swap,
    _build_layout,
)
from .target_routing_routing import (
    _native_supported,
    _native_target,
    _route_two_qubit,
    _route_operations,
)
from .target_routing_scheduling import (
    _translate_native,
    _build_schedule,
    _cost,
    _measurement_mapping,
    _with_artifact_evidence,
)


Diagnostic = dict[str, Any]
STAGE_PROVENANCE = ("layout", "routing", "native", "schedule")


@dataclass(frozen=True, slots=True)
class LogicalResourceId:
    logical_id: str


@dataclass(frozen=True, slots=True)
class LogicalOperation:
    operation_id: str
    kind: str
    resources: tuple[LogicalResourceId, ...]


@dataclass(frozen=True, slots=True)
class TargetSnapshot:
    snapshot_id: str
    profile_id: str
    schema_version: str
    physical_qubits: tuple[int, ...]
    connectivity: tuple[tuple[int, int], ...]
    native_operations: tuple[str, ...]
    measurement_supported: bool
    reset_supported: bool
    timing_resolution: str
    max_concurrent_measurements: int
    max_logical_qubits: int


@dataclass(frozen=True, slots=True)
class LayoutResult:
    stage: str
    mapping: dict[str, int]
    profile_id: str
    provenance: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class InsertedOperation:
    operation_id: str
    kind: str
    physical_pair: tuple[int, int]
    justification_ids: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class RoutingResult:
    stage: str
    insertions: tuple[InsertedOperation, ...]
    logical_resources: tuple[LogicalResourceId, ...]
    provenance: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class NativeTranslation:
    stage: str
    translations: tuple[tuple[str, str], ...]
    reject_reasons: tuple[str, ...]
    provenance: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class ScheduleResult:
    stage: str
    timing_resolution: str
    barriers: tuple[str, ...]
    concurrency_assumptions: tuple[str, ...]
    provenance: tuple[str, ...]
    depth: int = 0
    duration: str = "unknown"


@dataclass(frozen=True, slots=True)
class TargetPipelineResult:
    pipeline_id: str
    status: str
    layout: LayoutResult
    routing: RoutingResult
    native: NativeTranslation
    schedule: ScheduleResult
    diagnostics: tuple[Diagnostic, ...]
    provenance: tuple[str, ...]
    selected_alternative: str | None
    cost: dict[str, int] | None = None
    measurement_mapping: tuple[tuple[str, str], ...] = ()
    artifact: None = None
    allocation: None = None
    qasm: None = None
    partial_artifact: None = None
    physical_execution_claimed: bool = False


def run_target_pipeline(
    plan: Mapping[str, Any],
    snapshot: TargetSnapshot | None,
) -> TargetPipelineResult:
    plan_id = str(plan.get("plan_id", "plan.anonymous"))
    pipeline_id = f"target.{plan_id}"
    resources: tuple[LogicalResourceId, ...] = tuple(plan.get("resources", ()))
    operations: tuple[LogicalOperation, ...] = tuple(plan.get("operations", ()))
    preferred: Mapping[str, int] = dict(plan.get("preferred_physical", {}) or {})

    if snapshot is None:
        return _infeasible(
            pipeline_id=pipeline_id,
            code="TARGET_SNAPSHOT_REQUIRED",
            message="versioned TargetSnapshot is required",
        )
    if not _snapshot_is_valid(snapshot):
        return _infeasible(
            pipeline_id=pipeline_id,
            code="TARGET_SNAPSHOT_INVALID",
            message="TargetSnapshot is missing required versioned fields",
            layout=_empty_layout(snapshot.profile_id),
            schedule=_empty_schedule(snapshot.timing_resolution),
        )
    if len(resources) > snapshot.max_logical_qubits:
        return _infeasible(
            pipeline_id=pipeline_id,
            code="TARGET_CAPACITY_EXCEEDED",
            message="logical width exceeds snapshot max_logical_qubits",
            layout=_empty_layout(snapshot.profile_id),
            schedule=_empty_schedule(snapshot.timing_resolution),
        )

    layout = _build_layout(resources, snapshot, preferred)
    routed = _route_operations(
        operations=operations,
        resources=resources,
        layout=layout,
        snapshot=snapshot,
        pipeline_id=pipeline_id,
    )
    if isinstance(routed, TargetPipelineResult):
        if "measurements" in plan:
            return _with_artifact_evidence(
                routed,
                plan,
                provenance_suffix="artifact-none",
            )
        return routed

    native = _translate_native(operations, snapshot)
    if native.reject_reasons:
        result = _infeasible(
            pipeline_id=pipeline_id,
            code="TARGET_NATIVE_UNSUPPORTED",
            message=(
                "unsupported native operations: "
                + ", ".join(native.reject_reasons)
            ),
            layout=layout,
            routing=routed,
            native=native,
            schedule=_empty_schedule(snapshot.timing_resolution),
        )
        if "measurements" in plan:
            return _with_artifact_evidence(
                result,
                plan,
                provenance_suffix="artifact-none",
            )
        return result

    measurement_mapping = _measurement_mapping(plan)
    provenance = STAGE_PROVENANCE
    if "measurements" in plan:
        provenance = (*STAGE_PROVENANCE, "artifact-target-neutral")
    return TargetPipelineResult(
        pipeline_id=pipeline_id,
        status="verified",
        layout=layout,
        routing=routed,
        native=native,
        schedule=_build_schedule(
            snapshot,
            depth=len(operations) + len(routed.insertions),
        ),
        diagnostics=(),
        provenance=provenance,
        selected_alternative=None,
        cost=_cost(operations, routed),
        measurement_mapping=measurement_mapping,
    )


def _verify_stages(result: TargetPipelineResult) -> list[Diagnostic]:
    expected = (
        ("layout", result.layout.stage),
        ("routing", result.routing.stage),
        ("native", result.native.stage),
        ("schedule", result.schedule.stage),
    )
    return [
        _diagnostic(
            "TARGET_STAGE_MISMATCH",
            f"{name}.stage must be '{name}'",
        )
        for name, stage in expected
        if stage != name
    ]


def verify_target_pipeline(result: TargetPipelineResult) -> list[Diagnostic]:
    diagnostics = _verify_stages(result)
    layout_ids = set(result.layout.mapping)
    routing_ids = {item.logical_id for item in result.routing.logical_resources}
    if layout_ids != routing_ids:
        diagnostics.append(
            _diagnostic(
                "TARGET_LOGICAL_IDENTITY_BROKEN",
                "routing logical resources must match layout mapping identities",
            )
        )
    return diagnostics
