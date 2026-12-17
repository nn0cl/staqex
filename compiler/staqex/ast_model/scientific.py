from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal, Union


@dataclass(frozen=True)
class ScientificScopeContract:
    """Sealed cross-scope contract produced after scientific resolution."""

    kind: str
    name: str
    references: tuple[str, ...]
    symbols: tuple[str, ...]
    sealed: bool = True


@dataclass
class ScientificScopeDecl:
    """Phase-separated scientific scope declaration (LISS-0034)."""

    kind: str
    name: str
    references: list[str]
    symbols: list[str]
    span: Span
    body_declarations: tuple[Any, ...] = ()
    workflow_fields: tuple[tuple[str, str], ...] = ()
    workflow_parameter_types: tuple[str, ...] = ()
    registers: tuple[tuple[str, int], ...] = ()
    # Simple `lhs = rhs` IDENT bindings (LISS-0076 field RHS visibility).
    field_bindings: tuple[tuple[str, str, Span], ...] = ()


@dataclass
class H1ParameterDecl:
    """Typed theory parameter in the H1 equation-authoring surface."""

    name: str
    ty: TypeRef
    span: Span


@dataclass
class H1OperatorDecl:
    """Structured operator declaration for the H1 surface."""

    name: str
    parameters: list[str]
    source_tokens: tuple[str, ...]
    span: Span
    expression: object | None = None
    type_ref: TypeRef = field(default_factory=lambda: TypeRef(name="Operator", args=[]))
    dimension: str | None = None
    parameter_types: dict[str, str] = field(default_factory=dict)


@dataclass
class H1BasisDecl:
    """Formal `basis <name> = <expr>` domain declaration in a theory body."""

    name: str
    expression: object | None
    source_tokens: tuple[str, ...]
    span: Span


@dataclass
class H1CoordinateDecl:
    """Formal `coordinate <name>: <Kind><Size>` domain declaration in a
    theory body (e.g. `coordinate site: Lattice<128>`)."""

    name: str
    kind: str
    size: int | None
    span: Span


@dataclass
class H1RealizeDecl:
    """Top-level `realize qpu:<target>` H1 target-selection declaration."""

    target: str
    span: Span


@dataclass
class H1Prepare:
    source_tokens: tuple[str, ...]
    span: Span
    state_name: str | None = None
    bound_to: tuple[str, str] | None = None


@dataclass
class H1Evolve:
    source_tokens: tuple[str, ...]
    span: Span
    state_name: str | None = None
    theory_name: str | None = None


@dataclass
class H1Observable:
    source_tokens: tuple[str, ...]
    span: Span


@dataclass
class H1Measure:
    source_tokens: tuple[str, ...]
    span: Span


@dataclass
class H1Mixture:
    """H1 probabilistic/classified state composition via `when`."""

    source_tokens: tuple[str, ...]
    span: Span


@dataclass
class H1Superposition:
    """H1 coherent amplitude composition, distinct from probabilistic `mix`."""

    source_tokens: tuple[str, ...]
    span: Span


@dataclass
class H1CoherentControl:
    """H1 state-valued coherent control, distinct from `when`."""

    source_tokens: tuple[str, ...]
    span: Span


@dataclass
class H1DynamicControl:
    """H1 measurement-dependent control requiring the Dynamic QPU lane."""

    source_tokens: tuple[str, ...]
    span: Span


@dataclass
class H1TraceOut:
    """H1 terminal disposal of a state resource."""

    source_tokens: tuple[str, ...]
    span: Span


@dataclass
class H1Uncompute:
    """H1 reversible disposal backed by an explicit witness."""

    source_tokens: tuple[str, ...]
    span: Span


@dataclass
class TheoryDecl:
    """Formal H1 theory declaration, distinct from legacy phase metadata."""

    name: str
    parameters: list[H1ParameterDecl]
    operators: list[H1OperatorDecl]
    span: Span
    basis: H1BasisDecl | None = None
    coordinate: H1CoordinateDecl | None = None


@dataclass
class ExperimentDecl:
    """Formal H1 experiment declaration with ordered experiment statements."""

    name: str
    parameters: list[Param]
    body: list[object]
    span: Span


@dataclass
class DiscretizationDecl:
    """Top-level explicit continuous-to-finite representation contract."""

    name: str
    fields: tuple[tuple[str, str], ...]
    span: Span


@dataclass
class DiscretizationBridgeDecl:
    """`use Grid for Theory.Operator as finite_operator`."""

    contract: str
    source: str
    alias: str
    span: Span
