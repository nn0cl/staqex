"""Evaluator: plans."""

from __future__ import annotations
from typing import Any, TextIO
from ..ast_nodes import CompilationUnit, Expr, KetLit, Measure, Vacuum
from .joint import Joint
from .evaluation.errors import KernelError
from .evaluation.values import evaluate_value


def _require_runtime_plan_family(
    plan: Any, family: str, payload_name: str
) -> None:
    """Validate one plan family before entering shared runtime mechanics."""
    from ..scientific_semantic_ir import RuntimeExecutionPlan

    if not isinstance(plan, RuntimeExecutionPlan):
        raise KernelError(f"{family} execution requires a runtime plan")
    if getattr(plan, "family", None) != family:
        raise KernelError(f"runtime plan family must be {family}")
    if not getattr(plan, payload_name, ()):
        raise KernelError(f"{family} plan has no {payload_name} nodes")


def _execute_first_runtime_family(
    self, unit: CompilationUnit, *, stdout: TextIO | None = None
) -> EvalResult:
    """Execute the first State/Measure family through shared mechanics."""
    return self._execute_deferred_state_measure_plan(unit, stdout=stdout)


def _verify_static_uncompute_bind(
    self, joint: Joint, name: str, expr: Expr
) -> None:
    if isinstance(expr, Vacuum) or (
        isinstance(expr, KetLit) and expr.label == "0"
    ):
        self._require_uncompute_zero(joint, name)
