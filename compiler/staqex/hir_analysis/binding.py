"""Hir analysis binding."""

from __future__ import annotations
from typing import Mapping
from ..ast_nodes import (
    Call,
    Coin,
    Dirac,
    EvolveExpr,
    KetLit,
    Pipe,
    StateBind,
    TensorExpr,
    TupleExpr,
    Vacuum,
    Var,
    WhenExpr,
)
from ..typecheck import Ty
from .model import _LINEAR_DUPLICATE_USE
from .linear_state import (
    _LinearUseState,
    _linear_diag,
    is_linear_carrier_ty,
    _stmt_binds_state,
    _is_state_var_alias,
    _is_zero_reset,
    _linear_root,
)
from .expression_uses import _expr_children, _mark_all_linear_vars


def _call_result_is_linear_carrier(
    expr: Call,
    state: _LinearUseState,
    *,
    enclosing_bind_ty: str | None,
    is_bind_rhs: bool,
) -> bool:
    typed = state.expr_types.get(id(expr))
    if typed is not None:
        return is_linear_carrier_ty(typed)
    if is_bind_rhs and enclosing_bind_ty in {"State", "DensityState"}:
        return True
    return False


def _call_moves_linear_args(
    expr: Call,
    state: _LinearUseState,
    move_call_names: frozenset[str],
    *,
    enclosing_bind_ty: str | None,
    is_bind_rhs: bool,
) -> bool:
    callee_name = expr.callee.name if isinstance(expr.callee, Var) else None
    if callee_name is not None and callee_name in move_call_names:
        return True
    return _call_result_is_linear_carrier(
        expr,
        state,
        enclosing_bind_ty=enclosing_bind_ty,
        is_bind_rhs=is_bind_rhs,
    )


def _consume_transforming_call_linear_args(
    expr: object,
    state: _LinearUseState,
    move_call_names: frozenset[str],
    *,
    enclosing_bind_ty: str | None = None,
    is_bind_rhs: bool = False,
) -> None:
    """Move linear args of Calls whose result is a linear carrier (ADR 0168)."""
    if isinstance(expr, Call):
        if _call_moves_linear_args(
            expr,
            state,
            move_call_names,
            enclosing_bind_ty=enclosing_bind_ty,
            is_bind_rhs=is_bind_rhs,
        ):
            for arg in expr.args:
                _mark_all_linear_vars(arg, state)
        for child in expr.args:
            _consume_transforming_call_linear_args(
                child,
                state,
                move_call_names,
            )
        return
    for child in _expr_children(expr):
        _consume_transforming_call_linear_args(
            child,
            state,
            move_call_names,
        )


def _tuple_item_introduces_linear(
    item: object,
    module_symbols: Mapping[str, Ty],
    state: _LinearUseState,
) -> bool:
    """True when a multi-bind RHS item creates a new linear State root.

    Classical multi-bind items (literals, pure classical trees) stay non-linear
    (ADR 0184). Ket / coin / when / State-forming Dirac introduce roots
    (LISS-0309).
    """
    if isinstance(item, (KetLit, Coin, WhenExpr, Vacuum)):
        return True
    if isinstance(item, Dirac):
        return True
    if isinstance(item, (Call, EvolveExpr, TensorExpr, Pipe)):
        typed = state.expr_types.get(id(item))
        if typed is not None:
            return is_linear_carrier_ty(typed)
        # evolve / tensor product RHS for multi-name product binds
        return isinstance(item, (EvolveExpr, TensorExpr))
    if isinstance(item, Var):
        return _is_state_var_alias(item, module_symbols, state)
    return False


def _check_multi_state_bind(
    stmt: StateBind,
    module_symbols: Mapping[str, Ty],
    state: _LinearUseState,
) -> dict | None:
    """Introduce linear roots for multi-name **tuple** binds (LISS-0309).

    Covers ``s0, s1 = |+>, |+>``. Product evolve / tensor multi-binds keep
    their pre-existing introduction/consume paths (do not force-introduce
    here — that double-counts or invents roots for classical/tensor mixes).
    """
    expr = stmt.expr
    if not (isinstance(expr, TupleExpr) and len(expr.items) == len(stmt.names)):
        return None
    for name, item in zip(stmt.names, expr.items):
        if isinstance(item, Var) and _is_state_var_alias(
            item, module_symbols, state
        ):
            root = _linear_root(item.name, state.aliases)
            state.aliases[name] = root
            continue
        if _tuple_item_introduces_linear(item, module_symbols, state):
            state.aliases.setdefault(name, name)
            state.introduced.setdefault(name, stmt.span)
    return None


def _check_state_bind(
    stmt: StateBind,
    module_symbols: Mapping[str, Ty],
    state: _LinearUseState,
) -> dict | None:
    if len(stmt.names) != 1:
        return _check_multi_state_bind(stmt, module_symbols, state)

    bound_name = stmt.names[0]
    if not _stmt_binds_state(stmt, module_symbols, state):
        return None

    # Same-name reset to |0>/vacuum: static uncompute witness (Slice C / R9).
    if bound_name in state.introduced and _is_zero_reset(stmt.expr):
        root = _linear_root(bound_name, state.aliases)
        state.consumed.add(root)
        state.uncompute_witnessed = True
        return None

    state.aliases.setdefault(bound_name, bound_name)

    if not _is_state_var_alias(stmt.expr, module_symbols, state):
        state.introduced.setdefault(bound_name, stmt.span)
        return None

    assert isinstance(stmt.expr, Var)
    root = _linear_root(stmt.expr.name, state.aliases)
    state.aliases[bound_name] = root
    if stmt.expr.name == bound_name:
        return None

    return _linear_diag(
        _LINEAR_DUPLICATE_USE,
        stmt.span,
        (
            f"quantum state `{stmt.expr.name}` cannot be rebound as "
            f"`{bound_name}`; root `{root}` is linear"
        ),
    )
