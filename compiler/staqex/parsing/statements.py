"""Statement grammar entrypoint during incremental extraction."""

from __future__ import annotations

from ..ast_nodes import AssignStmt, Attr, Block, Call, DynamicQpuStmt, ExprStmt, ForEachStmt, MatchArm, MatchStmt, Measure, ResetStmt, ReturnStmt, Snapshot, StateBind, TupleExpr
from ..tokens import TokenKind
from .context import ParseError

from typing import Any

from .context import ParserContext


from .bindings import (
    _is_type_first_start as _is_type_first_start,
    _second_quantized_rhs_is_op_dsl as _second_quantized_rhs_is_op_dsl,
    _tuple_bind as _tuple_bind,
    _state_bind as _state_bind,
)


def parse_statement(
    context: ParserContext, *args: Any, **kwargs: Any
) -> Any:
    """Delegate statement parsing through shared parser state."""
    return context._legacy_parse_statement(*args, **kwargs)


def _block(self, *, operator_return: bool=False) -> Block:
    sp = self._span()
    self._expect(TokenKind.LBRACE)
    stmts = []
    result = None
    while not self._check(TokenKind.RBRACE) and (not self._check(TokenKind.EOF)):
        if self._check(TokenKind.FORBIDDEN) or self._check(TokenKind.RETIRED):
            self._advance()
            continue
        if self._check(TokenKind.ERROR):
            self._advance()
            continue
        if self._check(TokenKind.RETURN):
            returned = self._return_stmt(operator_return=operator_return)
            stmts.append(returned)
            result = returned.expr
            if not self._check(TokenKind.RBRACE):
                tok = self._peek()
                self.diagnostics.append({'code': 'RETURN_NOT_TERMINAL', 'line': tok.line, 'col': tok.col, 'message': '`return` must be the final statement in a function'})
                while not self._check(TokenKind.RBRACE) and (not self._check(TokenKind.EOF)):
                    self._advance()
            break
        saved = self.i
        try:
            stmts.append(self._stmt())
        except ParseError as e:
            if getattr(e, 'code', 'PARSE_ERROR') != 'PARSE_ERROR':
                raise
            self.i = saved
            result = self._expression()
            if not self._check(TokenKind.RBRACE):
                tok = self._peek()
                raise ParseError('function result expression must be the final item in a block', tok.line, tok.col)
            break
    self._expect(TokenKind.RBRACE)
    return Block(stmts=stmts, span=sp, result=result)

def _return_stmt(self, *, operator_return: bool=False) -> ReturnStmt:
    sp = self._span()
    self._expect(TokenKind.RETURN)
    expression = self._op_expression() if operator_return else self._expression()
    return ReturnStmt(expr=expression, span=sp)

def _legacy_parse_statement(self):
    if self._check(TokenKind.FOREACH):
        return self._foreach_stmt()
    if self._check(TokenKind.DYNAMIC):
        return self._dynamic_qpu_stmt()
    if self._check(TokenKind.STATE):
        return self._state_bind()
    if self._check(TokenKind.MEASURE):
        return self._measure()
    if self._check(TokenKind.SNAPSHOT):
        return self._snapshot()
    if self._check(TokenKind.LPAREN):
        return self._tuple_bind()
    if self._is_type_first_start():
        return self._type_first_bind()
    if self._check(TokenKind.IDENT) and self._peek().lexeme == 'state' and (self._peek_at_kind(1) in (TokenKind.IDENT, TokenKind.LPAREN)):
        tok = self._peek()
        raise ParseError('lowercase `state` is retired -- use `State` (e.g. `State a = |0>`, `State (a, b) = ...`)', tok.line, tok.col, code='STATE_KEYWORD_RETIRED')
    if self._check(TokenKind.IDENT) and self._peek().lexeme == 'match':
        return self._match_stmt()
    if self._check(TokenKind.IDENT) and self._peek().lexeme == 'reset':
        return self._reset_stmt()
    if self._check(TokenKind.IDENT) and self._peek_at_kind(1) == TokenKind.EQ:
        return self._inferred_bind()
    if self._check(TokenKind.IDENT) and self._peek_at_kind(1) == TokenKind.COMMA:
        return self._multi_inferred_bind()
    if self._check(TokenKind.THIS) or self._check(TokenKind.IDENT):
        saved = self.i
        try:
            target = self._call()
            if self._match(TokenKind.EQ) and isinstance(target, Attr):
                sp = target.span
                value = self._expression()
                return AssignStmt(target=target, value=value, span=sp)
            if isinstance(target, Call):
                return ExprStmt(expr=target, span=target.span)
        except ParseError:
            pass
        self.i = saved
    tok = self._peek()
    raise ParseError(f'expected statement, got `{tok.lexeme}`', tok.line, tok.col)

def _inferred_bind(self) -> StateBind:
    """ADR 0180: `J = 1.0` / `H = Z + X` without a leading type."""
    sp = self._span()
    name = self._expect_ident_like()
    self._expect(TokenKind.EQ)
    if self._peek().kind == TokenKind.IDENT and self._peek().lexeme in _OPERATOR_DSL_RESERVED_ATOMS or self._peek().kind in (TokenKind.MINUS,):
        saved = self.i
        try:
            expr = self._op_expression()
        except ParseError:
            self.i = saved
            expr = self._expression()
    else:
        expr = self._expression()
    return StateBind(names=[name], expr=expr, span=sp, ty=None)

def _multi_inferred_bind(self) -> StateBind:
    """ADR 0184: `J, h = 1.0, 0.5` / `s0, s1 = |+>, |+>` (no parens)."""
    sp = self._span()
    names = [self._expect_ident_like()]
    while self._match(TokenKind.COMMA):
        names.append(self._expect_ident_like())
    if len(names) < 2:
        raise ParseError('multi-name bind expects at least two names', sp.line, sp.col)
    self._expect(TokenKind.EQ)
    items = [self._expression()]
    while self._match(TokenKind.COMMA):
        items.append(self._expression())
    if len(items) != len(names):
        raise ParseError(f'multi-name bind arity mismatch: {len(names)} names vs {len(items)} values', sp.line, sp.col)
    return StateBind(names=names, expr=TupleExpr(items=items, span=sp), span=sp, ty=None)

def _foreach_stmt(self) -> ForEachStmt:
    """Parse static circuit elaboration: `forEach q in register(3) { … }`."""
    sp = self._span()
    self._expect(TokenKind.FOREACH)
    element = self._expect_ident_like()
    self._expect(TokenKind.IN)
    collection = self._expression()
    body = self._block()
    return ForEachStmt(element=element, collection=collection, body=body, span=sp)

def _dynamic_qpu_stmt(self) -> DynamicQpuStmt:
    """Parse an explicit dynamic lane for capability diagnostics.

        ADR 0193 / LISS-0381: optional contextual soft keyword
        `within <name>` after `dynamic qpu`. `within` is not a global hard
        keyword (vision §2.2 — ordinary identifier `within` must remain
        usable outside this clause).
        """
    sp = self._span()
    self._expect(TokenKind.DYNAMIC)
    name = self._expect_ident_like()
    if name != 'qpu':
        raise ParseError('dynamic lane must be written as `dynamic qpu { … }`', sp.line, sp.col)
    timing_intent = self._optional_dynamic_timing_intent()
    return DynamicQpuStmt(body=self._block(), span=sp, timing_intent=timing_intent)

def _match_stmt(self) -> MatchStmt:
    """Parse soft `match <scrutinee> { <pat> => {…} … }` (ADR 0197)."""
    sp = self._span()
    match_tok = self._advance()
    if match_tok.lexeme != 'match':
        raise ParseError('expected `match`', match_tok.line, match_tok.col)
    scrutinee = self._expect_ident_like()
    self._expect(TokenKind.LBRACE)
    arms: list[MatchArm] = []
    while not self._check(TokenKind.RBRACE) and (not self._check(TokenKind.EOF)):
        arm_sp = self._span()
        pat_tok = self._peek()
        if pat_tok.kind == TokenKind.INT:
            pattern = self._advance().lexeme
        elif pat_tok.kind == TokenKind.IDENT:
            pattern = self._expect_ident_like()
        else:
            raise ParseError('match arm expects an integer or identifier pattern', pat_tok.line, pat_tok.col)
        self._expect(TokenKind.FAT_ARROW)
        body = self._block()
        arms.append(MatchArm(pattern=pattern, body=body, span=arm_sp))
    self._expect(TokenKind.RBRACE)
    if not arms:
        raise ParseError('`match` requires at least one finite arm', sp.line, sp.col)
    return MatchStmt(scrutinee=scrutinee, arms=arms, span=sp)

def _reset_stmt(self) -> ResetStmt:
    """Parse soft `reset <wire>` (ADR 0199 Amendment, LISS-0390)."""
    sp = self._span()
    reset_tok = self._advance()
    if reset_tok.lexeme != 'reset':
        raise ParseError('expected `reset`', reset_tok.line, reset_tok.col)
    target = self._expect_ident_like()
    return ResetStmt(target=target, span=sp)

def _optional_dynamic_timing_intent(self) -> str | None:
    """Parse optional `within <name>`; fail closed on malformed forms."""
    peek = self._peek()
    if not (peek.kind == TokenKind.IDENT and peek.lexeme == 'within'):
        return None
    within_tok = self._advance()
    intent_tok = self._peek()
    if intent_tok.kind != TokenKind.IDENT:
        raise ParseError('dynamic qpu `within` requires a timing-intent identifier', within_tok.line, within_tok.col, code='DYNAMIC_TIMING_INTENT_MALFORMED')
    if self._peek_at_kind(1) == TokenKind.LPAREN:
        raise ParseError('dynamic qpu `within` requires a bare timing-intent identifier, not a call', intent_tok.line, intent_tok.col, code='DYNAMIC_TIMING_INTENT_MALFORMED')
    return self._expect_ident_like()

def _type_first_bind(self) -> StateBind:
    """`Mass m = e` / `State<(A,B)> (c, x) = e` / `Operator H = …`."""
    sp = self._span()
    ty = self._type_ref()
    if self._match(TokenKind.LPAREN):
        names = [self._expect_ident_like()]
        while self._match(TokenKind.COMMA):
            names.append(self._expect_ident_like())
        self._expect(TokenKind.RPAREN)
    else:
        names = [self._expect_ident_like()]
    self._expect(TokenKind.EQ)
    if ty.name == 'Operator':
        if len(names) != 1:
            raise ParseError('Operator bind expects a single name', sp.line, sp.col)
        if self._peek().kind in (TokenKind.KET, TokenKind.BRA):
            expr = self._expression()
        elif self._peek().kind in (TokenKind.LBRACKET, TokenKind.LBRACE):
            self._commutator_bracket_context = self._peek().kind == TokenKind.LBRACKET
            try:
                expr = self._expression()
            finally:
                self._commutator_bracket_context = False
        elif self._peek().kind == TokenKind.IDENT and self._peek().lexeme == 'Limit':
            expr = self._expression()
        elif self._peek().kind == TokenKind.IDENT and (self._peek().lexeme not in _OPERATOR_DSL_RESERVED_ATOMS or self._peek().lexeme in self._function_names or self._peek().lexeme in _ALGEBRA_EXPR_CALLEES) and (self._peek_at_kind(1) == TokenKind.LPAREN):
            expr = self._expression()
        elif self._peek().kind == TokenKind.IDENT and self._dotted_call_lookahead():
            expr = self._expression()
        else:
            expr = self._op_expression()
    elif ty.name in {'FermionOperator', 'BosonOperator', 'SpinOperator', 'QubitOperator'}:
        if self._second_quantized_rhs_is_op_dsl():
            expr = self._op_expression()
        else:
            expr = self._expression()
    elif ty.name == 'Float' and len(ty.args) >= 1 and (self._peek().kind == TokenKind.IDENT) and self._dotted_index_lookahead():
        expr = self._op_expression()
    else:
        expr = self._expression()
    return StateBind(names=names, expr=expr, span=sp, ty=ty)

def _measure(self) -> Measure:
    sp = self._span()
    self._expect(TokenKind.MEASURE)
    prev = getattr(self, '_allow_unit_convert', True)
    self._allow_unit_convert = False
    try:
        expr = self._expression()
    finally:
        self._allow_unit_convert = prev
    povm = None
    if self._peek().kind == TokenKind.IDENT and self._peek().lexeme == 'with':
        self._advance()
        povm = self._expression()
    sink = None
    if self._match(TokenKind.TO):
        sink = self._expect_ident_like()
    tracing_out: list[str] = []
    if self._peek().kind == TokenKind.IDENT and self._peek().lexeme == 'tracing_out':
        self._advance()
        tracing_out.append(self._expect_ident_like())
        while self._match(TokenKind.COMMA):
            tracing_out.append(self._expect_ident_like())
    return Measure(expr=expr, span=sp, sink=sink, povm=povm, tracing_out=tracing_out)

def _snapshot(self) -> Snapshot:
    sp = self._span()
    self._expect(TokenKind.SNAPSHOT)
    prev = getattr(self, '_allow_unit_convert', True)
    self._allow_unit_convert = False
    try:
        expr = self._expression()
    finally:
        self._allow_unit_convert = prev
    self._expect(TokenKind.TO)
    sink = self._expect_ident_like()
    return Snapshot(expr=expr, sink=sink, span=sp)

_OPERATOR_DSL_RESERVED_ATOMS = {'Sigma', 'Pi', 'ForAll', 'Min', 'adjoint', 'I', 'X', 'Y', 'Z', 'hop'}

_ALGEBRA_EXPR_CALLEES = frozenset({'adjoint', 'commutator', 'anticommutator', 'inner', 'outer', 'projector'})
