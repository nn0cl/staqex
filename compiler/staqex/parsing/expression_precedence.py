from __future__ import annotations
from ..ast_nodes import BinOp, LitFloat, Pipe, TensorExpr
from ..tokens import TokenKind


def _pipe(self):
    expr = self._implies()
    while self._match(TokenKind.PIPE_OP):
        sp = self._span()
        rhs = self._implies()
        expr = Pipe(lhs=expr, rhs=rhs, span=sp)
    return expr


def _implies(self):
    """LISS-0425: `A Implies B` for $\\Rightarrow$ -- lower precedence
        than `&&`/`||` (matching logical implication's usual binding
        looser than conjunction/disjunction). `->`/`=>` were both already
        taken (function return types/lambdas; match arms, ADR 0197/
        LISS-0382) so `Implies` follows this project's own convention of
        a capitalized English name for a blackboard symbol (`Sigma`,
        `Pi`, `In`), a contextual keyword like `Sigma`/`Pi` rather than a
        new reserved token."""
    expr = self._logical_or()
    while self._check(TokenKind.IDENT) and self._peek().lexeme == 'Implies':
        self._advance()
        sp = self._span()
        rhs = self._logical_or()
        expr = BinOp(op='Implies', lhs=expr, rhs=rhs, span=sp)
    return expr


def _logical_or(self):
    """ADR 0196: general-expression `||` -- total pushforward, distinct
        from the Operator-DSL's own `_op_guard` binder-guard `||`. LISS-0426:
        suppressed while inside an unclosed `||...||` norm expression, so
        its own closing delimiter isn't consumed as a binary operator."""
    expr = self._logical_and()
    while self._norm_bars_depth == 0 and self._match(TokenKind.OR):
        sp = self._span()
        rhs = self._logical_and()
        expr = BinOp(op='||', lhs=expr, rhs=rhs, span=sp)
    return expr


def _logical_and(self):
    """ADR 0196: general-expression `&&` -- total pushforward, distinct
        from the Operator-DSL's own `_op_guard_and` binder-guard `&&`."""
    expr = self._comparison()
    while self._match(TokenKind.AND):
        sp = self._span()
        rhs = self._comparison()
        expr = BinOp(op='&&', lhs=expr, rhs=rhs, span=sp)
    return expr


def _comparison(self):
    expr = self._term()
    while True:
        op = None
        if self._match(TokenKind.GE):
            op = '>='
        elif self._match(TokenKind.LE):
            op = '<='
        elif self._match(TokenKind.GT):
            op = '>'
        elif self._match(TokenKind.LT):
            op = '<'
        elif self._match(TokenKind.EQEQ):
            op = '=='
        elif self._match(TokenKind.NEQ):
            op = '!='
        else:
            break
        sp = self._span()
        rhs = self._term()
        expr = BinOp(op=op, lhs=expr, rhs=rhs, span=sp)
    return expr


def _term(self):
    expr = self._factor()
    while True:
        if self._match(TokenKind.PLUS):
            op, sp = ('+', self._span())
        elif self._match(TokenKind.MINUS):
            op, sp = ('-', self._span())
        else:
            break
        rhs = self._factor()
        expr = BinOp(op=op, lhs=expr, rhs=rhs, span=sp)
    return expr


def _factor(self):
    expr = self._tensor()
    while True:
        if self._match(TokenKind.STAR):
            op, sp = ('*', self._span())
        elif self._match(TokenKind.SLASH):
            op, sp = ('/', self._span())
        else:
            break
        rhs = self._tensor()
        expr = BinOp(op=op, lhs=expr, rhs=rhs, span=sp)
    return expr


def _tensor(self):
    expr = self._unary()
    while self._match(TokenKind.TENSOR_OP):
        sp = self._span()
        rhs = self._unary()
        expr = TensorExpr(left=expr, right=rhs, span=sp)
    return expr


def _unary(self):
    if self._match(TokenKind.BANG):
        sp = self._span()
        inner = self._unary()
        from ..ast_nodes import UnaryNot
        return UnaryNot(expr=inner, span=sp)
    if self._match(TokenKind.MINUS):
        sp = self._span()
        inner = self._unary()
        zero = LitFloat(value=0.0, span=sp)
        return BinOp(op='-', lhs=zero, rhs=inner, span=sp)
    return self._power()


def _power(self):
    """Classical `^` (LISS-0415), right-associative:
        `2.0 ^ 3.0 ^ 2.0` == `2.0 ^ (3.0 ^ 2.0)`. Distinct from the
        Operator-DSL's own `^`/`OpPow` (`_op_power`, integer-only matrix
        power) -- this is plain numeric exponentiation, reusing the
        existing `BinOp` AST node rather than a new one."""
    expr = self._call()
    if self._match(TokenKind.CARET):
        sp = self._span()
        rhs = self._power()
        return BinOp(op='^', lhs=expr, rhs=rhs, span=sp)
    return expr
