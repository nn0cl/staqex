"""AT-TDD Phase 1 Red: LISS-0616 item 2 -- an undefined source is an error.

Spec: docs/specs/staqex-unbound-source-acceptance.md
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

_REPO = Path(__file__).resolve().parents[1]
if str(_REPO) not in sys.path:
    sys.path.insert(0, str(_REPO))

from canonical_execution import run_canonical  # noqa: E402

from compiler.staqex.pipeline import compile_source  # noqa: E402
from compiler.staqex.runtime.evaluator import Evaluator, KernelError  # noqa: E402
from compiler.staqex.runtime.joint import Joint  # noqa: E402


def _run(body: str):
    compiled = compile_source(
        f"package t\npub fn main() -> Unit {{ {body}\n Measure s }}\n"
    )
    assert compiled.unit is not None, compiled.diagnostics
    return run_canonical(compiled, Evaluator(seed=0))


# The static checker rejects `project` and `path_phase` here; the others pass it.
@pytest.mark.parametrize(
    "call",
    [
        "Math.sin(zzz)",
        "sin(zzz)",
        "sqrt(zzz)",
        "map(zzz, x -> x)",
        "zzz.map(x -> x)",
        "project(zzz, |0>)",
        "path_phase(zzz, 1.0)",
    ],
)
def test_undefined_source_is_reported(call: str) -> None:
    with pytest.raises(KernelError, match="unbound coordinate `zzz`"):
        _run(f"State s = {call}")


def test_discarded_source_is_reported() -> None:
    with pytest.raises(KernelError, match="unbound coordinate `q`"):
        _run("State q = |+>\n trace_out(q)\n State s = sin(q)")


_METHODS = {
    "map_coord": lambda j: j.map_coord("nope", "y", lambda v: v),
    "project_coord": lambda j: j.project_coord("nope", lambda v: True),
    "rename_coord": lambda j: j.rename_coord("nope", "y"),
    "phase_copy": lambda j: j.phase_copy("nope", "y", 1.0),
}


@pytest.mark.parametrize("method", sorted(_METHODS))
def test_joint_method_rejects_a_missing_source(method: str) -> None:
    joint = Joint.unit().bind_split("x", {0: 0.5, 1: 0.5})

    with pytest.raises(ValueError, match="unbound coordinate `nope`"):
        _METHODS[method](joint)


# Guards: true before and after the change.


@pytest.mark.parametrize("method", sorted(_METHODS))
def test_vacuum_joint_stays_vacuum(method: str) -> None:
    assert _METHODS[method](Joint.empty()).worlds == []


def test_defined_source_still_works() -> None:
    result = _run("State q = |0>\n State s = sin(q)")

    assert set(result.measure.marginal) == {0.0}


def test_classical_scalar_argument_still_works() -> None:
    result = _run("Real t = 0.0\n State s = sin(t)")

    assert set(result.measure.marginal) == {0.0}
