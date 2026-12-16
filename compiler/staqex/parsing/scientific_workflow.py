"""Scientific grammar entrypoint during incremental extraction."""

from __future__ import annotations
from ..ast_nodes import ScientificScopeDecl, StateBind
from ..scientific_vocabulary import SCIENTIFIC_NAME_ALIASES, normalize_scientific_name
from ..tokens import Token, TokenKind
from .context import ParseError
from .context import create_nested_parser as Parser
from typing import Any


def _parse_workflow_fields(self, body: list[Token]) -> tuple[list[tuple[str, str]], list[str]]:
    fields: list[tuple[str, str]] = []
    parameter_types: list[str] = []
    field_heads = {'experiment', 'parameter', 'observable', 'until', 'update', 'backend'}
    index = 0
    while index < len(body):
        token = body[index]
        if token.lexeme not in field_heads:
            index += 1
            continue
        key = token.lexeme
        if key == 'backend':
            self.diagnostics.append({'code': 'WORKFLOW_SURFACE_ERROR', 'line': token.line, 'col': token.col, 'message': 'workflow surface cannot contain provider/backend values'})
        index += 1
        if key == 'experiment' and index < len(body) and (body[index].kind == TokenKind.EQ):
            index += 1
        if key == 'update' and index < len(body) and (body[index].kind == TokenKind.EQ):
            index += 1
        if key == 'parameter':
            if index < len(body) and body[index].kind == TokenKind.IDENT:
                fields.append((key, body[index].lexeme))
                index += 1
                if index < len(body) and body[index].kind == TokenKind.COLON:
                    index += 1
                    type_tokens: list[str] = []
                    while index < len(body) and body[index].lexeme not in field_heads:
                        type_tokens.append(body[index].lexeme)
                        index += 1
                    parameter_types.append(''.join(type_tokens))
            continue
        if key == 'observable':
            if index < len(body) and body[index].kind == TokenKind.IDENT:
                value = body[index].lexeme
                if value in {'Job', 'Task', 'ProviderSdk'}:
                    self.diagnostics.append({'code': 'WORKFLOW_SURFACE_ERROR', 'line': body[index].line, 'col': body[index].col, 'message': f'workflow cannot observe Host value `{value}`'})
                fields.append((key, value))
                index += 1
            continue
        if key == 'experiment':
            if index < len(body) and body[index].kind == TokenKind.IDENT:
                fields.append((key, body[index].lexeme))
                index += 1
            continue
        if key == 'update':
            expression: list[Token] = []
            while index < len(body) and body[index].lexeme not in field_heads:
                expression.append(body[index])
                index += 1
            if len(expression) == 1 and expression[0].kind == TokenKind.IDENT:
                fields.append((key, expression[0].lexeme))
            else:
                self.diagnostics.append({'code': 'WORKFLOW_SURFACE_ERROR', 'line': token.line, 'col': token.col, 'message': 'update must name a Host callback'})
            continue
        expression: list[str] = []
        while index < len(body) and body[index].lexeme not in field_heads:
            expression.append(body[index].lexeme)
            index += 1
        if key == 'until' and expression:
            fields.append((key, ' '.join(expression)))
    return (fields, parameter_types)

def _parse_scientific_body_declarations(self, body: list[Token]) -> list[Any]:
    """Preserve supported declaration forms inside a scientific scope."""
    if not body:
        return []
    eof = body[-1]
    nested = Parser(body + [Token(TokenKind.EOF, '', eof.line, eof.col)])
    declarations: list[Any] = []
    while not nested._check(TokenKind.EOF):
        if nested._is_type_first_start():
            saved = nested.i
            try:
                declarations.append(nested._type_first_bind())
                nested._match(TokenKind.SEMI)
                continue
            except ParseError:
                nested.i = saved
        nested._advance()
    self.diagnostics.extend(nested.diagnostics)
    return declarations

def _check_scientific_scope_graph(self, decls: list) -> None:
    scopes = {d.name: d for d in decls if isinstance(d, ScientificScopeDecl)}
    graph = {name: [ref for ref in decl.references if ref in scopes] for name, decl in scopes.items()}
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(name: str) -> None:
        if name in visiting:
            decl = scopes[name]
            self.diagnostics.append({'code': 'PHASE_SCOPE_CYCLE_ERROR', 'line': decl.span.line, 'col': decl.span.col, 'message': f'scientific scope dependency cycle includes `{name}`'})
            return
        if name in visited:
            return
        visiting.add(name)
        for child in graph.get(name, []):
            visit(child)
        visiting.remove(name)
        visited.add(name)
    for name in graph:
        visit(name)

def _register_scientific_state_names(self, names: list[str]) -> None:
    """Register aliases without rewriting the source spelling of a bind."""
    for source_name in names:
        canonical = normalize_scientific_name(source_name)
        if canonical == source_name and source_name not in SCIENTIFIC_NAME_ALIASES.values():
            continue
        self._scientific_bindings[source_name] = source_name
        self._scientific_bindings[canonical] = source_name
        for alias, alias_canonical in SCIENTIFIC_NAME_ALIASES.items():
            if alias_canonical == canonical:
                self._scientific_bindings[alias] = source_name

def _check_scientific_bind_collisions(self, statements: list[Any]) -> None:
    """Apply canonical-name collision rules at the parsed block scope."""
    declared: dict[str, str] = {}
    for statement in statements:
        if not isinstance(statement, StateBind):
            continue
        for source_name in statement.names:
            canonical = normalize_scientific_name(source_name)
            canonical = {'ψ': 'psi', 'phi': 'phi', 'φ': 'phi', 'rho': 'rho', 'ρ': 'rho'}.get(canonical, canonical)
            if canonical not in {'psi', 'phi', 'rho'}:
                continue
            if canonical in declared and declared[canonical] != source_name:
                self.diagnostics.append({'code': 'LEXICON_COLLISION', 'line': statement.span.line, 'col': statement.span.col, 'canonical_spelling': canonical, 'written_spelling': source_name, 'message': f'scientific name `{source_name}` collides with canonical binding `{canonical}` in this scope'})
            declared[canonical] = source_name

@staticmethod
def _normalize_contract_value(values: list[str]) -> str:
    value = ' '.join(values)
    value = value.replace(' (', '(')
    value = value.replace('( ', '(').replace(' )', ')')
    value = value.replace('[ ', '[').replace(' ]', ']')
    return value
