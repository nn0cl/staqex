"""Lexer: dirac."""

from __future__ import annotations
from .tokens import Token, TokenKind
from .kernel_literals import DIRAC_LABEL_EXTRAS as _DIRAC_LABEL_EXTRAS


_KET_CLOSE_CHARS = frozenset({">"})


def _ket_literal(self, line: int, col: int) -> None:
    """Scan `|label>` → TokenKind.KET with literal=label."""
    self._advance()  # consume '|'
    label_start = self.i
    label = self._scan_dirac_label(stop_before=_KET_CLOSE_CHARS)
    if self._at_end() or self._peek() not in _KET_CLOSE_CHARS:
        self._emit_unterminated_dirac(
            line,
            col,
            label_start,
            message_kind="ket literal",
            expected="`>`",
        )
        return
    close = self._peek()
    self._advance()
    lexeme = f"|{label}{close}"
    self.tokens.append(Token(TokenKind.KET, lexeme, line, col, literal=label))


def _bra_literal(self, line: int, col: int) -> None:
    """Scan adjacent ASCII `<label|` → TokenKind.BRA."""
    self._advance()  # consume '<'
    label_start = self.i
    label = self._scan_dirac_label(stop_before=frozenset("|"))
    if not label or self._at_end() or self._peek() != "|":
        self._emit_unterminated_dirac(
            line,
            col,
            label_start,
            message_kind="bra literal",
            expected="`|`",
        )
        return
    self._advance()  # '|'
    lexeme = f"<{label}|"
    self.tokens.append(Token(TokenKind.BRA, lexeme, line, col, literal=label))


def _scan_dirac_label(self, *, stop_before: frozenset[str]) -> str:
    """Consume a ket/bra interior label; stop before a terminator or invalid char."""
    start = self.i
    while not self._at_end() and self._peek() not in stop_before:
        ch = self._peek()
        if not (self._is_ascii_identifier_part(ch) or ch in _DIRAC_LABEL_EXTRAS):
            break
        self._advance()
    return self.source[start : self.i]


def _emit_unterminated_dirac(
    self,
    line: int,
    col: int,
    label_start: int,
    *,
    message_kind: str,
    expected: str,
) -> None:
    lexeme = self.source[label_start - 1 : self.i]
    self.diagnostics.append(
        {
            "code": "LEX_ERROR",
            "line": line,
            "col": col,
            "message": (
                f"unterminated {message_kind} `{lexeme}` (expected {expected})"
            ),
        }
    )
    self.tokens.append(Token(TokenKind.ERROR, lexeme, line, col))
