"""O01/O06/O07: independent structural Reds and immutable outside boundary."""

import importlib
import json
from pathlib import Path
from compiler.staqex.typecheck import TypeChecker, Ty
from tests.ownership_support import method_names, top_level_names

TYPECHECK = "compiler/staqex/typecheck.py"
SUCCESSOR = "compiler/staqex/typechecking/operators.py"


def test_o01_sole_successor_owns_exact_original_algorithm():
    assert top_level_names(SUCCESSOR).count("_legacy_check_operator") == 1
    module = importlib.import_module("compiler.staqex.typechecking.operators")
    assert module._legacy_check_operator.__module__ == module.__name__


def test_o01_old_class_body_is_absent_with_exact_alias_and_factory():
    assert "_legacy_check_operator" not in method_names(TYPECHECK, "TypeChecker"), (
        "operator body still owned by facade"
    )


def test_o06_both_hooks_are_ordinary_bound_successor_aliases():
    module = importlib.import_module("compiler.staqex.typechecking.operators")
    algorithm = getattr(module, "_legacy_check_operator", None)
    assert callable(algorithm), "private operator algorithm not extracted"
    checker = TypeChecker()
    for name in ("_legacy_check_operator", "_check_operator_expr"):
        assert getattr(TypeChecker, name) is algorithm
        method = getattr(checker, name)
        assert method.__self__ is checker and method.__func__ is algorithm
    assert algorithm is not module.check_operator_expr


def test_o06_factory_is_static_and_returns_fresh_actual_ty():
    assert isinstance(TypeChecker.__dict__.get("_operator_index_type"), staticmethod), "fresh Ty factory missing"
    a, b = TypeChecker._operator_index_type(), TypeChecker()._operator_index_type()
    assert type(a) is type(b) is Ty and a == b and a is not b
    assert (a.kind, a.payload) == ("Meta", "Index")


def test_o07_previous_real_public_exports_remain_available():
    fixture = Path(__file__).parent / "fixtures/liss_0590/baseline.json"
    for name, original in json.loads(fixture.read_bytes())["public_exports"].items():
        module = importlib.import_module(name)
        actual = set(module.__all__ if hasattr(module, "__all__")
                     else (n for n in vars(module) if not n.startswith("_")))
        assert set(original) <= actual, name
