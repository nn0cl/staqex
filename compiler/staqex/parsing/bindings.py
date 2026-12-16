from __future__ import annotations
from ..ast_nodes import StateBind
from ..tokens import TokenKind


def _is_type_first_start(self) -> bool:
    """Type-First: physical quantity / State / Delta heads the declaration."""
    from ..dimensions import TYPE_HEADS
    tok = self._peek()
    if tok.kind != TokenKind.IDENT:
        return False
    name = tok.lexeme
    if self._peek_at_kind(1) == TokenKind.EQ:
        return False
    if name in TYPE_HEADS:
        return True
    if not (name and name[0].isupper()):
        return False
    j = 1
    while True:
        k = self._peek_at_kind(j)
        if k == TokenKind.DOT and self._peek_at_kind(j + 1) == TokenKind.IDENT:
            j += 2
            continue
        if k in (TokenKind.LBRACKET, TokenKind.LT):
            return True
        break
    return self._peek_at_kind(j) == TokenKind.IDENT


def _second_quantized_rhs_is_op_dsl(self) -> bool:
    """`FermionOperator`/`BosonOperator`/`SpinOperator`/`QubitOperator`
        RHS: detect a second-quantized OpDSL expression (`create[i]`/
        `annihilate[i]` atoms) even behind a chain of leading scalar
        coefficients -- a bare literal or name (`1.0 * create[0]...`,
        `e0 * create[0]...`), or a parenthesized compound expression
        (`(e0 + e1) * create[0]...`) -- not just when the atom is the very
        first token (LISS-0331)."""
    offset = 0
    for _ in range(6):
        if self._peek_at_kind(offset) == TokenKind.IDENT and self._peek_at_kind(offset + 1) == TokenKind.LBRACKET:
            return True
        if self._peek_at_kind(offset) == TokenKind.LPAREN:
            depth = 1
            inner_start = offset + 1
            offset += 1
            while depth > 0:
                kind = self._peek_at_kind(offset)
                if kind is None:
                    return False
                if kind == TokenKind.LPAREN:
                    depth += 1
                elif kind == TokenKind.RPAREN:
                    depth -= 1
                offset += 1
            for inner_offset in range(inner_start, offset - 1):
                if self._peek_at_kind(inner_offset) == TokenKind.IDENT and self._peek_at_kind(inner_offset + 1) == TokenKind.LBRACKET:
                    return True
        elif self._peek_at_kind(offset) in (TokenKind.INT, TokenKind.FLOAT, TokenKind.IDENT):
            offset += 1
            while self._peek_at_kind(offset) == TokenKind.DOT and self._peek_at_kind(offset + 1) == TokenKind.IDENT:
                offset += 2
        else:
            return False
        if self._peek_at_kind(offset) != TokenKind.STAR:
            return False
        offset += 1
    return False


def _tuple_bind(self) -> StateBind:
    """`(x, p) = expr` — Type-First-friendly tuple bind without `state`."""
    sp = self._span()
    self._expect(TokenKind.LPAREN)
    names = [self._expect_ident_like()]
    while self._match(TokenKind.COMMA):
        names.append(self._expect_ident_like())
    self._expect(TokenKind.RPAREN)
    self._expect(TokenKind.EQ)
    expr = self._expression()
    return StateBind(names=names, expr=expr, span=sp, ty=None)


def _state_bind(self) -> StateBind:
    """`state x = e` / ADR 0115 `state x: State<T> = e` / tuple forms."""
    sp = self._span()
    self._expect(TokenKind.STATE)
    if self._match(TokenKind.LPAREN):
        raw_names = [self._expect_ident_like()]
        while self._match(TokenKind.COMMA):
            raw_names.append(self._expect_ident_like())
        self._expect(TokenKind.RPAREN)
    else:
        raw_names = [self._expect_ident_like()]
    names = list(raw_names)
    self._register_scientific_state_names(names)
    ty = None
    if self._match(TokenKind.COLON):
        ty = self._type_ref()
    self._expect(TokenKind.EQ)
    expr = self._expression()
    return StateBind(names=names, expr=expr, span=sp, ty=ty, via_state_keyword=True)
