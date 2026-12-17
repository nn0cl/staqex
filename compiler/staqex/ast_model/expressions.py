from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal, Union


@dataclass
class BinOp:
    op: str  # + - * / == != < <= > >=
    lhs: "Expr"
    rhs: "Expr"
    span: Span


@dataclass
class Call:
    callee: "Expr"
    args: list["Expr"]
    span: Span
    # ADR 0181: named struct fields `Type { a: e, b: f }` (and optional Call kwargs).
    kwargs: list[tuple[str, "Expr"]] | None = None


@dataclass
class WhenArm:
    pat: Any  # literal value or None for else
    body: "Expr"
    is_else: bool = False
    span: Span | None = None


@dataclass
class WhenExpr:
    ctrl: "Expr"
    arms: list[WhenArm]
    span: Span


@dataclass
class SuperposeArm:
    """LISS-0320: coherent-lane arm, structurally parallel to `WhenArm` but
    never unioned with it — `superpose` is not `mix`."""

    pat: Any  # literal value or None for else
    body: "Expr"
    is_else: bool = False


@dataclass
class SuperposeExpr:
    """LISS-0320: `superpose (control) { pat -> expr, … }` ordinary-surface
    grammar. Distinct from `WhenExpr` (mix) and from the shallow
    `H1Superposition` H1-authoring heuristic (PR #344)."""

    ctrl: "Expr"
    arms: list[SuperposeArm]
    span: Span


@dataclass
class Pipe:
    lhs: "Expr"
    rhs: "Expr"
    span: Span


@dataclass
class Lambda:
    """Unary fn sugar: `x -> expr` (map / project)."""

    param: str
    body: "Expr"
    span: Span


@dataclass
class Attr:
    """Attribute / static path segment: `Math.sin` or `x.inspect`."""

    obj: "Expr"
    name: str
    span: Span


@dataclass
class Hole:
    """Partial-application hole `_` in a call argument list (ADR 0123)."""

    span: Span


@dataclass
class UnitConvert:
    """Explicit SI scale conversion `expr to unit` (ADR 0124)."""

    expr: "Expr"
    target_unit: str
    span: Span


@dataclass
class Inspect:
    """Non-destructive debug view (ADR 0030); identity on joint."""

    expr: "Expr"
    label: str | None
    span: Span


@dataclass
class TupleExpr:
    """Product / simultaneous values: (x, p)."""

    items: list["Expr"]
    span: Span


@dataclass
class BlockExpr:
    """Bare `{ let …; result }` expression (ADR 0153 Trace-Out GC)."""

    lets: list["LetBind"]
    result: "Expr"
    span: Span


@dataclass
class ListExpr:
    """Explicit list value used by numeric domain constructors."""

    items: list["Expr"]
    span: Span


@dataclass
class LetBind:
    """`let name = expr` inside evolve body."""

    name: str
    expr: "Expr"
    span: Span


@dataclass
class EvolveBody:
    lets: list[LetBind]
    result: "Expr"
    span: Span


@dataclass
class SuzukiPolicy:
    """Static QASM lowering policy for `using Suzuki(...)`."""

    order: "Expr"
    steps: "Expr | None"
    tolerance: "Expr | None"
    error_mode: str | None
    span: Span


@dataclass
class EvolveExpr:
    """Block evolve or Hamiltonian `evolve psi under H for t` (ADR 0038)."""

    seeds: list["Expr"]
    times: "Expr | int"  # Expr after ADR 0060; int kept for under/for default
    body: EvolveBody | None
    span: Span
    duration: "Expr | None" = None
    hamiltonian: "Expr | None" = None  # set for `under H`
    until_predicate: "Expr | None" = None
    max_steps: "Expr | None" = None
    suzuki: SuzukiPolicy | None = None
    explicit_transform: bool = False


@dataclass
class TensorExpr:
    """State tensor product: `a *|* b` or `tensor(a, b)`."""

    left: "Expr"
    right: "Expr"
    span: Span


@dataclass
class UnaryNot:
    """Open-control polarity: `!c` in `capply(c0, !c1, X, t)` (ADR 0048)."""

    expr: "Expr"
    span: Span


@dataclass
class MeasureExpr:
    """Measurement syntax encountered where an expression is required.

    It is retained only to produce a precise early-collapse diagnostic; it is
    never a valid runtime expression in the Kernel.
    """

    expr: "Expr"
    span: Span
