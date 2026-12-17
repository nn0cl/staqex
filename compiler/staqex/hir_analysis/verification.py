"""Hir analysis verification."""

from __future__ import annotations
from typing import Mapping
from ..ast_nodes import Call, CompilationUnit, FunDecl
from ..typecheck import Ty
from .model import LINEAR_CONSUME_KINDS, _UNCOMPUTE_WITNESS_MISSING, HirModule
from .block_analysis import _linear_scopes, _source_declared_uncompute, _analyze_block


def _user_fun_names(unit: CompilationUnit) -> frozenset[str]:
    return frozenset(
        decl.name for decl in unit.decls if isinstance(decl, FunDecl)
    )


def _scopes_with_uncompute_witness(
    unit: CompilationUnit,
    module_symbols: Mapping[str, Ty],
    expr_types: Mapping[int, Ty] | None = None,
) -> set[str]:
    names: set[str] = set()
    move_names = _user_fun_names(unit)
    for scope_name, block, seeds in _linear_scopes(unit):
        _, state = _analyze_block(
            block,
            module_symbols,
            seed_linear=seeds,
            move_call_names=move_names,
            expr_types=expr_types,
        )
        if state.uncompute_witnessed:
            names.add(scope_name)
    return names


class HirLinearVerifier:
    """HIR-level linear-use verifier for quantum state consumption.

    Slice A: reject ``State`` alias rebinding; track duplicate ``measure``.
    Slice B: reject introduced ``State`` roots left unconsumed at block exit.
    Slice C: static ``|0>`` / vacuum rebind as uncompute witness; require a
    witness when source declares ``effects { Uncompute }`` (R9 provisional).

    Consumption (see ``LINEAR_CONSUME_KINDS``): ``measure`` and same-name
    ``|0>`` / vacuum rebind only for bind-level kinds. Slice E additionally
    treats ``when`` scrutinee/arm Vars and ``inspect`` operands as uses.
    LISS-0133: ``return`` and user-``fn`` Call args also consume.
    ADR 0168 / LISS-0221: any Call whose result is a linear carrier moves
    linear argument carriers; Classical-result Calls (``expect``, ``inner``,
    …) do not. Same-name transforming rebinds open a fresh obligation.
    ADR 0173 / LISS-0250: ``measure … tracing_out …`` consumes named leftovers;
    builtin ``trace_out`` always consumes its State argument.
    """

    def verify(
        self,
        module: HirModule,
        *,
        unit: CompilationUnit | None = None,
    ) -> list[dict]:
        if unit is None:
            return []

        declared = _source_declared_uncompute(unit)
        move_names = _user_fun_names(unit)
        diags: list[dict] = []
        for scope_name, block, seeds in _linear_scopes(unit):
            block_diags, state = _analyze_block(
                block,
                module.symbols,
                seed_linear=seeds,
                move_call_names=move_names,
                expr_types=module.typed,
            )
            diags.extend(block_diags)

            if scope_name in declared and not state.uncompute_witnessed:
                decl = module.declarations.get(scope_name)
                line = decl.span.line if decl is not None and decl.span else 1
                col = decl.span.col if decl is not None and decl.span else 1
                diags.append({
                    "code": _UNCOMPUTE_WITNESS_MISSING,
                    "line": line,
                    "col": col,
                    "message": (
                        f"`{scope_name}` declares effect Uncompute but has no "
                        f"static |0>/vacuum uncompute witness"
                    ),
                })

        return diags
