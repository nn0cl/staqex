"""LISS-0596 exact source evidence and successor ownership checks."""

from __future__ import annotations

import ast
import copy
import hashlib
import importlib.util
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests/fixtures/liss_0596"
BASELINE_SHA256 = "6da2c7d09d42c19f947eb27f5b1aa1cd526d74ca7a97a325931434f38667208d"
INVENTORY_CARRIER = "tests/test_liss_0591_guard_migration_red.py"
INVENTORY_CARRIER_SHA256 = "6994f0f3e70b6a88b5f90b795cb93366dce9eb93693809f85e6cebd256a4a606"
SOURCE_PATHS = {
    "compiler/staqex/typecheck.py": "source-typecheck.txt",
    "compiler/staqex/parser.py": "source-parser.txt",
}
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
APPROVED_FACADE_IMPORT_ALIASES = {
    "register_parser_constructor": "_register_parser_constructor",
}
NEW_TESTS = {
    "tests/liss_0596_guard_support.py",
    "tests/test_liss_0596_residual_body_split_red.py",
}
NEW_FIXTURES = {
    "tests/fixtures/liss_0596/baseline.json",
    "tests/fixtures/liss_0596/source-typecheck.txt",
    "tests/fixtures/liss_0596/source-parser.txt",
    *(f"tests/fixtures/liss_0596/carrier-{index:02}.txt" for index in range(16)),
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
    for symbol, module in method_owner_evidence().items():
        owners.setdefault(module, set()).add(symbol)
    for symbol, module in SHARED_SYMBOL_OWNERS.items():
        owners.setdefault(module, set()).add(symbol)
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
            assert alias.asname in (
                None,
                alias.name,
                APPROVED_FACADE_IMPORT_ALIASES.get(alias.name),
            ), (
                f"unapproved facade import alias: {alias.name} as {alias.asname}"
            )


def assert_scientific_parser_binding(root: Path = ROOT) -> None:
    """Pin the nested-Parser port import and both relocated call sites."""
    path = Path(root) / "compiler/staqex/parsing/scientific.py"
    assert path.is_file(), "scientific parser successor module missing"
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
        "scientific successor must import create_nested_parser as Parser once"
    )

    expected_methods = {
        "_parse_h1_operator_expression",
        "_parse_scientific_body_declarations",
    }
    functions = _top_level_functions(path)
    assert expected_methods <= set(functions), (
        f"scientific successor methods missing: {sorted(expected_methods - set(functions))}"
    )
    for method in expected_methods:
        assert len(functions[method]) == 1, f"duplicate scientific method owner: {method}"
        calls = [
            node for node in ast.walk(functions[method][0])
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "Parser"
        ]
        assert calls, f"nested Parser call missing from scientific method: {method}"


def assert_facade_projection(path: str, data: bytes) -> str:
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
    source_methods = set(record["source_inventories"][path]) & set(record["method_owners"])
    candidate_methods = _class_methods(candidate, name)
    method_counts: dict[str, int] = {}
    for node in candidate_class.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name in source_methods:
            method_counts[node.name] = method_counts.get(node.name, 0) + 1
    missing = source_methods - set(candidate_methods)
    assert not missing, f"facade method missing: {path}: {sorted(missing)}"
    duplicates = {method: count for method, count in method_counts.items() if count != 1}
    assert not duplicates, f"duplicate facade method binding: {path}: {duplicates}"

    original_header = copy.deepcopy(original_class)
    candidate_header = copy.deepcopy(candidate_class)
    original_header.body = []
    candidate_header.body = []
    assert ast.dump(original_header, include_attributes=False) == ast.dump(
        candidate_header, include_attributes=False
    ), f"facade class declaration changed: {path}"

    original_unowned = [
        node for node in original_class.body
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        or node.name not in source_methods
    ]
    candidate_unowned = [
        node for node in candidate_class.body
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        or node.name not in source_methods
    ]
    assert [ast.dump(node, include_attributes=False) for node in candidate_unowned] == [
        ast.dump(node, include_attributes=False) for node in original_unowned
    ], f"unowned facade class body changed: {path}"

    original_module_nodes = [
        node for node in original.body
        if not isinstance(node, (ast.Import, ast.ImportFrom))
        and not (isinstance(node, ast.ClassDef) and node.name == name)
    ]
    candidate_module_nodes = [
        node for node in candidate.body
        if not isinstance(node, (ast.Import, ast.ImportFrom))
        and not (isinstance(node, ast.ClassDef) and node.name == name)
    ]
    assert [ast.dump(node, include_attributes=False) for node in candidate_module_nodes] == [
        ast.dump(node, include_attributes=False) for node in original_module_nodes
    ], f"unowned facade module body changed: {path}"

    _assert_original_imports_preserved(path, original, candidate)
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
    record = baseline()
    expected = original_method_ast_hashes()
    assert record["method_ast_sha256"] == expected, (
        "baseline method AST hashes differ from immutable source snapshots"
    )


def assert_exact_owner_layout(root: Path = ROOT) -> None:
    """Require every inventoried body to have one exact module-level owner."""
    assert_baseline_method_ast_hashes()
    record = baseline()
    root = Path(root)
    expected_modules = set(record["implementation_modules_before"])
    expected_modules.update({
        "compiler/staqex/typechecking/calls.py",
        "compiler/staqex/typechecking/statements.py",
    })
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

    owners = record["method_owners"]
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
    assert failures == {}, f"residual implementation ownership is incomplete: {failures}"


def source_shape(root: Path = ROOT) -> str:
    """Validate either the exact pre-split snapshot or the reviewed successor."""
    root = Path(root)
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
        path: assert_facade_projection(path, data)
        for path, data in actual.items()
    }
    if set(shapes.values()) == {"pre"}:
        return "pre"
    assert set(shapes.values()) == {"post"}, f"mixed facade source shapes: {shapes}"
    assert all((root / path).is_file() for path in SOURCE_PATHS), "source facade missing"
    assert_exact_owner_layout(root)
    return "post"


def historical_source_bytes(root: Path, path: str) -> bytes:
    """Return original bytes only after validating the real requested source."""
    assert path in SOURCE_PATHS, f"unreviewed source path: {path}"
    requested = Path(root) / path
    assert requested.is_file(), f"requested source artifact missing: {path}"
    current = requested.read_bytes()
    original = evidence(SOURCE_PATHS[path])
    if current != original:
        assert source_shape(Path(root)) == "post"
    return original


def assert_source_paths(root: Path = ROOT) -> None:
    assert source_shape(root) in {"pre", "post"}


def new_test_paths() -> set[str]:
    return NEW_TESTS | NEW_FIXTURES
