"""LISS-0596 exact source evidence and successor ownership checks."""

from __future__ import annotations

import ast
import copy
from contextlib import contextmanager
import hashlib
import importlib.util
import json
from pathlib import Path
from functools import lru_cache
import shutil
import tempfile

from tests import liss_0604_ast_support as ast_history
from tests import liss_0604_history as owners
from tests import liss_0605_history as batch
from tests import liss_0607_history as iteration
from tests import liss_0606_history as history


ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests/fixtures/liss_0596"
BASELINE_SHA256 = "5be13abb0544de21f0bb6ef2c468deafe727b2a317ef424a2b6e1cf983a5b605"
CLASS_BODY_SOURCE_SHA256 = {
    "compiler/staqex/parser.py": "6a4f1850a93b0bc5220e57e5d4eac91b862f0299db6f02ff6d882c6848ae1bd3",
    "compiler/staqex/typecheck.py": "387703b353000b6a5f9fca79e528f3d1913cbd72bf872164364d4829994b945b",
}
INVENTORY_CARRIER = "tests/test_liss_0591_guard_migration_red.py"
INVENTORY_CARRIER_SHA256 = "6994f0f3e70b6a88b5f90b795cb93366dce9eb93693809f85e6cebd256a4a606"
SOURCE_PATHS = {
    "compiler/staqex/typecheck.py": "source-typecheck.txt",
    "compiler/staqex/parser.py": "source-parser.txt",
}
PREDECESSOR_PROJECTION_MARKER = ".liss0596-predecessor-projection"
SHARED_SYMBOL_OWNERS = {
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
SHARED_RELATIVE_IMPORTS = {
    "_call_op_name": {
        "source_package": "compiler.staqex",
        "owner_package": "compiler.staqex.typechecking",
        "imports": [
            {
                "order": 0,
                "level": 1,
                "module": "ast_nodes",
                "names": [
                    {"name": "Attr", "asname": None},
                    {"name": "Var", "asname": None},
                ],
            }
        ],
    }
}
APPROVED_FACADE_IMPORT_ALIASES = {
    "register_parser_constructor": "_register_parser_constructor",
    "check_access_bounds": "_check_access_bounds",
    "type_of": "_type_of",
    "parse_module_info": "_parse_module_info",
}
NEW_TESTS = {
    "tests/liss_0606_history.py",
    "tests/test_liss_0606_history.py",
    "tests/liss_0606_retirement_support.py",
    "tests/test_liss_0606_legacy_retirement.py",
    "tests/liss_0605_history.py",
    "tests/test_liss_0605_responsibilities.py",
    "tests/liss_0604_ast_support.py",
    "tests/liss_0604_history.py",
    "tests/test_liss_0604_legacy_migration.py",
    "tests/liss_0596_guard_support.py",
    "tests/test_liss_0596_residual_body_split_red.py",
}
NEW_FIXTURES = {
    "tests/fixtures/liss_0596/baseline.json",
    "tests/fixtures/liss_0596/source-typecheck.txt",
    "tests/fixtures/liss_0596/source-parser.txt",
    "tests/fixtures/liss_0596/class-body-source-parser.txt",
    "tests/fixtures/liss_0596/class-body-source-typecheck.txt",
    *(f"tests/fixtures/liss_0596/carrier-{index:02}.txt" for index in range(16)),
    *(f"tests/fixtures/liss_0596/{fixture}" for fixture in (
        "predecessors/" + path + ".txt"
        for path in (
            "compiler/staqex/typecheck.py",
            "compiler/staqex/parser.py",
            "compiler/staqex/typechecking/context.py",
            "compiler/staqex/typechecking/declarations.py",
            "compiler/staqex/typechecking/dimensions.py",
            "compiler/staqex/typechecking/evolution.py",
            "compiler/staqex/typechecking/inference.py",
            "compiler/staqex/typechecking/operators.py",
            "compiler/staqex/parsing/context.py",
            "compiler/staqex/parsing/expressions.py",
            "compiler/staqex/parsing/operators.py",
            "compiler/staqex/parsing/recovery.py",
            "compiler/staqex/parsing/scientific.py",
            "compiler/staqex/parsing/statements.py",
            "compiler/staqex/parsing/top_level.py",
        )
    )),
}


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def baseline() -> dict:
    data = (FIXTURES / "baseline.json").read_bytes()
    assert sha(data) == BASELINE_SHA256, "LISS-0596 baseline changed"
    return json.loads(data)


def evidence(name: str) -> bytes:
    data = (FIXTURES / name).read_bytes()
    assert sha(data) == baseline()["evidence_sha256"][name], name
    return data


def class_body_evidence(source_path: str) -> bytes:
    record = baseline()
    fixture = record["class_body_source_snapshots"][source_path]
    data = (FIXTURES / fixture).read_bytes()
    assert sha(data) == record["class_body_source_sha256"][source_path]
    assert sha(data) == CLASS_BODY_SOURCE_SHA256[source_path]
    return data


def carrier_after(path: str) -> bytes:
    """Return the one accepted exact inventory projection for carrier 16."""
    assert path == INVENTORY_CARRIER, f"unreviewed LISS-0596 carrier: {path}"
    original = evidence(baseline()["carriers"][path])
    before = (
        b'    actual = old | guard.NEW_TESTS | guard.NEW_FIXTURES | '
        b'{"tests/test_liss_0594_unitarity_family_red.py"}\n'
    )
    after = (
        b"    from tests.liss_0593_guard_support import new_test_paths\n"
        b"    actual = old | guard.NEW_TESTS | guard.NEW_FIXTURES | new_test_paths()\n"
    )
    assert original.count(before) == 1, "ambiguous B08 inventory anchor"
    return original.replace(before, after, 1)


def historical_carrier_bytes(root: Path, path: str, data: bytes) -> bytes:
    """Project original bytes only for the exact reviewed carrier successor."""
    requested = Path(root) / path
    assert requested.is_file(), f"carrier artifact missing: {path}"
    assert requested.read_bytes() == data, f"carrier bytes changed while reading: {path}"
    original = evidence(baseline()["carriers"][path])
    if path == "tests/test_liss_0585_tensor_guard_migration_red.py" and sha(data) == owners.R4_COPY_SHA[path]:
        assert owners.original(path) == original, f"carrier 04 baseline mismatch: {path}"
        return original
    if path == INVENTORY_CARRIER and data == carrier_after(path):
        assert sha(data) == INVENTORY_CARRIER_SHA256, "carrier 16 candidate SHA changed"
        return original
    assert data == original, f"unapproved LISS-0596 carrier edit: {path}"
    return original


def _tree(data: bytes) -> ast.Module:
    return ast.parse(data)


def _class_methods(tree: ast.Module, name: str) -> dict[str, ast.FunctionDef]:
    owner = next(
        node for node in tree.body
        if isinstance(node, ast.ClassDef) and node.name == name
    )
    return {
        node.name: node
        for node in owner.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    }


def _bound_names(node: ast.stmt) -> set[str]:
    if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
        return {node.name}
    if isinstance(node, ast.Assign):
        targets = node.targets
    elif isinstance(node, ast.AnnAssign):
        targets = [node.target]
    else:
        return set()
    return {
        target.id for target in targets if isinstance(target, ast.Name)
    }


def _shared_source_for_owner(owner: str) -> str:
    return (
        "compiler/staqex/typecheck.py"
        if owner.startswith("typechecking/")
        else "compiler/staqex/parser.py"
    )


def _shared_source_nodes(source: str) -> dict[str, ast.stmt]:
    tree = _tree(evidence(SOURCE_PATHS[source]))
    result: dict[str, ast.stmt] = {}
    for node in tree.body:
        for name in _bound_names(node) & set(SHARED_SYMBOL_OWNERS):
            if _shared_source_for_owner(SHARED_SYMBOL_OWNERS[name]) == source:
                assert name not in result, f"duplicate source shared symbol: {name}"
                result[name] = node
    return result


def _shared_symbols_for_source(source: str) -> dict[str, str]:
    return {
        symbol: owner
        for symbol, owner in SHARED_SYMBOL_OWNERS.items()
        if _shared_source_for_owner(owner) == source
        and symbol in _shared_source_nodes(source)
    }


def normalized_shared_declaration(symbol: str, candidate: ast.stmt) -> ast.stmt:
    """Validate the sole approved shared-helper import relocation and normalize it."""
    spec = SHARED_RELATIVE_IMPORTS[symbol]
    assert isinstance(candidate, ast.FunctionDef), (
        f"shared helper owner must remain a function: {symbol}"
    )
    imports = _relative_imports(candidate)
    assert len(imports) == len(spec["imports"]), (
        f"shared-helper relative-import count changed: {symbol}"
    )
    for order, (node, original) in enumerate(
        zip(imports, spec["imports"], strict=True)
    ):
        actual = _import_record(node, order)
        expected = dict(original)
        expected["level"] = original["level"] + 1
        assert actual == expected, f"shared-helper import shape changed: {symbol}"
        original_target = importlib.util.resolve_name(
            "." * original["level"] + (original["module"] or ""),
            spec["source_package"],
        )
        candidate_target = importlib.util.resolve_name(
            "." * node.level + (node.module or ""), spec["owner_package"]
        )
        assert candidate_target == original_target, (
            f"shared-helper import target changed: {symbol}: "
            f"{candidate_target} != {original_target}"
        )
    normalized = copy.deepcopy(candidate)
    for node, original in zip(
        _relative_imports(normalized), spec["imports"], strict=True
    ):
        node.level = original["level"]
    return normalized


def moved_shared_declaration(symbol: str, declaration: ast.stmt) -> ast.stmt:
    """Synthesize only the reviewed one-level import adjustment for its owner."""
    moved = copy.deepcopy(declaration)
    if symbol in SHARED_RELATIVE_IMPORTS:
        for node in _relative_imports(moved):
            node.level += 1
    return moved


def _assert_shared_facade_projection(
    path: str, candidate: ast.Module
) -> None:
    declarations = _shared_source_nodes(path)
    symbols = _shared_symbols_for_source(path)
    for symbol, owner in symbols.items():
        assert not any(
            symbol in _bound_names(node) for node in candidate.body
        ), f"shared definition remains in facade: {symbol}"
        owner_module = owner.removesuffix(".py").replace("/", ".")
        bindings = [
            alias
            for node in _import_nodes(candidate)
            if isinstance(node, ast.ImportFrom)
            and node.level == 1
            and node.module == owner_module
            for alias in node.names
            if alias.name == symbol and alias.asname in (None, symbol)
        ]
        assert len(bindings) == 1, (
            f"facade shared binding must re-export its exact owner: {symbol}"
        )
    assert set(declarations) == set(symbols)


def project_shared_declarations(
    path: str, tree: ast.Module
) -> dict[str, list[ast.stmt]]:
    """Move pinned module declarations and add exact facade re-export imports."""
    symbols = _shared_symbols_for_source(path)
    moved: dict[str, list[ast.stmt]] = {}
    body: list[ast.stmt] = []
    for node in tree.body:
        names = _bound_names(node)
        matched = names & set(symbols)
        if matched:
            assert names <= set(symbols), (
                f"shared declaration carries an unlisted binding: {sorted(names - set(symbols))}"
            )
            owners = {symbols[name] for name in matched}
            assert len(owners) == 1, "one declaration cannot have split owners"
            owner = owners.pop()
            for symbol in matched:
                moved.setdefault(owner, []).append(
                    moved_shared_declaration(symbol, node)
                )
        else:
            body.append(node)

    imports_by_owner: dict[str, list[ast.alias]] = {}
    for symbol, owner in symbols.items():
        imports_by_owner.setdefault(owner, []).append(ast.alias(name=symbol))
    imports = [
        ast.ImportFrom(
            module=owner.removesuffix(".py").replace("/", "."),
            names=aliases,
            level=1,
        )
        for owner, aliases in sorted(imports_by_owner.items())
    ]
    insert_at = 0
    if body and isinstance(body[0], ast.Expr) and isinstance(
        body[0].value, ast.Constant
    ) and isinstance(body[0].value.value, str):
        insert_at = 1
    while insert_at < len(body) and isinstance(body[insert_at], (ast.Import, ast.ImportFrom)):
        insert_at += 1
    tree.body = body[:insert_at] + imports + body[insert_at:]
    return moved


def assert_shared_symbol_layout(root: Path = ROOT) -> None:
    """Require each accepted shared declaration to have one exact owner."""
    root = Path(root)
    source_nodes = {
        **_shared_source_nodes("compiler/staqex/typecheck.py"),
        **_shared_source_nodes("compiler/staqex/parser.py"),
    }
    for symbol, owner in SHARED_SYMBOL_OWNERS.items():
        source = _shared_source_for_owner(owner)
        facade = root / source
        facade_tree = _tree(facade.read_bytes())
        facade_nodes = [
            node for node in facade_tree.body if symbol in _bound_names(node)
        ]
        assert not facade_nodes, f"shared definition remains in facade: {symbol}"

        owner_path = root / "compiler/staqex" / owner
        assert owner_path.is_file(), f"shared-symbol owner missing: {owner}"
        owner_tree = _tree(owner_path.read_bytes())
        owner_nodes = [
            node for node in owner_tree.body if symbol in _bound_names(node)
        ]
        if symbol == "register_parser_constructor":
            assert len(owner_nodes) == 1 and isinstance(
                owner_nodes[0], ast.FunctionDef
            ), "constructor port must have exactly one function owner"
            continue
        assert len(owner_nodes) == 1, (
            f"shared symbol must have exactly one owner: {symbol}"
        )
        expected = source_nodes[symbol]
        comparable = (
            normalized_shared_declaration(symbol, owner_nodes[0])
            if symbol in SHARED_RELATIVE_IMPORTS
            else owner_nodes[0]
        )
        assert ast.dump(comparable, include_attributes=False) == ast.dump(
            expected, include_attributes=False
        ), f"shared implementation changed during move: {symbol}"

        module_name = owner.removesuffix(".py").replace("/", ".")
        imports = [
            alias
            for node in _import_nodes(facade_tree)
            if isinstance(node, ast.ImportFrom)
            and node.level == 1
            and node.module == module_name
            for alias in node.names
            if alias.name == symbol and alias.asname in (None, symbol)
        ]
        assert len(imports) == 1, (
            f"facade must re-export its original shared binding: {symbol}"
        )


def _class_node(tree: ast.Module, name: str) -> ast.ClassDef:
    return next(
        node for node in tree.body
        if isinstance(node, ast.ClassDef) and node.name == name
    )


def _class_name(path: str) -> str:
    return "TypeChecker" if path.endswith("typecheck.py") else "Parser"


def _import_nodes(tree: ast.Module) -> list[ast.stmt]:
    return [node for node in tree.body if isinstance(node, (ast.Import, ast.ImportFrom))]


def _is_ordered_subsequence(expected: list[str], actual: list[str]) -> bool:
    iterator = iter(actual)
    return all(any(candidate == item for candidate in iterator) for item in expected)


def _approved_import_owners() -> dict[str, set[str]]:
    owners: dict[str, set[str]] = {}
    record = baseline()
    for owner_map in (
        record["method_owners"],
        record["method_owners_before_addon"],
    ):
        for symbol, module in owner_map.items():
            owners.setdefault(module, set()).add(symbol)
    for symbol, module in SHARED_SYMBOL_OWNERS.items():
        owners.setdefault(module, set()).add(symbol)
    for module, class_name in record["class_method_classes"].items():
        relative_module = module.removeprefix("compiler/staqex/")
        owners.setdefault(relative_module, set()).add(class_name)
    return owners


def _module_path_for_import(node: ast.ImportFrom) -> str | None:
    if not node.module:
        return None
    if node.level:
        if node.level != 1:
            return None
        try:
            resolved = importlib.util.resolve_name("." + node.module, "compiler.staqex")
        except ImportError:
            return None
    else:
        resolved = node.module
    prefix = "compiler.staqex."
    if not resolved.startswith(prefix):
        return None
    return resolved[len(prefix):].replace(".", "/") + ".py"


def _assert_original_imports_preserved(
    path: str, original: ast.Module, candidate: ast.Module
) -> None:
    original_dumps = [ast.dump(node, include_attributes=False) for node in _import_nodes(original)]
    candidate_imports = _import_nodes(candidate)
    candidate_dumps = [ast.dump(node, include_attributes=False) for node in candidate_imports]
    assert _is_ordered_subsequence(original_dumps, candidate_dumps), (
        f"original facade imports changed: {path}"
    )

    original_counts: dict[str, int] = {}
    for item in original_dumps:
        original_counts[item] = original_counts.get(item, 0) + 1
    for node in candidate_imports:
        rendered = ast.dump(node, include_attributes=False)
        if original_counts.get(rendered, 0):
            original_counts[rendered] -= 1
            continue
        assert isinstance(node, ast.ImportFrom), f"unapproved facade import: {path}"
        assert all(alias.name != "*" for alias in node.names), "wildcard facade import"
        module_path = _module_path_for_import(node)
        approved = _approved_import_owners()
        assert module_path in approved, f"unapproved facade import module: {node.module}"
        for alias in node.names:
            assert alias.name in approved[module_path], (
                f"unapproved facade import symbol: {module_path}:{alias.name}"
            )
            approved_class_alias = (
                alias.name in baseline()["class_method_classes"].values()
                and alias.asname == "_" + alias.name
            )
            assert approved_class_alias or alias.asname in (
                None,
                alias.name,
                APPROVED_FACADE_IMPORT_ALIASES.get(alias.name),
            ), (
                f"unapproved facade import alias: {alias.name} as {alias.asname}"
            )


def _is_constructor_registration_call(node: ast.AST) -> bool:
    return (
        isinstance(node, ast.Expr)
        and isinstance(node.value, ast.Call)
        and isinstance(node.value.func, ast.Name)
        and node.value.func.id == "_register_parser_constructor"
    )


def _constructor_registration_calls(tree: ast.Module) -> list[ast.Expr]:
    return [node for node in tree.body if _is_constructor_registration_call(node)]


def assert_scientific_parser_binding(root: Path = ROOT) -> None:
    """Pin nested-Parser port imports at both scientific grammar owners."""
    expected_by_module = {
        "scientific.py": {"_parse_h1_operator_expression"},
        "scientific_workflow.py": {"_parse_scientific_body_declarations"},
    }
    for module, expected_methods in expected_by_module.items():
        path = Path(root) / "compiler/staqex/parsing" / module
        assert path.is_file(), f"scientific parser owner missing: {module}"
        tree = _tree(path.read_bytes())
        bindings = [
            alias
            for node in tree.body
            if isinstance(node, ast.ImportFrom)
            and node.level == 1
            and node.module == "context"
            for alias in node.names
            if alias.name == "create_nested_parser"
            and alias.asname == "Parser"
        ]
        assert len(bindings) == 1, (
            f"{module} must import create_nested_parser as Parser once"
        )
        functions = _top_level_functions(path)
        assert expected_methods <= set(functions), (
            f"{module} methods missing: {sorted(expected_methods - set(functions))}"
        )
        for method in expected_methods:
            assert len(functions[method]) == 1, f"duplicate scientific method owner: {method}"
            calls = [
                node for node in ast.walk(functions[method][0])
                if isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name)
                and node.func.id == "Parser"
            ]
            assert calls, f"nested Parser call missing from {module}: {method}"


def assert_facade_projection(
    path: str, data: bytes, *, class_body_shape: str | None = None
) -> str:
    """Accept only the immutable facade or the reviewed moved-method shape."""
    assert path in SOURCE_PATHS, f"unreviewed source path: {path}"
    original_bytes = evidence(SOURCE_PATHS[path])
    if data == original_bytes:
        return "pre"

    original = _tree(original_bytes)
    candidate = _tree(data)
    name = _class_name(path)
    original_class = _class_node(original, name)
    candidate_class = _class_node(candidate, name)
    record = baseline()
    class_body_shape = class_body_shape or "pre"
    _assert_original_imports_preserved(path, original, candidate)
    registration: ast.Expr | None = None
    registration_calls = [
        (index, node)
        for index, node in enumerate(candidate.body)
        if _is_constructor_registration_call(node)
    ]
    if path == "compiler/staqex/parser.py":
        assert len(registration_calls) == 1, (
            "Parser facade must register its constructor exactly once"
        )
        registration_index, registration = registration_calls[0]
        call = registration.value
        assert isinstance(call, ast.Call)
        assert len(call.args) == 1 and isinstance(call.args[0], ast.Name)
        assert call.args[0].id == "Parser" and call.keywords == [], (
            "Parser facade must register exactly Parser with no keywords"
        )
        class_index = candidate.body.index(candidate_class)
        assert registration_index == class_index + 1, (
            "Parser constructor registration must immediately follow the class"
        )
    else:
        assert not registration_calls, "TypeChecker facade cannot register Parser"
    source_methods = set(record["source_inventories"][path]) & set(record["method_owners"])
    original_methods = _class_methods(original, name)
    candidate_methods = _class_methods(candidate, name)
    class_moved_methods = {
        method
        for method, owner in record["class_method_owners"].items()
        if owner.startswith(
            "compiler/staqex/parsing/" if path.endswith("parser.py")
            else "compiler/staqex/typechecking/"
        )
    }
    facade_source_methods = (
        source_methods - class_moved_methods
        if class_body_shape == "post" else source_methods
    )
    method_counts: dict[str, int] = {}
    for node in candidate_class.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name in facade_source_methods:
            method_counts[node.name] = method_counts.get(node.name, 0) + 1
    missing = facade_source_methods - set(candidate_methods)
    assert not missing, f"facade method missing: {path}: {sorted(missing)}"
    if class_body_shape == "post":
        retained_moved_methods = class_moved_methods & set(candidate_methods)
        assert not retained_moved_methods, (
            f"moved class methods remain on facade: {path}: "
            f"{sorted(retained_moved_methods)}"
        )
    for method in facade_source_methods:
        before = original_methods[method]
        after = candidate_methods[method]
        assert ast.dump(before.args, include_attributes=False) == ast.dump(
            after.args, include_attributes=False
        ), f"facade method signature changed: {path}:{method}"
        before_return = (
            ast.dump(before.returns, include_attributes=False)
            if before.returns is not None else None
        )
        after_return = (
            ast.dump(after.returns, include_attributes=False)
            if after.returns is not None else None
        )
        assert before_return == after_return, (
            f"facade method return annotation changed: {path}:{method}"
        )
        assert before.type_comment == after.type_comment, (
            f"facade method type comment changed: {path}:{method}"
        )
        before_decorators = [
            ast.dump(node, include_attributes=False) for node in before.decorator_list
        ]
        after_decorators = [
            ast.dump(node, include_attributes=False) for node in after.decorator_list
        ]
        assert before_decorators == after_decorators, (
            f"facade method decorators changed: {path}:{method}"
        )
    duplicates = {method: count for method, count in method_counts.items() if count != 1}
    assert not duplicates, f"duplicate facade method binding: {path}: {duplicates}"

    original_header = copy.deepcopy(original_class)
    candidate_header = copy.deepcopy(candidate_class)
    original_header.body = []
    candidate_header.body = []
    if class_body_shape == "post":
        candidate_header.bases = copy.deepcopy(original_header.bases)
    assert ast.dump(original_header, include_attributes=False) == ast.dump(
        candidate_header, include_attributes=False
    ), f"facade class declaration changed: {path}"

    moved_facade_methods = (
        source_methods | class_moved_methods
        if class_body_shape == "post" else source_methods
    )
    original_unowned = [
        node for node in original_class.body
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        or node.name not in moved_facade_methods
    ]
    candidate_unowned = [
        node for node in candidate_class.body
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        or node.name not in moved_facade_methods
    ]
    assert [ast.dump(node, include_attributes=False) for node in candidate_unowned] == [
        ast.dump(node, include_attributes=False) for node in original_unowned
    ], f"unowned facade class body changed: {path}"

    original_module_nodes = [
        node for node in original.body
        if not isinstance(node, (ast.Import, ast.ImportFrom))
        and not (isinstance(node, ast.ClassDef) and node.name == name)
        and not any(
            symbol in _bound_names(node)
            and _shared_source_for_owner(SHARED_SYMBOL_OWNERS[symbol]) == path
            for symbol in SHARED_SYMBOL_OWNERS
        )
    ]
    candidate_module_nodes = [
        node for node in candidate.body
        if not isinstance(node, (ast.Import, ast.ImportFrom))
        and not (isinstance(node, ast.ClassDef) and node.name == name)
        and node is not registration
        and not any(
            symbol in _bound_names(node)
            and _shared_source_for_owner(SHARED_SYMBOL_OWNERS[symbol]) == path
            for symbol in SHARED_SYMBOL_OWNERS
        )
    ]
    assert [ast.dump(node, include_attributes=False) for node in candidate_module_nodes] == [
        ast.dump(node, include_attributes=False) for node in original_module_nodes
    ], f"unowned facade module body changed: {path}"

    _assert_shared_facade_projection(path, candidate)
    return "post"


def _top_level_functions(path: Path) -> dict[str, list[ast.FunctionDef]]:
    tree = _tree(path.read_bytes())
    functions: dict[str, list[ast.FunctionDef]] = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            functions.setdefault(node.name, []).append(node)
    return functions


def _relative_imports(node: ast.AST) -> list[ast.ImportFrom]:
    return sorted(
        (child for child in ast.walk(node)
         if isinstance(child, ast.ImportFrom) and child.level),
        key=lambda child: (child.lineno, child.col_offset),
    )


def _import_record(node: ast.ImportFrom, order: int) -> dict:
    return {
        "order": order,
        "level": node.level,
        "module": node.module,
        "names": [
            {"name": alias.name, "asname": alias.asname}
            for alias in node.names
        ],
    }


def relative_import_manifest() -> dict:
    return baseline()["method_relative_imports"]


def _validate_original_relative_imports(
    method: str, source: str, original: ast.FunctionDef
) -> None:
    spec = relative_import_manifest()[method]
    assert spec["source"] == source
    actual = [
        _import_record(node, order)
        for order, node in enumerate(_relative_imports(original))
    ]
    assert actual == spec["imports"], f"original relative-import manifest drift: {method}"


def assert_relative_import_manifest() -> None:
    record = baseline()
    manifest = relative_import_manifest()
    assert set(manifest) == {
        "_check_qft_call",
        "check_access_bounds",
        "_member_visibility",
        "_check_external_member_access",
        "_check_mixed_units",
        "_promoted_result_unit",
        "_use_decl",
        "_is_type_first_start",
        "_unary",
    }
    class_names = {
        "compiler/staqex/typecheck.py": "TypeChecker",
        "compiler/staqex/parser.py": "Parser",
    }
    for method, spec in manifest.items():
        assert record["method_owners"][method] == spec["owner"]
        source = spec["source"]
        original = _class_methods(
            _tree(evidence(SOURCE_PATHS[source])), class_names[source]
        )[method]
        _validate_original_relative_imports(method, source, original)


def normalized_candidate_ast(method: str, candidate: ast.FunctionDef) -> ast.FunctionDef:
    """Validate exact relative-import projection, then restore original levels."""
    spec = relative_import_manifest()[method]
    imports = _relative_imports(candidate)
    assert len(imports) == len(spec["imports"]), (
        f"relative-import count changed for {method}"
    )
    for node, original in zip(imports, spec["imports"], strict=True):
        actual = _import_record(node, original["order"])
        expected = dict(original)
        expected["level"] = original["level"] + 1
        assert actual == expected, f"relative-import shape changed for {method}"
        original_target = importlib.util.resolve_name(
            "." * original["level"] + (original["module"] or ""),
            spec["original_package"],
        )
        candidate_target = importlib.util.resolve_name(
            "." * node.level + (node.module or ""), spec["owner_package"]
        )
        assert candidate_target == original_target, (
            f"relative-import target changed for {method}: "
            f"{candidate_target} != {original_target}"
        )
    normalized = copy.deepcopy(candidate)
    for node, original in zip(
        _relative_imports(normalized), spec["imports"], strict=True
    ):
        node.level = original["level"]
    return normalized


def _implementation_modules(root: Path) -> set[str]:
    package = root / "compiler/staqex"
    return {
        path.relative_to(root).as_posix()
        for family in (package / "typechecking", package / "parsing")
        for path in family.glob("*.py")
    }


def method_owner_evidence() -> dict[str, str]:
    return baseline()["method_owners"]


def original_method_ast_hashes() -> dict[str, str]:
    """Derive the accepted method hashes from immutable facade snapshots."""
    record = baseline()
    hashes: dict[str, str] = {}
    class_names = {
        "compiler/staqex/typecheck.py": "TypeChecker",
        "compiler/staqex/parser.py": "Parser",
    }
    for source, class_name in class_names.items():
        tree = _tree(evidence(SOURCE_PATHS[source]))
        for name, node in _class_methods(tree, class_name).items():
            if name in record["method_owners"]:
                assert name not in hashes, f"duplicate immutable method: {name}"
                hashes[name] = sha(
                    ast.dump(node, include_attributes=False).encode()
                )
    assert set(hashes) == set(record["method_owners"]), (
        "method owner inventory does not match immutable source methods"
    )
    return hashes


def assert_baseline_method_ast_hashes() -> None:
    """Reject any baseline method hash that differs from immutable source."""
    assert_method_ast_hashes(baseline())


def assert_method_ast_hashes(record: dict) -> None:
    """Compare a recorded method-hash map with immutable snapshot-derived data."""
    expected = original_method_ast_hashes()
    actual = record["method_ast_sha256"]
    assert set(actual) == set(expected), (
        "baseline method AST hash inventory differs from immutable source snapshots"
    )
    assert actual == expected, (
        "baseline method AST hashes differ from immutable source snapshots"
    )


def assert_class_body_owner_layout(root: Path = ROOT) -> None:
    """Require the approved class-body paths and one exact mixin owner per method."""
    record = baseline()
    root = Path(root)
    paths = set(record["class_body_paths"])
    assert len(paths) == 16, "class-body path inventory must contain the approved 16 paths"
    present = {path for path in paths if (root / path).exists()}
    assert not present or present == paths, {
        "partial class-body path inventory": sorted(present)
    }
    owners = record["class_method_owners"]
    classes = record["class_method_classes"]
    hashes = record["class_method_ast_sha256"]
    assert len(owners) == record["class_method_owner_count"] == 207
    assert set(owners) == set(hashes) | {"check_unit"}
    assert set(owners.values()) <= paths
    assert set(classes) == set(owners.values()) - {
        "compiler/staqex/typechecking/checker_unit_setup.py",
        "compiler/staqex/typechecking/checker_operator_bindings.py",
        "compiler/staqex/typechecking/checker_typed_bindings.py",
        "compiler/staqex/typechecking/checker_state_bindings.py",
    }

    source_methods: dict[str, ast.FunctionDef] = {}
    for source_path, facade_class in (
        ("compiler/staqex/parser.py", "Parser"),
        ("compiler/staqex/typecheck.py", "TypeChecker"),
    ):
        snapshot = _tree(class_body_evidence(source_path))
        source_methods.update(
            _class_methods(snapshot, facade_class)
        )
    expected_hashes = {
        method: hashlib.sha256(
            ast.dump(source_methods[method], include_attributes=False).encode()
        ).hexdigest()
        for method in hashes
    }
    assert hashes == expected_hashes, {
        "missing": sorted(set(expected_hashes) - set(hashes)),
        "extra": sorted(set(hashes) - set(expected_hashes)),
        "value_mismatch": sorted(
            name for name in set(hashes) & set(expected_hashes)
            if hashes[name] != expected_hashes[name]
        )[:10],
    }
    coordinator_hashes = {}
    for source_path, class_name, method in (
        ("compiler/staqex/parser.py", "Parser", "parse"),
        ("compiler/staqex/typecheck.py", "TypeChecker", "check_unit"),
    ):
        node = _class_methods(
            _tree(class_body_evidence(source_path)), class_name
        )[method]
        coordinator_hashes[f"{source_path}/{method}"] = hashlib.sha256(
            ast.dump(node, include_attributes=False).encode()
        ).hexdigest()
    assert record["class_coordinator_source_sha256"] == coordinator_hashes, (
        "coordinator source hashes differ from immutable facade snapshots"
    )
    if not present:
        raise AssertionError("approved class-body mixin modules are not implemented yet")

    failures: dict[str, list[str]] = {}
    for method, relative_module in owners.items():
        module_path = root / relative_module
        expected_class = classes[relative_module]
        try:
            tree = _tree(module_path.read_bytes())
        except FileNotFoundError:
            failures[method] = [f"missing owner module {relative_module}"]
            continue
        class_nodes = [
            node for node in tree.body
            if isinstance(node, ast.ClassDef) and node.name == expected_class
        ]
        if len(class_nodes) != 1:
            failures[method] = [f"expected one {expected_class} in {relative_module}"]
            continue
        definitions = [
            node for node in class_nodes[0].body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
            and node.name == method
        ]
        if method == "check_unit":
            if len(definitions) != 1:
                failures[method] = [f"expected one extracted check_unit in {relative_module}"]
            continue
        actual = [
            ast.dump(node, include_attributes=False)
            for node in definitions
        ]
        original = source_methods[method]
        expected_owner = copy.deepcopy(original)
        owner_package = relative_module.removesuffix(".py").replace("/", ".")
        owner_package = owner_package.rsplit(".", 1)[0]
        expected_imports = _relative_imports(expected_owner)
        actual_imports = _relative_imports(definitions[0]) if len(definitions) == 1 else []
        if len(actual_imports) != len(expected_imports):
            failures[method] = ["relative-import count changed"]
            continue
        for expected_import, actual_import in zip(
            expected_imports, actual_imports, strict=True
        ):
            expected_import.level += 1
            source_target = importlib.util.resolve_name(
                "." * (expected_import.level - 1)
                + (expected_import.module or ""),
                "compiler.staqex",
            )
            owner_target = importlib.util.resolve_name(
                "." * actual_import.level + (actual_import.module or ""),
                owner_package,
            )
            if source_target != owner_target:
                failures[method] = [
                    f"relative import target changed: {source_target} != {owner_target}"
                ]
                break
        else:
            expected_dump = ast.dump(expected_owner, include_attributes=False)
            if actual != [expected_dump]:
                failures[method] = [
                    f"expected one exact body in {relative_module}; count={len(actual)}"
                ]
    assert failures == {}, f"class-body ownership is incomplete: {failures}"

    helper_paths = paths - set(classes)
    for helper_path in helper_paths:
        module = _tree((root / helper_path).read_bytes())
        declarations = [
            node for node in module.body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
        ]
        assert declarations, f"coordinator helper module has no named owner: {helper_path}"

    owner_methods_by_source = {
        "compiler/staqex/parser.py": set(),
        "compiler/staqex/typecheck.py": set(),
    }
    for method, module in owners.items():
        facade_path = (
            "compiler/staqex/parser.py"
            if "/parsing/" in module
            else "compiler/staqex/typecheck.py"
        )
        owner_methods_by_source[facade_path].add(method)

    for facade_path, facade_class in (
        ("compiler/staqex/parser.py", "Parser"),
        ("compiler/staqex/typecheck.py", "TypeChecker"),
    ):
        facade = _class_node(_tree((root / facade_path).read_bytes()), facade_class)
        actual_bases = {
            base.id for base in facade.bases if isinstance(base, ast.Name)
        }
        expected_base_names = {
            "_" + classes[module]
            for module in set(owners.values())
            if module in classes and module.startswith(
                "compiler/staqex/parsing/" if facade_class == "Parser"
                else "compiler/staqex/typechecking/"
            )
        }
        original_bases = {
            base.id
            for base in _class_node(
                _tree(evidence(SOURCE_PATHS[facade_path])), facade_class
            ).bases
            if isinstance(base, ast.Name)
        }
        assert actual_bases == expected_base_names | original_bases, {
            "method-family bases differ": {
                "missing": sorted((expected_base_names | original_bases) - actual_bases),
                "unexpected": sorted(actual_bases - expected_base_names - original_bases),
            }
        }
        expected_imports = sorted(
            (
                module.removeprefix("compiler/staqex/").removesuffix(".py").replace("/", "."),
                classes[module],
                "_" + classes[module],
            )
            for module in set(owners.values())
            if module in classes and module.startswith(
                "compiler/staqex/parsing/" if facade_class == "Parser"
                else "compiler/staqex/typechecking/"
            )
        )
        actual_imports = sorted(
            (
                node.module,
                alias.name,
                alias.asname,
            )
            for node in _import_nodes(_tree((root / facade_path).read_bytes()))
            if isinstance(node, ast.ImportFrom)
            and node.level == 1
            for alias in node.names if alias.asname in expected_base_names
        )
        assert actual_imports == expected_imports, {
            "mixin import bindings differ": (actual_imports, expected_imports)
        }
        facade_methods = _class_methods(
            _tree((root / facade_path).read_bytes()), facade_class
        )
        duplicates = owner_methods_by_source[facade_path] & set(facade_methods)
        assert not duplicates, {
            "moved method names remain bound on the facade": sorted(duplicates)
        }


OPERATOR_HELPERS = {
    "typechecking/operator_registers.py": (
        "_register_set_name", "_is_qft_call", "_check_qft_call",
        "_env_has_register_payload", "_check_silent_qubit_operator_coercion",
    ),
    "typechecking/operator_values.py": (
        "_looks_like_operator_ast", "_ctor_type_name", "_is_classical_coefficient_expr",
        "_is_host_coefficient_call", "_operator_value_kind", "_check_algebra_call",
        "_operator_algebra_error", "_check_matrix_element_middle", "_check_second_quantized_expr",
    ),
}


SIX_OWNERS = {'parsing/bindings.py': ('_is_type_first_start',
                         '_second_quantized_rhs_is_op_dsl',
                         '_tuple_bind',
                         '_state_bind'),
 'parsing/expression_precedence.py': ('_pipe',
                                      '_implies',
                                      '_logical_or',
                                      '_logical_and',
                                      '_comparison',
                                      '_term',
                                      '_factor',
                                      '_tensor',
                                      '_unary',
                                      '_power'),
 'parsing/h1_members.py': ('_parse_h1_theory_members', '_parse_h1_experiment_body'),
 'parsing/module_headers.py': ('_package',
                               '_import',
                               '_dotted_path',
                               '_dotted_path_import',
                               'parse_module_info'),
 'typechecking/local_dimensions.py': ('_local_dimension_type_error',
                                      '_unsupported_local_dimension_error',
                                      '_ty_is_mvp_d3_state',
                                      '_ty_is_deferred_qudit_state',
                                      '_ty_is_deferred_qudit_operator',
                                      '_check_unsupported_qudit_runtime_ty',
                                      '_positive_type_level_int',
                                      '_validate_local_dimension_surface',
                                      '_local_dim_of_state_carrier',
                                      '_check_ket_bra_local_dimension'),
 'typechecking/pipe_inference.py': ('_infer_pipe', '_piped_call', '_pipe_error')}


def six_owner_paths(root):
    paths = {"compiler/staqex/" + module for module in SIX_OWNERS}
    present = {path for path in paths if (root / path).is_file()}
    assert not present or present == paths, "partial six-owner inventory"
    return present


def operator_helper_paths(root):
    """Path inventory for older readers, including later validated splits."""
    return residual_helper_paths(root) | ast_history.model_paths(root) | owners.owner_paths(root) | batch.owner_paths(root)


def residual_helper_paths(root):
    """Include later siblings for inherited readers of the operator inventory."""
    paths = {"compiler/staqex/" + module for module in OPERATOR_HELPERS}
    present = {path for path in paths if (root / path).is_file()}
    assert not present or present == paths, "partial operator helper inventory"
    if present:
        assert _class_body_paths_state(root) == "post"
    siblings = six_owner_paths(root)
    assert not siblings or present, "six owners require operator helpers"
    return present | siblings


def assert_exact_owner_layout(
    root: Path = ROOT, *, owner_map: dict[str, str] | None = None,
    addon_predecessor: bool = False,
) -> None:
    """Require every inventoried body to have one exact module-level owner."""
    assert_baseline_method_ast_hashes()
    record = baseline()
    root = Path(root)
    expected_modules = set(record["implementation_modules_before"])
    if addon_predecessor:
        expected_modules.update({
            "compiler/staqex/typechecking/calls.py",
            "compiler/staqex/typechecking/statements.py",
        })
    else:
        expected_modules.update(
            set(record["successor_production_paths"])
            - {"compiler/staqex/typecheck.py", "compiler/staqex/parser.py"}
            - set(record["implementation_modules_before"])
        )
        if _class_body_paths_state(root) == "post":
            expected_modules.update(record["class_body_paths"])
    helper_paths = residual_helper_paths(root)
    expected_modules.update(helper_paths)
    actual_modules = _implementation_modules(root)
    assert actual_modules == expected_modules, {
        "missing": sorted(expected_modules - actual_modules),
        "unexpected": sorted(actual_modules - expected_modules),
    }

    source_trees = {
        source: _tree((root / source).read_bytes())
        for source in SOURCE_PATHS
    }
    class_names = {
        "compiler/staqex/typecheck.py": "TypeChecker",
        "compiler/staqex/parser.py": "Parser",
    }
    original_methods: dict[str, tuple[str, ast.FunctionDef]] = {}
    for source, cls_name in class_names.items():
        original = _class_methods(_tree(evidence(SOURCE_PATHS[source])), cls_name)
        original_methods.update({name: (source, node) for name, node in original.items()})
    assert_relative_import_manifest()

    owners = owner_map or record["method_owners"]
    if helper_paths:
        owners = dict(owners)
        groups = dict(OPERATOR_HELPERS)
        if six_owner_paths(root):
            groups.update(SIX_OWNERS)
        for module, names in groups.items():
            for name in names:
                owners[name] = module
                for other in {record["method_owners"][name], *groups} - {module}:
                    assert name not in _top_level_functions(root / "compiler/staqex" / other), name
                assert len(_top_level_functions(root / "compiler/staqex" / module).get(name, [])) == 1, name
    assert set(owners) <= set(original_methods), "manifest contains an unknown method"
    failures: dict[str, list[str]] = {}
    for name, module in owners.items():
        path = root / "compiler/staqex" / module
        if not path.is_file():
            failures[name] = [f"missing module {module}"]
            continue
        functions = _top_level_functions(path).get(name, [])
        expected_hash = record["method_ast_sha256"][name]
        if name in relative_import_manifest():
            matching = [
                node for node in functions
                if sha(ast.dump(
                    normalized_candidate_ast(name, node), include_attributes=False
                ).encode()) == expected_hash
            ]
        else:
            matching = [
                node for node in functions
                if sha(ast.dump(node, include_attributes=False).encode()) == expected_hash
            ]
        if len(matching) != 1:
            failures[name] = [
                f"expected one exact module-level body in {module}; found {len(matching)}"
            ]
            continue
        source, original = original_methods[name]
        current = _class_methods(source_trees[source], class_names[source]).get(name)
        if current is not None and sha(ast.dump(current, include_attributes=False).encode()) == expected_hash:
            failures[name].append(f"duplicate implementation remains in facade {source}")
        previous_module = record.get("method_owners_before_addon", {}).get(name)
        if previous_module and previous_module != module:
            previous_path = root / "compiler/staqex" / previous_module
            previous_definitions = (
                _top_level_functions(previous_path).get(name, [])
                if previous_path.is_file()
                else []
            )
            if previous_definitions:
                failures.setdefault(name, []).append(
                    f"duplicate definition remains in previous owner {previous_module}"
                )
    assert failures == {}, f"residual implementation ownership is incomplete: {failures}"
    assert_shared_symbol_layout(root)
    if _class_body_paths_state(root) == "post":
        assert_class_body_owner_layout(root)


def source_shape(root: Path = ROOT) -> str:
    """Validate either the exact pre-split snapshot or the reviewed successor."""
    root = Path(root)
    if root.resolve() == ROOT.resolve():
        return _canonical_source_shape()
    return _source_shape_uncached(root)


@lru_cache(maxsize=1)
def _canonical_source_shape() -> str:
    return _source_shape_uncached(ROOT)


def _source_shape_uncached(root: Path) -> str:
    missing = [path for path in SOURCE_PATHS if not (root / path).is_file()]
    assert not missing, f"source facade missing: {missing}"
    snapshots = {
        path: evidence(filename)
        for path, filename in SOURCE_PATHS.items()
    }
    actual = {}
    for path in SOURCE_PATHS:
        requested = root / path
        assert requested.is_file(), f"source facade missing: {path}"
        actual[path] = requested.read_bytes()
    shapes = {
        path: assert_facade_projection(
            path, data, class_body_shape=_class_body_paths_state(root)
        )
        for path, data in actual.items()
    }
    if set(shapes.values()) == {"pre"}:
        return "pre"
    assert set(shapes.values()) == {"post"}, f"mixed facade source shapes: {shapes}"
    assert all((root / path).is_file() for path in SOURCE_PATHS), "source facade missing"
    if _is_addon_predecessor(root):
        return "post"
    assert_exact_owner_layout(root)
    assert_successor_inventory(root)
    return "post"


def _historical_facade_hashes() -> dict[str, set[str]]:
    from tests import liss_0590_guard_support as operator_reader
    from tests import liss_0591_guard_support as parser_reader
    from tests import liss_0592_guard_support as repair_reader
    return {
        "compiler/staqex/typecheck.py": {
            operator_reader.baseline()["typecheck_sha256"]
        },
        "compiler/staqex/parser.py": {
            parser_reader.baseline()["parser_sha256"],
            repair_reader.baseline()["parser_sha256"],
        },
    }


def _historical_facade_asts() -> dict[str, set[str]]:
    from tests import liss_0590_guard_support as operator_reader

    typecheck = evidence(SOURCE_PATHS["compiler/staqex/typecheck.py"]).decode()
    assert typecheck.count(operator_reader.IMPORT + "\n") == 1
    assert typecheck.count(operator_reader.BLOCK) == 1
    predecessor = typecheck.replace(operator_reader.IMPORT + "\n", "", 1)
    predecessor = predecessor.replace(
        operator_reader.BLOCK,
        operator_reader.evidence_bytes("original-operator.txt").decode(),
        1,
    )
    successor = predecessor.replace(
        operator_reader.evidence_bytes("original-operator.txt").decode(),
        operator_reader.BLOCK,
        1,
    )
    anchor = "@dataclass(frozen=True, slots=True)\nclass Ty:"
    assert successor.count(anchor) == 1
    successor = successor.replace(anchor, operator_reader.IMPORT + "\n" + anchor, 1)
    return {
        "compiler/staqex/typecheck.py": {
            ast.dump(ast.parse(predecessor), include_attributes=False),
            ast.dump(ast.parse(successor), include_attributes=False),
        }
    }


def _is_known_partial_consumer_root(root: Path) -> bool:
    """Recognize the mixed/absent facade roots used by inherited consumers."""
    root = Path(root)
    try:
        from tests import liss_0591_guard_support as parser_support
        parser_root_check = getattr(parser_support, "is_known_parser_root", None)
        if parser_root_check is not None and parser_root_check(root):
            return True
    except AssertionError:
        pass
    historical_hashes = _historical_facade_hashes()
    facade_shapes = []
    for path in SOURCE_PATHS:
        requested = root / path
        if not requested.is_file():
            return True
        if hashlib.sha256(requested.read_bytes()).hexdigest() in historical_hashes[path]:
            return True
        if path in _historical_facade_asts() and ast.dump(
            ast.parse(requested.read_bytes()), include_attributes=False
        ) in _historical_facade_asts()[path]:
            return True
        try:
            facade_shapes.append(assert_facade_projection(
                path, requested.read_bytes(),
                class_body_shape=_facade_class_body_shape(
                    path, requested.read_bytes()
                ),
            ))
        except AssertionError:
            return False
    return len(set(facade_shapes)) > 1


def _facade_class_body_shape(path: str, data: bytes) -> str:
    """Infer facade shape for copied roots that omit the moved mixin modules."""
    record = baseline()
    moved = {
        method
        for method, owner in record["class_method_owners"].items()
        if owner.startswith(
            "compiler/staqex/parsing/" if path.endswith("parser.py")
            else "compiler/staqex/typechecking/"
        )
    }
    present = moved & set(_class_methods(_tree(data), _class_name(path)))
    if present == moved:
        return "pre"
    if not present:
        return "post"
    raise AssertionError(
        f"partial moved-method facade: {path}: {sorted(present)}"
    )


def historical_source_bytes(root: Path, path: str) -> bytes:
    """Return pinned predecessor bytes only after validating the live source."""
    predecessor_sources = baseline()["predecessor_sources"]
    assert path in predecessor_sources, f"unreviewed source path: {path}"
    requested = Path(root) / path
    assert requested.is_file(), f"requested source artifact missing: {path}"
    current = requested.read_bytes()
    original = evidence(predecessor_sources[path])
    if current != original:
        shape = source_shape(Path(root))
        assert shape == "post" or current == original, (
            f"unapproved predecessor source bytes: {path}"
        )
    return original


@contextmanager
def predecessor_facade_source_root(root: Path, source_path: str):
    """Project one validated facade family inside a known mixed consumer root."""
    root = Path(root)
    assert source_path in SOURCE_PATHS, f"unreviewed facade projection: {source_path}"
    source = root / source_path
    assert source.is_file(), f"source facade missing: {source_path}"
    source_shape(ROOT)
    assert assert_facade_projection(
        source_path, source.read_bytes(),
        class_body_shape=_facade_class_body_shape(
            source_path, source.read_bytes()
        ),
    ) == "post", (
        f"requested facade is not a validated LISS-0596 successor: {source_path}"
    )
    assert _is_known_partial_consumer_root(root), "root is not a known mixed consumer shape"

    record = baseline()
    modules = {
        record["method_owners"][name]
        for name in record["source_inventories"][source_path]
        if name in record["method_owners"]
    }
    modules.update(
        owner for symbol, owner in SHARED_SYMBOL_OWNERS.items()
        if _shared_source_for_owner(owner) == source_path
    )
    modules.update(
        owner.removeprefix("compiler/staqex/")
        for owner in record["class_method_classes"]
        if owner.startswith(
            "compiler/staqex/parsing/" if source_path.endswith("parser.py")
            else "compiler/staqex/typechecking/"
        )
    )
    modules.update(
        path.removeprefix("compiler/staqex/")
        for path in record["class_body_paths"]
        if path not in record["class_method_classes"]
        and path.startswith(
            "compiler/staqex/parsing/" if source_path.endswith("parser.py")
            else "compiler/staqex/typechecking/"
        )
    )
    related_paths = {source_path}
    related_paths.update(f"compiler/staqex/{module}" for module in modules)
    predecessor_sources = record["predecessor_sources"]
    restored_paths = related_paths & set(predecessor_sources)

    with tempfile.TemporaryDirectory(prefix="liss0596-facade-predecessor-") as temp:
        destination = Path(temp)
        source_package = root / "compiler/staqex"
        target_package = destination / "compiler/staqex"
        shutil.copytree(
            source_package,
            target_package,
            ignore=shutil.ignore_patterns("__pycache__", ".DS_Store", "*.pyc"),
        )
        for path in restored_paths:
            target = destination / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(evidence(predecessor_sources[path]))
        # These two owner modules are new LISS-0596 successors and therefore
        # have no predecessor bytes. Remove them from the projected history.
        for path in related_paths - set(predecessor_sources):
            target = destination / path
            if target.is_file():
                target.unlink()
        package_marker = root / "compiler/__init__.py"
        if not package_marker.is_file():
            package_marker = ROOT / "compiler/__init__.py"
        if package_marker.is_file():
            target_marker = destination / "compiler/__init__.py"
            target_marker.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(package_marker, target_marker)
        (destination / PREDECESSOR_PROJECTION_MARKER).write_text(
            f"{source_path}\n"
        )
        yield destination


def _production_files(root: Path) -> dict[str, bytes]:
    package = Path(root) / "compiler/staqex"
    assert package.is_dir(), "production package missing"
    return {
        path.relative_to(root).as_posix(): path.read_bytes()
        for path in package.rglob("*")
        if path.is_file()
        and "__pycache__" not in path.parts
        and path.name != ".DS_Store"
        and path.suffix != ".pyc"
    }


def _is_live_package_copy(root, actual):
    """A full live mirror has no receipt and must match every source byte."""
    from tests.liss_0606_retirement_support import RETIRED_PATHS
    from tests.liss_0606_history import source_absences

    if root.resolve() == ROOT.resolve() or (root / ".git").exists():
        return False
    missing = RETIRED_PATHS.difference(actual)
    if not missing or missing != source_absences(ROOT):
        return False
    # Preserve the original partial-owner diagnostic before comparing sets.
    residual_helper_paths(root)
    live = _production_files(ROOT)
    assert actual.keys() == live.keys(), {
        "missing": sorted(live.keys() - actual.keys()),
        "unexpected": sorted(actual.keys() - live.keys()),
    }
    for path, data in actual.items():
        assert not (root / path).is_symlink() and data == live[path], path
    return True


def _semantic_comparison_bytes(before, evidence):
    """Check the outer snapshot independently of the inner source shape."""
    from tests.liss_0593_guard_support import SOURCES

    if evidence is None:
        evidence = {path: owners.historical_bytes(ROOT, path) for path in SOURCES}
    missing = set(SOURCES) - evidence.keys()
    assert not missing, ("semantic", "missing", min(missing))
    extra = evidence.keys() - set(SOURCES)
    assert not extra, ("semantic", "extra", min(extra))
    checked = {}
    for path in SOURCES:
        data = evidence[path]
        assert isinstance(data, bytes) and hashlib.sha256(data).hexdigest() == before[path], (
            "semantic", "changed", path
        )
        checked[path] = data
    return checked


def assert_successor_inventory(
    root: Path = ROOT, *, semantic_evidence: dict[str, bytes] | None = None
) -> set[str]:
    """Require the accepted 25-path layer plus none or all 16 class-body paths."""
    record = baseline()
    root = Path(root)
    actual = _production_files(root)
    if _is_live_package_copy(root, actual):
        # Perform the historical comparison on its authorized source only.
        return assert_successor_inventory(ROOT, semantic_evidence=semantic_evidence)
    ast_history.project_files(root, actual)
    owners.project_files(root, actual)
    batch.project_files(root, actual)
    before = record["production_sha256_before"]
    prior_added = {
        "compiler/staqex/typechecking/calls.py",
        "compiler/staqex/typechecking/statements.py",
    }
    prior_inventory = set(before) | prior_added
    if set(actual) == prior_inventory and _is_addon_predecessor(root):
        return set(record["successor_production_paths"]) - (
            set(record["successor_production_paths"]) - set(before) - prior_added
        )
    class_paths = set(record["class_body_paths"])
    present_class_paths = {path for path in class_paths if (root / path).is_file()}
    assert present_class_paths in (set(), class_paths), {
        "partial class-body path inventory": sorted(present_class_paths)
    }
    added = set(record["successor_production_paths"]) - set(before)
    expected_class_paths = present_class_paths | residual_helper_paths(root)
    expected_inventory = set(before) | added | expected_class_paths
    assert set(actual) == expected_inventory, {
        "missing": sorted(expected_inventory - set(actual)),
        "unexpected": sorted(set(actual) - expected_inventory),
    }
    assert expected_class_paths <= set(actual), "class-body successor path missing"
    # LISS-0593 owns this exact semantic-family projection. Validate that
    # adjacent shape independently, then compare the residual split against
    # the immutable pre-LISS-0593 bytes for those same three paths.
    from tests.liss_0593_guard_support import source_shape as semantic_source_shape

    semantic_source_shape(root)
    actual.update(_semantic_comparison_bytes(before, semantic_evidence))
    changed = {
        path for path, expected in before.items()
        if hashlib.sha256(actual[path]).hexdigest() != expected
    }
    expected_changed = set(record["successor_production_paths"]) - added
    assert changed == expected_changed, {
        "missing_changed_paths": sorted(expected_changed - changed),
        "unexpected_changed_paths": sorted(changed - expected_changed),
    }
    assert added <= set(actual), "new successor module missing"
    return changed | added | expected_class_paths


def _class_body_paths_state(root: Path = ROOT) -> str:
    record = baseline()
    paths = set(record["class_body_paths"])
    present = {path for path in paths if (Path(root) / path).is_file()}
    assert present in (set(), paths), {
        "partial class-body path inventory": sorted(present)
    }
    return "post" if present else "pre"


def expected_successor_paths(root: Path = ROOT) -> set[str]:
    record = baseline()
    expected = set(record["successor_production_paths"])
    if _class_body_paths_state(root) == "post":
        expected.update(record["class_body_paths"])
    return expected | residual_helper_paths(root)


def _copy_history_package(source, destination):
    """Construct a fresh, complete predecessor fixture, never repair a copy."""
    from tests.liss_0606_history import historical_input, source_absences

    package = destination / "compiler/staqex"
    package.mkdir(parents=True)
    for path in source_absences(source):
        target = destination / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(historical_input(source, path))
    shutil.copytree(
        source / "compiler/staqex", package, dirs_exist_ok=True,
        ignore=shutil.ignore_patterns("__pycache__", ".DS_Store", "*.pyc"),
    )


def write_successor_shape(root: Path) -> Path:
    """Build a structural post-shape fixture without implementing behavior."""
    root = Path(root)
    target_package = root / "compiler/staqex"
    _copy_history_package(ROOT, root)

    record = baseline()
    # Reconstruct the predecessor before projecting the successor. The live
    # package may already be post-split, so it is not a valid generation base.
    for path, fixture in record["predecessor_sources"].items():
        destination = root / path
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(evidence(fixture))
    added_paths = set(record["successor_production_paths"]) - set(record["production_inventory_before"])
    for path in (item.removeprefix("compiler/staqex/") for item in added_paths):
        (target_package / path).unlink(missing_ok=True)
    for module in (*OPERATOR_HELPERS, *SIX_OWNERS):
        (target_package / module).unlink(missing_ok=True)
    class_body_paths = set(record["class_body_paths"])
    for path in class_body_paths:
        (root / path).unlink(missing_ok=True)

    class_names = {
        "compiler/staqex/typecheck.py": "TypeChecker",
        "compiler/staqex/parser.py": "Parser",
    }
    owner_methods: dict[str, list[ast.FunctionDef]] = {}
    class_owner_methods: dict[str, list[ast.FunctionDef]] = {}
    owner_declarations: dict[str, list[ast.stmt]] = {}
    for source, class_name in class_names.items():
        tree = _tree(evidence(SOURCE_PATHS[source]))
        class_node = _class_node(tree, class_name)
        class_snapshot = _tree(class_body_evidence(source))
        class_snapshot_methods = _class_methods(class_snapshot, class_name)
        moved = set(record["source_inventories"][source]) & set(record["method_owners"])
        facade_body: list[ast.stmt] = []
        for node in class_node.body:
            if (
                isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                and node.name in record["class_method_owners"]
            ):
                owner = record["class_method_owners"][node.name]
                class_method = class_snapshot_methods[node.name]
                class_owner_methods.setdefault(owner, []).append(
                    copy.deepcopy(class_method)
                )
                if node.name in moved:
                    owner_methods.setdefault(
                        record["method_owners"][node.name], []
                    ).append(copy.deepcopy(node))
                continue
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name in moved:
                owner_methods.setdefault(record["method_owners"][node.name], []).append(
                    copy.deepcopy(node)
                )
                wrapper = copy.deepcopy(node)
                wrapper.body = [ast.Pass()]
                facade_body.append(wrapper)
            else:
                facade_body.append(node)
        class_node.body = facade_body
        owner_modules = {
            module: class_name
            for module, class_name in record["class_method_classes"].items()
            if module.startswith(
                "compiler/staqex/parsing/" if source.endswith("parser.py")
                else "compiler/staqex/typechecking/"
            )
        }
        class_node.bases = [
            ast.Name(id="_" + owner_modules[module], ctx=ast.Load())
            for module in sorted(owner_modules)
        ] + class_node.bases
        new_imports = [
            ast.ImportFrom(
                module=module.removeprefix("compiler/staqex/").removesuffix(".py").replace("/", "."),
                names=[ast.alias(name=class_name, asname="_" + class_name)],
                level=1,
            )
            for module, class_name in sorted(owner_modules.items())
        ]
        import_insert = 0
        if tree.body and isinstance(tree.body[0], ast.Expr) and isinstance(
            tree.body[0].value, ast.Constant
        ) and isinstance(tree.body[0].value.value, str):
            import_insert = 1
        while import_insert < len(tree.body) and isinstance(
            tree.body[import_insert], (ast.Import, ast.ImportFrom)
        ):
            import_insert += 1
        tree.body[import_insert:import_insert] = new_imports
        moved_declarations = project_shared_declarations(source, tree)
        for module, declarations in moved_declarations.items():
            owner_declarations.setdefault(module, []).extend(declarations)
        if source == "compiler/staqex/parser.py":
            tree.body.insert(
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
            class_index = tree.body.index(class_node)
            tree.body.insert(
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
            ast.fix_missing_locations(tree)
        destination = root / source
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(ast.unparse(tree).encode())

    for module, functions in owner_methods.items():
        for function in functions:
            if function.name in relative_import_manifest():
                for node in _relative_imports(function):
                    node.level += 1
        destination = target_package / module
        destination.parent.mkdir(parents=True, exist_ok=True)
        tree = _tree(destination.read_bytes()) if destination.is_file() else ast.Module(
            body=[], type_ignores=[]
        )
        tree.body.extend(owner_declarations.pop(module, []))
        tree.body.extend(functions)
        destination.write_bytes(ast.unparse(tree).encode())

    for module, declarations in owner_declarations.items():
        destination = target_package / module
        destination.parent.mkdir(parents=True, exist_ok=True)
        tree = _tree(destination.read_bytes()) if destination.is_file() else ast.Module(
            body=[], type_ignores=[]
        )
        tree.body.extend(declarations)
        if module == "parsing/context.py":
            tree.body.append(
                ast.parse(
                    "def register_parser_constructor(factory):\n    return None\n"
                ).body[0]
            )
        destination.write_bytes(ast.unparse(tree).encode())

    for module in class_body_paths:
        destination = root / module
        if module in record["class_method_classes"]:
            class_name = record["class_method_classes"][module]
            methods = class_owner_methods.get(module, [])
            for function in methods:
                for imported in _relative_imports(function):
                    imported.level += 1
            class_node = ast.parse(f"class {class_name}:\n    pass\n").body[0]
            assert isinstance(class_node, ast.ClassDef)
            class_node.body = methods or [ast.Pass()]
            destination.parent.mkdir(parents=True, exist_ok=True)
            tree = _tree(destination.read_bytes()) if destination.is_file() else ast.Module(
                body=[], type_ignores=[]
            )
            tree.body.append(class_node)
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(ast.unparse(tree).encode())
        else:
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text("def _synthetic_coordinator_step():\n    return None\n")

    for module in (item.removeprefix("compiler/staqex/") for item in added_paths):
        destination = target_package / module
        if not destination.exists():
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text("\n")
    if "typechecking/context.py" not in owner_declarations:
        destination = target_package / "typechecking/context.py"
        destination.write_bytes(
            destination.read_bytes() + b"\n# successor context projection\n"
        )
    if "parsing/context.py" not in owner_declarations:
        destination = target_package / "parsing/context.py"
        destination.write_bytes(
            destination.read_bytes() + b"\n# successor context projection\n"
        )
    assert source_shape(root) == "post"
    return root


@contextmanager
def predecessor_source_root(root: Path = ROOT):
    """Project only exact candidate bytes into a temporary predecessor view."""
    root = Path(root)
    canonical_root = root.resolve() == ROOT.resolve()
    if canonical_root:
        shape = source_shape(root)
        if shape == "pre" and not _is_addon_predecessor(root):
            yield root
            return
    else:
        # The authoritative candidate must remain valid even when an older
        # consumer supplies an intentionally partial or mixed copied root.
        source_shape(ROOT)
        if any(not (root / path).is_file() for path in SOURCE_PATHS):
            shape = "partial"
        else:
            try:
                shape = source_shape(root)
            except AssertionError:
                if not _is_known_partial_consumer_root(root):
                    raise
                shape = "partial"
    complete_successor = shape == "post" or _is_addon_predecessor(root)
    with tempfile.TemporaryDirectory(prefix="liss0596-predecessor-") as temp:
        destination = Path(temp)
        _copy_history_package(root, destination)
        for path, fixture in baseline()["predecessor_sources"].items():
            source = root / path
            candidate = ROOT / path
            if complete_successor or (not canonical_root and (
                source.is_file()
                and candidate.is_file()
                and source.read_bytes() == candidate.read_bytes()
            )):
                target = destination / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(evidence(fixture))
        projected_added_paths = (
            set(baseline()["successor_production_paths"])
            - set(baseline()["production_inventory_before"])
        ) | set(baseline()["class_body_paths"])
        projected_added_paths.update(residual_helper_paths(root))
        for path in projected_added_paths:
            source = root / path
            candidate = ROOT / path
            if complete_successor or (not canonical_root and (
                source.is_file()
                and candidate.is_file()
                and source.read_bytes() == candidate.read_bytes()
            )):
                (destination / path).unlink(missing_ok=True)
        package_marker = root / "compiler/__init__.py"
        if not package_marker.is_file():
            package_marker = ROOT / "compiler/__init__.py"
        if package_marker.is_file():
            target_marker = destination / "compiler/__init__.py"
            target_marker.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(package_marker, target_marker)
        yield destination


def with_predecessor_projection(
    root: Path, reader, *args, source_path: str | None = None, **kwargs
):
    """Project only complete LISS-0596 trees for older readers.

    Inherited guards often build deliberately partial copied roots. Those
    roots belong to the caller's reader and must not be mistaken for a full
    candidate merely because one facade contains successor bytes.
    """
    root = Path(root)
    if args and source_path is None:
        requested_path = args[0]
        if requested_path in iteration.CHANGED:
            data = (root / requested_path).read_bytes()
            if (root.resolve() != ROOT.resolve()
                    and not iteration.has_r1_paths(root)
                    and hashlib.sha256(data).hexdigest() == iteration.CHANGED[requested_path]
                    and iteration.owner_paths(ROOT)
                    and _is_known_partial_consumer_root(root)):
                # Inherited readers may copy just this approved artifact.
                # Recognizing it does not authorize the partial root as a full R1 tree.
                assert not (root / requested_path).is_symlink(), requested_path
                return iteration.released_bytes(requested_path)
            return batch.historical_bytes(root, requested_path)
        if (requested_path in batch.CHANGED_SHA or requested_path in batch.CALLER_SHA
                or requested_path in iteration.TEST_CHANGED):
            return batch.historical_bytes(root, requested_path)
        if requested_path in owners.SEMANTIC and not (root / requested_path).exists():
            from tests import liss_0593_guard_support as semantic

            if requested_path == semantic.LEGACY and requested_path in history.source_absences(root):
                # Validate the entire historical shape before returning 0593 evidence.
                semantic.source_shape(root)
                return semantic.evidence(requested_path)
        if requested_path in owners.CHANGED - owners.SEMANTIC:
            return owners.historical_bytes(root, requested_path)
        if requested_path in (ast_history.LEGACY, ast_history.FACADE):
            return ast_history.historical_ast(root, requested_path)
        known_successors = set(baseline()["successor_production_paths"]) | set(
            baseline()["class_body_paths"]
        )
        if isinstance(requested_path, str) and requested_path not in known_successors:
            return reader(root, *args, **kwargs)
    try:
        shape = source_shape(root)
    except AssertionError:
        if not _is_known_partial_consumer_root(root):
            raise
        if any(not (root / path).is_file() for path in SOURCE_PATHS):
            return reader(root, *args, **kwargs)
        if source_path is not None:
            if source_path == "compiler/staqex/parser.py":
                from tests import liss_0591_guard_support as parser_support
                parser_root_check = getattr(parser_support, "is_known_parser_root", None)
                try:
                    known_parser = bool(parser_root_check and parser_root_check(root))
                except AssertionError:
                    known_parser = False
                if known_parser:
                    return reader(root, *args, **kwargs)
            requested = root / source_path
            if requested.is_file():
                digest = hashlib.sha256(requested.read_bytes()).hexdigest()
                if digest in _historical_facade_hashes().get(source_path, set()):
                    return reader(root, *args, **kwargs)
                known_asts = _historical_facade_asts().get(source_path, set())
                if ast.dump(
                    ast.parse(requested.read_bytes()), include_attributes=False
                ) in known_asts:
                    return reader(root, *args, **kwargs)
                try:
                    facade_shape = assert_facade_projection(
                        source_path, requested.read_bytes(),
                        class_body_shape=_facade_class_body_shape(
                            source_path, requested.read_bytes()
                        ),
                    )
                except AssertionError:
                    raise
                else:
                    if facade_shape == "post":
                        with predecessor_facade_source_root(root, source_path) as projected:
                            return reader(projected, *args, **kwargs)
        return reader(root, *args, **kwargs)
    if shape == "pre" and not _is_addon_predecessor(root):
        return reader(root, *args, **kwargs)
    with predecessor_source_root(root) as projected:
        (projected / PREDECESSOR_PROJECTION_MARKER).write_text("validated\n")
        return reader(projected, *args, **kwargs)


def _is_addon_predecessor(root: Path) -> bool:
    """Recognize the accepted 17-path candidate before the eight-owner add-on."""
    try:
        assert_exact_owner_layout(
            root,
            owner_map=(
                baseline()["method_owners"]
                | baseline()["method_owners_before_addon"]
            ),
            addon_predecessor=True,
        )
        record = baseline()
        actual = _production_files(root)
        before = record["production_sha256_before"]
        prior_added = {
            "compiler/staqex/typechecking/calls.py",
            "compiler/staqex/typechecking/statements.py",
        }
        assert set(actual) == set(before) | prior_added
        from tests.liss_0593_guard_support import SOURCES as semantic_sources
        for path in semantic_sources:
            actual[path] = (ROOT / path).read_bytes()
        new_paths = set(record["successor_production_paths"]) - set(before) - prior_added
        changed = {
            path for path, expected in before.items()
            if hashlib.sha256(actual[path]).hexdigest() != expected
        }
        assert changed == set(record["successor_production_paths"]) - new_paths - prior_added
    except AssertionError:
        return False
    return True


def predecessor_facade_tree(
    tree: ast.Module,
    path: str,
    *,
    preserve_class_mutations: bool = False,
) -> ast.Module:
    """Project a facade to its predecessor, optionally retaining test mutations."""
    if preserve_class_mutations:
        assert path in SOURCE_PATHS, f"unreviewed facade path: {path}"
        source_shape(ROOT)
        candidate_bytes = (ROOT / path).read_bytes()
        assert assert_facade_projection(
            path, candidate_bytes, class_body_shape=_class_body_paths_state(ROOT)
        ) == "post"
        clean_candidate = _tree(candidate_bytes)
        predecessor = _predecessor_facade_tree(clean_candidate, path)
        return _carry_facade_class_mutations(
            clean_candidate, tree, predecessor, path
        )
    return _predecessor_facade_tree(tree, path)


def _predecessor_facade_tree(tree: ast.Module, path: str) -> ast.Module:
    """Project only an already validated successor facade."""
    assert path in SOURCE_PATHS, f"unreviewed facade path: {path}"
    assert assert_facade_projection(
        path, ast.unparse(tree).encode(),
        class_body_shape=_class_body_paths_state(ROOT),
    ) == "post"
    original = _tree(evidence(SOURCE_PATHS[path]))
    result = copy.deepcopy(tree)
    class_name = _class_name(path)
    original_class = _class_node(original, class_name)
    result_class = _class_node(result, class_name)
    result_class.bases = copy.deepcopy(original_class.bases)
    result_class.keywords = copy.deepcopy(original_class.keywords)
    result_class.decorator_list = copy.deepcopy(original_class.decorator_list)
    if hasattr(result_class, "type_params"):
        result_class.type_params = copy.deepcopy(original_class.type_params)
    # The predecessor facade owns every original class-body member again.
    # Mutations from the caller's candidate tree are carried into this clean
    # historical projection by _carry_facade_class_mutations below.
    result_class.body = copy.deepcopy(original_class.body)
    shared_symbols = set(_shared_symbols_for_source(path))
    candidate_module_nodes = iter(
        node
        for node in result.body
        if not isinstance(node, (ast.Import, ast.ImportFrom))
        and not (isinstance(node, ast.ClassDef) and node.name == class_name)
        and not _is_constructor_registration_call(node)
        and not (_bound_names(node) & shared_symbols)
    )
    restored: list[ast.stmt] = []
    for node in original.body:
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            restored.append(copy.deepcopy(node))
        elif isinstance(node, ast.ClassDef) and node.name == class_name:
            restored.append(result_class)
        elif _bound_names(node) & shared_symbols:
            restored.append(copy.deepcopy(node))
        else:
            restored.append(next(candidate_module_nodes))
    assert next(candidate_module_nodes, None) is None, (
        "unexpected facade module statement during predecessor projection"
    )
    result.body = restored
    return result


def _facade_class_member_key(node: ast.stmt) -> tuple[str, str]:
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        return "function", node.name
    names = sorted(_bound_names(node))
    if names:
        return "binding", ",".join(names)
    return "node", ast.dump(node, include_attributes=False)


def _ast_value_signature(value):
    if isinstance(value, ast.AST):
        return ast.dump(value, include_attributes=False)
    if isinstance(value, list):
        return tuple(_ast_value_signature(item) for item in value)
    return value


def _carry_facade_class_mutations(
    candidate: ast.Module,
    mutated: ast.Module,
    predecessor: ast.Module,
    path: str,
) -> ast.Module:
    """Carry only class-member AST deltas onto a validated predecessor view."""
    class_name = _class_name(path)
    candidate_class = _class_node(candidate, class_name)
    mutated_class = _class_node(mutated, class_name)
    predecessor_class = _class_node(predecessor, class_name)

    candidate_members = {
        _facade_class_member_key(node): node for node in candidate_class.body
    }
    mutated_members = {
        _facade_class_member_key(node): node for node in mutated_class.body
    }
    predecessor_members = {
        _facade_class_member_key(node): node for node in predecessor_class.body
    }

    for key, candidate_node in candidate_members.items():
        mutated_node = mutated_members.get(key)
        predecessor_node = predecessor_members.get(key)
        if mutated_node is None:
            if predecessor_node is not None:
                predecessor_class.body.remove(predecessor_node)
            continue
        if ast.dump(candidate_node, include_attributes=False) == ast.dump(
            mutated_node, include_attributes=False
        ):
            continue
        if predecessor_node is None:
            predecessor_class.body.append(copy.deepcopy(mutated_node))
            continue
        if not isinstance(
            candidate_node, (ast.FunctionDef, ast.AsyncFunctionDef)
        ) or not isinstance(mutated_node, type(candidate_node)) or not isinstance(
            predecessor_node, type(candidate_node)
        ):
            predecessor_class.body[
                predecessor_class.body.index(predecessor_node)
            ] = copy.deepcopy(mutated_node)
            continue
        for field in candidate_node._fields:
            original_value = getattr(candidate_node, field)
            changed_value = getattr(mutated_node, field)
            if _ast_value_signature(original_value) == _ast_value_signature(
                changed_value
            ):
                continue
            setattr(predecessor_node, field, copy.deepcopy(changed_value))

    for key, mutated_node in mutated_members.items():
        if key not in candidate_members:
            predecessor_class.body.append(copy.deepcopy(mutated_node))
    return predecessor


def read_predecessor(root: Path, reader, *args, **kwargs):
    """Run a predecessor reader against a private LISS-0596 pre-split tree."""
    with predecessor_source_root(root) as projected:
        return reader(projected, *args, **kwargs)


def successor_support_carrier(path: str, data: bytes) -> bytes:
    """Compose the exact LISS-0596 reader projection over an accepted carrier."""
    if path == "tests/liss_0590_guard_support.py":
        original = (
            b'    """Undo only reviewed nodes; preserve mutations to every other original node."""\n'
        )
        addition = b'''    from tests import liss_0596_guard_support as residual
    try:
        shape = residual.source_shape(directory)
    except AssertionError:
        shape = "other"
    if shape == "post":
        projected_tree = residual.predecessor_facade_tree(
            tree, TYPECHECK, preserve_class_mutations=True
        )
        with residual.predecessor_source_root(directory) as projected_root:
            return restore_typechecker_tree(projected_tree, projected_root)
'''
        data = _replace_bytes_once(data, original, original + addition)
        carrier_anchor = b'def carrier_after(path):\n    """Exact allowed import/read substitutions; original assertions remain intact."""\n'
        carrier_addition = (
            b'    if path == "tests/test_liss_0584_repair_boundary_red.py":\n'
            b"        data = (ROOT / path).read_bytes()\n"
            b'        assert hashlib.sha256(data).hexdigest() == "638462ee7118c5bbbb1ab463282a72e0c4d2ac2bed3abd1ac02311e076e26211"\n'
            b"        return data\n"
        )
        if carrier_anchor in data and carrier_addition not in data:
            data = _replace_bytes_once(data, carrier_anchor, carrier_anchor + carrier_addition)
        return _wrap_reader_bytes(data, "readonly_bytes", "_readonly_bytes_before_liss0596")

    if path == "tests/liss_0591_guard_support.py":
        data = _replace_bytes_once(data, b"from pathlib import Path\n", b"from pathlib import Path\nimport shutil\n")
        data = _wrap_reader_bytes(data, "parser_bytes", "_parser_bytes_before_liss0596")
        data = _wrap_reader_bytes(data, "readonly_bytes", "_readonly_bytes_before_liss0596")
        anchor = b'    expected = set(baseline()["production_paths"]) | successors\n'
        addition = b'''    prior_residual_successors = {
        "compiler/staqex/typechecking/calls.py",
        "compiler/staqex/typechecking/statements.py",
    }
    addon_residual_successors = {
        "compiler/staqex/parsing/dirac.py",
        "compiler/staqex/parsing/evolution.py",
        "compiler/staqex/parsing/operator_domains.py",
        "compiler/staqex/parsing/scientific_workflow.py",
        "compiler/staqex/parsing/type_references.py",
        "compiler/staqex/typechecking/array_bindings.py",
        "compiler/staqex/typechecking/operator_domains.py",
        "compiler/staqex/typechecking/units.py",
    }
    from tests import liss_0596_guard_support as residual
    class_body_successors = set(residual.baseline()["class_body_paths"]) & paths
    residual_successors = (prior_residual_successors | addon_residual_successors) & paths
    if residual_successors:
        if residual_successors == prior_residual_successors:
            pass
        elif residual_successors == prior_residual_successors | addon_residual_successors:
            from tests import liss_0596_guard_support as residual
            residual.assert_successor_inventory(directory)
        else:
            raise AssertionError("missing LISS-0596 successor path")
    if class_body_successors:
        assert class_body_successors == set(residual.baseline()["class_body_paths"]), (
            "missing LISS-0596 class-body successor path"
        )
        from tests import liss_0596_guard_support as residual
        residual.assert_successor_inventory(directory)
'''
        if anchor in data:
            data = _replace_bytes_once(data, anchor, addition + anchor)
            old_expected = anchor
            new_expected = b'    expected = set(baseline()["production_paths"]) | successors | residual_successors | class_body_successors\n'
            data = _replace_bytes_once(data, old_expected, new_expected)
        else:
            assert b"class_body_successors" in data and b"residual_successors" in data, (
                "missing reviewed LISS-0596 inventory projection"
            )
        inventory_line = b'    expected = set(baseline()["production_paths"]) | successors | residual_successors | class_body_successors\n'
        data = _replace_bytes_once(
            data, inventory_line,
            b"    operator_helpers = residual.operator_helper_paths(Path(directory))\n"
            b"    if operator_helpers:\n"
            b"        residual.assert_exact_owner_layout(directory)\n"
            + inventory_line.rstrip(b"\n") + b" | operator_helpers\n",
        )
        carrier_anchor = b"def carrier_after(path):\n"
        carrier_addition = (
            b'    if path == "tests/test_liss_0584_repair_boundary_red.py":\n'
            b"        from tests import liss_0596_guard_support as residual\n"
            b"        return residual.evidence(residual.baseline()[\"carriers\"][path])\n"
        )
        if carrier_addition not in data:
            data = _replace_bytes_once(
                data, carrier_anchor, carrier_anchor + carrier_addition
            )
        anchor = b'def copy_parser_dependencies(origin, destination):\n'
        addition = b'''    from tests import liss_0596_guard_support as residual
    try:
        residual_shape = residual.source_shape(origin)
    except AssertionError:
        residual_shape = "other"
    if residual_shape == "post":
        shutil.copytree(
            Path(origin) / "compiler/staqex",
            Path(destination) / "compiler/staqex",
            dirs_exist_ok=True,
            ignore=shutil.ignore_patterns("__pycache__", ".DS_Store", "*.pyc"),
        )
'''
        data = _replace_bytes_once(data, anchor, anchor + addition)
        tail = b"    return text.encode()\n"
        index = data.rfind(tail)
        assert index >= 0, "missing carrier candidate return"
        replacement = b'''    result = text.encode()
    if path in {
        "tests/liss_0590_guard_support.py",
        "tests/liss_0592_guard_support.py",
    }:
        from tests.liss_0596_guard_support import successor_support_carrier
        result = successor_support_carrier(path, result)
    return result
'''
        data = data[:index] + replacement + data[index + len(tail):]
        anchor = b'    """Closed substitutions; originals come only from the repaired Git base."""\n'
        addition = (
            b"    if path == \"tests/liss_0590_guard_support.py\":\n"
            b"        from tests.liss_0593_guard_support import evidence as semantic_carrier_evidence\n"
            b"        return semantic_carrier_evidence(path)\n"
        )
        data = _replace_bytes_once(data, anchor, anchor + addition)
        old_assert_carriers = b'''def assert_carriers(directory=ROOT):
    for path in baseline()["carriers"]:
        from tests.liss_0593_guard_support import historical_carrier_bytes
        assert historical_carrier_bytes(directory, path, (Path(directory) / path).read_bytes()) == carrier_after(path), path
'''
        new_assert_carriers = b'''def assert_carriers(directory=ROOT):
    for path in baseline()["carriers"]:
        assert historical_test_bytes(directory, path) == evidence(
            baseline()["carriers"][path]
        ), path
'''
        data = _replace_bytes_once(data, old_assert_carriers, new_assert_carriers)
        carrier_original = b'''    if path in baseline()["carriers"]:
        original = evidence(baseline()["carriers"][path])
'''
        carrier_phase1 = b'''    if (
        path == "tests/test_liss_0592_boundary_red.py"
        and sha(data) == "9b6eca628ae947dcd3c742f1381440fdeea80b80bdb89337672b94934cb3ddad"
    ):
        return evidence(baseline()["carriers"][path])
    if path in baseline()["carriers"]:
        original = evidence(baseline()["carriers"][path])
'''
        data = _replace_bytes_once(data, carrier_original, carrier_phase1)
        return data

    if path == "tests/liss_0592_guard_support.py":
        data = _wrap_reader_bytes(data, "original_parser_bytes", "_original_parser_bytes_before_liss0596")
        anchor = b"def carrier_after(path):\n"
        addition = (
            b"    if path == \"tests/liss_0590_guard_support.py\":\n"
            b"        from tests.liss_0591_guard_support import evidence as predecessor_evidence, baseline as predecessor_baseline\n"
            b"        return predecessor_evidence(predecessor_baseline()[\"carriers\"][path])\n"
        )
        data = _replace_bytes_once(data, anchor, anchor + addition)
        anchor = b"    return text.encode()\n"
        index = data.rfind(anchor)
        assert index >= 0, "missing LISS-0592 carrier candidate return"
        replacement = (
            b"    result = text.encode()\n"
            b"    if path == \"tests/liss_0590_guard_support.py\":\n"
            b"        from tests.liss_0596_guard_support import successor_support_carrier\n"
            b"        result = successor_support_carrier(path, result)\n"
            b"    return result\n"
        )
        return data[:index] + replacement + data[index + len(anchor):]

    if path == "tests/liss_0593_guard_support.py":
        return _wrap_reader_bytes(data, "readonly_bytes", "_readonly_bytes_before_liss0596")

    raise AssertionError(f"unreviewed LISS-0596 carrier projection: {path}")


def _wrap_reader_bytes(data: bytes, name: str, prior_name: str) -> bytes:
    anchor = f"def {name}(directory".encode()
    line = next((line for line in data.splitlines(keepends=True) if line.startswith(anchor)), None)
    assert line is not None, f"missing reader definition: {name}"
    signature = line.decode().rstrip("\n")
    parameter = "path" if name == "readonly_bytes" else None
    call_args = "directory, " + prior_name + (", path" if parameter else "")
    wrapper = (
        f"{signature}\n"
        "    from tests.liss_0596_guard_support import with_predecessor_projection\n"
        f"    return with_predecessor_projection({call_args})\n\n\n"
        f"def {prior_name}(directory" + (", path" if parameter else "") + "):\n"
    ).encode()
    data = _replace_bytes_once(data, line, wrapper)
    # Preserve the original body under the predecessor-specific name. The
    # inserted wrapper is immediately followed by that renamed definition.
    old_suffix = f"def {name}(directory".encode()
    assert data.count(old_suffix) == 1, "reader wrapper duplication"
    return data


def _replace_bytes_once(data: bytes, old: bytes, new: bytes) -> bytes:
    assert data.count(old) == 1, f"ambiguous carrier projection anchor: {old[:80]!r}"
    return data.replace(old, new, 1)


def assert_source_paths(root: Path = ROOT) -> None:
    assert source_shape(root) in {"pre", "post"}


def new_test_paths() -> set[str]:
    return NEW_TESTS | NEW_FIXTURES
