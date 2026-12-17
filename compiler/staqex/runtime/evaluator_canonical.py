"""Evaluator: canonical."""

from __future__ import annotations
from .evaluation.errors import KernelDiagnosticError


def _validate_canonical_semantic_ir(semantic_ir: ScientificSemanticIR | None) -> None:
    """Reject execution authority that is absent, synthetic, or mismatched."""

    from ..scientific_semantic_ir import ScientificSemanticIR

    if semantic_ir is None:
        raise KernelDiagnosticError(
            "E_EVALUATOR_CANONICAL_AUTHORITY",
            "canonical ScientificSemanticIR is required before execution",
        )
    if not isinstance(semantic_ir, ScientificSemanticIR):
        raise KernelDiagnosticError(
            "E_EVALUATOR_CANONICAL_AUTHORITY",
            "evaluator requires ScientificSemanticIR input",
        )
    if semantic_ir.authority != "scientific_semantic_ir":
        raise KernelDiagnosticError(
            "E_EVALUATOR_CANONICAL_AUTHORITY",
            "semantic input is not source-derived canonical authority",
        )
    source_id = semantic_ir.source_id
    is_local_path = source_id.startswith("/") and source_id.endswith(".sqx")
    if source_id not in {"sqx", "<memory>"} and not is_local_path:
        raise KernelDiagnosticError(
            "E_EVALUATOR_CANONICAL_AUTHORITY",
            "semantic source identity does not match the local compiler",
        )
