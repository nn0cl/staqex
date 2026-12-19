"""LISS-0606 C01–C06: keep live behavior separate from historical evidence."""

import ast
from collections import defaultdict
import hashlib
import io
import json
from pathlib import Path
import re
import shutil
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


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def snapshot(destination, sha, *paths):
    data = git("archive", "--format=zip", sha, *paths)
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        archive.extractall(destination)
    return destination


@pytest.fixture(scope="module")
def frozen(tmp_path_factory):
    return snapshot(tmp_path_factory.mktemp("before0606"), support.BASE)


def probe(root, frozen, mode, *args):
    output = subprocess.check_output(
        [sys.executable, "-IB", str(PROBE), str(root), str(frozen), mode, *map(str, args)],
        cwd=root,
    )
    return json.loads(output)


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


def outstanding(rows, root, frozen):
    pending = {}
    for path, kinds in rows["python"].items():
        if kinds - {"literal"}:
            pending[path] = sorted(kinds)
    for path in rows["data"]:
        baseline = frozen / path
        historical = path.startswith("tests/fixtures/liss_") or (
            path.startswith("docs/collaboration/reviews/") and path.endswith(".tsv")
        )
        if historical and baseline.is_file():
            if (root / path).read_bytes() == baseline.read_bytes():
                continue
        pending[path] = ["configuration or unreviewed data"]
    return pending


@pytest.fixture(scope="module")
def inventories(frozen):
    before = git("ls-tree", "-rz", "--name-only", support.BASE)
    after = git("ls-files", "-z", "--cached", "--others", "--exclude-standard")
    return tuple(
        inventory(root, set(data.decode().strip("\0").split("\0")))
        for root, data in ((frozen, before), (ROOT, after))
    )


def test_c01_baseline_classifies_live_and_archived_references(inventories):
    before, after = inventories
    assert "import" in before["python"]["tests/test_liss_0594_unitarity_family_red.py"]
    assert "dynamic" in before["python"]["tests/test_liss_0582_public_import_repair_red.py"]
    assert {"literal", "path", "generated"} <= before["python"]["tests/test_liss_0591_consumers_red.py"]
    assert "tests/fixtures/liss_0591/baseline.json" in before["data"]
    assert "docs/specs/legacy-owner-migration.md" in after["docs"]


# The five readers still verify protected files. This classification does
# not permit removing a file. C06 independently requires their exact bytes.
PATH_READERS = {
    "tests/liss_0590_guard_support.py",
    "tests/liss_0591_guard_support.py",
    "tests/liss_0604_ast_support.py",
    "tests/liss_0604_history.py",
    "tests/test_liss_0583_repair_boundary_migration_red.py",
}
READER_INPUTS = "2620efff66756a5fdaa14533a15783543918dc331bb4d26d6e99b072efaeac2a"
DYNAMIC_INPUTS = "c358ba93014a9725e39ba97581eeffdaf26fc0627297586e5b29309c4debd7dd"
DYNAMIC_TARGETS = "6af6fe109d3928cd0ba6852249cd45038ec893f459617bb8f812b73075714f78"


def digest(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


# Reviewed whole-file identities for R4. Keep the original five-reader
# aggregate independent of the working tree, including the two unchanged readers.
READER_BASE = "5faaec8c52b130a9619ef12736d4cf12027bae82"
REVIEWED_READERS = {
    "tests/test_liss_0583_repair_boundary_migration_red.py":
        "72f585c323f4284ca5b7aeff1573d31707aefc79275e94fc80863c27540e2d82",
    "tests/liss_0604_ast_support.py":
        "f56c67ee15603234c06fdd4448f4b761854eea44bbb16ad66d43620a5ef0a0df",
    "tests/liss_0604_history.py":
        "740bac0b8b20e7a52ecf1b12baf40a4bf8540c4950e34052d19941ea469fa94f",
}


# R5-07: pin the proposed source edits before Green, independently of the
# reader under test. Only the inverse is used for the C01 comparison.
R5_READER = "tests/liss_0604_history.py"
R5_EDITS = (
    (
        b"TESTS = set(TESTS_SHA) | set(CALLER_SHA) | set(RETIREMENT_SHA)\n",
        b'R4_COPY_SHA = {\n'
        b'    "tests/test_liss_0583_repair_boundary_migration_red.py":\n'
        b'        "72f585c323f4284ca5b7aeff1573d31707aefc79275e94fc80863c27540e2d82",\n'
        b'    "tests/test_liss_0585_tensor_guard_migration_red.py":\n'
        b'        "5e9aeedb41e7379252e4eeca9775e0e6f6300d36ace0fdf1f8ff6f6a5e331765",\n'
        b'}\n'
        b"TESTS = set(TESTS_SHA) | set(CALLER_SHA) | set(RETIREMENT_SHA) | set(R4_COPY_SHA)\n",
    ),
    (
        b"    expected = CHANGED_SHA.get(path) or TESTS_SHA.get(path) or RETIREMENT_SHA.get(path)\n",
        b"    expected = (\n"
        b"        CHANGED_SHA.get(path) or TESTS_SHA.get(path)\n"
        b"        or RETIREMENT_SHA.get(path) or R4_COPY_SHA.get(path)\n"
        b"    )\n",
    ),
)


def r4_reader_bytes(data):
    for before, after in R5_EDITS:
        assert data.count(after) == 1, "missing or repeated R5 reader edit"
        data = data.replace(after, before, 1)
    return data


def verify_inputs(root, paths, expected):
    inputs = []
    for path in sorted(paths):
        data = (root / path).read_bytes()
        if expected == READER_INPUTS and path in REVIEWED_READERS:
            if path == R5_READER:
                data = r4_reader_bytes(data)
            assert hashlib.sha256(data).hexdigest() == REVIEWED_READERS[path], path
            data = git("show", f"{READER_BASE}:{path}")
        inputs.append((path, hashlib.sha256(data).hexdigest()))
    assert digest(inputs) == expected, "unreviewed import inputs"


def test_r5_07_reader_rejects_incomplete_or_unrelated_edits(tmp_path):
    for path in PATH_READERS:
        target = tmp_path / path
        target.parent.mkdir(exist_ok=True)
        target.write_bytes((ROOT / path).read_bytes())
    reader = tmp_path / R5_READER
    data = reader.read_bytes()
    # Exercise the proposed shape in an inert copy during both Red and Green.
    if hashlib.sha256(data).hexdigest() == REVIEWED_READERS[R5_READER]:
        for before, after in R5_EDITS:
            assert data.count(before) == 1
            data = data.replace(before, after, 1)
    reader.write_bytes(data)
    verify_inputs(tmp_path, PATH_READERS, READER_INPUTS)
    for before, after in R5_EDITS:
        for replacement in (before, after + after, after + b"# drift\n"):
            reader.write_bytes(data.replace(after, replacement, 1))
            with pytest.raises(AssertionError):
                verify_inputs(tmp_path, PATH_READERS, READER_INPUTS)
    reader.unlink()
    with pytest.raises(FileNotFoundError) as missing:
        verify_inputs(tmp_path, PATH_READERS, READER_INPUTS)
    assert Path(missing.value.filename) == reader


def verify_observations(rows, sites):
    assert {(path, line) for path, line, names in rows if names} == sites, "site coverage"
    for path, line, names in rows:
        assert not support.RETIRED.intersection(names), (path, line, "retired")
    assert digest(rows) == DYNAMIC_TARGETS, "unexpected import resolution"


def test_c01_no_remaining_current_consumers(inventories, frozen, tmp_path):
    _, after = inventories
    references = outstanding(after, ROOT, frozen)
    readers = {p for p, kinds in references.items() if kinds == ["path"]}
    assert readers == PATH_READERS
    verify_inputs(ROOT, readers, READER_INPUTS)
    dynamic = sorted(p for p, kinds in references.items()
                     if "unresolved" in kinds and set(kinds) <= {"literal", "unresolved"})
    verify_inputs(ROOT, dynamic, DYNAMIC_INPUTS)
    output = tmp_path / "imports.json"
    script = """
import json, sys
sys.path.insert(0, sys.argv[1])
from tests.test_liss_0606_legacy_retirement import audit_dynamic
audit_dynamic(json.loads(sys.argv[2]), sys.argv[3])
"""
    subprocess.run([sys.executable, "-IB", "-c", script, str(ROOT), json.dumps(dynamic),
                    str(output)], cwd=ROOT, check=True)
    rows = json.loads(output.read_bytes())
    sites = dynamic_sites(dynamic)
    verify_observations(rows, sites)
    references = {p: kinds for p, kinds in references.items() if p not in readers | set(dynamic)}
    details = []
    for path, kinds in references.items():
        status = "pending dynamic resolution" if kinds == ["unresolved"] else "reference"
        details.append(f"{status}: {path} {kinds}")
    assert not references, "Review outstanding legacy references:\n" + "\n".join(details)


@pytest.mark.parametrize("order", ["forward", "reverse"])
def test_c02_cold_public_contracts(frozen, order):
    assert probe(ROOT, frozen, order) == probe(frozen, frozen, order)


def test_c02_each_denied_name_is_observable(frozen):
    assert probe(ROOT, frozen, "controls")


def test_c03_compile_qasm_seeded_run_and_when_fallback(frozen):
    assert probe(ROOT, frozen, "behavior") == probe(frozen, frozen, "behavior")


def test_c04_live_consumer_order_targets_and_exceptions(frozen):
    assert probe(ROOT, frozen, "events") == probe(frozen, frozen, "events")


def test_c05_current_values_without_legacy(frozen):
    assert probe(ROOT, frozen, "values")


def test_c05_historical_evidence_stays_in_fixed_roots(frozen, tmp_path):
    old = snapshot(tmp_path / "before0604", support.OLD, "compiler")
    assert probe(frozen, frozen, "history", old)


def test_c06_live_successors_match_reviewed_tree(frozen):
    support.check_successors(ROOT, frozen)


@pytest.mark.parametrize("kind", ["missing", "changed", "extra"])
def test_c06_successor_mutations_are_detected(frozen, tmp_path, kind):
    shutil.copytree(frozen / COMPILER, tmp_path / COMPILER)
    target = tmp_path / COMPILER / "runtime/evaluation/when_binding.py"
    support.check_successors(tmp_path, frozen)
    if kind == "missing":
        target.unlink()
    elif kind == "changed":
        target.write_bytes(target.read_bytes() + b"\n# drift\n")
    else:
        target = target.with_name("unexpected_owner.py")
        target.write_bytes(b"")
    with pytest.raises(AssertionError, match=kind) as caught:
        support.check_successors(tmp_path, frozen)
    assert target.name in str(caught.value)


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


def test_r3_exact_test_inventory(monkeypatch):
    from tests import liss_0591_guard_support as guard

    before = set(git("ls-tree", "-r", "--name-only", support.BASE, "tests").decode().splitlines())
    additions = {"tests/liss_0606_retirement_support.py", "tests/test_liss_0606_legacy_retirement.py"}
    previous = "5faaec8c52b130a9619ef12736d4cf12027bae82"
    accepted = set(git("ls-tree", "-r", "--name-only", previous, "tests").decode().splitlines())
    assert len(before) == 754 and len(accepted) == 756
    assert accepted == before | additions
    history = {"tests/liss_0606_history.py", "tests/test_liss_0606_history.py"}
    expected = accepted | history
    actual = set(git("ls-files", "--cached", "--others", "--exclude-standard", "tests").decode().splitlines())
    assert len(expected) == 758
    assert actual == expected
    assert all((ROOT / path).is_file() for path in expected)
    old = set(guard.baseline()["test_paths"])
    assert set(guard.historical_test_paths(sorted(actual))) == old

    extra = {"tests/unexpected_0606.py"}
    cases = [expected | extra, expected - {min(old)}]
    for path in additions | history:
        cases.extend([expected - {path}, (expected - {path}) | extra])
    for listing in cases:
        with monkeypatch.context() as patch:
            patch.setattr(guard.subprocess, "check_output", lambda *a, **kw: "\n".join(sorted(listing)))
            with pytest.raises(AssertionError, match="original test deleted|unexpected/missing new test path"):
                guard.historical_test_paths(sorted(listing))


def test_c06_legacy_presence_and_unrelated_edits(frozen, tmp_path):
    shutil.copytree(frozen / COMPILER, tmp_path / COMPILER)
    unrelated = tmp_path / COMPILER / "lexer.py"
    unrelated.write_bytes(unrelated.read_bytes() + b"\n# unrelated\n")
    support.check_successors(tmp_path, frozen)
    target = tmp_path / min(OLD_PATHS)
    target.write_bytes(b"def restored(): pass\n")
    with pytest.raises(AssertionError, match="changed"):
        support.check_successors(tmp_path, frozen)
    target.unlink()
    with pytest.raises(AssertionError, match="missing"):
        support.check_successors(tmp_path, frozen)


def test_c01_indirect_and_unresolved_controls(tmp_path, frozen):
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
    pending = outstanding(inventory(tmp_path, cases), tmp_path, frozen)
    assert "dynamic" in pending["split.py"]
    assert "generated" in pending["generated.py"]
    assert pending["unknown.py"] == ["unresolved"]
    assert "note.py" not in pending
    assert "settings.toml" in pending
    assert "literal" in python_references("note.py", cases["note.py"])


def test_c06_historical_evidence_cannot_hide_live_use(tmp_path, frozen):
    fixture = "tests/fixtures/liss_0591/baseline.json"
    original = tmp_path / fixture
    original.parent.mkdir(parents=True)
    shutil.copyfile(frozen / fixture, original)
    assert not outstanding(inventory(tmp_path, [fixture]), tmp_path, frozen)
    consumer = "tests/consumer.py"
    (tmp_path / consumer).write_text(f"from compiler.staqex import {support.NAMES[4]}")
    pending = outstanding(inventory(tmp_path, [fixture, consumer]), tmp_path, frozen)
    assert pending == {consumer: ["import"]}
    original.write_bytes(original.read_bytes() + b" ")
    assert fixture in outstanding(inventory(tmp_path, [fixture]), tmp_path, frozen)


def dynamic_sites(paths):
    """Locate every nonliteral import argument, including new calls in known files."""
    sites = set()
    for path in paths:
        tree = ast.parse((ROOT / path).read_bytes(), filename=path)
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call) or not node.args:
                continue
            if ast.unparse(node.func).split(".")[-1] not in ("import_module", "__import__"):
                continue
            if support.static_text(node.args[0]) is None:
                sites.add((path, node.lineno))
    return sites


def audit_dynamic(paths, output):
    """Called only in an isolated interpreter, with the retired modules blocked."""
    import importlib
    import runpy
    from tests import test_liss_0605_responsibilities as snapshot

    sites = dynamic_sites(paths)
    events = defaultdict(set)
    guard = support.DenyOld()
    assert not support.RETIRED.intersection(sys.modules)
    sys.meta_path.insert(0, guard)
    original = importlib.import_module

    def observe(name, package=None):
        caller = sys._getframe(1)
        path = caller.f_code.co_filename.removeprefix(str(ROOT) + "/")
        site = (path, caller.f_lineno)
        if site in sites:
            events[site].add(importlib.util.resolve_name(name, package))
        return original(name, package)

    importlib.import_module = observe
    snapshot.snapshot(list(snapshot.OWNERS))
    capture = runpy.run_path("scripts/capture-refactor-baseline.py")
    result = capture["build_baseline"](ROOT, ROOT / "tests/fixtures/liss_0543/baseline-cases.toml")
    assert result == json.loads((ROOT / "docs/testing/refactor-baseline.json").read_bytes())
    args = []
    for path in paths:
        if not path.startswith("tests/"):
            continue
        if "0593_guard" in path:
            args.append(path + "::test_f09_actual_unmodified_reader_accepts_future_shape")
        elif "0596_residual" in path:
            args.extend(path + "::" + test for test in (
                "test_c10_public_exports_and_private_facade_aliases_are_exact",
                "test_operator_helper_owners_preserve_original_imports",
                "test_six_owner_exports_and_projection",
            ))
        elif "0592_boundary" in path:
            args.append(path + "::test_r04_actual_public_exports_and_class_identity_stay_available")
        elif "0604_legacy_migration" in path:
            args.extend(path + "::" + test for test in (
                "test_m05_binding_identity", "test_ast_identity_and_forward_annotations",
            ))
        else:
            args.append(path)
    from tests.liss_0606_history import CompletedSelection

    selection = CompletedSelection()
    assert pytest.main(["-q", "--tb=line", *args], plugins=[selection]) == 0
    selection.verify()
    assert not guard.attempts and not support.RETIRED.intersection(sys.modules)
    assert set(events) == sites, sites - events.keys()
    Path(output).write_text(json.dumps(
        [[path, line, sorted(names)] for (path, line), names in sorted(events.items())]
    ))


def test_c01_dynamic_resolution_fails_closed(tmp_path):
    path = "unknown.py"
    (tmp_path / path).write_text("import_module(variable)")
    with pytest.raises(AssertionError, match="unreviewed import inputs"):
        verify_inputs(tmp_path, [path], DYNAMIC_INPUTS)
    sites = {(path, 1)}
    with pytest.raises(AssertionError, match="site coverage"):
        verify_observations([], sites)
    with pytest.raises(AssertionError, match="retired"):
        verify_observations([[path, 1, sorted(support.RETIRED)]], sites)
    with pytest.raises(AssertionError, match="unexpected import resolution"):
        verify_observations([[path, 1, ["unreviewed"]]], sites)


def test_c01_exact_test_projections(tmp_path):
    from tests import liss_0604_history as history

    assert len(history.RETIREMENT_SHA) == 6
    for path in history.RETIREMENT_SHA:
        target = tmp_path / path
        target.parent.mkdir(exist_ok=True)
        target.write_bytes((ROOT / path).read_bytes())
        expected = git("show", f"{support.BASE}:{path}")
        assert history.historical_bytes(tmp_path, path) == expected == history.original(path)
        target.write_bytes(target.read_bytes() + b"# drift")
        assert history.historical_bytes(tmp_path, path) != expected


def test_c01_family_projection_uses_the_later_snapshot(tmp_path):
    from tests import liss_0604_history as history

    path = "tests/test_liss_0593_pure_families_red.py"
    target = tmp_path / path
    target.parent.mkdir()
    target.write_bytes((ROOT / path).read_bytes())
    expected = git("show", f"{support.BASE}:{path}")
    assert history.original(path) != expected
    assert history.historical_bytes(tmp_path, path) == expected
    target.write_bytes(target.read_bytes() + b"# drift")
    assert history.historical_bytes(tmp_path, path) == target.read_bytes()
