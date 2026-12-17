from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal, Union


# Modern visibility (ADR 0058 revised):
#   public  — `pub` (cross-module API; semantic AST spelling)
#   module  — default (same compilation module only)
#   private — leading `_` or legacy `private` keyword (class / same-file)
# Legacy alias: "package" is treated as "module" by access checks.
Visibility = Literal["public", "module", "private", "package"]


@dataclass
class Span:
    line: int
    col: int


# --- Expressions ---


@dataclass
class LitInt:
    value: int
    span: Span


@dataclass
class LitFloat:
    value: float
    span: Span


@dataclass
class LitBool:
    value: bool
    span: Span


@dataclass
class LitString:
    value: str
    span: Span


@dataclass
class Var:
    name: str
    span: Span


@dataclass
class Coin:
    span: Span


@dataclass
class Dirac:
    arg: "Expr"
    span: Span


@dataclass
class KetLit:
    """Dirac ket literal: `|0>`, `|+>`, `|01>`, … (ADR 0038)."""

    label: str
    span: Span


@dataclass
class BraLit:
    """Dirac bra literal: `<0|`, `<+|`, … (ASCII source form)."""

    label: str
    span: Span


@dataclass
class Vacuum:
    span: Span


@dataclass
class KetSumBinder:
    """`Sigma (x In {0,1}^n) { |x> }` (LISS-0420): a State built as an
    equal-weight sum over a literal bit-tuple domain -- structurally
    identical to `prepare_selection(n)` for this case, expressed via
    general Sigma-notation instead of a named primitive. The body is
    always a bare `|<bound-var>>` ket; a per-term coefficient belongs
    OUTSIDE the Sigma (multiplying the whole sum), matching the
    equation's own layout. A per-term coefficient *inside* the body
    (`w[x] * |x>`) is out of scope -- it would need indexing a classical
    array by a tuple-valued variable, a separate future capability."""

    variable: str
    domain: "SetPowerDomain"
    span: Span


@dataclass
class NormExpr:
    """`||state_expr||` (LISS-0426): $\\lVert\\cdot\\rVert$, the norm of a
    State-producing expression -- a Float. Bracket/delimiter syntax
    (matching how `|x><x|` denotes $\\lvert x\\rangle\\langle x\\rvert$
    rather than a function call `norm(...)`), lexed as two `TokenKind.OR`
    tokens and disambiguated from binary `||` purely by grammatical
    position (only recognized where a primary expression is expected)."""

    state: "Expr"
    span: Span


@dataclass
class SetComprehension:
    """`Set F = { x In D : cond1, cond2, ... }` (LISS-0429) -- a domain
    value built by filtering `D` (typically `{0,1}^n`) to the elements
    satisfying every comma-separated condition (implicit conjunction,
    matching the equation's own set-builder notation -- `,` not `&&`,
    the same convention `where` guards adopted in LISS-0428). Conditions
    are parsed via the Operator-DSL expression grammar (`_op_implies`),
    since they need `x[i]`-style indexing (`OpIndexed`), which the
    general expression grammar does not support (confirmed during
    LISS-0424). Consumed by `Sigma (x In F) { ... }` (LISS-0430)."""

    variable: str
    domain: "SetPowerDomain | IndexDomain | RevDomain | TypeRef | OpVar"
    conditions: list["OpExpr"]
    span: Span


@dataclass
class SetPowerDomain:
    """Literal set-power domain: `{0,1}^n` (LISS-0417) -- the Cartesian
    power of a small literal label set, e.g. `{0,1}^n` = all n-tuples over
    {0,1}. `labels` are the literal set members (usually `[0, 1]`, but
    `{0,1,2}^n` for a qudit domain parses the same way); `width` is the
    power exponent expression. Reserved ahead of its consumer (LISS-0420's
    `Sigma`/`Pi` binder domain) -- not evaluated at runtime yet."""

    labels: list[int]
    width: "Expr"
    span: Span
