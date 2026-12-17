"""Explicit shared cursor and diagnostic contract for parser families."""

from __future__ import annotations

from typing import Any, Protocol


class ParserContext(Protocol):
    """The sole live token cursor and diagnostic owner during extraction."""

    tokens: list[Any]
    i: int
    diagnostics: list[dict]

    def _peek(self) -> Any: ...

    def _advance(self) -> Any: ...

    def _expect(self, kind: Any) -> Any: ...

    def _emit_diagnostic(self, *args: Any, **kwargs: Any) -> Any: ...

    def _recover_top_level(self) -> Any: ...

    def _legacy_parse_declaration(self, *args: Any, **kwargs: Any) -> Any: ...

    def _legacy_parse_scientific_scope(self, *args: Any, **kwargs: Any) -> Any: ...

    def _legacy_parse_statement(self, *args: Any, **kwargs: Any) -> Any: ...

    def _legacy_parse_expression(self, *args: Any, **kwargs: Any) -> Any: ...

    def _legacy_parse_operator_expression(self, *args: Any, **kwargs: Any) -> Any: ...

    def _legacy_recover_top_level(self, *args: Any, **kwargs: Any) -> Any: ...


class ParseError(Exception):

    def __init__(self, message: str, line: int, col: int, *, code: str='PARSE_ERROR') -> None:
        super().__init__(message)
        self.line = line
        self.col = col
        self.message = message
        self.code = code

    def __reduce__(self):
        """Preserve constructor inputs, independent args and instance state."""
        return (_restore_parse_error, (type(self), self.message, self.line, self.col, self.args), self.__dict__.copy())

def _restore_parse_error(error_type, message, line, col, args):
    """Reconstruct a ParseError without changing its public constructor."""
    error = error_type(message, line, col)
    error.args = args
    return error


_parser_constructor = None

def register_parser_constructor(factory):
    global _parser_constructor
    if _parser_constructor is None:
        _parser_constructor = factory
    elif _parser_constructor is not factory:
        raise RuntimeError("Parser constructor is already registered")

def create_nested_parser(tokens):
    if _parser_constructor is None:
        raise RuntimeError("Parser constructor has not been registered")
    return _parser_constructor(tokens)

setattr(ParseError, "__module__", "compiler.staqex.parser")
