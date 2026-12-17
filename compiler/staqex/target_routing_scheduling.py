"""Target routing: scheduling."""

from __future__ import annotations
from typing import Any, Mapping
from .target_routing_routing import _native_supported, _native_target


def _translate_native(
    operations: tuple[LogicalOperation, ...],
    snapshot: TargetSnapshot,
) -> NativeTranslation:
    from .target_routing import NativeTranslation

    translations: list[tuple[str, str]] = []
    rejects: list[str] = []
    for operation in operations:
        if _native_supported(operation.kind, snapshot.native_operations):
            translations.append(
                (
                    operation.kind,
                    _native_target(operation.kind, snapshot.native_operations),
                )
            )
        else:
            rejects.append(operation.kind)
    return NativeTranslation(
        stage="native",
        translations=tuple(translations),
        reject_reasons=tuple(rejects),
        provenance=("native",),
    )


def _build_schedule(snapshot: TargetSnapshot, *, depth: int = 0) -> ScheduleResult:
    from .target_routing import ScheduleResult

    return ScheduleResult(
        stage="schedule",
        timing_resolution=snapshot.timing_resolution,
        barriers=("barrier.end",),
        concurrency_assumptions=(
            f"max_concurrent_measurements={snapshot.max_concurrent_measurements}",
        ),
        provenance=("schedule",),
        depth=depth,
        duration="finite",
    )


def _cost(
    operations: tuple[LogicalOperation, ...], routing: RoutingResult
) -> dict[str, int]:
    return {
        "swap_count": len(routing.insertions),
        "total_operations": len(operations) + len(routing.insertions),
    }


def _measurement_mapping(plan: Mapping[str, Any]) -> tuple[tuple[str, str], ...]:
    return tuple(
        (str(logical), str(classical))
        for logical, classical in tuple(plan.get("measurements", ()))
    )


def _with_artifact_evidence(
    result: TargetPipelineResult,
    plan: Mapping[str, Any],
    *,
    provenance_suffix: str,
) -> TargetPipelineResult:
    """Attach target-neutral artifact evidence to measurement-aware results."""
    from .target_routing import TargetPipelineResult

    return TargetPipelineResult(
        pipeline_id=result.pipeline_id,
        status=result.status,
        layout=result.layout,
        routing=result.routing,
        native=result.native,
        schedule=result.schedule,
        diagnostics=result.diagnostics,
        provenance=(*result.provenance, provenance_suffix),
        selected_alternative=result.selected_alternative,
        cost=result.cost,
        measurement_mapping=_measurement_mapping(plan),
        physical_execution_claimed=False,
    )
