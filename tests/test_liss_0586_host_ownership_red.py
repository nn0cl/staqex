"""H08/H09 four independent structural Red contracts."""

import ast
import importlib
from pathlib import Path

from compiler.staqex.runtime.evaluator import Evaluator
from tests.ownership_support import ROOT, method_names, parse, top_level_names

SUCCESSOR = "compiler/staqex/runtime/evaluation/host_coefficients.py"
EVALUATOR = "compiler/staqex/runtime/evaluator.py"
METHOD = "_resolve_host_coefficient_arrays"
INSTALLER = "install_host_coefficient_compatibility"
PRIVATE = "_install_host_coefficient_compatibility"


def successor():
    path = ROOT / SUCCESSOR
    assert path.is_file(), "Host coefficient successor not implemented"
    return importlib.import_module("compiler.staqex.runtime.evaluation.host_coefficients")


def test_h08_stateless_successor_and_narrow_context():
    module = successor()
    assert module.resolve_host_coefficient_arrays.__module__ == module.__name__
    assert top_level_names(SUCCESSOR) == ["HostCoefficientContext", "resolve_host_coefficient_arrays"]


def test_h08_old_body_absent():
    assert METHOD not in method_names(EVALUATOR, "Evaluator")


def test_h08_exact_installer_and_live_private_identity():
    module = successor()
    compatibility = importlib.import_module("compiler.staqex.runtime.evaluation.compatibility")

    class Target:
        pass

    getattr(compatibility, INSTALLER)(Target)
    assert getattr(Target, METHOD) is module.resolve_host_coefficient_arrays
    assert getattr(Evaluator, METHOD) is module.resolve_host_coefficient_arrays
    tree = parse(EVALUATOR)
    imports = [n for n in tree.body if isinstance(n, ast.ImportFrom)
               and any(a.name == INSTALLER for a in n.names)]
    assert len(imports) == 1 and imports[0].module == "evaluation.compatibility" and imports[0].level == 1
    assert [(a.name, a.asname) for a in imports[0].names] == [(INSTALLER, PRIVATE)]
    setups = [n for n in tree.body if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call)
              and isinstance(n.value.func, ast.Name) and n.value.func.id == PRIVATE]
    assert len(setups) == 1 and ast.unparse(setups[0]) == f"{PRIVATE}(Evaluator)"
