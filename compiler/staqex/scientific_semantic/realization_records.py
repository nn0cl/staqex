"""Scientific semantic realization records."""

from __future__ import annotations
from typing import TYPE_CHECKING, Any
if TYPE_CHECKING:
    from ..algorithm_plan_ir import AlgorithmPlanModule
from ..ast_nodes import Call, StateBind, Var
from .model import FiniteRealizationRecord, RealizationProvenance, ScientificSemanticIR
from .provenance import _source_node_id_for_span


def build_algorithm_plan(core: ScientificSemanticIR) -> "AlgorithmPlanModule | None":
    if not core.has_explicit_realize or core.realize_source_node_id is None:
        return None
    record = core.finite_realization_record
    if record is None:
        return None
    from ..algorithm_plan_ir import (
        AlgorithmPlanModule,
        ApproximationObligation,
        PlanNode,
        PlanOrigin,
        RealizationDecision,
        ResourceExpr,
    )

    provenance = RealizationProvenance(core.realize_source_node_id)
    obligation = ApproximationObligation(
        obligation_id=f"{core.realize_source_node_id}:obligation",
        status="closed",
        bound=str(record.error_budget) if record.error_budget is not None else None,
        estimate=None,
        disposition="explicit_error_budget",
    )
    decision = RealizationDecision(
        decision_id=f"{core.realize_source_node_id}:decision",
        kind="finite_realization",
        selected=str(record.method or "unknown"),
        alternatives=("exact_symbolic",),
        assumptions=("source-visible Realize policy",),
        rejection_reasons=("provider/live execution is outside this plan",),
        policy_provenance="scientific_semantic_ir.finite_realization_record",
    )
    resource = ResourceExpr(
        resource_id=f"{core.realize_source_node_id}:resources",
        logical_dimensions=("source-declared",),
        ancillas="unspecified",
        depth="finite-policy-dependent",
        operations="finite-policy-dependent",
        measurements="terminal-only",
        classical_latency="unspecified",
        simulator_memory="unspecified",
        target_materialization="explicit Realize",
        multiplicity=str(record.steps) if record.steps is not None else "unspecified",
    )
    node = PlanNode(
        node_id=f"{core.realize_source_node_id}:node",
        semantic_id=core.realize_source_node_id,
        origin=PlanOrigin(
            source_id=record.source_node_id,
            physics_id=record.source_node_id,
            upstream_ids=(record.source_node_id,),
            transform_id="Realize",
        ),
        exactness="approximate",
        obligation_id=obligation.obligation_id,
        decision_ids=(decision.decision_id,),
        resource_id=resource.resource_id,
        operation_kind="finite_realization",
    )
    return AlgorithmPlanModule(
        schema_version=1,
        plan_id=core.realize_source_node_id,
        nodes=(node,),
        obligations=(obligation,),
        decisions=(decision,),
        resources=(resource,),
        repetitions=(),
        witnesses=("finite-qpu",),
        provenance=provenance,
    )


def _build_finite_realization_record(
    unit: Any, core: ScientificSemanticIR
) -> tuple[str | None, FiniteRealizationRecord | None, tuple[str, ...]]:
    """Build the source-owned finite realization record exactly once."""
    if unit.main is None:
        return None, None, ()
    realizes = [
        statement
        for statement in unit.main.body.stmts
        if isinstance(statement, StateBind)
        and isinstance(statement.expr, Call)
        and isinstance(statement.expr.callee, Var)
        and statement.expr.callee.name == "Realize"
    ]
    if not realizes:
        has_formal_limit = any(
            isinstance(statement, StateBind)
            and isinstance(statement.expr, Call)
            and isinstance(statement.expr.callee, Var)
            and statement.expr.callee.name == "Limit"
            for statement in unit.main.body.stmts
        )
        if has_formal_limit:
            return None, None, (
                "E_ALGORITHM_PLAN_CANONICAL_PROVENANCE:missing_realize_owner",
            )
        return None, None, ()
    if len(realizes) != 1:
        return None, None, (
            "E_ALGORITHM_PLAN_CANONICAL_PROVENANCE:multiple_realize_owners",
        )
    statement = realizes[0]
    source_node_id = _source_node_id_for_span(core, statement.expr.span)
    if not source_node_id:
        return None, None, (
            "E_ALGORITHM_PLAN_CANONICAL_PROVENANCE:missing_realize_owner",
        )
    kwargs = dict(statement.expr.kwargs or ())
    source = kwargs.get("source")
    source_name = source.name if isinstance(source, Var) else None

    def literal(name: str) -> Any:
        value = kwargs.get(name)
        return getattr(value, "value", None)

    if source_name is None or any(
        literal(name) is None
        for name in ("method", "order", "steps", "error_budget")
    ):
        return None, None, (
            "E_ALGORITHM_PLAN_CANONICAL_PROVENANCE:missing_finite_realization_record",
        )

    record = FiniteRealizationRecord(
        source_node_id=source_node_id,
        source_name=source_name,
        realized_name=statement.names[0] if statement.names else None,
        method=literal("method"),
        order=literal("order"),
        steps=literal("steps"),
        error_budget=literal("error_budget"),
        provenance=(
            ("source", "sqx"),
            ("line", statement.expr.span.line),
            ("col", statement.expr.span.col),
            ("source_node_id", source_node_id),
        ),
    )
    return source_node_id, record, ()
