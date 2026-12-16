from __future__ import annotations

from typing import Any
from ..ast_nodes import AssignStmt, ClassDecl, FunDecl, ImplDecl
from .context import Ty
from .declarations import _check_assign_stmt, _check_duplicate_declarations, _check_external_member_access, _check_impl_contract, _check_method_assigns, _effect_context, _is_duplicate_declaration, _legacy_check_declaration, _member_visibility, check_access_bounds as _check_access_bounds

class TypeCheckerDeclarationsMethods:
    def _check_duplicate_declarations(self, names: list[str], span: Any, scope_declarations: dict[str, Any], expr: Any=None) -> None:
        """Apply the declaration policy for one lexical scope."""
        return _check_duplicate_declarations(self, names, span, scope_declarations, expr)
    @staticmethod
    def _is_duplicate_declaration(name: str, previous_expr: Any, expr: Any) -> bool:
        """Return whether a declaration is an ordinary same-scope duplicate.

            State-transform rebinding and the historical bra/ket parser probes are
            compatibility surfaces, not new declarations in the lexical policy.
            """
        return _is_duplicate_declaration(name, previous_expr, expr)
    def _check_assign_stmt(self, stmt: AssignStmt, class_meta: dict[str, ClassDecl]) -> None:
        return _check_assign_stmt(self, stmt, class_meta)
    def _check_method_assigns(self, method, cls: ClassDecl) -> None:
        return _check_method_assigns(self, method, cls)
    def _legacy_check_declaration(self, fun: FunDecl, base_env: dict[str, Ty], cls: ClassDecl | None=None) -> None:
        """Check explicit function results without changing main's environment."""
        return _legacy_check_declaration(self, fun, base_env, cls)
    def _effect_context(self, fun: FunDecl) -> frozenset[str]:
        """Return the capabilities available while checking one function."""
        return _effect_context(self, fun)
    def _check_impl_contract(self, impl: ImplDecl, impl_pairs: set[tuple[str, str]]) -> None:
        """Check linked-program coherence and impl-local visibility rules."""
        return _check_impl_contract(self, impl, impl_pairs)
    def check_access_bounds(self, *, visibility: str, name: str, decl_package: list[str] | None, use_package: list[str] | None, span_line: int, span_col: int, same_class: bool=False, is_subclass: bool=False, same_module: bool=True, same_file: bool=False) -> None:
        """ADR 0058 — static access control (`pub` / module / `_`)."""
        return _check_access_bounds(self, visibility=visibility, name=name, decl_package=decl_package, use_package=use_package, span_line=span_line, span_col=span_col, same_class=same_class, is_subclass=is_subclass, same_module=same_module, same_file=same_file)
    def _member_visibility(self, cls: ClassDecl | None, member: str) -> str:
        return _member_visibility(self, cls, member)
    def _check_external_member_access(self, recv_ty: Ty, member: str, span_line: int, span_col: int) -> None:
        """Reject `_` / private members unless inside the defining class."""
        return _check_external_member_access(self, recv_ty, member, span_line, span_col)
