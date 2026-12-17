"""Lowering dispatch."""

from __future__ import annotations
from dataclasses import dataclass
import re
from ....ast_nodes import (
    Attr,
    BinOp,
    Call,
    Coin,
    CompilationUnit,
    Dirac,
    EvolveExpr,
    Expr,
    ExprStmt,
    ForEachStmt,
    FunDecl,
    KetLit,
    LitFloat,
    LitInt,
    Measure,
    OpExpr,
    StateBind,
    Span,
    SuzukiPolicy,
    TupleExpr,
    TypeRef,
    UnitConvert,
    Var,
    WhenExpr,
)
from ....ast_nodes import OpBin, OpBinder
from ....ir.dag import Dag, lower_source_ast
from ....second_quantization import SecondQuantizationMappingError, resolve_mapping_expr
from ....finite_binder import lower_finite_binder_operators
from ..circuit import Circuit, Gate
from ..trotter import (
    TrotterError,
    compile_hamiltonian,
    eval_time_expr,
    suzuki_gates,
    resolve_suzuki_order,
    resolve_suzuki_steps,
)
from ....static_hilbert import MVP_MAX_LOGICAL_QUBITS
from ....kernel_literals import SECOND_QUANTIZED_FAMILIES as _SECOND_QUANTIZED_FAMILIES
from ....scientific_semantic.limits import (
    MIXTURE_PROJECTION_REJECTION_CODE,
    MIXTURE_PROJECTION_REJECTION_REASON,
)
from .static_environment import _static_environment
from .register_expansion import _expand_registers
from .capabilities import (
    QASM_TROTTER_STEPS_REQUIRED,
    QASM_FUNCTION_CALL_UNSUPPORTED,
    _QASM_FUNCTION_CALL_UNSUPPORTED_MESSAGE,
    QASM_ROTATION_ANGLE_UNRESOLVED,
    QASM_EVOLVE_UNTIL_UNSUPPORTED,
    _QASM_EVOLVE_UNTIL_UNSUPPORTED_MESSAGE,
    EVOLUTION_TARGET_UNSUPPORTED,
    EVOLUTION_MAPPING_MISSING,
    EVOLUTION_BUDGET_EXCEEDED,
    EVOLUTION_LIMIT_REALIZATION_PENDING,
    _EVOLUTION_TARGET_UNSUPPORTED_MESSAGE,
    EvolutionTargetProfile,
    UNSUPPORTED_LOCAL_DIMENSION,
    _UNSUPPORTED_LOCAL_DIMENSION_MESSAGE,
    _QUDIT_TYPE_NAMES,
)
from .target_checks import (
    _type_ref_mentions_qudit,
    qudit_capability_reject,
    explicit_evolution_capability_reject,
)
from .formal_limits import (
    formal_limit_capability_reject,
    _limit_source_for_bind,
    _realize_call_for_bind,
    _profile_from_realize,
    _limit_formula_parts,
    _lower_formal_limit,
)
from .ast_circuit import _from_ast_patterns
from .evolution_circuit import (
    _lower_explicit_evolve,
    _explicit_target_rejection,
    _find_operator_binder,
    _generic_explicit_provenance,
    _explicit_provenance,
    _lower_evolve_under,
)
from .allocation import (
    register_resource_budget_reject,
    _rejected_target_circuit,
    _rejected_resource_budget_circuit,
)
from .gate_patterns import (
    _static_register_size,
    _foreach_apply_call,
    _dirac_bit,
    _unitary_gate_name,
    _rotation_angle,
)
from .dag_circuit import _from_dag, _reject_mixture_projection


def lower_unit_to_circuit(
    unit: CompilationUnit,
    *,
    target_profile: EvolutionTargetProfile | None = None,
) -> Circuit:
    """Prefer structural AST patterns; else DAG-driven heuristic."""
    rejected = qudit_capability_reject(unit)
    if rejected is not None:
        return rejected
    rejected = formal_limit_capability_reject(unit, target_profile)
    if rejected is not None:
        return rejected
    rejected = explicit_evolution_capability_reject(unit, target_profile)
    if rejected is not None:
        return rejected
    rejected = register_resource_budget_reject(unit, target_profile)
    if rejected is not None:
        return rejected
    circ = _from_ast_patterns(unit, target_profile=target_profile)
    if circ is not None:
        return circ
    dag = lower_source_ast(unit)
    return _from_dag(dag)
