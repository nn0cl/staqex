"""Compilation exports."""

from __future__ import annotations
from dataclasses import dataclass, field, replace
from pathlib import Path
from types import MappingProxyType
from typing import Any, Mapping
from ..ast_nodes import (
    Call,
    CompilationUnit,
    DiscretizationBridgeDecl,
    DiscretizationDecl,
    DynamicQpuStmt,
    ExprStmt,
    MatchStmt,
    Measure,
    MeasureExpr,
    StateBind,
    EvolveExpr,
    Var,
    WhenExpr,
    ScientificScopeDecl,
    ScientificScopeContract,
)
from ..finite_binder import IDENTITY_ACTING_SPACE_UNDETERMINED
from ..early_collapse import check_early_collapse
from ..lexer import Lexer
from ..modules import load_module_graph, merge_modules
from ..source_port import SourcePort
from ..nested_when import check_nested_when
from ..parser import ParseError, Parser
from ..physical_axioms import check_physical_axioms
from ..symbolic_ir import build_symbolic_compatibility_view, build_symbolic_ir
from ..scientific_scopes import resolve_scientific_scopes
from ..workflow_surface import WorkflowContract, resolve_workflow_contracts
from ..continuous_lowering import GridHamiltonian, lower_discretization_bridges
from ..discretization import (
    DiscretizationBridge,
    DiscretizationContract,
    resolve_discretization_bridges,
    resolve_discretization_contracts,
)
from ..mixed_state import MixedStateContract, resolve_mixed_state_contracts
from ..measurement import POVMContract, resolve_measurement_contracts
from ..qpu_ir import build_qpu_ir, qpu_ir_diagnostics
from ..hir import build_hir
from ..physics_ir import PhysicsModule
from ..h1_authoring import H1PlanStep, H1StateTransformPlan
from ..physics_ir import SourceOrigin
from ..physics_ir_lower import lower_hir_to_physics_ir, verify_lowered_physics_ir
from ..quantum_semantic_ir import (
    QuantumSemanticInput,
    QuantumSemanticModule,
    TimingRegion,
    DynamicMeasurementRegion,
    DynamicControlRegion,
    ActingFactor,
    ActingSpace,
    RegionValidity,
    SemanticId,
    SemanticOrigin,
    lower_physics_to_quantum_semantic_ir,
)
from ..typecheck import TypeChecker
from ..algorithm_plan_ir import AlgorithmPlanModule
from ..unitarity_check import check_unitarity
from ..dynamic_capability import reuse_demand_diagnostics
from ..scientific_semantic_ir import (
    ScientificSemanticIR,
    SemanticInspectionResult,
    SemanticRejection,
    build_algorithm_plan,
    build_inspection,
    build_rejection,
    build_scientific_semantic_ir,
)
from .result import (
    HARD_CODES,
    _HARD_CODES,
    _LOCAL_QSEM_ADVISORY_CODES,
    _POVM_REJECTION_CODES,
    CompileResult,
)
from .diagnostics import (
    _project_povm_observation_rejections,
    _tag_local_qsem_advisories,
    _soft_physics_ir,
    _soft_quantum_semantic_input,
    _soft_quantum_semantic_ir,
    _soft_lane_diagnostics,
)
from .transforms import _surface_transform_plan
from .timing import _append_dynamic_timing_regions, _make_timing_region_witness
from .measurement import (
    _append_dynamic_mid_circuit_regions,
    _controller_measure_bind_name,
    _make_dynamic_measurement_witness,
    _make_dynamic_control_witness,
)
from .provenance import _contains_explicit_evolve, _formal_limit_provenance, _realize_provenance
from .analysis import _analyze_unit
from .entrypoints import compile_source, compile_path, analyze_source


__all__ = (
    "annotations",
    "dataclass",
    "field",
    "replace",
    "Path",
    "MappingProxyType",
    "Any",
    "Mapping",
    "Call",
    "CompilationUnit",
    "DiscretizationBridgeDecl",
    "DiscretizationDecl",
    "DynamicQpuStmt",
    "ExprStmt",
    "MatchStmt",
    "Measure",
    "MeasureExpr",
    "StateBind",
    "EvolveExpr",
    "Var",
    "WhenExpr",
    "ScientificScopeDecl",
    "ScientificScopeContract",
    "IDENTITY_ACTING_SPACE_UNDETERMINED",
    "check_early_collapse",
    "Lexer",
    "load_module_graph",
    "merge_modules",
    "SourcePort",
    "check_nested_when",
    "ParseError",
    "Parser",
    "check_physical_axioms",
    "build_symbolic_compatibility_view",
    "build_symbolic_ir",
    "resolve_scientific_scopes",
    "WorkflowContract",
    "resolve_workflow_contracts",
    "GridHamiltonian",
    "lower_discretization_bridges",
    "DiscretizationBridge",
    "DiscretizationContract",
    "resolve_discretization_bridges",
    "resolve_discretization_contracts",
    "MixedStateContract",
    "resolve_mixed_state_contracts",
    "POVMContract",
    "resolve_measurement_contracts",
    "build_qpu_ir",
    "qpu_ir_diagnostics",
    "build_hir",
    "PhysicsModule",
    "H1PlanStep",
    "H1StateTransformPlan",
    "SourceOrigin",
    "lower_hir_to_physics_ir",
    "verify_lowered_physics_ir",
    "QuantumSemanticInput",
    "QuantumSemanticModule",
    "TimingRegion",
    "DynamicMeasurementRegion",
    "DynamicControlRegion",
    "ActingFactor",
    "ActingSpace",
    "RegionValidity",
    "SemanticId",
    "SemanticOrigin",
    "lower_physics_to_quantum_semantic_ir",
    "TypeChecker",
    "AlgorithmPlanModule",
    "check_unitarity",
    "reuse_demand_diagnostics",
    "ScientificSemanticIR",
    "SemanticInspectionResult",
    "SemanticRejection",
    "build_algorithm_plan",
    "build_inspection",
    "build_rejection",
    "build_scientific_semantic_ir",
    "HARD_CODES",
    "CompileResult",
    "compile_source",
    "compile_path",
    "analyze_source",
)
