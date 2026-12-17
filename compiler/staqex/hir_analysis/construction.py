"""Hir analysis construction."""

from __future__ import annotations
from types import MappingProxyType
from typing import Any, Mapping
from ..ast_nodes import CompilationUnit, ScientificScopeContract
from ..typecheck import TypeChecker
from .model import _KERNEL_PHASE, _KNOWN_PHASES, _KNOWN_EFFECTS, HirSpan, HirDecl, HirModule
from .verification import _scopes_with_uncompute_witness, HirLinearVerifier


def _span_from(ast_node: Any) -> HirSpan | None:
    s = getattr(ast_node, "span", None)
    if s is None:
        return None
    return HirSpan(line=s.line, col=s.col)


def _build_declarations(
    checker: TypeChecker,
    scope_contracts: Mapping[str, ScientificScopeContract] | None,
    unit: CompilationUnit | None,
) -> Mapping[str, HirDecl]:
    decls: dict[str, HirDecl] = {}

    # Build name→span index from AST decls when unit is available.
    span_index: dict[str, HirSpan | None] = {}
    if unit is not None:
        for d in unit.decls:
            name = getattr(d, "name", None)
            if name:
                span_index[name] = _span_from(d)
        if unit.main is not None:
            span_index["main"] = _span_from(unit.main)

    if scope_contracts:
        for name, contract in scope_contracts.items():
            decls[name] = HirDecl(
                name=name,
                phase=contract.kind,
                effects=frozenset(),
                span=span_index.get(name),
            )

    for name in checker.fun_returns:
        if "." in name or name in decls:
            continue
        effects = checker.fun_effects.get(name, frozenset())
        decls[name] = HirDecl(
            name=name,
            phase=_KERNEL_PHASE,
            effects=frozenset(effects),
            span=span_index.get(name),
        )

    if checker.has_entry_main and "main" not in decls:
        decls["main"] = HirDecl(
            name="main",
            phase=_KERNEL_PHASE,
            effects=frozenset(),
            span=span_index.get("main"),
        )

    return MappingProxyType(decls)


def build_hir(
    checker: TypeChecker,
    *,
    scope_contracts: Mapping[str, ScientificScopeContract] | None = None,
    unit: CompilationUnit | None = None,
) -> HirModule:
    """Build an immutable HIR view from a completed TypeChecker.

    Slice A: symbol table + typed expression map.
    Slice B: declaration phases from sealed scientific-scope contracts.
    Slice C: ``effects {…}`` plus static Uncompute witnesses from ``unit``.
    Slice D: decl-level source provenance via optional ``unit``.
    """
    symbols = MappingProxyType(dict(checker.env))
    typed = MappingProxyType(dict(checker.typed))
    decls = dict(_build_declarations(checker, scope_contracts, unit))

    if unit is not None:
        # Provisional Slice C: static |0>/vacuum rebind witnesses (R9).
        for name in _scopes_with_uncompute_witness(unit, symbols, typed):
            if name not in decls:
                continue
            decl = decls[name]
            decls[name] = HirDecl(
                name=decl.name,
                phase=decl.phase,
                effects=frozenset(decl.effects | {"Uncompute"}),
                span=decl.span,
            )

    module = HirModule(
        symbols=symbols,
        typed=typed,
        declarations=MappingProxyType(decls),
    )
    if unit is None:
        return module

    # Slice D: wire HirLinearVerifier into build_hir.
    linear_diags = tuple(HirLinearVerifier().verify(module, unit=unit))
    return HirModule(
        symbols=module.symbols,
        typed=module.typed,
        declarations=module.declarations,
        linear_diagnostics=linear_diags,
    )


_VERIFIER_DIAGNOSTICS_CODE = "HIR_INVARIANT_ERROR"


def verify_hir(module: HirModule) -> list[dict]:
    """Lightweight HIR invariant checker.

    Returns a list of diagnostic dicts (empty means valid).
    Checks that all declaration phases and effects are known values.
    """
    diags: list[dict] = []
    for name, decl in module.declarations.items():
        if decl.phase not in _KNOWN_PHASES:
            diags.append({
                "code": _VERIFIER_DIAGNOSTICS_CODE,
                "message": (
                    f"HIR decl '{name}' has unknown phase '{decl.phase}'; "
                    f"expected one of {sorted(_KNOWN_PHASES)}"
                ),
            })
        unknown_effects = decl.effects - _KNOWN_EFFECTS
        if unknown_effects:
            diags.append({
                "code": _VERIFIER_DIAGNOSTICS_CODE,
                "message": (
                    f"HIR decl '{name}' has unknown effect(s) "
                    f"{sorted(unknown_effects)}; "
                    f"expected subset of {sorted(_KNOWN_EFFECTS)}"
                ),
            })
    return diags
