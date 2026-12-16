"""Operator grammar entrypoint during incremental extraction."""

from __future__ import annotations
from ..ast_nodes import (
    BinderOrigin,
    IndexDomain,
    KetSumBinder,
    OpBin,
    OpBinder,
    RevDomain,
    SetComprehension,
    SetPowerDomain,
    Span,
)
from .context import ParseError
from ..ast_nodes import OpLit, OpVar
from ..tokens import TokenKind


def _static_index_endpoint(self):
    """ADR 0117: literal / name / ± additive endpoint inside Index<a..b>."""
    return self._static_index_sum()

def _static_index_sum(self):
    expr = self._static_index_primary()
    while True:
        if self._match(TokenKind.PLUS):
            sp = self._span()
            rhs = self._static_index_primary()
            expr = OpBin(op='+', lhs=expr, rhs=rhs, span=sp)
        elif self._match(TokenKind.MINUS):
            sp = self._span()
            rhs = self._static_index_primary()
            expr = OpBin(op='-', lhs=expr, rhs=rhs, span=sp)
        else:
            break
    return expr

def _static_index_primary(self):
    sp = self._span()
    if self._match(TokenKind.MINUS):
        inner = self._static_index_primary()
        return OpBin(op='-', lhs=OpLit(value=0, span=sp), rhs=inner, span=sp)
    if self._match(TokenKind.LPAREN):
        expr = self._static_index_sum()
        self._expect(TokenKind.RPAREN)
        return expr
    tok = self._peek()
    if tok.kind == TokenKind.INT:
        self._advance()
        return OpLit(value=int(tok.literal), span=sp)
    if tok.kind == TokenKind.IDENT:
        name = self._advance().lexeme
        return OpVar(name=name, span=sp)
    raise ParseError(f'expected static Index endpoint, got `{tok.lexeme}`', tok.line, tok.col)

def _binder_domain(self):
    """Parse a binder domain: `rev(…)`, a bare range `a..b` (LISS-0423:
        `Index<…>` is retired as a binder-domain spelling -- hard cutover,
        no back-compat alias, matching how `{0,1}^n` is already written
        with no wrapper type), `{0,1}^n`, or a named domain."""
    sp = self._span()
    if self._check(TokenKind.IDENT) and self._peek().lexeme == 'rev':
        self._advance()
        self._expect(TokenKind.LPAREN)
        inner = self._binder_domain()
        self._expect(TokenKind.RPAREN)
        return RevDomain(inner=inner, span=sp)
    if self._check(TokenKind.IDENT) and self._peek().lexeme == 'Index':
        raise ParseError('`Index<a..b>` / `Index<N>` are retired as binder-domain spellings (LISS-0423) -- write the bare range directly: `a..b` for `Index<a..b>`, `0..N-1` for `Index<N>`. Matches how `{0,1}^n` is already written with no wrapper type.', sp.line, sp.col, code='BINDER_DOMAIN_INDEX_RETIRED')
    if self._check(TokenKind.IDENT) and self._peek_at_kind(1) == TokenKind.LT:
        return self._type_ref()
    if self._check(TokenKind.LBRACE):
        return self._set_power_domain()
    start = self._static_index_endpoint()
    if self._match(TokenKind.RANGE):
        end = self._static_index_endpoint()
        return IndexDomain(start=start, end=end, span=sp)
    if isinstance(start, OpVar):
        return start
    raise ParseError('expected `..` to complete a bare-range binder domain (e.g. `0..n-1`)', sp.line, sp.col)

def _set_power_domain(self) -> SetPowerDomain:
    """`{0,1}^n` as a binder domain (LISS-0420) -- mirrors the
        expression-position parsing added by LISS-0417 (`parser.py`'s
        anticommutator-disambiguation branch), but binder-domain position
        has no anticommutator ambiguity to resolve, so this is a direct,
        self-contained parse."""
    sp = self._span()
    self._expect(TokenKind.LBRACE)
    labels = [int(self._expect(TokenKind.INT).literal)]
    while self._match(TokenKind.COMMA):
        labels.append(int(self._expect(TokenKind.INT).literal))
    self._expect(TokenKind.RBRACE)
    self._expect(TokenKind.CARET)
    width = self._power()
    return SetPowerDomain(labels=labels, width=width, span=sp)

def _set_comprehension(self, sp: Span) -> SetComprehension:
    """`Set F = { x In D : cond1, cond2, ... }` (LISS-0429). Reuses
        `_binder_domain()` for `D` (so `{0,1}^n` or a bare range both
        work) and `_op_implies()` for each comma-separated condition --
        the Operator-DSL expression grammar, which already supports
        `x[i]` indexing (the general expression grammar does not,
        confirmed during LISS-0424)."""
    self._expect(TokenKind.LBRACE)
    variable = self._expect_ident_like()
    self._expect(TokenKind.IN_SET)
    domain = self._binder_domain()
    self._expect(TokenKind.COLON)
    conditions = [self._op_implies()]
    while self._match(TokenKind.COMMA):
        conditions.append(self._op_implies())
    self._expect(TokenKind.RBRACE)
    return SetComprehension(variable=variable, domain=domain, conditions=conditions, span=sp)

def _op_binder(self, kind: str, sp: Span):
    self._expect(TokenKind.LPAREN)
    variable = self._expect_ident_like()
    self._expect(TokenKind.IN_SET)
    domain = self._binder_domain()
    if kind == 'Sigma' and isinstance(domain, SetPowerDomain):
        self._expect(TokenKind.RPAREN)
        self._expect(TokenKind.LBRACE)
        ket_tok = self._expect(TokenKind.KET)
        if str(ket_tok.literal) != variable:
            raise ParseError(f'Sigma ket-sum body must be `|{variable}>` (the bound variable), got `|{ket_tok.literal}>`', ket_tok.line, ket_tok.col)
        self._expect(TokenKind.RBRACE)
        return KetSumBinder(variable=variable, domain=domain, span=sp)
    bindings = [(variable, domain)]
    while self._match(TokenKind.COMMA):
        variable = self._expect_ident_like()
        self._expect(TokenKind.IN_SET)
        domain = self._binder_domain()
        bindings.append((variable, domain))
    self._expect(TokenKind.RPAREN)
    guard = None
    if self._check(TokenKind.IDENT) and self._peek().lexeme == 'where':
        self._advance()
        guard = self._op_guard_list()
    self._expect(TokenKind.LBRACE)
    body = self._op_expression()
    self._expect(TokenKind.RBRACE)
    origin = BinderOrigin(source_span=sp, variables=tuple((variable for variable, _domain in bindings)), desugared=len(bindings) > 1)
    for variable, domain in reversed(bindings):
        body = OpBinder(kind=kind, variable=variable, domain=domain, body=body, span=sp, guard=guard, origin=origin)
        guard = None
    return body
