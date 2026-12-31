"""LISS-0104 Slice C, second part: amplitudes per statement (ADR 0233).

Acceptance: docs/specs/staqex-simulator-amplitude-observation.md
"""

from __future__ import annotations

import pytest

from compiler.staqex.cli import main as cli_main
from compiler.staqex.pipeline import compile_source
from compiler.staqex.runtime.evaluator import Evaluator

HALF = "+0.707107+0.000000i"
MINUS = "-0.707107+0.000000i"
MIXED = "amplitudes not shown: a discarded coordinate was entangled with the rest"
UNLISTED = "amplitudes not shown: rows differ only in a value that is not listed"


def program(*statements, prelude=""):
    body = "".join(f"  {statement}\n" for statement in statements)
    return f"{prelude}fn main() -> Unit {{\n{body}}}\n"


NEGATIVE = program("State x = |->", "Measure x")

PAIR = program(
    "State a = |+>",
    "State b = |0>",
    "State (x, y) = cnot(a, b)",
    "Measure (x, y)",
)

PATH_PHASE = program(
    "State x = |+>",
    "State y = path_phase(x, 1.0)",
    "State z = interfer(x, y)",
    "Measure z",
)

INDEPENDENT = program(
    "State x = |->",
    "State k = |0>",
    "State g = trace_out(k)",
    "Measure x tracing_out g",
)

ENTANGLED = program(
    "State a = |+>",
    "State b = |0>",
    "State (x, y) = cnot(a, b)",
    "State g = trace_out(y)",
    "State u = apply(H, x)",
    "Measure u tracing_out g",
)

NEW_STATE_AFTER = program(
    "State a = |+>",
    "State b = |0>",
    "State (x, y) = cnot(a, b)",
    "State g = trace_out(y)",
    "State h = trace_out(x)",
    "State z = |+>",
    "Measure z tracing_out g, h",
)

UNLISTED_VALUE = program(
    "State x = |0>",
    "plus()",
    "Measure x",
    prelude="fn plus() -> State<Qubit> {\n  return |+>\n}\n",
)

DENSITY = """DensityState<Qubit> rho = DensityState(
    RawMatrix([
        [1.0, 0.0],
        [0.0, 0.0]
    ])
)
Measure rho
"""


def inspect(capsys, tmp_path, source, *flags):
    path = tmp_path / "program.sqx"
    path.write_text(source, encoding="utf-8")
    code = cli_main(["inspect", str(path), "--seed", "0", *flags])
    captured = capsys.readouterr()
    return code, captured.out, captured.err


def amplitudes(capsys, tmp_path, source):
    code, out, err = inspect(capsys, tmp_path, source, "--steps", "--amplitudes")
    assert code == 0, err
    return out


def blocks(out):
    """Map each observed source line number to the text of its block."""

    found = {}
    for chunk in out.split("--- line ")[1:]:
        number, _, body = chunk.partition(":")
        found[int(number)] = body.partition("\n")[2]
    return found


def table(block):
    """Return (header cells, row cells) of the amplitude table of one block."""

    lines = block.partition("# amplitudes\n")[2].splitlines()
    cells = [line.split("\t") for line in lines if "\t" in line]
    return cells[0], cells[1:]


def test_a01_opposite_signs(capsys, tmp_path):
    header, rows = table(blocks(amplitudes(capsys, tmp_path, NEGATIVE))[2])
    assert header == ["x", "amplitude", "mass"]
    assert rows == [["0", HALF, "0.500000"], ["1", MINUS, "0.500000"]]


def test_a02_one_table_with_only_occurring_assignments(capsys, tmp_path):
    out = amplitudes(capsys, tmp_path, PAIR)
    block = blocks(out)[4]
    assert block.count("# amplitudes") == 1
    header, rows = table(block)
    assert header == ["x", "y", "amplitude", "mass"]
    assert rows == [["0", "0", HALF, "0.500000"], ["1", "1", HALF, "0.500000"]]


def test_a03_path_phase_has_its_own_column(capsys, tmp_path):
    header, rows = table(blocks(amplitudes(capsys, tmp_path, PATH_PHASE))[3])
    assert header == ["x", "y", "amplitude", "mass", "path_phase(y)"]
    factor = "+0.540302+0.841471i"  # e^{i}
    assert rows == [
        ["0", "0", HALF, "0.500000", factor],
        ["1", "1", HALF, "0.500000", factor],
    ]


def test_a04_independent_discard_keeps_relative_phase(capsys, tmp_path):
    header, rows = table(blocks(amplitudes(capsys, tmp_path, INDEPENDENT))[4])
    assert header == ["g", "x", "amplitude", "mass"]
    assert [row[1:3] for row in rows] == [["0", HALF], ["1", MINUS]]


def test_a05_entangled_discard_withholds_from_there_on(capsys, tmp_path):
    out = amplitudes(capsys, tmp_path, ENTANGLED)
    found = blocks(out)
    assert "# amplitudes" in found[4] and MIXED not in found[4]
    for line in (5, 6):
        assert MIXED in found[line]
        assert "# amplitudes" not in found[line]
    _, plain, _ = inspect(capsys, tmp_path, ENTANGLED, "--steps")
    for line, block in blocks(plain).items():
        assert found[line].startswith(block), line


def test_a05_a_later_pure_state_stays_withheld(capsys, tmp_path):
    found = blocks(amplitudes(capsys, tmp_path, NEW_STATE_AFTER))
    assert MIXED in found[7] and "# amplitudes" not in found[7]


def test_a05_hidden_names_are_never_printed(capsys, tmp_path):
    assert "%env" not in amplitudes(capsys, tmp_path, ENTANGLED)


def test_a06_density_state_contents_are_not_shown(capsys, tmp_path):
    out = amplitudes(capsys, tmp_path, DENSITY)
    assert "rho: mixed state, contents not shown" in out
    assert "# amplitudes" not in out


def test_a07_amplitudes_without_steps_is_rejected(capsys, tmp_path):
    code, out, err = inspect(capsys, tmp_path, NEGATIVE, "--amplitudes")
    assert code != 0
    assert "E_AMPLITUDES_REQUIRES_STEPS" in err
    assert "# inspect" not in out


def test_a08_without_the_option_nothing_is_added(capsys, tmp_path):
    code, out, _ = inspect(capsys, tmp_path, ENTANGLED, "--steps")
    assert code == 0
    assert "amplitude" not in out


def test_a09_option_does_not_sample(capsys, tmp_path, monkeypatch):
    monkeypatch.setattr(
        Evaluator, "_measure", lambda *a, **k: pytest.fail("sampled a value")
    )
    amplitudes(capsys, tmp_path, PAIR)


def test_a09_observed_distribution_equals_a_normal_run():
    class Recorder:
        def after_statement(self, observation):
            pass

    def run(**kwargs):
        compiled = compile_source(PATH_PHASE)
        return Evaluator(seed=0, **kwargs).run_canonical_unit(
            compiled.unit, semantic_ir=compiled.scientific_semantic_ir
        )

    assert run(observer=Recorder()).measure.marginal == pytest.approx(
        run().measure.marginal
    )


def test_a10_rows_that_differ_only_in_an_unlisted_value(capsys, tmp_path):
    found = blocks(amplitudes(capsys, tmp_path, UNLISTED_VALUE))
    assert "# amplitudes" in found[5]
    assert UNLISTED in found[6] and "# amplitudes" not in found[6]
