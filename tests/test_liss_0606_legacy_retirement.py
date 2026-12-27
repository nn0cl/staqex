"""LISS-0606 C01–C06: the retired modules stay absent and unused."""

import ast
from collections import defaultdict
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import zipfile

import pytest

from tests import liss_0606_retirement_support as support


ROOT = Path(__file__).resolve().parents[1]
PROBE = Path(support.__file__)
COMPILER = Path("compiler/staqex")
OLD_PATHS = {name.replace(".", "/") + ".py" for name in support.RETIRED}
SPELLINGS = {
    word
    for name in support.NAMES
    for word in (name, name.replace(".", "/"), name.split(".")[-1])
    if word != "legacy"
}
REFERENCE = re.compile(
    r"(?<!\w)(?:" + "|".join(map(re.escape, sorted(SPELLINGS)))
    + r"|(?:scientific_semantic|lowering)\s+import\s+legacy)(?!\w)"
)


def python_references(path, source):
    package = ".".join(Path(path).parts[:-1])
    kinds = set()
    tree = ast.parse(source, filename=path)
    checked = set()
    if path == PROBE.relative_to(ROOT).as_posix():
        declaration, = [
            stmt for stmt in tree.body if isinstance(stmt, ast.Assign)
            and isinstance(stmt.targets[0], ast.Name) and stmt.targets[0].id == "NAMES"
        ]
        assert ast.literal_eval(declaration.value) == support.NAMES
        tree.body.remove(declaration)
        checked = support.checked_probe_calls(tree)
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            if support.imported_names(node, package) & support.RETIRED:
                kinds.add("import")
        value = support.static_text(node)
        if value and REFERENCE.search(value):
            if support.generated_reference(value, package, REFERENCE):
                kinds.add("generated")
            elif value.endswith(".py") or value.startswith(support.PREFIX):
                kinds.add("path")
            else:
                kinds.add("literal")
        if isinstance(node, ast.Call) and node.args and node not in checked:
            call = ast.unparse(node.func).split(".")[-1]
            if call not in ("import_module", "__import__", "load", "patch", "setattr"):
                continue
            first = support.static_text(node.args[0])
            if first is not None and REFERENCE.search(first):
                kinds.add("mock" if call in ("patch", "setattr") else "dynamic")
            elif first is None and call in ("import_module", "__import__"):
                kinds.add("unresolved")
    return kinds

def inventory(root, paths):
    rows = defaultdict(dict)
    for path in sorted(paths):
        source = (root / path).read_bytes().decode(errors="replace")
        if path.endswith(".py"):
            kinds = python_references(path, source)
            if kinds:
                rows["python"][path] = kinds
        elif REFERENCE.search(source):
            category = "docs" if path.endswith((".md", ".rst")) else "data"
            rows[category][path] = True
    return rows


# Reviewed by path (ADR 0230): these may name a retired module or compute an
# import target. A later edit inside one of them is left to code review.
PATH_MENTIONS = frozenset()
COMPUTED_IMPORTS = frozenset({
    "scripts/capture-refactor-baseline.py",
    "tests/test_liss_0545_evaluator_domain_families_red.py",
    "tests/test_liss_0546_typechecker_families_red.py",
    "tests/test_liss_0547_parser_families_red.py",
    "tests/test_liss_0560_evaluator_orchestration_red.py",
    "tests/test_liss_0561_evaluator_observation_dynamic_red.py",
    "tests/test_liss_0562_evaluator_evolution_operator_red.py",
    "tests/test_liss_0566_evaluator_stateful_successor_red.py",
    "tests/test_liss_0566_unit_b_red.py",
    "tests/test_liss_0566_unit_c_red.py",
    "tests/test_liss_0566_unit_d_red.py",
    "tests/test_liss_0567_classical_frame_red.py",
    "tests/test_liss_0568_value_continuous_red.py",
    "tests/test_liss_0569_classical_value_red.py",
    "tests/test_liss_0577_classical_calls_red.py",
    "tests/test_liss_0580_legacy_when_binding_red.py",
    "tests/test_liss_0581_evaluator_coordinate_liveness_red.py",
    "tests/test_liss_0582_public_import_repair_red.py",
    "tests/test_liss_0582_runtime_plan_eligibility_red.py",
    "tests/test_liss_0583_static_foreach_behavior_red.py",
    "tests/test_liss_0583_static_foreach_successor_red.py",
    "tests/test_liss_0585_tensor_ownership_red.py",
    "tests/test_liss_0590_operator_ownership_red.py",
    "tests/test_liss_0591_consumers_red.py",
    "tests/test_liss_0592_boundary_red.py",
    "tests/test_liss_0593_pure_families_red.py",
    "tests/test_liss_0596_residual_body_split_red.py",
    "tests/test_liss_0604_legacy_migration.py",
    "tests/test_liss_0605_responsibilities.py",
    "tests/test_simulator_resource_execution_wiring_red.py",
})
# Data that records the retirement itself.
RECORD_PREFIXES = ("tests/fixtures/liss_", "docs/collaboration/reviews/")
RECORD_FILES = frozenset({"docs/testing/legacy-retirement.toml"})


def outstanding(rows):
    pending = {}
    for path, kinds in rows["python"].items():
        allowed = {"literal"}
        if path in PATH_MENTIONS:
            allowed.add("path")
        if path in COMPUTED_IMPORTS:
            allowed.add("unresolved")
        if kinds - allowed:
            pending[path] = sorted(kinds)
    for path in rows["data"]:
        if path not in RECORD_FILES and not path.startswith(RECORD_PREFIXES):
            pending[path] = ["configuration or unreviewed data"]
    return pending


def repository_files():
    output = subprocess.check_output(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=ROOT
    )
    return {path for path in output.decode().split("\0") if path and (ROOT / path).is_file()}


def probe(root, mode):
    output = subprocess.check_output(
        [sys.executable, "-IB", str(PROBE), str(root), mode], cwd=root
    )
    return json.loads(output)


def test_c01_no_remaining_current_consumers():
    references = outstanding(inventory(ROOT, repository_files()))
    details = [f"{path} {kinds}" for path, kinds in sorted(references.items())]
    assert not references, "Review outstanding legacy references:\n" + "\n".join(details)


@pytest.mark.parametrize("order", ["forward", "reverse"])
def test_c02_cold_public_contracts(order):
    result = probe(ROOT, order)
    assert set(result) == set(support.PUBLIC)
    assert result == probe(ROOT, "forward")


def test_c02_each_denied_name_is_observable():
    assert probe(ROOT, "controls")


def test_c03_compile_qasm_seeded_run_and_when_fallback():
    assert probe(ROOT, "behavior")


def test_c04_live_consumer_order_targets_and_exceptions():
    assert probe(ROOT, "events")


def test_c05_current_values_without_legacy():
    assert probe(ROOT, "values")


@pytest.mark.parametrize("name", sorted(support.RETIRED))
def test_c06_reintroduced_consumer_in_copy(tmp_path, name):
    path = "consumer.py"
    target = tmp_path / path
    target.write_text("def open_module():\n    pass\n")
    assert not inventory(tmp_path, [path])["python"]
    target.write_text(f"def open_module():\n    import {name}\n")
    assert "import" in inventory(tmp_path, [path])["python"][path]


@pytest.mark.parametrize("template,kind", [
    ("importlib.import_module({name!r})", "dynamic"),
    ("patch({name!r} + '.Parser')", "mock"),
    ("program = 'from ' + {name!r} + ' import Parser'", "generated"),
])
def test_c06_indirect_consumers_in_copy(tmp_path, template, kind):
    path = "consumer.py"
    target = tmp_path / path
    target.write_text(template.format(name=support.PREFIX + support.NAMES[4]))
    assert kind in inventory(tmp_path, [path])["python"][path]


def test_c06_legacy_presence_and_unrelated_edits(tmp_path):
    subprocess.run(["git", "clone", "--shared", "-q", str(ROOT), str(tmp_path / "copy")], check=True)
    root = tmp_path / "copy"
    unrelated = root / COMPILER / "lexer.py"
    unrelated.write_bytes(unrelated.read_bytes() + b"\n# unrelated\n")
    support.check_retired_names(root)
    target = root / min(OLD_PATHS)
    target.write_bytes(b"def restored(): pass\n")
    with pytest.raises(AssertionError, match="restored") as restored:
        support.check_retired_names(root)
    assert min(OLD_PATHS) in str(restored.value)


def test_c01_indirect_and_unresolved_controls(tmp_path):
    old = support.NAMES[4]
    cases = {
        "split.py": f'importlib.import_module("compiler.staqex." + "{old[:5]}" + "{old[5:]}")',
        "generated.py": f'program = "from compiler.staqex.{support.NAMES[5].split(".")[0]} import legacy"',
        "unknown.py": "importlib.import_module(runtime_name)",
        "note.py": f"note = {old!r}",
        "settings.toml": f'module = "{support.PREFIX}{old}"',
    }
    for name, source in cases.items():
        (tmp_path / name).write_text(source)
    pending = outstanding(inventory(tmp_path, cases))
    assert "dynamic" in pending["split.py"]
    assert "generated" in pending["generated.py"]
    assert pending["unknown.py"] == ["unresolved"]
    assert "note.py" not in pending
    assert "settings.toml" in pending
    assert "literal" in python_references("note.py", cases["note.py"])


def test_c06_historical_evidence_cannot_hide_live_use(tmp_path):
    fixture = "tests/fixtures/liss_0591/baseline.json"
    consumer = "tests/consumer.py"
    (tmp_path / fixture).parent.mkdir(parents=True)
    (tmp_path / fixture).write_text(f'{{"module": "{support.PREFIX}{support.NAMES[4]}"}}')
    assert not outstanding(inventory(tmp_path, [fixture]))
    (tmp_path / consumer).write_text(f"from compiler.staqex import {support.NAMES[4]}")
    pending = outstanding(inventory(tmp_path, [fixture, consumer]))
    assert pending == {consumer: ["import"]}


def test_c01_dynamic_resolution_fails_closed(tmp_path):
    path = "unknown.py"
    (tmp_path / path).write_text("import_module(variable)")
    assert outstanding(inventory(tmp_path, [path])) == {path: ["unresolved"]}


def test_r8_retired_source_and_distribution(tmp_path):
    support.check_retired_names(ROOT)
    sample = "examples/basics/B01_never_leave_the_state/never_leave_the_state.sqx"
    archive = tmp_path / "archive"
    data = subprocess.check_output(
        ["git", "archive", "--format=zip", "HEAD", "compiler", sample], cwd=ROOT
    )
    with zipfile.ZipFile(io.BytesIO(data)) as package:
        assert not OLD_PATHS.intersection(package.namelist())
        package.extractall(archive)
    assert probe(archive, "controls")
    for command, args in (("check", []), ("run", ["--seed", "0"])):
        result = subprocess.check_output(
            [sys.executable, "-B", "-m", "compiler.staqex", command, str(archive / sample), *args],
            cwd=archive,
        )
        if command == "run":
            assert result.strip() == b"42"
        else:
            assert result.startswith(b"ok")
