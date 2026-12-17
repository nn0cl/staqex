"""Expression grammar entrypoint during incremental extraction."""

from __future__ import annotations
from ..ast_nodes import BraLit, Call, Expr, KetLit, Span, Var
from ..tokens import Token, TokenKind
from .context import ParseError


def _ket_or_outer(self, ket_tok: Token, span: Span):
    """Alone ket or Slice D `|ψ⟩⟨φ|` → `outer` / matching-label `projector`.

        ADR 0169: identifier-shaped labels in outer/projector Calls desugar to
        ``Var``; numeric/`+`/`-` labels stay ``KetLit``/``BraLit``.
        """
    ket_label = str(ket_tok.literal)
    ket = self._dirac_operand(ket_label, span, kind='ket')
    if not self._check(TokenKind.BRA):
        return ket if isinstance(ket, KetLit) else KetLit(label=ket_label, span=span)
    bra_tok = self._advance()
    bra_label = str(bra_tok.literal)
    bra = self._dirac_operand(bra_label, span, kind='bra')
    if ket_label == bra_label:
        return self._algebra_call('projector', [self._dirac_operand(ket_label, span, kind='ket')], span)
    return self._algebra_call('outer', [ket, bra], span)

def _bra_or_inner(self, bra_tok: Token, span: Span):
    """Alone bra, `⟨φ|ψ⟩` inner, or `⟨φ|A|ψ⟩` → `inner(φ, A(ψ))` (Slices A–C).

        ADR 0169: identifier-shaped labels in ``inner`` Calls desugar to ``Var``.
        """
    bra_label = str(bra_tok.literal)
    bra = self._dirac_operand(bra_label, span, kind='bra')
    if self._check(TokenKind.KET):
        ket_tok = self._advance()
        ket = self._dirac_operand(str(ket_tok.literal), Span(line=ket_tok.line, col=ket_tok.col), kind='ket')
        return self._inner_call(bra, ket, span)
    saved_i, saved_prev = (self.i, self._prev)
    try:
        mid = self._call()
    except ParseError:
        self.i, self._prev = (saved_i, saved_prev)
        return bra if isinstance(bra, BraLit) else BraLit(label=bra_label, span=span)
    if not self._check(TokenKind.KET):
        self.i, self._prev = (saved_i, saved_prev)
        return bra if isinstance(bra, BraLit) else BraLit(label=bra_label, span=span)
    ket_tok = self._advance()
    ket = self._dirac_operand(str(ket_tok.literal), Span(line=ket_tok.line, col=ket_tok.col), kind='ket')
    applied = Call(callee=mid, args=[ket], span=span)
    return self._inner_call(bra, applied, span)

def _take_ket_lit(self) -> KetLit:
    ket_tok = self._advance()
    return KetLit(label=str(ket_tok.literal), span=Span(line=ket_tok.line, col=ket_tok.col))

@staticmethod
def _is_paper_var_label(label: str) -> bool:
    """True when a Dirac interior should be a ``Var`` in paper sugar Calls."""
    if not label or label in {'+', '-'} or label.isdigit():
        return False
    if not (label[0].isalpha() or label[0] == '_'):
        return False
    return all((c.isalnum() or c == '_' for c in label))

def _dirac_operand(self, label: str, span: Span, *, kind: str):
    """Bra/ket operand: paper-var ``Var`` or literal ``BraLit``/``KetLit``."""
    if self._is_paper_var_label(label):
        return Var(name=label, span=span)
    if kind == 'bra':
        return BraLit(label=label, span=span)
    return KetLit(label=label, span=span)

def _inner_call(self, left: Expr, right: Expr, span: Span) -> Call:
    return self._algebra_call('inner', [left, right], span)

def _algebra_call(self, name: str, args: list[Expr], span: Span) -> Call:
    return Call(callee=Var(name=name, span=span), args=args, span=span)

def _comma_expr_items(self, closer: TokenKind) -> list[Expr]:
    items: list[Expr] = []
    if not self._check(closer):
        items.append(self._expression())
        while self._match(TokenKind.COMMA):
            if self._check(closer):
                break
            items.append(self._expression())
    self._expect(closer)
    return items

def _comma_op_expr_items(self, closer: TokenKind) -> list:
    items: list = []
    if not self._check(closer):
        items.append(self._op_expression())
        while self._match(TokenKind.COMMA):
            if self._check(closer):
                break
            items.append(self._op_expression())
    self._expect(closer)
    return items
