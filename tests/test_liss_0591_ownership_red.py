"""P01/P06 structural Red; P08/P10 preservation on actual production."""

import importlib

import pytest

from compiler.staqex.parser import Parser, ParseError
from tests.ownership_support import method_names, top_level_names
from tests.liss_0591_behavior_support import parser

PARSER = "compiler/staqex/parser.py"
SUCCESSOR = "compiler/staqex/parsing/operators.py"


def test_p01_sole_successor_owns_original_algorithm_and_declaration_context():
    assert top_level_names(SUCCESSOR).count("_legacy_parse_operator_expression") == 1
    module = importlib.import_module("compiler.staqex.parsing.operators")
    assert module._legacy_parse_operator_expression.__module__ == module.__name__


def test_p01_facade_body_removed_exact_alias_factory_and_raw_inverse():
    assert "_legacy_parse_operator_expression" not in method_names(PARSER, "Parser"), (
        "primary body still owned by Parser"
    )


def test_p06_both_actual_hooks_are_ordinary_bound_sole_successor():
    module = importlib.import_module("compiler.staqex.parsing.operators")
    algorithm = getattr(module, "_legacy_parse_operator_expression", None)
    assert callable(algorithm), "primary algorithm not extracted"
    target = parser("X")
    for name in ("_legacy_parse_operator_expression", "_op_primary"):
        assert getattr(Parser, name) is algorithm
        assert getattr(target, name).__self__ is target
        assert getattr(target, name).__func__ is algorithm
    assert algorithm is not module.parse_operator_expression


def test_p06_static_fresh_factory_all_three_real_sites_and_failure_controls(monkeypatch):
    factory = Parser.__dict__.get("_operator_parse_error")
    assert isinstance(factory, staticmethod), "static fresh ParseError factory missing"
    a, b = factory.__func__("m", 3, 7), factory.__func__("m", 3, 7)
    assert type(a) is type(b) is ParseError and a is not b
    assert (a.message, a.line, a.col, a.code, a.args) == ("m", 3, 7, "PARSE_ERROR", ("m",))
    calls = []
    def recording(*args):
        calls.append(args)
        return factory.__func__(*args)
    monkeypatch.setattr(Parser, "_operator_parse_error", staticmethod(recording))
    for source in ("[X]", "{X}", ";"):
        calls.clear()
        with pytest.raises(ParseError) as caught:
            parser(source)._legacy_parse_operator_expression()
        assert calls == [(caught.value.message, caught.value.line, caught.value.col)]
        assert caught.value.__traceback__.tb_next.tb_frame.f_code is Parser._legacy_parse_operator_expression.__code__
    for error in (RuntimeError("factory"), KeyboardInterrupt("factory")):
        calls.clear()
        def failing(*args):
            calls.append(args)
            raise error
        monkeypatch.setattr(Parser, "_operator_parse_error", staticmethod(failing))
        for source in ("[X]", "{X}", ";"):
            calls.clear()
            target = parser(source)
            with pytest.raises(type(error)) as caught:
                target._legacy_parse_operator_expression()
            assert caught.value is error and len(calls) == 1
        calls.clear()
        with pytest.raises(ParseError):
            parser("[X,Y")._legacy_parse_operator_expression()
        assert not calls, "earlier _expect error must not masquerade as factory coverage"
        parser("[X,Y]")._legacy_parse_operator_expression()
        assert not calls, "successful parse must not invoke error factory"
