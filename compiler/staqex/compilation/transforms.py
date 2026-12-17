"""Compilation transforms."""

from __future__ import annotations
from typing import Any
from ..ast_nodes import Call, CompilationUnit, ExprStmt, Measure, StateBind, WhenExpr
from ..h1_authoring import H1PlanStep, H1StateTransformPlan
from ..physics_ir import SourceOrigin


def _surface_transform_plan(unit: CompilationUnit) -> H1StateTransformPlan | None:
    """Expose the reviewed transform categories for ordinary Kernel programs."""

    main = unit.main
    if main is None:
        return None
    steps: list[H1PlanStep] = []

    def origin(span: Any) -> SourceOrigin:
        return SourceOrigin(source_id="sqx", line=span.line, col=span.col)

    def visit_expr(expr: Any) -> None:
        if isinstance(expr, WhenExpr):
            steps.append(
                H1PlanStep(
                    kind="Mixture",
                    source_tokens=("Mix",),
                    origin=origin(expr.span),
                )
            )
            visit_expr(expr.ctrl)
            for arm in expr.arms:
                visit_expr(arm.body)
            return
        if isinstance(expr, Call):
            callee = expr.callee
            if hasattr(callee, "name") and callee.name == "controlled":
                steps.append(
                    H1PlanStep(
                        kind="CoherentControl",
                        source_tokens=("controlled",),
                        origin=origin(expr.span),
                        characteristics=("Unitary", "Ctl"),
                    )
                )
            elif hasattr(callee, "name") and callee.name == "project":
                steps.append(
                    H1PlanStep(
                        kind="Projector",
                        source_tokens=("project", "onto"),
                        origin=origin(expr.span),
                    )
                )
            for arg in expr.args:
                visit_expr(arg)
            for _, value in expr.kwargs or ():
                visit_expr(value)
            return
    for statement in main.body.stmts:
        if isinstance(statement, StateBind):
            visit_expr(statement.expr)
        elif isinstance(statement, ExprStmt):
            visit_expr(statement.expr)
        elif isinstance(statement, Measure):
            steps.append(
                H1PlanStep(
                    kind="TerminalMeasure",
                    source_tokens=("Measure",),
                    origin=origin(statement.span),
                )
            )
    return H1StateTransformPlan(steps=tuple(steps)) if steps else None
