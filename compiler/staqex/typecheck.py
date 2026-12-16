"""Type checker — Lit-Lift, Type-First decls, dimensional analysis."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .ast_nodes import (
    AssignStmt,
    Attr,
    BinOp,
    BlockExpr,
    Call,
    ClassDecl,
    Coin,
    DiscretizationBridgeDecl,
    CompilationUnit,
    Dirac,
    DynamicQpuStmt,
    EnumDecl,
    EvolveExpr,
    Expr,
    ExprStmt,
    ForEachStmt,
    FunDecl,
    Hole,
    ImplDecl,
    InterfaceDecl,
    IndexDomain,
    Inspect,
    BraLit,
    KetLit,
    KetSumBinder,
    Lambda,
    ListExpr,
    LitBool,
    LitFloat,
    LitInt,
    LitString,
    MeasureExpr,
    Measure,
    NormExpr,
    SetComprehension,
    OpBinder,
    OpCall,
    OpAttr,
    OpIndexed,
    OpLit,
    OpNumber,
    OpExpr,
    OpBin,
    OpVar,
    Pipe,
    ReturnStmt,
    RevDomain,
    SetPowerDomain,
    Snapshot,
    StateBind,
    StructDecl,
    ScientificScopeDecl,
    TensorExpr,
    TupleExpr,
    TypeRef,
    UnaryNot,
    UnitConvert,
    Vacuum,
    Var,
    WhenExpr,
    SuperposeExpr,
)
from .dimensions import (
    DIMLESS,
    ELABORATION_COEFFICIENT_HEADS,
    QUANTITY_CANONICAL_UNIT,
    TYPE_DIMS,
    UNIT_SCALE_TO_CANONICAL,
    UNIT_AFFINE_TO_CANONICAL,
    UNIT_TABLE,
    Dim,
    dim_of_type_name,
    format_dim_mismatch,
    product_payload,
    split_product_payload,
)
from .static_hilbert import MVP_MAX_LOGICAL_QUBITS
from .kernel_literals import (
    RELATIONAL,
    SECOND_QUANTIZED_FAMILIES,
)


from .typechecking.operators import _legacy_check_operator as _operator_check_successor



ARITH = {"+", "-", "*", "/"}
# ADR 0204 / LISS-0399: the only Call forms a Continuous value may ever
# flow into (Decision 1 hard gate) -- field_from_host never takes a
# Continuous arg itself but is listed for clarity; weight/mask/finiteize
# are LISS-0400/0401 surfaces, named here ahead of their own Issues so
# this gate does not need to be revisited when they ship.



from .typechecking.context import Ty
from .typechecking.calls import _call_op_name, TRIG_AND_TRANS, _CONTINUOUS_COMPATIBLE_OPS, _PAULI_ATOM_NAMES
from .typechecking.inference import _payload_for_dim, _promote
@dataclass
class TypedExpr:
    expr: Expr
    ty: Ty




from .typechecking.checker_bindings import TypeCheckerBindingsMethods as _TypeCheckerBindingsMethods
from .typechecking.checker_declarations import TypeCheckerDeclarationsMethods as _TypeCheckerDeclarationsMethods
from .typechecking.checker_inference import TypeCheckerInferenceMethods as _TypeCheckerInferenceMethods
from .typechecking.checker_operators import TypeCheckerOperatorsMethods as _TypeCheckerOperatorsMethods
from .typechecking.checker_unit import TypeCheckerUnitMethods as _TypeCheckerUnitMethods

class TypeChecker(_TypeCheckerBindingsMethods, _TypeCheckerDeclarationsMethods, _TypeCheckerInferenceMethods, _TypeCheckerOperatorsMethods, _TypeCheckerUnitMethods):
    _EFFECTS = frozenset({"Measure", "Snapshot", "Inspect", "Host", "Uncompute"})

    def __init__(self) -> None:
        self.env: dict[str, Ty] = {}
        self.diagnostics: list[dict] = []
        self.typed: dict[int, Ty] = {}  # id(expr) → ty
        self.class_meta: dict[str, ClassDecl] = {}
        self.struct_meta: dict[str, StructDecl] = {}
        # short + qualified enum name → variant list (LISS-0304 exhaustive when)
        self.enum_variants: dict[str, list[str]] = {}
        self.fun_returns: dict[str, tuple[FunDecl, Ty]] = {}
        self._in_class: str | None = None  # qualified/simple name while checking methods
        self.semantic_values: dict[str, int] = {}
        self.fun_effects: dict[str, frozenset[str]] = {}
        self._current_effects: frozenset[str] = frozenset()
        self.interface_names: set[str] = set()
        self.system_registers: dict[str, tuple[tuple[str, int], ...]] = {}
        self._active_register_set: str | None = None
        self.has_entry_main: bool = False
        self.float_arrays: dict[str, tuple[int, ...]] = {}  # name → shape (LISS-0143/0144)
        self.bool_arrays: dict[str, tuple[int, ...]] = {}  # name → shape (LISS-0432)
        self._binder_depth: int = 0
        # name → value for classical scalar binds resolvable at typecheck time
        # (LISS-0371); mirrors the runtime `scalars` dict trotter.py builds,
        # but populated statically so checks like `_check_suzuki_policy` can
        # accept a named constant, not just a bare literal.
        self.static_scalars: dict[str, float] = {}



    _SEMANTIC_CARRIERS = {
        "Dimension",
        "Index",
        "Basis",
        "Bit",
        "EnergyLevel",
        "SpinProjection",
        "ShotCount",
        "IterationCount",
        "Count",
        "Nat",
    }
    _SECOND_QUANTIZED_FAMILIES = SECOND_QUANTIZED_FAMILIES




























    _legacy_check_operator = _operator_check_successor

    @staticmethod
    def _operator_index_type() -> Ty:
        return _operator_index_type()

























































# Compatibility aliases keep existing callers stable while each typechecking
# family moves in its own bounded slice. Assignment avoids duplicate method
# definitions in the public facade.
TypeChecker._check_operator_expr = TypeChecker._legacy_check_operator
TypeChecker._infer_inner = TypeChecker._legacy_infer_expression
TypeChecker._infer_call = TypeChecker._legacy_infer_call
TypeChecker._infer_evolve = TypeChecker._legacy_check_evolution
TypeChecker._check_function_body = TypeChecker._legacy_check_declaration








def assert_expr_is_state(checker: TypeChecker, expr: Expr) -> bool:
    """Helper for harness assertTypeIsState against typed AST."""
    ty = checker.type_of(expr) or checker._infer(expr)
    return ty.kind == "State"


def lit_lift_demo(value: Any) -> Ty:
    if isinstance(value, bool):
        return Ty("State", "Bool", DIMLESS)
    if isinstance(value, int):
        return Ty("State", "Int", DIMLESS)
    if isinstance(value, float):
        return Ty("State", "Float", DIMLESS)
    if isinstance(value, str):
        return Ty("State", "String", DIMLESS)
    return Ty("State", "Any", DIMLESS)

from .typechecking.calls import _call_effects, _check_call_effects, _legacy_infer_call
from .typechecking.declarations import _check_assign_stmt, _check_duplicate_declarations, _check_external_member_access, _check_impl_contract, _check_method_assigns, _effect_context, _is_duplicate_declaration, _legacy_check_declaration, _member_visibility, check_access_bounds as _check_access_bounds
from .typechecking.dimensions import _assert_is_state, _check_assign, _check_ket_bra_local_dimension, _check_payload_assign, _check_semantic_assignment, _check_unsupported_qudit_runtime_ty, _check_when_enum_exhaustive, _expr_is_enum_variant, _is_static_shape_ref, _local_dim_of_state_carrier, _local_dimension_type_error, _payload_dim_from_ref, _positive_type_level_int, _semantic_ty_from_ref, _ty_from_ref, _ty_is_deferred_qudit_operator, _ty_is_deferred_qudit_state, _ty_is_mvp_d3_state, _type_ref_from_ty, _unsupported_local_dimension_error, _validate_local_dimension_surface
from .typechecking.array_bindings import _bind_product_components, _try_desugar_omitted_bind, _commit_omitted_bind, _fill_bind_ty, _check_float_array_bind, _check_bool_array_bind, _check_float_partial_bind, _validate_float_tensor_literal, _peel_indexed, _require_full_rank_coeff
from .typechecking.evolution import _check_evolve_until_contract, _check_suzuki_policy, _legacy_check_evolution, _static_scalar_value
from .typechecking.inference import _expr_is_identity_atom, _infer, _infer_attr, _infer_operator_value, _infer_pipe, _legacy_infer_expression, _pipe_error, _piped_call, type_of as _type_of
from .typechecking.units import _infer_unit_convert, _check_mixed_units, _promoted_result_unit, _infer_binop
from .typechecking.operators import _operator_index_type, _check_algebra_call, _check_matrix_element_middle, _check_qft_call, _check_second_quantized_expr, _check_silent_qubit_operator_coercion, _ctor_type_name, _env_has_register_payload, _is_classical_coefficient_expr, _is_host_coefficient_call, _is_qft_call, _looks_like_operator_ast, _operator_algebra_error, _operator_value_kind, _register_set_name
from .typechecking.operator_domains import _valid_index_domain, _valid_basis_domain, _check_index_endpoint_expr, _check_index_domain_expr, _operator_domain, _operator_domain_payload
from .typechecking.statements import _check_foreach_stmt
