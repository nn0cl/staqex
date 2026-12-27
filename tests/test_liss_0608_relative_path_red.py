"""LISS-0608: a relative `.sqx` entry path runs like the absolute one."""

from dataclasses import replace
from io import StringIO
from pathlib import Path

import pytest

from compiler.staqex.cli import main as cli_main
from compiler.staqex.host import submit_path
from compiler.staqex.pipeline import compile_path
from compiler.staqex.run import run_path
from compiler.staqex.runtime.evaluation.errors import KernelDiagnosticError
from compiler.staqex.runtime.evaluator_canonical import (
    _validate_canonical_semantic_ir,
)

ROOT = Path(__file__).resolve().parents[1]
RELATIVE = "examples/basics/B16_effect_marking/effect_marking.sqx"
ABSOLUTE = str(ROOT / RELATIVE)


@pytest.fixture(autouse=True)
def repository_cwd(monkeypatch):
    monkeypatch.chdir(ROOT)


def cli_output(capsys, command, path):
    code = cli_main([command, path, "--seed", "0"])
    captured = capsys.readouterr()
    return code, captured.out, captured.err


@pytest.mark.parametrize("command", ("run", "inspect"))
def test_cli_accepts_relative_path(capsys, command):
    absolute = cli_output(capsys, command, ABSOLUTE)
    assert absolute[0] == 0 and absolute[1]
    assert cli_output(capsys, command, RELATIVE) == absolute


def test_run_path_accepts_relative_path():
    outputs = []
    for path in (ABSOLUTE, RELATIVE):
        stream = StringIO()
        result = run_path(path, seed=0, stdout=stream)
        assert result.compile_ok
        outputs.append(stream.getvalue())
    assert outputs[0] and outputs[0] == outputs[1]


def test_host_submission_accepts_relative_path():
    outputs = []
    for path in (ABSOLUTE, RELATIVE):
        stream = StringIO()
        job = submit_path(path, settings={"seed": 0}, stdout=stream)
        outputs.append((job.status(), stream.getvalue()))
    assert outputs[0][1] and outputs[0] == outputs[1]


@pytest.mark.parametrize("source_id", (RELATIVE, "synthetic", "/abs/not-sqx.txt"))
def test_unrecognised_source_identity_is_still_rejected(source_id):
    semantic_ir = compile_path(ABSOLUTE).scientific_semantic_ir
    with pytest.raises(KernelDiagnosticError):
        _validate_canonical_semantic_ir(replace(semantic_ir, source_id=source_id))
