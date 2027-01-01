"""Lexer: identifiers."""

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


_SCIENTIFIC_ALIASES = {
    "psi": "psi",
    "ψ": "psi",
    "phi": "phi",
    "φ": "phi",
    "rho": "rho",
    "ρ": "rho",
}


# ADR 0237: the prefix belongs to names the compiler and the simulator create.
_RESERVED_PREFIX = "__"


def _report_reserved_name(self, lexeme: str, line: int, col: int) -> None:
    self.diagnostics.append(
        {
            "code": "RESERVED_NAME_PREFIX",
            "token": lexeme,
            "line": line,
            "col": col,
            "message": (
                f"`{lexeme}`: names starting with `{_RESERVED_PREFIX}` are reserved"
            ),
        }
    )


def _ident_or_keyword(self, line: int, col: int) -> None:
    start = self.i
    while not self._at_end() and self._is_ascii_identifier_part(self._peek()):
        self._advance()
    lexeme = self.source[start : self.i]

    if lexeme.startswith(_RESERVED_PREFIX):
        _report_reserved_name(self, lexeme, line, col)

    if lexeme in FORBIDDEN:
        self.diagnostics.append(
            {
                "code": "FORBIDDEN_KEYWORD",
                "token": lexeme,
                "line": line,
                "col": col,
                "message": FORBIDDEN_MESSAGES.get(
                    lexeme, f"forbidden keyword `{lexeme}` (ADR 0035)"
                ),
            }
        )
        self.tokens.append(Token(TokenKind.FORBIDDEN, lexeme, line, col))
        return

    if lexeme in RETIRED:
        repl = RETIRED[lexeme]
        self.diagnostics.append(
            {
                "code": "RETIRED_KEYWORD",
                "token": lexeme,
                "replacement": repl,
                "line": line,
                "col": col,
                "message": f"retired `{lexeme}` → use `{repl}`",
            }
        )
        self.tokens.append(
            Token(TokenKind.RETIRED, lexeme, line, col, meta={"replacement": repl})
        )
        return

    if lexeme in ACTIVE:
        self.tokens.append(Token(ACTIVE[lexeme], lexeme, line, col))
        return

    if lexeme in CONTEXTUAL:
        self.tokens.append(Token(CONTEXTUAL[lexeme], lexeme, line, col))
        return

    if lexeme in _SCIENTIFIC_ALIASES:
        self.tokens.append(
            Token(
                TokenKind.IDENT,
                lexeme,
                line,
                col,
                meta={
                    "canonical_spelling": _SCIENTIFIC_ALIASES[lexeme],
                    "written_spelling": lexeme,
                },
            )
        )
        return

    self.tokens.append(Token(TokenKind.IDENT, lexeme, line, col))
