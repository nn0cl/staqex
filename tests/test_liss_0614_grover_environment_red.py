"""AT-TDD Phase 1 Red: LISS-0614 -- diffusion with a discarded partner.

Spec: docs/specs/staqex-discard-keeps-environment-acceptance.md (Slice B,
`grover_diffuse` only: results are mixed per environment value).

In each program the kept coordinate is |+> in one environment value and |->
in the other. Diffusion leaves that mixture at 0 and 1 with 0.5 each. Adding
the two environment values together loses the outcome 1 instead.
"""

from __future__ import annotations

import sys
from collections import defaultdict
from pathlib import Path

import pytest

_REPO = Path(__file__).resolve().parents[1]
if str(_REPO) not in sys.path:
    sys.path.insert(0, str(_REPO))

from canonical_execution import run_canonical  # noqa: E402

from compiler.staqex.pipeline import HARD_CODES, compile_source  # noqa: E402
from compiler.staqex.runtime.evaluator import Evaluator  # noqa: E402
from compiler.staqex.runtime.joint import Joint, World  # noqa: E402

_PHASED_HALF = """
pub fn half() -> State {
    State a = |+>
    State t = |0>
    State b = cnot(a, t)
    State h = apply(H, b)
    return h
}
"""


def _source(body: str, functions: str = "") -> str:
    return f"package t\n{functions}\npub fn main() -> Unit {{\n{body}\n}}\n"


def _masses(joint: Joint, name: str) -> dict[object, float]:
    masses: dict[object, float] = defaultdict(float)
    for world in joint.worlds:
        masses[world.assign[name]] += world.mass
    return dict(masses)


def test_diffusion_after_an_explicit_discard_keeps_both_outcomes() -> None:
    # The static checker rejects this discard, so only the evaluator runs it.
    compiled = compile_source(
        _source(
            "State c = |+>\n State t = |0>\n State b = cnot(c, t)\n"
            " State x = apply(H, c)\n trace_out(b)\n"
            " State g = grover_diffuse(x)\n Measure g"
        )
    )
    assert compiled.unit is not None, compiled.diagnostics

    result = run_canonical(compiled, Evaluator(seed=0))

    assert _masses(result.joint, "g") == pytest.approx({0: 0.5, 1: 0.5})


def test_diffusion_of_a_function_result_keeps_both_outcomes() -> None:
    compiled = compile_source(
        _source(
            "State c = half()\n State g = grover_diffuse(c)\n Measure g",
            _PHASED_HALF,
        )
    )
    hard = [d for d in compiled.diagnostics if d.get("code") in HARD_CODES]
    assert compiled.unit is not None and not hard, compiled.diagnostics

    result = run_canonical(compiled, Evaluator(seed=0))

    assert _masses(result.joint, "g") == pytest.approx({0: 0.5, 1: 0.5})


# Guards: true before and after the change.


def test_diffusion_keeps_the_weights_of_the_environment_values() -> None:
    pair = Joint(
        worlds=[
            World(assign={"c": 0, "b": 0}, amp=complex(0.9**0.5, 0.0)),
            World(assign={"c": 1, "b": 1}, amp=complex(0.1**0.5, 0.0)),
        ]
    )

    diffused = pair.trace_out("b").diffuse_copy("c", "c")

    assert _masses(diffused, "c") == pytest.approx({0: 0.1, 1: 0.9})


def test_diffusion_without_an_environment_is_unchanged() -> None:
    pure = Joint.unit().bind_split("c", {0: 0.5, 1: 0.5})

    assert _masses(pure.diffuse_copy("c", "c"), "c") == pytest.approx(
        {0: 0.5, 1: 0.5}
    )
