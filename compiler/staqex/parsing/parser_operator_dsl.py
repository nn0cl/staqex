from __future__ import annotations

from ..ast_nodes import Span, SetComprehension, SetPowerDomain
from .operators import _op_comparison, _op_expression, _op_guard, _op_guard_and, _op_guard_list, _op_implies, _op_postfix, _op_power, _op_product, _op_sum, _op_unary
from .operator_domains import _static_index_endpoint, _static_index_sum, _static_index_primary, _binder_domain, _set_power_domain, _set_comprehension, _op_binder

class ParserOperatorDslMethods:
    def _op_expression(self):
        return _op_expression(self)
    def _op_guard_list(self):
        """LISS-0428: comma-separated `where` conditions (implicit AND),
            matching the equation's own set-builder/subscript convention --
            e.g. $\\min_{i<j:\\,x_ix_j=1}$ separates "$i<j$" and "$x_ix_j=1$"
            with nothing but a comma-shaped juxtaposition, never `&&`. Folds
            into the same `OpBin(op="&&", ...)` shape writing `&&` explicitly
            already produces, so no evaluator change was needed -- only the
            parser gained an alternate spelling for conjunction here."""
        return _op_guard_list(self)
    def _op_implies(self):
        """LISS-0425: `A Implies B` for $\\Rightarrow$, lowest precedence --
            available in both binder bodies (classical `ForAll`/`Min`/`Sigma`
            bodies need it, e.g. `(x[i]*x[j]==1) Implies (C[i][j]==1)`) and
            `where` guards, since both route through this same entry point
            now (`_op_expression`/`_op_guard` are unified)."""
        return _op_implies(self)
    def _op_guard(self):
        """Binder `where`: comparisons with `&&` (higher) and `||` (LISS-0145)."""
        return _op_guard(self)
    def _op_guard_and(self):
        return _op_guard_and(self)
    def _op_comparison(self):
        return _op_comparison(self)
    def _op_sum(self):
        return _op_sum(self)
    def _op_product(self):
        return _op_product(self)
    def _op_power(self):
        return _op_power(self)
    def _op_unary(self):
        return _op_unary(self)
    def _op_postfix(self):
        """Apply zero or more postfix operator-DSL suffixes.

            LISS-0069: postfix `†` is dual-accept sugar for `adjoint(…)`.
            """
        return _op_postfix(self)
    def _static_index_endpoint(self):
        """ADR 0117: literal / name / ± additive endpoint inside Index<a..b>."""
        return _static_index_endpoint(self)
    def _static_index_sum(self):
        return _static_index_sum(self)
    def _static_index_primary(self):
        return _static_index_primary(self)
    def _binder_domain(self):
        """Parse a binder domain: `rev(…)`, a bare range `a..b` (LISS-0423:
            `Index<…>` is retired as a binder-domain spelling -- hard cutover,
            no back-compat alias, matching how `{0,1}^n` is already written
            with no wrapper type), `{0,1}^n`, or a named domain."""
        return _binder_domain(self)
    def _set_power_domain(self) -> SetPowerDomain:
        """`{0,1}^n` as a binder domain (LISS-0420) -- mirrors the
            expression-position parsing added by LISS-0417 (`parser.py`'s
            anticommutator-disambiguation branch), but binder-domain position
            has no anticommutator ambiguity to resolve, so this is a direct,
            self-contained parse."""
        return _set_power_domain(self)
    def _set_comprehension(self, sp: Span) -> SetComprehension:
        """`Set F = { x In D : cond1, cond2, ... }` (LISS-0429). Reuses
            `_binder_domain()` for `D` (so `{0,1}^n` or a bare range both
            work) and `_op_implies()` for each comma-separated condition --
            the Operator-DSL expression grammar, which already supports
            `x[i]` indexing (the general expression grammar does not,
            confirmed during LISS-0424)."""
        return _set_comprehension(self, sp)
    def _op_binder(self, kind: str, sp: Span):
        return _op_binder(self, kind, sp)
