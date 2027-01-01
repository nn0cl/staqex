"""R01–R08 statements in `main` are never skipped (LISS-0629)."""

import contextlib
import io

import pytest

from compiler.staqex.cli import main as cli_main
from compiler.staqex.pipeline import compile_source
from compiler.staqex.runtime.evaluator import Evaluator

ID = "fn id(a: State) -> State {\n    return a\n}\n"
UNUSED_CLASS = "class Unused {\n    val tag: Float\n}\n"
CALL_ID = "State u = |0>\nState u2 = id(u)\n"
PIPE_ID = "State u = |0>\nState u2 = u |> id\n"

# `u2` of CALL_ID / PIPE_ID is traced out so that `check` accepts the program.
TRACE_CALL = "x tracing_out u2"

APPLY_X = "State x = |0>\napply(X, x)\n"
CAPPLY_X = "State x = |0>\nState k = |1>\ncapply(k, X, x)\n"
FOREACH_ON_STATE = (
    "QubitRegister<1> reg = system()\n"
    "State x = |0>\n"
    "ForEach q in reg {\n"
    "    apply(X, x)\n"
    "}\n"
)
FAILING_PROJECT = (
    "State z = |0>\n"
    "State x = |+>\n"
    "State r = apply(H, x)\n"
    "State r2 = apply(H, r)\n"
    "Operator P = |1><1|\n"
    "State s = project r2 onto P\n"
)
INSPECT_ONLY = "State x = |1>\nState w = |1>\nState seen = Inspect(w)\n"
SNAPSHOT = "State x = |1>\nSnapshot x to stdout\n"
EVOLVE_ONLY = "State evolved = Evolve (0) times 1 { 0 }\n"


def program(body, declarations="", measure="x"):
    lines = "".join(f"    {line}\n" for line in body.splitlines())
    return (
        "// staqex-lane: circuit\n"
        + declarations
        + "pub fn main() -> Unit {\n"
        + lines
        + f"    Measure {measure}\n"
        + "}\n"
    )


def evaluate(source):
    compiled = compile_source(source)
    assert compiled.ok, compiled.diagnostics
    return Evaluator(seed=1).run_canonical_unit(
        compiled.unit,
        semantic_ir=compiled.scientific_semantic_ir,
        stdout=io.StringIO(),
    )


def command(tmp_path, name, source):
    """(exit code, stdout, stderr) of a CLI command; a traceback fails the test."""
    path = tmp_path / "program.sqx"
    path.write_text(source, encoding="utf-8")
    args = [name, str(path)]
    if name == "run":
        args += ["--seed", "1"]
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = cli_main(args)
    return code, out.getvalue(), err.getvalue()


@pytest.mark.parametrize("declaration", [ID, UNUSED_CLASS], ids=["fn", "class"])
@pytest.mark.parametrize(
    ("body", "measure"),
    [(APPLY_X, "x"), (CAPPLY_X, "x tracing_out k")],
    ids=["apply", "capply"],
)
def test_r01_a_declaration_does_not_drop_an_apply_statement(
    declaration, body, measure
):
    assert evaluate(program(body, declaration, measure)).measure.value == 1


def test_r02_a_pipe_does_not_drop_an_apply_statement():
    source = program(APPLY_X + PIPE_ID, ID, TRACE_CALL)

    assert evaluate(source).measure.value == 1


def test_r03_foreach_is_not_skipped_when_a_function_is_declared(tmp_path):
    expected = command(tmp_path, "run", program(FOREACH_ON_STATE))
    assert expected[0] != 0, expected

    assert command(tmp_path, "run", program(FOREACH_ON_STATE, ID)) == expected


def test_r04_a_failing_projection_is_not_skipped(tmp_path):
    # `check` reports the unread `s` (LINEAR_IMPLICIT_DISCARD); `run` accepts it.
    # Naming `s` in `tracing_out` would evaluate it and hide the defect.
    expected = command(tmp_path, "run", program(FAILING_PROJECT, measure="z"))
    assert expected[0] != 0, expected
    assert "project" in expected[2]

    called = program(CALL_ID + FAILING_PROJECT, ID, measure="z tracing_out u2")

    assert command(tmp_path, "run", called) == expected


@pytest.mark.parametrize("body", [INSPECT_ONLY, SNAPSHOT], ids=["inspect", "snapshot"])
def test_r05_observation_output_is_not_dropped(tmp_path, body):
    expected = command(tmp_path, "run", program(body))
    silent = command(tmp_path, "run", program("State x = |1>\n"))
    assert expected[0] == 0, expected
    assert expected[1:] != silent[1:], "the observation must write something"

    called = program(CALL_ID + body, ID, TRACE_CALL)

    assert command(tmp_path, "run", called) == expected


@pytest.mark.parametrize(
    "source",
    [
        program("State x = |1>\n" + CALL_ID, ID, TRACE_CALL),
        program("State x = |1>\n" + PIPE_ID, ID, TRACE_CALL),
        program(EVOLVE_ONLY, measure="evolved"),
    ],
    ids=["fn", "pipe", "evolution"],
)
def test_r06_inspect_ends_without_a_traceback(tmp_path, source):
    code, out, err = command(tmp_path, "inspect", source)

    assert code == 0, err
    assert out


def without_main(expression):
    return (
        "// staqex-lane: circuit\n"
        + ID
        + "pub fn wrap(a: State) -> State {\n"
        + f"    return {expression}\n"
        + "}\n"
    )


@pytest.mark.parametrize("name", ["run", "inspect"])
def test_r07_a_unit_without_main_is_unaffected_by_a_pipe(tmp_path, name):
    expected = command(tmp_path, name, without_main("id(a)"))

    assert command(tmp_path, name, without_main("a |> id")) == expected


def test_r08_deferral_is_kept_where_the_rule_holds():
    source = program("State a = |1>\nState x = a |> id\n", ID)

    result = evaluate(source)

    assert result.deferred_pushforward
    assert result.measure.value == 1
