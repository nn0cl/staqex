"""AT-TDD Phase 1 Red: LISS-0613 -- phase and Evolve take over their wire.

Spec: docs/specs/staqex-phase-evolve-result-takes-wire-acceptance.md
"""

from __future__ import annotations

import io
import sys
from pathlib import Path

import pytest

_REPO = Path(__file__).resolve().parents[1]
if str(_REPO) not in sys.path:
    sys.path.insert(0, str(_REPO))

from compiler.staqex.run import run_source  # noqa: E402
from compiler.staqex.runtime.evaluation.errors import KernelError  # noqa: E402

_SEEDS = range(8)

_PHASE = "State a = |+>\n State b = phase(a, 3.141592653589793, 1)"
_EVOLVE = "State a = |+>\n State b = Evolve a times 1 {\n apply(Z, a)\n }"


def _run(body: str, seed: int):
    result = run_source(
        f"fn main() -> Unit {{\n{body}\n}}\n", seed=seed, stdout=io.StringIO()
    )
    assert result.compile_ok, result.diagnostics
    return result


def _measured(body: str) -> set[object]:
    return {_run(body, seed).eval.measure.value for seed in _SEEDS}


def test_phase_under_a_new_name_keeps_interference() -> None:
    body = f"{_PHASE}\n State b = apply(H, b)\n Measure b"
    assert _measured(body) == {1}


def test_evolve_under_a_new_name_keeps_interference() -> None:
    body = f"{_EVOLVE}\n State b = apply(H, b)\n Measure b tracing_out a"
    assert _measured(body) == {1}


def test_evolve_repeats_on_the_same_wire() -> None:
    # Z twice is the identity, so |+> returns to |0> after H.
    evolve = "State a = |+>\n State b = Evolve a times 2 {\n apply(Z, a)\n }"
    body = f"{evolve}\n State b = apply(H, b)\n Measure b tracing_out a"
    assert _measured(body) == {0}


_FLIP = "fn flip(q: State) -> State {\n return apply(Z, q)\n }\n"


@pytest.mark.parametrize(
    ("times", "body", "expected"),
    [
        (1, "flip(a)", 1),
        (2, "flip(a)", 0),
        (2, "let k = 1\n apply(Z, a)", 0),
    ],
    ids=["fn_once", "fn_twice", "let_then_gate"],
)
def test_evolve_call_bodies_take_the_seed_wire(times, body, expected) -> None:
    source = (
        f"{_FLIP if 'flip' in body else ''}fn main() -> Unit {{\n State a = |+>\n"
        f" State b = Evolve a times {times} {{\n {body}\n }}\n"
        " State b = apply(H, b)\n Measure b tracing_out a\n}\n"
    )
    values = set()
    for seed in _SEEDS:
        result = run_source(source, seed=seed, stdout=io.StringIO())
        assert result.compile_ok, result.diagnostics
        values.add(result.eval.measure.value)
    assert values == {expected}


def test_evolve_keeps_a_seed_its_gate_does_not_touch() -> None:
    body = (
        "State a = |1>\n State o = |0>\n State b = Evolve a times 2 {\n"
        " apply(X, o)\n }\n Measure a tracing_out b, o"
    )
    assert _measured(body) == {1}


def test_path_phase_still_makes_a_second_path() -> None:
    body = (
        "State x = |+>\n State y = path_phase(x, 3.141592653589793)\n"
        " State z = interfer(x, y)\n Measure z"
    )
    assert _run(body, 0).eval.measure.vacuum


@pytest.mark.parametrize(
    "setup", [_PHASE, _EVOLVE], ids=["phase", "evolve"]
)
def test_renamed_source_cannot_be_read(setup: str) -> None:
    body = f"{setup}\n State d = apply(X, a)\n Measure d tracing_out b"
    with pytest.raises(KernelError, match=r"`a` was moved"):
        _run(body, 0)
