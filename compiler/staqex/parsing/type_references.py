"""Top-level grammar entrypoint during incremental extraction."""

from __future__ import annotations
from ..ast_nodes import Param, TypeRef
from ..tokens import TokenKind
from .context import ParseError


def _generic_bounds(self) -> list[tuple[str, str]]:
    """Parse the accepted inline `<T: Interface>` bound form."""
    if not self._match(TokenKind.LT):
        return []
    bounds: list[tuple[str, str]] = []
    while True:
        type_param = self._expect_ident_like()
        self._expect(TokenKind.COLON)
        bounds.append((type_param, self._expect_ident_like()))
        if not self._match(TokenKind.COMMA):
            break
    self._expect(TokenKind.GT)
    return bounds

def _param(self) -> Param:
    name = self._expect_ident_like()
    ty = None
    if self._match(TokenKind.COLON):
        ty = self._type_ref()
    return Param(name=name, ty=ty)

def _type_ref(self) -> TypeRef:
    """Type reference with symbolic/numeric args, e.g. `QubitRegister<3>`."""
    if self._match(TokenKind.LPAREN):
        args = [self._type_ref()]
        while self._match(TokenKind.COMMA):
            args.append(self._type_ref())
        self._expect(TokenKind.RPAREN)
        return TypeRef(name='Tuple', args=args)
    tok = self._peek()
    if tok.kind == TokenKind.INT:
        name = str(self._advance().literal)
    elif tok.kind == TokenKind.IDENT:
        name = self._advance().lexeme
        while self._match(TokenKind.DOT):
            name = name + '.' + self._expect_ident_like()
    elif tok.kind == TokenKind.STATE and tok.lexeme == 'State':
        name = self._advance().lexeme
    else:
        raise ParseError(f'expected type name, got `{tok.lexeme}`', tok.line, tok.col)
    args: list[TypeRef] = []
    if name in ('Float', 'Bool') and self._check(TokenKind.LBRACKET):
        dims: list[TypeRef] = []
        while self._match(TokenKind.LBRACKET):
            n_tok = self._peek()
            if n_tok.kind != TokenKind.INT:
                raise ParseError(f'`{name}[N]…` requires positive integer lengths', n_tok.line, n_tok.col)
            self._advance()
            self._expect(TokenKind.RBRACKET)
            dims.append(TypeRef(name=str(n_tok.literal)))
        return TypeRef(name=name, args=dims)
    if self._match(TokenKind.LT):
        args.append(self._type_ref())
        if self._match(TokenKind.RANGE):
            if name != 'Index':
                tok = self._peek()
                raise ParseError('inclusive ranges are only valid for `Index`', tok.line, tok.col)
            args.append(self._type_ref())
        else:
            while self._match(TokenKind.COMMA):
                args.append(self._type_ref())
        if self._check(TokenKind.GT):
            self._advance()
        elif self._check(TokenKind.GE):
            self._advance()
        else:
            t = self._peek()
            raise ParseError('expected `>` to close type arguments', t.line, t.col)
    return TypeRef(name=name, args=args)
