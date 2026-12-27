"""S07 expected ownership Red; S08 independent immutable Git preservation."""

import importlib
from pathlib import Path
import subprocess
import sys


from compiler.staqex.runtime.evaluator import Evaluator
from tests.ownership_support import ROOT, method_names, top_level_names

SUCCESSOR = "compiler/staqex/runtime/evaluation/classical_scalars.py"
EVALUATOR = "compiler/staqex/runtime/evaluator.py"


def successor():
    assert (ROOT / SUCCESSOR).is_file(), 'scalar capture successor not implemented'
    return importlib.import_module('compiler.staqex.runtime.evaluation.classical_scalars')


def test_s07_successor_owns_exact_algorithm_protocol_and_dependencies():
    module = successor()
    assert "maybe_capture_classical_scalar" in top_level_names(SUCCESSOR)
    assert module.maybe_capture_classical_scalar.__module__ == module.__name__


def test_s07_old_body_absent_and_exact_class_assignment():
    assert "_maybe_capture_classical_scalar" not in method_names(EVALUATOR, "Evaluator")


def test_s07_actual_class_and_bound_instance_identity():
    function = successor().maybe_capture_classical_scalar
    assert Evaluator._maybe_capture_classical_scalar is function
    instance = Evaluator.__new__(Evaluator)
    assert instance._maybe_capture_classical_scalar.__func__ is function
    assert instance._maybe_capture_classical_scalar.__self__ is instance
    assert not isinstance(Evaluator.__dict__['_maybe_capture_classical_scalar'], (staticmethod, classmethod))


def test_s07_both_cold_requested_import_orders_and_actual_consumer_imports():
    successor()
    facade = 'compiler.staqex.runtime.evaluator'
    moved = 'compiler.staqex.runtime.evaluation.classical_scalars'
    for order in [(facade, moved), (moved, facade)]:
        code = (
            'import importlib\n'
            f'a=importlib.import_module({order[0]!r}); b=importlib.import_module({order[1]!r})\n'
            f'e=importlib.import_module({facade!r}); s=importlib.import_module({moved!r})\n'
            'assert e.Evaluator._maybe_capture_classical_scalar is s.maybe_capture_classical_scalar\n'
            'from compiler.staqex.runtime.evaluation import execution,observation\n'
            'from compiler.staqex.runtime.joint import Joint\n'
            'o=e.Evaluator.__new__(e.Evaluator); o.scalars={}\n'
            'assert o._maybe_capture_classical_scalar.__self__ is o\n'
            'assert o._maybe_capture_classical_scalar(Joint.unit().bind_const("x",2),"x") is None\n'
            'assert o.scalars=={"x":2.0}\n'
        )
        result = subprocess.run([sys.executable, '-c', code], cwd=ROOT,
                                capture_output=True, text=True, timeout=30)
        assert result.returncode == 0, result.stdout + result.stderr
