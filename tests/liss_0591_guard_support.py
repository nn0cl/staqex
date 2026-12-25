"""P09/B03: exact raw evidence projections; AST-only shapes are never imported."""

import ast
from tests.liss_0593_guard_support import NEW_TESTS as _semantic_tests, NEW_FIXTURES as _semantic_fixtures
from tests import liss_0596_guard_support as _residual
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import textwrap

ROOT = Path(__file__).resolve().parents[1]
SOURCE_EVIDENCE_ROOT = ROOT
FIXTURES = ROOT / "tests/fixtures/liss_0591"
PARSER = "compiler/staqex/parser.py"
OPERATORS = "compiler/staqex/parsing/operators.py"
CONTEXT = "compiler/staqex/parsing/operator_context.py"
UNITARITY_FACADE = "compiler/staqex/unitarity_check.py"
UNITARITY_SUCCESSORS = {
    "compiler/staqex/unitarity_ast.py": "21c64e253974e7a6654b340fa47eb7d1b0505ba9388796f5874311d2c2a88476",
    "compiler/staqex/unitarity_closed.py": "35c760036dd633887404b57fc3a363bfb211a93c3c263f58dc2f1625b760e927",
    "compiler/staqex/unitarity_expression.py": "9da5269596155f334cefd4641d491eebbebe43cd681c2bda9cd9173c89c998d6",
    "compiler/staqex/unitarity_lineage.py": "07007ed7709482254859067826d07fb6ddb6a6e9875d4b02245535a03273b9df",
    "compiler/staqex/unitarity_operators.py": "06d86fee8520d344636db717cae9fcde20cef79ed1ef6b51f5230e5cd5ce600a",
    "compiler/staqex/unitarity_transparency.py": "88856953ceb5013244fe8ab1ba9e2ae79034ac1ca64ad652fc967503150c6359",
}
UNITARITY_SOURCE_PATHS = {UNITARITY_FACADE, *UNITARITY_SUCCESSORS}
UNITARITY_FACADE_SHA256 = "aa81cb2059c4637cda4b4b586bcbb27deb85a8608b8b35a0ae8413d3fcf48102"
IMPORT = "from .parsing.operators import _legacy_parse_operator_expression as _operator_parse_successor\n"
BLOCK = '''    _legacy_parse_operator_expression = _operator_parse_successor

    @staticmethod
    def _operator_parse_error(message: str, line: int, col: int) -> ParseError:
        return ParseError(message, line, col)

'''
OWNER_IMPORTS = '''from ..ast_nodes import OpAttr, OpCall, OpHop, OpIndexed, OpLit, OpPauli, OpVar
from ..tokens import TokenKind
from .operator_context import OperatorParseContext

'''
OWNER_EXPORTS = '''__all__ = [
    "Any",
    "ParserContext",
    "annotations",
    "parse_operator_expression",
]

'''
CONTEXT_SOURCE = '''"""Narrow, declaration-only operator primary context."""
from __future__ import annotations
from typing import Any, Protocol
from ..ast_nodes import Expr, OpExpr, Span
from ..tokens import Token, TokenKind

class OperatorParseContext(Protocol):
    _prev: Token | None
    def _span(self) -> Span: ...
    def _match(self, *kinds: TokenKind) -> bool: ...
    def _check(self, kind: TokenKind) -> bool: ...
    def _advance(self) -> Token: ...
    def _expect(self, kind: TokenKind) -> Token: ...
    def _peek(self) -> Token: ...
    def _op_expression(self) -> OpExpr | Expr: ...
    def _ket_or_outer(self, token: Token, span: Span) -> Expr: ...
    def _comma_op_expr_items(self, closer: TokenKind) -> list[Any]: ...
    def _algebra_call(self, name: str, items: list[Any], span: Span) -> Expr: ...
    def _op_binder(self, name: str, span: Span) -> OpExpr: ...
    def _operator_parse_error(self, message: str, line: int, col: int) -> Exception: ...
'''
NEW_TESTS = {
    "tests/liss_0591_guard_support.py", "tests/liss_0591_behavior_support.py",
    "tests/test_liss_0591_ownership_red.py", "tests/test_liss_0591_behavior_red.py",
    "tests/test_liss_0591_consumers_red.py", "tests/test_liss_0591_guard_migration_red.py",
}
NEW_FIXTURES = {"tests/fixtures/liss_0591/" + name for name in
                ["baseline.json", "original-primary.txt", "original-operators.txt",
                 *("carrier-%d.txt" % i for i in range(6)), "behavior.json"]}


NEW_TESTS = NEW_TESTS | _semantic_tests
NEW_FIXTURES = NEW_FIXTURES | _semantic_fixtures


def sha(data):
    return hashlib.sha256(data).hexdigest()


def dump(tree):
    return ast.dump(tree, include_attributes=False)


def baseline():
    data = (FIXTURES / "baseline.json").read_bytes()
    assert sha(data) == "340bb8054391e2f592709d4511ec24b0ed82e2d3941b4b5aa488cdc91e620d63", "0591 baseline changed"
    return json.loads(data)


def evidence(name):
    data = (FIXTURES / name).read_bytes()
    assert sha(data) == baseline()["evidence_sha256"][name], name
    return data


def original_method():
    node = ast.parse("class Parser:\n" + evidence("original-primary.txt").decode()).body[0].body[0]
    assert sha(dump(node).encode()) == baseline()["original_method_ast"]
    return node


def algorithm_source():
    text = textwrap.dedent(evidence("original-primary.txt").decode())
    assert text.count("raise ParseError(") == 3
    return text.replace("(self):", "(self: OperatorParseContext):", 1).replace(
        "raise ParseError(", "raise self._operator_parse_error(")


def expected_operators():
    algorithm = algorithm_source().encode()
    # E03 permits one final LF removal in the new owner only, not in evidence
    # or the raw facade inverse. Reject a different historical suffix first.
    assert algorithm.endswith(b"\n\n") and not algorithm.endswith(b"\n\n\n"), "original primary EOF changed"
    return (evidence("original-operators.txt") + b"\n" + OWNER_IMPORTS.encode()
            + OWNER_EXPORTS.encode() + algorithm[:-1])


def assert_successor(directory):
    directory = Path(directory)
    assert (directory / OPERATORS).is_file(), "primary successor missing"
    assert (directory / CONTEXT).is_file(), "primary context missing"
    data = (directory / OPERATORS).read_bytes()
    if data != expected_operators():
        # LISS-0596 adds other reviewed parser methods to this same owner
        # module. Validate that complete successor independently, then keep
        # this predecessor guard's exact algorithm-byte oracle intact.
        assert _residual.source_shape(_residual.ROOT) in {"pre", "post"}, "unrecognized composed successor"
        assert data == (_residual.ROOT / OPERATORS).read_bytes(), (
            "primary owner algorithm/import bytes changed"
        )
    algorithm = [
        node for node in ast.parse(data).body
        if isinstance(node, ast.FunctionDef)
        and node.name == "_legacy_parse_operator_expression"
    ]
    assert len(algorithm) == 1, "primary algorithm missing or duplicated"
    lines = data.splitlines(keepends=True)
    actual_algorithm = b"".join(lines[algorithm[0].lineno - 1:algorithm[0].end_lineno])
    expected_algorithm = algorithm_source().encode()
    assert expected_algorithm.endswith(b"\n\n"), "original primary EOF changed"
    assert actual_algorithm in (expected_algorithm, expected_algorithm[:-1]), (
        "primary owner algorithm/import bytes changed"
    )
    assert (directory / CONTEXT).read_bytes() == CONTEXT_SOURCE.encode(), "primary context changed"


def installed(data):
    tree = ast.parse(data)
    return any(isinstance(n, ast.ImportFrom) and n.module == "parsing.operators" for n in tree.body)


def parser_bytes(directory):
    from tests.liss_0596_guard_support import with_predecessor_projection
    return with_predecessor_projection(
        directory, _parser_bytes_before_liss0596, source_path=PARSER
    )


def is_known_parser_root(directory):
    """Validate an exact historical 0591 parser shape for composed readers."""
    directory = Path(directory)
    if not (directory / PARSER).is_file():
        return False
    _parser_bytes_before_liss0596(directory)
    return True


def _parser_bytes_before_liss0596(directory):
    """Undo extraction only; do not undo or invent the serialization repair."""
    directory = Path(directory)
    text = (directory / PARSER).read_bytes().decode("utf-8")
    tree = ast.parse(text)
    cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "Parser")
    methods = [n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "_legacy_parse_operator_expression"]
    aliases = [n for n in cls.body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "_legacy_parse_operator_expression" for t in n.targets)]
    factories = [n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "_operator_parse_error"]
    if installed(text):
        assert not methods and len(aliases) == len(factories) == 1, "duplicate/missing primary wiring"
        assert_successor(directory)
        assert text.count(IMPORT + "\n") == text.count(BLOCK) == 1, "ambiguous primary raw inverse"
        text = text.replace(IMPORT + "\n", "", 1).replace(BLOCK, evidence("original-primary.txt").decode(), 1)
    else:
        assert len(methods) == 1 and not aliases and not factories, "old primary owner missing"
        assert dump(methods[0]) == dump(original_method()), "old primary method changed"
        assert not (directory / CONTEXT).exists(), "mixed primary shapes"
        # Historical0592 make_shape creates parser-only raw roots. It is not
        # an extracted owner; full production/copy checks still require paths.
        if (directory / OPERATORS).exists():
            assert (directory / OPERATORS).read_bytes() == evidence("original-operators.txt"), "old operators changed"
    repair_manifest = json.loads((ROOT / "tests/fixtures/liss_0592/baseline.json").read_bytes())
    assert sha((ROOT / "tests/fixtures/liss_0592/baseline.json").read_bytes()) == baseline()["test_sha256"]["tests/fixtures/liss_0592/baseline.json"]
    allowed = {baseline()["parser_sha256"], repair_manifest["parser_sha256"]}
    assert sha(text.encode()) in allowed, "unapproved parser byte change"
    return text.encode()


def readonly_bytes(directory, path):
    from tests.liss_0596_guard_support import with_predecessor_projection
    return with_predecessor_projection(directory, _readonly_bytes_before_liss0596, path)


def _readonly_bytes_before_liss0596(directory, path):
    path = str(path)
    if path == UNITARITY_FACADE:
        return historical_unitarity_facade_bytes(directory)
    if path in UNITARITY_SUCCESSORS:
        assert unitarity_source_shape(directory) == "post", "successor source missing"
        return (Path(directory) / path).read_bytes()
    if path in ('compiler/staqex/scientific_semantic/legacy.py', 'compiler/staqex/scientific_semantic/fingerprint.py', 'compiler/staqex/scientific_semantic/builder.py'):
        from tests.liss_0593_guard_support import readonly_bytes as semantic_bytes
        return semantic_bytes(directory, path)
    if path == PARSER:
        return parser_bytes(directory)
    if path == OPERATORS:
        assert (Path(directory) / path).is_file(), "requested operators file missing"
        parser_bytes(directory)
        return evidence("original-operators.txt")
    return (Path(directory) / path).read_bytes()


def unitarity_source_shape(directory):
    """Validate the exact original or reviewed split source tree from real files."""
    directory = Path(directory)
    facade = directory / UNITARITY_FACADE
    assert facade.is_file(), "unitarity facade missing"
    source_files = {
        path.relative_to(directory).as_posix()
        for path in (directory / "compiler/staqex").glob("unitarity_*.py")
    }
    original_hash = baseline()["readonly_sha256"][UNITARITY_FACADE]
    facade_hash = sha(facade.read_bytes())
    if source_files == {UNITARITY_FACADE} and facade_hash == original_hash:
        return "pre"

    assert source_files == UNITARITY_SOURCE_PATHS, "unauthorized/mixed unitarity source paths"
    for relative, expected in UNITARITY_SUCCESSORS.items():
        source = directory / relative
        assert source.is_file(), f"unitarity successor missing: {relative}"
        assert sha(source.read_bytes()) == expected, f"unapproved unitarity successor bytes: {relative}"
    assert facade_hash == UNITARITY_FACADE_SHA256, "unapproved unitarity facade bytes"
    return "post"


def unitarity_source_paths(directory):
    """Return only added successor modules; the historical facade stays frozen."""
    if unitarity_source_shape(directory) == "pre":
        return set()
    return set(UNITARITY_SUCCESSORS)


def historical_unitarity_facade_bytes(directory):
    """Project the exact old facade bytes while validating the live source shape."""
    directory = Path(directory)
    shape = unitarity_source_shape(directory)
    current = (directory / UNITARITY_FACADE).read_bytes()
    if shape == "pre":
        return current
    original = subprocess.check_output(
        ["git", "show", f"{baseline()['base']}:{UNITARITY_FACADE}"],
        cwd=SOURCE_EVIDENCE_ROOT,
    )
    assert sha(original) == baseline()["readonly_sha256"][UNITARITY_FACADE], "historical unitarity evidence changed"
    return original


def parser_context_paths(directory):
    directory = Path(directory)
    if (directory / CONTEXT).exists():
        parser_bytes(directory)
        return {CONTEXT}
    return set()


def production_paths(directory, paths):
    paths = set(paths)
    parser_context = parser_context_paths(directory)
    successors = set(UNITARITY_SUCCESSORS) & paths
    if successors:
        assert successors == set(UNITARITY_SUCCESSORS), "missing unitarity successor path"
        assert unitarity_source_shape(directory) == "post"
    prior_residual_successors = {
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
    class_body_successors = set(_residual.baseline()["class_body_paths"]) & paths
    residual_successors = (prior_residual_successors | addon_residual_successors) & paths
    if residual_successors:
        if residual_successors == prior_residual_successors:
            # The earlier 17-path accepted candidate remains a supported
            # historical shape while the eight-owner add-on is in Red.
            pass
        elif residual_successors == prior_residual_successors | addon_residual_successors:
            _residual.assert_successor_inventory(directory)
        else:
            raise AssertionError("missing LISS-0596 successor path")
    if class_body_successors:
        assert class_body_successors == set(_residual.baseline()["class_body_paths"]), (
            "missing LISS-0596 class-body successor path"
        )
        _residual.assert_successor_inventory(directory)
    operator_helpers = _residual.operator_helper_paths(Path(directory))
    if operator_helpers:
        _residual.assert_exact_owner_layout(directory)
    expected = (
        set(baseline()["production_paths"])
        | successors | residual_successors | class_body_successors | operator_helpers
    )
    missing = _residual.history.source_absences(directory)
    assert paths - parser_context == expected - missing, "unexpected production path"
    # Keep the predecessor API's historical inventory as its return value;
    # the successor paths are validated here and exposed separately.
    return set(baseline()["production_paths"])


def copy_parser_dependencies(origin, destination):
    from tests import liss_0596_guard_support as residual
    if Path(origin).resolve() == residual.ROOT.resolve():
        residual.source_shape(origin)
    selected = Path(destination) / PARSER
    selected_data = selected.read_bytes() if selected.exists() else (Path(origin) / PARSER).read_bytes()
    for path in (PARSER, OPERATORS, CONTEXT):
        if path == CONTEXT and not installed(selected_data):
            continue
        source = Path(origin) / path
        target = Path(destination) / path
        if source.is_file() and not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(source.read_bytes())
    destination = Path(destination)
    facade = destination / UNITARITY_FACADE
    source_files = {
        path.relative_to(destination).as_posix()
        for path in (destination / "compiler/staqex").glob("unitarity_*.py")
    }
    successors = set(UNITARITY_SUCCESSORS)
    if not facade.is_file():
        assert not source_files, "orphan unitarity sources without facade"
        return

    facade_sha = sha(facade.read_bytes())
    original_sha = baseline()["readonly_sha256"][UNITARITY_FACADE]
    if facade_sha == original_sha:
        assert source_files == {UNITARITY_FACADE}, "mixed pre-split unitarity source shape"
        return

    assert facade_sha == UNITARITY_FACADE_SHA256, "unapproved unitarity facade bytes"
    assert source_files <= UNITARITY_SOURCE_PATHS, "unauthorized unitarity source path"
    for relative in source_files & successors:
        assert sha((destination / relative).read_bytes()) == UNITARITY_SUCCESSORS[relative], (
            f"unapproved copied unitarity source: {relative}"
        )
    for relative, expected in UNITARITY_SUCCESSORS.items():
        source = SOURCE_EVIDENCE_ROOT / relative
        target = destination / relative
        assert sha(source.read_bytes()) == expected, f"unapproved unitarity source: {relative}"
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(source.read_bytes())
        assert sha(target.read_bytes()) == expected, f"unapproved copied unitarity source: {relative}"
    assert unitarity_source_shape(destination) == "post"


def carrier_after(path):
    """Closed substitutions; originals come only from the repaired Git base."""
    if path == "tests/liss_0590_guard_support.py":
        from tests.liss_0593_guard_support import evidence as semantic_carrier_evidence
        return semantic_carrier_evidence(path)
    if path == "tests/test_liss_0584_repair_boundary_red.py":
        from tests import liss_0596_guard_support as residual
        return residual.evidence(residual.baseline()["carriers"][path])
    text = evidence(baseline()["carriers"][path]).decode()
    if path.endswith("liss_0590_guard_support.py"):
        anchor = "        return original_parser_bytes(directory)\n"
        replacement = anchor + '    if path == "compiler/staqex/parsing/operators.py":\n        from tests.liss_0591_guard_support import readonly_bytes as primary_bytes\n        return primary_bytes(directory, path)\n'
        text = replace_once(text, anchor, replacement)
        text = replace_once(text, "    return destination\n", "    from tests.liss_0591_guard_support import copy_parser_dependencies\n    copy_parser_dependencies(origin, destination)\n    return destination\n")
    elif path.endswith("test_liss_0590_operator_ownership_red.py"):
        text = replace_once(text, "import importlib\n", "import importlib\nfrom tests.liss_0591_guard_support import parser_context_paths, unitarity_source_paths\n")
        text = replace_once(text, "<= {guard.CONTEXT}", "<= {guard.CONTEXT} | parser_context_paths(guard.ROOT) | unitarity_source_paths(guard.ROOT)")
    elif path.endswith("test_liss_0585_tensor_guard_migration_red.py"):
        text = replace_once(text, '\n\n@pytest.fixture(name="guarded")', '\n    from tests.liss_0591_guard_support import copy_parser_dependencies\n    copy_parser_dependencies(origin, destination)\n\n\n@pytest.fixture(name="guarded")')
    elif path.endswith("liss_0592_guard_support.py"):
        text = replace_once(text, '    text = (Path(directory) / PARSER).read_bytes().decode("utf-8")', '    from tests.liss_0591_guard_support import parser_bytes\n    text = parser_bytes(directory).decode("utf-8")')
        text = replace_once(text, '        assert (ROOT / path).read_bytes() == carrier_after(path), path', '        from tests.liss_0591_guard_support import historical_test_bytes\n        assert historical_test_bytes(ROOT, path) == carrier_after(path), path')
    elif path.endswith("test_liss_0592_boundary_red.py"):
        text = replace_once(text, "import subprocess\n", "import subprocess\nfrom tests import liss_0591_guard_support as primary\n")
        text = replace_once(text, "guard.sha((guard.ROOT / path).read_bytes()) == expected, path", "guard.sha(primary.readonly_bytes(guard.ROOT, path)) == expected, path")
        text = replace_once(text, '    assert actual == set(record["production_paths"])', '    assert primary.production_paths(guard.ROOT, actual) == set(record["production_paths"])')
        text = replace_once(text, "    retained = [p for p in paths", "    paths = primary.historical_test_paths(paths)\n    retained = [p for p in paths")
        text = replace_once(text, 'guard.sha((guard.ROOT / path).read_bytes()) for path in retained', 'guard.sha(primary.historical_test_bytes(guard.ROOT, path)) for path in retained')
    else:
        assert path.endswith("test_liss_0592_guard_migration_red.py")
        text = replace_once(text, "    return destination\n", "    from tests.liss_0591_guard_support import copy_parser_dependencies, make_shape\n    copy_parser_dependencies(repair.ROOT, destination)\n    make_shape(destination, False, origin=repair.ROOT)\n    return destination\n")
    result = text.encode()
    if path in {
        "tests/liss_0590_guard_support.py",
        "tests/liss_0592_guard_support.py",
    }:
        from tests.liss_0596_guard_support import successor_support_carrier
        result = successor_support_carrier(path, result)
    return result


def replace_once(text, old, new):
    assert text.count(old) == 1, "carrier anchor changed"
    return text.replace(old, new, 1)


def historical_test_bytes(directory, path):
    data = (Path(directory) / path).read_bytes()
    from tests.liss_0593_guard_support import historical_carrier_bytes
    data = historical_carrier_bytes(directory, path, data, rejection_message='unapproved carrier change')
    if (
        path == "tests/test_liss_0592_boundary_red.py"
        and sha(data) == "9b6eca628ae947dcd3c742f1381440fdeea80b80bdb89337672b94934cb3ddad"
    ):
        return evidence(baseline()["carriers"][path])
    if path in baseline()["carriers"]:
        original = evidence(baseline()["carriers"][path])
        assert data in (original, carrier_after(path)), "unapproved carrier change"
        return original
    return data


def historical_test_paths(paths):
    actual = set(subprocess.check_output(['git', 'ls-files', '--cached', '--others', '--exclude-standard', 'tests'], cwd=ROOT, text=True).splitlines())
    from tests.liss_0593_guard_support import new_test_paths, project_r1_test_paths

    actual = project_r1_test_paths(actual)
    old = set(baseline()["test_paths"])
    assert old <= actual, "original test deleted"
    assert actual - old == NEW_TESTS | NEW_FIXTURES | new_test_paths(), "unexpected/missing new test path"
    return [p for p in paths if p in old]


def assert_carriers(directory=ROOT):
    for path in baseline()["carriers"]:
        assert historical_test_bytes(directory, path) == evidence(
            baseline()["carriers"][path]
        ), path


def make_shape(destination, extracted, origin=ROOT):
    """Write only temporary AST/raw test data; never import it as production."""
    destination = Path(destination).resolve()
    assert destination != ROOT.resolve() and destination.is_relative_to(Path(tempfile.gettempdir()).resolve())
    text = parser_bytes(origin).decode()
    if extracted:
        text = replace_once(text, evidence("original-primary.txt").decode(), BLOCK)
        text = replace_once(text, "class ParseError(Exception):", IMPORT + "\nclass ParseError(Exception):")
    for path, data in {PARSER:text.encode(), OPERATORS:expected_operators() if extracted else evidence("original-operators.txt")}.items():
        target = destination / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    if extracted:
        (destination / CONTEXT).write_bytes(CONTEXT_SOURCE.encode())
    elif (destination / CONTEXT).exists():
        (destination / CONTEXT).unlink()
    assert installed((destination / PARSER).read_bytes()) is extracted
    assert parser_bytes(destination) == parser_bytes(origin)
    return destination
