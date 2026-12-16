from __future__ import annotations

from ..ast_nodes import ClassDecl, EnumDecl, FieldDecl, FunDecl, ImportDecl, ImplDecl, InterfaceDecl, ModuleInfoDecl, NamespaceDecl, PackageDecl, Param, StructDecl, TypeRef
from ..tokens import TokenKind
from .top_level import _apply_underscore_privacy, _class_decl, _dotted_path, _dotted_path_import, _effects_clause, _enum_decl, _expect_effect_name, _field_decl, _fun_decl, _impl_decl, _import, _interface_decl, _is_toplevel_executable_start, _is_visibility_start, _namespace_decl, _package, _parse_visibility, _peek_after_visibility, _struct_decl, parse_module_info as _parse_module_info
from .type_references import _generic_bounds, _param, _type_ref

class ParserDeclarationsMethods:
    def _is_toplevel_executable_start(self) -> bool:
        return _is_toplevel_executable_start(self)
    def _package(self) -> PackageDecl:
        return _package(self)
    def _import(self) -> ImportDecl:
        """`import a.b.mod` / selective `{A,B}` (0177) / relative `.path` (0183)."""
        return _import(self)
    def _dotted_path(self) -> list[str]:
        return _dotted_path(self)
    def _dotted_path_import(self) -> list[str]:
        """`staqex.math` or `staqex.math.*` (legacy helper; prefer `_import`)."""
        return _dotted_path_import(self)
    def _is_visibility_start(self) -> bool:
        return _is_visibility_start(self)
    def _peek_after_visibility(self) -> TokenKind | None:
        """Look at token after an optional visibility keyword (`pub`/`private`)."""
        return _peek_after_visibility(self)
    def _parse_visibility(self) -> str:
        """ADR 0058: `pub` | `private` | (default → module-private)."""
        return _parse_visibility(self)
    @staticmethod
    def _apply_underscore_privacy(name: str, vis: str) -> str:
        """Leading `_` ⇒ class/file private (noise-free encapsulation)."""
        return _apply_underscore_privacy(name, vis)
    def parse_module_info(self) -> ModuleInfoDecl:
        """Parse a `module-info.sqx` compilation unit (ADR 0058)."""
        return _parse_module_info(self)
    def _fun_decl(self) -> FunDecl:
        return _fun_decl(self)
    def _expect_effect_name(self) -> str:
        return _expect_effect_name(self)
    def _effects_clause(self) -> list[str]:
        """Parse the optional fixed effect annotation after a return type."""
        return _effects_clause(self)
    def _generic_bounds(self) -> list[tuple[str, str]]:
        """Parse the accepted inline `<T: Interface>` bound form."""
        return _generic_bounds(self)
    def _param(self) -> Param:
        return _param(self)
    def _type_ref(self) -> TypeRef:
        """Type reference with symbolic/numeric args, e.g. `QubitRegister<3>`."""
        return _type_ref(self)
    def _namespace_decl(self) -> NamespaceDecl:
        """`namespace Topology` / `namespace Physics.Parameters { … }` (ADR 0055)."""
        return _namespace_decl(self)
    def _enum_decl(self) -> EnumDecl:
        return _enum_decl(self)
    def _struct_decl(self) -> StructDecl:
        return _struct_decl(self)
    def _field_decl(self, *, default_mutable: bool) -> FieldDecl:
        """`[vis] val|var name: Type [= e]`."""
        return _field_decl(self, default_mutable=default_mutable)
    def _class_decl(self) -> ClassDecl:
        return _class_decl(self)
    def _interface_decl(self) -> InterfaceDecl:
        return _interface_decl(self)
    def _impl_decl(self) -> ImplDecl:
        return _impl_decl(self)
