"""LISS-0630: names that start with `__` are reserved (ADR 0237).

Acceptance: docs/specs/staqex-reserved-name-prefix.md
"""

from __future__ import annotations

import pytest

from compiler.staqex.cli import main as cli_main
from compiler.staqex.compilation.result import HARD_CODES
from compiler.staqex.pipeline import compile_path, compile_source

CODE = "RESERVED_NAME_PREFIX"

REPORTED = """// staqex-lane: circuit
pub fn main() -> Unit {
  QubitRegister<2> reg = system()
  State __register_reg_0 = |0>
  ForEach q in reg {
    apply(X, q)
  }
  Measure __register_reg_0
}
"""


def program(*statements, prelude=""):
    body = "".join(f"  {statement}\n" for statement in statements)
    return f"// staqex-lane: circuit\n{prelude}pub fn main() -> Unit {{\n{body}}}\n"


# One program per kind of declaration; NAME is replaced by the name under test.
DECLARATIONS = {
    "state": program("State NAME = |0>", "Measure NAME"),
    "register": program(
        "QubitRegister<1> NAME = system()",
        "ForEach q in NAME {",
        "  apply(X, q)",
        "}",
        "State a = |0>",
        "Measure a",
    ),
    "loop_variable": program(
        "QubitRegister<1> reg = system()",
        "ForEach NAME in reg {",
        "  apply(X, NAME)",
        "}",
        "State a = |0>",
        "Measure a",
    ),
    "operator": program(
        "Operator NAME = X", "State a = |0>", "State b = apply(NAME, a)", "Measure b"
    ),
    "function": program(
        "State a = NAME()",
        "Measure a",
        prelude="fn NAME() -> State<Qubit> {\n  return |0>\n}\n",
    ),
    "parameter": program(
        "State a = |0>",
        "State b = same(a)",
        "Measure b",
        prelude="fn same(NAME: State<Qubit>) -> State<Qubit> {\n  return NAME\n}\n",
    ),
}


def reserved(compiled):
    return [d for d in compiled.diagnostics if d.get("code") == CODE]


def hard(compiled):
    return [d for d in compiled.diagnostics if d.get("code") in HARD_CODES]


@pytest.mark.parametrize("command", ["check", "run", "emit-qasm"])
def test_n01_reported_program_is_rejected(capsys, tmp_path, command):
    path = tmp_path / "program.sqx"
    path.write_text(REPORTED, encoding="utf-8")
    code = cli_main([command, str(path)])
    captured = capsys.readouterr()
    assert code != 0
    assert f"{CODE}:4:" in captured.err or f"{CODE}: `__register_reg_0`" in captured.err
    assert "OPENQASM" not in captured.out
    assert captured.out.strip() == ""


@pytest.mark.parametrize("kind", DECLARATIONS)
def test_n02_every_kind_of_declaration(kind):
    compiled = compile_source(DECLARATIONS[kind].replace("NAME", "__n"))
    assert reserved(compiled), compiled.diagnostics
    assert CODE in {d["code"] for d in hard(compiled)}


def test_n03_a_reference_alone_is_rejected():
    compiled = compile_source(program("State a = |0>", "Measure __missing"))
    assert [d["line"] for d in reserved(compiled)] == [4]


def test_n04_imported_module_is_covered(tmp_path):
    domain = tmp_path / "domain"
    domain.mkdir()
    (domain / "scores.sqx").write_text(
        "package demo.domain\n\npub fn twice(__v: Float) -> Float {\n"
        "  return __v * 2.0\n}\n",
        encoding="utf-8",
    )
    main = tmp_path / "main.sqx"
    main.write_text(
        "package demo\nimport demo.domain.scores.{twice}\n"
        "pub fn main() -> Unit {\n  Float p = twice(1.0)\n"
        "  State s = Dirac(p)\n  Measure s\n}\n",
        encoding="utf-8",
    )
    compiled = compile_path(str(main))
    assert reserved(compiled), compiled.diagnostics


@pytest.mark.parametrize("name", ["_u", "a__b", "u__"])
@pytest.mark.parametrize("kind", DECLARATIONS)
def test_n05_other_underscores_stay_allowed(kind, name):
    compiled = compile_source(DECLARATIONS[kind].replace("NAME", name))
    assert hard(compiled) == []


def test_n06_comments_and_strings_are_unaffected():
    source = program(
        "// __in_a_comment",
        'String label = "__in_a_string"',
        "State a = |0>",
        "Measure a",
    )
    compiled = compile_source(source)
    assert reserved(compiled) == [] and hard(compiled) == []
