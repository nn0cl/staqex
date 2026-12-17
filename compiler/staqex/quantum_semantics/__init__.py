"""Quantum semantics exports."""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any
from .evidence import (
    SCHEMA_VERSION,
    Diagnostic,
    SEMANTIC_LANES,
    ANCILLA_DISCHARGE_KINDS,
    SemanticId,
    SemanticOrigin,
    Exact,
    ApproximationRequired,
    PhysicsEvidenceRef,
    LinearResourceEvidence,
)
from .values import (
    FiniteCarrierEvidence,
    ActingFactor,
    ActingSpace,
    _JointStateValue,
    PureJointStateValue,
    DensityJointStateValue,
    JointStateValue,
)
from .module import (
    QuantumSemanticInput,
    QuantumSemanticLoweringResult,
    ParameterSymbol,
    AncillaDischarge,
    AncillaScope,
    UncomputeObligation,
    SemanticRegion,
    JointValueUse,
    QuantumSemanticModule,
)
from .regions import (
    RegionValidity,
    _TransformationRegion,
    UnitaryRegion,
    IsometryRegion,
    ChannelRegion,
    CoherentControlRegion,
    ProjectorRegion,
    TimingRegion,
    SemanticLane,
    OutcomeIntent,
    TerminalMeasurementRegion,
    DynamicMeasurementRegion,
    DynamicControlRegion,
)
from .lowering import (
    _finite_evidence_diagnostics,
    _physics_node_ids,
    _exactness_diagnostics,
    _linear_resource_diagnostics,
    _semantic_lane,
    _module_from_lowering_input,
    _lowering_diagnostics,
    lower_physics_to_quantum_semantic_ir,
)
from .validation import (
    _diagnostic,
    _defined_identities,
    _origin_is_incomplete,
    _report_incomplete_origin,
    _verify_root,
    _verify_acting_spaces,
    _verify_joint_values,
    _verify_value_uses,
)
from .region_validation import (
    _region_signature_diagnostic,
    _verify_region_references,
    _verify_unitary,
    _verify_isometry,
    _verify_channel,
    _verify_coherent_control,
    _verify_terminal_measurement,
)
from .dynamic_validation import (
    _verify_dynamic_regions,
    _report_dynamic_lane_invalid,
    _verify_slice_d,
)
from .verification import _verify_regions, verify_quantum_semantic_ir


__all__ = [
    "ActingFactor",
    "ActingSpace",
    "ApproximationRequired",
    "AncillaDischarge",
    "AncillaScope",
    "ChannelRegion",
    "CoherentControlRegion",
    "ProjectorRegion",
    "TimingRegion",
    "DensityJointStateValue",
    "DynamicControlRegion",
    "DynamicMeasurementRegion",
    "Exact",
    "FiniteCarrierEvidence",
    "LinearResourceEvidence",
    "IsometryRegion",
    "Diagnostic",
    "JointValueUse",
    "PureJointStateValue",
    "QuantumSemanticInput",
    "QuantumSemanticLoweringResult",
    "QuantumSemanticModule",
    "RegionValidity",
    "SCHEMA_VERSION",
    "SemanticId",
    "SemanticLane",
    "SemanticOrigin",
    "TerminalMeasurementRegion",
    "UnitaryRegion",
    "OutcomeIntent",
    "ParameterSymbol",
    "PhysicsEvidenceRef",
    "UncomputeObligation",
    "verify_quantum_semantic_ir",
    "lower_physics_to_quantum_semantic_ir",
]
