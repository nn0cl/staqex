"""Phase 1 acceptance tests for the TypeChecker/Parser responsibility split."""

from __future__ import annotations

import ast
import copy
import hashlib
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


def test_c09_approved_class_body_methods_have_one_exact_mixin_owner() -> None:
    guard.assert_class_body_owner_layout()


def test_c09_class_body_scope_is_the_approved_sixteen_path_inventory() -> None:
    assert set(guard.baseline()["class_body_paths"]) == {
        "compiler/staqex/parsing/parser_declarations.py",
        "compiler/staqex/parsing/parser_scientific.py",
        "compiler/staqex/parsing/parser_statements.py",
        "compiler/staqex/parsing/parser_expressions.py",
        "compiler/staqex/parsing/parser_operator_dsl.py",
        "compiler/staqex/parsing/parser_cursor.py",
        "compiler/staqex/parsing/parser_unit.py",
        "compiler/staqex/typechecking/checker_declarations.py",
        "compiler/staqex/typechecking/checker_bindings.py",
        "compiler/staqex/typechecking/checker_operators.py",
        "compiler/staqex/typechecking/checker_inference.py",
        "compiler/staqex/typechecking/checker_unit_setup.py",
        "compiler/staqex/typechecking/checker_operator_bindings.py",
        "compiler/staqex/typechecking/checker_typed_bindings.py",
        "compiler/staqex/typechecking/checker_state_bindings.py",
        "compiler/staqex/typechecking/checker_unit.py",
    }


def test_c09_class_body_paths_reject_a_partial_owner_set(tmp_path: Path) -> None:
    record = guard.baseline()
    first, second = record["class_body_paths"][:2]
    for relative in (first, second):
        target = tmp_path / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("# candidate owner\n")

    with pytest.raises(AssertionError, match="partial class-body path inventory"):
        guard.assert_class_body_owner_layout(tmp_path)


def test_c14_predecessor_facade_restores_class_header_and_moved_methods() -> None:
    for path, class_name in (
        ("compiler/staqex/typecheck.py", "TypeChecker"),
        ("compiler/staqex/parser.py", "Parser"),
    ):
        original = guard._tree(guard.evidence(guard.SOURCE_PATHS[path]))
        candidate = guard._tree((guard.ROOT / path).read_bytes())
        projected = guard.predecessor_facade_tree(candidate, path)
        original_class = guard._class_node(original, class_name)
        projected_class = guard._class_node(projected, class_name)
        original_header = copy.deepcopy(original_class)
        projected_header = copy.deepcopy(projected_class)
        original_header.body = []
        projected_header.body = []
        assert ast.dump(projected_header, include_attributes=False) == ast.dump(
            original_header, include_attributes=False
        ), path
        original_methods = guard._class_methods(original, class_name)
        projected_methods = guard._class_methods(projected, class_name)
        moved = {
            name for name, owner in guard.baseline()["class_method_owners"].items()
            if owner.startswith(
                "compiler/staqex/parsing/" if path.endswith("parser.py")
                else "compiler/staqex/typechecking/"
            )
        }
        assert moved <= set(projected_methods), path
        for name in moved:
            assert ast.dump(projected_methods[name], include_attributes=False) == ast.dump(
                original_methods[name], include_attributes=False
            ), f"{path}:{name}"


def test_r01_successor_production_inventory_matches_the_accepted_shape() -> None:
    record = guard.baseline()
    paths = set(record["successor_production_paths"])
    if guard._class_body_paths_state() == "post":
        paths |= set(record["class_body_paths"])
    paths |= guard.residual_helper_paths(guard.ROOT)
    assert len(paths) in (25, 41, 43, 49)
    assert guard.assert_successor_inventory() == paths


def test_r02_new_owner_modules_are_absent_from_the_reconstructed_predecessor(
    tmp_path: Path,
) -> None:
    record = guard.baseline()
    new_paths = set(record["successor_production_paths"]) - set(
        record["production_inventory_before"]
    ) | set(record["class_body_paths"])
    synthetic_successor = guard.write_successor_shape(tmp_path / "successor")
    with guard.predecessor_source_root(synthetic_successor) as predecessor:
        assert not {path for path in new_paths if (predecessor / path).exists()}


def test_r03_all_54_added_owner_mappings_keep_one_exact_ast_owner() -> None:
    record = guard.baseline()
    new_owners = {
        "parsing/dirac.py",
        "parsing/evolution.py",
        "parsing/operator_domains.py",
        "parsing/scientific_workflow.py",
        "parsing/type_references.py",
        "typechecking/array_bindings.py",
        "typechecking/operator_domains.py",
        "typechecking/units.py",
    }
    moved = {
        name: owner for name, owner in record["method_owners"].items()
        if owner in new_owners
    }
    assert len(moved) == 53
    assert record["method_owners"]["_operator_index_type"] == "typechecking/operators.py"
    assert guard.assert_exact_owner_layout() is None


def test_r04_successor_rejects_a_moved_body_left_in_its_previous_owner(
    tmp_path: Path,
) -> None:
    root = guard.write_successor_shape(tmp_path / "duplicate-owner")
    method = "_algebra_call"
    current_owner = root / "compiler/staqex/parsing/dirac.py"
    previous_owner = root / "compiler/staqex/parsing/expressions.py"
    moved = guard._top_level_functions(current_owner)[method][0]
    tree = guard._tree(previous_owner.read_bytes())
    tree.body.append(copy.deepcopy(moved))
    previous_owner.write_text(ast.unparse(tree) + "\n")

    with pytest.raises(AssertionError, match="previous owner"):
        guard.assert_exact_owner_layout(root)


def test_c03_shared_definitions_have_one_exact_owner_and_facade_alias() -> None:
    guard.assert_shared_symbol_layout()


def _shared_call_op_name_candidate() -> ast.FunctionDef:
    original = guard._shared_source_nodes("compiler/staqex/typecheck.py")[
        "_call_op_name"
    ]
    assert isinstance(original, ast.FunctionDef)
    candidate = copy.deepcopy(original)
    for imported in guard._relative_imports(candidate):
        imported.level += 1
    return candidate


def test_c03_shared_helper_import_normalizes_only_exact_owner_projection() -> None:
    original = guard._shared_source_nodes("compiler/staqex/typecheck.py")[
        "_call_op_name"
    ]
    normalized = guard.normalized_shared_declaration(
        "_call_op_name", _shared_call_op_name_candidate()
    )
    assert ast.dump(normalized, include_attributes=False) == ast.dump(
        original, include_attributes=False
    )
    imported = guard._relative_imports(_shared_call_op_name_candidate())[0]
    assert importlib.util.resolve_name(
        "." * imported.level + (imported.module or ""),
        "compiler.staqex.typechecking",
    ) == "compiler.staqex.ast_nodes"


@pytest.mark.parametrize(
    ("mutation", "message"),
    [
        ("depth", "shared-helper import shape changed"),
        ("target", "shared-helper import shape changed"),
        ("name", "shared-helper import shape changed"),
        ("alias", "shared-helper import shape changed"),
        ("name-order", "shared-helper import shape changed"),
        ("extra", "shared-helper relative-import count changed"),
    ],
)
def test_c03_shared_helper_import_rejects_unreviewed_projection(
    mutation: str, message: str
) -> None:
    candidate = _shared_call_op_name_candidate()
    imported = guard._relative_imports(candidate)[0]
    if mutation == "depth":
        imported.level += 1
    elif mutation == "target":
        imported.module = "other_module"
    elif mutation == "name":
        imported.names[0].name = "Other"
    elif mutation == "alias":
        imported.names[0].asname = "OtherAttr"
    elif mutation == "name-order":
        imported.names.reverse()
    else:
        candidate.body.append(ast.ImportFrom(
            module="other_module", names=[ast.alias(name="Extra")], level=1
        ))
        ast.fix_missing_locations(candidate)
    with pytest.raises(AssertionError, match=message):
        guard.normalized_shared_declaration("_call_op_name", candidate)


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


def test_c15_unit_setup_checks_explicit_function_bodies_before_main() -> None:
    source = (
        guard.ROOT
        / "examples/basics/B07_structure_visibility/structure_visibility.sqx"
    ).read_text()
    result = compile_source(source)
    assert not any(
        diagnostic.get("code") == "EVOLUTION_DIMENSION_ERROR"
        for diagnostic in result.diagnostics
    ), result.diagnostics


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
    if path == "compiler/staqex/parser.py":
        original.body.insert(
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
        class_index = original.body.index(owner)
        original.body.insert(
            class_index + 1,
            ast.Expr(
                value=ast.Call(
                    func=ast.Name(
                        id="_register_parser_constructor", ctx=ast.Load()
                    ),
                    args=[ast.Name(id="Parser", ctx=ast.Load())],
                    keywords=[],
                )
            ),
        )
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
    guard.project_shared_declarations(path, original)
    return ast.unparse(original).encode()


def _mutate_owned_function(path: Path, name: str) -> None:
    tree = ast.parse(path.read_bytes())
    function = next(
        node for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == name
    )
    function.body.append(ast.Pass())
    path.write_bytes(ast.unparse(tree).encode())


def _mutate_facade_signature(path: Path, class_name: str, name: str) -> None:
    tree = ast.parse(path.read_bytes())
    owner = next(
        node for node in tree.body
        if isinstance(node, ast.ClassDef) and node.name == class_name
    )
    method = next(
        node for node in owner.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == name
    )
    method.args.args = []
    path.write_bytes(ast.unparse(tree).encode())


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


def test_c05_shared_facade_projection_rejects_a_definition_left_in_facade() -> None:
    path = "compiler/staqex/typecheck.py"
    candidate = guard._tree(_post_shape_candidate(path))
    candidate.body.append(ast.Assign(
        targets=[ast.Name(id="Ty", ctx=ast.Store())],
        value=ast.Constant(value=None),
    ))
    ast.fix_missing_locations(candidate)
    with pytest.raises(AssertionError, match="shared definition remains in facade"):
        guard.assert_facade_projection(path, ast.unparse(candidate).encode())


def test_c05_shared_facade_projection_rejects_an_import_from_wrong_owner() -> None:
    path = "compiler/staqex/typecheck.py"
    candidate = guard._tree(_post_shape_candidate(path))
    import_node = next(
        node for node in candidate.body
        if isinstance(node, ast.ImportFrom) and node.level == 1
        and node.module == "typechecking.context"
    )
    import_node.module = "typechecking.inference"
    with pytest.raises(AssertionError, match="unapproved facade import symbol"):
        guard.assert_facade_projection(path, ast.unparse(candidate).encode())


def test_c05_shared_facade_projection_requires_the_accepted_reexport() -> None:
    path = "compiler/staqex/parser.py"
    candidate = guard._tree(_post_shape_candidate(path))
    owner_import = next(
        node for node in candidate.body
        if isinstance(node, ast.ImportFrom)
        and node.module == "parsing.context"
        and any(alias.name == "ParseError" for alias in node.names)
    )
    owner_import.names = [alias for alias in owner_import.names if alias.name != "ParseError"]
    with pytest.raises(AssertionError, match="facade shared binding must re-export"):
        guard.assert_facade_projection(path, ast.unparse(candidate).encode())


def test_c05_facade_projection_allows_only_the_private_constructor_registration_import() -> None:
    path = "compiler/staqex/parser.py"
    candidate = guard._tree(_post_shape_candidate(path))
    assert len(guard._constructor_registration_calls(candidate)) == 1
    assert guard.assert_facade_projection(path, ast.unparse(candidate).encode()) == "post"


@pytest.mark.parametrize(
    "mutation",
    ["missing", "duplicate", "wrong-target", "wrong-argument", "misplaced"],
)
def test_c05_facade_projection_rejects_invalid_constructor_registration(
    mutation: str,
) -> None:
    candidate = guard._tree(_post_shape_candidate("compiler/staqex/parser.py"))
    calls = guard._constructor_registration_calls(candidate)
    assert len(calls) == 1
    call_node = calls[0]
    call_index = candidate.body.index(call_node)
    if mutation == "missing":
        candidate.body.pop(call_index)
    elif mutation == "duplicate":
        candidate.body.insert(call_index + 1, copy.deepcopy(call_node))
    elif mutation == "wrong-target":
        assert isinstance(call_node.value, ast.Call)
        call_node.value.func = ast.Name(id="OtherRegistration", ctx=ast.Load())
    elif mutation == "wrong-argument":
        assert isinstance(call_node.value, ast.Call)
        call_node.value.args = [ast.Name(id="OtherParser", ctx=ast.Load())]
    else:
        candidate.body.pop(call_index)
        class_index = next(
            i for i, node in enumerate(candidate.body)
            if isinstance(node, ast.ClassDef) and node.name == "Parser"
        )
        candidate.body.insert(class_index, call_node)
    with pytest.raises(AssertionError):
        guard.assert_facade_projection(
            "compiler/staqex/parser.py", ast.unparse(candidate).encode()
        )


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


@pytest.mark.parametrize(
    ("path", "module", "method", "alias"),
    [
        (
            "compiler/staqex/typecheck.py",
            "typechecking.declarations",
            "check_access_bounds",
            "_check_access_bounds",
        ),
        (
            "compiler/staqex/typecheck.py",
            "typechecking.inference",
            "type_of",
            "_type_of",
        ),
        (
            "compiler/staqex/parser.py",
            "parsing.top_level",
            "parse_module_info",
            "_parse_module_info",
        ),
    ],
)
def test_c05_facade_projection_allows_exact_c10_private_aliases(
    path: str, module: str, method: str, alias: str,
) -> None:
    candidate = guard._tree(_post_shape_candidate(path))
    candidate.body.insert(
        0,
        ast.ImportFrom(
            module=module,
            names=[ast.alias(name=method, asname=alias)],
            level=1,
        ),
    )
    assert guard.assert_facade_projection(path, ast.unparse(candidate).encode()) == "post"


@pytest.mark.parametrize(
    ("path", "module", "method", "alias"),
    [
        (
            "compiler/staqex/typecheck.py",
            "typechecking.declarations",
            "check_access_bounds",
            "_check_access_bounds",
        ),
        (
            "compiler/staqex/typecheck.py",
            "typechecking.inference",
            "type_of",
            "_type_of",
        ),
        (
            "compiler/staqex/parser.py",
            "parsing.top_level",
            "parse_module_info",
            "_parse_module_info",
        ),
    ],
)
def test_c05_facade_projection_rejects_alternate_c10_private_aliases(
    path: str, module: str, method: str, alias: str,
) -> None:
    candidate = guard._tree(_post_shape_candidate(path))
    candidate.body.insert(
        0,
        ast.ImportFrom(
            module=module,
            names=[ast.alias(name=method, asname=f"{alias}_alternate")],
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


@pytest.mark.parametrize("mutation", ["changed", "missing", "extra"])
def test_c03_baseline_method_hashes_reject_incomplete_or_changed_map(
    mutation: str,
) -> None:
    record = copy.deepcopy(guard.baseline())
    names = sorted(record["method_ast_sha256"])
    if mutation == "changed":
        record["method_ast_sha256"][names[0]] = "0" * 64
    elif mutation == "missing":
        del record["method_ast_sha256"][names[0]]
    else:
        record["method_ast_sha256"]["unreviewed_method"] = "0" * 64
    with pytest.raises(AssertionError, match="baseline method AST hash"):
        guard.assert_method_ast_hashes(record)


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


def test_c07_live_successor_matches_the_declared_production_shape() -> None:
    assert guard.assert_successor_inventory(guard.ROOT) == guard.expected_successor_paths(
        guard.ROOT
    )


@pytest.mark.parametrize("copied_root", [False, True], ids=["live-root", "copied-root"])
def test_c08_predecessor_readers_project_exact_bytes_from_the_successor(
    tmp_path: Path, copied_root: bool
) -> None:
    successor = guard.write_successor_shape(tmp_path / "successor-source")
    if copied_root:
        root = tmp_path / "successor"
        shutil.copytree(successor / "compiler/staqex", root / "compiler/staqex")
    else:
        root = successor

    assert guard.source_shape(root) == "post"
    assert guard.assert_successor_inventory(root) == guard.expected_successor_paths(root)
    for path, fixture in guard.baseline()["predecessor_sources"].items():
        assert guard.historical_source_bytes(root, path) == guard.evidence(fixture), path

    from tests import liss_0590_guard_support as operator_reader
    from tests import liss_0591_guard_support as parser_reader
    from tests import liss_0592_guard_support as repair_reader
    from tests import liss_0593_guard_support as semantic_reader

    operator_record = operator_reader.baseline()
    assert parser_reader.sha(
        operator_reader.readonly_bytes(root, operator_reader.TYPECHECK)
    ) == operator_record["typecheck_sha256"]
    primary_path = parser_reader.PARSER
    primary_record = parser_reader.baseline()
    assert parser_reader.sha(
        parser_reader.readonly_bytes(root, primary_path)
    ) == primary_record["parser_sha256"]
    repair_record = repair_reader.baseline()
    assert repair_reader.sha(repair_reader.original_parser_bytes(root)) == repair_record["parser_sha256"]
    for semantic_path in semantic_reader.SOURCES:
        assert semantic_reader.readonly_bytes(root, semantic_path) == semantic_reader.evidence(semantic_path)


def test_c08_successor_builder_is_repeatable_from_immutable_predecessors(
    tmp_path: Path,
) -> None:
    first = guard.write_successor_shape(tmp_path / "first")
    second = guard.write_successor_shape(tmp_path / "second")

    assert guard.source_shape(first) == "post"
    assert guard.source_shape(second) == "post"
    assert guard._production_files(first) == guard._production_files(second)


@pytest.mark.parametrize("mutation", ["missing", "extra", "changed-facade", "changed-owner"])
def test_c09_successor_inventory_rejects_unreviewed_source_shapes(
    tmp_path: Path, mutation: str
) -> None:
    root = tmp_path / "candidate"
    prepare_c09_history(root)
    if mutation == "missing":
        path = "compiler/staqex/typechecking/operators.py"
        (root / "compiler/staqex/typechecking/operators.py").unlink()
    elif mutation == "extra":
        path = "compiler/staqex/typechecking/unreviewed.py"
        (root / "compiler/staqex/typechecking/unreviewed.py").write_text("VALUE = 1\n")
    elif mutation == "changed-facade":
        path = "compiler/staqex/typecheck.py"
        target = root / path
        tree = ast.parse(target.read_bytes())
        tree.body.append(ast.Assign(
            targets=[ast.Name(id="UNREVIEWED", ctx=ast.Store())],
            value=ast.Constant(value=True),
        ))
        ast.fix_missing_locations(tree)
        target.write_bytes(ast.unparse(tree).encode())
        with pytest.raises(AssertionError):
            guard.historical_source_bytes(root, path)
        return
    else:
        path = "compiler/staqex/typechecking/inference.py"
        target = root / path
        _mutate_owned_function(target, "type_of")
        with pytest.raises(AssertionError):
            guard.historical_source_bytes(root, path)
        return
    with pytest.raises(AssertionError) as error:
        guard.assert_successor_inventory(root)
    assert path in str(error.value), f"negative control did not reject {mutation}: {error.value}"


def test_c09_historical_reader_rejects_altered_predecessor_bytes(tmp_path: Path) -> None:
    root = tmp_path / "predecessor"
    prepare_c09_history(root)
    path = "compiler/staqex/typechecking/context.py"
    target = root / path
    tree = ast.parse(target.read_bytes())
    type_class = next(
        node for node in tree.body
        if isinstance(node, ast.ClassDef) and node.name == "Ty"
    )
    type_class.body.append(ast.Assign(
        targets=[ast.Name(id="UNREVIEWED", ctx=ast.Store())],
        value=ast.Constant(value=True),
    ))
    ast.fix_missing_locations(tree)
    target.write_bytes(ast.unparse(tree).encode())
    with pytest.raises(AssertionError):
        guard.historical_source_bytes(root, path)


def test_c09_historical_reader_rejects_missing_predecessor_artifact(tmp_path: Path) -> None:
    root = tmp_path / "predecessor"
    prepare_c09_history(root)
    path = "compiler/staqex/parsing/operators.py"
    (root / path).unlink()
    with pytest.raises(AssertionError, match="requested source artifact missing"):
        guard.historical_source_bytes(root, path)


@pytest.mark.parametrize(
    "mutation",
    [
        "missing-owner",
        "extra-path",
        "changed-facade",
        "changed-owner",
        "missing-shared-owner",
        "duplicate-shared-owner",
        "changed-shared-owner",
    ],
)
def test_c09_inherited_reader_rejects_an_invalid_successor_tree(
    tmp_path: Path, mutation: str
) -> None:
    root = guard.write_successor_shape(tmp_path / "candidate")
    if mutation == "missing-owner":
        (root / "compiler/staqex/typechecking/calls.py").unlink()
    elif mutation == "extra-path":
        (root / "compiler/staqex/typechecking/unreviewed.py").write_text("VALUE = 1\n")
    elif mutation == "missing-shared-owner":
        path = root / "compiler/staqex/parsing/context.py"
        tree = ast.parse(path.read_bytes())
        tree.body = [
            node for node in tree.body
            if not isinstance(node, ast.ClassDef) or node.name != "ParseError"
        ]
        path.write_text(ast.unparse(tree) + "\n")
    elif mutation == "duplicate-shared-owner":
        path = root / "compiler/staqex/typecheck.py"
        tree = ast.parse(path.read_bytes())
        tree.body.append(ast.Assign(
            targets=[ast.Name(id="Ty", ctx=ast.Store())],
            value=ast.Constant(value=None),
        ))
        ast.fix_missing_locations(tree)
        path.write_text(ast.unparse(tree) + "\n")
    elif mutation == "changed-shared-owner":
        _mutate_owned_function(
            root / "compiler/staqex/typechecking/calls.py", "_call_op_name"
        )
    elif mutation == "changed-facade":
        path = root / "compiler/staqex/typecheck.py"
        _mutate_facade_signature(path, "TypeChecker", "__init__")
    else:
        _mutate_owned_function(
            root / "compiler/staqex/typechecking/inference.py", "type_of"
        )

    from tests import liss_0590_guard_support as operator_reader

    with pytest.raises(AssertionError):
        operator_reader.readonly_bytes(root, operator_reader.TYPECHECK)


def test_c11_predecessor_projection_preserves_parent_package_context() -> None:
    package_marker = guard.ROOT / "compiler/__init__.py"
    assert package_marker.is_file()

    with guard.predecessor_source_root(guard.ROOT) as projected:
        actual = projected / "compiler/__init__.py"
        assert actual.is_file(), "predecessor projection dropped compiler package context"
        assert actual.read_bytes() == package_marker.read_bytes()


@pytest.mark.parametrize("shape", ["partial-consumer", "malformed-successor"])
def test_c12_projection_distinguishes_partial_consumers_from_invalid_successors(
    tmp_path: Path, shape: str
) -> None:
    if shape == "partial-consumer":
        from tests import test_liss_0592_guard_migration_red as repair_tests

        root = repair_tests.dependency_root(tmp_path / "repair-consumer")
        observed = []
        result = guard.with_predecessor_projection(
            root, lambda directory: observed.append(directory) or directory
        )
        assert result == root
        assert observed == [root]
        return

    root = guard.write_successor_shape(tmp_path / "malformed-successor")
    path = "compiler/staqex/typechecking/inference.py"
    _mutate_owned_function(root / path, "type_of")
    with pytest.raises(AssertionError):
        guard.historical_source_bytes(root, path)


@pytest.mark.parametrize("shape", ["parser-only", "pre", "post"])
def test_c13_parser_dependency_copy_preserves_exact_shape(tmp_path: Path, shape: str) -> None:
    primary = importlib.import_module("tests.liss_0591_guard_support")
    origin = guard.ROOT
    destination = tmp_path / shape
    destination.mkdir()

    if shape == "pre":
        facade = destination / primary.UNITARITY_FACADE
        facade.parent.mkdir(parents=True, exist_ok=True)
        facade.write_bytes(primary.historical_unitarity_facade_bytes(origin))
    elif shape == "post":
        facade = destination / primary.UNITARITY_FACADE
        facade.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(origin / primary.UNITARITY_FACADE, facade)

    primary.copy_parser_dependencies(origin, destination)

    successors = {destination / path for path in primary.UNITARITY_SUCCESSORS}
    if shape == "post":
        assert all(path.is_file() for path in successors)
        assert primary.unitarity_source_shape(destination) == "post"
    else:
        assert not any(path.exists() for path in successors)


def test_c10_public_exports_and_private_facade_aliases_are_exact() -> None:
    expected = json.loads(
        (guard.ROOT / "docs/testing/refactor-baseline.json").read_text()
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
    record = guard.baseline()
    root = guard.ROOT / "compiler/staqex/typechecking"
    paths = [root / f"{name}.py" for name in
             ("operators", "operator_registers", "operator_values")]
    definitions = {}
    for path in paths:
        assert path.is_file(), path
        for node in ast.parse(path.read_bytes()).body:
            if isinstance(node, ast.FunctionDef):
                definitions.setdefault(node.name, []).append(node)
    for name, owner in record["method_owners"].items():
        if owner == "typechecking/operators.py":
            body, = definitions[name]
            normalized = (guard.normalized_candidate_ast(name, body)
                          if name in guard.relative_import_manifest() else body)
            assert guard.sha(ast.dump(normalized).encode()) == record["method_ast_sha256"][name], name


def test_operator_helper_copied_root_roundtrip(tmp_path):
    root = guard.write_successor_shape(tmp_path)
    package = root / "compiler/staqex"
    original = package / "typechecking/operators.py"
    tree = ast.parse(original.read_bytes())
    for module, names in guard.OPERATOR_HELPERS.items():
        moved = [node for node in tree.body if getattr(node, "name", None) in names]
        assert len(moved) == len(names)
        tree.body = [node for node in tree.body if node not in moved]
        tree.body.append(ast.ImportFrom(module=Path(module).stem, level=1,
                                       names=[ast.alias(name=name) for name in names]))
        (package / module).write_text(ast.unparse(ast.Module(body=moved, type_ignores=[])))
    original.write_text(ast.unparse(tree))
    assert len(guard.assert_successor_inventory(root)) == 43
    from tests import liss_0591_guard_support as inherited
    paths = set(subprocess.check_output(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "compiler"],
        cwd=guard.ROOT, text=True,
    ).splitlines()) | guard.operator_helper_paths(root)
    paths = historical_operator_paths(root, paths - guard.six_owner_paths(guard.ROOT))
    assert inherited.production_paths(root, paths) == set(inherited.baseline()["production_paths"])
    for invalid in (paths - {"compiler/staqex/typechecking/operator_values.py"},
                    paths | {"compiler/staqex/unexpected.py"}):
        with pytest.raises(AssertionError, match="unexpected production path"):
            inherited.production_paths(root, invalid)
    guard.assert_exact_owner_layout(root)
    with guard.predecessor_source_root(root) as prior:
        for module in guard.OPERATOR_HELPERS:
            assert not (prior / "compiler/staqex" / module).exists()
        path = "compiler/staqex/typechecking/operators.py"
        assert (prior / path).read_bytes() == guard.evidence(guard.baseline()["predecessor_sources"][path])

    owner = package / "typechecking/operator_registers.py"
    good = owner.read_text()
    defs = ast.parse(good).body
    for mutated in (defs[1:], defs + [defs[0]]):
        owner.write_text(ast.unparse(ast.Module(body=mutated, type_ignores=[])))
        with pytest.raises(AssertionError, match=defs[0].name):
            guard.assert_exact_owner_layout(root)


def test_six_owner_exports_and_projection(tmp_path):
    assert len(guard.assert_successor_inventory(guard.ROOT)) == 49
    guard.assert_exact_owner_layout()
    original = guard.baseline()["method_owners"]
    for module, names in guard.SIX_OWNERS.items():
        sibling = importlib.import_module("compiler.staqex." + module[:-3].replace("/", "."))
        for name in names:
            owner = importlib.import_module("compiler.staqex." + original[name][:-3].replace("/", "."))
            assert getattr(owner, name) is getattr(sibling, name)
    with guard.predecessor_source_root(guard.ROOT) as prior:
        assert not guard.six_owner_paths(prior)
    root = tmp_path / "copy"
    package = root / "compiler/staqex"
    shutil.copytree(guard.ROOT / "compiler/staqex", package)
    assert len(guard.assert_successor_inventory(root)) == 49
    owner = package / "parsing/expression_precedence.py"
    data = owner.read_bytes()
    owner.write_bytes(data + b"\ndef _pipe(self): pass\n")
    with pytest.raises(AssertionError, match="_pipe"):
        guard.assert_exact_owner_layout(root)
    owner.unlink()
    with pytest.raises(AssertionError, match="partial six-owner"):
        guard.assert_successor_inventory(root)
    owner.write_bytes(data)
    (package / "parsing/unexpected.py").touch()
    with pytest.raises(AssertionError, match="unexpected"):
        guard.assert_successor_inventory(root)


def test_r06_reads_verified_predecessor_even_after_commit(monkeypatch):
    from tests import test_liss_0592_boundary_red as boundary

    path = "tests/test_liss_0590_operator_behavior_red.py"
    expected = "dca93187f50594b0417ae88067154baaf3c0ea7c:" + path
    read = subprocess.check_output
    requests = []

    def corrupt_history(command, *args, **kwargs):
        if command[:2] == ["git", "show"] and command[-1].endswith(":" + path):
            requests.append(command[-1])
            assert command[-1] == expected
            return read(command, *args, **kwargs) + b"\n"
        return read(command, *args, **kwargs)

    monkeypatch.setattr(subprocess, "check_output", corrupt_history)
    with pytest.raises(AssertionError, match="behavior-test baseline digest"):
        boundary.test_r06_only_two_reviewed_carrier_substitutions_and_old_tests_unchanged()
    assert requests == [expected]


def prepare_c09_history(root: Path) -> None:
    """Build the initial complete history fixture before any C09 mutation."""
    from tests.liss_0606_history import authorized_absences, historical_input

    package = root / "compiler/staqex"
    package.mkdir(parents=True)
    for path in authorized_absences(guard.ROOT):
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(historical_input(guard.ROOT, path))
    shutil.copytree(guard.ROOT / "compiler/staqex", package, dirs_exist_ok=True)


def historical_operator_paths(root, live):
    from tests.liss_0606_history import historical_input, source_absences

    missing = source_absences(guard.ROOT)
    assert not missing.intersection(live)
    assert not source_absences(root)
    for path in missing:
        target = root / path
        assert not target.is_symlink()
        assert target.read_bytes() == historical_input(guard.ROOT, path)
    return live | missing
