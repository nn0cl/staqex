"""C07 structural Red and C08 immutable unrelated ownership evidence."""

import importlib
from pathlib import Path
import subprocess
import sys


from compiler.staqex.runtime.evaluator import Evaluator
from tests.ownership_support import ROOT, method_names, top_level_names

SUCCESSOR = "compiler/staqex/runtime/evaluation/closed_expressions.py"
EVALUATOR = "compiler/staqex/runtime/evaluator.py"


def successor():
    assert (ROOT / SUCCESSOR).is_file(), 'closed successor not implemented'
    return importlib.import_module('compiler.staqex.runtime.evaluation.closed_expressions')


def test_c07_successor_owns_exact_algorithm_and_protocol():
    module = successor()
    assert "is_closed" in top_level_names(SUCCESSOR)
    assert module.is_closed.__module__ == module.__name__


def test_c07_old_algorithm_absent_and_exact_class_assignment():
    assert "_is_closed" not in method_names(EVALUATOR, "Evaluator")


def test_c07_runtime_class_and_bound_instance_identity():
    module = successor()
    assert Evaluator._is_closed is module.is_closed
    owner = Evaluator.__new__(Evaluator)
    assert owner._is_closed.__func__ is module.is_closed
    assert owner._is_closed.__self__ is owner
    assert not isinstance(Evaluator.__dict__['_is_closed'], (staticmethod, classmethod))


def test_c07_both_cold_requested_import_orders_and_actual_consumers():
    successor()
    facade = 'compiler.staqex.runtime.evaluator'
    moved = 'compiler.staqex.runtime.evaluation.closed_expressions'
    for order in [(facade, moved), (moved, facade)]:
        code = (
            'import importlib\n'
            f'a=importlib.import_module({order[0]!r}); b=importlib.import_module({order[1]!r})\n'
            f'e=importlib.import_module({facade!r}); s=importlib.import_module({moved!r})\n'
            "assert e.Evaluator._is_closed is s.is_closed\n"
            "o=e.Evaluator.__new__(e.Evaluator); assert o._is_closed.__func__ is s.is_closed\n"
            "from compiler.staqex.runtime.evaluation import execution,binding,operators,context\n"
            "from compiler.staqex.ast_nodes import LitInt,Span\n"
            "assert o._is_closed(LitInt(1,Span(1,1))) is True\n"
        )
        result = subprocess.run([sys.executable, '-c', code], cwd=ROOT, capture_output=True, text=True, timeout=30)
        assert result.returncode == 0, result.stdout + result.stderr
