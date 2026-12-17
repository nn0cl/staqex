"""Recovery-family entrypoint during incremental extraction."""

from __future__ import annotations

from ..tokens import TokenKind
from .context import ParseError

from typing import Any

from .context import ParserContext


def recover_top_level(
    context: ParserContext, *args: Any, **kwargs: Any
) -> Any:
    """Delegate top-level resynchronization through the shared cursor."""
    return context._legacy_recover_top_level(*args, **kwargs)


def _legacy_recover_top_level(self) -> None:
    """Recover after TOPLEVEL_EXECUTION_ERROR: skip one statement-ish chunk."""
    try:
        self._stmt()
        return
    except ParseError:
        pass
    depth = 0
    while not self._check(TokenKind.EOF):
        tok = self._peek()
        if depth == 0 and tok.kind in {TokenKind.PUBLIC, TokenKind.FUN, TokenKind.CLASS, TokenKind.INTERFACE, TokenKind.PACKAGE, TokenKind.IMPORT}:
            return
        if tok.kind == TokenKind.LBRACE:
            depth += 1
        elif tok.kind == TokenKind.RBRACE:
            depth = max(0, depth - 1)
        self._advance()
