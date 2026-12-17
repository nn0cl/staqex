"""Hir analysis linear state."""

from __future__ import annotations
from dataclasses import dataclass
from types import MappingProxyType
from typing import Mapping
from ..ast_nodes import Dirac, Inspect, KetLit, Span, StateBind, Vacuum, Var
from ..typecheck import Ty, TypeChecker


@dataclass
class _LinearUseState:
    """Per-block alias roots, introduced State roots, and consumed roots."""

    aliases: dict[str, str]
    introduced: dict[str, Span]
    consumed: set[str]
    uncompute_witnessed: bool = False
    # LISS-0202: inferred type per bound expression (``id(expr) → Ty``), so the
    # linear obligation follows the carrier type instead of the binding
    # keyword. Covers ``fn``-local names, which never reach ``TypeChecker.env``.
    expr_types: Mapping[int, Ty] = MappingProxyType({})


def _linear_diag(code: str, span: Span, message: str) -> dict:
    return {
        "code": code,
        "line": span.line,
        "col": span.col,
        "message": message,
    }


def is_linear_carrier_ty(ty: Ty) -> bool:
    """True when ``ty`` is a linear quantum carrier (State or DensityState).

    Classical elaboration coefficients (ADR 0114 Type-First ``Float`` etc.)
    are intentionally excluded.
    """
    if ty.kind == "State":
        return True
    return ty.kind == "Object" and ty.payload == "DensityState"


def _is_state_binding(name: str, module_symbols: Mapping[str, Ty]) -> bool:
    ty = module_symbols.get(name)
    return ty is not None and is_linear_carrier_ty(ty)


def _stmt_binds_state(
    stmt: StateBind,
    module_symbols: Mapping[str, Ty],
    state: _LinearUseState,
) -> bool:
    """True when the bind is a linear State (symbols and/or Type-First head).

    Fun-local names are often absent from TypeChecker.env after check_unit
    (R10); fall back to ``State`` / ``DensityState`` type heads, ``state``
    keyword binds (ADR 0115 / LISS-0133), and in-block introductions.
    """
    if len(stmt.names) != 1:
        return False
    name = stmt.names[0]
    # ``inspect`` yields a non-destructive classical-ish view (LISS-0114 E).
    if isinstance(stmt.expr, Inspect):
        return False
    # LISS-0202: the carrier type decides, not the binding keyword. A `state`
    # bind whose value is a Dirac scalar (`⟨0|1⟩`, `⟨0|X|1⟩` → Classical) or an
    # Operator (`adjoint(X)`) carries no quantum resource: there is nothing to
    # measure and nothing the no-cloning theorem restricts. Bras stay linear —
    # `⟨ψ|` is the adjoint of `|ψ⟩`, the same resource viewed dually, and
    # ADR 0087 types both sides of `inner` as `State<V>`.
    #
    # A declared Type-First head is the most reliable carrier evidence. Raw
    # expression inference is only consulted for inference-only `state x = …`
    # binds: some builtin calls infer coarsely (`qft(reg)` infers `State` while
    # it is declared and used as `Operator`), so it must not override a
    # declaration.
    if stmt.ty is not None and not (stmt.ty.name == "State" and not stmt.ty.args):
        # ADR 0204 / LISS-0399: Continuous roots use the same
        # introduced/consumed LINEAR machinery as State roots -- consumed
        # only by finiteize (LISS-0401); an untouched root discards the
        # same as an unmeasured State.
        return stmt.ty.name in {"State", "DensityState", "Continuous"}
    if stmt.ty is not None:
        # LISS-0418: bare `State x = e` (Type-First, no `<T>`) is not a
        # deliberate "this IS definitely linear" declaration the way
        # `State<Qubit> x = e` is -- it is the canonical replacement for
        # the old, always-inference-driven `state x = e`, so it must fall
        # through to the same precise-inference check `via_state_keyword`
        # already uses below, not the blind "declared State -> always
        # linear" assumption (which mis-flagged e.g. a Partial-application
        # value bound via bare `State` as an undischarged linear root).
        bound_ty = state.expr_types.get(id(stmt.expr))
        if bound_ty is not None:
            return is_linear_carrier_ty(bound_ty)
        return True
    if stmt.via_state_keyword:
        bound_ty = state.expr_types.get(id(stmt.expr))
        if bound_ty is not None:
            return is_linear_carrier_ty(bound_ty)
        return True
    if name in state.introduced or name in state.aliases:
        return True
    return _is_state_binding(name, module_symbols)


def _is_state_var_alias(
    expr: object,
    module_symbols: Mapping[str, Ty],
    state: _LinearUseState,
) -> bool:
    if not isinstance(expr, Var):
        return False
    if expr.name in state.introduced or expr.name in state.aliases:
        return True
    return _is_state_binding(expr.name, module_symbols)


def _is_zero_reset(expr: object) -> bool:
    """Static uncompute witness: Vacuum or ket |0> (R9 provisional)."""
    if isinstance(expr, Vacuum):
        return True
    return isinstance(expr, KetLit) and expr.label == "0"


def _linear_root(name: str, aliases: Mapping[str, str]) -> str:
    root = aliases.get(name, name)
    while root in aliases and aliases[root] != root:
        root = aliases[root]
    return root
