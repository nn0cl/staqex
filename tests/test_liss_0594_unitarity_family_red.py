"""Phase 1 Red contracts for splitting the static Unitarity pass.

Behavior checks characterize the currently accepted pass through its actual
public and pipeline consumers. The structural check deliberately fails until
the private implementation helpers have a single owner outside the public
compatibility module. No production module layout is prescribed.
"""

from __future__ import annotations

import ast
import hashlib
import importlib
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

from compiler.staqex import pipeline_legacy
from compiler.staqex.ast_nodes import CompilationUnit, Span
from compiler.staqex.pipeline import compile_source
from compiler.staqex.unitarity_check import check_unitarity


_REPO = Path(__file__).resolve().parents[1]
_SOURCE_MODULE = _REPO / "compiler/staqex/unitarity_check.py"
_IMPLEMENTATION_HELPERS = {
    "_check_measure_target",
    "_expr_is_classical_scalar",
    "_check_expr_unitarity",
    "_expr_is_transparent",
    "_fn_body_is_transparent",
    "_check_apply_unitary",
    "_check_hamiltonian_hermitian",
    "_is_unitary",
    "_is_hermitian",
    "_expr_is_quantum",
    "_lambda_is_constant",
    "_lambda_collapses_bits",
    "_eval_lambda_bit",
    "_eval_closed_arith",
    "_mentions_name",
    "_is_closed_value",
    "_when_collapses",
    "_is_numeric_lit",
    "_lit_value",
    "_op_name",
    "_children",
}

_UNITARITY_PATHS = {
    "compiler/staqex/unitarity_check.py": "aa81cb2059c4637cda4b4b586bcbb27deb85a8608b8b35a0ae8413d3fcf48102",
    "compiler/staqex/unitarity_ast.py": "21c64e253974e7a6654b340fa47eb7d1b0505ba9388796f5874311d2c2a88476",
    "compiler/staqex/unitarity_closed.py": "35c760036dd633887404b57fc3a363bfb211a93c3c263f58dc2f1625b760e927",
    "compiler/staqex/unitarity_expression.py": "9da5269596155f334cefd4641d491eebbebe43cd681c2bda9cd9173c89c998d6",
    "compiler/staqex/unitarity_lineage.py": "07007ed7709482254859067826d07fb6ddb6a6e9875d4b02245535a03273b9df",
    "compiler/staqex/unitarity_operators.py": "06d86fee8520d344636db717cae9fcde20cef79ed1ef6b51f5230e5cd5ce600a",
    "compiler/staqex/unitarity_transparency.py": "88856953ceb5013244fe8ab1ba9e2ae79034ac1ca64ad652fc967503150c6359",
}
_PRE_SPLIT_SHA = "5b143ef91ee4513ed9514f915935f6f72b823bff04d28253cb7e7160d335c3ea"
_PRE_SPLIT_COMMIT = "3a2b0bf71528108085ebdce8ce053d647fd5a330"


def _source_shape(root: Path, shape: str) -> Path:
    """Build distinct, real source roots without rewriting frozen fixtures."""
    from tests.liss_0604_history import historical_bytes
    from tests.liss_0605_history import owner_paths

    successors = owner_paths(_REPO)
    source = _REPO / "compiler/staqex"
    destination = root / "compiler/staqex"
    destination.mkdir(parents=True)
    for path in source.glob("*.py"):
        if not path.name.startswith("unitarity_") and path.name != "unitarity_check.py":
            # This flat historical root has no LISS-0604 owner packages.
            relative = path.relative_to(_REPO).as_posix()
            if relative not in successors:
                (destination / path.name).write_bytes(historical_bytes(_REPO, relative))
    if shape == "pre":
        raw = subprocess.check_output(
            ["git", "show", f"{_PRE_SPLIT_COMMIT}:compiler/staqex/unitarity_check.py"],
            cwd=_REPO,
        )
        assert hashlib.sha256(raw).hexdigest() == _PRE_SPLIT_SHA
        (destination / "unitarity_check.py").write_bytes(raw)
    else:
        for relative in _UNITARITY_PATHS:
            target = root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(_REPO / relative, target)
        for relative, expected in _UNITARITY_PATHS.items():
            assert hashlib.sha256((root / relative).read_bytes()).hexdigest() == expected
    assert (destination / "unitarity_check.py").is_file()
    if shape == "pre":
        assert {path.name for path in destination.glob("unitarity_*.py")} == {"unitarity_check.py"}
    else:
        assert {path.relative_to(root).as_posix() for path in destination.glob("unitarity_*.py")} == set(_UNITARITY_PATHS)
    return root


def _unitarity_source_paths(root: Path) -> set[str]:
    return {path.relative_to(root).as_posix() for path in (root / "compiler/staqex").glob("unitarity_*.py")}


def _unitarity_diagnostics(source: str) -> list[dict[str, object]]:
    compiled = compile_source(source)
    assert compiled.unit is not None, compiled.diagnostics
    return check_unitarity(compiled.unit)


def _codes(diagnostics: list[dict[str, object]]) -> list[str]:
    return [str(diagnostic["code"]) for diagnostic in diagnostics]


def test_pipeline_keeps_the_public_unitarity_entrypoint() -> None:
    """The production pipeline and public facade retain the same callable."""
    assert pipeline_legacy.check_unitarity is check_unitarity
    compiled = compile_source(
        """
        package t
        pub fn main() -> Unit {
            Operator Bad = 2.0 * X
            State psi = |0>
            State bad = apply(Bad, psi)
            Measure bad
        }
        """
    )
    assert compiled.unit is not None, compiled.diagnostics
    assert "NON_UNITARY_TRANSFORM_ERROR" in _codes(compiled.diagnostics)


def test_unitarity_pass_is_empty_when_the_unit_has_no_main() -> None:
    unit = CompilationUnit(
        package=None,
        imports=[],
        decls=[],
        main=None,
        span=Span(line=1, col=1),
    )
    assert check_unitarity(unit) == []


def test_nested_diagnostics_keep_depth_first_emission_order_and_spans() -> None:
    diagnostics = _unitarity_diagnostics(
        """
        package t
        pub fn main() -> Unit {
            Operator Bad = 2.0 * X
            State psi = |+>
            State out = apply(Bad, project(psi, x -> x == 0))
            Measure out
        }
        """
    )
    assert diagnostics == [
        {
            "code": "NON_UNITARY_TRANSFORM_ERROR",
            "line": 6,
            "col": 31,
            "message": "`apply`/`capply` matrix for `Bad` is not unitary "
            "(U†U ≉ I). Use a unitary Operator or gate (Hadamard, Pauli, S, T).",
        },
        {
            "code": "PREDICATE_PROJECTOR_ERROR",
            "line": 6,
            "col": 44,
            "message": "`project` is the Hilbert projector |k⟩⟨k|, not a "
            "classical predicate filter. Write project(psi, 0) or "
            "project(psi, |0>).",
        },
    ]


def test_quantum_map_rejects_bit_collapse_but_accepts_bit_flip() -> None:
    bad = _unitarity_diagnostics(
        """
        package t
        pub fn main() -> Unit {
            State psi = |+>
            State bad = map(psi, x -> 0)
            Measure bad
        }
        """
    )
    good = _unitarity_diagnostics(
        """
        package t
        pub fn main() -> Unit {
            State psi = |+>
            State ok = map(psi, x -> 1 - x)
            Measure ok
        }
        """
    )
    assert _codes(bad) == ["NON_UNITARY_TRANSFORM_ERROR"]
    assert good == []


def test_project_keeps_predicate_rejection_and_hilbert_projection_acceptance() -> None:
    rejected = _unitarity_diagnostics(
        """
        package t
        pub fn main() -> Unit {
            State psi = |+>
            State bad = project(psi, x -> x == 0)
            Measure bad
        }
        """
    )
    accepted = _unitarity_diagnostics(
        """
        package t
        pub fn main() -> Unit {
            State psi = |0>
            State projected = project(psi, |0>)
            Measure projected
        }
        """
    )
    assert _codes(rejected) == ["PREDICATE_PROJECTOR_ERROR"]
    assert accepted == []


def test_classical_scalar_measurement_remains_rejected() -> None:
    diagnostics = _unitarity_diagnostics(
        """
        package t
        pub fn main() -> Unit {
            Float observed = 1.0
            Measure observed
        }
        """
    )
    assert _codes(diagnostics) == ["CANNOT_MEASURE_CLASSICAL_VALUE_ERROR"]
    assert diagnostics[0]["line"] == 5
    assert diagnostics[0]["col"] == 21


def test_known_unitary_operator_is_not_rejected() -> None:
    diagnostics = _unitarity_diagnostics(
        """
        package t
        pub fn main() -> Unit {
            Operator Had = 0.7071067811865476 * (X + Z)
            State psi = |0>
            State result = apply(Had, psi)
            Measure result
        }
        """
    )
    assert diagnostics == []


def test_phase1_structure_moves_recursive_walker_out_of_public_module() -> None:
    """A thin public owner must not retain helper implementation bodies.

    Destination filenames are intentionally unrestricted: this contract is
    about unique ownership and a readable compatibility module, not a guessed
    module layout.
    """
    tree = ast.parse(_SOURCE_MODULE.read_text(encoding="utf-8"))
    all_function_definitions = [
        node
        for node in ast.walk(tree)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    ]
    retained_helpers = sorted(
        {node.name for node in all_function_definitions} & _IMPLEMENTATION_HELPERS
    )
    assert retained_helpers == [], (
        "private Unitarity implementation bodies still live in the public "
        f"facade: {retained_helpers}"
    )

    # `_op_name` also exists in the unrelated physical-axiom family. Treat
    # that known owner separately while leaving destination filenames open.
    unrelated_owners = {
        "_op_name": {Path("compiler/staqex/physical_axioms.py")},
    }
    package_sources = sorted((_REPO / "compiler/staqex").rglob("*.py"))
    definitions: dict[str, list[tuple[Path, bool]]] = {
        name: [] for name in _IMPLEMENTATION_HELPERS
    }
    for source_path in package_sources:
        source_tree = ast.parse(source_path.read_text(encoding="utf-8"))
        for node in ast.walk(source_tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if node.name in definitions:
                    is_top_level = node in source_tree.body
                    definitions[node.name].append((source_path, is_top_level))

    invalid_owners = {}
    for name, owners in definitions.items():
        unrelated = unrelated_owners.get(name, set())
        target_owners = [
            (path, is_top_level)
            for path, is_top_level in owners
            if path.relative_to(_REPO) not in unrelated
        ]
        unrelated_matches = [
            (path.relative_to(_REPO), is_top_level)
            for path, is_top_level in owners
            if path.relative_to(_REPO) in unrelated
        ]
        actual_unrelated = {path for path, _ in unrelated_matches}
        if (
            len(target_owners) != 1
            or not target_owners[0][1]
            or actual_unrelated != unrelated
            or len(unrelated_matches) != len(unrelated)
            or not all(is_top_level for _, is_top_level in unrelated_matches)
        ):
            invalid_owners[name] = [
                f"{path.relative_to(_REPO).as_posix()}"
                f" ({'module' if is_top_level else 'nested'})"
                for path, is_top_level in owners
            ]
    assert invalid_owners == {}, (
        "each private implementation helper must have exactly one "
        f"module-level owner: {invalid_owners}"
    )


FOLLOW_ON_TEST_PATH = "tests/test_liss_0594_unitarity_family_red.py"


def _liss0596_follow_on_paths() -> set[str]:
    from tests.liss_0596_guard_support import NEW_TESTS, NEW_FIXTURES
    return NEW_TESTS | NEW_FIXTURES


def test_guard_compatibility_declares_one_exact_follow_on_path() -> None:
    """The 0594 test is downstream inventory, not part of 0593 semantics."""
    guard = importlib.import_module("tests.liss_0593_guard_support")
    assert guard.FOLLOW_ON_TESTS == {FOLLOW_ON_TEST_PATH}
    assert FOLLOW_ON_TEST_PATH not in guard.NEW_TESTS
    assert guard.new_test_paths() == (
        guard.NEW_TESTS | guard.NEW_FIXTURES | {FOLLOW_ON_TEST_PATH} | _liss0596_follow_on_paths()
    )


def test_historical_reader_accepts_follow_on_without_expanding_old_cohort() -> None:
    primary = importlib.import_module("tests.liss_0591_guard_support")
    actual = primary.subprocess.check_output(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "tests"],
        cwd=primary.ROOT,
        text=True,
    ).splitlines()
    assert set(primary.historical_test_paths(actual)) == set(
        primary.baseline()["test_paths"]
    )


@pytest.mark.parametrize("mode", ["unlisted", "artifact-missing"])
def test_follow_on_inventory_has_positive_and_missing_artifact_controls(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, mode: str
) -> None:
    composition = importlib.import_module(
        "tests.test_liss_0593_guard_composition_red"
    )
    helper, primary = composition.g_stage(tmp_path / "stage", monkeypatch)
    path = composition.FOLLOW_ON_TEST_PATH
    assert (helper.ROOT / path).is_file()
    assert path in helper.new_test_paths()

    _, actual = composition.g_follow_on_listing(primary, monkeypatch)
    if mode == "unlisted":
        actual.remove(path)
    else:
        (helper.ROOT / path).unlink()
    monkeypatch.setattr(
        primary.subprocess,
        "check_output",
        lambda *args, **kwargs: "\n".join(sorted(actual)) + "\n",
    )
    with pytest.raises(AssertionError):
        primary.historical_test_paths(sorted(actual))


@pytest.mark.parametrize(
    "first", ["liss_0591_guard_support", "liss_0593_guard_support"]
)
def test_follow_on_stays_outside_the_26_path_semantic_cohort(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, first: str
) -> None:
    composition = importlib.import_module(
        "tests.test_liss_0593_guard_composition_red"
    )
    helper, primary = composition.g_stage(tmp_path / "stage", monkeypatch)
    tests, fixtures = composition.g_original_additions()
    assert primary.NEW_TESTS == tests | helper.NEW_TESTS
    assert primary.NEW_FIXTURES == fixtures | helper.NEW_FIXTURES
    assert len(primary.NEW_TESTS | primary.NEW_FIXTURES) == 26
    assert helper.NEW_TESTS == composition.SEMANTIC_TESTS
    assert helper.NEW_FIXTURES == composition.SEMANTIC_FIXTURES
    assert helper.FOLLOW_ON_TESTS == {composition.FOLLOW_ON_TEST_PATH}
    assert composition.FOLLOW_ON_TEST_PATH not in (
        helper.NEW_TESTS | helper.NEW_FIXTURES
    )
    assert helper.new_test_paths() == (
        helper.NEW_TESTS
        | helper.NEW_FIXTURES
        | {composition.FOLLOW_ON_TEST_PATH}
        | _liss0596_follow_on_paths()
    )
    helper.assert_inverse_closure(helper.ROOT)
    command = [
        sys.executable,
        "-c",
        "import sys,tests,importlib; tests.__path__=["
        + repr(str(helper.ROOT / "tests"))
        + "]; importlib.import_module('tests."
        + first
        + "'); p=importlib.import_module('tests.liss_0591_guard_support'); "
        "s=importlib.import_module('tests.liss_0593_guard_support'); "
        "assert s.NEW_TESTS <= p.NEW_TESTS and s.NEW_FIXTURES <= p.NEW_FIXTURES",
    ]
    result = composition.subprocess.run(
        command, cwd=composition.guard.ROOT, capture_output=True, text=True
    )
    assert result.returncode == 0, result.stderr


def test_guard_compatibility_rejects_a_missing_follow_on_artifact(
    tmp_path: Path, monkeypatch
) -> None:
    guard = importlib.import_module("tests.liss_0593_guard_support")
    monkeypatch.setattr(guard, "ROOT", tmp_path)
    expected_paths = guard.NEW_TESTS | guard.NEW_FIXTURES | guard.FOLLOW_ON_TESTS | _liss0596_follow_on_paths()
    for relative in expected_paths - {FOLLOW_ON_TEST_PATH}:
        target = tmp_path / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(b"fixture")

    with pytest.raises(AssertionError, match="artifact missing"):
        guard.new_test_paths()


@pytest.mark.parametrize("shape", ["pre", "post"], ids=["pre-split", "post-split"])
def test_s01_s03_real_source_roots_preserve_distinct_historical_and_successor_shapes(
    tmp_path: Path, shape: str
) -> None:
    root = _source_shape(tmp_path / shape, shape)
    source_paths = _unitarity_source_paths(root)
    if shape == "pre":
        assert source_paths == {"compiler/staqex/unitarity_check.py"}
        assert hashlib.sha256((root / "compiler/staqex/unitarity_check.py").read_bytes()).hexdigest() == _PRE_SPLIT_SHA
    else:
        assert source_paths == set(_UNITARITY_PATHS)


def test_s04_historical_readonly_consumer_keeps_the_original_facade_bytes(
    tmp_path: Path,
) -> None:
    """The old source path remains historical evidence after the split."""
    from tests import liss_0591_guard_support as primary

    pre = _source_shape(tmp_path / "pre", "pre")
    post = _source_shape(tmp_path / "post", "post")
    expected = (pre / "compiler/staqex/unitarity_check.py").read_bytes()
    assert primary.readonly_bytes(pre, "compiler/staqex/unitarity_check.py") == expected
    assert primary.readonly_bytes(post, "compiler/staqex/unitarity_check.py") == expected


def test_s05_production_inventory_accepts_only_the_exact_successor_modules(
    tmp_path: Path,
) -> None:
    from tests import liss_0591_guard_support as primary

    root = _source_shape(tmp_path / "post", "post")
    historical = set(primary.baseline()["production_paths"])
    successors = set(_UNITARITY_PATHS) - {"compiler/staqex/unitarity_check.py"}
    candidate = historical | successors
    assert primary.production_paths(root, candidate) == historical
    assert primary.unitarity_source_paths(root) == successors


def test_s06_private_helper_edges_and_public_consumers_are_inventoried() -> None:
    """Static imports expose the exact internal helpers; external callers stay public."""
    expected_internal = {
        "unitarity_check.py": {
            "unitarity_closed": {"_is_numeric_lit", "_lit_value"},
            "unitarity_expression": {"_check_expr_unitarity"},
            "unitarity_lineage": {
                "_check_measure_target", "_expr_is_classical_scalar", "_expr_is_quantum"
            },
        },
        "unitarity_expression.py": {
            "unitarity_ast": {"_children", "_op_name"},
            "unitarity_closed": {
                "_lambda_collapses_bits", "_lambda_is_constant", "_when_collapses"
            },
            "unitarity_lineage": {"_expr_is_quantum"},
            "unitarity_operators": {
                "_check_apply_unitary", "_check_hamiltonian_hermitian"
            },
            "unitarity_transparency": {"_expr_is_transparent"},
        },
        "unitarity_closed.py": {"unitarity_ast": {"_children"}},
        "unitarity_lineage.py": {"unitarity_ast": {"_op_name"}},
        "unitarity_transparency.py": {
            "unitarity_ast": {"_op_name"},
            "unitarity_lineage": {"_QUANTUM_OPS"},
        },
        "unitarity_ast.py": {},
        "unitarity_operators.py": {},
    }
    actual_internal: dict[str, dict[str, set[str]]] = {}
    for source in sorted((_REPO / "compiler/staqex").glob("unitarity_*.py")):
        tree = ast.parse(source.read_text(encoding="utf-8"))
        edges: dict[str, set[str]] = {}
        for node in tree.body:
            if isinstance(node, ast.ImportFrom) and node.level == 1 and node.module:
                if node.module.startswith("unitarity_"):
                    edges[node.module] = {alias.name for alias in node.names}
        actual_internal[source.name] = edges
    assert actual_internal == expected_internal

    external_facade_imports: set[tuple[str, str]] = set()
    for source in sorted((_REPO / "compiler").rglob("*.py")) + sorted((_REPO / "tests").rglob("*.py")):
        tree = ast.parse(source.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module in {
                "compiler.staqex.unitarity_check", "staqex.unitarity_check"
            }:
                external_facade_imports.update((node.module, alias.name) for alias in node.names)
    assert external_facade_imports == {
        ("compiler.staqex.unitarity_check", "check_unitarity")
    }


@pytest.mark.parametrize("relative", sorted(_UNITARITY_PATHS))
@pytest.mark.parametrize("mutation", ["missing", "changed"])
def test_s08_successor_reader_rejects_missing_or_mutated_source(
    tmp_path: Path, relative: str, mutation: str
) -> None:
    from tests import liss_0591_guard_support as primary

    root = _source_shape(tmp_path / "post", "post")
    path = root / relative
    expected = (_REPO / relative).read_bytes()
    if mutation == "missing":
        path.unlink()
        with pytest.raises((AssertionError, FileNotFoundError)):
            primary.readonly_bytes(root, relative)
    else:
        path.write_bytes(expected + b"\n# unauthorized source mutation\n")
        with pytest.raises(AssertionError):
            primary.readonly_bytes(root, relative)


def test_s08_successor_inventory_rejects_an_unexpected_module(tmp_path: Path) -> None:
    from tests import liss_0591_guard_support as primary

    root = _source_shape(tmp_path / "post", "post")
    extra = "compiler/staqex/unitarity_unreviewed.py"
    target = root / extra
    target.write_text("# unexpected source\n", encoding="utf-8")
    candidate = set(primary.baseline()["production_paths"]) | (set(_UNITARITY_PATHS) - {"compiler/staqex/unitarity_check.py"}) | {extra}
    with pytest.raises(AssertionError):
        primary.production_paths(root, candidate)
