"""Phase 1 acceptance tests for the TypeChecker/Parser responsibility split."""

from __future__ import annotations

import ast
import copy
import hashlib
from pathlib import Path
import subprocess
import sys

import pytest

from compiler.staqex import parser as parser_facade
from compiler.staqex import typecheck as typecheck_facade
from compiler.staqex.lexer import Lexer
from compiler.staqex.pipeline import compile_source
from compiler.staqex.parsing import context as parser_context
from tests import liss_0596_guard_support as guard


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
        assert typecheck_facade.Ty.__module__ == "compiler.staqex.typecheck"
    else:
        from compiler.staqex.parser import Parser, ParseError

        assert Parser is parser_facade.Parser
        assert ParseError is parser_facade.ParseError
        assert ParseError.__module__ == "compiler.staqex.parser"
    assert source in guard.SOURCE_PATHS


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
    guard.assert_exact_owner_layout()


def test_c03_relative_import_manifest_matches_immutable_source_evidence() -> None:
    guard.assert_relative_import_manifest()


@pytest.mark.parametrize("method", sorted(guard.relative_import_manifest()))
def test_c03_normalizes_only_pinned_relative_import_depth(method: str) -> None:
    spec = guard.relative_import_manifest()[method]
    tree = ast.parse(guard.evidence(guard.SOURCE_PATHS[spec["source"]]))
    cls_name = "TypeChecker" if "typecheck.py" in spec["source"] else "Parser"
    original = guard._class_methods(tree, cls_name)[method]
    candidate = copy.deepcopy(original)
    candidate_imports = guard._relative_imports(candidate)
    for node, imported in zip(candidate_imports, spec["imports"], strict=True):
        node.level = imported["level"] + 1

    normalized = guard.normalized_candidate_ast(method, candidate)
    assert ast.dump(normalized, include_attributes=False) == ast.dump(
        original, include_attributes=False
    )


def test_c03_relative_import_normalization_rejects_changed_target() -> None:
    method = "_check_qft_call"
    spec = guard.relative_import_manifest()[method]
    tree = ast.parse(guard.evidence(guard.SOURCE_PATHS[spec["source"]]))
    original = guard._class_methods(tree, "TypeChecker")[method]
    candidate = copy.deepcopy(original)
    imported = guard._relative_imports(candidate)[0]
    imported.level += 1
    imported.module = "unreviewed_target"
    with pytest.raises(AssertionError, match="relative-import shape changed"):
        guard.normalized_candidate_ast(method, candidate)


def test_c03_relative_import_normalization_rejects_changed_import_name() -> None:
    method = "_check_qft_call"
    spec = guard.relative_import_manifest()[method]
    tree = ast.parse(guard.evidence(guard.SOURCE_PATHS[spec["source"]]))
    candidate = copy.deepcopy(guard._class_methods(tree, "TypeChecker")[method])
    imported = guard._relative_imports(candidate)[0]
    imported.names[0].name = "unreviewed_name"
    with pytest.raises(AssertionError, match="relative-import shape changed"):
        guard.normalized_candidate_ast(method, candidate)


def test_c03_relative_import_normalization_rejects_changed_import_order() -> None:
    method = "_check_qft_call"
    spec = guard.relative_import_manifest()[method]
    tree = ast.parse(guard.evidence(guard.SOURCE_PATHS[spec["source"]]))
    candidate = copy.deepcopy(guard._class_methods(tree, "TypeChecker")[method])
    imported = copy.deepcopy(guard._relative_imports(candidate)[0])
    candidate.body.insert(0, imported)
    with pytest.raises(AssertionError, match="relative-import count changed"):
        guard.normalized_candidate_ast(method, candidate)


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


def test_c05_phase0_source_snapshot_is_exact_and_complete() -> None:
    record = guard.baseline()
    assert guard.source_shape() in {"pre", "post"}
    assert record["base_sha"] == "d79fd9cf7eaaf705c5d97d76c2ec1a34657d10d4"
    assert set(record["method_owners"]) == set(record["method_ast_sha256"])
    assert len(record["method_owners"]) == record["method_owner_count"]
    for path, fixture in guard.SOURCE_PATHS.items():
        snapshot = guard.evidence(fixture)
        assert hashlib.sha256(snapshot).hexdigest() == record["source_sha256"][path]


def _post_shape_candidate(path: str, *, replacement: str | None = None) -> bytes:
    original = guard._tree(guard.evidence(guard.SOURCE_PATHS[path]))
    class_name = "TypeChecker" if path.endswith("typecheck.py") else "Parser"
    owner = next(node for node in original.body if isinstance(node, ast.ClassDef) and node.name == class_name)
    owned = set(guard.baseline()["source_inventories"][path]) & set(
        guard.method_owner_evidence()
    )
    body: list[ast.stmt] = []
    for node in owner.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name in owned:
            wrapper = copy.deepcopy(node)
            wrapper.body = [ast.Pass()]
            if replacement == node.name:
                wrapper.name = f"changed_{node.name}"
            body.append(wrapper)
        else:
            body.append(node)
    owner.body = body
    if replacement == "unowned-ast":
        owner.body.append(ast.Assign(
            targets=[ast.Name(id="unreviewed", ctx=ast.Store())],
            value=ast.Constant(value=True),
        ))
        ast.fix_missing_locations(original)
    if replacement == "unowned-module-ast":
        original.body.append(ast.Assign(
            targets=[ast.Name(id="unreviewed_module_value", ctx=ast.Store())],
            value=ast.Constant(value=True),
        ))
        ast.fix_missing_locations(original)
    if replacement == "duplicate-facade-method":
        method = next(iter(sorted(owned)))
        method_node = next(
            node for node in owner.body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == method
        )
        owner.body.append(copy.deepcopy(method_node))
    if replacement == "wildcard-import":
        original.body.insert(0, ast.ImportFrom(module="typechecking.calls", names=[ast.alias(name="*")], level=1))
    if replacement == "unapproved-import":
        original.body.insert(0, ast.ImportFrom(module="unreviewed", names=[ast.alias(name="helper")], level=1))
    return ast.unparse(original).encode()


@pytest.mark.parametrize("path", sorted(guard.SOURCE_PATHS))
def test_c05_facade_projection_accepts_immutable_pre_shape(path: str) -> None:
    assert guard.assert_facade_projection(path, guard.evidence(guard.SOURCE_PATHS[path])) == "pre"


@pytest.mark.parametrize("path", sorted(guard.SOURCE_PATHS))
def test_c05_facade_projection_accepts_post_shape_with_all_methods_reachable(path: str) -> None:
    candidate = _post_shape_candidate(path)
    assert guard.assert_facade_projection(path, candidate) == "post"


@pytest.mark.parametrize("path", sorted(guard.SOURCE_PATHS))
@pytest.mark.parametrize(
    "mutation",
    [
        "unowned-ast", "unowned-module-ast", "duplicate-facade-method",
        "wildcard-import", "unapproved-import",
    ],
)
def test_c05_facade_projection_rejects_unreviewed_post_shape(path: str, mutation: str) -> None:
    candidate = _post_shape_candidate(path, replacement=mutation)
    with pytest.raises(AssertionError):
        guard.assert_facade_projection(path, candidate)


@pytest.mark.parametrize("path", sorted(guard.SOURCE_PATHS))
def test_c05_facade_projection_rejects_missing_facade_method_alias(path: str) -> None:
    owned = sorted(
        set(guard.baseline()["source_inventories"][path])
        & set(guard.method_owner_evidence())
    )
    candidate = _post_shape_candidate(path, replacement=owned[0])
    with pytest.raises(AssertionError, match="facade method missing"):
        guard.assert_facade_projection(path, candidate)


@pytest.mark.parametrize("path", sorted(guard.SOURCE_PATHS))
def test_c05_facade_projection_rejects_removed_original_import(path: str) -> None:
    original = guard._tree(guard.evidence(guard.SOURCE_PATHS[path]))
    imports = [node for node in original.body if isinstance(node, (ast.Import, ast.ImportFrom))]
    non_imports = [node for node in original.body if not isinstance(node, (ast.Import, ast.ImportFrom))]
    original.body = imports[1:] + non_imports
    with pytest.raises(AssertionError, match="original facade imports changed"):
        guard.assert_facade_projection(path, ast.unparse(original).encode())


@pytest.mark.parametrize("path", sorted(guard.SOURCE_PATHS))
def test_c05_facade_projection_rejects_changed_original_import(path: str) -> None:
    original = guard._tree(guard.evidence(guard.SOURCE_PATHS[path]))
    node = next(
        item for item in original.body
        if isinstance(item, ast.ImportFrom) and item.module
    )
    node.module = f"unreviewed_{node.module}"
    with pytest.raises(AssertionError, match="original facade imports changed"):
        guard.assert_facade_projection(path, ast.unparse(original).encode())


@pytest.mark.parametrize("path", sorted(guard.SOURCE_PATHS))
def test_c05_facade_projection_allows_only_owned_successor_imports(path: str) -> None:
    method, module = sorted(guard.method_owner_evidence().items())[0]
    import_module = module.removesuffix(".py").replace("/", ".")
    candidate = _post_shape_candidate(path)
    projected = guard._tree(candidate)
    projected.body.insert(
        0,
        ast.ImportFrom(module=import_module, names=[ast.alias(name=method)], level=1),
    )
    assert guard.assert_facade_projection(path, ast.unparse(projected).encode()) == "post"


def test_c05_shared_compatibility_symbols_keep_the_phase0_destinations() -> None:
    assert guard.SHARED_SYMBOL_OWNERS == {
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


def test_c05_facade_projection_allows_only_the_private_constructor_registration_import() -> None:
    path = "compiler/staqex/parser.py"
    candidate = guard._tree(_post_shape_candidate(path))
    candidate.body.insert(
        0,
        ast.ImportFrom(
            module="parsing.context",
            names=[ast.alias(
                name="register_parser_constructor",
                asname="_register_parser_constructor",
            )],
            level=1,
        ),
    )
    assert guard.assert_facade_projection(path, ast.unparse(candidate).encode()) == "post"


def test_c05_facade_projection_rejects_an_unapproved_constructor_import_alias() -> None:
    path = "compiler/staqex/parser.py"
    candidate = guard._tree(_post_shape_candidate(path))
    candidate.body.insert(
        0,
        ast.ImportFrom(
            module="parsing.context",
            names=[ast.alias(
                name="register_parser_constructor",
                asname="public_registration_helper",
            )],
            level=1,
        ),
    )
    with pytest.raises(AssertionError, match="unapproved facade import alias"):
        guard.assert_facade_projection(path, ast.unparse(candidate).encode())


def test_c05_scientific_successor_binds_nested_parser_to_the_context_port() -> None:
    guard.assert_scientific_parser_binding()


def test_c05_constructor_port_functions_are_available() -> None:
    assert callable(getattr(parser_context, "register_parser_constructor", None))
    assert callable(getattr(parser_context, "create_nested_parser", None))


def test_c05_unregistered_nested_parser_fails_clearly_in_an_isolated_context() -> None:
    context_path = guard.ROOT / "compiler/staqex/parsing/context.py"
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


def test_c03_baseline_method_hashes_match_immutable_source_snapshots() -> None:
    record = guard.baseline()
    expected = guard.original_method_ast_hashes()
    assert len(expected) == record["method_owner_count"] == 195
    assert set(expected) == set(record["method_owners"])
    assert record["method_ast_sha256"] == expected


@pytest.mark.parametrize("path", sorted(guard.SOURCE_PATHS))
def test_c05_historical_source_reader_requires_the_real_requested_file(path: str, tmp_path: Path) -> None:
    target = tmp_path / path
    target.parent.mkdir(parents=True)
    target.write_bytes(guard.evidence(guard.SOURCE_PATHS[path]))
    assert guard.historical_source_bytes(tmp_path, path) == target.read_bytes()
    target.unlink()
    with pytest.raises((AssertionError, FileNotFoundError), match="missing|artifact"):
        guard.historical_source_bytes(tmp_path, path)


def test_c05_source_reader_rejects_unreviewed_bytes(tmp_path: Path) -> None:
    path = "compiler/staqex/typecheck.py"
    target = tmp_path / path
    target.parent.mkdir(parents=True)
    target.write_bytes(guard.evidence(guard.SOURCE_PATHS[path]) + b"\n# unreviewed\n")
    with pytest.raises(AssertionError):
        guard.historical_source_bytes(tmp_path, path)


def test_c05_phase1_carrier_inventory_matches_the_accepted_closed_path_set() -> None:
    record = guard.baseline()
    assert len(record["carriers"]) == 16
    assert set(record["carriers"]) == {
        "tests/liss_0590_guard_support.py",
        "tests/liss_0591_guard_support.py",
        "tests/liss_0592_guard_support.py",
        "tests/test_liss_0584_repair_boundary_red.py",
        "tests/test_liss_0585_tensor_guard_migration_red.py",
        "tests/test_liss_0587_partial_ownership_red.py",
        "tests/test_liss_0588_closed_ownership_red.py",
        "tests/test_liss_0589_capture_ownership_red.py",
        "tests/test_liss_0590_operator_ownership_red.py",
        "tests/test_liss_0591_ownership_red.py",
        "tests/test_liss_0592_boundary_red.py",
        "tests/test_liss_0592_guard_migration_red.py",
        "tests/liss_0593_guard_support.py",
        "tests/test_liss_0593_guard_composition_red.py",
        "tests/test_liss_0594_unitarity_family_red.py",
        "tests/test_liss_0591_guard_migration_red.py",
    }
    for fixture in record["carriers"].values():
        assert guard.evidence(fixture)


def test_c06_carrier16_uses_only_the_exact_b08_inventory_projection() -> None:
    expected = guard.carrier_after(guard.INVENTORY_CARRIER)
    actual = (guard.ROOT / guard.INVENTORY_CARRIER).read_bytes()
    assert actual == expected
    assert guard.sha(actual) == guard.INVENTORY_CARRIER_SHA256
    assert guard.historical_carrier_bytes(
        guard.ROOT, guard.INVENTORY_CARRIER, actual
    ) == guard.evidence(guard.baseline()["carriers"][guard.INVENTORY_CARRIER])


def test_c06_carrier16_reader_rejects_any_other_bytes(tmp_path: Path) -> None:
    path = guard.INVENTORY_CARRIER
    target = tmp_path / path
    target.parent.mkdir(parents=True)
    candidate = guard.carrier_after(path)
    target.write_bytes(candidate + b"\n# unapproved bytes\n")
    with pytest.raises(AssertionError):
        guard.historical_carrier_bytes(tmp_path, path, target.read_bytes())
    target.write_bytes(candidate)
    assert guard.historical_carrier_bytes(tmp_path, path, candidate) == guard.evidence(
        guard.baseline()["carriers"][path]
    )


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
