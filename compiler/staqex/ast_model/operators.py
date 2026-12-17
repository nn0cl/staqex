from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal, Union


@dataclass
class OpPauli:
    """Pauli atom: `X` / `Z(1)` inside Operator expressions."""

    kind: str  # I X Y Z
    site: int | None  # None → single-qubit / global
    span: Span


@dataclass
class OpNumber:
    """Number operator N on Fock levels."""

    span: Span


@dataclass
class OpQuadrature:
    """Position/momentum in truncated Fock: Q, P (ℏ=m=ω=1)."""

    kind: str  # Q | P
    span: Span


@dataclass
class OpGridQuad:
    """Deprecated alias node — grid uses bare X/P via context (ADR 0053)."""

    kind: str  # Xx | Px (legacy parse only)
    span: Span


@dataclass
class OpLit:
    """Scalar coefficient in an operator polynomial (multiplies identity)."""

    value: float
    span: Span


@dataclass
class OpIdentity:
    """Internal identity for an empty sum/product fold."""

    kind: str  # sum = additive zero, product = multiplicative identity
    acting_space: int | None
    span: Span


@dataclass
class OpBin:
    op: str  # + - *
    lhs: "OpExpr"
    rhs: "OpExpr"
    span: Span


@dataclass
class OpPow:
    base: "OpExpr"
    exp: int
    span: Span


@dataclass
class OpHop:
    """Tight-binding matrix unit `|i⟩⟨j|` on a discrete site basis (SSH / TB)."""

    i: int
    j: int
    span: Span


@dataclass
class OpVar:
    """Reference to a bound Operator name or elaboration coefficient."""

    name: str
    span: Span


@dataclass
class OpAttr:
    """Field projection in OpDSL, e.g. ``couplings.h_x * X`` (LISS-0121 / ADR 0114)."""

    obj: "OpExpr"
    name: str
    span: Span


@dataclass
class OpCall:
    """Pure symbolic operator helper call, e.g. `next(i)` or `wrap(i)`."""

    name: str
    args: list["OpExpr"]
    span: Span


@dataclass
class OpIndexed:
    """Indexed symbolic operator access, e.g. `Z[i]`."""

    base: "OpExpr"
    index: "OpExpr"
    span: Span


@dataclass
class BinderOrigin:
    """Source provenance for a binder normalized from a surface head."""

    source_span: Span
    variables: tuple[str, ...]
    desugared: bool


@dataclass
class OpBinder:
    """Finite mathematical binder retained before resolution/lowering."""

    kind: str  # sum | product
    variable: str
    domain: "OpExpr | TypeRef | IndexDomain | RevDomain"
    body: "OpExpr"
    span: Span
    guard: "OpExpr | None" = None
    origin: BinderOrigin | None = None


OpExpr = Union[
    OpPauli,
    OpNumber,
    OpQuadrature,
    OpGridQuad,
    OpHop,
    OpLit,
    OpIdentity,
    OpBin,
    OpPow,
    OpVar,
    OpAttr,
    OpCall,
    OpIndexed,
    OpBinder,
]
