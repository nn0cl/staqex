"""Quantum semantics module."""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any
from .evidence import (
    Diagnostic,
    ANCILLA_DISCHARGE_KINDS,
    SemanticId,
    SemanticOrigin,
    Exact,
    ApproximationRequired,
)
from .values import FiniteCarrierEvidence, ActingSpace, JointStateValue
from .regions import (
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


@dataclass(frozen=True, slots=True)
class QuantumSemanticInput:
    """Narrow immutable input accepted by Physics-to-Semantic lowering."""

    physics_module: Any
    finite_carrier_evidence: tuple[FiniteCarrierEvidence, ...] = ()
    linear_resource_evidence: tuple[object, ...] = ()
    lane: str | SemanticLane = "StaticKernel"
    exactness: tuple[Exact | ApproximationRequired, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(
            self, "finite_carrier_evidence", tuple(self.finite_carrier_evidence)
        )
        object.__setattr__(
            self, "linear_resource_evidence", tuple(self.linear_resource_evidence)
        )
        object.__setattr__(self, "exactness", tuple(self.exactness))


@dataclass(frozen=True, slots=True)
class QuantumSemanticLoweringResult:
    """Lowering output: immutable module plus named, non-repairing diagnostics."""

    module: QuantumSemanticModule
    diagnostics: tuple[Diagnostic, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, "diagnostics", tuple(self.diagnostics))


@dataclass(frozen=True, slots=True)
class ParameterSymbol:
    """Shape-independent symbolic parameter identity."""

    parameter_id: SemanticId
    scalar_type: str
    unit: str | None
    binding_phase: str
    shape_defining: bool
    origin: SemanticOrigin


@dataclass(frozen=True, slots=True)
class AncillaDischarge:
    """One explicit accepted ancilla discharge variant."""

    kind: str
    reference: str

    def __post_init__(self) -> None:
        if self.kind not in ANCILLA_DISCHARGE_KINDS:
            raise ValueError(f"unsupported ancilla discharge: {self.kind}")
        if not self.reference:
            raise ValueError("ancilla discharge requires evidence")


@dataclass(frozen=True, slots=True)
class AncillaScope:
    """Linear ancilla lifetime with an explicit discharge or a diagnostic."""

    scope_id: SemanticId
    resource_id: SemanticId
    acquire_precondition: str
    discharge: AncillaDischarge | None
    origin: SemanticOrigin


@dataclass(frozen=True, slots=True)
class UncomputeObligation:
    """Evidence obligation; it does not contain inverse synthesis policy."""

    obligation_id: SemanticId
    resource_id: SemanticId
    witness_ref: str
    origin: SemanticOrigin


SemanticRegion = (
    UnitaryRegion
    | IsometryRegion
    | ChannelRegion
    | CoherentControlRegion
    | ProjectorRegion
    | TimingRegion
    | DynamicMeasurementRegion
    | TerminalMeasurementRegion
    | DynamicControlRegion
)


@dataclass(frozen=True, slots=True)
class JointValueUse:
    """One consuming path of a whole-Joint-state generation.

    `factor_id` is populated only by an invalid attempt to consume a factor as
    an independent state value; the verifier reports it.
    """

    value_id: SemanticId
    consumer_id: SemanticId
    factor_id: SemanticId | None = None


@dataclass(frozen=True, slots=True)
class QuantumSemanticModule:
    """Schema-versioned immutable root for later Semantic IR slices."""

    schema_version: int
    roots: tuple[SemanticId, ...] = field(default_factory=tuple)
    region_roots: tuple[SemanticId, ...] = field(default_factory=tuple)
    origins: tuple[SemanticOrigin, ...] = field(default_factory=tuple)
    acting_spaces: tuple[ActingSpace, ...] = field(default_factory=tuple)
    values: tuple[JointStateValue, ...] = field(default_factory=tuple)
    value_uses: tuple[JointValueUse, ...] = field(default_factory=tuple)
    regions: tuple[SemanticRegion, ...] = field(default_factory=tuple)
    lane: SemanticLane = field(
        default_factory=lambda: SemanticLane(kind="StaticKernel")
    )
    outcome_intents: tuple[OutcomeIntent, ...] = field(default_factory=tuple)
    parameters: tuple[ParameterSymbol, ...] = field(default_factory=tuple)
    ancilla_scopes: tuple[AncillaScope, ...] = field(default_factory=tuple)
    uncompute_obligations: tuple[UncomputeObligation, ...] = field(
        default_factory=tuple
    )
    approximation_obligations: tuple[ApproximationRequired, ...] = field(
        default_factory=tuple
    )
    exactness: tuple[Exact | ApproximationRequired, ...] = field(
        default_factory=tuple
    )
    physics_evidence: tuple[FiniteCarrierEvidence, ...] = field(
        default_factory=tuple
    )
    linear_resource_evidence: tuple[object, ...] = field(
        default_factory=tuple
    )

    @property
    def source_node_ids(self) -> tuple[str, ...]:
        """Stable source identities exposed by the canonical projection."""
        values = tuple(str(origin.source_id) for origin in self.origins)
        return values or ("qsem:canonical-source",)

    def __post_init__(self) -> None:
        object.__setattr__(self, "roots", tuple(self.roots))
        object.__setattr__(self, "region_roots", tuple(self.region_roots))
        object.__setattr__(self, "origins", tuple(self.origins))
        object.__setattr__(self, "acting_spaces", tuple(self.acting_spaces))
        object.__setattr__(self, "values", tuple(self.values))
        object.__setattr__(self, "value_uses", tuple(self.value_uses))
        object.__setattr__(self, "regions", tuple(self.regions))
        object.__setattr__(self, "outcome_intents", tuple(self.outcome_intents))
        object.__setattr__(self, "parameters", tuple(self.parameters))
        object.__setattr__(self, "ancilla_scopes", tuple(self.ancilla_scopes))
        object.__setattr__(
            self, "uncompute_obligations", tuple(self.uncompute_obligations)
        )
        object.__setattr__(
            self,
            "approximation_obligations",
            tuple(self.approximation_obligations),
        )
        object.__setattr__(self, "exactness", tuple(self.exactness))
        object.__setattr__(self, "physics_evidence", tuple(self.physics_evidence))
        object.__setattr__(
            self,
            "linear_resource_evidence",
            tuple(self.linear_resource_evidence),
        )
