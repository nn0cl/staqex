"""LISS-0604: executable comparisons with the last pre-migration tree."""

import ast
import dataclasses
import importlib
import inspect
import io
import json
from pathlib import Path
import pickle
import subprocess
import sys
import zipfile

import pytest


ROOT = Path(__file__).resolve().parents[1]
BASE = "699ee028189ed1282a018d34733395e52b07bcd3"
OWNERS = {
    "ast_nodes_legacy": "ast_nodes",
    "hir_legacy": "hir",
    "finite_binder_legacy": "finite_binder",
    "quantum_semantic_ir_legacy": "quantum_semantic_ir",
    "scientific_semantic.legacy": "scientific_semantic_ir",
    "backend.qasm.lowering.legacy": "backend.qasm.lower",
    "pipeline_legacy": "pipeline",
    "runtime.evaluation.legacy_control_binding": "runtime.evaluation.compatibility",
}
GATE = "tests/fixtures/semantic_consumer_migration/ordinary_gate.sqx"
EVOLUTION = "tests/fixtures/semantic_core/hamiltonian_evolution.sqx"


def source(root, name):
    return root / "compiler/staqex" / (name.replace(".", "/") + ".py")


def definitions(root, name):
    tree = ast.parse(source(root, name).read_bytes())
    return {
        node.name: node for node in tree.body
        if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))
    }


@pytest.fixture(scope="module")
def predecessor(tmp_path_factory):
    target = tmp_path_factory.mktemp("before0604")
    archive = subprocess.check_output(
        ["git", "archive", "--format=zip", BASE, "compiler", GATE, EVOLUTION],
        cwd=ROOT,
    )
    with zipfile.ZipFile(io.BytesIO(archive)) as snapshot:
        snapshot.extractall(target)
    assert sum(len(definitions(target, name)) for name in OWNERS) == 332
    return target


def load(name):
    return importlib.import_module("compiler.staqex." + name)


def contract(old_first):
    result = {}
    for old, public in OWNERS.items():
        for name in ((old, public) if old_first else (public, old)):
            module = load(name)
            names = sorted(key for key in vars(module) if not key.startswith("_"))
            signatures = {}
            for key in names:
                value = getattr(module, key)
                if inspect.isfunction(value) or inspect.isclass(value):
                    try:
                        signatures[key] = str(inspect.signature(value)).replace(
                            repr(dataclasses.MISSING), "dataclasses.MISSING"
                        )
                    except (TypeError, ValueError):
                        signatures[key] = None
            result[name] = [names, signatures, getattr(module, "__all__", None)]
    return result


def pickle_samples(root):
    classes = [
        getattr(load(name), key)
        for name in OWNERS
        for key, node in definitions(root, name).items()
        if isinstance(node, ast.ClassDef)
    ]
    assert len(classes) == 144
    model = load("ast_nodes")
    samples = [
        model.LitInt(7, model.Span(1, 2)),
        load("hir").HirSpan(2, 3),
        load("finite_binder_legacy")._Context({"i": 2}, 3),
        load("quantum_semantic_ir_legacy").SemanticId("node", "main", 1),
        load("pipeline").CompileResult(None, []),
        load("backend.qasm.lowering.legacy").EvolutionTargetProfile(),
    ]
    return pickle.dumps((classes, samples))


def observable(root):
    pipeline = load("pipeline")
    emitter = load("backend.qasm.emitter").QASM3Emitter()
    result = []
    for fixture in (GATE, EVOLUTION):
        text = (root / fixture).read_text()
        compiled = pipeline.compile_source(text)
        assert compiled.ok == (fixture == GATE), compiled.diagnostics
        semantic = compiled.scientific_semantic_ir
        output = emitter.emit_unit(compiled.unit, semantic_ir=semantic)
        assert output.ok == (fixture == GATE)
        if fixture == EVOLUTION:
            assert output.qasm == "" and output.circuit.gates == []
        result.append([
            repr(compiled.unit), repr(compiled.diagnostics),
            load("scientific_semantic_ir").semantic_fingerprint(semantic),
            output.qasm, output.notes,
        ])
    rejected = pipeline.compile_source(
        "package t\npub fn main() -> Unit { State psi = missing }"
    )
    assert rejected.diagnostics
    result.append(rejected.diagnostics)
    stdout = io.StringIO()
    job = load("host").run_source(
        (root / GATE).read_text(), settings={"target": "local", "seed": 0}, stdout=stdout
    )
    assert job.measurements
    result.append([repr(job.measurements), stdout.getvalue(), repr(job.diagnostics)])
    return result


def probe(root, mode):
    return subprocess.check_output(
        [sys.executable, "-I", "-B", str(Path(__file__).resolve()), str(root), mode],
        cwd=root,
    )


@pytest.mark.parametrize("order", ["old-first", "public-first"])
def test_m02_cold_import_contracts(predecessor, order):
    assert json.loads(probe(ROOT, order)) == json.loads(probe(predecessor, order))


def test_m03_historical_class_references_and_values(predecessor):
    classes, samples = pickle.loads(probe(predecessor, "pickle"))
    expected = [
        getattr(load(name), key)
        for name in OWNERS
        for key, node in definitions(predecessor, name).items()
        if isinstance(node, ast.ClassDef)
    ]
    assert len(classes) == 144
    assert all(a is b for a, b in zip(classes, expected, strict=True))
    assert samples[0] == load("ast_nodes").LitInt(7, load("ast_nodes").Span(1, 2))
    assert samples[1] == load("hir").HirSpan(2, 3)
    assert samples[2].bindings == {"i": 2}
    assert samples[3].scope == "main"
    assert samples[4].unit is None and samples[4].diagnostics == []
    assert samples[5].suzuki_order == 2
    assert pickle.loads(pickle.dumps(samples)) == samples


def test_m04_compilation_and_runtime(predecessor):
    assert json.loads(probe(ROOT, "behavior")) == json.loads(probe(predecessor, "behavior"))


@pytest.mark.parametrize("name", OWNERS)
def test_m01_m07_retained_paths_have_no_implementation(predecessor, name):
    before = definitions(predecessor, name)
    current = load(name)
    for symbol in before:
        assert hasattr(current, symbol), (name, symbol)
    remaining = definitions(ROOT, name)
    assert not remaining, f"{name}: {len(remaining)} definitions still owned"


def test_m05_binding_identity():
    evaluator = load("runtime.evaluator").Evaluator
    assert evaluator._bind_when is load("runtime.evaluation.compatibility").bind_when
    assert evaluator._bind_when is load("runtime.evaluation.legacy_control_binding").bind_when
    assert load("pipeline").Parser is load("parser").Parser


if __name__ == "__main__":
    root = Path(sys.argv[1])
    sys.path.insert(0, str(root))
    mode = sys.argv[2]
    if mode == "pickle":
        sys.stdout.buffer.write(pickle_samples(root))
    elif mode == "behavior":
        print(json.dumps(observable(root), sort_keys=True))
    else:
        print(json.dumps(contract(mode == "old-first"), sort_keys=True))


def test_ast_identity_and_forward_annotations(predecessor):
    import typing

    public = load("ast_nodes")
    legacy = load("ast_nodes_legacy")
    model = load("ast_model")
    original = definitions(predecessor, "ast_nodes_legacy")
    assert len(original) == 103
    for key in (*original, "Expr", "OpExpr", "Stmt", "Visibility"):
        assert getattr(model, key) is getattr(public, key) is getattr(legacy, key)
    for key in original:
        cls = getattr(model, key)
        assert cls.__module__.startswith("compiler.staqex.ast_model")
        assert inspect.getmodule(cls) is sys.modules[cls.__module__]
        assert getattr(inspect.getmodule(cls), key) is cls
        node, = ast.parse(inspect.getsource(cls)).body
        assert ast.dump(node) == ast.dump(original[key])
        assert pickle.loads(pickle.dumps(cls)) is cls
        assert set(typing.get_type_hints(cls)) == set(cls.__annotations__)


@pytest.mark.parametrize("mutation", ["missing", "extra", "duplicate", "shim", "mixed", "alias"])
def test_m06_ast_history_fails_closed(tmp_path, mutation):
    from tests import liss_0604_ast_support as evidence

    legacy = tmp_path / evidence.LEGACY
    legacy.parent.mkdir(parents=True)
    legacy.write_bytes(evidence.original())
    (tmp_path / evidence.FACADE).write_bytes(evidence.original_facade())
    assert evidence.historical_ast(tmp_path) == evidence.original()
    legacy.write_bytes(evidence.shim())
    (tmp_path / evidence.FACADE).write_bytes(evidence.facade())
    for path, data in evidence.expected_sources().items():
        dest = tmp_path / path
        dest.parent.mkdir(exist_ok=True)
        dest.write_bytes(data)
    assert evidence.historical_ast(tmp_path) == evidence.original()
    owner = tmp_path / evidence.PREFIX / "atoms.py"
    if mutation == "missing":
        owner.unlink()
    elif mutation == "extra":
        (owner.parent / "unexpected.py").touch()
    elif mutation == "duplicate":
        owner.write_bytes(owner.read_bytes() + b"\nclass Span: pass\n")
    elif mutation == "alias":
        (tmp_path / evidence.FACADE).write_bytes(
            evidence.facade().replace(b"Span as Span", b"Var as Span")
        )
    elif mutation == "shim":
        legacy.write_bytes(legacy.read_bytes() + b"\n")
    else:
        legacy.write_bytes(evidence.original())
    with pytest.raises(AssertionError):
        evidence.historical_ast(tmp_path)


def test_m08_public_ast_without_old_module():
    script = '''
import sys
import pickle
import typing
sys.path.insert(0, sys.argv[1])
old = "compiler.staqex.ast_nodes_legacy"
assert old not in sys.modules
sys.modules[old] = None
from compiler.staqex import ast_nodes as ast
assert typing.get_type_hints(ast.LitInt)["span"] is ast.Span
value = ast.LitInt(7, ast.Span(1, 2))
data = pickle.dumps(value)
assert old.encode() not in data
assert pickle.loads(data) == value
try:
    __import__(old)
except ModuleNotFoundError as error:
    assert error.name == old
else:
    raise AssertionError("legacy import control failed")
'''
    subprocess.run([sys.executable, "-I", "-B", "-c", script, str(ROOT)], check=True)


def test_m06_inherited_typechecker_copies_ast_model(tmp_path):
    from tests import liss_0590_guard_support as inherited
    from tests import liss_0604_ast_support as evidence

    root = inherited.make_shape(tmp_path / "typechecker", False)
    assert evidence.model_paths(root) == evidence.ADDED
    owner = root / evidence.PREFIX / "atoms.py"
    owner.write_bytes(b"# unexpected model")
    with pytest.raises(AssertionError, match="AST model drift"):
        inherited.make_shape(root, False)
    assert owner.read_bytes() == b"# unexpected model"


@pytest.mark.parametrize("name", list(OWNERS)[1:])
def test_remaining_owners_and_saved_globals(predecessor, name):
    symbols = sorted(definitions(predecessor, name))
    program = """
import importlib, json, pickle, sys
sys.path.insert(0, sys.argv[1])
module = importlib.import_module("compiler.staqex." + sys.argv[2])
sys.stdout.buffer.write(pickle.dumps([getattr(module, n) for n in json.loads(sys.argv[3])]))
"""
    data = subprocess.check_output(
        [sys.executable, "-IB", "-c", program, str(predecessor), name, json.dumps(symbols)]
    )
    for key, value in zip(symbols, pickle.loads(data), strict=True):
        assert getattr(load(name), key) is value
        assert value.__module__ != "compiler.staqex." + name
        assert vars(importlib.import_module(value.__module__))[key] is value
        assert inspect.getsource(value)
        assert pickle.loads(pickle.dumps(value)) is value


def test_successors_run_without_any_old_module():
    program = """
import importlib, sys
sys.path.insert(0, sys.argv[1])
for name in sys.argv[2:]:
    sys.modules['compiler.staqex.' + name] = None
from compiler.staqex.pipeline import compile_source
from compiler.staqex.backend.qasm import lower
from compiler.staqex.runtime import evaluator
compile_source(open(sys.argv[1] + '/tests/fixtures/semantic_consumer_migration/ordinary_gate.sqx').read())
for name in sys.argv[2:]:
    try:
        importlib.import_module('compiler.staqex.' + name)
    except ModuleNotFoundError:
        continue
    raise AssertionError(name)
"""
    subprocess.run([sys.executable, "-IB", "-c", program, str(ROOT), *OWNERS], check=True)


@pytest.mark.parametrize("mutation", ["missing", "drift", "old"])
def test_remaining_history_requires_complete_migration(tmp_path, mutation):
    from tests import liss_0604_history as history

    fingerprint = "compiler/staqex/scientific_semantic/fingerprint.py"
    for path in history.ADDED | history.CHANGED | {fingerprint}:
        target = tmp_path / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((ROOT / path).read_bytes())
    assert history.owner_paths(tmp_path) == history.ADDED
    path = sorted(history.ADDED)[0]
    if mutation == "missing":
        (tmp_path / path).unlink()
    elif mutation == "drift":
        (tmp_path / path).write_bytes(b"# drift")
    else:
        path = "compiler/staqex/hir.py"
        (tmp_path / path).write_bytes(history.original(path))
    with pytest.raises(AssertionError):
        history.owner_paths(tmp_path)
