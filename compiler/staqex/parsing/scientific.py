"""Scientific grammar entrypoint during incremental extraction."""

from __future__ import annotations

from ..ast_nodes import DiscretizationBridgeDecl, DiscretizationDecl, ExperimentDecl, H1BasisDecl, H1CoherentControl, H1CoordinateDecl, H1DynamicControl, H1Evolve, H1Measure, H1Mixture, H1Observable, H1OperatorDecl, H1ParameterDecl, H1Prepare, H1RealizeDecl, H1Superposition, H1TraceOut, H1Uncompute, Param, ScientificScopeDecl, Span, StateBind, TheoryDecl, TypeRef
from ..scientific_vocabulary import SCIENTIFIC_NAME_ALIASES, normalize_scientific_name
from ..tokens import Token, TokenKind
from .context import ParseError
from .context import create_nested_parser as Parser

from typing import Any

from .context import ParserContext


from .h1_members import (
    _parse_h1_theory_members as _parse_h1_theory_members,
    _parse_h1_experiment_body as _parse_h1_experiment_body,
)


def parse_scientific_scope(
    context: ParserContext, *args: Any, **kwargs: Any
) -> Any:
    """Delegate scientific-scope parsing through shared parser state."""
    return context._legacy_parse_scientific_scope(*args, **kwargs)


def _package_source_version(self) -> str | None:
    tok = self._peek()
    self._expect_ident_like()
    self._expect(TokenKind.EQ)
    value = self._expect(TokenKind.STRING)
    version = str(value.literal)
    if version in _SUPPORTED_SOURCE_VERSIONS:
        return version
    self.diagnostics.append(self._unsupported_source_version_diag(tok.line, tok.col, version))
    return version

def _at_package_source_version(self) -> bool:
    return self._check(TokenKind.IDENT) and self._peek().lexeme == 'staqex_version'

@staticmethod
def _unsupported_source_version_diag(line: int, col: int, version: str) -> dict[str, object]:
    return {'code': 'UNSUPPORTED_QPEX_VERSION', 'line': line, 'col': col, 'message': f'unsupported staqex_version `{version}`'}

def _looks_like_h1_scope(self) -> bool:
    """Detect reviewed H1 markers without changing legacy scope parsing."""
    depth = 0
    for offset in range(self.i, len(self.tokens)):
        token = self.tokens[offset]
        if token.kind == TokenKind.LBRACE:
            depth += 1
        elif token.kind == TokenKind.RBRACE:
            depth -= 1
            if depth == 0:
                break
        elif depth > 0:
            if token.lexeme in {'parameter', 'operator', 'prepare', 'realize', 'State', 'Evolve', 'Measure'}:
                return True
            if token.lexeme == 'observable' and offset + 1 < len(self.tokens) and (self.tokens[offset + 1].lexeme != '='):
                return True
    return False

def _h1_realize_decl(self) -> H1RealizeDecl:
    """Parse the top-level `realize qpu:<target>` H1 target selection."""
    start = self._span()
    self._advance()
    self._expect_ident_like()
    self._expect(TokenKind.COLON)
    target = self._expect_ident_like()
    return H1RealizeDecl(target=target, span=start)

def _legacy_parse_scientific_scope(self) -> TheoryDecl | ExperimentDecl:
    """Parse the source-preserving H1 declaration skeleton."""
    start = self._span()
    kind = self._advance().lexeme
    name = self._expect_ident_like()
    params: list[Param] = []
    if kind == 'experiment' and self._match(TokenKind.LPAREN):
        while not self._check(TokenKind.RPAREN):
            param_name = self._expect_ident_like()
            if self._match(TokenKind.EQ):
                self._advance()
            params.append(Param(name=param_name, ty=None))
            if not self._match(TokenKind.COMMA):
                break
        self._expect(TokenKind.RPAREN)
    self._expect(TokenKind.LBRACE)
    body: list[Token] = []
    depth = 1
    while depth > 0 and (not self._check(TokenKind.EOF)):
        token = self._advance()
        if token.kind == TokenKind.LBRACE:
            depth += 1
        elif token.kind == TokenKind.RBRACE:
            depth -= 1
            if depth == 0:
                break
        body.append(token)
    if kind == 'theory':
        parameters, operators, basis, coordinate = self._parse_h1_theory_members(body)
        return TheoryDecl(name=name, parameters=parameters, operators=operators, span=start, basis=basis, coordinate=coordinate)
    return ExperimentDecl(name=name, parameters=params, body=self._parse_h1_experiment_body(body), span=start)

def _parse_h1_operator_expression(self, tokens: list[Token]) -> object | None:
    if not tokens:
        return None
    last = tokens[-1]
    nested = Parser(tokens + [Token(TokenKind.EOF, '', last.line, last.col)])
    try:
        expression = nested._op_expression()
    except ParseError:
        return None
    self.diagnostics.extend(nested.diagnostics)
    return expression

def _scientific_scope_decl(self) -> ScientificScopeDecl:
    start = self._span()
    kind = self._advance().lexeme
    name = self._expect_ident_like()
    self._expect(TokenKind.LBRACE)
    depth = 1
    body: list[Token] = []
    while depth > 0 and (not self._check(TokenKind.EOF)):
        tok = self._advance()
        if tok.kind == TokenKind.LBRACE:
            depth += 1
        elif tok.kind == TokenKind.RBRACE:
            depth -= 1
            if depth == 0:
                break
        body.append(tok)
    references: list[str] = []
    symbols: list[str] = []
    field_bindings: list[tuple[str, str, Span]] = []
    for index, tok in enumerate(body):
        if tok.kind != TokenKind.IDENT:
            continue
        direct_reference = index and body[index - 1].lexeme in {'theory', 'experiment', 'workflow', 'uses'}
        assigned_reference = index >= 2 and body[index - 1].kind == TokenKind.EQ and (body[index - 2].lexeme in {'theory', 'experiment', 'workflow', 'uses'})
        if direct_reference or assigned_reference:
            references.append(tok.lexeme)
        if index + 1 < len(body) and body[index + 1].kind == TokenKind.EQ:
            symbols.append(tok.lexeme)
            if index + 2 < len(body) and body[index + 2].kind == TokenKind.IDENT:
                rhs = body[index + 2]
                field_bindings.append((tok.lexeme, rhs.lexeme, Span(line=rhs.line, col=rhs.col)))
    if kind == 'theory' and any((tok.lexeme in {'shots', 'backend', 'retry', 'Host'} for tok in body)):
        self.diagnostics.append({'code': 'PHASE_SCOPE_DEPENDENCY_ERROR', 'line': start.line, 'col': start.col, 'message': 'Theory scope cannot reference execution/Host symbols'})
    if kind == 'theory' and any((tok.lexeme == 'continuous_operator' for tok in body)):
        self.diagnostics.append({'code': 'DISCRETIZATION_REQUIRED_ERROR', 'line': start.line, 'col': start.col, 'message': 'continuous operators require an explicit discretization contract'})
    body_declarations = self._parse_scientific_body_declarations(body)
    registers = self._parse_system_registers(body) if kind == 'system' else []
    if kind == 'system':
        seen_registers: set[str] = set()
        for register_name, width in registers:
            if register_name in seen_registers:
                self.diagnostics.append({'code': 'MULTI_REGISTER_SHAPE_ERROR', 'line': start.line, 'col': start.col, 'message': f'duplicate register `{register_name}` in system `{name}`'})
            if width <= 0:
                self.diagnostics.append({'code': 'MULTI_REGISTER_SHAPE_ERROR', 'line': start.line, 'col': start.col, 'message': f'register `{register_name}` requires a positive static width'})
            seen_registers.add(register_name)
    workflow_fields, workflow_parameter_types = self._parse_workflow_fields(body) if kind == 'workflow' else ([], [])
    return ScientificScopeDecl(kind=kind, name=name, references=references, symbols=symbols, span=start, body_declarations=tuple(body_declarations), workflow_fields=tuple(workflow_fields), workflow_parameter_types=tuple(workflow_parameter_types), registers=tuple(registers), field_bindings=tuple(field_bindings))

@staticmethod
def _parse_system_registers(body: list[Token]) -> list[tuple[str, int]]:
    """Read the small, declarative `system` register-shape surface."""
    registers: list[tuple[str, int]] = []
    index = 0
    while index + 6 < len(body):
        if body[index].lexeme == 'register' and body[index + 1].kind == TokenKind.IDENT and (body[index + 2].kind == TokenKind.COLON) and (body[index + 3].lexeme == 'QubitRegister') and (body[index + 4].kind == TokenKind.LT) and (body[index + 5].kind == TokenKind.INT) and (body[index + 6].kind in {TokenKind.GT, TokenKind.GE}):
            width = int(body[index + 5].literal)
            registers.append((body[index + 1].lexeme, width))
            index += 7
            continue
        index += 1
    return registers

def _discretization_decl(self) -> DiscretizationDecl:
    start = self._span()
    self._expect_ident_like()
    name = self._expect_ident_like()
    self._expect(TokenKind.LBRACE)
    body: list[Token] = []
    depth = 1
    while depth > 0 and (not self._check(TokenKind.EOF)):
        token = self._advance()
        if token.kind == TokenKind.LBRACE:
            depth += 1
        elif token.kind == TokenKind.RBRACE:
            depth -= 1
            if depth == 0:
                break
        body.append(token)
    field_heads = {'domain', 'basis', 'resolution', 'boundary', 'approximation', 'error_bound'}
    fields: list[tuple[str, str]] = []
    index = 0
    while index < len(body):
        if body[index].lexeme not in field_heads:
            index += 1
            continue
        key = body[index].lexeme
        index += 1
        if index < len(body) and body[index].kind == TokenKind.EQ:
            index += 1
        values: list[str] = []
        while index < len(body) and body[index].lexeme not in field_heads:
            values.append(body[index].lexeme)
            index += 1
        if values:
            fields.append((key, self._normalize_contract_value(values)))
    return DiscretizationDecl(name=name, fields=tuple(fields), span=start)

def _use_decl(self) -> Any:
    """`use Enum.*` (ADR 0177) or discretization `use Contract for … as …`."""
    start = self._span()
    self._expect_ident_like()
    first = self._expect_ident_like()
    if self._match(TokenKind.DOT) and self._match(TokenKind.STAR):
        from ..ast_nodes import EnumUseDecl
        return EnumUseDecl(enum_name=first, span=start)
    contract = first
    self._expect(TokenKind.FOR)
    source_parts = [self._expect_ident_like()]
    while self._match(TokenKind.DOT):
        source_parts.append(self._expect_ident_like())
    as_name = self._expect_ident_like()
    if as_name != 'as':
        raise ParseError('expected `as` in discretization bridge', start.line, start.col)
    alias = self._expect_ident_like()
    self._match(TokenKind.SEMI)
    return DiscretizationBridgeDecl(contract=contract, source='.'.join(source_parts), alias=alias, span=start)

def _discretization_bridge_decl(self) -> DiscretizationBridgeDecl:
    """Legacy entry; prefer `_use_decl`."""
    return self._use_decl()


_SUPPORTED_SOURCE_VERSIONS = frozenset({'1.0'})
