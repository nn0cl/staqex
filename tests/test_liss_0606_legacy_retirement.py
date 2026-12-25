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
        if declaration_is_fixed(root, path):
            continue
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


# R6-07. Only C01's frozen input digest sees the prior bytes. The dynamic
# observer still runs the live files and checks the original sites and targets.
R6_PARENT = "1ccb75fd049f0e7223349fa3bd2b3876132b1297"
R6_DYNAMIC = {
    "tests/test_liss_0593_guard_composition_red.py":
        "1d9bebe65b2600e840635cb45f4c2c3cc9b358afc21e38bab6144abb37757504",
    "tests/test_liss_0593_pure_families_red.py":
        "5d914e016f321bcfb4bb7412bd3a54aa552f95e3ee6227ba6bac83b8f8bca120",
    "tests/test_liss_0596_residual_body_split_red.py":
        "f3e84ade41f6d86c4f865f69c83e50396cb2c0a3b863f6cd0879b7acc4c74e26",
    "tests/test_liss_0604_legacy_migration.py":
        "2482a86224ab067414027449fcf7b9c89347c55a446ade898dfbd0d2c250068a",
}


# I07: verify the candidate before undoing only the reviewed inventory edits.
INVENTORY_EDITS = {
    "tests/test_liss_0593_guard_composition_red.py": (
        R6_DYNAMIC["tests/test_liss_0593_guard_composition_red.py"],
        "93b1abe2d400608c1d150942c61d47bf0ec336295e22ed64bde36987c583d6ad",
        ((
            b"""    # The accepted Phase 1 carrier correction is a separately reviewed exact
    # shape; it is deliberately not folded into the older generator fixture.
    assert guard.sha(guard.carrier_after(path)) == "dc150dad94dce3e473dc952a3dcb817840449dfef93754bd1a4a4bd416369257"
    actual_0596 = (guard.ROOT / path).read_bytes()
""",
            b"""    assert guard.sha(guard.carrier_after(path)) == "dc150dad94dce3e473dc952a3dcb817840449dfef93754bd1a4a4bd416369257"
    installed = (guard.ROOT / path).read_bytes()
    assert guard.sha(installed) == "d881d729c87e980fe67ee312330604266b64780ddeecdfc5a93dcff141ece6e9"
    actual_0596 = guard.prior_inventory_reader(path, installed)
""",
        ),),
    ),
    "tests/test_liss_0590_operator_ownership_red.py": (
        "d431ff7a1a9a56777a16f227403a79edeb9ca51920275a77af817eb505bd4a56",
        "a3032b987da422886bb36251208189590473eb84e5c617bd78afac7c1440b3f6",
        (
            (b'from tests import liss_0596_guard_support as residual\n\n',
             b'from tests import liss_0596_guard_support as residual\nfrom tests.liss_0606_history import source_absences\n'),
            (b'    assert set(evidence["production_paths"]) <= paths',
             b'    assert set(evidence["production_paths"]) - source_absences(guard.ROOT) <= paths'),
        ),
    ),
    "tests/test_liss_0593_pure_families_red.py": (
        "5d914e016f321bcfb4bb7412bd3a54aa552f95e3ee6227ba6bac83b8f8bca120",
        "4d2dca7741d920e79d70af3890b8575492de0219a9bf0e3816b58275bea757d6",
        (
            (b'    assert (set(guard.baseline()["production_sha256"])\n',
             b'    from tests.liss_0606_history import source_absences\n    assert ((set(guard.baseline()["production_sha256"]) - source_absences(guard.ROOT))\n'),
        ),
    ),
    "tests/test_liss_0596_residual_body_split_red.py": (
        "f3e84ade41f6d86c4f865f69c83e50396cb2c0a3b863f6cd0879b7acc4c74e26",
        "1c130f6db18cd0876b2371d8cac07cafcc9d20414efd98edbc9dea94a1a182ba",
        (
            (b'    paths -= guard.six_owner_paths(guard.ROOT)\n    assert inherited.production_paths(root, paths)',
             b'    paths = historical_operator_paths(root, paths - guard.six_owner_paths(guard.ROOT))\n    assert inherited.production_paths(root, paths)'),
            (b'',
             b'\n\ndef historical_operator_paths(root, live):\n    from tests.liss_0606_history import historical_input, source_absences\n\n    missing = source_absences(guard.ROOT)\n    assert not missing.intersection(live)\n    assert not source_absences(root)\n    for path in missing:\n        target = root / path\n        assert not target.is_symlink()\n        assert target.read_bytes() == historical_input(guard.ROOT, path)\n    return live | missing\n'),
        ),
    ),
}


def inventory_predecessor(path, data):
    if path not in INVENTORY_EDITS:
        return data
    prior, candidate, edits = INVENTORY_EDITS[path]
    assert hashlib.sha256(data).hexdigest() == candidate, path
    for before, after in reversed(edits):
        assert data.count(after) == 1, path
        data = data.replace(after, before)
    assert hashlib.sha256(data).hexdigest() == prior, path
    return data


@pytest.mark.parametrize("path", sorted(INVENTORY_EDITS))
def test_r6_i07_inventory_only_exact_candidate(path):
    data = (ROOT / path).read_bytes()
    prior = inventory_predecessor(path, r1_reader_prior(path, data))
    assert prior != data
    assert inventory_predecessor("other/" + path, data) == data
    for changed in (data[:-1], data + b"# drift", data + data,
                    data.replace(b"\n", b"\r\n"), prior, data[:-1] + b"!"):
        with pytest.raises(AssertionError, match="test_liss_"):
            inventory_predecessor(path, r1_reader_prior(path, changed))


def r6_dynamic_input(path, data):
    data = r1_reader_prior(path, data)
    data = inventory_predecessor(path, data)
    if path in R6_DYNAMIC:
        assert hashlib.sha256(data).hexdigest() == R6_DYNAMIC[path], path
        return git("show", f"{R6_PARENT}:{path}")
    return data


@pytest.mark.parametrize("path", sorted(R6_DYNAMIC))
def test_r6_07_dynamic_projection_requires_exact_path_and_bytes(path):
    data = (ROOT / path).read_bytes()
    assert r6_dynamic_input(path, data) == git("show", f"{R6_PARENT}:{path}")
    assert r6_dynamic_input("other/" + path, data) == data
    for changed in (data[:-1], data + b"# drift", data.replace(b"\n", b"\r\n")):
        with pytest.raises(AssertionError, match="test_liss_"):
            r6_dynamic_input(path, changed)



# J05: reconstruct reviewed edits on pinned published inputs.
R1_READER_EDITS = {
    'tests/liss_0591_guard_support.py': (
        (447, b'',
         b'    from tests.liss_0593_guard_support import new_test_paths, project_r1_test_paths\n\n    actual = project_r1_test_paths(actual)\n'),
        (449, b'    from tests.liss_0593_guard_support import new_test_paths\n',
         b''),
    ),
    'tests/test_liss_0593_guard_composition_red.py': (
        (181, b'',
         b'    from tests import liss_0607_history as iteration\n'),
        (183, b'',
         b'    paths = [path for path in paths if path not in iteration.TEST_ADDED\n             and path not in iteration.ADDED]\n'),
        (187, b'        target.write_bytes(historical_input(guard.ROOT, relative))\n',
         b'        data = historical_input(guard.ROOT, relative)\n        data = iteration.prior_source_bytes(guard.ROOT, relative, data)\n        target.write_bytes(iteration.prior_test_bytes(relative, data))\n'),
        (533, b'',
         b'        from tests import liss_0607_history as iteration\n\n'),
        (541, b'            shutil.copyfile(guard.ROOT / path, target)\n',
         b'            target.write_bytes(iteration.prior_test_bytes(path, (guard.ROOT / path).read_bytes()))\n'),
        (542, b'',
         b'        # J03: the staged helpers load the R1 history layer and its one dependency.\n        for name in ("tests/liss_0607_history.py", "tests/liss_0606_retirement_support.py"):\n            shutil.copyfile(guard.ROOT / name, root / name)\n'),
        (694, b'    installed = (guard.ROOT / path).read_bytes()\n',
         b'    from tests import liss_0607_history as iteration\n\n    current = (guard.ROOT / path).read_bytes()\n    assert guard.sha(current) == "143b08007bf1f87bdcfff75b12b8e76db9ba5d41cd10b5abd636655dbf36df92"\n    assert guard.sha(guard.prior_inventory_reader(path, current)) == guard.LISS_0596_LIVE_CARRIER_SHA256[path]\n    installed = iteration.released_bytes(path)\n'),
        (942, b'    prefix = b"".join(data.splitlines(keepends=True)[:235])\n',
         b'    prefix = b"".join(data.splitlines(keepends=True)[:240])\n'),
        (951, b'        b"    from tests.liss_0606_history import authorized_absences, historical_input\\n\\n"\n        b"    # This complete historical fixture includes compiler and tests only.\\n"\n',
         b'        b"    from tests.liss_0606_history import authorized_absences, historical_input\\n"\n        b"    from tests import liss_0607_history as iteration\\n\\n"\n        b"    # This complete historical fixture includes compiler and tests only.\\n"\n        b"    paths = [path for path in paths if path not in iteration.TEST_ADDED\\n"\n        b"             and path not in iteration.ADDED]\\n"\n'),
        (955, b'    read = b"        target.write_bytes(historical_input(guard.ROOT, relative))\\n"\n',
         b'    read = (\n        b"        data = historical_input(guard.ROOT, relative)\\n"\n        b"        data = iteration.prior_source_bytes(guard.ROOT, relative, data)\\n"\n        b"        target.write_bytes(iteration.prior_test_bytes(relative, data))\\n"\n    )\n'),
    ),
}


def r1_reader_prior(path, data):
    if path not in R1_READER_EDITS:
        return data
    published = git("show", f"f10f9dfd719b39cb3eca34fbb1e4c80f413ff488:{path}")
    expected_sha = {
        "tests/liss_0591_guard_support.py":
            "d881d729c87e980fe67ee312330604266b64780ddeecdfc5a93dcff141ece6e9",
        "tests/test_liss_0593_guard_composition_red.py":
            "93b1abe2d400608c1d150942c61d47bf0ec336295e22ed64bde36987c583d6ad",
    }[path]
    assert hashlib.sha256(published).hexdigest() == expected_sha, path
    lines = published.splitlines(keepends=True)
    for index, before, after in reversed(R1_READER_EDITS[path]):
        count = len(before.splitlines(keepends=True))
        assert b"".join(lines[index:index + count]) == before, path
        lines[index:index + count] = after.splitlines(keepends=True)
    candidate = b"".join(lines)
    if path == "tests/liss_0591_guard_support.py":
        assert hashlib.sha256(candidate).hexdigest() == (
            "143b08007bf1f87bdcfff75b12b8e76db9ba5d41cd10b5abd636655dbf36df92"
        ), path
    return published if data == candidate else data


@pytest.mark.parametrize("path", sorted(R1_READER_EDITS))
def test_j05_r1_reader_requires_complete_exact_input(path):
    candidate = (ROOT / path).read_bytes()
    published = git("show", f"f10f9dfd719b39cb3eca34fbb1e4c80f413ff488:{path}")
    assert r1_reader_prior(path, candidate) == published
    assert r1_reader_prior("other/" + path, candidate) == candidate
    assert r1_reader_prior(path, published) == published
    for changed in (candidate[:-1], candidate + b"# drift\n",
                    candidate.replace(b"\n", b"\r\n"), candidate + candidate):
        assert changed != candidate
        assert r1_reader_prior(path, changed) == changed
        with pytest.raises(AssertionError):
            verify_inputs_for_reader(path, changed)


def verify_inputs_for_reader(path, data):
    projected = r1_reader_prior(path, data)
    assert projected == git("show", f"f10f9dfd719b39cb3eca34fbb1e4c80f413ff488:{path}")


def verify_inputs(root, paths, expected):
    inputs = []
    for path in sorted(paths):
        data = (root / path).read_bytes()
        if expected == DYNAMIC_INPUTS:
            data = r6_dynamic_input(path, data)
        if expected == READER_INPUTS:
            data = r1_reader_prior(path, data)
        if expected == READER_INPUTS and path == INVENTORY_READER:
            data = inventory_reader_input(path, data)
        if expected == READER_INPUTS and path in REVIEWED_READERS:
            if path == R5_READER:
                data = r4_reader_bytes(r6_reader_input(path, data))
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
    check_r5_reader_mutations(tmp_path, data)
    reader.unlink()
    with pytest.raises(FileNotFoundError) as missing:
        verify_inputs(tmp_path, PATH_READERS, READER_INPUTS)
    assert Path(missing.value.filename) == reader


def verify_observations(rows, sites):
    assert {(path, line) for path, line, names in rows if names} == sites, "site coverage"
    for path, line, names in rows:
        assert not support.RETIRED.intersection(names), (path, line, "retired")
    assert digest(rows) == DYNAMIC_TARGETS, "unexpected import resolution"


R1_AUDIT_PATH = "tests/test_liss_0607_history_boundary_red.py"
R1_AUDIT_SHA = "9d7605dc822524f7a32f7135ca1433d39d3999fe3af12a755bf7de1f165fbdbe"
R1_AUDIT_SITE = (R1_AUDIT_PATH, 47)
R1_AUDIT_TARGET = "tests.liss_0607_history"
R1_AUDIT_NODES = {
    *(f"{R1_AUDIT_PATH}::test_historical_test_inventory_uses_exact_paths[{variant}]"
      for variant in ("baseline", "r1", "extra", "missing-original", "missing-r1")),
    f"{R1_AUDIT_PATH}::test_r1_projection_rejects_invalid_copy[restored-{COMPILER}/ast_nodes_legacy.py-retired]",
}


def verify_r1_audit_input(path, data, kinds):
    assert path == R1_AUDIT_PATH, path
    assert hashlib.sha256(data).hexdigest() == R1_AUDIT_SHA, path
    assert kinds == ["path", "unresolved"], (path, kinds)


def verify_r1_audit_observation(rows):
    assert rows == [[*R1_AUDIT_SITE, [R1_AUDIT_TARGET]]], rows


def test_c01_r1_audit_rejects_unreviewed_input_and_observations():
    path = ROOT / R1_AUDIT_PATH
    data = path.read_bytes()
    kinds = sorted(python_references(R1_AUDIT_PATH, data))
    verify_r1_audit_input(R1_AUDIT_PATH, data, kinds)
    for candidate, content, classification in (
        ("other/" + R1_AUDIT_PATH, data, kinds),
        (R1_AUDIT_PATH, data + b"# drift", kinds),
        (R1_AUDIT_PATH, data, kinds + ["dynamic"]),
    ):
        with pytest.raises(AssertionError):
            verify_r1_audit_input(candidate, content, classification)
    for rows in (
        [],
        [[R1_AUDIT_PATH, 46, [R1_AUDIT_TARGET]]],
        [[*R1_AUDIT_SITE, [min(support.RETIRED)]]],
        [[*R1_AUDIT_SITE, [R1_AUDIT_TARGET, "unreviewed"]]],
    ):
        with pytest.raises(AssertionError):
            verify_r1_audit_observation(rows)


def test_c01_no_remaining_current_consumers(inventories, frozen, tmp_path):
    _, after = inventories
    references = outstanding(after, ROOT, frozen)
    readers = {p for p, kinds in references.items() if kinds == ["path"]}
    assert readers == PATH_READERS
    verify_inputs(ROOT, readers, READER_INPUTS)
    dynamic = sorted(p for p, kinds in references.items()
                     if "unresolved" in kinds and set(kinds) <= {"literal", "unresolved"})
    verify_inputs(ROOT, dynamic, DYNAMIC_INPUTS)
    reader = "tests/liss_0591_guard_support.py"
    reader_bytes = (ROOT / reader).read_bytes()
    r1 = r1_reader_prior(reader, reader_bytes) != reader_bytes
    if r1:
        path = ROOT / R1_AUDIT_PATH
        assert path.is_file() and not path.is_symlink(), path
        verify_r1_audit_input(R1_AUDIT_PATH, path.read_bytes(), references.get(R1_AUDIT_PATH))
    audited = [*dynamic, R1_AUDIT_PATH] if r1 else dynamic
    output = tmp_path / "imports.json"
    script = """
import json, sys
sys.path.insert(0, sys.argv[1])
from tests.test_liss_0606_legacy_retirement import audit_dynamic
audit_dynamic(json.loads(sys.argv[2]), sys.argv[3])
"""
    subprocess.run([sys.executable, "-IB", "-c", script, str(ROOT), json.dumps(audited),
                    str(output)], cwd=ROOT, check=True)
    rows = json.loads(output.read_bytes())
    sites = {historical_site(path, line) for path, line in dynamic_sites(dynamic)}
    if r1:
        verify_r1_audit_observation([row for row in rows if row[0] == R1_AUDIT_PATH])
        rows = [row for row in rows if row[0] != R1_AUDIT_PATH]
    verify_observations(rows, sites)
    references = {p: kinds for p, kinds in references.items() if p not in readers | set(audited)}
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


def check_complete_copy(root, frozen):
    """A complete mutation fixture has no authority to omit files."""
    from tests import liss_0606_history as history

    with pytest.MonkeyPatch.context() as local:
        local.delenv(history.REQUEST_ENV, raising=False)
        local.delenv(history.HOST_ENV, raising=False)
        support.check_successors(root, frozen)


@pytest.mark.parametrize("kind", ["missing", "changed", "extra"])
def test_c06_successor_mutations_are_detected(frozen, tmp_path, kind):
    shutil.copytree(frozen / COMPILER, tmp_path / COMPILER)
    target = tmp_path / COMPILER / "runtime/evaluation/when_binding.py"
    check_complete_copy(tmp_path, frozen)
    if kind == "missing":
        target.unlink()
    elif kind == "changed":
        target.write_bytes(target.read_bytes() + b"\n# drift\n")
    else:
        target = target.with_name("unexpected_owner.py")
        target.write_bytes(b"")
    with pytest.raises(AssertionError, match=kind) as caught:
        check_complete_copy(tmp_path, frozen)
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
    from tests import liss_0607_history as iteration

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
    additions_r1 = set(iteration.TEST_ADDED)
    assert len(additions_r1) == 3
    assert iteration.owner_paths(ROOT) == iteration.ADDED.keys()
    assert actual == expected | additions_r1
    assert all((ROOT / path).is_file() and not (ROOT / path).is_symlink() for path in actual)
    old = set(guard.baseline()["test_paths"])
    assert set(guard.historical_test_paths(sorted(actual))) == old
    with monkeypatch.context() as patch:
        patch.setattr(guard.subprocess, "check_output", lambda *a, **kw: "\n".join(sorted(expected)))
        assert set(guard.historical_test_paths(sorted(expected))) == old

    extra = {"tests/unexpected_0606.py"}
    current = expected | additions_r1
    cases = [current | extra, current - {min(old)}]
    for path in additions | history:
        cases.extend([current - {path}, (current - {path}) | extra])
    for path in additions_r1:
        cases.extend([current - {path}, (current - {path}) | extra])
    for listing in cases:
        with monkeypatch.context() as patch:
            patch.setattr(guard.subprocess, "check_output", lambda *a, **kw: "\n".join(sorted(listing)))
            with pytest.raises(AssertionError, match="original test deleted|unexpected/missing new test path"):
                guard.historical_test_paths(sorted(listing))


def test_c06_legacy_presence_and_unrelated_edits(frozen, tmp_path):
    shutil.copytree(frozen / COMPILER, tmp_path / COMPILER)
    unrelated = tmp_path / COMPILER / "lexer.py"
    unrelated.write_bytes(unrelated.read_bytes() + b"\n# unrelated\n")
    check_complete_copy(tmp_path, frozen)
    target = tmp_path / min(OLD_PATHS)
    target.write_bytes(b"def restored(): pass\n")
    with pytest.raises(AssertionError, match="changed") as changed:
        check_complete_copy(tmp_path, frozen)
    assert min(OLD_PATHS) in str(changed.value)
    target.unlink()
    with pytest.raises(AssertionError, match="missing") as missing:
        check_complete_copy(tmp_path, frozen)
    assert min(OLD_PATHS) in str(missing.value)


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


def historical_site(path, line):
    """Translate only unchanged lines of the independently reconstructed reader."""
    if path not in R1_READER_EDITS:
        return path, line
    data = (ROOT / path).read_bytes()
    published = r1_reader_prior(path, data)
    if published == data:
        return path, line
    offset = 0
    for index, before, after in R1_READER_EDITS[path]:
        old_count = len(before.splitlines(keepends=True))
        new_count = len(after.splitlines(keepends=True))
        start = index + offset
        assert not start < line <= start + new_count, (path, line, "edited site")
        if line <= start:
            break
        offset += new_count - old_count
    old_line = line - offset
    assert data.splitlines()[line - 1] == published.splitlines()[old_line - 1], (path, line)
    return path, old_line


def audit_dynamic(paths, output):
    """Called only in an isolated interpreter, with the retired modules blocked."""
    import importlib
    import runpy
    from tests import test_liss_0605_responsibilities as snapshot

    sites = dynamic_sites(paths)
    r1 = R1_AUDIT_PATH in paths
    if r1:
        assert {site for site in sites if site[0] == R1_AUDIT_PATH} == {R1_AUDIT_SITE}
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
        if path == R1_AUDIT_PATH:
            args.extend(sorted(R1_AUDIT_NODES))
        elif "0593_guard" in path:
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
    if r1:
        assert not selection.excluded, selection.excluded
        for ids in (selection.selected, *selection.passed.values()):
            observed = [node for node in ids if node.startswith(R1_AUDIT_PATH + "::")]
            assert sorted(observed) == sorted(R1_AUDIT_NODES), observed
            ids[:] = [node for node in ids if node not in R1_AUDIT_NODES]
    selection.verify()
    assert not guard.attempts and not support.RETIRED.intersection(sys.modules)
    assert set(events) == sites, sites - events.keys()
    historical = {historical_site(path, line): names for (path, line), names in events.items()}
    assert len(historical) == len(events)
    Path(output).write_text(json.dumps(
        [[path, line, sorted(names)] for (path, line), names in sorted(historical.items())]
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


# A07: an inert candidate for the reviewed 0604 reader. Never install or
# import this text. Verify against the independent R5 Git blob, then run
# the existing R5, R4 and aggregate checks on the original input.
R6_READER_EDITS = (
    (
        b"TESTS = set(TESTS_SHA) | set(CALLER_SHA) | set(RETIREMENT_SHA) | set(R4_COPY_SHA)\n",
        b'R6_COPY = "tests/test_liss_0592_guard_migration_red.py"\n'
        b'TESTS = set(TESTS_SHA) | set(CALLER_SHA) | set(RETIREMENT_SHA) | set(R4_COPY_SHA) | {R6_COPY}\n',
    ),
    (
        b'    if path == "tests/test_liss_0593_pure_families_red.py":\n',
        b'    if path == R6_COPY and sha256(data).hexdigest() == (\n'
        b'        "fc7805027e4d226a12f89c07f1d7c25e164ca2152c096a789d88e72b2cbe94b0"\n'
        b'    ):\n'
        b'        return original(path)\n'
        b'    if path == "tests/test_liss_0593_pure_families_red.py":\n'
        b'        if sha256(data).hexdigest() == (\n'
        b'            "5d914e016f321bcfb4bb7412bd3a54aa552f95e3ee6227ba6bac83b8f8bca120"\n'
        b'        ):\n'
        b'            data = subprocess.check_output(\n'
        b'                ["git", "show", f"1ccb75fd049f0e7223349fa3bd2b3876132b1297:{path}"], cwd=ROOT\n'
        b'            )\n',
    ),
)


def r6_reader_pair():
    prior = git("show", f"{R6_PARENT}:{R5_READER}")
    assert hashlib.sha256(prior).hexdigest() == "70b1d431cb8585953784b2527c16cdda6241cbc52a9807a96fdbf08d785ba9f3"
    candidate = prior
    for before, after in R6_READER_EDITS:
        assert candidate.count(before) == 1
        candidate = candidate.replace(before, after, 1)
    return prior, candidate


# I07. Build the proposed inputs from pinned predecessors, never from live files.
INVENTORY_READER = "tests/liss_0591_guard_support.py"
READER_CHANGES = {
    INVENTORY_READER: (
        "9137f807c6148153cdfdae7988fbadcb323c0c59f98fd4f716741b105acd96f1",
        "d881d729c87e980fe67ee312330604266b64780ddeecdfc5a93dcff141ece6e9",
        b'    assert paths - parser_context == expected, "unexpected production path"\n',
        b'    missing = _residual.history.source_absences(directory)\n'
        b'    assert paths - parser_context == expected - missing, "unexpected production path"\n',
    ),
    R5_READER: (
        "2793dd8a8103fe2357e9b1d60272328e1c173c40c931a588a68fd8f88bbc808e",
        "e3e08da4b00d77226c59886875e1c1a0ffe74fc2927058e5f78f6552d05131a4",
        b'    if path == "tests/test_liss_0593_pure_families_red.py":\n',
        b'    if path == "tests/test_liss_0593_pure_families_red.py":\n'
        b'        if sha256(data).hexdigest() == (\n'
        b'            "4d2dca7741d920e79d70af3890b8575492de0219a9bf0e3816b58275bea757d6"\n'
        b'        ):\n'
        b'            updated = (\n'
        b'                b"    from tests.liss_0606_history import source_absences\\n"\n'
        b"""                b'    assert ((set(guard.baseline()["production_sha256"]) - source_absences(guard.ROOT))\\n'\n"""
        b'            )\n'
        b'            assert data.count(updated) == 1, path\n'
        b"""            data = data.replace(updated, b'    assert (set(guard.baseline()["production_sha256"])\\n', 1)\n"""
        b'            assert sha256(data).hexdigest() == "5d914e016f321bcfb4bb7412bd3a54aa552f95e3ee6227ba6bac83b8f8bca120"\n',
    ),
}


def inventory_reader_pair(path):
    old_sha, new_sha, before, after = READER_CHANGES[path]
    prior = r6_reader_pair()[1] if path == R5_READER else git("show", f"{R6_PARENT}:{path}")
    assert hashlib.sha256(prior).hexdigest() == old_sha, path
    assert prior.count(before) == 1, path
    candidate = prior.replace(before, after, 1)
    assert hashlib.sha256(candidate).hexdigest() == new_sha, path
    return prior, candidate


def inventory_reader_input(path, data):
    if path not in READER_CHANGES:
        return data
    prior, candidate = inventory_reader_pair(path)
    if data != candidate:
        # Other generations and mutations still face the original checks.
        return data
    _, _, before, after = READER_CHANGES[path]
    assert data.count(after) == 1, path
    restored = data.replace(after, before, 1)
    assert restored == prior, path
    return restored


@pytest.mark.parametrize("path", [INVENTORY_READER, R5_READER])
def test_r6_i07_live_inventory_reader(path):
    target = ROOT / path
    assert not target.is_symlink()
    assert r1_reader_prior(path, target.read_bytes()) == inventory_reader_pair(path)[1], path


@pytest.mark.parametrize("path", [INVENTORY_READER, R5_READER])
def test_r6_i07_inventory_reader_controls(tmp_path, path):
    for name in PATH_READERS:
        target = tmp_path / name
        target.parent.mkdir(exist_ok=True)
        data = inventory_reader_pair(name)[1] if name in READER_CHANGES else (ROOT / name).read_bytes()
        target.write_bytes(data)
    verify_inputs(tmp_path, PATH_READERS, READER_INPUTS)
    prior, candidate = inventory_reader_pair(path)
    assert inventory_reader_input(path, candidate) == prior
    assert inventory_reader_input("other/" + path, candidate) == candidate
    assert inventory_reader_input(path, prior) == prior
    other, = set(READER_CHANGES) - {path}
    after = READER_CHANGES[path][3]
    variants = (
        candidate[:-1], candidate + b"# drift", candidate.replace(b"\n", b"\r\n"),
        candidate.replace(after, after + after, 1),
        candidate.replace(after, after[:-2] + b"!\n", 1),
        candidate.replace(after, after[:-2], 1),
        inventory_reader_pair(other)[1],
    )
    reader = tmp_path / path
    rejection = "liss_0604_history" if path == R5_READER else "unreviewed import inputs"
    for changed in variants:
        assert changed not in (prior, candidate)
        assert inventory_reader_input(path, changed) == changed
        reader.write_bytes(changed)
        with pytest.raises(AssertionError, match=rejection):
            verify_inputs(tmp_path, PATH_READERS, READER_INPUTS)
    reader.unlink()
    with pytest.raises(FileNotFoundError) as missing:
        verify_inputs(tmp_path, PATH_READERS, READER_INPUTS)
    assert Path(missing.value.filename) == reader


def r6_reader_input(path, data):
    if path != R5_READER:
        return data
    data = inventory_reader_input(path, data)
    prior, candidate = r6_reader_pair()
    assert data in (prior, candidate), path
    return prior


def test_r6_a07_live_reader_matches_complete_candidate():
    data = (ROOT / R5_READER).read_bytes()
    assert inventory_reader_input(R5_READER, data) == r6_reader_pair()[1]


def test_r6_a07_only_complete_reader_reaches_r5_comparison(tmp_path):
    prior, candidate = r6_reader_pair()
    assert r6_reader_input("other/" + R5_READER, candidate) == candidate
    assert r6_reader_input(R5_READER, candidate) == prior
    for path in PATH_READERS:
        target = tmp_path / path
        target.parent.mkdir(exist_ok=True)
        target.write_bytes(candidate if path == R5_READER else (ROOT / path).read_bytes())
    verify_inputs(tmp_path, PATH_READERS, READER_INPUTS)
    reader = tmp_path / R5_READER
    variants = [candidate[:-1], candidate + b"# drift", candidate.replace(b"\n", b"\r\n")]
    for before, after in R6_READER_EDITS:
        assert candidate.count(after) == 1
        for replacement in (before, after + after, after.replace(b"R6_COPY", b"R6_EDIT")):
            changed = candidate.replace(after, replacement, 1)
            assert changed not in (prior, candidate)
            variants.append(changed)
    for data in variants:
        reader.write_bytes(data)
        with pytest.raises(AssertionError, match="liss_0604_history"):
            verify_inputs(tmp_path, PATH_READERS, READER_INPUTS)
    reader.unlink()
    with pytest.raises(FileNotFoundError) as missing:
        verify_inputs(tmp_path, PATH_READERS, READER_INPUTS)
    assert Path(missing.value.filename) == reader


def check_r5_reader_mutations(root, data):
    reader = root / R5_READER
    reader.write_bytes(data)
    verify_inputs(root, PATH_READERS, READER_INPUTS)
    # The first R5 anchor no longer exists verbatim in the R6 reader.
    prior = r6_reader_input(R5_READER, data)
    assert prior == git("show", f"{R6_PARENT}:{R5_READER}")
    variants = set()
    for before, after in R5_EDITS:
        assert prior.count(after) == 1
        for replacement in (before, after + after, after + b"# drift\n"):
            changed = prior.replace(after, replacement, 1)
            assert changed != prior and changed != data
            variants.add(changed)
            reader.write_bytes(changed)
            with pytest.raises(AssertionError, match="liss_0604_history"):
                verify_inputs(root, PATH_READERS, READER_INPUTS)
    assert len(variants) == 6


@pytest.mark.parametrize("generation", ["R5", "R6"])
def test_r6_a07_r5_mutations_from_both_generations(tmp_path, generation):
    for path in PATH_READERS - {R5_READER}:
        target = tmp_path / path
        target.parent.mkdir(exist_ok=True)
        target.write_bytes((ROOT / path).read_bytes())
    prior, candidate = r6_reader_pair()
    check_r5_reader_mutations(tmp_path, prior if generation == "R5" else candidate)


# R8: this fixture is independent of the implementation's list and parser.
R8_BASE = "72475fac3b5f8eba0d693e97213717cab942995a"
R8_FILE = "docs/testing/legacy-retirement.toml"
R8_BYTES = b'''version = 1
issue = "LISS-0606"
baseline = "72475fac3b5f8eba0d693e97213717cab942995a"
paths = [
    "compiler/staqex/ast_nodes_legacy.py",
    "compiler/staqex/backend/qasm/lowering/legacy.py",
    "compiler/staqex/finite_binder_legacy.py",
    "compiler/staqex/hir_legacy.py",
    "compiler/staqex/pipeline_legacy.py",
    "compiler/staqex/quantum_semantic_ir_legacy.py",
    "compiler/staqex/runtime/evaluation/legacy_control_binding.py",
    "compiler/staqex/scientific_semantic/legacy.py",
]
'''
R8_SHA = "67433ace95ab09116c2954aaf1e658c8a85fe7d79d1d18e318001b6de7c8c411"


def r8_paths():
    import tomllib

    assert hashlib.sha256(R8_BYTES).hexdigest() == R8_SHA
    paths = tomllib.loads(R8_BYTES.decode())["paths"]
    assert len(paths) == 8 and paths == sorted(OLD_PATHS)
    return paths


def declaration_is_fixed(root, path):
    if path != R8_FILE:
        return False
    target = root / path
    if target.is_symlink() or not target.is_file() or target.read_bytes() != R8_BYTES:
        return False
    for revision in ("HEAD:", ":"):
        result = subprocess.run(["git", "show", revision + path], cwd=root, capture_output=True)
        if result.returncode or result.stdout != R8_BYTES:
            return False
    return True


def r8_command(root, *args):
    return subprocess.check_output(["git", *args], cwd=root)


def r8_commit(root, parent):
    tree = r8_command(root, "write-tree").decode().strip()
    head = r8_command(root, "-c", "user.name=Test fixture", "-c", "user.email=test@example.invalid",
                      "commit-tree", tree, "-p", parent, "-m", "R8 isolated fixture").decode().strip()
    r8_command(root, "update-ref", "--no-deref", "HEAD", head)
    assert not r8_command(root, "status", "--porcelain")
    return head


def r8_checkout(directory, absent, declaration=None):
    """Build a private, complete parent, then change only the specified paths."""
    root = directory / "repo"
    paths = set(r8_paths())
    assert set(absent) <= paths
    r8_command(directory, "clone", "--shared", "--no-checkout", "-q", str(ROOT), str(root))
    assert root.resolve().parent == directory.resolve() and not root.is_symlink()
    r8_command(root, "read-tree", R8_BASE)
    r8_command(root, "checkout-index", "-a")
    candidates = (
        "tests/test_liss_0606_history.py", "tests/test_liss_0606_legacy_retirement.py",
        "tests/liss_0606_history.py", "tests/liss_0606_retirement_support.py",
    )
    for path in candidates:
        shutil.copyfile(ROOT / path, root / path)
    r8_command(root, "add", "--", *candidates)
    parent = r8_commit(root, R8_BASE)
    for path in candidates:
        assert r8_command(root, "show", f"{parent}:{path}") == (ROOT / path).read_bytes()
    expected = {"D\t" + path for path in absent}
    if absent:
        r8_command(root, "rm", "-q", "--", *absent)
    if declaration is not None:
        (root / R8_FILE).write_bytes(declaration)
        r8_command(root, "add", "--", R8_FILE)
        expected.add("A\t" + R8_FILE)
    head = r8_commit(root, parent)
    actual = r8_command(root, "diff", "--no-renames", "--name-status", parent, head)
    assert set(actual.decode().splitlines()) == expected
    return root


def r8_environment():
    import os
    from tests import liss_0606_history as history

    env = os.environ.copy()
    for key in (history.REQUEST_ENV, history.HOST_ENV, "PYTHONPATH"):
        env.pop(key, None)
    return env


def test_r8_c01_only_exact_tracked_declaration(tmp_path, frozen):
    root = r8_checkout(tmp_path, r8_paths(), R8_BYTES)
    other = "docs/testing/other.toml"
    (root / other).write_bytes(R8_BYTES)
    assert set(outstanding(inventory(root, [R8_FILE, other]), root, frozen)) == {other}
    target = root / R8_FILE
    target.write_bytes(R8_BYTES + b"# drift\n")
    assert R8_FILE in outstanding(inventory(root, [R8_FILE]), root, frozen)
    r8_command(root, "add", "--", R8_FILE)
    target.write_bytes(R8_BYTES)
    assert R8_FILE in outstanding(inventory(root, [R8_FILE]), root, frozen)


def test_r8_ordinary_c06_rejects_unannounced_removal(tmp_path, frozen):
    root = r8_checkout(tmp_path, r8_paths())
    with pytest.raises(AssertionError) as rejected:
        check_complete_copy(root, frozen)
    assert rejected.value.args == (("missing", min(OLD_PATHS)),)


def test_r8_retired_source_and_distribution(tmp_path, frozen):
    root = r8_checkout(tmp_path, r8_paths(), R8_BYTES)
    sample = "examples/basics/B01_never_leave_the_state/never_leave_the_state.sqx"
    archive = tmp_path / "archive"
    data = r8_command(root, "archive", "--format=zip", "HEAD", "compiler", sample)
    with zipfile.ZipFile(io.BytesIO(data)) as package:
        assert not OLD_PATHS.intersection(package.namelist())
        package.extractall(archive)
    script = """
import importlib.util, json, sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
for name in json.loads(sys.argv[1]):
    assert name not in sys.modules
    assert importlib.util.find_spec(name) is None, name
import compiler.staqex
assert Path(compiler.staqex.__file__).resolve().is_relative_to(Path.cwd())
"""
    modes = ("forward", "reverse", "behavior", "events", "values", "controls")
    expected = {mode: probe(frozen, frozen, mode) for mode in modes}
    for tree in (root, archive):
        subprocess.run([sys.executable, "-IB", "-c", script, json.dumps(sorted(support.RETIRED))],
                       cwd=tree, env=r8_environment(), check=True)
        for mode in modes:
            assert probe(tree, frozen, mode) == expected[mode], mode
        for command, args in (("check", []), ("run", ["--seed", "0"])):
            result = subprocess.check_output(
                [sys.executable, "-B", "-m", "compiler.staqex", command, str(tree / sample), *args],
                cwd=tree, env=r8_environment(),
            )
            if command == "run":
                assert result.strip() == b"42"
            else:
                assert result.startswith(b"ok")
