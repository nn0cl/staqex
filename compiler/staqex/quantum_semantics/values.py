"""Quantum semantics values."""

from __future__ import annotations
from dataclasses import dataclass, field
from .evidence import SemanticId, SemanticOrigin, PhysicsEvidenceRef


@dataclass(frozen=True, slots=True)
class FiniteCarrierEvidence:
    """Reviewed finite carrier evidence retained by the lowering boundary."""

    evidence_id: SemanticId
    acting_space: ActingSpace
    source_kind: str = "source_native"
    origin: SemanticOrigin = field(
        default_factory=lambda: SemanticOrigin(source_id="", line=0, col=0)
    )
    physics_refs: tuple[PhysicsEvidenceRef, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, "physics_refs", tuple(self.physics_refs))


@dataclass(frozen=True, slots=True)
class ActingFactor:
    """One ordered tensor factor of a finite acting space."""

    factor_id: SemanticId
    dimension: int
    label: str = ""


@dataclass(frozen=True, slots=True)
class ActingSpace:
    """Ordered finite carrier a Joint state value acts on."""

    space_id: SemanticId
    factors: tuple[ActingFactor, ...]
    total_dimension: int
    origin: SemanticOrigin

    def __post_init__(self) -> None:
        object.__setattr__(self, "factors", tuple(self.factors))


@dataclass(frozen=True, slots=True)
class _JointStateValue:
    """Shared shape of one immutable whole-Joint-store generation.

    Resources name coordinates inside this single value. They never assert
    separability, and no amplitude or density matrix is stored. Purity is
    carried by the concrete subclass, never by a mutable flag.
    """

    value_id: SemanticId
    space_id: SemanticId
    resources: tuple[SemanticId, ...]
    producer_id: SemanticId | None
    origin: SemanticOrigin

    def __post_init__(self) -> None:
        object.__setattr__(self, "resources", tuple(self.resources))


@dataclass(frozen=True, slots=True)
class PureJointStateValue(_JointStateValue):
    """One immutable pure whole-Joint-store generation."""

    @property
    def is_pure(self) -> bool:
        return True


@dataclass(frozen=True, slots=True)
class DensityJointStateValue(_JointStateValue):
    """One immutable mixed whole-Joint-store generation."""

    @property
    def is_pure(self) -> bool:
        return False


JointStateValue = PureJointStateValue | DensityJointStateValue
