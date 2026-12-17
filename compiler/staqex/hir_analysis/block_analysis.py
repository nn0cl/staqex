"""Hir analysis block analysis."""

from __future__ import annotations
from types import MappingProxyType
from typing import Mapping
from ..ast_nodes import (
    Block,
    Call,
    CompilationUnit,
    DynamicQpuStmt,
    EvolveExpr,
    ForEachStmt,
    FunDecl,
    MatchStmt,
    Measure,
    Pipe,
    ResetStmt,
    ReturnStmt,
    Span,
    StateBind,
    Var,
)
from ..typecheck import Ty
from .linear_state import _LinearUseState, _stmt_binds_state
from .control_flow import (
    _check_finiteize_continuous_reuse,
    _check_reset_stmt,
    _is_controller_measure_stmt,
    _consume_controller_measure_wire,
    _analyze_dynamic_lane_match,
)
from .expression_uses import (
    _mark_all_linear_vars,
    _revive_explicit_evolve_outputs,
    _consume_when_linear_uses,
    _consume_inspect_linear_uses,
    _revive_inplace_linear_rebinds,
)
from .binding import _consume_transforming_call_linear_args, _check_state_bind
from .consumption import _check_measure, _consume_trace_out_call_args, _discard_diags


def _linear_scopes(
    unit: CompilationUnit,
) -> list[tuple[str, Block, Mapping[str, Span]]]:
    scopes: list[tuple[str, Block, Mapping[str, Span]]] = []
    if unit.main is not None:
        scopes.append(("main", unit.main.body, {}))
    for decl in unit.decls:
        if isinstance(decl, FunDecl):
            seeds = {
                param.name: decl.span
                for param in decl.params
                if param.ty is not None
                and param.ty.name in {"State", "DensityState"}
            }
            scopes.append((decl.name, decl.body, seeds))
    return scopes


def _source_declared_uncompute(unit: CompilationUnit) -> set[str]:
    names: set[str] = set()
    for decl in unit.decls:
        if isinstance(decl, FunDecl) and "Uncompute" in decl.effects:
            names.add(decl.name)
    return names


def _analyze_block(
    block: Block,
    module_symbols: Mapping[str, Ty],
    *,
    seed_linear: Mapping[str, Span] | None = None,
    move_call_names: frozenset[str] | None = None,
    expr_types: Mapping[int, Ty] | None = None,
) -> tuple[list[dict], _LinearUseState]:
    state = _LinearUseState(
        aliases={},
        introduced={},
        consumed=set(),
        expr_types=expr_types if expr_types is not None else MappingProxyType({}),
    )
    if seed_linear:
        for name, span in seed_linear.items():
            state.introduced.setdefault(name, span)
            state.aliases.setdefault(name, name)
    move_names = move_call_names or frozenset()
    diags: list[dict] = []

    for stmt in block.stmts:
        if _is_controller_measure_stmt(stmt):
            # LISS-0387 (ADR 0200 Decision 4): `Controller<T> = measure wire`
            # inside a dynamic qpu block consumes `wire` for linear-use
            # purposes, unlike Static `state` bindings which stay
            # unconsumed until an explicit `measure` statement. Unlike
            # Static terminal `measure`, the wire is not physically dead
            # (ADR 0197 Decision 2) — it may still be gated/applied to
            # inside `match` arms, including nested Controller-measures
            # (LISS-0395) — nothing later in this pass re-inspects a
            # consumed root for duplicate use.
            _consume_controller_measure_wire(stmt, state)
            continue
        if isinstance(stmt, ResetStmt):
            diag = _check_reset_stmt(stmt, state)
            if diag is not None:
                diags.append(diag)
            continue
        if isinstance(stmt, MatchStmt):
            # LISS-0394: match arms are mutually-exclusive continuations
            # of this same enclosing scope, not a separate nested scope
            # (unlike ForEachStmt/DynamicQpuStmt below) -- processed
            # against this same `state` object directly, no new
            # _LinearUseState, no seed_linear, no independent discard
            # check. See LISS-0394 Plan "Design verification" for why a
            # seeded-recursion design was traced and rejected (it would
            # false-positive LINEAR_IMPLICIT_DISCARD on every wire
            # already consumed before the match).
            diags.extend(_analyze_dynamic_lane_match(stmt, state))
            continue
        if isinstance(stmt, StateBind):
            diag = _check_state_bind(stmt, module_symbols, state)
            if diag is not None:
                diags.append(diag)
            if isinstance(stmt.expr, EvolveExpr) and stmt.expr.explicit_transform:
                # Explicit Evolve consumes the State operand of its written
                # `Operator * State` transform. Keep this in the existing
                # linear-use pass so the execution boundary does not create
                # an implicit discard or weaken ownership checks.
                _mark_all_linear_vars(stmt.expr, state)
                _revive_explicit_evolve_outputs(stmt, state)
            reuse_diag = _check_finiteize_continuous_reuse(stmt, state)
            if reuse_diag is not None:
                diags.append(reuse_diag)
            # LISS-0114 Slice E: when / inspect uses consume outer roots.
            _consume_when_linear_uses(stmt.expr, state)
            _consume_inspect_linear_uses(stmt.expr, state)
            # LISS-0221 / ADR 0168: Calls whose result is a linear carrier move
            # linear args (plus user-fn move names).
            bind_ty = stmt.ty.name if stmt.ty is not None else None
            _consume_transforming_call_linear_args(
                stmt.expr,
                state,
                move_names,
                enclosing_bind_ty=bind_ty,
                is_bind_rhs=True,
            )
            # ADR 0173: ``trace_out`` consumes its State arg even when the bind
            # head is Classical / placeholder (Companion amendment).
            _consume_trace_out_call_args(stmt.expr, state)
            # LISS-0201 / LISS-0238: `w |> partial` is a Pipe, not a Call.
            # Always move linear carriers on the **lhs** (payload): multi-hole
            # Partial fill yields `State<fn#k>` (non-linear), so bind-ty gates
            # must not skip the payload move (ADR 0149).
            if isinstance(stmt.expr, Pipe):
                _mark_all_linear_vars(stmt.expr.lhs, state)
                if (
                    bind_ty in {"State", "DensityState"}
                    or (
                        stmt.via_state_keyword
                        and _stmt_binds_state(stmt, module_symbols, state)
                    )
                ):
                    _mark_all_linear_vars(stmt.expr.rhs, state)
            # In-place rebinds (`Name = transform(..., Name, …)`) open a fresh
            # obligation after the Call consumes the old root (incl. apply).
            _revive_inplace_linear_rebinds(
                stmt,
                state,
                move_names,
                enclosing_bind_ty=bind_ty,
            )
        elif isinstance(stmt, ReturnStmt):
            # LISS-0133: return moves linear roots out of the callee.
            _mark_all_linear_vars(stmt.expr, state)
        elif isinstance(stmt, Measure) and isinstance(stmt.expr, Var):
            diags.extend(_check_measure(stmt, state))
        elif isinstance(stmt, (ForEachStmt, DynamicQpuStmt)):
            nested_diags, nested = _analyze_block(
                stmt.body,
                module_symbols,
                move_call_names=move_names,
                expr_types=state.expr_types,
            )
            diags.extend(nested_diags)
            state.consumed |= nested.consumed
            if nested.uncompute_witnessed:
                state.uncompute_witnessed = True

    diags.extend(_discard_diags(state))
    return diags, state
