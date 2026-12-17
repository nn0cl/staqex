"""D01–D12. Use a real predecessor checkout, including its original imports."""

import ast
import io
import json
from pathlib import Path
import subprocess
import sys
import zipfile

import pytest


BASE = "e775a2687e2df5a01e7efbb16b55e1f9b0a459ec"
ROOT = Path(__file__).resolve().parents[1]
OWNERS = {
    "backend.qasm.emitter": ("emit_qpu_program", "program"),
    "runtime.evaluator": ("_eval_set_comprehension", "classical"),
    "qpu_ir": ("_canonical_value", "fingerprint"),
    "cli": ("cmd_run", "local"),
    "runtime.evaluation.observation": ("_bind_mixed_state", "mixed"),
    "modules": ("_collect_free_call_names", "references"),
    "target_routing": ("_shortest_path", "layout"),
    "runtime.evaluation.operators": ("resolve_operator_factory_call", "factories"),
    "lexer": ("_number", "literals"),
    "runtime.hamiltonian": ("_eval_fock", "fock"),
}


@pytest.fixture(scope="module")
def predecessor(tmp_path_factory):
    directory = tmp_path_factory.mktemp("liss0605")
    raw = subprocess.check_output(
        ["git", "archive", "--format=zip", BASE, "compiler"], cwd=ROOT
    )
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        archive.extractall(directory)
    return directory


def probe(root, names):
    return json.loads(subprocess.check_output(
        [sys.executable, "-IB", str(Path(__file__).resolve()), str(root), *names],
        cwd=root,
    ))


def snapshot(names):
    import importlib
    import inspect
    import pickle
    import re

    result = {}
    for name in names:
        module = importlib.import_module("compiler.staqex." + name)
        contract = {}
        for key, value in vars(module).items():
            if key.startswith("__"):
                continue
            if inspect.isclass(value) or inspect.isfunction(value):
                try:
                    signature = str(inspect.signature(value))
                except (ValueError, TypeError):
                    signature = None
                contract[key] = re.sub("0x[0-9a-fA-F]+", "ADDR", signature or "")
            elif not key.startswith("_"):
                contract[key] = type(value).__name__
            if inspect.isfunction(value) and not key.startswith("_"):
                contract[key + ".owner"] = value.__module__
            if inspect.isclass(value) and value.__module__ == module.__name__:
                assert pickle.loads(pickle.dumps(value)) is value
                contract[key + ".owner"] = value.__module__
                for method, obj in vars(value).items():
                    if isinstance(obj, (staticmethod, classmethod)):
                        obj = obj.__func__
                    if inspect.isfunction(obj):
                        contract[key + "." + method] = re.sub(
                            "0x[0-9a-fA-F]+", "ADDR", str(inspect.signature(obj))
                        )
        result[name] = contract
    from compiler.staqex import lexer, target_routing, qpu_ir, cli
    from compiler.staqex.runtime.evaluator import PartialValue
    from compiler.staqex.runtime.evaluation import partial_calls
    assert PartialValue is partial_calls.PartialValue
    result["partial"] = pickle.dumps(PartialValue("f", [None])).hex()
    result["tokens"] = [
        repr(lexer.Lexer(text).tokenize())
        for text in ("|0> <1| |> || |", "1_0 2__3 1..2", '"broken', "ψ Ψ *|* ->", "")
    ]
    result["target"] = repr(target_routing.run_target_pipeline({}, None))
    result["digest"] = qpu_ir.instruction_fingerprint(())
    result["help"] = cli.build_parser().format_help()
    return result


@pytest.mark.parametrize("reverse", [False, True])
def test_cold_imports_and_behavior(predecessor, reverse):
    names = list(OWNERS)
    if reverse:
        names.reverse()
    before = probe(predecessor, names)
    after = probe(ROOT, names)
    for name, contract in before.items():
        if name in OWNERS:
            assert {k: after[name][k] for k in contract} == contract
            assert not {k for k in after[name].keys() - contract.keys() if not k.startswith("_")}
        else:
            assert after[name] == contract


def functions(path):
    return {
        node.name: node for node in ast.walk(ast.parse(path.read_bytes()))
        if isinstance(node, ast.FunctionDef)
    }


@pytest.mark.parametrize("name", OWNERS)
def test_successor_owns_responsibility(name):
    stem = ROOT / "compiler/staqex" / name.replace(".", "/")
    symbol, family = OWNERS[name]
    original = functions(stem.with_suffix(".py"))
    if symbol.startswith("_"):
        assert symbol not in original, f"{symbol} still implemented in {name}"
    else:
        body = original[symbol].body
        statement = body[-1]
        assert len(body) == 1 + int(bool(ast.get_docstring(original[symbol])))
        assert isinstance(statement, ast.Return) and isinstance(statement.value, ast.Call)
        assert ast.unparse(statement.value.func) == "_" + family + "." + symbol
    assert symbol in functions(stem.with_name(stem.name + "_" + family + ".py"))
    for key in {"emit_unit", "tokenize", "merge_modules"} & original.keys():
        node = original[key]
        assert node.end_lineno - node.lineno + 1 < 140, key


if __name__ == "__main__":
    sys.path.insert(0, sys.argv[1])
    print(json.dumps(snapshot(sys.argv[2:])))


@pytest.mark.parametrize("mutation", ["missing", "extra", "body", "test"])
def test_exact_projection_controls(mutation):
    from hashlib import sha256
    from tests.liss_0605_history import original, require_exact

    source = "compiler/staqex/runtime/evaluator.py"
    test = "tests/test_liss_0604_legacy_migration.py"
    files = {p: original(p) for p in (source, test)}
    expected = {p: sha256(data).hexdigest() for p, data in files.items()}
    require_exact(files, expected)
    if mutation == "missing":
        del files[source]
    elif mutation == "extra":
        files["unexpected.py"] = b""
    else:
        files[test if mutation == "test" else source] += b"# drift"
    with pytest.raises(AssertionError):
        require_exact(files, expected)


def test_d11_real_history_and_mutations(tmp_path):
    from tests import liss_0605_history as history

    paths = set(history.ADDED_SHA) | set(history.CHANGED_SHA)
    for path in paths:
        target = tmp_path / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((ROOT / path).read_bytes())
    actual = {p: (tmp_path / p).read_bytes() for p in paths}
    expected = {p: history.original(p) for p in history.CHANGED_SHA}
    projected = actual.copy()
    history.project_files(tmp_path, projected)
    assert projected == expected
    with pytest.raises(AssertionError, match="unexpected"):
        history.project_files(tmp_path, dict(actual, unexpected=b""))
    for inventory in (history.ADDED_SHA, history.CHANGED_SHA):
        path = min(inventory)
        target = tmp_path / path
        target.unlink()
        with pytest.raises(AssertionError, match=path):
            history.owner_paths(tmp_path)
        target.write_bytes(actual[path] + b"# drift")
        with pytest.raises(AssertionError, match=path):
            history.owner_paths(tmp_path)
        target.write_bytes(actual[path])
    path = "tests/liss_0583_guard_support.py"
    target = tmp_path / path
    target.parent.mkdir(exist_ok=True)
    target.write_bytes((ROOT / path).read_bytes())
    assert history.historical_bytes(tmp_path, path) == history.original(path)
    target.write_bytes(target.read_bytes() + b"# drift")
    assert history.historical_bytes(tmp_path, path) == target.read_bytes()
