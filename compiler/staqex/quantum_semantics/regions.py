"""Quantum semantics regions."""

from __future__ import annotations
from dataclasses import dataclass
from .evidence import SEMANTIC_LANES, SemanticId, SemanticOrigin


@dataclass(frozen=True, slots=True)
class RegionValidity:
    """One declared, evidenced, or deferred region validity claim."""

    kind: str
    reference: str | None = None

    def __post_init__(self) -> None:
        if self.kind not in {"Declared", "Verified", "Required"}:
            raise ValueError(f"unsupported region validity kind: {self.kind}")
        if self.kind == "Declared" and self.reference is not None:
            raise ValueError("Declared validity must not carry a reference")
        if self.kind != "Declared" and not self.reference:
            raise ValueError(f"{self.kind} validity requires a reference")


@dataclass(frozen=True, slots=True)
class _TransformationRegion:
    """Shared provider-neutral signature of one transformation region."""

    region_id: SemanticId
    input_value_id: SemanticId
    output_value_id: SemanticId
    input_space_id: SemanticId
    output_space_id: SemanticId
    validity: RegionValidity
    origin: SemanticOrigin


@dataclass(frozen=True, slots=True)
class UnitaryRegion(_TransformationRegion):
    """Pure, reversible transformation over one unchanged acting space."""


@dataclass(frozen=True, slots=True)
class IsometryRegion(_TransformationRegion):
    """Pure transformation whose finite output space may be larger."""


@dataclass(frozen=True, slots=True)
class ChannelRegion(_TransformationRegion):
    """Physicality-obligation boundary producing a density carrier."""


@dataclass(frozen=True, slots=True)
class CoherentControlRegion(_TransformationRegion):
    """State-valued control over factor selectors in one Joint state."""

    control_factor_ids: tuple[SemanticId, ...]
    target_factor_ids: tuple[SemanticId, ...]

    def __post_init__(self) -> None:
        object.__setattr__(self, "control_factor_ids", tuple(self.control_factor_ids))
        object.__setattr__(self, "target_factor_ids", tuple(self.target_factor_ids))


@dataclass(frozen=True, slots=True)
class ProjectorRegion(_TransformationRegion):
    """Explicit feasible-subspace restriction without terminal sampling."""

    constraint_ref: str


@dataclass(frozen=True, slots=True)
class TimingRegion(_TransformationRegion):
    """Dynamic-lane timing intent as inspectable Region provenance (ADR 0193).

    `timing_intent` is a source-derived free-form name. Staqex core does not
    interpret backend durations; a future target adapter may.
    """

    timing_intent: str

    def __post_init__(self) -> None:
        if not self.timing_intent:
            raise ValueError("TimingRegion requires a non-empty timing_intent")


@dataclass(frozen=True, slots=True)
class SemanticLane:
    """Closed execution-lane marker carried by Semantic IR."""

    kind: str

    def __post_init__(self) -> None:
        if self.kind not in SEMANTIC_LANES:
            raise ValueError(f"unsupported semantic lane: {self.kind}")


@dataclass(frozen=True, slots=True)
class OutcomeIntent:
    """Terminal outcome description with no reusable classical value."""

    intent_id: SemanticId
    measured_factor_ids: tuple[SemanticId, ...]
    outcome_domain: tuple[str, ...]
    origin: SemanticOrigin

    def __post_init__(self) -> None:
        object.__setattr__(self, "measured_factor_ids", tuple(self.measured_factor_ids))
        object.__setattr__(self, "outcome_domain", tuple(self.outcome_domain))


@dataclass(frozen=True, slots=True)
class TerminalMeasurementRegion:
    """Irreversible Static Kernel boundary with no reusable state output."""

    region_id: SemanticId
    input_value_id: SemanticId
    input_space_id: SemanticId
    outcome_intent_id: SemanticId
    origin: SemanticOrigin


@dataclass(frozen=True, slots=True)
class DynamicMeasurementRegion:
    """Dynamic-lane marker pairing post-measurement state with a token."""

    region_id: SemanticId
    input_value_id: SemanticId
    post_measure_value_id: SemanticId
    input_space_id: SemanticId
    output_space_id: SemanticId
    token_id: SemanticId
    outcome_domain: tuple[str, ...]
    branch_region_ids: tuple[SemanticId, ...]
    required_capability: str
    origin: SemanticOrigin

    def __post_init__(self) -> None:
        object.__setattr__(self, "outcome_domain", tuple(self.outcome_domain))
        object.__setattr__(self, "branch_region_ids", tuple(self.branch_region_ids))


@dataclass(frozen=True, slots=True)
class DynamicControlRegion:
    """Dynamic branch marker; controller execution belongs to LISS-0077."""

    region_id: SemanticId
    measurement_region_id: SemanticId
    post_measure_value_id: SemanticId
    token_id: SemanticId
    branch_region_ids: tuple[SemanticId, ...]
    merge_region_id: SemanticId | None
    output_value_id: SemanticId
    origin: SemanticOrigin

    def __post_init__(self) -> None:
        object.__setattr__(self, "branch_region_ids", tuple(self.branch_region_ids))
