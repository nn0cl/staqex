"""D01–D12: each responsibility lives in its successor and cold imports work."""

import ast
import json
from pathlib import Path
import re
import subprocess
import sys

import pytest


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
def test_cold_imports_and_behavior(reverse):
    names = list(OWNERS)
    if reverse:
        names.reverse()
    result = probe(ROOT, names)
    assert set(names) <= result.keys()
    assert result == probe(ROOT, list(OWNERS))
    # Recorded from the results that the LISS-0605 comparison verified.
    assert result["digest"] == "3f2b9739dd51749140d9b3066beee40b88e20ffd16f414c44303751402b09ea3"
    assert "status='infeasible'" in result["target"]
    assert "'TARGET_SNAPSHOT_REQUIRED'" in result["target"]
    kinds = [re.findall(r"<TokenKind\.(\w+):", row) for row in result["tokens"]]
    assert kinds == [
        ["KET", "BRA", "PIPE_OP", "OR", "ERROR", "EOF"],
        ["INT", "ERROR", "INT", "RANGE", "INT", "EOF"],
        ["ERROR", "EOF"],
        ["IDENT", "ERROR", "TENSOR_OP", "ARROW", "EOF"],
        ["EOF"],
    ]
    codes = [re.findall(r"'code': '(\w+)'", row) for row in result["tokens"]]
    assert codes == [
        ["LEX_ERROR"], ["NUMERIC_LITERAL_SEPARATOR_ERROR"], ["LEX_ERROR"],
        ["LEXICON_UNSUPPORTED_SPELLING"], [],
    ]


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
