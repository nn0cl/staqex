from __future__ import annotations
from ..ast_nodes import ImportDecl, ModuleInfoDecl, PackageDecl
from ..tokens import TokenKind
from .context import ParseError


def _package(self) -> PackageDecl:
    sp = self._span()
    self._expect(TokenKind.PACKAGE)
    path = self._dotted_path()
    return PackageDecl(path=path, span=sp)


def _import(self) -> ImportDecl:
    """`import a.b.mod` / selective `{A,B}` (0177) / relative `.path` (0183)."""
    sp = self._span()
    self._expect(TokenKind.IMPORT)
    path: list[str] = []
    while True:
        if self._match(TokenKind.DOT):
            path.append('.')
            continue
        if self._match(TokenKind.RANGE):
            path.append('.')
            path.append('.')
            continue
        break
    if not path:
        path.append(self._expect_ident_like())
    elif self._check(TokenKind.IDENT) or self._check(TokenKind.LBRACE):
        if self._check(TokenKind.IDENT):
            path.append(self._expect_ident_like())
    else:
        raise ParseError('relative import expects a path after `.`', sp.line, sp.col)
    selected: list[str] | None = None
    while self._match(TokenKind.DOT):
        if self._check(TokenKind.LBRACE):
            self._expect(TokenKind.LBRACE)
            selected = [self._expect_ident_like()]
            while self._match(TokenKind.COMMA):
                selected.append(self._expect_ident_like())
            self._expect(TokenKind.RBRACE)
            break
        if self._match(TokenKind.STAR):
            path.append('*')
            break
        path.append(self._expect_ident_like())
    if selected is None and self._match(TokenKind.LBRACE):
        selected = [self._expect_ident_like()]
        while self._match(TokenKind.COMMA):
            selected.append(self._expect_ident_like())
        self._expect(TokenKind.RBRACE)
    name = path[-1] if path else ''
    return ImportDecl(path=path, name=name, span=sp, selected=selected)


def _dotted_path(self) -> list[str]:
    parts = [self._expect_ident_like()]
    while self._match(TokenKind.DOT):
        parts.append(self._expect_ident_like())
    return parts


def _dotted_path_import(self) -> list[str]:
    """`staqex.math` or `staqex.math.*` (legacy helper; prefer `_import`)."""
    parts = [self._expect_ident_like()]
    while self._match(TokenKind.DOT):
        if self._match(TokenKind.STAR):
            parts.append('*')
            break
        parts.append(self._expect_ident_like())
    return parts


def parse_module_info(self) -> ModuleInfoDecl:
    """Parse a `module-info.sqx` compilation unit (ADR 0058)."""
    sp = self._span()
    self._expect(TokenKind.MODULE)
    name = self._dotted_path()
    exports: list[list[str]] = []
    requires: list[list[str]] = []
    self._expect(TokenKind.LBRACE)
    while not self._check(TokenKind.RBRACE) and (not self._check(TokenKind.EOF)):
        if self._match(TokenKind.EXPORTS):
            exports.append(self._dotted_path())
            self._match(TokenKind.SEMI)
        elif self._match(TokenKind.REQUIRES):
            requires.append(self._dotted_path())
            self._match(TokenKind.SEMI)
        elif self._check(TokenKind.FORBIDDEN) or self._check(TokenKind.RETIRED):
            self._advance()
        else:
            tok = self._peek()
            self.diagnostics.append({'code': 'PARSE_ERROR', 'line': tok.line, 'col': tok.col, 'message': f'expected `exports` or `requires` in module, got `{tok.lexeme}`'})
            self._advance()
    self._expect(TokenKind.RBRACE)
    return ModuleInfoDecl(name=name, exports=exports, requires=requires, span=sp)
