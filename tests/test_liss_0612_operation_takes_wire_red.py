"""AT-TDD Phase 1 Red: LISS-0612 -- an operation's result takes over its wire.

Spec: docs/specs/staqex-operation-result-takes-wire-acceptance.md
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


def _run(body: str, seed: int):
    result = run_source(
        f"fn main() -> Unit {{\n{body}\n}}\n", seed=seed, stdout=io.StringIO()
    )
    assert result.compile_ok, result.diagnostics
    return result


def _measured(body: str) -> set[object]:
    return {_run(body, seed).eval.measure.value for seed in _SEEDS}


# Each body is deterministic when the new name takes over the wire. Controls
# are consumed for the checker, so only the result is measured.
_INTERFERENCE = {
    "hadamard": (
        "State a = |0>\n State b = hadamard(a)\n State b = apply(H, b)\n Measure b",
        0,
    ),
    "identity_apply": (
        "State a = |+>\n State b = apply(I, a)\n State b = apply(H, b)\n Measure b",
        0,
    ),
    "phase_zero": (
        "State a = |+>\n State b = phase(a, 0.0)\n State b = apply(H, b)\n Measure b",
        0,
    ),
    "grover_diffuse": (
        "State a = |->\n State b = grover_diffuse(a)\n"
        " State b = apply(H, b)\n Measure b",
        1,
    ),
    "pipe": (
        "State a = |0>\n State b = a |> hadamard\n State b = apply(H, b)\n Measure b",
        0,
    ),
    "cnot_target": (
        "State c = |0>\n State t = |+>\n State b = cnot(c, t)\n"
        " State b = apply(H, b)\n Measure b",
        0,
    ),
    "capply_target": (
        "State c = |1>\n State t = |+>\n State b = capply(c, X, t)\n"
        " State b = apply(H, b)\n Measure b",
        0,
    ),
    "ocapply_target": (
        "State c = |0>\n State t = |+>\n State b = ocapply(c, X, t)\n"
        " State b = apply(H, b)\n Measure b",
        0,
    ),
    "toffoli_target": (
        "State c = |1>\n State d = |1>\n State t = |+>\n"
        " State b = toffoli(c, d, t)\n State b = apply(H, b)\n"
        " Measure b",
        0,
    ),
    "two_wire_apply": (
        "State a = |+>\n State s = |0>\n Operator U = X[0] * X[1]\n"
        " State b = apply(U, a, s)\n State b = apply(H, b)\n"
        " Measure b",
        0,
    ),
}


@pytest.mark.parametrize("case", sorted(_INTERFERENCE))
def test_new_name_keeps_interference(case: str) -> None:
    body, expected = _INTERFERENCE[case]
    assert _measured(body) == {expected}


# `d` reads a source after the operation on the line above has taken its wire.
_MOVED_READS = {
    "hadamard": ("State a = |0>\n State b = hadamard(a)", "a", "b"),
    "phase": ("State a = |0>\n State b = phase(a, 0.0)", "a", "b"),
    "project": ("State a = |+>\n State b = project(a, 0)", "a", "b"),
    "cnot": (
        "State c = |0>\n State t = |0>\n State b = cnot(c, t)",
        "t",
        "b",
    ),
    "walk_shift": (
        "State c = |0>\n State p = |0>\n State b = walk_shift(c, p)",
        "p",
        "b",
    ),
}


@pytest.mark.parametrize("case", sorted(_MOVED_READS))
def test_renamed_source_cannot_be_read(case: str) -> None:
    setup, source, others = _MOVED_READS[case]
    body = (
        f"{setup}\n State d = apply(X, {source})\n Measure d tracing_out {others}"
    )
    with pytest.raises(KernelError, match=rf"`{source}` was moved"):
        _run(body, 0)


@pytest.mark.parametrize("operation", ["a.sin()", "a + 1"])
def test_borrowing_operation_keeps_its_source(operation: str) -> None:
    body = f"State a = |1>\n State b = {operation}\n Measure a tracing_out b"
    assert _measured(body) == {1}
