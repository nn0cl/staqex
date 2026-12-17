"""Lexer: symbols."""

from __future__ import annotations
from .tokens import Token, TokenKind


def _scan_compound(self, c: str, start_line: int, start_col: int) -> bool:
    # multi-char ops / ket literals
    if c == "|":
        if self._peek_at(1) == "|":
            self._advance()
            self._advance()
            self.tokens.append(Token(TokenKind.OR, "||", start_line, start_col))
            return True
        if self._peek_at(1) == ">":
            self._advance()
            self._advance()
            self.tokens.append(
                Token(TokenKind.PIPE_OP, "|>", start_line, start_col)
            )
            return True
        self._ket_literal(start_line, start_col)
        return True
    if c == "-" and self._peek_at(1) == ">":
        self._advance()
        self._advance()
        self.tokens.append(Token(TokenKind.ARROW, "->", start_line, start_col))
        return True
    if c == "=" and self._peek_at(1) == "=":
        self._advance()
        self._advance()
        self.tokens.append(Token(TokenKind.EQEQ, "==", start_line, start_col))
        return True
    if c == "=" and self._peek_at(1) == ">":
        self._advance()
        self._advance()
        self.tokens.append(
            Token(TokenKind.FAT_ARROW, "=>", start_line, start_col)
        )
        return True
    if (
        c == "<"
        and self._can_start_primary()
        and self._peek_at(1) not in {"\0", " ", "\t", "\r", "\n"}
    ):
        self._bra_literal(start_line, start_col)
        return True
    if c == "&" and self._peek_at(1) == "&":
        self._advance()
        self._advance()
        self.tokens.append(Token(TokenKind.AND, "&&", start_line, start_col))
        return True
    if c == "!" and self._peek_at(1) == "=":
        self._advance()
        self._advance()
        self.tokens.append(Token(TokenKind.NEQ, "!=", start_line, start_col))
        return True
    if c == "!":
        self._advance()
        self.tokens.append(Token(TokenKind.BANG, "!", start_line, start_col))
        return True
    if c == "<" and self._peek_at(1) == "=":
        self._advance()
        self._advance()
        self.tokens.append(Token(TokenKind.LE, "<=", start_line, start_col))
        return True
    if c == ">" and self._peek_at(1) == "=":
        self._advance()
        self._advance()
        self.tokens.append(Token(TokenKind.GE, ">=", start_line, start_col))
        return True

    if c == "*" and self._peek_at(1) == "|" and self._peek_at(2) == "*":
        self._advance()
        self._advance()
        self._advance()
        self.tokens.append(
            Token(TokenKind.TENSOR_OP, "*|*", start_line, start_col)
        )
        return True
    if c == "^":
        self._advance()
        self.tokens.append(Token(TokenKind.CARET, "^", start_line, start_col))
        return True
    if c == "." and self._peek_at(1) == ".":
        self._advance()
        self._advance()
        self.tokens.append(Token(TokenKind.RANGE, "..", start_line, start_col))
        return True
    return False
