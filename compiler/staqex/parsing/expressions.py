"""Expression grammar entrypoint during incremental extraction."""

from __future__ import annotations

from ..ast_nodes import Attr, BinOp, BlockExpr, BraLit, Call, Coin, Dirac, EvolveBody, EvolveExpr, Expr, Hole, Inspect, KetLit, Lambda, LetBind, ListExpr, LitBool, LitFloat, LitInt, LitString, MeasureExpr, NormExpr, Pipe, SetPowerDomain, Span, SuperposeArm, SuperposeExpr, SuzukiPolicy, TensorExpr, TupleExpr, UnitConvert, Vacuum, Var, WhenArm, WhenExpr
from ..scientific_vocabulary import normalize_algebra_name
from ..tokens import Token, TokenKind
from .context import ParseError

from typing import Any

from .context import ParserContext


from .expression_precedence import (
    _pipe as _pipe,
    _implies as _implies,
    _logical_or as _logical_or,
    _logical_and as _logical_and,
    _comparison as _comparison,
    _term as _term,
    _factor as _factor,
    _tensor as _tensor,
    _unary as _unary,
    _power as _power,
)


def parse_expression(
    context: ParserContext, *args: Any, **kwargs: Any
) -> Any:
    """Delegate expression parsing through shared parser state."""
    return context._legacy_parse_expression(*args, **kwargs)


def _expression(self):
    return self._pipe()

def _call(self):
    expr = self._primary()
    while True:
        if self._check(TokenKind.LPAREN):
            if self._prev is not None and self._peek().line > self._prev.line:
                break
            self._advance()
            sp = self._span()
            args = []
            kwargs = []
            if not self._check(TokenKind.RPAREN):
                if self._check(TokenKind.IDENT) and self._peek_at_kind(1) == TokenKind.EQ:
                    while True:
                        key = self._expect_ident_like()
                        self._expect(TokenKind.EQ)
                        kwargs.append((key, self._expression()))
                        if not self._match(TokenKind.COMMA):
                            break
                        if self._check(TokenKind.RPAREN):
                            break
                else:
                    args.append(self._call_arg())
                    while self._match(TokenKind.COMMA):
                        if self._check(TokenKind.RPAREN):
                            break
                        args.append(self._call_arg())
            self._expect(TokenKind.RPAREN)
            if isinstance(expr, (Coin, Dirac, Vacuum)):
                continue
            if isinstance(expr, Inspect):
                continue
            if isinstance(expr, Var):
                expr = Var(name=normalize_algebra_name(expr.name), span=expr.span)
            if isinstance(expr, Var) and expr.name == 'tensor' and (len(args) == 2) and (not kwargs):
                expr = TensorExpr(left=args[0], right=args[1], span=sp)
            else:
                expr = Call(callee=expr, args=args, span=sp, kwargs=kwargs or None)
        elif self._check(TokenKind.LBRACE) and isinstance(expr, (Var, Attr)) and (self._peek_at_kind(1) == TokenKind.IDENT) and (self._peek_at_kind(2) == TokenKind.COLON):
            if self._prev is not None and self._peek().line > self._prev.line:
                break
            sp = self._span()
            self._expect(TokenKind.LBRACE)
            kwargs: list[tuple[str, object]] = []
            if not self._check(TokenKind.RBRACE):
                while True:
                    key = self._expect_ident_like()
                    self._expect(TokenKind.COLON)
                    val = self._expression()
                    kwargs.append((key, val))
                    if not self._match(TokenKind.COMMA):
                        break
            self._expect(TokenKind.RBRACE)
            expr = Call(callee=expr, args=[], span=sp, kwargs=kwargs)
        elif self._match(TokenKind.DOT):
            sp = self._span()
            name = self._expect_ident_like()
            if self._match(TokenKind.LPAREN):
                args = []
                if not self._check(TokenKind.RPAREN):
                    args.append(self._expression())
                    while self._match(TokenKind.COMMA):
                        args.append(self._expression())
                self._expect(TokenKind.RPAREN)
                if name == 'inspect':
                    label = None
                    if args and isinstance(args[0], LitString):
                        label = args[0].value
                    expr = Inspect(expr=expr, label=label, span=sp)
                else:
                    expr = Call(callee=Attr(obj=expr, name=name, span=sp), args=args, span=sp)
            else:
                expr = Attr(obj=expr, name=name, span=sp)
        elif self._match(TokenKind.DAGGER):
            expr = self._algebra_call('adjoint', [expr], expr.span)
        elif getattr(self, '_allow_unit_convert', True) and self._match(TokenKind.TO):
            sp = self._span()
            unit = self._expect_ident_like()
            expr = UnitConvert(expr=expr, target_unit=unit, span=sp)
        else:
            break
    return expr

def _legacy_parse_expression(self):
    sp = self._span()
    tok = self._peek()
    if self._match(TokenKind.INT):
        return LitInt(value=int(tok.literal), span=sp)
    if self._match(TokenKind.FLOAT):
        return LitFloat(value=float(tok.literal), span=sp)
    if self._match(TokenKind.TRUE):
        return LitBool(value=True, span=sp)
    if self._match(TokenKind.FALSE):
        return LitBool(value=False, span=sp)
    if self._match(TokenKind.STRING):
        return LitString(value=str(tok.literal), span=sp)
    if self._match(TokenKind.THIS):
        return Var(name='this', span=sp)
    if self._match(TokenKind.COIN):
        if self._match(TokenKind.LPAREN):
            self._expect(TokenKind.RPAREN)
        return Coin(span=sp)
    if self._match(TokenKind.DIRAC):
        self._expect(TokenKind.LPAREN)
        arg = self._expression()
        self._expect(TokenKind.RPAREN)
        return Dirac(arg=arg, span=sp)
    if self._match(TokenKind.KET):
        return self._ket_or_outer(tok, sp)
    if self._match(TokenKind.BRA):
        return self._bra_or_inner(tok, sp)
    if self._match(TokenKind.VACUUM):
        if self._match(TokenKind.LPAREN):
            self._expect(TokenKind.RPAREN)
        return Vacuum(span=sp)
    if self._match(TokenKind.OR):
        self._norm_bars_depth += 1
        try:
            inner = self._expression()
        finally:
            self._norm_bars_depth -= 1
        self._expect(TokenKind.OR)
        return NormExpr(state=inner, span=sp)
    if self._check(TokenKind.IDENT) and self._peek().lexeme in ('Sigma', 'Pi', 'ForAll', 'Min'):
        kind = self._peek().lexeme
        self._advance()
        return self._op_binder(kind, sp)
    if self._match(TokenKind.INSPECT):
        self._expect(TokenKind.LPAREN)
        inner = self._expression()
        label = None
        if self._match(TokenKind.COMMA):
            lab = self._expression()
            if isinstance(lab, LitString):
                label = lab.value
        self._expect(TokenKind.RPAREN)
        return Inspect(expr=inner, label=label, span=sp)
    if self._match(TokenKind.MEASURE):
        inner = self._expression()
        return MeasureExpr(expr=inner, span=sp)
    if self._match(TokenKind.WHEN):
        return self._when_expr(sp)
    if self._match(TokenKind.SUPERPOSE):
        return self._superpose_expr(sp)
    if self._check(TokenKind.IDENT) and self._peek().lexeme == 'Limit':
        self._advance()
        self._expect_ident_like()
        self._expect(TokenKind.ARROW)
        infinity = self._expect_ident_like()
        if infinity != 'Infinity':
            raise ParseError('Limit requires `Infinity` as its bound', sp.line, sp.col)
        self._expect(TokenKind.LBRACE)
        body = self._expression()
        self._expect(TokenKind.RBRACE)
        return Call(callee=Var(name='Limit', span=sp), args=[body], span=sp)
    if self._match(TokenKind.EVOLVE):
        return self._evolve_expr(sp)
    if self._match(TokenKind.LPAREN):
        if self._check(TokenKind.RPAREN):
            self._advance()
            raise ParseError('empty tuple', sp.line, sp.col)
        first = self._expression()
        if self._match(TokenKind.COMMA):
            items = [first, self._expression()]
            while self._match(TokenKind.COMMA):
                items.append(self._expression())
            self._expect(TokenKind.RPAREN)
            return TupleExpr(items=items, span=sp)
        self._expect(TokenKind.RPAREN)
        if isinstance(first, TensorExpr):
            setattr(first, '_explicitly_grouped', True)
        return first
    if self._check(TokenKind.LBRACE):
        nxt = self._peek_at(1)
        if nxt is not None and nxt.kind == TokenKind.LET:
            body = self._evolve_body()
            return BlockExpr(lets=body.lets, result=body.result, span=body.span)
        if nxt is not None and nxt.kind == TokenKind.IDENT and (self._peek_at_kind(2) == TokenKind.IN_SET):
            return self._set_comprehension(sp)
        self._advance()
        items = self._comma_expr_items(TokenKind.RBRACE)
        if self._check(TokenKind.CARET) and items and all((isinstance(it, LitInt) for it in items)):
            self._advance()
            width = self._power()
            labels = [int(it.value) for it in items]
            return SetPowerDomain(labels=labels, width=width, span=sp)
        if len(items) != 2:
            raise ParseError('anticommutator braces `{A, B}` require exactly two operands', sp.line, sp.col)
        return self._algebra_call('anticommutator', items, sp)
    if self._match(TokenKind.LBRACKET):
        items = self._comma_expr_items(TokenKind.RBRACKET)
        if self._commutator_bracket_context:
            if len(items) != 2:
                raise ParseError('commutator brackets `[A, B]` require exactly two operands', sp.line, sp.col)
            return self._algebra_call('commutator', items, sp)
        return ListExpr(items=items, span=sp)
    if self._check(TokenKind.IDENT) and tok.lexeme == 'project' and (self._peek_at_kind(1) != TokenKind.LPAREN):
        self._advance()
        source = self._expression()
        if self._match(TokenKind.ONTO):
            target = self._expression()
            return Call(callee=Var(name='project', span=sp), args=[source, target], span=sp)
        return Var(name='project', span=sp)
    if self._match(TokenKind.IDENT):
        name = self._scientific_bindings.get(tok.lexeme, tok.lexeme)
        if name == '_':
            return Hole(span=sp)
        if self._check(TokenKind.ARROW):
            self._advance()
            body = self._expression()
            return Lambda(param=name, body=body, span=sp)
        return Var(name=name, span=sp)
    if self._match(TokenKind.FORBIDDEN) or self._match(TokenKind.RETIRED):
        return Var(name=tok.lexeme, span=sp)
    raise ParseError(f'unexpected token in expression: `{tok.lexeme}`', tok.line, tok.col)

def _call_arg(self):
    """Call argument: expression or partial hole `_` (ADR 0123)."""
    if self._check(TokenKind.IDENT) and self._peek().lexeme == '_':
        sp = self._span()
        self._advance()
        return Hole(span=sp)
    return self._expression()

def _when_expr(self, sp: Span) -> WhenExpr:
    self._expect(TokenKind.LPAREN)
    ctrl = self._expression()
    self._expect(TokenKind.RPAREN)
    self._expect(TokenKind.LBRACE)
    arms: list[WhenArm] = []
    while not self._check(TokenKind.RBRACE) and (not self._check(TokenKind.EOF)):
        arm_tok = self._peek()
        if self._match(TokenKind.ELSE):
            self._expect(TokenKind.ARROW)
            body = self._expression()
            self._match(TokenKind.COMMA)
            arms.append(WhenArm(pat=None, body=body, is_else=True, span=Span(line=arm_tok.line, col=arm_tok.col)))
            continue
        pat_tok = self._peek()
        if self._match(TokenKind.INT):
            pat = int(pat_tok.literal)
        elif self._match(TokenKind.FLOAT):
            pat = float(pat_tok.literal)
        elif self._match(TokenKind.TRUE):
            pat = True
        elif self._match(TokenKind.FALSE):
            pat = False
        elif self._match(TokenKind.IDENT):
            pat = pat_tok.lexeme
        else:
            self.diagnostics.append({'code': 'PARSE_ERROR', 'line': pat_tok.line, 'col': pat_tok.col, 'message': f'bad mix pattern `{pat_tok.lexeme}`'})
            self._advance()
            continue
        self._expect(TokenKind.ARROW)
        body = self._expression()
        self._match(TokenKind.COMMA)
        arms.append(WhenArm(pat=pat, body=body, is_else=False, span=Span(line=pat_tok.line, col=pat_tok.col)))
    self._expect(TokenKind.RBRACE)
    return WhenExpr(ctrl=ctrl, arms=arms, span=sp)
