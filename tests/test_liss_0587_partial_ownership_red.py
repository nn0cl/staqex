"""P06/P07 four independent ownership gaps; P08 unaffected preservation."""

import importlib
from pathlib import Path
import subprocess
import sys


from compiler.staqex.runtime.evaluator import Evaluator, PartialValue
from tests.ownership_support import ROOT, method_names, top_level_names

SUCCESSOR = "compiler/staqex/runtime/evaluation/partial_calls.py"
EVALUATOR = "compiler/staqex/runtime/evaluator.py"


def successor():
    assert (ROOT / SUCCESSOR).is_file(), "partial successor not implemented"
    return importlib.import_module("compiler.staqex.runtime.evaluation.partial_calls")


def test_p07_successor_owns_exact_class_and_algorithm():
    module = successor()
    assert top_level_names(SUCCESSOR) == ["PartialValue", "fill_partial"]
    assert module.PartialValue.__module__ == "compiler.staqex.runtime.evaluator"
    assert module.fill_partial.__module__ == module.__name__


def test_p07_old_class_and_method_bodies_absent():
    assert "PartialValue" not in top_level_names(EVALUATOR)
    assert "_fill_partial" not in method_names(EVALUATOR, "Evaluator")


def test_p06_exact_reexport_and_static_successor_identity():
    module = successor()
    assert PartialValue is module.PartialValue
    assert Evaluator._fill_partial is module.fill_partial
    assert Evaluator.__new__(Evaluator)._fill_partial is module.fill_partial
    assert isinstance(Evaluator.__dict__["_fill_partial"], staticmethod)


def test_p07_both_cold_import_orders_have_single_class_and_hook():
    successor()  # Missing owner is an assertion Red, not collection failure.
    facade = "compiler.staqex.runtime.evaluator"
    moved = "compiler.staqex.runtime.evaluation.partial_calls"
    for order in ((facade, moved), (moved, facade)):
        code = (
            "import importlib,pickle\n"
            f"a=importlib.import_module({order[0]!r}); b=importlib.import_module({order[1]!r})\n"
            f"e=importlib.import_module({facade!r}); p=importlib.import_module({moved!r})\n"
            "assert e.PartialValue is p.PartialValue\n"
            "assert e.Evaluator._fill_partial is p.fill_partial\n"
            "v=p.PartialValue('f',[None]); assert type(pickle.loads(pickle.dumps(v))) is p.PartialValue\n"
        )
        result = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True, timeout=30)
        assert result.returncode == 0, result.stdout + result.stderr
