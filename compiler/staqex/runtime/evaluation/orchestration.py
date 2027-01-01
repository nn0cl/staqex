"""Evaluator orchestration behind the public runtime facade.

This module selects the compile-owned runtime-plan family and invokes the
corresponding callback on the single live ``Evaluator`` state owner.  It does
not copy runtime maps or create another evaluator.
"""

from __future__ import annotations

from typing import Any, TextIO

from ...ast_nodes import CompilationUnit, Measure
from . import plan_eligibility
from .context import EvaluatorContext


def _main_may_be_deferred(context: EvaluatorContext, unit: CompilationUnit) -> bool:
    """The deferred path skips every statement that is not a needed StateBind."""

    return unit.main is not None and context._main_deferred_eligible(
        unit.main.body.stmts
    )


def execute_canonical_unit(
    context: EvaluatorContext,
    unit: CompilationUnit,
    semantic_ir: Any,
    *,
    stdout: TextIO | None = None,
) -> Any:
    """Build the canonical runtime plan and route it through this boundary."""

    from ...scientific_semantic_ir import build_runtime_execution_plan

    plan = build_runtime_execution_plan(semantic_ir)
    return dispatch_runtime_plan(context, plan, unit, stdout=stdout)


def dispatch_runtime_plan(
    context: EvaluatorContext,
    plan: Any,
    unit: CompilationUnit,
    *,
    stdout: TextIO | None = None,
) -> Any:
    """Select a runtime-plan family without taking ownership of its state."""

    # ADR 0231: only the statement loop has a state after each statement.
    if context.observer is not None:
        return context._run_legacy_ast_body(unit, stdout=stdout)
    family_handlers = {
        "evolution": execute_evolution_plan,
        "control_mixture": execute_control_mixture_plan,
        "pure_transformation": execute_pure_transformation_plan,
        "binder": execute_binder_plan,
        "callable": execute_callable_plan,
        "dynamic_lane": execute_dynamic_lane_plan,
    }
    handler = family_handlers.get(getattr(plan, "family", None))
    if handler is not None:
        return handler(context, plan, unit, stdout=stdout)
    if plan_eligibility.is_first_runtime_family(
        unit, plan, deferred_eligible=context._main_deferred_eligible
    ):
        return context._execute_first_runtime_family(unit, stdout=stdout)
    return context._run_legacy_ast_body(unit, stdout=stdout)


def execute_pure_transformation_plan(
    context: EvaluatorContext,
    plan: Any,
    unit: CompilationUnit,
    *,
    stdout: TextIO | None = None,
) -> Any:
    """Execute canonical pure transformations before terminal Measure."""

    context._require_runtime_plan_family(
        plan, "pure_transformation", "transformations"
    )
    if not _main_may_be_deferred(context, unit):
        return context._run_legacy_ast_body(unit, stdout=stdout)
    return context._execute_deferred_state_measure_plan(unit, stdout=stdout)


def execute_control_mixture_plan(
    context: EvaluatorContext,
    plan: Any,
    unit: CompilationUnit,
    *,
    stdout: TextIO | None = None,
) -> Any:
    """Execute canonical single-level control mixtures."""

    context._require_runtime_plan_family(plan, "control_mixture", "controls")
    if not _main_may_be_deferred(context, unit):
        return context._run_legacy_ast_body(unit, stdout=stdout)
    return context._execute_deferred_state_measure_plan(unit, stdout=stdout)


def execute_evolution_plan(
    context: EvaluatorContext,
    plan: Any,
    unit: CompilationUnit,
    *,
    stdout: TextIO | None = None,
) -> Any:
    """Execute canonical local evolution before terminal Measure."""

    context._require_runtime_plan_family(plan, "evolution", "evolutions")
    # `inspect` removes the terminal Measure, which the deferred path needs.
    if not (
        plan_eligibility.is_minimal_local_evolution(unit)
        and isinstance(unit.main.body.stmts[-1], Measure)
    ):
        return context._run_legacy_ast_body(unit, stdout=stdout)
    return context._execute_deferred_state_measure_plan(
        plan_eligibility.project_runtime_unit(
            unit, drop_operator_declarations=True
        ), stdout=stdout
    )


def execute_binder_plan(
    context: EvaluatorContext,
    plan: Any,
    unit: CompilationUnit,
    *,
    stdout: TextIO | None = None,
) -> Any:
    """Execute the bounded local State/Measure slice around an operator binder."""

    context._require_runtime_plan_family(plan, "binder", "binders")
    if not _main_may_be_deferred(context, unit):
        return context._run_legacy_ast_body(unit, stdout=stdout)
    return context._execute_deferred_state_measure_plan(
        plan_eligibility.binder_runtime_unit(unit), stdout=stdout
    )


def execute_callable_plan(
    context: EvaluatorContext,
    plan: Any,
    unit: CompilationUnit,
    *,
    stdout: TextIO | None = None,
) -> Any:
    """Execute the bounded local callable/object State/Measure slice."""

    context._require_runtime_plan_family(plan, "callable", "callables")
    if not (
        _main_may_be_deferred(context, unit)
        and plan_eligibility.is_deferred_callable_eligible(unit)
    ):
        return context._run_legacy_ast_body(unit, stdout=stdout)
    return context._execute_deferred_state_measure_plan(unit, stdout=stdout)


def execute_dynamic_lane_plan(
    context: EvaluatorContext,
    plan: Any,
    unit: CompilationUnit,
    *,
    stdout: TextIO | None = None,
) -> Any:
    """Execute dynamic lanes through the existing capability-gated path."""

    context._require_runtime_plan_family(plan, "dynamic_lane", "dynamic_lanes")
    return context._run_legacy_ast_body(unit, stdout=stdout)
