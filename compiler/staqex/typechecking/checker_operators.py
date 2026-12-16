from __future__ import annotations

from typing import Any
from ..ast_nodes import Call, Expr, IndexDomain, OpExpr, RevDomain, TypeRef
from .context import Ty
from .operators import _check_algebra_call, _check_matrix_element_middle, _check_qft_call, _check_second_quantized_expr, _check_silent_qubit_operator_coercion, _ctor_type_name, _env_has_register_payload, _is_classical_coefficient_expr, _is_host_coefficient_call, _is_qft_call, _looks_like_operator_ast, _operator_algebra_error, _operator_value_kind, _register_set_name
from .operator_domains import _valid_index_domain, _valid_basis_domain, _check_index_endpoint_expr, _check_index_domain_expr, _operator_domain, _operator_domain_payload

class TypeCheckerOperatorsMethods:
    @staticmethod
    def _register_set_name(payload: str) -> str | None:
        """Extract a composite system name without accepting implicit shapes."""
        return _register_set_name(payload)
    @staticmethod
    def _is_qft_call(expr: Call) -> bool:
        return _is_qft_call(expr)
    def _check_qft_call(self, expr: Call, line: int, col: int) -> None:
        return _check_qft_call(self, expr, line, col)
    def _looks_like_operator_ast(self, expr: Expr) -> bool:
        """ADR 0180: untyped bind RHS that should elaborate as Operator."""
        return _looks_like_operator_ast(self, expr)
    def _ctor_type_name(self, expr: Call) -> str | None:
        """Resolve `Name(…)` / `A.B { … }` constructor head to a type path."""
        return _ctor_type_name(self, expr)
    def _is_classical_coefficient_expr(self, expr: Expr) -> bool:
        """Pure classical numeric tree for ADR 0180 coefficient inference."""
        return _is_classical_coefficient_expr(self, expr)
    @staticmethod
    def _valid_index_domain(ref: TypeRef) -> bool:
        return _valid_index_domain(ref)
    @staticmethod
    def _valid_basis_domain(ref: TypeRef) -> bool:
        """ADR 0118: `Basis<N>` with static non-negative integer N."""
        return _valid_basis_domain(ref)
    def _check_index_endpoint_expr(self, expr: OpExpr) -> None:
        """ADR 0117: static additive endpoints only."""
        return _check_index_endpoint_expr(self, expr)
    def _check_index_domain_expr(self, domain: IndexDomain | RevDomain) -> None:
        return _check_index_domain_expr(self, domain)
    @staticmethod
    def _is_host_coefficient_call(expr: Any) -> bool:
        return _is_host_coefficient_call(expr)
    def _operator_value_kind(self, expr: Expr) -> str:
        return _operator_value_kind(self, expr)
    def _operator_domain(self, expr: Expr) -> str | None:
        return _operator_domain(self, expr)
    def _check_algebra_call(self, expr: Call) -> Ty:
        """Validate the first typed operator-algebra forms."""
        return _check_algebra_call(self, expr)
    def _operator_algebra_error(self, expr: Call, message: str) -> None:
        return _operator_algebra_error(self, expr, message)
    def _check_matrix_element_middle(self, expr: Call) -> None:
        """`⟨φ|A|ψ⟩` → `inner(φ, A(ψ))`: middle callee must be Operator-shaped."""
        return _check_matrix_element_middle(self, expr)
    def _check_second_quantized_expr(self, expr: Expr, expected_family: str) -> None:
        return _check_second_quantized_expr(self, expr, expected_family)
    def _operator_domain_payload(self, domain: TypeRef) -> str:
        """Canonical Operator domain payload (LISS-0074 Slice C).

            `QutritRegister<N>` and `QuditRegister<3,N>` share
            `LocalRegister<3,N>` so acting-space checks treat them as
            dimensionally equivalent while remaining nominal at the source.
            """
        return _operator_domain_payload(self, domain)
    def _env_has_register_payload(self, predicate) -> bool:
        return _env_has_register_payload(self, predicate)
    def _check_silent_qubit_operator_coercion(self, ty_ref: TypeRef, line: int, col: int) -> None:
        """Reject Operator<QubitRegister<…>> in a qudit-only register context."""
        return _check_silent_qubit_operator_coercion(self, ty_ref, line, col)
