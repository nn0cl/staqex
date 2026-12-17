from __future__ import annotations

from ..ast_nodes import Span
from ..tokens import Token, TokenKind
from .context import ParseError

class ParserCursorMethods:
    def _peek(self) -> Token:
        return self.tokens[self.i]
    def _peek_at(self, offset: int) -> Token | None:
        index = self.i + offset
        if index >= len(self.tokens):
            return None
        return self.tokens[index]
    def _peek_at_kind(self, offset: int) -> TokenKind | None:
        tok = self._peek_at(offset)
        return None if tok is None else tok.kind
    def _dotted_index_lookahead(self) -> bool:
        """LISS-0369: does the current position start `a[...]` or
        `a.b[...]` etc. -- any depth (including zero) of `.<ident>`
        hops before an index bracket, with the current token already
        confirmed IDENT by the caller."""
        offset = 1
        while self._peek_at_kind(offset) == TokenKind.DOT:
            if self._peek_at_kind(offset + 1) != TokenKind.IDENT:
                return False
            offset += 2
        return self._peek_at_kind(offset) == TokenKind.LBRACKET
    def _dotted_call_lookahead(self) -> bool:
        """LISS-0358: does the current position start `a.b(...)` or
        `a.b.c(...)` etc. -- one or more `.<ident>` hops before a call,
        with the current token already confirmed IDENT by the caller."""
        offset = 1
        if self._peek_at_kind(offset) != TokenKind.DOT:
            return False
        while self._peek_at_kind(offset) == TokenKind.DOT:
            if self._peek_at_kind(offset + 1) != TokenKind.IDENT:
                return False
            offset += 2
        return self._peek_at_kind(offset) == TokenKind.LPAREN
    def _check(self, kind: TokenKind) -> bool:
        return self._peek().kind == kind
    def _advance(self) -> Token:
        tok = self._peek()
        if tok.kind != TokenKind.EOF:
            self.i += 1
            self._prev = tok
        return tok
    def _match(self, kind: TokenKind) -> bool:
        if self._check(kind):
            self._advance()
            return True
        return False
    def _expect(self, kind: TokenKind) -> Token:
        if self._check(kind):
            return self._advance()
        tok = self._peek()
        raise ParseError(f"expected {kind.name}, got `{tok.lexeme}`", tok.line, tok.col)
    def _expect_ident_like(self) -> str:
        tok = self._peek()
        if tok.kind == TokenKind.IDENT:
            self._advance()
            return tok.lexeme
        raise ParseError(f"expected identifier, got `{tok.lexeme}`", tok.line, tok.col)
    def _span(self) -> Span:
        tok = self._peek()
        return Span(line=tok.line, col=tok.col)
