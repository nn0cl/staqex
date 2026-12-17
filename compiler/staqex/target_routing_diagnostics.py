"""Target routing: diagnostics."""

from __future__ import annotations


def _diagnostic(code: str, message: str) -> Diagnostic:
    return {"code": code, "message": message}


def _empty_layout(profile_id: str = "") -> LayoutResult:
    from .target_routing import LayoutResult

    return LayoutResult(
        stage="layout",
        mapping={},
        profile_id=profile_id,
        provenance=("layout",),
    )


def _empty_routing(
    *, logical_resources: tuple[LogicalResourceId, ...] = ()
) -> RoutingResult:
    from .target_routing import RoutingResult

    return RoutingResult(
        stage="routing",
        insertions=(),
        logical_resources=logical_resources,
        provenance=("routing",),
    )


def _empty_native(*, reject_reasons: tuple[str, ...] = ()) -> NativeTranslation:
    from .target_routing import NativeTranslation

    return NativeTranslation(
        stage="native",
        translations=(),
        reject_reasons=reject_reasons,
        provenance=("native",),
    )


def _empty_schedule(timing_resolution: str = "") -> ScheduleResult:
    from .target_routing import ScheduleResult

    return ScheduleResult(
        stage="schedule",
        timing_resolution=timing_resolution,
        barriers=(),
        concurrency_assumptions=(),
        provenance=("schedule",),
    )


def _infeasible(
    *,
    pipeline_id: str,
    code: str,
    message: str,
    layout: LayoutResult | None = None,
    routing: RoutingResult | None = None,
    native: NativeTranslation | None = None,
    schedule: ScheduleResult | None = None,
) -> TargetPipelineResult:
    from .target_routing import STAGE_PROVENANCE, TargetPipelineResult

    return TargetPipelineResult(
        pipeline_id=pipeline_id,
        status="infeasible",
        layout=layout or _empty_layout(),
        routing=routing or _empty_routing(),
        native=native or _empty_native(),
        schedule=schedule or _empty_schedule(),
        diagnostics=(_diagnostic(code, message),),
        provenance=STAGE_PROVENANCE,
        selected_alternative=None,
    )
