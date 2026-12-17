"""Quantum semantics evidence."""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any


SCHEMA_VERSION = 1


Diagnostic = dict[str, Any]


SEMANTIC_LANES = frozenset({"StaticKernel", "DynamicQpuContract"})


ANCILLA_DISCHARGE_KINDS = frozenset(
    {
        "ReturnedZero",
        "AbsorbedByIsometry",
        "TracedByChannel",
        "TerminalMeasurement",
    }
)


@dataclass(frozen=True, slots=True)
class SemanticId:
    """Stable identity for a semantic object within a named scope."""

    kind: str
    scope: str
    ordinal: int

    def __post_init__(self) -> None:
        if not self.kind:
            raise ValueError("semantic identity kind must not be empty")
        if not self.scope:
            raise ValueError("semantic identity scope must not be empty")
        if self.ordinal < 0:
            raise ValueError("semantic identity ordinal must not be negative")


@dataclass(frozen=True, slots=True)
class SemanticOrigin:
    """Closed source and transformation ancestry for a semantic identity."""

    source_id: str
    line: int
    col: int
    upstream_ids: tuple[str, ...] = field(default_factory=tuple)
    transform_id: str = ""

    def __post_init__(self) -> None:
        object.__setattr__(self, "upstream_ids", tuple(self.upstream_ids))


@dataclass(frozen=True, slots=True)
class Exact:
    """Exactness marker attached to one semantic operation."""

    operation_id: SemanticId | None = None
    origin: SemanticOrigin | None = None


@dataclass(frozen=True, slots=True)
class ApproximationRequired:
    """An explicit semantic obligation without method or tolerance choices."""

    obligation_id: SemanticId
    reason: str
    origin: SemanticOrigin
    operation_id: SemanticId | None = None


@dataclass(frozen=True, slots=True)
class PhysicsEvidenceRef:
    """Reviewed reference from Semantic evidence to one Physics node/golden."""

    physics_node_id: str
    golden_id: str
    source_origin: SemanticOrigin
    review_id: str


@dataclass(frozen=True, slots=True)
class LinearResourceEvidence:
    """Source-backed linear resource evidence retained at the boundary."""

    evidence_id: SemanticId
    resource_ids: tuple[SemanticId, ...]
    origin: SemanticOrigin

    def __post_init__(self) -> None:
        object.__setattr__(self, "resource_ids", tuple(self.resource_ids))
