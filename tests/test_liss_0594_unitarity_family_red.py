"""Phase 1 Red contracts for splitting the static Unitarity pass.

Behavior checks characterize the currently accepted pass through its actual
public and pipeline consumers. The structural check deliberately fails until
the private implementation helpers have a single owner outside the public
compatibility module. No production module layout is prescribed.
"""

from __future__ import annotations

import ast
from pathlib import Path


from compiler.staqex import pipeline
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


def _unitarity_diagnostics(source: str) -> list[dict[str, object]]:
    compiled = compile_source(source)
    assert compiled.unit is not None, compiled.diagnostics
    return check_unitarity(compiled.unit)


def _codes(diagnostics: list[dict[str, object]]) -> list[str]:
    return [str(diagnostic["code"]) for diagnostic in diagnostics]


def test_pipeline_keeps_the_public_unitarity_entrypoint() -> None:
    """The production pipeline and public facade retain the same callable."""
    assert pipeline.check_unitarity is check_unitarity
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
