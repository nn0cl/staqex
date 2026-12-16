from __future__ import annotations

from ..ast_nodes import Attr, BinOp, Call, EvolveExpr, Expr, ForEachStmt, OpExpr, Pipe, UnitConvert
from .context import Ty
from .calls import _call_effects, _check_call_effects, _legacy_infer_call
from .evolution import _check_evolve_until_contract, _check_suzuki_policy, _legacy_check_evolution, _static_scalar_value
from .inference import _expr_is_identity_atom, _infer, _infer_attr, _infer_operator_value, _infer_pipe, _legacy_infer_expression, _pipe_error, _piped_call, type_of as _type_of
from .units import _infer_unit_convert, _check_mixed_units, _promoted_result_unit, _infer_binop
from .statements import _check_foreach_stmt

class TypeCheckerInferenceMethods:
    @staticmethod
    def _expr_is_identity_atom(expr: Expr) -> bool:
        """Bare Identity atom for Slice B MVP (apply(I) / evolve under I)."""
        return _expr_is_identity_atom(expr)
    def _check_foreach_stmt(self, stmt: ForEachStmt) -> None:
        """Check static bounds and an opaque element-handle body."""
        return _check_foreach_stmt(self, stmt)
    def type_of(self, expr: Expr) -> Ty | None:
        return _type_of(self, expr)
    def _infer(self, expr: Expr) -> Ty:
        return _infer(self, expr)
    def _legacy_infer_expression(self, expr: Expr) -> Ty:
        return _legacy_infer_expression(self, expr)
    def _infer_pipe(self, expr: Pipe) -> Ty:
        """Type-check one left-to-right pipeline application."""
        return _infer_pipe(self, expr)
    @staticmethod
    def _piped_call(lhs: Expr, call: Call) -> Call:
        return _piped_call(lhs, call)
    def _pipe_error(self, expr: Expr, message: str) -> None:
        return _pipe_error(self, expr, message)
    def _call_effects(self, expr: Call) -> frozenset[str]:
        return _call_effects(self, expr)
    def _check_call_effects(self, expr: Call) -> None:
        return _check_call_effects(self, expr)
    def _infer_attr(self, expr: Attr) -> Ty:
        return _infer_attr(self, expr)
    def _infer_unit_convert(self, expr: UnitConvert) -> Ty:
        """ADR 0124/0132/0134: `expr to unit` — scale or affine, same Dim."""
        return _infer_unit_convert(self, expr)
    def _infer_operator_value(self, expr: OpExpr) -> Ty:
        """Infer the physical coefficient dimension of an Operator AST."""
        return _infer_operator_value(self, expr)
    def _infer_binop(self, expr: BinOp) -> Ty:
        return _infer_binop(self, expr)
    def _check_mixed_units(self, left: Ty, right: Ty, expr: BinOp) -> None:
        """ADR 0155: mixed units ok iff they share a canonical family; else error."""
        return _check_mixed_units(self, left, right, expr)
    @staticmethod
    def _promoted_result_unit(left: Ty, right: Ty) -> str | None:
        """ADR 0155 promote + ADR 0186: mixed shared-family → LHS display unit."""
        return _promoted_result_unit(left, right)
    def _legacy_infer_call(self, expr: Call) -> Ty:
        return _legacy_infer_call(self, expr)
    def _legacy_check_evolution(self, expr: EvolveExpr) -> Ty:
        return _legacy_check_evolution(self, expr)
    def _static_scalar_value(self, expr: Expr) -> float | None:
        """Resolve a classical scalar expression at typecheck time (LISS-0371).

            Covers literals and named classical constants already tracked in
            `self.static_scalars`; any other shape is not a closed value yet
            (mirrors the fail-closed stance of the runtime `_eval_float`
            resolver in `backend/qasm/trotter.py`, but at typecheck time).
            """
        return _static_scalar_value(self, expr)
    def _check_suzuki_policy(self, policy) -> None:
        """Validate the static S2/S4 lowering policy accepted by ADR 0084."""
        return _check_suzuki_policy(self, policy)
    def _check_evolve_until_contract(self, expr: EvolveExpr) -> None:
        """Validate the pure bounded Kernel termination contract."""
        return _check_evolve_until_contract(self, expr)
