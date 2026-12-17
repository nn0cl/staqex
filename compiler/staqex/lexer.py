"""Staqex Lexer (ADR 0035 / qpex-token-specification.md)."""

from __future__ import annotations

from .tokens import (
    ACTIVE,
    CONTEXTUAL,
    FORBIDDEN,
    FORBIDDEN_MESSAGES,
    RETIRED,
    Token,
    TokenKind,
)
from .kernel_literals import DIRAC_LABEL_EXTRAS as _DIRAC_LABEL_EXTRAS
from .lexer_symbols import _scan_compound
from . import (
    lexer_dirac as _dirac,
    lexer_identifiers as _identifiers,
    lexer_literals as _literals,
)
from .lexer_dirac import _KET_CLOSE_CHARS
from .lexer_identifiers import _SCIENTIFIC_ALIASES


class Lexer:
    def __init__(self, source: str) -> None:
        self.source = source
        self.i = 0
        self.line = 1
        self.col = 1
        self.tokens: list[Token] = []
        self.diagnostics: list[dict] = []

    def tokenize(self) -> tuple[list[Token], list[dict]]:
        while not self._at_end():
            self._skip_trivia()
            if self._at_end():
                break
            start_line, start_col = self.line, self.col
            c = self._peek()

            if self._is_ascii_identifier_start(c):
                self._ident_or_keyword(start_line, start_col)
                continue
            if c.isdigit():
                self._number(start_line, start_col)
                continue
            if c in "\"'":
                self._string(start_line, start_col)
                continue

            if _scan_compound(self, c, start_line, start_col):
                continue

            single = {
                "+": TokenKind.PLUS,
                "-": TokenKind.MINUS,
                "*": TokenKind.STAR,
                "/": TokenKind.SLASH,
                "=": TokenKind.EQ,
                "<": TokenKind.LT,
                ">": TokenKind.GT,
                "(": TokenKind.LPAREN,
                ")": TokenKind.RPAREN,
                "{": TokenKind.LBRACE,
                "}": TokenKind.RBRACE,
                "[": TokenKind.LBRACKET,
                "]": TokenKind.RBRACKET,
                ",": TokenKind.COMMA,
                ".": TokenKind.DOT,
                ":": TokenKind.COLON,
                ";": TokenKind.SEMI,
            }
            if c in single:
                self._advance()
                self.tokens.append(Token(single[c], c, start_line, start_col))
                continue

            if c in _SCIENTIFIC_ALIASES:
                self._advance()
                self.tokens.append(
                    Token(
                        TokenKind.IDENT,
                        c,
                        start_line,
                        start_col,
                        meta={
                            "canonical_spelling": _SCIENTIFIC_ALIASES[c],
                            "written_spelling": c,
                        },
                    )
                )
                continue

            if c == "Ψ":
                self._advance()
                self.diagnostics.append(
                    {
                        "code": "LEXICON_UNSUPPORTED_SPELLING",
                        "line": start_line,
                        "col": start_col,
                        "written_spelling": c,
                        "suggestion": "psi",
                        "message": "unsupported scientific spelling `Ψ`; use `psi` or `ψ`",
                    }
                )
                self.tokens.append(Token(TokenKind.ERROR, c, start_line, start_col))
                continue

            # unknown char — skip with error
            self._advance()
            self.diagnostics.append(
                {
                    "code": "LEX_ERROR",
                    "line": start_line,
                    "col": start_col,
                    "message": f"unexpected character {c!r}",
                }
            )
            self.tokens.append(Token(TokenKind.ERROR, c, start_line, start_col))

        self.tokens.append(Token(TokenKind.EOF, "", self.line, self.col))
        return self.tokens, self.diagnostics

    _ket_literal = _dirac._ket_literal
    _bra_literal = _dirac._bra_literal
    _scan_dirac_label = _dirac._scan_dirac_label
    _emit_unterminated_dirac = _dirac._emit_unterminated_dirac
    _ident_or_keyword = _identifiers._ident_or_keyword
    _number = _literals._number
    _numeric_separator_error = _literals._numeric_separator_error
    _digit_component = _literals._digit_component
    _string = _literals._string

    def _skip_trivia(self) -> None:
        while not self._at_end():
            c = self._peek()
            if c in " \t\r":
                self._advance()
                continue
            if c == "\n":
                self._advance()
                continue
            if c == "/" and self._peek_at(1) == "/":
                while not self._at_end() and self._peek() != "\n":
                    self._advance()
                continue
            break

    def _at_end(self) -> bool:
        return self.i >= len(self.source)

    def _at_end_at(self, offset: int) -> bool:
        return self.i + offset >= len(self.source)

    def _peek(self) -> str:
        return self.source[self.i]

    def _peek_at(self, offset: int) -> str:
        j = self.i + offset
        if j >= len(self.source):
            return "\0"
        return self.source[j]

    def _can_start_primary(self) -> bool:
        """Return whether the current token position can begin an expression."""
        if not self.tokens:
            return True
        previous = self.tokens[-1].kind
        value_kinds = {
            TokenKind.IDENT,
            TokenKind.INT,
            TokenKind.FLOAT,
            TokenKind.STRING,
            TokenKind.BRA,
            TokenKind.RPAREN,
            TokenKind.RBRACKET,
        }
        # LISS-0430: `TokenKind.KET` deliberately excluded -- `|x><x|`
        # (outer product / matching-label projector, ADR 0169 "Slice D")
        # needs `<` to start a fresh bra literal immediately after a
        # closed ket, with no operator between them. Before this fix
        # `_can_start_primary` always blocked that (treating the `<` as
        # a stray comparison operator), so this syntax could never
        # actually be reached despite `_ket_or_outer` already being
        # written to handle it -- confirmed via a full corpus grep
        # finding zero existing uses of `>` immediately followed by `<`,
        # so this closes a real, previously-dead code path rather than
        # risking any existing `<` comparison.
        return previous not in value_kinds

    @staticmethod
    def _is_ascii_identifier_start(char: str) -> bool:
        return char == "_" or "A" <= char <= "Z" or "a" <= char <= "z"

    @staticmethod
    def _is_ascii_identifier_part(char: str) -> bool:
        return (
            Lexer._is_ascii_identifier_start(char)
            or "0" <= char <= "9"
        )

    def _advance(self) -> str:
        c = self.source[self.i]
        self.i += 1
        if c == "\n":
            self.line += 1
            self.col = 1
        else:
            self.col += 1
        return c
