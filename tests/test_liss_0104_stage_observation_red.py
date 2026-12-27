"""LISS-0104 Slice C, first part: stage-by-stage state observation (ADR 0231).

Acceptance: docs/specs/staqex-simulator-stage-observation.md
"""

from __future__ import annotations

from pathlib import Path

import pytest

from compiler.staqex.cli import main as cli_main
from compiler.staqex.pipeline import compile_source
from compiler.staqex.runtime.evaluator import Evaluator

ROOT = Path(__file__).resolve().parents[1]

PROGRAM = """State s = |+>
State t = |0>
Measure s tracing_out t
"""

DENSITY = """DensityState<Qubit> rho = DensityState(
    RawMatrix([
        [1.0, 0.0],
        [0.0, 0.0]
    ])
)
Measure rho
"""

FAILING = """State s = |+>
State t = no_such_operation(s)
Measure t
"""


class Recorder:
    def __init__(self):
        self.seen = []

    def after_statement(self, observation):
        self.seen.append(observation)


def evaluate(source, **kwargs):
    compiled = compile_source(source)
    evaluator = Evaluator(**kwargs)
    result = evaluator.run_canonical_unit(
        compiled.unit, semantic_ir=compiled.scientific_semantic_ir
    )
    return evaluator, result


def steps(capsys, tmp_path, source, *extra):
    path = tmp_path / "program.sqx"
    path.write_text(source, encoding="utf-8")
    code = cli_main(["inspect", str(path), "--steps", "--seed", "0", *extra])
    captured = capsys.readouterr()
    return code, captured.out, captured.err


def test_c01_one_block_per_statement_in_source_order(capsys, tmp_path):
    code, out, _ = steps(capsys, tmp_path, PROGRAM)
    assert code == 0
    first = out.index("--- line 1: State s = |+>")
    second = out.index("--- line 2: State t = |0>")
    assert first < second
    assert "--- line 3" not in out
    assert "# inspect s" in out[first:second] and "# inspect t" not in out[first:second]
    assert "# inspect s" in out[second:] and "# inspect t" in out[second:]


def test_c02_observation_keeps_the_terminal_distribution():
    recorder = Recorder()
    _, normal = evaluate(PROGRAM, seed=0)
    _, observed = evaluate(PROGRAM, seed=0, observer=recorder)
    assert observed.measure.marginal == pytest.approx(normal.measure.marginal)
    assert [item.line for item in recorder.seen] == [1, 2]


def test_c02_steps_does_not_sample(capsys, tmp_path, monkeypatch):
    monkeypatch.setattr(
        Evaluator, "_measure", lambda *a, **k: pytest.fail("sampled a value")
    )
    assert steps(capsys, tmp_path, PROGRAM)[0] == 0


def test_c03_removed_coordinate_is_not_listed():
    source = """fn keep(a: State<Int>) -> State<Int> {
    State spare = |0>
    return a
}
State s = |+>
State t = keep(s)
Measure t
"""
    recorder = Recorder()
    evaluate(source, seed=0, observer=recorder)
    before, after = (
        [name for name, _ in item.marginals] for item in recorder.seen[-2:]
    )
    assert "s" in before
    assert "t" in after and "s" not in after and "spare" not in after


def test_c04_density_contents_are_reported_as_not_shown(capsys, tmp_path):
    code, out, _ = steps(capsys, tmp_path, DENSITY)
    assert code == 0
    assert "rho: mixed state, contents not shown" in out


def test_c05_failure_keeps_earlier_blocks_and_has_no_traceback(capsys, tmp_path):
    code, out, err = steps(capsys, tmp_path, FAILING)
    assert code == 1
    assert "--- line 1:" in out and "--- line 2:" not in out
    assert "RUNTIME_ERROR: unknown function `no_such_operation`" in err
    assert "Traceback" not in out + err


def test_c06_qpu_target_is_rejected(capsys, tmp_path):
    code, out, err = steps(capsys, tmp_path, PROGRAM, "--target", "qpu")
    assert code == 1
    assert "E_INSPECT_SIMULATOR_ONLY" in err
    assert "--- line" not in out


def test_c07_inspect_without_steps_is_unchanged(capsys, tmp_path):
    path = tmp_path / "program.sqx"
    path.write_text(PROGRAM, encoding="utf-8")
    assert cli_main(["inspect", str(path), "--seed", "0"]) == 0
    out = capsys.readouterr().out
    assert out.startswith("--- joint marginals ---\n") and "--- line" not in out
