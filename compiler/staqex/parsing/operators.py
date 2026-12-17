"""Operator grammar entrypoint during incremental extraction."""

from __future__ import annotations

from ..ast_nodes import BinderOrigin, IndexDomain, KetSumBinder, OpBin, OpBinder, OpPow, RevDomain, SetComprehension, SetPowerDomain, Span
from .context import ParseError

from typing import Any

from .context import ParserContext


def parse_operator_expression(
    context: ParserContext, *args: Any, **kwargs: Any
) -> Any:
    """Delegate operator parsing without a second token cursor."""
    return context._legacy_parse_operator_expression(*args, **kwargs)

from ..ast_nodes import OpAttr, OpCall, OpHop, OpIndexed, OpLit, OpPauli, OpVar
from ..tokens import TokenKind
from .operator_context import OperatorParseContext

__all__ = [
    "Any",
    "ParserContext",
    "annotations",
    "parse_operator_expression",
]

def _legacy_parse_operator_expression(self: OperatorParseContext):
    sp = self._span()
    if self._match(TokenKind.LPAREN):
        expr = self._op_expression()
        self._expect(TokenKind.RPAREN)
        return expr
    if self._check(TokenKind.KET):
        # LISS-0430: `|x><x|` (bound-variable projector) inside a
        # Sigma body over a Set domain -- reuses the same
        # `_ket_or_outer` desugaring the general expression grammar
        # already uses (ADR 0169: matching ket/bra labels ->
        # `projector(Var(...))`), previously unreachable from the
        # Operator-DSL's own body grammar at all.
        tok = self._advance()
        return self._ket_or_outer(tok, sp)
    if self._match(TokenKind.LBRACKET):
        # LISS-0073 Slice F: OpDSL `[A, B]` → commutator (expression Call).
        items = self._comma_op_expr_items(TokenKind.RBRACKET)
        if len(items) != 2:
            raise self._operator_parse_error(
                "commutator brackets `[A, B]` require exactly two operands",
                sp.line,
                sp.col,
            )
        return self._algebra_call("commutator", items, sp)
    if self._match(TokenKind.LBRACE):
        items = self._comma_op_expr_items(TokenKind.RBRACE)
        if len(items) != 2:
            raise self._operator_parse_error(
                "anticommutator braces `{A, B}` require exactly two operands",
                sp.line,
                sp.col,
            )
        return self._algebra_call("anticommutator", items, sp)
    if self._match(TokenKind.INT):
        tok = self._prev
        assert tok is not None
        return OpLit(value=float(tok.literal), span=sp)
    if self._match(TokenKind.FLOAT):
        tok = self._prev
        assert tok is not None
        return OpLit(value=float(tok.literal), span=sp)
    tok = self._peek()
    if tok.kind == TokenKind.IDENT:
        name = tok.lexeme
        self._advance()
        if name in {"Sigma", "Pi", "ForAll", "Min"}:
            return self._op_binder(name, sp)
        if name in {"N", "Q", "P"}:
            # LISS-0227: parse as OpVar so a local `Operator P = …; return P`
            # shadows the ADR 0049 Fock atom. Unbound P/Q/N still resolve to
            # OpNumber / OpQuadrature in hamiltonian._resolve_var.
            base = OpVar(name=name, span=sp)
            while self._match(TokenKind.DOT):
                field = self._expect(TokenKind.IDENT)
                base = OpAttr(obj=base, name=field.lexeme, span=sp)
            while self._match(TokenKind.LBRACKET):
                index = self._op_expression()
                self._expect(TokenKind.RBRACKET)
                base = OpIndexed(base=base, index=index, span=sp)
            return base
        if name == "hop":
            # hop(i, j) → |i⟩⟨j| on discrete site / Fock-label basis.
            # Any reserved name parsed here that can be immediately
            # followed by `(` must stay listed in
            # _OPERATOR_DSL_RESERVED_ATOMS (LISS-0051), or an
            # `Operator` bind's factory-call heuristic will shadow it.
            self._expect(TokenKind.LPAREN)
            i_tok = self._expect(TokenKind.INT)
            self._expect(TokenKind.COMMA)
            j_tok = self._expect(TokenKind.INT)
            self._expect(TokenKind.RPAREN)
            return OpHop(i=int(i_tok.literal), j=int(j_tok.literal), span=sp)
        if name in {"I", "X", "Y", "Z"}:
            # Pauli atom with an optional site, e.g. `Z(0)`. Listed in
            # _OPERATOR_DSL_RESERVED_ATOMS (LISS-0051) so an `Operator`
            # bind's factory-call heuristic never shadows it.
            site = None
            if self._match(TokenKind.LPAREN):
                args: list = []
                if not self._check(TokenKind.RPAREN):
                    args.append(self._op_expression())
                    while self._match(TokenKind.COMMA):
                        args.append(self._op_expression())
                self._expect(TokenKind.RPAREN)
                # A declaration named like an atom is handled by the
                # generic expression path in `_type_first_bind`; this
                # marker is only used for unresolved operator syntax.
                return OpCall(name=name, args=args, span=sp)
            base = OpPauli(kind=name.upper(), site=site, span=sp)
        else:
            if self._match(TokenKind.LPAREN):
                args: list = []
                if not self._check(TokenKind.RPAREN):
                    args.append(self._op_expression())
                    while self._match(TokenKind.COMMA):
                        args.append(self._op_expression())
                self._expect(TokenKind.RPAREN)
                return OpCall(name=name, args=args, span=sp)
            base = OpVar(name=name, span=sp)
            while self._match(TokenKind.DOT):
                field = self._expect(TokenKind.IDENT)
                base = OpAttr(obj=base, name=field.lexeme, span=sp)
            # LISS-0144: allow chained `a[i][j][k][l]`
            while self._match(TokenKind.LBRACKET):
                index = self._op_expression()
                self._expect(TokenKind.RBRACKET)
                base = OpIndexed(base=base, index=index, span=sp)
            return base
        if self._match(TokenKind.LBRACKET):
            index = self._op_expression()
            self._expect(TokenKind.RBRACKET)
            return OpIndexed(base=base, index=index, span=sp)
        return base
    raise self._operator_parse_error(
        f"expected operator expression, got `{tok.lexeme}`", tok.line, tok.col
    )


def _op_expression(self):
    return self._op_implies()

def _op_guard_list(self):
    """LISS-0428: comma-separated `where` conditions (implicit AND),
        matching the equation's own set-builder/subscript convention --
        e.g. $\\min_{i<j:\\,x_ix_j=1}$ separates "$i<j$" and "$x_ix_j=1$"
        with nothing but a comma-shaped juxtaposition, never `&&`. Folds
        into the same `OpBin(op="&&", ...)` shape writing `&&` explicitly
        already produces, so no evaluator change was needed -- only the
        parser gained an alternate spelling for conjunction here."""
    expr = self._op_implies()
    while self._match(TokenKind.COMMA):
        sp = self._span()
        rhs = self._op_implies()
        expr = OpBin(op='&&', lhs=expr, rhs=rhs, span=sp)
    return expr

def _op_implies(self):
    """LISS-0425: `A Implies B` for $\\Rightarrow$, lowest precedence --
        available in both binder bodies (classical `ForAll`/`Min`/`Sigma`
        bodies need it, e.g. `(x[i]*x[j]==1) Implies (C[i][j]==1)`) and
        `where` guards, since both route through this same entry point
        now (`_op_expression`/`_op_guard` are unified)."""
    expr = self._op_guard()
    while self._check(TokenKind.IDENT) and self._peek().lexeme == 'Implies':
        self._advance()
        sp = self._span()
        rhs = self._op_guard()
        expr = OpBin(op='Implies', lhs=expr, rhs=rhs, span=sp)
    return expr

def _op_guard(self):
    """Binder `where`: comparisons with `&&` (higher) and `||` (LISS-0145)."""
    expr = self._op_guard_and()
    while self._match(TokenKind.OR):
        sp = self._span()
        rhs = self._op_guard_and()
        expr = OpBin(op='||', lhs=expr, rhs=rhs, span=sp)
    return expr

def _op_guard_and(self):
    expr = self._op_comparison()
    while self._match(TokenKind.AND):
        sp = self._span()
        rhs = self._op_comparison()
        expr = OpBin(op='&&', lhs=expr, rhs=rhs, span=sp)
    return expr

def _op_comparison(self):
    expr = self._op_sum()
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
        rhs = self._op_sum()
        expr = OpBin(op=op, lhs=expr, rhs=rhs, span=sp)
    return expr

def _op_sum(self):
    expr = self._op_product()
    while True:
        if self._match(TokenKind.PLUS):
            op, sp = ('+', self._span())
        elif self._match(TokenKind.MINUS):
            op, sp = ('-', self._span())
        else:
            break
        rhs = self._op_product()
        expr = OpBin(op=op, lhs=expr, rhs=rhs, span=sp)
    return expr

def _op_product(self):
    expr = self._op_power()
    while self._match(TokenKind.STAR):
        sp = self._span()
        rhs = self._op_power()
        expr = OpBin(op='*', lhs=expr, rhs=rhs, span=sp)
    return expr

def _op_power(self):
    expr = self._op_unary()
    if self._match(TokenKind.CARET):
        sp = self._span()
        tok = self._expect(TokenKind.INT)
        return OpPow(base=expr, exp=int(tok.literal), span=sp)
    return expr

def _op_unary(self):
    if self._match(TokenKind.MINUS):
        sp = self._span()
        inner = self._op_unary()
        return OpBin(op='*', lhs=OpLit(value=-1.0, span=sp), rhs=inner, span=sp)
    return self._op_postfix()

def _op_postfix(self):
    """Apply zero or more postfix operator-DSL suffixes.

        LISS-0069: postfix `†` is dual-accept sugar for `adjoint(…)`.
        """
    expr = self._op_primary()
    while self._match(TokenKind.DAGGER):
        expr = OpCall(name='adjoint', args=[expr], span=expr.span)
    return expr

@staticmethod
def _operator_parse_error(message: str, line: int, col: int) -> ParseError:
    return ParseError(message, line, col)
