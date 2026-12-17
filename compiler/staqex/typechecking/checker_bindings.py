from __future__ import annotations

from typing import Any
from ..ast_nodes import Expr, OpExpr, StateBind, TypeRef, WhenExpr
from ..dimensions import Dim, format_dim_mismatch
from .context import Ty
from .dimensions import _assert_is_state, _check_assign, _check_ket_bra_local_dimension, _check_payload_assign, _check_semantic_assignment, _check_unsupported_qudit_runtime_ty, _check_when_enum_exhaustive, _expr_is_enum_variant, _is_static_shape_ref, _local_dim_of_state_carrier, _local_dimension_type_error, _payload_dim_from_ref, _positive_type_level_int, _semantic_ty_from_ref, _ty_from_ref, _ty_is_deferred_qudit_operator, _ty_is_deferred_qudit_state, _ty_is_mvp_d3_state, _type_ref_from_ty, _unsupported_local_dimension_error, _validate_local_dimension_surface
from .array_bindings import _bind_product_components, _try_desugar_omitted_bind, _commit_omitted_bind, _fill_bind_ty, _check_float_array_bind, _check_bool_array_bind, _check_float_partial_bind, _validate_float_tensor_literal, _peel_indexed, _require_full_rank_coeff

class TypeCheckerBindingsMethods:
    @staticmethod
    def _is_static_shape_ref(ref: TypeRef) -> bool:
        """Recognize the Phase 2 type-level positive integer shape."""
        return _is_static_shape_ref(ref)
    def _local_dimension_type_error(self, line: int, col: int, message: str) -> None:
        return _local_dimension_type_error(self, line, col, message)
    def _unsupported_local_dimension_error(self, line: int, col: int, message: str) -> None:
        return _unsupported_local_dimension_error(self, line, col, message)
    @staticmethod
    def _ty_is_mvp_d3_state(ty: Ty) -> bool:
        """LISS-0112 Slice A: single-site D=3 carriers eligible for measure SV."""
        return _ty_is_mvp_d3_state(ty)
    @staticmethod
    def _ty_is_deferred_qudit_state(ty: Ty) -> bool:
        """Single-site qudit State still blocked from Kernel SV (except MVP D=3)."""
        return _ty_is_deferred_qudit_state(ty)
    @staticmethod
    def _ty_is_deferred_qudit_operator(ty: Ty) -> bool:
        return _ty_is_deferred_qudit_operator(ty)
    def _check_unsupported_qudit_runtime_ty(self, ty: Ty, line: int, col: int, *, allow_mvp_d3: bool=False) -> None:
        """Fail closed on qudit SV entry points (LISS-0074 D / LISS-0112 A–B)."""
        return _check_unsupported_qudit_runtime_ty(self, ty, line, col, allow_mvp_d3=allow_mvp_d3)
    @staticmethod
    def _positive_type_level_int(ref: TypeRef) -> int | None:
        return _positive_type_level_int(ref)
    def _validate_local_dimension_surface(self, ref: TypeRef, line: int, col: int) -> None:
        """LISS-0074 Slice A: nominal qutrit/qudit shapes (not Int aliases)."""
        return _validate_local_dimension_surface(self, ref, line, col)
    def _local_dim_of_state_carrier(self, ref: TypeRef) -> int | None:
        """Return D for `State<Qubit|Qutrit|Qudit<D>>`, else None."""
        return _local_dim_of_state_carrier(self, ref)
    def _check_ket_bra_local_dimension(self, ty_ref: TypeRef, expr: Expr, line: int, col: int) -> None:
        """LISS-0074 Slice B: numeric ket/bra labels must satisfy 0 ≤ k < D."""
        return _check_ket_bra_local_dimension(self, ty_ref, expr, line, col)
    def _bind_product_components(self, stmt: StateBind) -> bool:
        """Split product/tensor into per-coordinate types. Returns True if handled."""
        return _bind_product_components(self, stmt)
    def _check_assign(self, declared: Ty, inferred: Ty, line: int, col: int) -> None:
        return _check_assign(self, declared, inferred, line, col)
    def _check_payload_assign(self, declared: Ty, inferred: Ty, line: int, col: int) -> None:
        return _check_payload_assign(self, declared, inferred, line, col)
    def _try_desugar_omitted_bind(self, stmt: StateBind) -> bool:
        """Fill omitted `ty` + env for unique ADR 0180 elaborations.

            Returns True when the bind was fully handled (caller should `continue`).
            """
        return _try_desugar_omitted_bind(self, stmt)
    def _commit_omitted_bind(self, stmt: StateBind, type_ref: TypeRef, env_ty: Ty) -> None:
        """Write desugared TypeRef onto the AST and bind names in env."""
        return _commit_omitted_bind(self, stmt, type_ref, env_ty)
    @staticmethod
    def _fill_bind_ty(stmt: StateBind, ty: TypeRef) -> None:
        """ADR 0180 Decision §3: write omitted type onto the AST bind."""
        return _fill_bind_ty(stmt, ty)
    @staticmethod
    def _type_ref_from_ty(ty: Ty) -> TypeRef | None:
        """Map a unique elaboration Ty back to a surface TypeRef for desugar."""
        return _type_ref_from_ty(ty)
    def _check_float_array_bind(self, stmt: StateBind) -> None:
        """LISS-0143/0144: validate `Float[N]… name = […]` and register shape."""
        return _check_float_array_bind(self, stmt)
    def _check_bool_array_bind(self, stmt: StateBind) -> None:
        """LISS-0432: `Bool[N]… name = host("…")` -- a Host-bound Bool
            coefficient array (e.g. the confirmed S02 step 2 design's
            `Bool[8][8] C = host("pairwise_compatible")`). Deliberately
            narrower than `_check_float_array_bind`: only the `host("…")` RHS
            is supported (no literal Bool-tensor list, no static partial
            index) since no confirmed design needs either yet -- adding them
            speculatively would be unused surface, not a real requirement."""
        return _check_bool_array_bind(self, stmt)
    def _check_float_partial_bind(self, stmt: StateBind, declared_shape: tuple[int, ...]) -> bool:
        """ADR 0118: `Float[M…] row = h[i]` with static literal indices."""
        return _check_float_partial_bind(self, stmt, declared_shape)
    def _validate_float_tensor_literal(self, expr: Any, shape: tuple[int, ...], *, depth: int) -> dict | None:
        """Recursively check nested ListExpr against remaining shape axes."""
        return _validate_float_tensor_literal(self, expr, shape, depth=depth)
    @staticmethod
    def _peel_indexed(expr: OpExpr) -> tuple[OpExpr, list[OpExpr]]:
        return _peel_indexed(expr)
    def _require_full_rank_coeff(self, expr: OpExpr) -> None:
        """Reject partial `h[p]` when `h` is an ND Float tensor (LISS-0144)."""
        return _require_full_rank_coeff(self, expr)
    def _ty_from_ref(self, ref: TypeRef) -> Ty:
        return _ty_from_ref(self, ref)
    def _check_when_enum_exhaustive(self, expr: WhenExpr, ctrl_ty: Ty) -> None:
        """Hard-fail incomplete closed-enum `mix` without `else` (LISS-0304)."""
        return _check_when_enum_exhaustive(self, expr, ctrl_ty)
    def _semantic_ty_from_ref(self, ref: TypeRef) -> Ty:
        """Build a meaning-bearing discrete type without lowering it to Int."""
        return _semantic_ty_from_ref(self, ref)
    def _check_semantic_assignment(self, declared: Ty, inferred: Ty, expr: Expr, line: int, col: int) -> None:
        """Check explicit carrier boundaries before any indexed syntax exists."""
        return _check_semantic_assignment(self, declared, inferred, expr, line, col)
    def _payload_dim_from_ref(self, ref: TypeRef) -> tuple[str, Dim]:
        return _payload_dim_from_ref(self, ref)
    def _assert_is_state(self, ty: Ty, line: int, col: int, what: str) -> None:
        return _assert_is_state(self, ty, line, col, what)
    def _expr_is_enum_variant(self, expr: Expr, enum_name: str, enum_names: set[str]) -> bool:
        return _expr_is_enum_variant(self, expr, enum_name, enum_names)
    def _dim_error(self, line: int, col: int, left: Dim, right: Dim, op: str) -> None:
        self.diagnostics.append(
            {
                "code": "DIMENSION_MISMATCH_ERROR",
                "line": line,
                "col": col,
                "message": format_dim_mismatch(left, right, op),
            }
        )
