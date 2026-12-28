"""Compilation analysis."""

from __future__ import annotations
from types import MappingProxyType
from typing import Any
from ..ast_nodes import (
    CompilationUnit,
    DiscretizationBridgeDecl,
    DiscretizationDecl,
    ScientificScopeDecl,
)
from ..early_collapse import check_early_collapse
from ..nested_when import check_nested_when
from ..physical_axioms import check_physical_axioms
from ..symbolic_ir import build_symbolic_compatibility_view
from ..scientific_scopes import resolve_scientific_scopes
from ..workflow_surface import resolve_workflow_contracts
from ..continuous_lowering import lower_discretization_bridges
from ..discretization import resolve_discretization_bridges, resolve_discretization_contracts
from ..mixed_state import resolve_mixed_state_contracts
from ..measurement import resolve_measurement_contracts
from ..phase_checks import check_phase_rules
from ..qpu_ir import build_qpu_ir, qpu_ir_diagnostics
from ..hir import build_hir
from ..typecheck import TypeChecker
from ..unitarity_check import check_unitarity
from ..dynamic_capability import reuse_demand_diagnostics
from ..scientific_semantic_ir import (
    build_algorithm_plan,
    build_inspection,
    build_rejection,
    build_scientific_semantic_ir,
)
from .result import HARD_CODES, CompileResult
from .diagnostics import (
    _project_povm_observation_rejections,
    _tag_local_qsem_advisories,
    _soft_physics_ir,
    _soft_quantum_semantic_ir,
    _soft_lane_diagnostics,
)
from .transforms import _surface_transform_plan
from .timing import _append_dynamic_timing_regions
from .measurement import _append_dynamic_mid_circuit_regions
from .provenance import _contains_explicit_evolve, _formal_limit_provenance, _realize_provenance


def _analyze_unit(
    unit: CompilationUnit,
    diags: list[dict[str, Any]],
    *,
    strict_evolution: bool = False,
    source_id: str = "<memory>",
) -> CompileResult:
    diags.extend(check_early_collapse(unit))
    diags.extend(check_nested_when(unit))
    diags.extend(check_physical_axioms(unit))
    diags.extend(check_phase_rules(unit))
    diags.extend(check_unitarity(unit))
    diags.extend(_soft_lane_diagnostics(unit))

    checker = TypeChecker()
    diags.extend(checker.check_unit(unit))
    # A formal Limit used as the explicit source of Realize is intentional;
    # direct standalone Limit remains target-rejected below.
    realize_provenance = _realize_provenance(unit)
    if realize_provenance is not None:
        source_span = realize_provenance.get("source_span")
        diags[:] = [
            diagnostic
            for diagnostic in diags
            if not (
                diagnostic.get("code") == "EVOLUTION_REALIZATION_REQUIRED"
                and source_span is not None
                and diagnostic.get("line") == source_span.line
                and diagnostic.get("col") == source_span.col
            )
        ]
    # LISS-0385: soft compile-time reuse demand (not HARD_CODES; Fake-verify
    # still rejects when a Fake request carries needs_reuse).
    diags.extend(reuse_demand_diagnostics(unit))
    scope_decls = tuple(
        declaration
        for declaration in unit.decls
        if isinstance(declaration, ScientificScopeDecl)
    )
    scope_contracts, scope_diags = resolve_scientific_scopes(
        scope_decls,
        unit_decls=unit.decls,
    )
    diags.extend(scope_diags)
    workflow_contracts, workflow_diags = resolve_workflow_contracts(
        scope_decls
    )
    diags.extend(workflow_diags)
    discretization_contracts, discretization_diags = resolve_discretization_contracts(
        tuple(
            declaration
            for declaration in unit.decls
            if isinstance(declaration, DiscretizationDecl)
        )
    )
    diags.extend(discretization_diags)
    discretization_bridges, bridge_diags = resolve_discretization_bridges(
        tuple(
            declaration
            for declaration in unit.decls
            if isinstance(declaration, DiscretizationBridgeDecl)
        ),
        discretization_contracts,
        tuple(
            declaration
            for declaration in unit.decls
            if isinstance(declaration, ScientificScopeDecl)
        ),
    )
    diags.extend(bridge_diags)
    grid_hamiltonians, lowering_diags = lower_discretization_bridges(
        discretization_bridges,
        discretization_contracts,
        tuple(
            declaration
            for declaration in unit.decls
            if isinstance(declaration, ScientificScopeDecl)
        ),
    )
    diags.extend(lowering_diags)
    mixed_state_contracts, mixed_state_diags = resolve_mixed_state_contracts(unit)
    diags.extend(mixed_state_diags)
    povm_contracts, povm_diags = resolve_measurement_contracts(unit)
    diags.extend(povm_diags)

    scientific_semantic_ir = build_scientific_semantic_ir(unit, source_id=source_id)
    # The explicit-evolution QPU path has a canonical source projection and no
    # longer exposes Symbolic IR as a parallel live authority. Other, not-yet-
    # migrated symbolic consumers retain the compatibility projection until a
    # separately approved simulator migration removes that module entirely.
    symbolic_ir = (
        None
        if scientific_semantic_ir.explicit_evolution is not None
        else build_symbolic_compatibility_view(scientific_semantic_ir, unit)
    )
    semantic_inspection = build_inspection(scientific_semantic_ir)
    algorithm_plan = build_algorithm_plan(scientific_semantic_ir)
    diags.extend(qpu_ir_diagnostics(unit, scientific_semantic_ir))
    qpu_ir = build_qpu_ir(unit, scientific_semantic_ir)

    # LISS-0114 Slice A: fold HirLinearVerifier into compile diagnostics.
    hir = build_hir(
        checker,
        scope_contracts=MappingProxyType(scope_contracts),
        unit=unit,
    )
    diags.extend(hir.linear_diagnostics)

    physics_ir, physics_diags = _soft_physics_ir(hir, unit)
    diags.extend(physics_diags)
    quantum_semantic_ir, qsem_diags = _soft_quantum_semantic_ir(physics_ir)
    if _contains_explicit_evolve(unit):
        # The provider-neutral explicit propagator is accepted at the source
        # boundary, but its target evidence is not available yet.  Suppress
        # only those two generic realization obligations; preserve every
        # unrelated semantic diagnostic.
        deferred_codes = {
            "QSEM_FINITE_EVIDENCE_MISSING",
            "QSEM_APPROXIMATION_OBLIGATION_MISSING",
        }
        # Do not let the presence of one explicit evolution erase semantic
        # evidence for another construct.  The temporary deferral is valid
        # only when every emitted qsem item is one of the two generic
        # target-realization obligations.
        if all(diagnostic.get("code") in deferred_codes for diagnostic in qsem_diags):
            pass
        else:
            diags.extend(_tag_local_qsem_advisories(qsem_diags))
    else:
        diags.extend(_tag_local_qsem_advisories(qsem_diags))
    quantum_semantic_ir = _append_dynamic_timing_regions(unit, quantum_semantic_ir)
    quantum_semantic_ir = _append_dynamic_mid_circuit_regions(
        unit, quantum_semantic_ir
    )
    semantic_rejection = build_rejection(scientific_semantic_ir, diags)
    if semantic_rejection is not None and not scientific_semantic_ir.has_explicit_realize:
        algorithm_plan = None

    return CompileResult(
        unit=unit,
        diagnostics=diags,
        povm_observation_rejections=_project_povm_observation_rejections(diags),
        checker=checker,
        symbolic_ir=symbolic_ir,
        scope_contracts=MappingProxyType(scope_contracts),
        workflow_contracts=MappingProxyType(workflow_contracts),
        discretization_contracts=MappingProxyType(discretization_contracts),
        discretization_bridges=MappingProxyType(discretization_bridges),
        grid_hamiltonians=MappingProxyType(grid_hamiltonians),
        mixed_state_contracts=MappingProxyType(mixed_state_contracts),
        povm_contracts=MappingProxyType(povm_contracts),
        qpu_ir=qpu_ir,
        evolution_provenance=(
            _realize_provenance(unit) or _formal_limit_provenance(unit)
        ),
        physics_ir=physics_ir,
        quantum_semantic_ir=quantum_semantic_ir,
        scientific_semantic_ir=scientific_semantic_ir,
        semantic_inspection=semantic_inspection,
        semantic_snapshot=semantic_inspection,
        semantic_rejection=semantic_rejection,
        algorithm_plan=algorithm_plan,
        execution_authority="scientific_semantic_ir",
        state_transform_plan=_surface_transform_plan(unit),
        strict_evolution=strict_evolution,
    )
