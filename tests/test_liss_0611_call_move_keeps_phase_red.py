"""AT-TDD Phase 1 Red: LISS-0611 -- `fn` calls move States and keep phase.

Spec: docs/specs/staqex-fn-call-move-and-phase-acceptance.md
"""

from __future__ import annotations

import cmath
import io
import math
import sys
from pathlib import Path

import pytest

_REPO = Path(__file__).resolve().parents[1]
if str(_REPO) not in sys.path:
    sys.path.insert(0, str(_REPO))

from compiler.staqex.run import run_source  # noqa: E402
from compiler.staqex.runtime.evaluation.errors import KernelError  # noqa: E402
from compiler.staqex.runtime.joint import Joint, World  # noqa: E402

_SEEDS = range(8)

_DIRECT = "fn mark(q: State) -> State { return apply(Z, q) }"
_LOCAL = "fn mark(q: State) -> State { State y = apply(Z, q)  return y }"
_IDENTITY = "fn keep(q: State) -> State { return q }"


def _measured(functions: str, body: str) -> set[object]:
    source = f"""
    {functions}
    fn main() -> Unit {{
        {body}
    }}
    """
    values: set[object] = set()
    for seed in _SEEDS:
        result = run_source(source, seed=seed, stdout=io.StringIO())
        assert result.compile_ok, result.diagnostics
        assert result.eval.measure is not None
        values.add(result.eval.measure.value)
    return values


@pytest.mark.parametrize("functions", [_DIRECT, _LOCAL], ids=["direct", "local"])
@pytest.mark.parametrize("argument", ["a", "q"], ids=["other_name", "param_name"])
@pytest.mark.parametrize("target", ["same", "new"])
def test_z_through_fn_is_visible_after_h(functions, argument, target) -> None:
    bound = argument if target == "same" else "c"
    body = f"""
        State {argument} = |+>
        State {bound} = mark({argument})
        State {bound} = apply(H, {bound})
        Measure {bound}
    """
    assert _measured(functions, body) == {1}


def test_identity_fn_keeps_phase() -> None:
    body = """
        State a = |->
        State c = keep(a)
        State c = apply(H, c)
        Measure c
    """
    assert _measured(_IDENTITY, body) == {1}


def test_pipe_call_keeps_phase() -> None:
    body = """
        State a = |+>
        State c = a |> mark
        State c = apply(H, c)
        Measure c
    """
    assert _measured(_DIRECT, body) == {1}


def test_arguments_follow_swapped_parameters() -> None:
    functions = "fn second(x: State, y: State) -> State { State x = |0>  return y }"
    body = """
        State x = |0>
        State y = |1>
        State c = second(y, x)
        Measure c
    """
    assert _measured(functions, body) == {0}


def test_parameter_name_does_not_overwrite_caller_state() -> None:
    body = """
        State q = |1>
        State a = |0>
        State c = mark(a)
        Measure q tracing_out c
    """
    assert _measured(_DIRECT, body) == {1}


# Resetting an unused name to |0> discharges it without measuring it.
def test_local_name_does_not_overwrite_caller_state() -> None:
    functions = (
        "fn busy(q: State) -> State { State b = |0>  State b = |0>  return apply(Z, q) }"
    )
    body = """
        State b = |1>
        State a = |0>
        State c = busy(a)
        Measure b tracing_out c
    """
    assert _measured(functions, body) == {1}


def test_unused_local_does_not_erase_phase() -> None:
    functions = (
        "fn busy(q: State) -> State { State z = |0>  State z = |0>  return apply(Z, q) }"
    )
    body = """
        State a = |+>
        State a = busy(a)
        State a = apply(H, a)
        Measure a
    """
    assert _measured(functions, body) == {1}


def test_moved_argument_cannot_be_read() -> None:
    source = f"""
    {_DIRECT}
    fn main() -> Unit {{
        State a = |+>
        State c = mark(a)
        State d = mark(a)
        Measure d tracing_out c
    }}
    """
    with pytest.raises(KernelError, match=r"`a`"):
        run_source(source, seed=0, stdout=io.StringIO())


def _amplitudes(joint: Joint) -> dict[object, complex]:
    return {world.assign["a"]: world.amp for world in joint.worlds}


def test_trace_out_of_independent_coordinate_keeps_relative_phase() -> None:
    a = {0: 1 / math.sqrt(2), 1: cmath.exp(0.7j) / math.sqrt(2)}
    b = {0: 0.6, 1: -0.8}
    joint = Joint(
        worlds=[
            World(assign={"a": i, "b": j}, amp=a[i] * b[j])
            for i in a
            for j in b
        ]
    )
    reduced = _amplitudes(joint.trace_out("b"))
    assert reduced[1] / reduced[0] == pytest.approx(a[1] / a[0])
    assert abs(reduced[0]) == pytest.approx(abs(a[0]))


def test_trace_out_of_entangled_coordinate_keeps_it_as_environment() -> None:
    # LISS-0614 (ADR 0234) replaces the sqrt(mass) reduction.
    joint = Joint(
        worlds=[
            World(assign={"a": 0, "b": 0}, amp=1 / math.sqrt(2) + 0j),
            World(assign={"a": 1, "b": 1}, amp=-1 / math.sqrt(2) + 0j),
        ]
    )
    reduced = joint.trace_out("b")
    assert reduced.variables() == ["a"]
    assert reduced.marginal("a") == pytest.approx({0: 0.5, 1: 0.5})
    assert len(reduced.worlds) == 2
    assert all(len(world.assign) == 2 for world in reduced.worlds)
