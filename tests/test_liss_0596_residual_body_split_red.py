"""Phase 1 acceptance tests for the TypeChecker/Parser responsibility split."""

from __future__ import annotations

import ast
import copy
import importlib
import json
import pickle
from pathlib import Path
import subprocess
import sys
import shutil

import pytest

from compiler.staqex import parser as parser_facade
from compiler.staqex import typecheck as typecheck_facade
from compiler.staqex.lexer import Lexer
from compiler.staqex.pipeline import compile_source
from compiler.staqex.parsing import context as parser_context
from tests.ownership_support import parse, top_level_names

ROOT = Path(__file__).resolve().parents[1]
RECORD = json.loads((ROOT / "tests/fixtures/liss_0596/baseline.json").read_bytes())
SOURCE_PATHS = ("compiler/staqex/typecheck.py", "compiler/staqex/parser.py")
SHARED_SYMBOL_OWNERS = {
    'Ty': 'typechecking/context.py',
    '_call_op_name': 'typechecking/calls.py',
    'TRIG_AND_TRANS': 'typechecking/calls.py',
    '_CONTINUOUS_COMPATIBLE_OPS': 'typechecking/calls.py',
    '_PAULI_ATOM_NAMES': 'typechecking/calls.py',
    '_payload_for_dim': 'typechecking/inference.py',
    '_promote': 'typechecking/inference.py',
    'ParseError': 'parsing/context.py',
    '_restore_parse_error': 'parsing/context.py',
    '_SUPPORTED_SOURCE_VERSIONS': 'parsing/scientific.py',
    '_OPERATOR_DSL_RESERVED_ATOMS': 'parsing/statements.py',
    '_ALGEBRA_EXPR_CALLEES': 'parsing/statements.py',
    'register_parser_constructor': 'parsing/context.py',
}
OPERATOR_HELPERS = {
    'typechecking/operator_registers.py': ('_register_set_name', '_is_qft_call', '_check_qft_call', '_env_has_register_payload', '_check_silent_qubit_operator_coercion'),
    'typechecking/operator_values.py': ('_looks_like_operator_ast', '_ctor_type_name', '_is_classical_coefficient_expr', '_is_host_coefficient_call', '_operator_value_kind', '_check_algebra_call', '_operator_algebra_error', '_check_matrix_element_middle', '_check_second_quantized_expr'),
}
SIX_OWNERS = {
    'parsing/bindings.py': ('_is_type_first_start', '_second_quantized_rhs_is_op_dsl', '_tuple_bind', '_state_bind'),
    'parsing/expression_precedence.py': ('_pipe', '_implies', '_logical_or', '_logical_and', '_comparison', '_term', '_factor', '_tensor', '_unary', '_power'),
    'parsing/h1_members.py': ('_parse_h1_theory_members', '_parse_h1_experiment_body'),
    'parsing/module_headers.py': ('_package', '_import', '_dotted_path', '_dotted_path_import', 'parse_module_info'),
    'typechecking/local_dimensions.py': ('_local_dimension_type_error', '_unsupported_local_dimension_error', '_ty_is_mvp_d3_state', '_ty_is_deferred_qudit_state', '_ty_is_deferred_qudit_operator', '_check_unsupported_qudit_runtime_ty', '_positive_type_level_int', '_validate_local_dimension_surface', '_local_dim_of_state_carrier', '_check_ket_bra_local_dimension'),
    'typechecking/pipe_inference.py': ('_infer_pipe', '_piped_call', '_pipe_error'),
}


def module_path(module):
    return module if module.startswith("compiler/") else "compiler/staqex/" + module


def method_owners():
    """Recorded owner of each moved body, with the later helper moves applied."""
    owners = dict(RECORD["method_owners"])
    for groups in (OPERATOR_HELPERS, SIX_OWNERS):
        for module, names in groups.items():
            owners.update(dict.fromkeys(names, module))
    return owners


def assert_method_owners(root=ROOT):
    for name, module in method_owners().items():
        count = top_level_names(module_path(module), root).count(name)
        assert count == 1, f"expected one owner body: {name} in {module}"
        previous = RECORD["method_owners"][name]
        if previous != module:
            assert name not in top_level_names(module_path(previous), root), (
                f"moved body left in previous owner: {name}"
            )


def assert_class_method_owners(root=ROOT):
    for name, module in RECORD["class_method_owners"].items():
        path = module_path(module)
        assert (Path(root) / path).is_file(), f"class-body owner missing: {module}"
        defined = [
            item.name
            for node in parse(path, root).body if isinstance(node, ast.ClassDef)
            for item in node.body if isinstance(item, ast.FunctionDef)
        ]
        assert defined.count(name) == 1, f"expected one mixin owner: {name} in {module}"


def copy_package(destination):
    shutil.copytree(ROOT / "compiler/staqex", destination / "compiler/staqex",
                    ignore=shutil.ignore_patterns("__pycache__"))
    return destination


def bound_count(path, symbol):
    count = 0
    for node in parse(path).body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            count += node.name == symbol
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            count += any(isinstance(t, ast.Name) and t.id == symbol for t in targets)
    return count


@pytest.mark.parametrize(
    ("source", "class_name"),
    [
        ("compiler/staqex/typecheck.py", "TypeChecker"),
        ("compiler/staqex/parser.py", "Parser"),
    ],
)
def test_c01_public_facade_class_identity_remains_stable(source: str, class_name: str) -> None:
    if class_name == "TypeChecker":
        from compiler.staqex.typecheck import TypeChecker

        assert TypeChecker is typecheck_facade.TypeChecker
        context_module = importlib.import_module(
            "compiler.staqex.typechecking.context"
        )
        ContextTy = getattr(context_module, "Ty", None)
        assert ContextTy is not None, "accepted TypeChecker Ty owner is missing"
        assert typecheck_facade.Ty is ContextTy
        assert ContextTy.__module__ == "compiler.staqex.typecheck"
        assert pickle.loads(pickle.dumps(typecheck_facade.Ty("State", "Int"))) == (
            typecheck_facade.Ty("State", "Int")
        )
    else:
        from compiler.staqex.parser import Parser, ParseError

        assert Parser is parser_facade.Parser
        assert ParseError is parser_facade.ParseError
        context_module = importlib.import_module("compiler.staqex.parsing.context")
        ContextParseError = getattr(context_module, "ParseError", None)
        assert ContextParseError is not None, "accepted ParseError owner is missing"
        assert ParseError is ContextParseError
        assert ContextParseError.__module__ == "compiler.staqex.parser"
        error = ParseError("bad token", 7, 3, code="EXPECTED_TOKEN")
        restored = pickle.loads(pickle.dumps(error))
        assert type(restored) is ParseError
        assert (restored.message, restored.line, restored.col, restored.code) == (
            "bad token", 7, 3, "EXPECTED_TOKEN"
        )
        assert restored.args == error.args
    assert source in SOURCE_PATHS


def test_c02_facades_remain_the_single_mutable_state_owners() -> None:
    checker = typecheck_facade.TypeChecker()
    assert isinstance(checker.env, dict)
    assert isinstance(checker.diagnostics, list)
    assert checker.env is not checker.diagnostics

    parser = parser_facade.Parser([])
    assert parser.tokens == []
    assert parser.i == 0
    assert parser.diagnostics == []


def test_c03_all_declared_residual_bodies_have_exactly_one_successor_owner() -> None:
    assert_method_owners()


def test_c09_approved_class_body_methods_have_one_exact_mixin_owner() -> None:
    assert_class_method_owners()


def test_c09_class_body_paths_reject_a_partial_owner_set(tmp_path: Path) -> None:
    root = copy_package(tmp_path)
    assert_class_method_owners(root)
    (root / module_path(sorted(RECORD["class_method_owners"].values())[0])).unlink()
    with pytest.raises(AssertionError, match="class-body owner missing"):
        assert_class_method_owners(root)


def test_r03_all_54_added_owner_mappings_keep_one_exact_ast_owner() -> None:
    new_owners = {
        "parsing/dirac.py", "parsing/evolution.py", "parsing/operator_domains.py",
        "parsing/scientific_workflow.py", "parsing/type_references.py",
        "typechecking/array_bindings.py", "typechecking/operator_domains.py",
        "typechecking/units.py",
    }
    added = {
        name: module for name, module in RECORD["method_owners"].items()
        if module.removeprefix("compiler/staqex/") in new_owners
    }
    assert len(added) == 53
    assert RECORD["method_owners"]["_operator_index_type"] == "typechecking/operators.py"
    for name, module in added.items():
        assert top_level_names(module_path(module)).count(name) == 1, name


def test_r04_successor_rejects_a_moved_body_left_in_its_previous_owner(
    tmp_path: Path,
) -> None:
    root = copy_package(tmp_path)
    assert_method_owners(root)
    name = SIX_OWNERS["parsing/bindings.py"][0]
    previous = root / module_path(RECORD["method_owners"][name])
    previous.write_text(previous.read_text() + f"\n\ndef {name}():\n    pass\n")
    with pytest.raises(AssertionError, match="moved body left in previous owner"):
        assert_method_owners(root)


def test_c03_shared_definitions_have_one_exact_owner_and_facade_alias() -> None:
    for symbol, module in SHARED_SYMBOL_OWNERS.items():
        facade_name = "parser" if module.startswith("parsing/") else "typecheck"
        assert bound_count(module_path(module), symbol) == 1, symbol
        assert bound_count(f"compiler/staqex/{facade_name}.py", symbol) == 0, symbol
        facade = importlib.import_module("compiler.staqex." + facade_name)
        owner = importlib.import_module("compiler.staqex." + module[:-3].replace("/", "."))
        alias = "_register_parser_constructor" if symbol == "register_parser_constructor" else symbol
        assert getattr(facade, alias) is getattr(owner, symbol), symbol


def test_c04_live_compile_consumer_keeps_parser_and_typechecker_behavior() -> None:
    result = compile_source(
        "package liss0596\n"
        "pub fn main() -> Unit {\n"
        "  State q = |0>\n"
        "  Measure q\n"
        "}\n"
    )
    assert result.ok, result.diagnostics
    assert result.unit is not None


def test_c04_parser_consumer_keeps_parse_entrypoint_behavior() -> None:
    tokens, diagnostics = Lexer("package liss0596\npub fn main() -> Unit {}\n").tokenize()
    unit = parser_facade.Parser(tokens).parse()
    assert diagnostics == []
    assert unit.main is not None
    assert unit.main.body.stmts == []
    assert unit.main.return_type.name == "Unit"


def test_c15_unit_setup_checks_explicit_function_bodies_before_main() -> None:
    source = (
        ROOT
        / "examples/basics/B07_structure_visibility/structure_visibility.sqx"
    ).read_text()
    result = compile_source(source)
    assert not any(
        diagnostic.get("code") == "EVOLUTION_DIMENSION_ERROR"
        for diagnostic in result.diagnostics
    ), result.diagnostics


def test_c05_shared_compatibility_symbols_keep_the_phase0_destinations() -> None:
    assert SHARED_SYMBOL_OWNERS == {
        "Ty": "typechecking/context.py",
        "_call_op_name": "typechecking/calls.py",
        "TRIG_AND_TRANS": "typechecking/calls.py",
        "_CONTINUOUS_COMPATIBLE_OPS": "typechecking/calls.py",
        "_PAULI_ATOM_NAMES": "typechecking/calls.py",
        "_payload_for_dim": "typechecking/inference.py",
        "_promote": "typechecking/inference.py",
        "ParseError": "parsing/context.py",
        "_restore_parse_error": "parsing/context.py",
        "_SUPPORTED_SOURCE_VERSIONS": "parsing/scientific.py",
        "_OPERATOR_DSL_RESERVED_ATOMS": "parsing/statements.py",
        "_ALGEBRA_EXPR_CALLEES": "parsing/statements.py",
        "register_parser_constructor": "parsing/context.py",
    }


def test_c05_scientific_successor_binds_nested_parser_to_the_context_port() -> None:
    expected_by_module = {
        "scientific.py": "_parse_h1_operator_expression",
        "scientific_workflow.py": "_parse_scientific_body_declarations",
    }
    for module, method in expected_by_module.items():
        tree = parse("compiler/staqex/parsing/" + module)
        aliases = [
            alias for node in tree.body
            if isinstance(node, ast.ImportFrom) and node.level == 1 and node.module == "context"
            for alias in node.names
            if alias.name == "create_nested_parser" and alias.asname == "Parser"
        ]
        assert len(aliases) == 1, module
        function, = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == method]
        assert any(
            isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "Parser"
            for n in ast.walk(function)
        ), module


def test_c05_constructor_port_functions_are_available() -> None:
    assert callable(getattr(parser_context, "register_parser_constructor", None))
    assert callable(getattr(parser_context, "create_nested_parser", None))


def test_c05_unregistered_nested_parser_fails_clearly_in_an_isolated_context() -> None:
    context_path = ROOT / "compiler/staqex/parsing/context.py"
    code = (
        "import importlib.util, sys\n"
        "spec = importlib.util.spec_from_file_location('isolated_parser_context', sys.argv[1])\n"
        "module = importlib.util.module_from_spec(spec)\n"
        "spec.loader.exec_module(module)\n"
        "creator = getattr(module, 'create_nested_parser', None)\n"
        "assert callable(creator), 'constructor port API missing: create_nested_parser'\n"
        "try:\n"
        "    creator([])\n"
        "except RuntimeError as error:\n"
        "    assert 'registered' in str(error).lower()\n"
        "else:\n"
        "    raise AssertionError('unregistered constructor unexpectedly worked')\n"
    )
    result = subprocess.run(
        [sys.executable, "-c", code, str(context_path)],
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )
    assert result.returncode == 0, result.stderr


def test_c05_constructor_registration_is_idempotent_and_cannot_be_replaced() -> None:
    register = parser_context.register_parser_constructor
    register(parser_facade.Parser)
    register(parser_facade.Parser)
    with pytest.raises(RuntimeError):
        register(lambda tokens: object())

    nested = parser_context.create_nested_parser([])
    assert type(nested) is parser_facade.Parser
    assert parser_facade.Parser.__module__ == "compiler.staqex.parser"


def test_c05_h1_operator_nested_parse_uses_the_facade_parser() -> None:
    tokens, diagnostics = Lexer("X + Z").tokenize()
    expression = parser_facade.Parser([])._parse_h1_operator_expression(tokens[:-1])
    assert diagnostics == []
    assert type(expression).__name__ == "OpBin"


def test_c05_scientific_body_nested_parse_uses_the_facade_parser() -> None:
    tokens, diagnostics = Lexer("State q = |0>").tokenize()
    declarations = parser_facade.Parser([])._parse_scientific_body_declarations(tokens[:-1])
    assert diagnostics == []
    assert [type(declaration).__name__ for declaration in declarations] == ["StateBind"]


def test_c10_public_exports_and_private_facade_aliases_are_exact() -> None:
    expected = json.loads(
        (ROOT / "docs/testing/refactor-baseline.json").read_text()
    )["public_modules"]
    for module_name in ("compiler.staqex.typecheck", "compiler.staqex.parser"):
        module = importlib.import_module(module_name)
        actual = sorted(name for name in vars(module) if not name.startswith("_"))
        assert actual == expected[module_name]

    from compiler.staqex.typechecking import declarations, inference
    from compiler.staqex.parsing import top_level

    assert typecheck_facade._check_access_bounds is declarations.check_access_bounds
    assert typecheck_facade._type_of is inference.type_of
    assert parser_facade._parse_module_info is top_level.parse_module_info
    assert "check_access_bounds" not in vars(typecheck_facade)
    assert "type_of" not in vars(typecheck_facade)
    assert "parse_module_info" not in vars(parser_facade)


def test_p01_p02_parser_facade_and_live_cursor_state_remain_available() -> None:
    tokens, _ = Lexer("").tokenize()
    parser = parser_facade.Parser(tokens)
    assert parser_facade.Parser is type(parser)
    assert parser.i == 0
    assert parser._peek().kind.name == "EOF"


def test_t04_check_unit_remains_a_callable_facade_coordinator() -> None:
    checker = typecheck_facade.TypeChecker()
    assert callable(checker.check_unit)
    assert checker.check_unit.__self__ is checker


@pytest.mark.parametrize(("owner", "names"), [
    ("operator_registers", ("_register_set_name", "_is_qft_call", "_check_qft_call",
                            "_env_has_register_payload", "_check_silent_qubit_operator_coercion")),
    ("operator_values", ("_looks_like_operator_ast", "_ctor_type_name",
                         "_is_classical_coefficient_expr", "_is_host_coefficient_call",
                         "_operator_value_kind", "_check_algebra_call", "_operator_algebra_error",
                         "_check_matrix_element_middle", "_check_second_quantized_expr")),
])
def test_operator_helper_owners_preserve_original_imports(owner, names):
    package = "compiler.staqex.typechecking"
    original = importlib.import_module(f"{package}.operators")
    successor = importlib.import_module(f"{package}.{owner}")
    for name in names:
        binding = getattr(successor, name)
        assert getattr(original, name) is binding
        assert binding.__module__ == successor.__name__


def test_operator_helper_split_preserves_single_exact_bodies():
    modules = ("operators", "operator_registers", "operator_values")
    defined = [
        name for module in modules
        for name in top_level_names(f"compiler/staqex/typechecking/{module}.py")
    ]
    for names in OPERATOR_HELPERS.values():
        for name in names:
            assert defined.count(name) == 1, name


def test_six_owner_exports_and_projection():
    for module, names in SIX_OWNERS.items():
        sibling = importlib.import_module("compiler.staqex." + module[:-3].replace("/", "."))
        for name in names:
            previous = RECORD["method_owners"][name].removeprefix("compiler/staqex/")
            owner = importlib.import_module("compiler.staqex." + previous[:-3].replace("/", "."))
            assert getattr(owner, name) is getattr(sibling, name)
