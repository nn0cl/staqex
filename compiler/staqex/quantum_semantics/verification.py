"""Quantum semantics verification."""

from __future__ import annotations
from .evidence import Diagnostic, SemanticId
from .values import JointStateValue
from .module import QuantumSemanticModule
from .regions import (
    UnitaryRegion,
    IsometryRegion,
    ChannelRegion,
    TerminalMeasurementRegion,
    DynamicMeasurementRegion,
    DynamicControlRegion,
)
from .validation import (
    _report_incomplete_origin,
    _verify_root,
    _verify_acting_spaces,
    _verify_joint_values,
    _verify_value_uses,
)
from .region_validation import (
    _verify_region_references,
    _verify_unitary,
    _verify_isometry,
    _verify_channel,
)
from .dynamic_validation import _verify_slice_d


def _verify_regions(
    module: QuantumSemanticModule, diagnostics: list[Diagnostic]
) -> None:
    values: dict[SemanticId, JointStateValue] = {
        value.value_id: value for value in module.values
    }
    spaces = {space.space_id: space for space in module.acting_spaces}
    for region in module.regions:
        _report_incomplete_origin(
            region.origin,
            diagnostics,
            "transformation region origin is missing required ancestry fields",
            region=region.region_id,
        )
        if isinstance(region, (TerminalMeasurementRegion, DynamicMeasurementRegion)):
            continue
        if isinstance(region, DynamicControlRegion):
            continue

        input_value, output_value, input_space, output_space = _verify_region_references(
            region, values, spaces, diagnostics
        )
        if isinstance(region, UnitaryRegion):
            _verify_unitary(
                region, input_value, output_value, input_space, output_space, diagnostics
            )
        elif isinstance(region, IsometryRegion):
            _verify_isometry(
                region, input_value, output_value, input_space, output_space, diagnostics
            )
        elif isinstance(region, ChannelRegion):
            _verify_channel(region, input_value, output_value, diagnostics)


def verify_quantum_semantic_ir(module: QuantumSemanticModule) -> list[Diagnostic]:
    """Return deterministic non-mutating diagnostics for the semantic module.

    Diagnostics are appended in a fixed pass order — root, acting spaces,
    Joint state values, value uses — so the report is reproducible. The module
    is never repaired.
    """

    diagnostics: list[Diagnostic] = []
    _verify_root(module, diagnostics)
    _verify_acting_spaces(module, diagnostics)
    _verify_joint_values(module, diagnostics)
    _verify_value_uses(module, diagnostics)
    _verify_regions(module, diagnostics)
    _verify_slice_d(module, diagnostics)
    return diagnostics
