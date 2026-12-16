"""Evolution-contract entrypoint during incremental extraction."""

from __future__ import annotations

from ..ast_nodes import BinOp, EvolveExpr, Expr, LitFloat, LitInt, MeasureExpr, Var
from ..dimensions import DIMLESS, Dim
from .context import Ty

from typing import Any

from .context import TypeCheckContext


def check_evolution(
    context: TypeCheckContext, *args: Any, **kwargs: Any
) -> Any:
    """Delegate Evolve/Suzuki checks through the shared checker context."""
    return context._legacy_check_evolution(*args, **kwargs)


def _legacy_check_evolution(self, expr: EvolveExpr) -> Ty:
    if expr.explicit_transform:
        if expr.body is None:
            self.diagnostics.append({'code': 'EVOLVE_REQUIRES_EXPLICIT_TRANSFORM', 'line': expr.span.line, 'col': expr.span.col, 'message': 'Evolve() requires an explicit state-transforming expression'})
            return Ty('State', 'Any', DIMLESS)
        for let in expr.body.lets:
            self.env[let.name] = self._infer(let.expr)
        diagnostic_start = len(self.diagnostics)
        result_ty = self._infer(expr.body.result)
        valid_application = isinstance(expr.body.result, BinOp) and expr.body.result.op == '*' and (self._infer(expr.body.result.lhs).kind == 'Operator') and (self._infer(expr.body.result.rhs).kind == 'State')
        if result_ty.kind != 'State' or not valid_application:
            self.diagnostics[diagnostic_start:] = [diagnostic for diagnostic in self.diagnostics[diagnostic_start:] if diagnostic.get('code') != 'OPERATOR_STATE_APPLICATION_ERROR']
            self.diagnostics.append({'code': 'EVOLVE_REQUIRES_EXPLICIT_TRANSFORM', 'line': expr.body.result.span.line, 'col': expr.body.result.span.col, 'message': 'Evolve() body must end with `Operator * State`'})
        if expr.until_predicate is not None:
            self._check_evolve_until_contract(expr)
        return result_ty if result_ty.kind == 'State' else Ty('State', 'Any', DIMLESS)
    allow_mvp_d3 = expr.hamiltonian is not None and self._expr_is_identity_atom(expr.hamiltonian)
    seed_tys = [self._infer(s) for s in expr.seeds]
    for seed_ty in seed_tys:
        self._check_unsupported_qudit_runtime_ty(seed_ty, expr.span.line, expr.span.col, allow_mvp_d3=allow_mvp_d3)
    if expr.suzuki is not None:
        self._check_suzuki_policy(expr.suzuki)
    if expr.until_predicate is not None:
        self._check_evolve_until_contract(expr)
    if expr.hamiltonian is not None:
        self.diagnostics.append({'code': 'EVOLVE_HAMILTONIAN_SHORTCUT_RETIRED', 'line': expr.span.line, 'col': expr.span.col, 'message': 'the implicit Hamiltonian Evolve form is migration-only; write `exp(-i * H * t / hbar) * psi` inside `Evolve()`'})
        hamiltonian_ty = self._infer(expr.hamiltonian)
        self._check_unsupported_qudit_runtime_ty(hamiltonian_ty, expr.span.line, expr.span.col)
        if expr.duration is not None:
            dt = self._infer(expr.duration)
            if not (dt.dim.matches(Dim(T=1)) or dt.dim.is_dimensionless()):
                self.diagnostics.append({'code': 'DIMENSION_MISMATCH_ERROR', 'line': expr.span.line, 'col': expr.span.col, 'message': f'`evolve … under H for` expects Time / Delta<Time> (or dimensionless angle), got {dt.dim}'})
        return seed_tys[0] if seed_tys else Ty('State', 'Int', DIMLESS)
    if expr.duration is not None:
        dt = self._infer(expr.duration)
        if not (dt.dim.matches(Dim(T=1)) or dt.dim.is_dimensionless()):
            self.diagnostics.append({'code': 'DIMENSION_MISMATCH_ERROR', 'line': expr.span.line, 'col': expr.span.col, 'message': f'`evolve … for` expects Time / Delta<Time> (or dimensionless steps), got {dt.dim}'})
    if expr.body is None:
        return seed_tys[0] if seed_tys else Ty('State', 'Any', DIMLESS)
    for let in expr.body.lets:
        self.env[let.name] = self._infer(let.expr)
    return self._infer(expr.body.result)

def _static_scalar_value(self, expr: Expr) -> float | None:
    """Resolve a classical scalar expression at typecheck time (LISS-0371).

        Covers literals and named classical constants already tracked in
        `self.static_scalars`; any other shape is not a closed value yet
        (mirrors the fail-closed stance of the runtime `_eval_float`
        resolver in `backend/qasm/trotter.py`, but at typecheck time).
        """
    if isinstance(expr, LitInt):
        return float(expr.value)
    if isinstance(expr, LitFloat):
        return float(expr.value)
    if isinstance(expr, Var):
        return self.static_scalars.get(expr.name)
    return None

def _check_suzuki_policy(self, policy) -> None:
    """Validate the static S2/S4 lowering policy accepted by ADR 0084."""
    order_ok = isinstance(policy.order, LitInt) and policy.order.value in {2, 4}
    if not order_ok:
        resolved_order = self._static_scalar_value(policy.order)
        order_ok = resolved_order is not None and int(resolved_order) in {2, 4}
    if not order_ok:
        self.diagnostics.append({'code': 'SUZUKI_ORDER_ERROR', 'line': policy.span.line, 'col': policy.span.col, 'message': 'Suzuki supports order 2 or 4'})
    if policy.steps is not None and policy.tolerance is not None:
        self.diagnostics.append({'code': 'SUZUKI_POLICY_ERROR', 'line': policy.span.line, 'col': policy.span.col, 'message': 'Suzuki `steps` and `tolerance` are mutually exclusive'})
    if policy.steps is None and policy.tolerance is None:
        self.diagnostics.append({'code': 'SUZUKI_POLICY_ERROR', 'line': policy.span.line, 'col': policy.span.col, 'message': 'Suzuki requires either `steps` or `tolerance`'})
    if policy.steps is not None:
        if not isinstance(policy.steps, LitInt) or policy.steps.value <= 0:
            self.diagnostics.append({'code': 'SUZUKI_POLICY_ERROR', 'line': policy.span.line, 'col': policy.span.col, 'message': 'Suzuki `steps` must be a positive integer'})
        if policy.error_mode is not None:
            self.diagnostics.append({'code': 'SUZUKI_POLICY_ERROR', 'line': policy.span.line, 'col': policy.span.col, 'message': 'Suzuki `error` is allowed only with `tolerance`'})
    if policy.tolerance is not None:
        if not isinstance(policy.tolerance, (LitInt, LitFloat)) or policy.tolerance.value <= 0:
            self.diagnostics.append({'code': 'SUZUKI_POLICY_ERROR', 'line': policy.span.line, 'col': policy.span.col, 'message': 'Suzuki `tolerance` must be positive'})
        if policy.error_mode not in {'Bound', 'EmpiricalEstimate'}:
            self.diagnostics.append({'code': 'SUZUKI_POLICY_ERROR', 'line': policy.span.line, 'col': policy.span.col, 'message': 'Suzuki tolerance requires `Bound` or `EmpiricalEstimate`'})

def _check_evolve_until_contract(self, expr: EvolveExpr) -> None:
    """Validate the pure bounded Kernel termination contract."""
    if not (isinstance(expr.max_steps, LitInt) and expr.max_steps.value > 0):
        self.diagnostics.append({'code': 'EVOLVE_UNTIL_BOUND_ERROR', 'line': expr.span.line, 'col': expr.span.col, 'message': 'evolve until requires a positive literal `max` bound'})
    if isinstance(expr.until_predicate, MeasureExpr):
        self.diagnostics.append({'code': 'EVOLVE_UNTIL_EFFECT_ERROR', 'line': expr.until_predicate.span.line, 'col': expr.until_predicate.span.col, 'message': 'evolve until predicates cannot measure or consume RNG'})
    self._infer(expr.until_predicate)
