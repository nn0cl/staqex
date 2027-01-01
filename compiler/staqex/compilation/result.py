"""Compilation result."""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any, Mapping
from ..ast_nodes import CompilationUnit, ScientificScopeContract
from ..finite_binder import IDENTITY_ACTING_SPACE_UNDETERMINED
from ..workflow_surface import WorkflowContract
from ..continuous_lowering import GridHamiltonian
from ..discretization import DiscretizationBridge, DiscretizationContract
from ..mixed_state import MixedStateContract
from ..measurement import POVMContract
from ..physics_ir import PhysicsModule
from ..h1_authoring import H1StateTransformPlan
from ..quantum_semantic_ir import QuantumSemanticModule
from ..typecheck import TypeChecker
from ..algorithm_plan_ir import AlgorithmPlanModule
from ..scientific_semantic_ir import (
    ScientificSemanticIR,
    SemanticInspectionResult,
    SemanticRejection,
)


HARD_CODES = {
    "FORBIDDEN_KEYWORD",
    "RESERVED_NAME_PREFIX",
    "RETIRED_KEYWORD",
    "RETIRED_OPERATOR_INDEX_SYNTAX",
    "BINDER_DOMAIN_INDEX_RETIRED",
    "EARLY_COLLAPSE_ERROR",
    "NESTED_WHEN_ERROR",
    "INTERFER_INDEPENDENT_STATE_ERROR",
    "INTERFER_PHASE_OPERAND_ERROR",
    "PATH_PHASE_CONSUMER_ERROR",
    "EXPECT_CLASSICAL_ONLY_ERROR",
    "TYPE_MISMATCH",
    "COIN_IN_EVOLVE_ERROR",
    "NON_UNITARY_TRANSFORM_ERROR",
    "PREDICATE_PROJECTOR_ERROR",
    # LISS-0436: Evolve `times N { block }` block must be built only from
    # State arithmetic/tensor-products and already-verified primitives.
    "EVOLVE_BLOCK_OPAQUE_TRANSFORM",
    "EVOLVE_REQUIRES_EXPLICIT_TRANSFORM",
    "OPERATOR_EXP_DOMAIN_ERROR",
    "OPERATOR_STATE_APPLICATION_ERROR",
    "EVOLUTION_DIMENSION_ERROR",
    "EVOLUTION_REALIZATION_REQUIRED",
    "CANNOT_MEASURE_CLASSICAL_VALUE_ERROR",
    "COEFFICIENT_IN_QUANTUM_POSITION",
    "PARSE_ERROR",
    "LEX_ERROR",
    "TYPE_NOT_STATE",
    "DIMENSION_MISMATCH_ERROR",
    "LOCAL_DIMENSION_TYPE_ERROR",
    "UNSUPPORTED_LOCAL_DIMENSION",
    "TOPLEVEL_EXECUTION_ERROR",
    "PRODUCT_BIND_ERROR",
    "PRODUCT_ARITY_ERROR",
    "PRODUCT_TYPE_MISMATCH",
    "MODULE_NOT_FOUND_ERROR",
    "MODULE_CYCLE_ERROR",
    "IMMUTABLE_ASSIGNMENT_ERROR",
    "ENUM_TYPE_MISMATCH",
    "WHEN_NONEXHAUSTIVE",
    "ACCESS_CONTROL_VIOLATION_ERROR",
    "PRIVATE_ACCESS_VIOLATION_ERROR",
    "MODULE_PRIVATE_ACCESS_ERROR",
    "MAIN_RETURN_ERROR",
    "RETURN_NOT_TERMINAL",
    "MISSING_RETURN_STATEMENT",
    "INIT_RETURN_ERROR",
    "LEXICAL_SCOPE_ERROR",
    "DUPLICATE_DECLARATION",
    "PACKAGE_NOT_EXPORTED_ERROR",
    "MAIN_RETURN_TYPE_ERROR",
    "MISSING_RETURN_TYPE",
    "MAIN_RESULT_ERROR",
    "RETURN_TYPE_MISMATCH",
    "MISSING_RETURN_VALUE",
    "MEASURE_IN_FUNCTION_ERROR",
    "SNAPSHOT_IN_FUNCTION_ERROR",
    "HOST_TYPE_IN_KERNEL_ERROR",
    "UNSUPPORTED_QPEX_VERSION",
    "FOR_EACH_DYNAMIC_BOUND_ERROR",
    "FOR_EACH_MEASURE_ERROR",
    "QPU_CLASSICAL_CONTROL_ERROR",
    "PARAMETER_CONTROL_ERROR",
    "PARAMETER_TYPE_ERROR",
    "STATIC_REGISTER_TYPE_ERROR",
    "STATIC_HILBERT_SURFACE_ERROR",
    "STATIC_HILBERT_RESOURCE_ERROR",
    "QFT_REGISTER_TYPE_ERROR",
    "QFT_RESOURCE_ERROR",
    "EVOLVE_UNTIL_BOUND_ERROR",
    "EVOLVE_UNTIL_EFFECT_ERROR",
    "EVOLVE_UNTIL_MAX_STEPS_ERROR",
    "PIPE_EFFECT_ERROR",
    "PIPE_CALLABLE_ERROR",
    "PIPE_TYPE_ERROR",
    "EFFECT_DECLARATION_ERROR",
    "EFFECT_VIOLATION_ERROR",
    "EFFECT_MEASURE_RETURN_ERROR",
    "IMPL_COHERENCE_ERROR",
    "IMPL_VISIBILITY_ERROR",
    "SYSTEM_EXPRESSION_ERROR",
    "SUZUKI_ORDER_ERROR",
    "SUZUKI_POLICY_ERROR",
    "DYNAMIC_CAPABILITY_REQUIRED_ERROR",
    "DYNAMIC_UNSUPPORTED_FEATURE_ERROR",
    "SEMANTIC_CARRIER_MISMATCH_ERROR",
    "PHASE_TYPE_VISIBILITY_ERROR",
    "SEMANTIC_CARRIER_OPERATION_ERROR",
    "BINDER_RESOURCE_ERROR",
    "MATHEMATICAL_BINDER_EFFECT_ERROR",
    "BINDER_DOMAIN_ERROR",
    "BINDER_INDEX_OUT_OF_BOUNDS",
    "BINDER_LOWERING_UNSUPPORTED",
    "BINDER_GUARD_UNSUPPORTED",
    "BINDER_GUARD_TYPE_ERROR",
    "BINDER_GUARD_SCOPE_ERROR",
    IDENTITY_ACTING_SPACE_UNDETERMINED,
    "OPERATOR_ALGEBRA_TYPE_ERROR",
    "OPERATOR_DOMAIN_ERROR",
    "SECOND_QUANTIZATION_TYPE_ERROR",
    "FERMION_MAPPING_REQUIRED_ERROR",
    "SECOND_QUANTIZATION_MAPPING_UNSUPPORTED",
    "PHASE_SCOPE_DEPENDENCY_ERROR",
    "PHASE_SCOPE_CYCLE_ERROR",
    "PHASE_SCOPE_DIRECTION_ERROR",
    "PHASE_SCOPE_REFERENCE_ERROR",
    "WORKFLOW_SURFACE_ERROR",
    "DISCRETIZATION_REQUIRED_ERROR",
    "DISCRETIZATION_CONTRACT_ERROR",
    "DISCRETIZATION_BRIDGE_ERROR",
    "DISCRETIZATION_LOWERING_ERROR",
    "MIXED_STATE_TYPE_ERROR",
    "MALFORMED_DENSITY_STATE",
    "INCOMPLETE_KRAUS_CHANNEL",
    "INVALID_LINDBLAD_JUMP_SET",
    "LINDBLAD_JUMP_DIMENSION_ERROR",
    "SYMBOLIC_JUMP_LOWERING_REQUIRED",
    "POVM_DOMAIN_MISMATCH",
    "INVALID_POVM_EFFECT",
    "INCOMPLETE_POVM",
    "MID_CIRCUIT_MEASUREMENT_REQUIRES_DYNAMIC_LANE",
    "OBSERVATION_UNSUPPORTED",
    # LISS-0114 Slice A: linear-use diagnostics hard-fail the compile.
    "LINEAR_DUPLICATE_USE",
    "LINEAR_IMPLICIT_DISCARD",
    "UNCOMPUTE_WITNESS_MISSING",
    # LISS-0200: was hard only in run.py; now single source of truth.
    "CONFIG_HARVEST_COLLISION_ERROR",
    "BASIS_MISMATCH_ERROR",
    "TARGET_CAPABILITY_REJECT",
    "NON_HERMITIAN_OPERATOR_ERROR",
    "H1_MEASURE_NOT_TERMINAL",
    # LISS-0381 / ADR 0193: malformed `dynamic qpu within …` timing clause.
    "DYNAMIC_TIMING_INTENT_MALFORMED",
}


# Backward-compatible alias (older docs / local patches).
_HARD_CODES = HARD_CODES


_LOCAL_QSEM_ADVISORY_CODES = frozenset(
    {
        "QSEM_FINITE_EVIDENCE_MISSING",
        "QSEM_APPROXIMATION_OBLIGATION_MISSING",
    }
)


_POVM_REJECTION_CODES = frozenset(
    {
        "POVM_DOMAIN_MISMATCH",
        "INVALID_POVM_EFFECT",
        "INCOMPLETE_POVM",
    }
)


@dataclass
class CompileResult:
    unit: CompilationUnit | None
    diagnostics: list[dict[str, Any]]
    povm_observation_rejections: list[dict[str, Any]] = field(
        default_factory=list
    )
    checker: TypeChecker | None = None
    symbolic_ir: dict[str, Any] | None = None
    scope_contracts: Mapping[str, ScientificScopeContract] | None = None
    workflow_contracts: Mapping[str, WorkflowContract] | None = None
    discretization_contracts: Mapping[str, DiscretizationContract] | None = None
    discretization_bridges: Mapping[str, DiscretizationBridge] | None = None
    grid_hamiltonians: Mapping[str, GridHamiltonian] | None = None
    mixed_state_contracts: Mapping[str, MixedStateContract] | None = None
    povm_contracts: Mapping[str, POVMContract] | None = None
    qpu_ir: Mapping[str, Any] | None = None
    physics_ir: PhysicsModule | None = None
    quantum_semantic_ir: QuantumSemanticModule | None = None
    scientific_semantic_ir: ScientificSemanticIR | None = None
    semantic_inspection: SemanticInspectionResult | None = None
    semantic_snapshot: SemanticInspectionResult | None = None
    semantic_rejection: SemanticRejection | None = None
    algorithm_plan: AlgorithmPlanModule | None = None
    execution_authority: str | None = None
    h1_authority: None = None
    state_transform_plan: H1StateTransformPlan | None = None
    strict_evolution: bool = False
    evolution_provenance: dict[str, Any] | None = None

    @property
    def local_ok(self) -> bool:
        return not any(
            d.get("code") in HARD_CODES
            or (
                self.strict_evolution
                and d.get("code") == "EVOLVE_HAMILTONIAN_SHORTCUT_RETIRED"
            )
            for d in self.diagnostics
        )

    @property
    def ok(self) -> bool:
        """Backward-compatible alias for local source acceptance."""
        return self.local_ok
