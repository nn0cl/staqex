"""LISS-0610: `phase` is a physical phase; `path_phase` is for interference (ADR 0232)."""

from __future__ import annotations

import io

import pytest

from compiler.staqex.backend.qasm.emitter import QASM3Emitter
from compiler.staqex.compilation.entrypoints import compile_source
from compiler.staqex.host import prepare_parametric_qasm
from compiler.staqex.run import run_source


def _program(body: str) -> str:
    return "package t\npub fn main() -> Unit {\n" + body + "\n}\n"


def _codes(body: str) -> set[str]:
    return {
        diagnostic.get("code", "")
        for diagnostic in compile_source(_program(body)).diagnostics
    }


def _distribution(body: str, name: str, tracing_out: str = "") -> dict:
    """Pre-measurement distribution of `name`; the program ends by measuring it."""
    tail = f" tracing_out {tracing_out}" if tracing_out else ""
    result = run_source(
        _program(f"{body}\nMeasure {name}{tail}"), seed=0, stdout=io.StringIO()
    )
    assert result.compile_ok, result.diagnostics
    marginal = result.eval.joint.marginal(name)
    return {value: round(weight, 6) for value, weight in marginal.items()}


_EVOLVE = """
    Energy scale = 1.0.eV to J
    Operator H = scale * (X + Z)
    Time dur = 0.5.fs
    Operator U = exp(-i * H * dur / hbar)
"""


def test_value_specific_phase_reaches_a_later_gate() -> None:
    body = "State a = |+>\nState a = {mark}\nState a = apply(H, a)"
    with_phase = _distribution(body.format(mark="phase(a, pi, 1)"), "a")
    with_gate = _distribution(body.format(mark="apply(Z, a)"), "a")

    assert with_phase == {1: 1.0}
    assert with_phase == with_gate


def test_value_specific_phase_reaches_time_evolution() -> None:
    body = (
        "State a = |+>\nState a = {mark}\n"
        + _EVOLVE
        + "State a = Evolve() {{ U * a }}.run()"
    )
    with_phase = _distribution(body.format(mark="phase(a, pi, 1)"), "a")
    with_gate = _distribution(body.format(mark="apply(Z, a)"), "a")

    assert with_phase == with_gate
    assert with_phase[1] == pytest.approx(0.887, abs=1e-3)


def test_whole_state_phase_changes_no_distribution() -> None:
    body = "State a = |+>\n{mark}State a = apply(H, a)"

    assert _distribution(
        body.format(mark="State a = phase(a, 1.3)\n"), "a"
    ) == _distribution(body.format(mark=""), "a")


def test_grover_diffuse_still_amplifies_a_marked_value() -> None:
    body = """
        State b0 = Coin()
        State b1 = Coin()
        State idx = b0 * 2 + b1
        State marked = phase(idx, pi, 2)
        State amplified = grover_diffuse(marked)
    """

    assert _distribution(body, "amplified", "b0, b1") == {2: 1.0}


def test_interfer_cancels_a_path_phase() -> None:
    result = run_source(
        _program(
            "State x = |+>\nState y = path_phase(x, pi)\n"
            "State z = interfer(x, y)\nMeasure z"
        ),
        stdout=io.StringIO(),
    )

    assert result.compile_ok, result.diagnostics
    assert result.eval.joint.is_vacuum()


def test_interfer_keeps_a_path_phase_on_one_value() -> None:
    body = (
        "State x = |+>\nState y = path_phase(x, pi, 1)\n"
        "State z = interfer(x, y)"
    )

    assert _distribution(body, "z") == {0: 1.0}


@pytest.mark.parametrize(
    "use",
    [
        "State out = apply(H, y)\nMeasure out",
        _EVOLVE + "State out = Evolve() { U * y }.run()\nMeasure out",
        "Measure y",
        "Measure x tracing_out y",
        "State out = phase(y, pi)\nMeasure out",
        "State out = Inspect(y)\nMeasure out",
    ],
)
def test_path_phase_result_is_only_for_interfer(use: str) -> None:
    codes = _codes("State x = |+>\nState y = path_phase(x, pi, 1)\n" + use)

    assert "PATH_PHASE_CONSUMER_ERROR" in codes


@pytest.mark.parametrize(
    "use",
    [
        "State out = apply(H, path_phase(x, pi, 1))\nMeasure out",
        "State out = apply(H, x |> path_phase(pi))\nMeasure out",
    ],
)
def test_path_phase_used_inline_is_only_for_interfer(use: str) -> None:
    assert "PATH_PHASE_CONSUMER_ERROR" in _codes("State x = |+>\n" + use)


@pytest.mark.parametrize(
    "operand",
    [
        "State y = phase(x, pi)\nState z = interfer(x, y)",
        "State y = phase(x, pi, 1)\nState z = interfer(x, y)",
        "State y = x |> phase(pi)\nState z = interfer(x, y)",
        "State z = interfer(x, phase(x, pi))",
    ],
)
def test_interfer_rejects_a_phase_operand(operand: str) -> None:
    compiled = compile_source(_program("State x = |+>\n" + operand + "\nMeasure z"))
    found = [
        diagnostic
        for diagnostic in compiled.diagnostics
        if diagnostic.get("code") == "INTERFER_PHASE_OPERAND_ERROR"
    ]

    assert found, compiled.diagnostics
    assert "path_phase" in found[0]["message"]
    assert not compiled.ok


def _emit(body: str):
    compiled = compile_source(_program(body))
    assert compiled.ok, compiled.diagnostics
    return QASM3Emitter().emit_unit(
        compiled.unit, semantic_ir=compiled.scientific_semantic_ir
    )


@pytest.mark.parametrize("mark", ["phase(a, pi, 1)", "a |> phase(pi, 1)"])
def test_qasm_rejects_a_value_specific_phase(mark: str) -> None:
    result = _emit(f"State a = |+>\nState a = {mark}\nState a = apply(H, a)\nMeasure a")

    assert not result.ok
    assert result.circuit.reject_code == "QASM_VALUE_PHASE_UNSUPPORTED"
    assert result.qasm == ""


def test_qasm_still_emits_a_whole_state_phase() -> None:
    result = _emit(
        "State a = |+>\nState a = phase(a, pi)\nState a = apply(H, a)\nMeasure a"
    )

    assert result.ok, result.notes
    assert result.qasm


def test_host_parametric_qasm_rejects_a_value_specific_phase() -> None:
    compiled = compile_source(
        _program("State a = |+>\nState a = phase(a, pi, 1)\nMeasure a")
    )

    qasm, diagnostics = prepare_parametric_qasm(compiled)

    assert qasm is None
    assert [d["code"] for d in diagnostics] == ["QASM_VALUE_PHASE_UNSUPPORTED"]
