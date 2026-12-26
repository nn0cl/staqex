"""LISS-0604: the retained modules work without the retired implementations."""

import ast
import importlib
import inspect
import io
from pathlib import Path
import pickle
import pkgutil
import subprocess
import sys

import pytest


ROOT = Path(__file__).resolve().parents[1]
PREFIX = "compiler.staqex."
OWNERS = {
    "ast_nodes_legacy": "ast_nodes",
    "hir_legacy": "hir",
    "finite_binder_legacy": "finite_binder",
    "quantum_semantic_ir_legacy": "quantum_semantic_ir",
    "pipeline_legacy": "pipeline",
    "scientific_semantic.legacy": "scientific_semantic_ir",
    "backend.qasm.lowering.legacy": "backend.qasm.lower",
    "runtime.evaluation.legacy_control_binding": "runtime.evaluation.compatibility",
}
# The compatibility module defines its own installers; the others only re-export.
REEXPORT_ONLY = tuple(name for name in OWNERS.values() if not name.endswith("compatibility"))
# Re-exported under the facade's module name for pickle identity (LISS-0596).
FACADE_NAMED = {"Ty", "ParseError"}

GATE = "tests/fixtures/semantic_consumer_migration/ordinary_gate.sqx"
EVOLUTION = "tests/fixtures/semantic_core/hamiltonian_evolution.sqx"


def load(name):
    return importlib.import_module(PREFIX + name)


def public_objects(name):
    """Public classes and functions a module exposes from this package."""
    return {
        key: value for key, value in vars(load(name)).items()
        if not key.startswith("_") and (inspect.isclass(value) or inspect.isfunction(value))
        and value.__module__.startswith(PREFIX)
    }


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


@pytest.mark.parametrize("order", ["old-first", "public-first"])
def test_m02_cold_import_contracts(order):
    program = """
import importlib, sys
sys.path.insert(0, sys.argv[1])
for name in sys.argv[2:]:
    importlib.import_module('compiler.staqex.' + name)
"""
    names = list(OWNERS.values())
    if order == "public-first":
        names.reverse()
    subprocess.run([sys.executable, "-IB", "-c", program, str(ROOT), *names], check=True)


def test_m03_historical_class_references_and_values():
    for name in OWNERS.values():
        for key, value in public_objects(name).items():
            if inspect.isclass(value):
                assert pickle.loads(pickle.dumps(value)) is value, (name, key)


def test_m04_compilation_and_runtime():
    # Recorded from the output that the LISS-0604 comparison verified.
    gate, evolution, rejected, job = observable(ROOT)
    assert gate[3] == (
        'OPENQASM 3.0;\ninclude "stdgates.inc";\n// Staqex QASM3Emitter (Phase 4.1)\n'
        "qubit[1] q;\nbit[1] c;\nh q[0];  // canonical H\nh q[0];  // canonical H\n"
        "c[0] = measure q[0];  // terminal measure\n"
    )
    assert evolution[3:] == [
        "", ["E_QPU_CANONICAL_PROVENANCE: no executable canonical evolution projection is available"],
    ]
    assert [row["code"] for row in rejected] == [
        "LINEAR_IMPLICIT_DISCARD", "QSEM_FINITE_EVIDENCE_MISSING",
        "QSEM_APPROXIMATION_OBLIGATION_MISSING",
    ]
    assert job[0].startswith("(MeasurementEnvelope(value=0, ") and job[1] == "0\n"


@pytest.mark.parametrize("name", OWNERS)
def test_m01_m07_retained_paths_have_no_implementation(name):
    retired = ROOT / "compiler/staqex" / (name.replace(".", "/") + ".py")
    assert not retired.exists()
    public = OWNERS[name]
    if public in REEXPORT_ONLY:
        path = ROOT / "compiler/staqex" / (public.replace(".", "/") + ".py")
        defined = [n.name for n in ast.parse(path.read_bytes()).body
                   if isinstance(n, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))]
        assert not defined, f"{public}: {defined}"


def test_m05_binding_identity():
    evaluator = load("runtime.evaluator").Evaluator
    assert evaluator._bind_when is load("runtime.evaluation.compatibility").bind_when
    assert load("pipeline").Parser is load("parser").Parser


def test_ast_identity_and_forward_annotations():
    import typing

    public = load("ast_nodes")
    model = load("ast_model")
    classes = {}
    for info in pkgutil.iter_modules(model.__path__):
        module = load("ast_model." + info.name)
        classes.update({
            key: value for key, value in vars(module).items()
            if inspect.isclass(value) and value.__module__ == module.__name__
        })
    assert classes
    for key in (*classes, "Expr", "OpExpr", "Stmt", "Visibility"):
        assert getattr(model, key) is getattr(public, key)
    for key, cls in classes.items():
        assert getattr(inspect.getmodule(cls), key) is cls
        assert inspect.getsource(cls)
        assert pickle.loads(pickle.dumps(cls)) is cls
        assert set(typing.get_type_hints(cls)) == set(cls.__annotations__)


def test_m08_public_ast_without_old_module():
    script = '''
import sys
import pickle
import typing
sys.path.insert(0, sys.argv[1])
old = sys.argv[2]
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
    subprocess.run([sys.executable, "-I", "-B", "-c", script, str(ROOT), PREFIX + next(iter(OWNERS))], check=True)


@pytest.mark.parametrize("name", list(OWNERS)[1:])
def test_remaining_owners_and_saved_globals(name):
    public = OWNERS[name]
    objects = public_objects(public)
    assert objects
    for key, value in objects.items():
        assert vars(importlib.import_module(value.__module__))[value.__name__] is value, key
        if key not in FACADE_NAMED:
            assert inspect.getsource(value), key
        assert pickle.loads(pickle.dumps(value)) is value, key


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
