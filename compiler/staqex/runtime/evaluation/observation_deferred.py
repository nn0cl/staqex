"""Observation: deferred."""

from __future__ import annotations
from ...ast_nodes import (
    Call,
    ClassDecl,
    CompilationUnit,
    EnumDecl,
    FunDecl,
    Measure,
    OpPauli,
    StateBind,
    StructDecl,
    Var,
)
from typing import Any, TextIO
from ...finite_binder import operator_declared_space
from ...measure_sink_port import MeasureSinkPort, TextIOMeasureSinkAdapter
from ..joint import Joint
from .liveness import expr_free_vars as _expr_free_vars


def execute_deferred_state_measure_plan(
    context, unit: CompilationUnit, *, stdout: TextIO | None = None
) -> Any:
    """Run approved deferred State/Measure mechanics without dispatch.

    The statement list is used only as the syntax payload associated with
    the already-validated plan family.  Meaning, family eligibility, and
    authority come from ``RuntimeExecutionPlan`` and its semantic IR.
    """
    context._prepare_first_family_context(unit)
    inspect_stream = context.inspect_sink if context.inspect_sink is not None else stdout
    inspect_out: MeasureSinkPort | None = (
        TextIOMeasureSinkAdapter(inspect_stream)
        if inspect_stream is not None
        else None
    )
    stmts = unit.main.body.stmts
    logs: list[str] = []
    joint, measure_result, measurement_kind, deferred_binds_applied = (
        context._run_deferred_state_binds(
            Joint.unit(),
            stmts,
            logs=logs,
            inspect_out=inspect_out,
            stdout=stdout,
            interproc_trace=context._main_interproc_trace_eligible(stmts),
        )
    )
    return context._eval_result_type(
        joint=joint,
        measure=measure_result,
        rng_calls_before_measure=context._rng_calls_before_measure,
        logs=logs,
        mixed_state_measured=context.mixed_state_measured,
        execution_lane=context.execution_lane,
        measurement_kind=measurement_kind,
        deferred_pushforward=True,
        deferred_binds_applied=deferred_binds_applied,
        last_algebraic_fusion=context.last_algebraic_fusion,
        last_poly_fusion=context.last_poly_fusion,
        data_parallel_workers=context.data_parallel_workers,
        dynamic_outcomes_confirmed=context._dynamic_outcomes_confirmed,
        evolution_provenance=context.evolution_provenance,
    )


def _prepare_first_family_context(context, unit: CompilationUnit) -> None:
    """Initialize only the evaluator context needed by State/Measure."""
    from ...stdlib.prelude import PRELUDE_CONSTANTS

    context.funs = {}
    context.classes = {}
    context.enums = {}
    context.structs = {}
    context.objects = {}
    context.mixed_states = {}
    context.ket_labels = {}
    context.povms = {}
    context.static_register_sizes = {}
    context.operator_spaces = {}
    context.mixed_state_measured = False
    context.execution_lane = None
    context._dynamic_outcomes_confirmed = True
    context.evolution_provenance = None
    context._this = None
    context._unit = unit
    context.operators = {}
    context._compiled_operator_cache = {}
    context.scalars = dict(PRELUDE_CONSTANTS)
    context.scalar_units = {}
    context._frame_units = {}
    context._resolved_host_arrays = {}
    for statement in unit.main.body.stmts if unit.main is not None else ():
        if (
            isinstance(statement, StateBind)
            and statement.ty is not None
            and statement.ty.name == "Operator"
            and len(statement.names) == 1
        ):
            if isinstance(statement.expr, OpPauli):
                context.operators[statement.names[0]] = statement.expr
            else:
                propagator = context._explicit_propagator(statement.expr)
                if propagator is not None:
                    context.operators[statement.names[0]] = propagator
    for declaration in unit.decls:
        if isinstance(declaration, FunDecl) and declaration.name != "main":
            context.funs[declaration.qualified_name] = declaration
            context.funs[declaration.name] = declaration
        elif isinstance(declaration, ClassDecl):
            context.classes[declaration.qualified_name] = declaration
            context.classes[declaration.name] = declaration
        elif isinstance(declaration, EnumDecl):
            context.enums[declaration.qualified_name] = declaration
            context.enums[declaration.name] = declaration
        elif isinstance(declaration, StructDecl):
            context.structs[declaration.qualified_name] = declaration
            context.structs[declaration.name] = declaration


def _run_deferred_state_binds(
    context,
    joint: Joint,
    stmts: list[Any],
    *,
    logs: list[str],
    inspect_out: MeasureSinkPort | None,
    stdout: TextIO | None,
    interproc_trace: bool = False,
) -> tuple[Joint, Any | None, str | None, int]:
    pending = [s for s in stmts if isinstance(s, StateBind)]
    measure_stmt = stmts[-1]
    assert isinstance(measure_stmt, Measure)
    needed = context._deferred_bind_cone(
        pending,
        measure_stmt.expr,
        extra_needed=(
            set(measure_stmt.tracing_out)
            | {
                name
                for stmt in pending
                if stmt.ty is not None and stmt.ty.name == "Operator"
                for name in context._expr_free_vars(stmt.expr)
            }
        ),
    )
    applied = 0
    for i, stmt in enumerate(pending):
        if stmt.ty is not None and stmt.ty.name == "Operator":
            if len(stmt.names) != 1:
                raise context._kernel_error("Operator bind expects a single name")
            name = stmt.names[0]
            declared_space = operator_declared_space(stmt.ty)
            if declared_space is not None:
                context.operator_spaces[name] = declared_space
            explicit_propagator = context._explicit_propagator(stmt.expr)
            op_val = (
                explicit_propagator
                if explicit_propagator is not None
                else context._resolve_operator_expr(stmt.expr)
            )
            if (
                isinstance(op_val, Call)
                and isinstance(op_val.callee, Var)
                and op_val.callee.name == "outer"
            ):
                op_val = context._materialize_outer(joint, op_val)
            context.operators[name] = op_val
            applied += 1
            continue
        if (
            stmt.ty is not None
            and stmt.ty.name in {"Float", "Bool"}
            and len(stmt.ty.args) >= 1
        ):
            # Coefficient arrays are compile-time inputs for Operator
            # lowering and do not become Joint coordinates.
            continue
        # POVM and DensityState declarations are execution metadata for
        # the terminal measurement, not Joint coordinates.  The deferred
        # callable path must register them before resolving the measure
        # effect, including when the measured density state is returned
        # by a zero-argument function rather than named in `mixed_states`.
        if stmt.ty is not None and stmt.ty.name == "POVM":
            context._bind_povm(stmt)
            applied += 1
            continue
        if stmt.ty is not None and stmt.ty.name == "DensityState":
            context._bind_mixed_state(stmt)
            applied += 1
            continue
        if not needed.intersection(stmt.names):
            continue
        joint = context._bind_names(
            joint, stmt.names, stmt.expr, logs=logs, inspect_out=inspect_out
        )
        applied += 1
        # Keep the deferred path's classical environment in sync with
        # the legacy executor.  Binder domains and classical functions
        # resolve named Int/Float values through `context.scalars`, while
        # `_bind_names` stores the value in the Joint coordinate.
        if (
            stmt.ty is not None
            and stmt.ty.name
            not in {
                "State",
                "Operator",
                "Delta",
                "POVM",
                "DensityState",
                "QubitRegister",
            }
            and len(stmt.names) == 1
        ):
            context._maybe_capture_classical_scalar(joint, stmt.names[0])
        if interproc_trace and context._is_library_user_call(stmt.expr):
            later: list[Any] = [
                s for s in pending[i + 1 :] if needed.intersection(s.names)
            ]
            later.append(measure_stmt)
            live = context._stmts_live_vars(later)
            joint = context._trace_out_dead_caller_coords(
                joint, live, stmt.names
            )
    context._rng_calls_before_measure = context.rng_calls
    measurement_kind = context._resolve_measurement_kind(measure_stmt.povm)
    joint = context._apply_measure_tracing_out(joint, measure_stmt)
    mixed = context._mixed_state_for_measure(measure_stmt.expr)
    if mixed is not None:
        measure_result = context._measure_mixed(
            mixed,
            sink=measure_stmt.sink,
            stdout=stdout,
        )
        context.mixed_state_measured = True
    else:
        measure_result = context._measure(
            joint, measure_stmt.expr, sink=measure_stmt.sink, stdout=stdout
        )
    return joint, measure_result, measurement_kind, applied
