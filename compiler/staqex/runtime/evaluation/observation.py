"""Observation execution mechanics extracted from the Evaluator facade."""

from __future__ import annotations

from typing import Any, TextIO

from ...ast_nodes import *  # noqa: F403
from ...finite_binder import operator_declared_space
from ...measure_sink_port import (
    MeasureSinkPort, TextIOMeasureSinkAdapter, resolve_measure_sink
)
from ..joint import EPS, Joint, sample_from_marginal
from ..lindblad import evolve_lindblad
from ..matrix import Matrix
from ..mixed_state import DensityStateValue, density_from_call, matrix_from_list
from .frame_moves import reject_moved_reads
from .liveness import expr_free_vars as _expr_free_vars
from .liveness import expr_has_inspect as _expr_has_inspect
from .observation_deferred import _prepare_first_family_context, _run_deferred_state_binds
from .observation_eligibility import (
    _main_deferred_eligible,
    _is_deferred_state_bind,
    _deferred_bind_cone,
    _apply_measure_tracing_out,
)
from .observation_mixed import (
    _mixed_state_for_measure,
    _resolve_measurement_kind,
    _bind_povm,
    _bind_mixed_state,
)
from .observation_lindblad import (
    _resolve_lindblad_jumps,
    _resolve_lindblad_hamiltonian,
    _compile_lindblad_operator,
)
from . import observation_deferred as _deferred


def execute_deferred_state_measure_plan(
    context, unit: CompilationUnit, *, stdout: TextIO | None = None
) -> Any:
    """Run approved deferred State/Measure mechanics without dispatch.

    The statement list is used only as the syntax payload associated with
    the already-validated plan family.  Meaning, family eligibility, and
    authority come from ``RuntimeExecutionPlan`` and its semantic IR.
    """
    return _deferred.execute_deferred_state_measure_plan(context, unit, stdout=stdout)


def _emit_measure_text(
    context,
    sink: str | None,
    text: str,
    *,
    stdout: TextIO | None,
) -> None:
    """Emit measure/snapshot text via MeasureSinkPort (ADR 0171)."""
    if context.measure_sink is not None:
        context.measure_sink.write(text)
        return
    port = resolve_measure_sink(sink, stdout=stdout)
    if port is None:
        return
    port.write(text)

def _emit_sink(
    context,
    sink: str | None,
    text: str,
    *,
    stdout: TextIO | None,
) -> None:
    """Emit snapshot/diagnostic text; preserve write_sink newline policy."""
    if context.measure_sink is not None:
        context.measure_sink.write(text)
        return
    from ...measure_sink_port import _STDOUT_ALIASES

    if (sink is None or sink in _STDOUT_ALIASES) and text and not text.endswith("\n"):
        text = text + "\n"
    port = resolve_measure_sink(sink, stdout=stdout)
    if port is None:
        return
    port.write(text)

def _measure_mixed(
    context,
    state: DensityStateValue,
    *,
    sink: str | None,
    stdout: TextIO | None,
) -> Any:
    marginal = {
        index: max(0.0, float(state.matrix[index][index].real))
        for index in range(len(state.matrix))
    }
    marginal = {key: value for key, value in marginal.items() if value > EPS}
    if not marginal:
        return context._measure_result_type(
            value=None, vacuum=True, marginal={}, rng_calls=context.rng_calls, sink=sink
        )
    context.rng_calls += 1
    value = sample_from_marginal(marginal, context.rng)
    text = context._format_value(value)
    context._emit_measure_text(sink, text + "\n", stdout=stdout)
    return context._measure_result_type(
        value=value,
        vacuum=False,
        marginal=marginal,
        rng_calls=context.rng_calls,
        sink=sink,
        output=text,
    )

def _expr_marginal(context, joint: Joint, expr: Expr) -> dict[Any, float]:
    reject_moved_reads(context, joint, expr)
    if isinstance(expr, Var):
        return joint.marginal(expr.name)
    # general: pushforward values across worlds
    from collections import defaultdict

    acc: dict[Any, float] = defaultdict(float)
    if joint.is_vacuum():
        return {}
    for w in joint.worlds:
        try:
            v = context._evaluate_value(expr, w.assign)
        except context._kernel_error:
            continue
        acc[v] += abs(w.amp) ** 2
    return {k: v for k, v in acc.items() if v > EPS}

def _measure(
    context,
    joint: Joint,
    expr: Expr,
    *,
    sink: str | None,
    stdout: TextIO | None,
) -> Any:
    marginal = context._expr_marginal(joint, expr)
    if not marginal:
        text = ""  # vacuum: no sample
        # Preserve prior behavior: attempt an empty write on the stdout path.
        if sink is None or sink in {"stdout", "Stdout", "STDOUT"}:
            context._emit_measure_text(sink, text, stdout=stdout)
        return context._measure_result_type(
            value=None,
            vacuum=True,
            marginal={},
            rng_calls=context.rng_calls,
            sink=sink,
            output=text,
        )

    context.rng_calls += 1  # terminal measure draws once
    value = sample_from_marginal(marginal, context.rng)
    text = "" if value is None else context._format_value(value)
    payload = (text + "\n") if text else ""
    if sink is None or sink in {"stdout", "Stdout", "STDOUT"}:
        if text:
            context._emit_measure_text(sink, payload, stdout=stdout)
    else:
        context._emit_measure_text(sink, payload, stdout=None)
    return context._measure_result_type(
        value=value,
        vacuum=False,
        marginal=marginal,
        rng_calls=context.rng_calls,
        sink=sink,
        output=text,
    )
