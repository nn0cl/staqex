from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal, Union


# --- Statements / decls ---


@dataclass
class StateBind:
    """`state x = e`, Type-First `Mass m = e` / `Operator H = …`, or `(x, p) = e`.

    ADR 0115: when ``via_state_keyword`` is True and ``ty`` is set, the source
    was ``state name: State<…> = e`` (colon annotation on the ``state`` form).
    """

    names: list[str]
    expr: Any  # Expr | OpExpr
    span: Span
    ty: TypeRef | None = None  # Type-First head or state annotation; None for inferred `state` / bare tuple
    visibility: Visibility = "module"
    via_state_keyword: bool = False

    @property
    def name(self) -> str:
        return self.names[0]


@dataclass
class Measure:
    expr: Expr
    span: Span
    sink: str | None = None
    povm: Expr | None = None
    # ADR 0173: leftover linear carriers discarded via Born partial trace.
    tracing_out: list[str] = field(default_factory=list)


@dataclass
class Snapshot:
    expr: Expr
    sink: str
    span: Span


@dataclass
class ReturnStmt:
    """Terminal explicit result of an ordinary function or method."""

    expr: Expr
    span: Span


@dataclass
class ExprStmt:
    """A side-effect-free Kernel operation statement such as `apply(...)`."""

    expr: Expr
    span: Span


@dataclass
class ForEachStmt:
    """Static circuit elaboration over a finite register/wire collection."""

    element: str
    collection: Expr
    body: "Block"
    span: Span


@dataclass
class DynamicQpuStmt:
    """Explicit future dynamic-QPU lane; currently rejected at the boundary."""

    body: "Block"
    span: Span
    # ADR 0193 / LISS-0381: optional `dynamic qpu within <name>` timing intent.
    timing_intent: str | None = None


@dataclass
class MatchArm:
    """One finite feed-forward arm: `<pattern> => { … }` (ADR 0197)."""

    pattern: str
    body: "Block"
    span: Span


@dataclass
class MatchStmt:
    """Lane-local finite `match` over a Controller token (ADR 0197 / LISS-0382).

    `match` is a contextual soft keyword (not a global hard keyword).
    """

    scrutinee: str
    arms: list[MatchArm]
    span: Span


@dataclass
class ResetStmt:
    """Lane-local `reset wire` (ADR 0199 Amendment, LISS-0390).

    `reset` is a contextual soft keyword (not a global hard keyword),
    mirroring `match`. Re-prepares `target` as |0> after tracing it out --
    a genuinely different operation from the Static Kernel's same-name
    `state x = |0>` idiom, which verifies rather than forces.
    """

    target: str
    span: Span


Stmt = Union[
    StateBind,
    Measure,
    Snapshot,
    ReturnStmt,
    ExprStmt,
    ForEachStmt,
    DynamicQpuStmt,
    MatchStmt,
]


@dataclass
class Block:
    stmts: list[Stmt]
    span: Span
    # Compatibility field for consumers that inspect the terminal result.
    # New source must represent it with a ReturnStmt.
    result: Expr | None = None
