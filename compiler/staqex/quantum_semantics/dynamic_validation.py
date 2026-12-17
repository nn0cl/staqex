"""Quantum semantics dynamic validation."""

from __future__ import annotations
from .evidence import Diagnostic
from .module import QuantumSemanticModule
from .regions import (
    CoherentControlRegion,
    TerminalMeasurementRegion,
    DynamicMeasurementRegion,
    DynamicControlRegion,
)
from .validation import _diagnostic, _report_incomplete_origin
from .region_validation import _verify_coherent_control, _verify_terminal_measurement


def _verify_dynamic_regions(
    module: QuantumSemanticModule,
    region: DynamicMeasurementRegion | DynamicControlRegion,
    diagnostics: list[Diagnostic],
) -> None:
    if module.lane.kind != "DynamicQpuContract":
        _report_dynamic_lane_invalid(region, diagnostics)

    if isinstance(region, DynamicMeasurementRegion):
        if (
            not region.outcome_domain
            or not region.branch_region_ids
            or region.required_capability != "DynamicMeasurementFeedback"
        ):
            diagnostics.append(
                _diagnostic(
                    "QSEM_DYNAMIC_CORRELATION_INVALID",
                    "dynamic measurement marker lacks finite correlation metadata",
                    region=region.region_id,
                )
            )
        return

    measurements = {
        candidate.region_id: candidate
        for candidate in module.regions
        if isinstance(candidate, DynamicMeasurementRegion)
    }
    measurement = measurements.get(region.measurement_region_id)
    if (
        measurement is None
        or region.post_measure_value_id != measurement.post_measure_value_id
        or region.token_id != measurement.token_id
        or region.branch_region_ids != measurement.branch_region_ids
        or region.merge_region_id is None
    ):
        diagnostics.append(
            _diagnostic(
                "QSEM_DYNAMIC_CORRELATION_INVALID",
                "dynamic token, post-measurement value, and branch merge must remain paired",
                region=region.region_id,
            )
        )


def _report_dynamic_lane_invalid(
    region: DynamicMeasurementRegion | DynamicControlRegion,
    diagnostics: list[Diagnostic],
) -> None:
    diagnostics.append(
        _diagnostic(
            "QSEM_CONTROL_LANE_INVALID",
            "dynamic feedback is invalid in Static Kernel",
            region=region.region_id,
        )
    )


def _verify_slice_d(
    module: QuantumSemanticModule, diagnostics: list[Diagnostic]
) -> None:
    outcome_intents = {
        intent.intent_id: intent for intent in module.outcome_intents
    }
    spaces = {space.space_id: space for space in module.acting_spaces}

    for intent in module.outcome_intents:
        _report_incomplete_origin(
            intent.origin,
            diagnostics,
            "outcome intent origin is missing required ancestry fields",
            outcome_intent=intent.intent_id,
        )

    for parameter in module.parameters:
        _report_incomplete_origin(
            parameter.origin,
            diagnostics,
            "parameter origin is missing required ancestry fields",
            parameter=parameter.parameter_id,
        )
        if parameter.binding_phase == "Runtime" and parameter.shape_defining:
            diagnostics.append(
                _diagnostic(
                    "QSEM_PARAMETER_SHAPE_DEPENDENCE",
                    "runtime parameter must not define acting-space shape",
                    parameter=parameter.parameter_id,
                )
            )

    for scope in module.ancilla_scopes:
        _report_incomplete_origin(
            scope.origin,
            diagnostics,
            "ancilla scope origin is missing required ancestry fields",
            ancilla_scope=scope.scope_id,
        )
        if scope.discharge is None:
            diagnostics.append(
                _diagnostic(
                    "QSEM_RESOURCE_DISCHARGE_MISSING",
                    "ancilla scope leaves scope without an accepted discharge",
                    ancilla_scope=scope.scope_id,
                    resource=scope.resource_id,
                )
            )

    for obligation in module.uncompute_obligations:
        _report_incomplete_origin(
            obligation.origin,
            diagnostics,
            "uncompute obligation origin is missing required ancestry fields",
            obligation=obligation.obligation_id,
        )

    for region in module.regions:
        if isinstance(region, CoherentControlRegion):
            _verify_coherent_control(region, spaces, diagnostics)
        elif isinstance(region, TerminalMeasurementRegion):
            _verify_terminal_measurement(module, region, outcome_intents, diagnostics)
        elif isinstance(region, (DynamicMeasurementRegion, DynamicControlRegion)):
            _verify_dynamic_regions(module, region, diagnostics)
