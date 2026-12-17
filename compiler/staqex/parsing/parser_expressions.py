from __future__ import annotations

from ..ast_nodes import Call, EvolveBody, EvolveExpr, Expr, KetLit, Span, SuzukiPolicy, WhenExpr, SuperposeExpr
from ..tokens import Token, TokenKind
from .expressions import _call, _call_arg, _comparison, _expression, _factor, _implies, _legacy_parse_expression, _logical_and, _logical_or, _pipe, _power, _tensor, _term, _unary, _when_expr
from .dirac import _ket_or_outer, _bra_or_inner, _take_ket_lit, _is_paper_var_label, _dirac_operand, _inner_call, _algebra_call, _comma_expr_items, _comma_op_expr_items
from .evolution import _superpose_expr, _evolve_expr, _evolve_bounded_body, _evolve_explicit_block, _evolve_hamiltonian_block, _render_seeds_hint, _suzuki_policy, _evolve_body

class ParserExpressionsMethods:
    def _expression(self):
        return _expression(self)
    def _pipe(self):
        return _pipe(self)
    def _implies(self):
        """LISS-0425: `A Implies B` for $\\Rightarrow$ -- lower precedence
            than `&&`/`||` (matching logical implication's usual binding
            looser than conjunction/disjunction). `->`/`=>` were both already
            taken (function return types/lambdas; match arms, ADR 0197/
            LISS-0382) so `Implies` follows this project's own convention of
            a capitalized English name for a blackboard symbol (`Sigma`,
            `Pi`, `In`), a contextual keyword like `Sigma`/`Pi` rather than a
            new reserved token."""
        return _implies(self)
    def _logical_or(self):
        """ADR 0196: general-expression `||` -- total pushforward, distinct
            from the Operator-DSL's own `_op_guard` binder-guard `||`. LISS-0426:
            suppressed while inside an unclosed `||...||` norm expression, so
            its own closing delimiter isn't consumed as a binary operator."""
        return _logical_or(self)
    def _logical_and(self):
        """ADR 0196: general-expression `&&` -- total pushforward, distinct
            from the Operator-DSL's own `_op_guard_and` binder-guard `&&`."""
        return _logical_and(self)
    def _comparison(self):
        return _comparison(self)
    def _term(self):
        return _term(self)
    def _factor(self):
        return _factor(self)
    def _tensor(self):
        return _tensor(self)
    def _unary(self):
        return _unary(self)
    def _power(self):
        """Classical `^` (LISS-0415), right-associative:
            `2.0 ^ 3.0 ^ 2.0` == `2.0 ^ (3.0 ^ 2.0)`. Distinct from the
            Operator-DSL's own `^`/`OpPow` (`_op_power`, integer-only matrix
            power) -- this is plain numeric exponentiation, reusing the
            existing `BinOp` AST node rather than a new one."""
        return _power(self)
    def _call(self):
        return _call(self)
    def _legacy_parse_expression(self):
        return _legacy_parse_expression(self)
    def _call_arg(self):
        """Call argument: expression or partial hole `_` (ADR 0123)."""
        return _call_arg(self)
    def _when_expr(self, sp: Span) -> WhenExpr:
        return _when_expr(self, sp)
    def _superpose_expr(self, sp: Span) -> SuperposeExpr:
        """LISS-0320: `superpose (control) { pat -> expr, … }`.

            Structurally mirrors `_when_expr`; produces a distinct
            `SuperposeExpr`/`SuperposeArm` so this is never confused with
            `mix`/`WhenExpr` downstream. Coherent amplitude/phase execution is a
            separate, later slice — this method only builds the AST node.
            """
        return _superpose_expr(self, sp)
    def _evolve_expr(self, sp: Span) -> EvolveExpr:
        return _evolve_expr(self, sp)
    def _evolve_explicit_block(self, sp: Span) -> EvolveExpr:
        """Parse explicit transform, optionally with bounded `until`."""
        return _evolve_explicit_block(self, sp)
    def _evolve_bounded_body(self) -> tuple[EvolveBody, Expr | None, Expr | None]:
        return _evolve_bounded_body(self)
    def _evolve_hamiltonian_block(self, sp: Span) -> EvolveExpr:
        """`evolve { psi under H for t [using Suzuki(...)] [until pred
            [max N]] }.run()` (LISS-0414). Produces the identical `EvolveExpr`
            shape the old bare `evolve psi under H for t` form did -- this is
            a surface-syntax-only change, no new AST/semantics."""
        return _evolve_hamiltonian_block(self, sp)
    def _render_seeds_hint(self, seeds: list) -> str:
        """Best-effort source-like rendering of already-parsed seed
            expressions, for the LISS-0414 migration error message only --
            not a general pretty-printer."""
        return _render_seeds_hint(self, seeds)
    def _suzuki_policy(self) -> SuzukiPolicy | None:
        return _suzuki_policy(self)
    def _evolve_body(self) -> EvolveBody:
        return _evolve_body(self)
    def _ket_or_outer(self, ket_tok: Token, span: Span):
        """Alone ket or Slice D `|ψ⟩⟨φ|` → `outer` / matching-label `projector`.

            ADR 0169: identifier-shaped labels in outer/projector Calls desugar to
            ``Var``; numeric/`+`/`-` labels stay ``KetLit``/``BraLit``.
            """
        return _ket_or_outer(self, ket_tok, span)
    def _bra_or_inner(self, bra_tok: Token, span: Span):
        """Alone bra, `⟨φ|ψ⟩` inner, or `⟨φ|A|ψ⟩` → `inner(φ, A(ψ))` (Slices A–C).

            ADR 0169: identifier-shaped labels in ``inner`` Calls desugar to ``Var``.
            """
        return _bra_or_inner(self, bra_tok, span)
    def _take_ket_lit(self) -> KetLit:
        return _take_ket_lit(self)
    @staticmethod
    def _is_paper_var_label(label: str) -> bool:
        """True when a Dirac interior should be a ``Var`` in paper sugar Calls."""
        return _is_paper_var_label(label)
    def _dirac_operand(self, label: str, span: Span, *, kind: str):
        """Bra/ket operand: paper-var ``Var`` or literal ``BraLit``/``KetLit``."""
        return _dirac_operand(self, label, span, kind=kind)
    def _inner_call(self, left: Expr, right: Expr, span: Span) -> Call:
        return _inner_call(self, left, right, span)
    def _algebra_call(self, name: str, args: list[Expr], span: Span) -> Call:
        return _algebra_call(self, name, args, span)
    def _comma_expr_items(self, closer: TokenKind) -> list[Expr]:
        return _comma_expr_items(self, closer)
    def _comma_op_expr_items(self, closer: TokenKind) -> list:
        return _comma_op_expr_items(self, closer)
