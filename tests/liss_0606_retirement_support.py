"""Legacy-name audit helpers and cold probes for C01–C06."""

import ast
import copy
import importlib
import inspect
import json
import pickle
import re
import subprocess
import sys
import textwrap
import types
from pathlib import Path
from unittest.mock import patch


REPOSITORY = Path(__file__).resolve().parents[1]
PREFIX = "compiler.staqex."
NAMES = (
    "ast_nodes_legacy", "hir_legacy", "finite_binder_legacy",
    "quantum_semantic_ir_legacy", "pipeline_legacy", "scientific_semantic.legacy",
    "backend.qasm.lowering.legacy", "runtime.evaluation.legacy_control_binding",
)
RETIRED = {PREFIX + name for name in NAMES}
RETIRED_PATHS = frozenset(name.replace(".", "/") + ".py" for name in RETIRED)
PUBLIC = (
    "ast_nodes", "hir", "finite_binder", "quantum_semantic_ir", "pipeline",
    "scientific_semantic_ir", "backend.qasm.lower", "runtime.evaluation.compatibility",
)


def imported_names(node, package):
    if isinstance(node, ast.Import):
        return {alias.name for alias in node.names}
    base = importlib.util.resolve_name("." * node.level + (node.module or ""), package)
    return {base, *(base + "." + alias.name for alias in node.names)}


def static_text(node):
    """Resolve literal concatenation without evaluating generated code."""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        left, right = static_text(node.left), static_text(node.right)
        if left is not None and right is not None:
            return left + right
    return None


def generated_reference(text, package, pattern):
    """Inspect generated import statements without executing the payload."""
    if "import " not in text or not pattern.search(text):
        return False
    try:
        statements = ast.parse(textwrap.dedent(text))
    except (SyntaxError, ValueError):
        # A fragment may become executable when joined to a larger script.
        return True
    for node in ast.walk(statements):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            try:
                if imported_names(node, package) & RETIRED:
                    return True
            except ImportError:
                return True
        if isinstance(node, ast.Call) and node.args:
            target = static_text(node.args[0])
            if target and pattern.search(target):
                return True
    return False


def checked_probe_calls(tree):
    """Account for only the two fixed iteration sites verified by the cold probes."""
    assert len(PUBLIC) == len(RETIRED) == 8
    assert not RETIRED.intersection(PREFIX + key for key in PUBLIC)
    loops = {
        "reversed(PUBLIC) if reverse else PUBLIC": "importlib.import_module(PREFIX + name)",
        "sorted(RETIRED)": "importlib.import_module(name)",
    }
    checked = set()
    for loop in ast.walk(tree):
        if not isinstance(loop, ast.For) or ast.unparse(loop.target) != "name":
            continue
        expected = loops.get(ast.unparse(loop.iter))
        if expected:
            call, = [n for n in ast.walk(loop)
                     if isinstance(n, ast.Call) and ast.unparse(n) == expected]
            checked.add(call)
    assert len(checked) == 2
    return checked


def check_retired_names(root):
    """Reject old modules and package aliases even when ignored or staged away."""
    paths = sorted(RETIRED_PATHS | {path[:-3] for path in RETIRED_PATHS})
    tracked = set()
    for command in (("ls-tree", "--name-only", "-z", "HEAD"), ("ls-files", "-z")):
        output = subprocess.check_output(["git", *command, "--", *paths], cwd=root, text=True)
        tracked |= set(output.split("\0"))
    for path in sorted(RETIRED_PATHS):
        for name in (path, path[:-3]):
            target = Path(root) / name
            if (target.exists() or target.is_symlink() or name in tracked
                    or any(entry.startswith(name + "/") for entry in tracked)):
                raise AssertionError(("restored", path))


class DenyOld:
    def __init__(self):
        self.attempts = []

    def find_spec(self, fullname, path=None, target=None):
        if fullname in RETIRED:
            self.attempts.append(fullname)
            raise ModuleNotFoundError(fullname, name=fullname)


def contract(reverse):
    result = {}
    for name in reversed(PUBLIC) if reverse else PUBLIC:
        module = importlib.import_module(PREFIX + name)
        names = sorted(key for key in vars(module) if not key.startswith("_"))
        signatures = {}
        for key in names:
            value = getattr(module, key)
            if inspect.isfunction(value) or inspect.isclass(value):
                try:
                    sig = re.sub("0x[0-9a-fA-F]+", "ADDR", str(inspect.signature(value)))
                except (ValueError, TypeError):
                    sig = None
                signatures[key] = [value.__module__, value.__qualname__, sig]
        result[name] = [names, signatures, getattr(module, "__all__", None)]
    from compiler.staqex import ast_nodes, finite_binder, binder_lowering
    from compiler.staqex.ast_model import atoms
    from compiler.staqex.runtime.evaluation import when_binding
    from compiler.staqex.runtime.evaluator import Evaluator

    assert ast_nodes.LitInt is atoms.LitInt
    assert Evaluator._bind_when is when_binding.bind_when
    for key in ("_collect_float_arrays", "_contains_binder",
                "_host_placeholder_keys", "_lower_operator_expr"):
        assert getattr(finite_binder, key) is getattr(binder_lowering, key)
    return result


def behavior():
    import pytest
    from tests import test_liss_0604_legacy_migration as migration
    from tests import test_liss_0580_legacy_when_binding_red as binding

    with pytest.MonkeyPatch.context() as changes:
        binding.test_canonical_control_mixture_fallback_reaches_legacy_when_binding(changes)
    return migration.observable(REPOSITORY)


def consumer_events():
    from contextlib import ExitStack
    from compiler.staqex import finite_binder, parser, pipeline, unitarity_check
    from compiler.staqex.compilation import analysis, entrypoints
    from compiler.staqex.scientific_semantic import assembly

    assert entrypoints.ParseError is parser.ParseError
    events = []
    units = []

    def observe(module, key, expected):
        original = getattr(module, key)
        assert original is expected

        def call(first, *args, **kwargs):
            events.append(key)
            if key != "Parser":
                units.append(first)
            return original(first, *args, **kwargs)

        return patch.object(module, key, call)

    source = """package t
    pub fn main() -> Unit {
        QubitRegister<3> register = system()
        Operator H = Sigma (i In 0..1) { 1.0 * Z[i] * Z[next(i)] }
        State<Int> observed = Coin()
        Measure observed
    }
    """
    with ExitStack() as stack:
        stack.enter_context(observe(entrypoints, "Parser", parser.Parser))
        stack.enter_context(observe(analysis, "check_unitarity", unitarity_check.check_unitarity))
        for key in ("lower_finite_binders", "lower_finite_binder_operators"):
            stack.enter_context(observe(assembly, key, getattr(finite_binder, key)))
        result = pipeline.compile_source(source)
    assert result.ok, result.diagnostics
    assert sorted(events) == sorted([
        "Parser", "check_unitarity", "lower_finite_binders", "lower_finite_binder_operators"
    ])
    assert all(unit is result.unit for unit in units)
    error = parser.ParseError("probe", 7, 9, code="BOUNDARY")
    with patch.object(entrypoints, "Parser", side_effect=error):
        failed = pipeline.compile_source(source)
    assert failed.unit is None
    assert failed.diagnostics == [
        {"code": "BOUNDARY", "line": 7, "col": 9, "message": "probe"}
    ]
    with patch.object(analysis, "check_unitarity", side_effect=RuntimeError("sentinel")):
        try:
            pipeline.compile_source(source)
        except RuntimeError as caught:
            assert str(caught) == "sentinel"
        else:
            raise AssertionError("unitarity exception swallowed")
    return events


def current_values():
    from compiler.staqex.ast_nodes import LitInt, Span
    from compiler.staqex.parser import ParseError
    from compiler.staqex.runtime.evaluator import PartialValue

    error = ParseError("invalid", 4, 9, code="E")
    error.extra = ["context"]
    for operation in (copy.copy, copy.deepcopy, lambda x: pickle.loads(pickle.dumps(x))):
        other = operation(error)
        assert type(other) is ParseError and other is not error
        assert other.args == error.args and vars(other) == vars(error)
    partial = PartialValue("f", [LitInt(7, Span(1, 2)), None])
    assert PartialValue.__module__ == "compiler.staqex.runtime.evaluator"
    restored = pickle.loads(pickle.dumps(partial))
    assert type(restored) is PartialValue and restored == partial
    return True


def run(root, mode):
    # Only the selected compiler is on sys.path. Load repository tests as a package.
    sys.path.insert(0, str(root))
    tests = types.ModuleType("tests")
    tests.__path__ = [str(REPOSITORY / "tests")]
    sys.modules["tests"] = tests
    assert not RETIRED.intersection(sys.modules)
    guard = DenyOld()
    sys.meta_path.insert(0, guard)
    if mode == "controls":
        for name in sorted(RETIRED):
            try:
                importlib.import_module(name)
            except ModuleNotFoundError as error:
                assert error.name == name
            else:
                raise AssertionError(name)
        assert guard.attempts == sorted(RETIRED)
        return True
    if mode == "behavior":
        # Load the selected compiler before a test adds its own repository to sys.path.
        importlib.import_module("compiler.staqex")
        result = behavior()
    elif mode == "events":
        result = consumer_events()
    elif mode == "values":
        result = current_values()
    else:
        assert mode in ("forward", "reverse")
        result = contract(mode == "reverse")
    assert not guard.attempts and not RETIRED.intersection(sys.modules)
    for name, module in sys.modules.copy().items():
        if name.startswith(PREFIX) and getattr(module, "__file__", None):
            assert Path(module.__file__).resolve().is_relative_to(root), name
    return result


if __name__ == "__main__":
    print(json.dumps(run(Path(sys.argv[1]).resolve(), sys.argv[2]), sort_keys=True))
