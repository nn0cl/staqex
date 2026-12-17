"""Quantum semantics region validation."""

from __future__ import annotations
from typing import Any
from .evidence import Diagnostic, SemanticId
from .values import ActingSpace, PureJointStateValue, DensityJointStateValue, JointStateValue
from .module import QuantumSemanticModule
from .regions import (
    _TransformationRegion,
    UnitaryRegion,
    IsometryRegion,
    ChannelRegion,
    CoherentControlRegion,
    OutcomeIntent,
    TerminalMeasurementRegion,
)
from .validation import _diagnostic


def _region_signature_diagnostic(
    region: _TransformationRegion, message: str, **details: Any
) -> Diagnostic:
    return _diagnostic(
        "QSEM_REGION_SIGNATURE_INVALID",
        message,
        region=region.region_id,
        **details,
    )


def _verify_region_references(
    region: _TransformationRegion,
    values: dict[SemanticId, JointStateValue],
    spaces: dict[SemanticId, ActingSpace],
    diagnostics: list[Diagnostic],
) -> tuple[
    JointStateValue | None,
    JointStateValue | None,
    ActingSpace | None,
    ActingSpace | None,
]:
    input_value = values.get(region.input_value_id)
    output_value = values.get(region.output_value_id)
    input_space = spaces.get(region.input_space_id)
    output_space = spaces.get(region.output_space_id)

    if input_value is None or output_value is None:
        diagnostics.append(
            _region_signature_diagnostic(
                region,
                "transformation region references an unknown Joint value",
                input_value=region.input_value_id,
                output_value=region.output_value_id,
            )
        )
    if input_space is None or output_space is None:
        diagnostics.append(
            _region_signature_diagnostic(
                region,
                "transformation region references an unknown acting space",
                input_space=region.input_space_id,
                output_space=region.output_space_id,
            )
        )

    if input_value is not None and input_value.space_id != region.input_space_id:
        diagnostics.append(
            _region_signature_diagnostic(
                region,
                "input Joint value does not inhabit the declared input space",
                input_value=region.input_value_id,
                input_space=region.input_space_id,
            )
        )
    if output_value is not None and output_value.space_id != region.output_space_id:
        diagnostics.append(
            _region_signature_diagnostic(
                region,
                "output Joint value does not inhabit the declared output space",
                output_value=region.output_value_id,
                output_space=region.output_space_id,
            )
        )

    return input_value, output_value, input_space, output_space


def _verify_unitary(
    region: UnitaryRegion,
    input_value: JointStateValue | None,
    output_value: JointStateValue | None,
    input_space: ActingSpace | None,
    output_space: ActingSpace | None,
    diagnostics: list[Diagnostic],
) -> None:
    valid_signature = (
        input_value is not None
        and output_value is not None
        and isinstance(input_value, PureJointStateValue)
        and isinstance(output_value, PureJointStateValue)
        and input_space is not None
        and output_space is not None
        and region.input_space_id == region.output_space_id
        and input_space.total_dimension == output_space.total_dimension
    )
    if not valid_signature:
        diagnostics.append(
            _region_signature_diagnostic(
                region,
                "UnitaryRegion must preserve a pure carrier and acting space",
            )
        )


def _verify_isometry(
    region: IsometryRegion,
    input_value: JointStateValue | None,
    output_value: JointStateValue | None,
    input_space: ActingSpace | None,
    output_space: ActingSpace | None,
    diagnostics: list[Diagnostic],
) -> None:
    valid_signature = (
        input_value is not None
        and output_value is not None
        and isinstance(input_value, PureJointStateValue)
        and isinstance(output_value, PureJointStateValue)
        and input_space is not None
        and output_space is not None
        and input_space.total_dimension <= output_space.total_dimension
    )
    if not valid_signature:
        diagnostics.append(
            _region_signature_diagnostic(
                region,
                "IsometryRegion requires pure carriers and non-decreasing finite dimension",
            )
        )

    if (
        input_space is not None
        and output_space is not None
        and input_space.total_dimension < output_space.total_dimension
        and region.validity.kind != "Required"
    ):
        diagnostics.append(
            _diagnostic(
                "QSEM_REGION_VALIDITY_INVALID",
                "IsometryRegion dimension increase requires an explicit obligation",
                region=region.region_id,
            )
        )


def _verify_channel(
    region: ChannelRegion,
    input_value: JointStateValue | None,
    output_value: JointStateValue | None,
    diagnostics: list[Diagnostic],
) -> None:
    if input_value is None or output_value is None or not isinstance(
        output_value, DensityJointStateValue
    ):
        diagnostics.append(
            _region_signature_diagnostic(
                region,
                "ChannelRegion must produce a density carrier",
            )
        )


def _verify_coherent_control(
    region: CoherentControlRegion,
    spaces: dict[SemanticId, ActingSpace],
    diagnostics: list[Diagnostic],
) -> None:
    space = spaces.get(region.input_space_id)
    factor_ids = {factor.factor_id for factor in space.factors} if space else set()
    controls = set(region.control_factor_ids)
    targets = set(region.target_factor_ids)
    if (
        space is None
        or not controls
        or not targets
        or not controls.issubset(factor_ids)
        or not targets.issubset(factor_ids)
        or controls & targets
    ):
        diagnostics.append(
            _diagnostic(
                "QSEM_CONTROL_LANE_INVALID",
                "coherent control selectors must be disjoint factors in one acting space",
                region=region.region_id,
            )
        )


def _verify_terminal_measurement(
    module: QuantumSemanticModule,
    region: TerminalMeasurementRegion,
    outcome_intents: dict[SemanticId, OutcomeIntent],
    diagnostics: list[Diagnostic],
) -> None:
    if region.outcome_intent_id not in outcome_intents:
        diagnostics.append(
            _diagnostic(
                "QSEM_MEASUREMENT_BOUNDARY_INVALID",
                "terminal measurement references an unknown outcome intent",
                region=region.region_id,
                outcome_intent=region.outcome_intent_id,
            )
        )

    for successor in module.regions:
        if successor is region or isinstance(successor, TerminalMeasurementRegion):
            continue
        if getattr(successor, "input_value_id", None) == region.input_value_id:
            diagnostics.append(
                _diagnostic(
                    "QSEM_MEASUREMENT_BOUNDARY_INVALID",
                    "terminal measurement input is consumed again",
                    region=region.region_id,
                    successor=successor.region_id,
                )
            )
