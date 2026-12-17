"""Compilation diagnostics."""

from __future__ import annotations
from typing import Any
from ..ast_nodes import CompilationUnit
from ..physics_ir import PhysicsModule
from ..physics_ir_lower import lower_hir_to_physics_ir, verify_lowered_physics_ir
from ..quantum_semantic_ir import (
    QuantumSemanticInput,
    QuantumSemanticModule,
    lower_physics_to_quantum_semantic_ir,
)
from .result import _LOCAL_QSEM_ADVISORY_CODES, _POVM_REJECTION_CODES, CompileResult


def _project_povm_observation_rejections(
    diagnostics: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Expose POVM rejection evidence without creating measurement results.

    Measurement resolution owns the diagnostic contents. The compile result
    only projects that evidence for callers; it never repairs the request or
    evaluates an effect set.
    """
    rejections: list[dict[str, Any]] = []
    for diagnostic in diagnostics:
        if diagnostic.get("code") not in _POVM_REJECTION_CODES:
            continue
        rejection = {
            key: diagnostic[key]
            for key in (
                "code",
                "line",
                "col",
                "message",
                "requested_effect_set",
                "state_domain",
            )
            if key in diagnostic
        }
        rejection["repaired"] = False
        rejection["fabricated_outcome"] = False
        rejections.append(rejection)
    return rejections


def _tag_local_qsem_advisories(
    diagnostics: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Copy local QSEM obligations without mutating pure lowering output."""
    tagged: list[dict[str, Any]] = []
    for diagnostic in diagnostics:
        if diagnostic.get("code") not in _LOCAL_QSEM_ADVISORY_CODES:
            tagged.append(dict(diagnostic))
            continue
        tagged.append(
            {
                **diagnostic,
                "severity": "advisory",
                "phase": "quantum-semantic-lowering",
                "blocking_scope": "finite-projection",
            }
        )
    return tagged


def _soft_physics_ir(
    hir: Any,
    unit: CompilationUnit,
) -> tuple[PhysicsModule, list[dict[str, Any]]]:
    """Lower HIR to Physics IR for CompileResult; diagnostics stay non-hard."""

    physics_ir = lower_hir_to_physics_ir(hir, unit=unit)
    return physics_ir, list(verify_lowered_physics_ir(physics_ir))


def _soft_quantum_semantic_input(
    physics_ir: PhysicsModule,
) -> QuantumSemanticInput:
    """Slice F soft-wire input: Physics IR only; never invent finite carriers."""

    return QuantumSemanticInput(
        physics_module=physics_ir,
        finite_carrier_evidence=(),
        linear_resource_evidence=(),
        lane="StaticKernel",
        exactness=(),
    )


def _soft_quantum_semantic_ir(
    physics_ir: PhysicsModule,
) -> tuple[QuantumSemanticModule, list[dict[str, Any]]]:
    """Lower Physics IR to Quantum Semantic IR; QSEM_* diagnostics stay non-hard."""

    result = lower_physics_to_quantum_semantic_ir(
        _soft_quantum_semantic_input(physics_ir)
    )
    return result.module, list(result.diagnostics)


def _soft_lane_diagnostics(unit: CompilationUnit) -> list[dict[str, Any]]:
    """ADR 0178: soft warn when circuit constructs appear under experiment lane."""
    from ..ast_nodes import ForEachStmt

    lane = unit.lane or "experiment"
    if lane == "circuit":
        return []
    out: list[dict[str, Any]] = []

    def walk_block(block: Any) -> None:
        if block is None:
            return
        for stmt in getattr(block, "stmts", []) or []:
            if isinstance(stmt, ForEachStmt):
                out.append(
                    {
                        "code": "LANE_SOFT_CIRCUIT_IN_EXPERIMENT",
                        "line": getattr(stmt.span, "line", 1),
                        "col": getattr(stmt.span, "col", 1),
                        "message": (
                            "`forEach` is a circuit-lane construct; mark the source "
                            "with `// staqex-lane: circuit` (ADR 0178 soft diagnostic)"
                        ),
                    }
                )
            body = getattr(stmt, "body", None)
            if body is not None:
                walk_block(body)

    if unit.main is not None:
        walk_block(unit.main.body)
    return out
