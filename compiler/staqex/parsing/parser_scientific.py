from __future__ import annotations

from ..ast_nodes import DiscretizationBridgeDecl, DiscretizationDecl, ExperimentDecl, H1BasisDecl, H1CoordinateDecl, H1OperatorDecl, H1ParameterDecl, H1RealizeDecl, ScientificScopeDecl, TheoryDecl
from ..tokens import Token
from .scientific import _at_package_source_version, _discretization_bridge_decl, _discretization_decl, _h1_realize_decl, _legacy_parse_scientific_scope, _looks_like_h1_scope, _package_source_version, _parse_h1_experiment_body, _parse_h1_operator_expression, _parse_h1_theory_members, _parse_system_registers, _scientific_scope_decl, _unsupported_source_version_diag, _use_decl
from .scientific_workflow import _parse_workflow_fields, _parse_scientific_body_declarations, _check_scientific_scope_graph, _register_scientific_state_names, _check_scientific_bind_collisions, _normalize_contract_value

class ParserScientificMethods:
    def _package_source_version(self) -> str | None:
        return _package_source_version(self)
    def _at_package_source_version(self) -> bool:
        return _at_package_source_version(self)
    @staticmethod
    def _unsupported_source_version_diag(line: int, col: int, version: str) -> dict[str, object]:
        return _unsupported_source_version_diag(line, col, version)
    def _looks_like_h1_scope(self) -> bool:
        """Detect reviewed H1 markers without changing legacy scope parsing."""
        return _looks_like_h1_scope(self)
    def _h1_realize_decl(self) -> H1RealizeDecl:
        """Parse the top-level `realize qpu:<target>` H1 target selection."""
        return _h1_realize_decl(self)
    def _legacy_parse_scientific_scope(self) -> TheoryDecl | ExperimentDecl:
        """Parse the source-preserving H1 declaration skeleton."""
        return _legacy_parse_scientific_scope(self)
    def _parse_h1_theory_members(self, body: list[Token]) -> tuple[list[H1ParameterDecl], list[H1OperatorDecl], H1BasisDecl | None, H1CoordinateDecl | None]:
        return _parse_h1_theory_members(self, body)
    def _parse_h1_operator_expression(self, tokens: list[Token]) -> object | None:
        return _parse_h1_operator_expression(self, tokens)
    def _parse_h1_experiment_body(self, body: list[Token]) -> list[object]:
        """Preserve one reviewed H1 operation per source line."""
        return _parse_h1_experiment_body(self, body)
    def _scientific_scope_decl(self) -> ScientificScopeDecl:
        return _scientific_scope_decl(self)
    @staticmethod
    def _parse_system_registers(body: list[Token]) -> list[tuple[str, int]]:
        """Read the small, declarative `system` register-shape surface."""
        return _parse_system_registers(body)
    def _discretization_decl(self) -> DiscretizationDecl:
        return _discretization_decl(self)
    def _use_decl(self) -> Any:
        """`use Enum.*` (ADR 0177) or discretization `use Contract for … as …`."""
        return _use_decl(self)
    def _discretization_bridge_decl(self) -> DiscretizationBridgeDecl:
        """Legacy entry; prefer `_use_decl`."""
        return _discretization_bridge_decl(self)
    @staticmethod
    def _normalize_contract_value(values: list[str]) -> str:
        return _normalize_contract_value(values)
    def _parse_workflow_fields(self, body: list[Token]) -> tuple[list[tuple[str, str]], list[str]]:
        return _parse_workflow_fields(self, body)
    def _parse_scientific_body_declarations(self, body: list[Token]) -> list[Any]:
        """Preserve supported declaration forms inside a scientific scope."""
        return _parse_scientific_body_declarations(self, body)
    def _check_scientific_scope_graph(self, decls: list) -> None:
        return _check_scientific_scope_graph(self, decls)
    def _register_scientific_state_names(self, names: list[str]) -> None:
        """Register aliases without rewriting the source spelling of a bind."""
        return _register_scientific_state_names(self, names)
    def _check_scientific_bind_collisions(self, statements: list[Any]) -> None:
        """Apply canonical-name collision rules at the parsed block scope."""
        return _check_scientific_bind_collisions(self, statements)
