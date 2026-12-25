"""H01–H12. Exercise actual history readers without removing checkout files."""

import ast
import hashlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile

import pytest

from tests import liss_0604_ast_support as model
from tests import liss_0604_history as owners
from tests import liss_0606_history as history
from tests import liss_0606_retirement_support as support
from tests import test_liss_0606_legacy_retirement as retirement

BASE = "5faaec8c52b130a9619ef12736d4cf12027bae82"
ROOT = Path(__file__).resolve().parents[1]
OLD = tuple(sorted(retirement.OLD_PATHS))
GROUPS = [(path,) for path in OLD] + [OLD]
SAMPLE = "examples/basics/B01_never_leave_the_state/never_leave_the_state.sqx"


def git(root, *args):
    return subprocess.check_output(["git", *args], cwd=root)


def fixture_root(parent, absent, extra=()):
    """Create a real, independent checkout. The parent is never modified."""
    root = parent / "repo"
    git(parent, "clone", "--shared", "--no-checkout", "-q", str(ROOT), str(root))
    git(root, "read-tree", BASE)
    git(root, "update-index", "--force-remove", "--", *absent, *extra)
    tree = git(root, "write-tree").decode().strip()
    head = git(root, "-c", "user.name=History fixture", "-c", "user.email=test@example.invalid",
               "commit-tree", tree, "-p", BASE, "-m", "Isolated rehearsal").decode().strip()
    git(root, "update-ref", "--no-deref", "HEAD", head)
    git(root, "checkout-index", "-a")
    assert not git(root, "status", "--porcelain")
    assert set(git(root, "diff", "--name-only", BASE, head).decode().splitlines()) == set(absent + extra)
    return root, {"parent": BASE, "head": head, "root": str(root.resolve()), "paths": list(absent)}


@pytest.fixture(scope="module")
def fixed(tmp_path_factory):
    root = tmp_path_factory.mktemp("baseline")
    assert len(OLD) == 8
    assert set(OLD) == (owners.CHANGED.intersection(OLD) | {model.LEGACY})
    return retirement.snapshot(root, BASE, "compiler", SAMPLE)


@pytest.fixture(scope="module", params=GROUPS, ids=[Path(p).stem + str(i) for i, p in enumerate(OLD)] + ["all"])
def rehearsal(request, tmp_path_factory):
    return fixture_root(tmp_path_factory.mktemp("history"), request.param)


def declare(monkeypatch, tmp_path, record):
    receipt = tmp_path / "request.json"
    receipt.write_text(json.dumps(record))
    monkeypatch.setenv(history.REQUEST_ENV, str(receipt))


def test_h01_h02_h09_only_explicit_rehearsals_allow_absence(rehearsal, fixed, tmp_path, monkeypatch):
    root, record = rehearsal
    monkeypatch.delenv(history.REQUEST_ENV, raising=False)
    with pytest.raises(AssertionError, match="missing"):
        support.check_successors(root, fixed)
    declare(monkeypatch, tmp_path, record)
    support.check_successors(root, fixed)
    assert all(not (root / path).exists() for path in record["paths"])


@pytest.mark.parametrize("fault", ["parent", "head", "root", "paths", "empty", "duplicate",
                                   "other-file", "other-diff", "pair", "restore", "link", "drift",
                                   "valid-parent", "valid-head", "untracked"])
def test_h02_invalid_request_is_not_a_waiver(tmp_path, monkeypatch, fixed, fault):
    paths = OLD[:2] if fault == "pair" else OLD[:1]
    extra = (SAMPLE,) if fault == "other-diff" else ()
    root, record = fixture_root(tmp_path, paths, extra)
    target = paths[0]
    if fault.startswith("valid-"):
        field = fault.removeprefix("valid-")
        record[field] = git(root, "rev-parse", BASE + "^").decode().strip()
        fault = field
    elif fault in {"parent", "head"}:
        record[fault] = "0" * 40
    elif fault == "root":
        record["root"] = str(ROOT)
    elif fault == "paths":
        record["paths"] = list(OLD[1:2])
    elif fault == "empty":
        record["paths"] = []
    elif fault == "duplicate":
        record["paths"] *= 2
    elif fault == "other-file":
        record["paths"] = [SAMPLE]
    elif fault == "restore":
        shutil.copyfile(fixed / OLD[0], root / OLD[0])
    elif fault == "link":
        (root / OLD[0]).symlink_to(fixed / OLD[0])
    elif fault == "drift":
        target = OLD[1]
        (root / target).write_bytes(b"# drift")
    elif fault == "untracked":
        target = "compiler/staqex/replacement.py"
        shutil.copyfile(fixed / OLD[0], root / target)
    declare(monkeypatch, tmp_path, record)
    if fault in {"parent", "head", "root"}:
        target = record[fault]
    elif fault in {"paths", "empty", "duplicate", "other-file", "pair"}:
        target = record["paths"]
    elif fault == "other-diff":
        target = SAMPLE
    history.require_invalid(root, fixed, fault, target)


@pytest.mark.parametrize("fault", ["missing", "changed", "same-bytes-link"])
def test_h01_ordinary_root_still_protects_retained_paths(fixed, tmp_path, monkeypatch, fault):
    monkeypatch.delenv(history.REQUEST_ENV, raising=False)
    shutil.copytree(fixed / retirement.COMPILER, tmp_path / retirement.COMPILER)
    support.check_successors(tmp_path, fixed)
    target = tmp_path / OLD[0]
    target.unlink()
    if fault == "changed":
        target.write_bytes(b"# drift")
    elif fault == "same-bytes-link":
        target.symlink_to(fixed / OLD[0])
    with pytest.raises(AssertionError) as caught:
        support.check_successors(tmp_path, fixed)
    assert str((fault, OLD[0])) in str(caught.value).splitlines()[0]


def test_h03_unavailable_parent_is_rejected_as_invalid_history(tmp_path, monkeypatch, fixed):
    root, record = fixture_root(tmp_path, OLD[:1])
    isolated = tmp_path / "shallow"
    git(tmp_path, "clone", "-q", "--depth=1", root.as_uri(), str(isolated))
    assert git(isolated, "rev-parse", "HEAD").decode().strip() == record["head"]
    assert git(isolated, "rev-parse", "--is-shallow-repository").strip() == b"true"
    lookup = subprocess.run(["git", "cat-file", "-e", BASE], cwd=isolated)
    assert lookup.returncode != 0, "negative control must have no parent object"
    declare(monkeypatch, tmp_path, dict(record, root=str(isolated.resolve())))
    history.require_invalid(isolated, fixed, "missing-parent", BASE)
    git(isolated, "fetch", "-q", "--unshallow", "origin")
    git(isolated, "cat-file", "-e", BASE)
    support.check_successors(isolated, fixed)


def test_h02_request_is_local_and_revalidated(tmp_path, monkeypatch, fixed):
    root, record = fixture_root(tmp_path, OLD[:1])
    declare(monkeypatch, tmp_path, record)
    support.check_successors(root, fixed)
    for other in (tmp_path / "other", root / "child"):
        git(tmp_path, "clone", "--shared", "-q", str(root), str(other))
        history.require_invalid(other, fixed, "root", record["root"])
    (root / "child").rename(tmp_path / "detached")
    (root / OLD[1]).write_bytes(b"# drift")
    history.require_invalid(root, fixed, "drift", OLD[1])


def copy_pipeline(entry, root, destination, patch):
    from tests import test_liss_0583_repair_boundary_migration_red as migration
    from tests import test_liss_0585_tensor_guard_migration_red as tensor

    if entry == "0585":
        tensor.copy_guarded_dependencies(root, destination)
    else:
        assert entry == "0583"
        patch.setattr(migration, "ROOT", root)
        migration.guarded_tree.__wrapped__(destination, patch)


def expected_copy_paths(entry):
    # B's frozen F05 manifest plus the separately reviewed successor lists.
    manifest = git(ROOT, "show", f"{BASE}:tests/fixtures/liss_0584/repair-boundary.json")
    paths = set(json.loads(manifest)["readonly_sha256"])
    evaluation = "compiler/staqex/runtime/evaluation/"
    paths.update(evaluation + name for name in (
        "host_coefficients.py", "partial_calls.py", "closed_expressions.py", "classical_scalars.py",
    ))
    if entry == "0585":
        paths.update({
            evaluation + "tensor_binding.py", "compiler/staqex/parser.py",
            "compiler/staqex/parsing/operators.py", "compiler/staqex/parsing/operator_context.py",
        })
    return paths


def check_copy_paths(directory, expected):
    actual = {p.relative_to(directory).as_posix() for p in directory.rglob("*")
              if p.is_file() or p.is_symlink()}
    assert actual == expected, {"extra": sorted(actual - expected), "missing": sorted(expected - actual)}
    for name in sorted(expected):
        target = directory / name
        assert not target.is_symlink() and target.read_bytes() == git(ROOT, "show", f"{BASE}:{name}"), name


def watch_blob_requests(patch, path, failure=None):
    original = subprocess.check_output
    requests = []

    def observe(command, *args, **kwargs):
        if list(command[:2]) == ["git", "show"]:
            for spec in command[2:]:
                if isinstance(spec, str) and spec.startswith(BASE + ":"):
                    requests.append((Path(kwargs.get("cwd") or ".").resolve(), spec))
                    if failure is not None and spec == f"{BASE}:{path}":
                        raise failure
        return original(command, *args, **kwargs)

    patch.setattr(subprocess, "check_output", observe)
    return requests


@pytest.mark.parametrize("entry", ["0585", "0583"])
def test_h03_h04_pipeline_evidence_is_copied_once(tmp_path, monkeypatch, fixed, entry):
    paths = expected_copy_paths(entry)
    path, = set(OLD).intersection(paths)
    root, record = fixture_root(tmp_path, (path,))
    declare(monkeypatch, tmp_path, record)
    copy = tmp_path / "historical"
    expected = git(ROOT, "show", f"{BASE}:{path}")
    assert expected == (fixed / path).read_bytes()
    with monkeypatch.context() as patch:
        reads = history.observe_pipeline(patch, root, BASE, path, ROOT)
        requests = watch_blob_requests(patch, path)
        copy_pipeline(entry, root, copy, patch)
    assert requests == [(root.resolve(), f"{BASE}:{path}")]
    assert reads == [(root.resolve(), expected)]
    check_copy_paths(copy, paths)
    assert not (root / path).exists()
    history.verify_copy(copy, path, expected, monkeypatch)


@pytest.mark.parametrize("entry", ["0585", "0583"])
def test_r5_02_copy_rejects_extra_legacy_input(tmp_path, monkeypatch, entry):
    paths = expected_copy_paths(entry)
    copy = tmp_path / "copy"
    with monkeypatch.context() as patch:
        copy_pipeline(entry, ROOT, copy, patch)
    check_copy_paths(copy, paths)
    extra = copy / model.LEGACY
    assert model.LEGACY not in paths and not extra.exists()
    extra.write_bytes(git(ROOT, "show", f"{BASE}:{model.LEGACY}"))
    with pytest.raises(AssertionError) as rejected:
        check_copy_paths(copy, paths)
    assert model.LEGACY in str(rejected.value).splitlines()[0]


@pytest.mark.parametrize("entry", ["0585", "0583"])
def test_r5_02_failed_blob_read_has_no_fallback(tmp_path, monkeypatch, entry):
    path, = set(OLD).intersection(expected_copy_paths(entry))
    root, record = fixture_root(tmp_path, (path,))
    declare(monkeypatch, tmp_path, record)
    copy = tmp_path / "copy"
    failure = subprocess.CalledProcessError(128, ["git", "show", f"{BASE}:{path}"])
    with monkeypatch.context() as patch:
        reads = history.observe_pipeline(patch, root, BASE, path, ROOT)
        requests = watch_blob_requests(patch, path, failure)
        with pytest.raises(subprocess.CalledProcessError) as rejected:
            copy_pipeline(entry, root, copy, patch)
    assert rejected.value is failure
    assert requests == [(root.resolve(), f"{BASE}:{path}")] and not reads
    assert not (copy / path).exists() and not (root / path).exists()


def test_h03_h04_partial_input_cannot_borrow_the_live_copy(tmp_path, monkeypatch):
    from tests import test_liss_0585_tensor_guard_migration_red as tensor
    from tests import test_liss_0584_repair_boundary_red as repair

    monkeypatch.delenv(history.REQUEST_ENV, raising=False)
    path, = set(OLD).intersection(repair.boundary()["readonly_sha256"])
    partial = tmp_path / "partial"
    origin = retirement.snapshot(tmp_path / "origin", BASE)
    tensor.copy_guarded_dependencies(origin, partial)
    target = partial / path
    assert target.read_bytes() == git(ROOT, "show", f"{BASE}:{path}")
    target.unlink()
    with pytest.raises(FileNotFoundError) as rejected:
        tensor.copy_guarded_dependencies(partial, tmp_path / "recopy")
    assert rejected.value.filename == str(target)
    assert not target.exists()


R7_PARENT = "e1aa873c5aa75874279e04254ffe3ef14ea57ba5"
O09_PATH = "tests/test_liss_0590_operator_guard_migration_red.py"
O09_SHA = "d4cd5053e90c0da820e82e7bbba610b83787aebb12103dca945fa76189da1bdb"


def outer_semantic_evidence():
    from tests import liss_0596_guard_support as residual
    from tests.liss_0593_guard_support import SOURCES

    before = residual.baseline()["production_sha256_before"]
    assert len(set(SOURCES)) == 3
    evidence = {}
    for path in SOURCES:
        data = owners.historical_bytes(ROOT, path)
        assert hashlib.sha256(data).hexdigest() == before[path], path
        evidence[path] = data
    return evidence


def test_h05_h06_h07_predecessor_inventory_matches_intact(rehearsal, fixed, tmp_path, monkeypatch):
    from tests import liss_0596_guard_support as residual

    root, record = rehearsal
    evidence = outer_semantic_evidence()
    expected = residual.assert_successor_inventory(fixed)
    assert expected
    declare(monkeypatch, tmp_path, record)
    try:
        actual = residual.assert_successor_inventory(root, semantic_evidence=evidence)
    except FileNotFoundError as error:
        if not error.filename or not Path(error.filename).is_relative_to(root):
            raise
        assert Path(error.filename).relative_to(root).as_posix() in record["paths"]
        pytest.fail("H06 history reader opened a retired file in the current checkout")
    assert actual == expected
    assert model.model_paths(root) == model.ADDED
    assert owners.owner_paths(root) == owners.ADDED
    assert all(not (root / path).exists() for path in record["paths"])


@pytest.mark.parametrize("mutation", ["missing", "change", "extra", "swap"])
def test_h05_h07_model_drift_is_not_repaired_from_history(fixed, tmp_path, mutation):
    shutil.copytree(fixed / model.PREFIX, tmp_path / model.PREFIX)
    assert model.model_paths(tmp_path) == model.ADDED
    target = tmp_path / min(model.ADDED)
    if mutation in ("missing", "swap"):
        target.unlink()
    if mutation in ("extra", "swap"):
        target.with_name("substitution.py").write_text("# unexpected")
    if mutation == "change":
        target.write_bytes(target.read_bytes() + b"# drift")
    with pytest.raises(AssertionError, match="AST model"):
        model.model_paths(tmp_path)


def test_h08_dynamic_inventory_has_not_lost_sites(tmp_path):
    sources = git(ROOT, "ls-tree", "-r", "--name-only", BASE).decode().splitlines()
    baseline = retirement.snapshot(tmp_path / "reference", BASE)
    sites = set()
    for path in sources:
        if not path.endswith(".py"):
            continue
        source = (baseline / path).read_text()
        if "unresolved" not in retirement.python_references(path, source):
            continue
        for node in ast.walk(ast.parse(source)):
            if not isinstance(node, ast.Call) or not node.args:
                continue
            if ast.unparse(node.func).split(".")[-1] not in ("import_module", "__import__"):
                continue
            if support.static_text(node.args[0]) is None:
                sites.add((path, node.lineno))
    paths = {path for path, _ in sites}
    assert len(paths) == 31 and len(sites) == 79
    assert retirement.dynamic_sites(paths) == sites


@pytest.fixture(scope="module")
def behavior_reference(fixed):
    return {mode: retirement.probe(fixed, ROOT, mode)
            for mode in ("forward", "reverse", "behavior", "events", "values")}


def test_h10_archive_runs_without_old_names(rehearsal, tmp_path, behavior_reference):
    root, record = rehearsal
    data = git(root, "archive", "--format=zip", record["head"], "compiler", SAMPLE)
    destination = tmp_path / "archive"
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        assert set(OLD) - set(archive.namelist()) == set(record["paths"])
        archive.extractall(destination)
    output = subprocess.check_output(
        [sys.executable, "-IB", "-c",
         "import runpy,sys; sys.path.insert(0,sys.argv.pop(1)); "
         "runpy.run_module('compiler.staqex',run_name='__main__')",
         str(destination), "run", str(destination / SAMPLE), "--seed", "0"],
        cwd=destination,
    )
    assert output.strip() == b"42"
    for mode, expected in behavior_reference.items():
        assert retirement.probe(destination, ROOT, mode) == expected, mode


def test_h11_h12_rehearsal_diff_and_absent_imports(rehearsal):
    root, record = rehearsal
    assert not git(root, "status", "--porcelain")
    program = """
import importlib.util, json, sys
sys.path.insert(0, sys.argv[1])
names = json.loads(sys.argv[2])
assert not set(names).intersection(sys.modules)
print(json.dumps(sorted(n for n in names if importlib.util.find_spec(n) is None)))
"""
    missing = subprocess.check_output(
        [sys.executable, "-IB", "-c", program, str(root), json.dumps(sorted(support.RETIRED))],
        cwd=root,
    )
    assert {name.replace(".", "/") + ".py" for name in json.loads(missing)} == set(record["paths"])


# R5: actual copy inputs and the two distinct generations of protected tests.
FOREACH = "tests/test_liss_0583_repair_boundary_migration_red.py"
TENSOR = "tests/test_liss_0585_tensor_guard_migration_red.py"


def test_r5_01_reappearing_input_cannot_bypass_authorization(tmp_path, monkeypatch):
    root, record = fixture_root(tmp_path, OLD[:1])
    declare(monkeypatch, tmp_path, record)
    path = OLD[0]
    expected = git(ROOT, "show", f"{BASE}:{path}")
    assert history.historical_input(root, path) == expected
    (root / path).write_bytes(expected)
    with pytest.raises(history.InvalidRehearsal) as restored:
        history.historical_input(root, path)
    assert restored.value.args == ("restore", path)


@pytest.mark.parametrize("child", [False, True])
def test_r5_03_missing_copy_stays_local(tmp_path, monkeypatch, child):
    from tests import test_liss_0584_repair_boundary_red as repair
    from tests import test_liss_0585_tensor_guard_migration_red as tensor

    path, = set(OLD).intersection(repair.boundary()["readonly_sha256"])
    root, record = fixture_root(tmp_path, (path,))
    declare(monkeypatch, tmp_path, record)
    copy = tmp_path / "copy"
    tensor.copy_guarded_dependencies(root, copy)
    if child:
        # Finish reading the clean source before creating a child mutation.
        copy = copy.rename(root / "copy")
    target = copy / path
    assert target.read_bytes() == git(ROOT, "show", f"{BASE}:{path}")
    history.require_invalid(copy, root, "root", record["root"])
    for attempt in range(2):
        target.write_bytes(b"# modified copy")
        assert history.historical_input(copy, path) == b"# modified copy"
        target.unlink()
        destination = tmp_path / f"again-{attempt}"
        with pytest.raises(FileNotFoundError) as missing:
            tensor.copy_guarded_dependencies(copy, destination)
        assert Path(missing.value.filename) == target
        assert not target.exists() and not (destination / path).exists()


@pytest.mark.parametrize("path", [FOREACH, TENSOR])
def test_r5_04_only_the_complete_r4_edit_projects_to_base(tmp_path, path):
    base = git(ROOT, "show", f"{BASE}:{path}")
    anchor, call, args = (
        (b'    for name in evidence["readonly_sha256"]:', b"(ROOT / name).read_bytes()", b"ROOT, name")
        if path == FOREACH else
        (b'    for path in repair.boundary()["readonly_sha256"]:', b"(origin / path).read_bytes()", b"origin, path")
    )
    assert base.count(anchor) == base.count(call) == 1
    imported = base.replace(anchor, b"    from tests.liss_0606_history import historical_input\n\n" + anchor)
    read = b"historical_input(" + args + b")"
    candidate = imported.replace(call, read)
    assert candidate == (ROOT / path).read_bytes()
    target = tmp_path / path
    target.parent.mkdir()
    other = TENSOR if path == FOREACH else FOREACH
    for variant in (imported, base.replace(call, read), candidate + b"# drift",
                    candidate.replace(b"\n", b"\r\n"), (ROOT / other).read_bytes()):
        target.write_bytes(variant)
        assert owners.historical_bytes(tmp_path, path) == variant
    target.unlink()
    with pytest.raises(FileNotFoundError) as missing:
        owners.historical_bytes(tmp_path, path)
    assert Path(missing.value.filename) == target
    target.write_bytes(candidate)
    assert owners.historical_bytes(tmp_path, path) == base
    assert path in owners.TESTS


@pytest.mark.parametrize("path", [FOREACH, TENSOR])
def test_r5_05_inherited_bytes_match_the_independent_0591_tree(tmp_path, path):
    from tests import liss_0591_guard_support as primary

    target = tmp_path / path
    target.parent.mkdir()
    target.write_bytes((ROOT / path).read_bytes())
    original = git(ROOT, "show", f"{primary.baseline()['base']}:{path}")
    assert primary.sha(original) == primary.baseline()["test_sha256"][path]
    assert primary.historical_test_bytes(tmp_path, path) == original


def test_r5_06_carrier_04_checks_live_bytes_and_path(tmp_path):
    from tests import liss_0596_guard_support as residual

    target = tmp_path / TENSOR
    target.parent.mkdir()
    base = git(ROOT, "show", f"{BASE}:{TENSOR}")
    assert residual.baseline()["carriers"][TENSOR] == "carrier-04.txt"
    assert base == residual.evidence("carrier-04.txt")
    live = (ROOT / TENSOR).read_bytes()
    assert live != base
    target.write_bytes(base)
    assert residual.historical_carrier_bytes(tmp_path, TENSOR, base) == base
    for current, supplied in ((base, live), (live, base), (live, live + b"# changed")):
        target.write_bytes(current)
        with pytest.raises(AssertionError, match="changed while reading") as rejected:
            residual.historical_carrier_bytes(tmp_path, TENSOR, supplied)
        assert TENSOR in str(rejected.value).splitlines()[0]
    target.write_bytes(live + b"# drift")
    with pytest.raises(AssertionError, match="unapproved"):
        residual.historical_carrier_bytes(tmp_path, TENSOR, target.read_bytes())
    other = "tests/liss_0593_guard_support.py"
    (tmp_path / other).write_bytes(live)
    with pytest.raises(AssertionError, match="unapproved"):
        residual.historical_carrier_bytes(tmp_path, other, live)
    target.unlink()
    with pytest.raises(AssertionError, match="missing"):
        residual.historical_carrier_bytes(tmp_path, TENSOR, live)
    target.write_bytes(live)
    assert residual.historical_carrier_bytes(tmp_path, TENSOR, live) == base


# R6: exercise the helper loaded by the actual clone, including before commit.
R6_HOST_ENV = "LISS_0606_REHEARSAL_HOST_FILE"
R5_SHA = "1ccb75fd049f0e7223349fa3bd2b3876132b1297"


def fixture_commit(root, parent):
    tree = git(root, "write-tree").decode().strip()
    head = git(root, "-c", "user.name=History fixture", "-c", "user.email=test@example.invalid",
               "commit-tree", tree, "-p", parent, "-m", "R6 isolated fixture").decode().strip()
    git(root, "update-ref", "--no-deref", "HEAD", head)
    assert not git(root, "status", "--porcelain")
    return head


# J07: the R1 test delta on the published release. The old rehearsal parent is
# built from released bytes only. This fixture cannot pin its own digest; its
# bytes are fixed by the review record instead.
R1_SELF = "tests/test_liss_0606_history.py"
R1_TEST_PINS = {
    "tests/liss_0593_guard_support.py":
        "2cd8987f44abdd24c06fc7c5c112aa5c9f0429af1a6927518f237c5079142c21",
    "tests/liss_0596_guard_support.py":
        "12adc2775f3b48f1310a38651b1be2c12972ce3455ffaa744b579a61547be0dd",
    "tests/liss_0605_history.py":
        "c820df998caad844ba10160047b2bb04a7cd2539e8f02ddbb8682f004a626a50",
    "tests/test_liss_0593_guard_composition_red.py":
        "6c3da8ad39af1e45367dbb076bae740e05a172d5ed657b1538d829ce8c488672",
    "tests/test_liss_0606_legacy_retirement.py":
        "587426fa9d796783ffc443276f91a59a53e6cda2821c4b594d27c5104c9e7a74",
}


def released_rehearsal_inputs(allowed):
    """Return the bytes and the R5 diff range for the old rehearsal parent."""
    if not (ROOT / "tests/liss_0607_history.py").is_file():
        # A checkout from before R1, such as the R8 rehearsal, keeps its own bytes.
        assert not (ROOT / "compiler/staqex/local_iteration.py").exists()
        return {relative: (ROOT / relative).read_bytes() for relative in allowed}, (R5_SHA,)
    from tests import liss_0607_history as iteration

    pins = {**iteration.TEST_CHANGED, **R1_TEST_PINS}
    released_tests = set(git(ROOT, "ls-tree", "-r", "--name-only", iteration.BASE, "tests").decode().splitlines())
    listed = set(git(ROOT, "ls-files", "--cached", "--others", "--exclude-standard", "tests").decode().splitlines())
    modified = set(git(ROOT, "diff", "--name-only", iteration.BASE, "--", "tests").decode().splitlines())
    assert listed - released_tests == iteration.TEST_ADDED
    assert modified - iteration.TEST_ADDED == set(pins) | {R1_SELF}
    for relative, digest in pins.items():
        assert hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() == digest, relative
    released = {relative: git(ROOT, "show", f"{iteration.BASE}:{relative}") for relative in allowed}
    return released, (R5_SHA, iteration.BASE)


@pytest.fixture(scope="module")
def protected_parent(tmp_path_factory):
    parent = tmp_path_factory.mktemp("r6-host") / "host"
    git(ROOT, "clone", "--shared", "--no-checkout", "-q", str(ROOT), str(parent))
    # The outer invocation may itself lack old files. Use an independent,
    # complete R5 tree and stage only the reviewed test-side candidates.
    git(parent, "read-tree", R5_SHA)
    git(parent, "checkout-index", "-a")
    names = (
        "test_liss_0592_guard_migration_red", "test_liss_0593_pure_families_red",
        "test_liss_0593_guard_composition_red", "test_liss_0596_residual_body_split_red",
        "test_liss_0604_legacy_migration", "test_liss_0606_history",
        "test_liss_0606_legacy_retirement", "liss_0606_history",
        "liss_0606_retirement_support", "liss_0596_guard_support", "liss_0604_history",
        "test_liss_0590_operator_ownership_red", "liss_0591_guard_support",
        "liss_0593_guard_support",
    )
    allowed = {f"tests/{name}.py" for name in names}
    assert len(allowed) == 14
    assert set(git(ROOT, "diff", "--name-only", R5_SHA, R7_PARENT, "--", "tests").decode().splitlines()) == allowed
    assert hashlib.sha256((ROOT / O09_PATH).read_bytes()).hexdigest() == O09_SHA
    allowed.add(O09_PATH)
    tracked = git(ROOT, "ls-tree", "-r", "--name-only", R5_SHA, "tests").decode().splitlines()
    released, span = released_rehearsal_inputs(allowed)
    changed = set(git(ROOT, "diff", "--name-only", *span, "--", "tests").decode().splitlines())
    assert changed <= allowed <= set(tracked)
    for relative in sorted(allowed):
        (parent / relative).write_bytes(released[relative])
        git(parent, "add", "--", relative)
    head = fixture_commit(parent, R5_SHA)
    assert set(git(parent, "diff", "--name-only", R5_SHA, head).decode().splitlines()) == changed
    for path in allowed:
        assert git(parent, "show", f"{head}:{path}") == released[path]
    return parent, head


@pytest.fixture(scope="module", params=[OLD[:1], OLD], ids=["single", "all"])
def shared_checkout(protected_parent, request, tmp_path_factory):
    return make_rehearsal(*protected_parent, list(request.param), tmp_path_factory.mktemp("r6-rehearsal"))


def make_rehearsal(host, parent, paths, directory):
    root = directory / "clone"
    anchor = dict(host=str(host.resolve()), common=str((host / ".git").resolve()),
                  parent=parent, paths=paths)
    git(host, "clone", "--shared", "--no-checkout", "-q", str(host), str(root))
    git(root, "read-tree", parent)
    git(root, "update-index", "--force-remove", "--", *paths)
    git(root, "checkout-index", "-a")
    head = fixture_commit(root, parent)
    assert git(root, "diff", "--name-status", parent, head).decode().splitlines() == [
        "D\t" + path for path in paths
    ]
    record = dict(root=str(root.resolve()), head=head, parent=parent, paths=paths)
    return host, root, record, dict(anchor, head=head, root=record["root"])


def r6_environment(tmp_path, record, anchor):
    import os

    env = os.environ.copy()
    env.pop(history.REQUEST_ENV, None)
    env.pop(R6_HOST_ENV, None)
    for key, value in ((history.REQUEST_ENV, record), (R6_HOST_ENV, anchor)):
        if value is not None:
            receipt = tmp_path / (key + ".json")
            receipt.write_text(json.dumps(value))
            env[key] = str(receipt)
    return env


def probe_checkout(source, target, env):
    script = """
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
from tests import liss_0606_history as history
assert Path(history.__file__).resolve().parents[1] == Path.cwd()
try:
    paths = history.authorized_absences(Path(sys.argv[1]))
except history.InvalidRehearsal as error:
    print(json.dumps(["rejected", *error.args]))
else:
    print(json.dumps(["accepted", sorted(paths)]))
"""
    return json.loads(subprocess.check_output(
        [sys.executable, "-IB", "-c", script, str(target)], cwd=source, env=env,
    ))


def test_r6_01_02_parent_and_isolated_clone_agree(shared_checkout, tmp_path):
    host, root, record, anchor = shared_checkout
    env = r6_environment(tmp_path, record, anchor)
    expected = ["accepted", record["paths"]]
    assert probe_checkout(host, root, env) == expected
    assert probe_checkout(root, root, env) == expected
    assert probe_checkout(host, host, env) == ["rejected", "root", record["root"]]


@pytest.mark.parametrize("fault", ["missing", "host", "common", "parent", "head", "root", "paths"])
def test_r6_02_03_clone_rejects_unbound_authority(shared_checkout, tmp_path, fault):
    host, root, record, anchor = shared_checkout
    wrong = dict(host=str(root), common=str(root / ".git"), parent=record["head"],
                 head=record["parent"], root=str(host), paths=[])
    changed = None if fault == "missing" else {**anchor, fault: wrong[fault]}
    env = r6_environment(tmp_path, record, changed)
    target = str(root) if fault == "missing" else wrong[fault]
    assert probe_checkout(root, root, env) == ["rejected", "anchor-" + fault, target]


def test_r6_04_initial_history_is_not_a_copy_repair(shared_checkout, tmp_path):
    host, root, record, anchor = shared_checkout
    env = r6_environment(tmp_path, record, anchor)
    script = """
import sys
from pathlib import Path
root = Path.cwd()
sys.path.insert(0, str(root))
from tests.liss_0606_history import historical_input
path, copy = sys.argv[1], Path(sys.argv[2])
target = copy / path
target.parent.mkdir(parents=True)
data = historical_input(root, path)
target.write_bytes(data + b"# drift")
assert historical_input(copy, path) == data + b"# drift"
target.unlink()
try:
    historical_input(copy, path)
except FileNotFoundError as error:
    assert Path(error.filename) == target
else:
    raise AssertionError("deleted copy was reconstructed")
assert not target.exists() and not (root / path).exists()
sys.stdout.buffer.write(data)
"""
    path = record["paths"][0]
    result = subprocess.check_output(
        [sys.executable, "-IB", "-c", script, path, str(tmp_path / "copy")], cwd=root, env=env,
    )
    assert result == git(host, "show", f"{BASE}:{path}")


# Frozen R5 JUnit parameters, independent of the child collection.
R6_CASES = {
    "0591_guard_migration_red::test_b03_b07_real_readonly_copy_consumers_cross_eight_distinct_shapes": (
        "[repair-pre-typecheck-pre-primary-pre]",
        "[repair-pre-typecheck-pre-primary-post]",
        "[repair-pre-typecheck-post-primary-pre]",
        "[repair-pre-typecheck-post-primary-post]",
        "[repair-post-typecheck-pre-primary-pre]",
        "[repair-post-typecheck-pre-primary-post]",
        "[repair-post-typecheck-post-primary-pre]",
        "[repair-post-typecheck-post-primary-post]",
    ),
    "0592_guard_migration_red::test_r06_real_readonly_and_copy_consumers_cross_both_distinct_shapes": (
        "[typecheck-pre-parser-pre]",
        "[typecheck-pre-parser-post]",
        "[typecheck-post-parser-pre]",
        "[typecheck-post-parser-post]",
    ),
    "0593_pure_families_red::test_f01_f05_sole_owner_contains_the_complete_original_algorithm": (
        "[semantic_fingerprint]",
        "[build_inspection]",
        "[build_rejection]",
    ),
    "0593_guard_composition_red::test_f09_real_frozen_loops_and_0592_test_cohort_on_copied_roots": (
        "[pre]",
        "[post]",
    ),
    "0593_guard_composition_red::test_g07_original_consumers_and_negative_controls_on_repaired_copied_roots": (
        "[pre]",
        "[post]",
    ),
    "0596_residual_body_split_red::test_c09_successor_inventory_rejects_unreviewed_source_shapes": (
        "[missing]",
        "[extra]",
        "[changed-facade]",
        "[changed-owner]",
    ),
    "0604_legacy_migration::test_remaining_history_requires_complete_migration": (
        "[missing]",
        "[drift]",
        "[old]",
    ),
    "0606_legacy_retirement::test_c01_no_remaining_current_consumers": (
        "",
    ),
}


@pytest.mark.parametrize("node", list(R6_CASES))
def test_r6_05_08_real_consumers_inside_clone(shared_checkout, tmp_path, node):
    import xml.etree.ElementTree as xml

    host, root, record, anchor = shared_checkout
    env = r6_environment(tmp_path, record, anchor)
    module, test = node.split("::")
    path = f"tests/test_liss_{module}.py"
    report = tmp_path / "consumer.xml"
    result = subprocess.run(
        [sys.executable, "-B", "-m", "pytest", "-q", "--tb=short",
         f"--junitxml={report}", f"{path}::{test}"],
        cwd=root, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
    )
    check_consumer(node, result, xml.parse(report))
    assert git(host, "rev-parse", "HEAD").decode().strip() == record["parent"]
    assert not git(root, "status", "--porcelain")
    assert all(not (root / path).exists() for path in record["paths"])


def test_r6_a01_protected_alias(shared_checkout, tmp_path):
    host, root, record, anchor = shared_checkout
    alias = tmp_path / "host-alias"
    alias.symlink_to(host, target_is_directory=True)
    env = r6_environment(tmp_path, record, anchor)
    for target in (host, alias):
        assert probe_checkout(host, target, env) == ["rejected", "root", str(root)]
        # Even matching the receipt to the protected checkout cannot authorize it.
        bound = dict(record, root=str(target.resolve()))
        protected = r6_environment(tmp_path, bound, dict(anchor, root=bound["root"]))
        assert probe_checkout(host, target, protected) == ["rejected", "root", str(host)]
        env = r6_environment(tmp_path, record, anchor)


def test_r6_a01_common_directory_is_not_an_independent_clone(protected_parent, tmp_path):
    host, parent = protected_parent
    _, root, record, anchor = make_rehearsal(host, parent, list(OLD), tmp_path)
    # A private HEAD and index with shared Git metadata, as in a linked checkout.
    # Expose only the disposable host's objects; never modify the user's refs.
    git(host, "fetch", "-q", "--no-write-fetch-head", str(root), record["head"])
    (root / ".git/commondir").write_text(str(host / ".git") + "\n")
    assert Path(git(root, "rev-parse", "--git-common-dir").decode().strip()).samefile(host / ".git")
    assert git(root, "rev-parse", "HEAD").decode().strip() == record["head"]
    env = r6_environment(tmp_path, record, anchor)
    assert probe_checkout(host, root, env) == ["rejected", "shared-common", str(root)]


def test_r6_a02_matching_sha_cannot_replace_host(shared_checkout, tmp_path):
    host, root, record, anchor = shared_checkout
    other = tmp_path / "other"
    git(host, "clone", "--shared", "--no-checkout", "-q", str(host), str(other))
    git(other, "read-tree", record["parent"])
    git(other, "checkout-index", "-a")
    assert git(other, "rev-parse", "HEAD") == git(host, "rev-parse", "HEAD")
    changed = dict(anchor, host=str(other), common=str(other / ".git"))
    env = r6_environment(tmp_path, record, changed)
    assert probe_checkout(root, root, env) == ["rejected", "host-objects", str(other)]


def test_r6_a02_moved_parent_head(protected_parent, tmp_path):
    source, parent = protected_parent
    host = tmp_path / "private-host"
    git(source, "clone", "--shared", "--no-checkout", "-q", str(source), str(host))
    git(host, "read-tree", parent)
    git(host, "checkout-index", "-a")
    _, root, record, anchor = make_rehearsal(host, parent, list(OLD), tmp_path)
    env = r6_environment(tmp_path, record, anchor)
    moved = fixture_commit(host, parent)
    assert moved != parent and git(host, "rev-parse", "HEAD").decode().strip() == moved
    assert probe_checkout(root, root, env) == ["rejected", "host-head", parent]


def test_r6_a03_copy_is_independent_of_initial_read(shared_checkout, tmp_path, monkeypatch):
    host, root, record, anchor = shared_checkout
    env = r6_environment(tmp_path, record, anchor)
    for key in (history.REQUEST_ENV, R6_HOST_ENV):
        monkeypatch.setenv(key, env[key])
    copy = tmp_path / "copy"
    for path in record["paths"]:
        target = copy / path
        target.parent.mkdir(parents=True, exist_ok=True)
        original = git(host, "show", f"{BASE}:{path}")
        target.write_bytes(original)
        assert history.historical_input(copy, path) == original
        target.write_bytes(original + b"# changed")
        assert history.historical_input(copy, path) == original + b"# changed"
        target.unlink()
        with pytest.raises(FileNotFoundError) as missing:
            history.historical_input(copy, path)
        assert Path(missing.value.filename) == target
        assert not target.exists() and not (root / path).exists()


def expected_consumer_ids(node):
    return ["tests.test_liss_" + node + suffix for suffix in R6_CASES[node]]


def check_consumer(node, result, report):
    assert result.returncode == 0, result.stdout
    cases = report.findall(".//testcase")
    actual = [case.attrib["classname"] + "::" + case.attrib["name"] for case in cases]
    assert sorted(actual) == sorted(expected_consumer_ids(node))
    for case in cases:
        assert not any(child.tag in {"failure", "error", "skipped"} for child in case)


def test_r6_a04_independent_inventory():
    rows = sorted(row for node in R6_CASES for row in expected_consumer_ids(node))
    assert len(rows) == len(set(rows)) == 27
    assert hashlib.sha256("\n".join(rows).encode()).hexdigest() == (
        "10738ef8b5708e56c9fc66b748e5b6ca2ae377e4348e22c53ff1c08b5f4eb321"
    )


@pytest.mark.parametrize("fault", [
    "missing", "extra", "duplicate", "substitution", "module", "skipped", "failure", "error", "exit",
])
def test_r6_a04_reject_incomplete_or_failed_consumer(fault):
    import xml.etree.ElementTree as xml

    node = next(iter(R6_CASES))
    suite = xml.Element("testsuite")
    for entry in expected_consumer_ids(node):
        module, name = entry.split("::")
        xml.SubElement(suite, "testcase", classname=module, name=name)
    result = subprocess.CompletedProcess([], 0, stdout="")
    check_consumer(node, result, suite)
    if fault == "missing":
        suite.remove(suite[0])
    elif fault == "extra":
        xml.SubElement(suite, "testcase", classname=module, name="unexpected")
    elif fault == "duplicate":
        suite[0].attrib.update(suite[1].attrib)
    elif fault == "substitution":
        suite[0].set("name", node.split("::")[1] + "[unexpected]")
    elif fault == "module":
        suite[0].set("classname", "tests.foreign")
    elif fault == "exit":
        result.returncode = 1
    else:
        xml.SubElement(suite[0], fault)
    with pytest.raises(AssertionError):
        check_consumer(node, result, suite)


R6_COPY_TEST = "tests/test_liss_0592_guard_migration_red.py"
R6_FAMILY_TEST = "tests/test_liss_0593_pure_families_red.py"


def test_r6_a05_only_copy_joins_0604_inventory():
    prior = ast.parse(git(ROOT, "show", f"{R5_SHA}:tests/liss_0604_history.py"))
    original = set()
    for node in prior.body:
        if isinstance(node, ast.Assign) and node.targets[0].id in {
            "TESTS_SHA", "RETIREMENT_SHA", "R4_COPY_SHA"
        }:
            original.update(ast.literal_eval(node.value))
    batch = ast.parse(git(ROOT, "show", f"{R5_SHA}:tests/liss_0605_history.py"))
    callers, = [ast.literal_eval(n.value) for n in batch.body
                if isinstance(n, ast.Assign) and n.targets[0].id == "CALLER_SHA"]
    original.update(callers)
    assert not {R6_COPY_TEST, R6_FAMILY_TEST} & original
    assert owners.TESTS == original | {R6_COPY_TEST}


@pytest.mark.parametrize("path", [R6_COPY_TEST, R6_FAMILY_TEST])
def test_r6_a05_a06_exact_generation(tmp_path, path):
    target = tmp_path / path
    target.parent.mkdir()
    data = (ROOT / path).read_bytes()
    target.write_bytes(data)
    if path == R6_COPY_TEST:
        expected = git(ROOT, "show", f"{R5_SHA}:{path}")
        assert expected == owners.original(path)
    else:
        expected = git(ROOT, "show", f"fc468cbf2431bd2264d27ca31fb03c54b23fee24:{path}")
        assert expected != owners.original(path)
    assert owners.historical_bytes(tmp_path, path) == expected


@pytest.mark.parametrize("path", [R6_COPY_TEST, R6_FAMILY_TEST])
def test_r6_a05_a06_nonmatching_bytes_stay_local(tmp_path, path):
    target = tmp_path / path
    target.parent.mkdir()
    data = (ROOT / path).read_bytes()
    other = R6_FAMILY_TEST if path == R6_COPY_TEST else R6_COPY_TEST
    for changed in (data[:-1], data + b"# drift", data.replace(b"\n", b"\r\n"),
                    (ROOT / other).read_bytes(), data + data):
        target.write_bytes(changed)
        assert owners.historical_bytes(tmp_path, path) == changed
    target.unlink()
    with pytest.raises(FileNotFoundError) as missing:
        owners.historical_bytes(tmp_path, path)
    assert Path(missing.value.filename) == target


# Separate from A04: no expansion of the frozen 27-case selection.
INVENTORY_NODES = {
    "O07": "0590_operator_ownership_red::test_o07_original_facade_bytes_and_other_production_are_preserved",
    "F06": "0593_pure_families_red::test_f06_other_production_and_original_non_target_bodies_are_frozen",
    "P10": "0591_ownership_red::test_p10_unrelated_production_and_all_six_carriers_keep_frozen_bytes",
    "R06": "0592_boundary_red::test_r06_original_parser_and_other_production_are_frozen",
    "0596": "0596_residual_body_split_red::test_operator_helper_copied_root_roundtrip",
}


@pytest.fixture(scope="module", params=["normal", "single", "all", "semantic"])
def inventory_source(request, protected_parent, tmp_path_factory):
    host, parent = protected_parent
    if request.param == "normal":
        return host, None, None
    paths = {
        "single": OLD[:1],
        "all": OLD,
        "semantic": tuple(p for p in OLD if "/scientific_semantic/" in p),
    }[request.param]
    assert set(paths) <= set(OLD)
    directory = tmp_path_factory.mktemp("inventory")
    _, root, record, anchor = make_rehearsal(host, parent, list(paths), directory)
    return root, record, anchor


# Freeze the reviewed JUnit identities independently of the pytest selectors.
EXPECTED_INVENTORY_IDS = {
    "O07": "tests.test_liss_0590_operator_ownership_red::test_o07_original_facade_bytes_and_other_production_are_preserved",
    "F06": "tests.test_liss_0593_pure_families_red::test_f06_other_production_and_original_non_target_bodies_are_frozen",
    "P10": "tests.test_liss_0591_ownership_red::test_p10_unrelated_production_and_all_six_carriers_keep_frozen_bytes",
    "R06": "tests.test_liss_0592_boundary_red::test_r06_original_parser_and_other_production_are_frozen",
    "0596": "tests.test_liss_0596_residual_body_split_red::test_operator_helper_copied_root_roundtrip",
}


def check_inventory_selection(nodes):
    assert {"O07", "F06", "P10", "R06", "0596"} == set(nodes)
    assert {"tests.test_liss_" + node for node in nodes.values()} == set(EXPECTED_INVENTORY_IDS.values())
    assert all("tests.test_liss_" + node == EXPECTED_INVENTORY_IDS[key] for key, node in nodes.items())


def inventory_case(key, report):
    cases = report.findall(".//testcase")
    assert len(cases) == 1
    case = cases[0]
    assert (case.get("classname"), case.get("name")) == tuple(EXPECTED_INVENTORY_IDS[key].split("::"))
    return case


def check_inventory_success(key, result, report):
    case = inventory_case(key, report)
    assert result.returncode == 0, result.stdout
    assert not any(child.tag in {"failure", "error", "skipped"} for child in case)


def run_inventory_node(root, env, key, report):
    import xml.etree.ElementTree as xml

    check_inventory_selection(INVENTORY_NODES)
    module, test = INVENTORY_NODES[key].split("::")
    result = subprocess.run(
        [sys.executable, "-B", "-m", "pytest", "-q", "--tb=short",
         f"--junitxml={report}", f"tests/test_liss_{module}.py::{test}"],
        cwd=root, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
    )
    return result, xml.parse(report)


@pytest.mark.parametrize("key", EXPECTED_INVENTORY_IDS)
def test_r6_i01_i06_real_inventory(inventory_source, tmp_path, key):
    root, record, anchor = inventory_source
    env = r6_environment(tmp_path, record, anchor)
    result, report = run_inventory_node(root, env, key, tmp_path / "inventory.xml")
    assert not git(root, "status", "--porcelain")
    check_inventory_success(key, result, report)


@pytest.mark.parametrize("fault", ["missing", "extra", "duplicate", "swap", "module"])
def test_r6_i09_selector_controls(fault):
    nodes = INVENTORY_NODES.copy()
    check_inventory_selection(nodes)
    if fault == "missing":
        del nodes["O07"]
    elif fault == "extra":
        nodes["other"] = nodes["O07"]
    elif fault == "duplicate":
        nodes["O07"] = nodes["F06"]
    elif fault == "swap":
        nodes["O07"], nodes["F06"] = nodes["F06"], nodes["O07"]
    else:
        nodes["O07"] = "wrong_module::" + nodes["O07"].split("::")[1]
    with pytest.raises(AssertionError):
        check_inventory_selection(nodes)


@pytest.mark.parametrize("fault", ["missing", "duplicate", "wrong_id", "failure", "error", "skipped", "exit"])
def test_r6_i09_result_controls(fault):
    import xml.etree.ElementTree as xml

    result = subprocess.CompletedProcess([], 0, stdout="")
    suite = xml.Element("testsuite")
    module, name = EXPECTED_INVENTORY_IDS["O07"].split("::")
    case = xml.SubElement(suite, "testcase", classname=module, name=name)
    check_inventory_success("O07", result, suite)
    if fault == "missing":
        suite.remove(case)
    elif fault == "duplicate":
        suite.append(case)
    elif fault == "wrong_id":
        module, name = EXPECTED_INVENTORY_IDS["F06"].split("::")
        case.attrib.update(classname=module, name=name)
    elif fault == "exit":
        result.returncode = 1
    else:
        xml.SubElement(case, fault)
    with pytest.raises(AssertionError):
        check_inventory_success("O07", result, suite)


def test_r6_i04_f06_rejects_content_only_change(protected_parent, tmp_path):
    host, head = protected_parent
    root = tmp_path / "digest"
    git(host, "clone", "--shared", "--no-checkout", "-q", str(host), str(root))
    git(root, "checkout", "--detach", "-q", head)
    env = r6_environment(tmp_path, None, None)
    path = "compiler/README.md"
    target = root / path
    original = git(host, "show", f"{head}:{path}")
    assert not target.is_symlink() and target.read_bytes() == original
    try:
        target.write_bytes(original + b"\n")
        assert git(root, "diff", "--name-only").decode().splitlines() == [path]
        result, report = run_inventory_node(root, env, "F06", tmp_path / "changed.xml")
        case = inventory_case("F06", report)
        assert result.returncode == 1, result.stdout
        failure, = case.findall("failure")
        assert not case.findall("error") and not case.findall("skipped")
        assert f"AssertionError: {path}" in failure.get("message", "")
        assert "assert guard.sha(data) == digest, path" in (failure.text or "")
    finally:
        target.write_bytes(original)
    result, report = run_inventory_node(root, env, "F06", tmp_path / "restored.xml")
    check_inventory_success("F06", result, report)
    assert not git(root, "status", "--porcelain")
    assert not git(host, "status", "--porcelain")


def test_r6_i03_i04_digests_without_inventory(inventory_source, tmp_path):
    root, record, anchor = inventory_source
    # Run the complete F06 digest loop even when its inventory assertion fails.
    script = """
import hashlib, sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
from tests import liss_0591_guard_support as primary
from tests import liss_0593_guard_support as guard
from tests.liss_0606_retirement_support import RETIRED_PATHS
assert guard.ROOT.resolve() == Path.cwd()
expected = guard.baseline()["production_sha256"]
assert set(RETIRED_PATHS) <= set(expected)
for path, digest in expected.items():
    if path == primary.UNITARITY_FACADE:
        data = primary.historical_unitarity_facade_bytes(guard.ROOT)
    else:
        data = guard.readonly_bytes(guard.ROOT, path)
    assert hashlib.sha256(data).hexdigest() == digest, path
    assert hashlib.sha256(data + b"# drift").hexdigest() != digest, path
print(len(expected))
"""
    result = subprocess.run(
        [sys.executable, "-IB", "-c", script], cwd=root,
        env=r6_environment(tmp_path, record, anchor), capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stderr
    from tests import liss_0593_guard_support as guard
    assert int(result.stdout) == len(guard.baseline()["production_sha256"])


@pytest.mark.parametrize("fault", ["restore", "link", "missing", "extra", "replace"])
def test_r6_i02_invalid_physical_inventory(protected_parent, tmp_path, fault):
    _, root, record, anchor = make_rehearsal(*protected_parent, list(OLD[:1]), tmp_path)
    env = r6_environment(tmp_path, record, anchor)
    assert probe_checkout(root, root, env) == ["accepted", list(OLD[:1])]
    absent, tracked = OLD[:2]
    extra = "compiler/unexpected_inventory.py"
    if fault in {"missing", "replace"}:
        (root / tracked).unlink()
    if fault in {"extra", "replace"}:
        (root / extra).write_bytes(git(root, "show", f"HEAD:{tracked}"))
    if fault == "restore":
        (root / absent).write_bytes(git(root, "show", f"{record['parent']}:{absent}"))
    if fault == "link":
        (root / absent).symlink_to(root / tracked)
    expected = {
        "restore": ("restore", absent), "link": ("link", absent),
        "missing": ("drift", tracked), "extra": ("untracked", extra),
        "replace": ("drift", tracked),
    }
    assert probe_checkout(root, root, env) == ["rejected", *expected[fault]]


R7_RECEIPT_NODE = "0606_history.py::test_r7_copy_restores_outer_receipts"


def test_r7_copy_restores_outer_receipts(monkeypatch, tmp_path, fixed, request):
    import os

    keys = (history.REQUEST_ENV, history.HOST_ENV)
    # After retirement the local HEAD cannot be a complete rehearsal parent.
    if history.REQUEST_ENV not in os.environ and (ROOT / retirement.R8_FILE).exists():
        assert retirement.declaration_is_fixed(ROOT, retirement.R8_FILE)
        assert all(not (ROOT / path).exists() for path in OLD)
        parent, _ = request.getfixturevalue("protected_parent")
        assert not (parent / retirement.R8_FILE).exists()
        assert all((parent / path).is_file() for path in OLD)
        run_r8_child(parent, R7_RECEIPT_NODE, tmp_path / "complete-parent.xml")
        return

    outer = ROOT
    if history.REQUEST_ENV not in os.environ:
        head = git(ROOT, "rev-parse", "HEAD").decode().strip()
        _, outer, record, anchor = make_rehearsal(ROOT, head, list(OLD[:1]), tmp_path)
        env = r6_environment(tmp_path, record, anchor)
        for key in keys:
            monkeypatch.setenv(key, env[key])

    original = {key: os.environ[key] for key in keys}
    absent = history.authorized_absences(outer)
    assert absent
    check = support.check_successors
    calls = []

    def observe(root, baseline):
        assert root == copy_root and baseline == fixed
        assert all(key not in os.environ for key in keys)
        calls.append(root)
        return check(root, baseline)

    copy_root = tmp_path / "complete"
    shutil.copytree(fixed / retirement.COMPILER, copy_root / retirement.COMPILER)
    monkeypatch.setattr(support, "check_successors", observe)
    retirement.check_complete_copy(copy_root, fixed)
    assert calls == [copy_root]
    assert all(os.environ.get(key) == value for key, value in original.items())

    (copy_root / min(OLD)).unlink()
    with pytest.raises(AssertionError) as rejected:
        retirement.check_complete_copy(copy_root, fixed)
    assert rejected.value.args == (("missing", min(OLD)),)
    assert calls == [copy_root, copy_root]
    assert all(os.environ.get(key) == value for key, value in original.items())
    assert history.authorized_absences(outer) == absent
    with pytest.raises(history.InvalidRehearsal) as wrong_root:
        history.authorized_absences(copy_root)
    assert wrong_root.value.args == ("root", str(outer.resolve()))


def test_r7_valid_semantic_evidence_matches_inventory(fixed):
    from tests import liss_0596_guard_support as residual

    expected = residual.assert_successor_inventory(fixed)
    assert expected
    actual = residual.assert_successor_inventory(fixed, semantic_evidence=outer_semantic_evidence())
    assert actual == expected


def check_semantic_rejection(fixed, fault, path):
    from tests import liss_0596_guard_support as residual

    evidence = outer_semantic_evidence()
    expected = (fault, path)
    if fault == "missing":
        del evidence[path]
    elif fault == "changed":
        evidence[path] += b"\n"
    elif fault in ("extra", "swap"):
        other = "other/" + path
        evidence[other] = evidence[path]
        expected = ("extra", other)
        if fault == "swap":
            del evidence[path]
            expected = ("missing", path)
    else:
        pytest.fail(f"unknown fault {fault}")
    with pytest.raises(AssertionError) as rejected:
        residual.assert_successor_inventory(fixed, semantic_evidence=evidence)
    assert rejected.value.args == (("semantic", *expected),)


@pytest.mark.parametrize("fault", ["missing", "extra", "changed"])
def test_r7_semantic_evidence_is_exact(fixed, fault):
    from tests.liss_0593_guard_support import LEGACY

    check_semantic_rejection(fixed, fault, LEGACY)


@pytest.mark.parametrize("fault", ["missing", "changed"])
@pytest.mark.parametrize("name", ["builder", "fingerprint"])
def test_r7_other_semantic_inputs(fixed, name, fault):
    from tests.liss_0593_guard_support import BUILDER, FINGERPRINT

    check_semantic_rejection(fixed, fault, {"builder": BUILDER, "fingerprint": FINGERPRINT}[name])


def test_r7_same_count_semantic_substitution(fixed):
    from tests.liss_0593_guard_support import LEGACY

    check_semantic_rejection(fixed, "swap", LEGACY)


def test_r7_outer_evidence_cannot_hide_inner_drift(fixed, tmp_path):
    from tests import liss_0596_guard_support as residual
    from tests.liss_0593_guard_support import BUILDER

    inner = tmp_path / "inner"
    shutil.copytree(fixed / "compiler", inner / "compiler")
    evidence = outer_semantic_evidence()
    expected = residual.assert_successor_inventory(fixed)
    assert residual.assert_successor_inventory(inner, semantic_evidence=evidence) == expected
    target = inner / BUILDER
    target.write_bytes(target.read_bytes() + b"\n")
    with pytest.raises(AssertionError, match="unauthorized/mixed semantic source shape"):
        residual.assert_successor_inventory(inner, semantic_evidence=evidence)


def test_r7_o09_carrier_projection():
    from tests.liss_0591_guard_support import historical_test_bytes

    prior = git(ROOT, "show", f"{R7_PARENT}:{O09_PATH}")
    candidate = (ROOT / O09_PATH).read_bytes()
    assert hashlib.sha256(prior).hexdigest() == "7c7f57a747b7d93a6ae15e2269a905c85f5bedf6953d167c6b6414ac8403026f"
    assert hashlib.sha256(candidate).hexdigest() == O09_SHA
    assert history.prior_operator_test(O09_PATH, candidate) == prior
    assert historical_test_bytes(ROOT, O09_PATH) == prior


def test_r7_o09_no_partial_projection():
    data = (ROOT / O09_PATH).read_bytes()
    assert hashlib.sha256(data).hexdigest() == O09_SHA
    assert history.prior_operator_test("other/" + O09_PATH, data) == data
    line = b"                target.write_bytes(historical_input(guard.ROOT, path))\n"
    assert data.count(line) == 1
    for bad in (data + b"# drift", data.replace(b"\n", b"\r\n"),
                data.replace(line, line * 2), data.replace(line, b"")):
        assert history.prior_operator_test(O09_PATH, bad) == bad


@pytest.mark.parametrize("fault", ["missing", "changed"])
def test_r7_o09_copy_rejects_drift(tmp_path, monkeypatch, fault):
    from tests import test_liss_0590_operator_guard_migration_red as migration

    shape = migration.guard.make_shape(tmp_path / "post", True)
    migration.test_o09_real_readonly_carriers_with_inherited_copy_setup(shape, monkeypatch)
    target = shape / model.LEGACY
    check = migration.closed.test_c08_readonly_sources_adjacent_tests_and_prior_fixtures
    if fault == "missing":
        target.unlink()
        with pytest.raises(FileNotFoundError) as rejected:
            check()
        assert rejected.value.filename == str(target)
    else:
        target.write_bytes(target.read_bytes() + b"\n")
        with pytest.raises(AssertionError, match="unreviewed AST compatibility shim"):
            check()


# R8: only a child running the checkout's own helpers can exercise normal retirement.
@pytest.fixture(scope="module")
def retired_checkout(tmp_path_factory):
    return retirement.r8_checkout(
        tmp_path_factory.mktemp("r8-post"), retirement.r8_paths(), retirement.R8_BYTES
    )


def assert_retired_checkout(root):
    result = probe_checkout(root, root, retirement.r8_environment())
    assert result == ["accepted", list(OLD)]
    assert not git(root, "status", "--porcelain")


def test_r8_ordinary_retirement_has_no_rehearsal_authority(retired_checkout, tmp_path):
    assert_retired_checkout(retired_checkout)
    env = retirement.r8_environment()
    assert probe_checkout(retired_checkout, tmp_path, env) == ["accepted", []]


def test_r8_ordinary_retirement_invalid_request(retired_checkout, tmp_path):
    env = retirement.r8_environment()
    env[history.REQUEST_ENV] = str(tmp_path / "missing.json")
    assert probe_checkout(retired_checkout, retired_checkout, env) == [
        "rejected", "receipt", env[history.REQUEST_ENV]
    ]


def test_r8_retired_history_is_exact_and_local(retired_checkout, tmp_path):
    script = """
import json, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
from tests import liss_0606_history as h
root, copy = Path.cwd(), Path(sys.argv[1])
assert Path(h.__file__).resolve().parents[1] == root
old = json.loads(sys.argv[2])
assert h.source_absences(root) == set(old)
assert h.source_absences(copy) == set()
for path in old:
    expected = subprocess.check_output(["git", "show", sys.argv[3] + ":" + path])
    assert h.historical_input(root, path) == expected, path
    assert not (root / path).exists()
"""
    run_r8_history_probe(retired_checkout, tmp_path, script)


def run_r8_history_probe(root, directory, script, *args):
    subprocess.run([sys.executable, "-IB", "-c", script, str(directory), json.dumps(OLD), BASE, *args],
                   cwd=root, env=retirement.r8_environment(), check=True)


@pytest.mark.parametrize("case", ["copy", "unrelated"])
def test_r8_ordinary_retirement_missing_input(retired_checkout, tmp_path, case):
    marker = tmp_path / retirement.R8_FILE
    marker.parent.mkdir(parents=True)
    shutil.copyfile(retired_checkout / retirement.R8_FILE, marker)
    script = """
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
from tests import liss_0606_history as h
assert Path(h.__file__).resolve().parents[1] == Path.cwd()
where, path = Path.cwd(), "compiler/staqex/unrelated_missing.py"
if sys.argv[4] == "copy":
    where, path = Path(sys.argv[1]), json.loads(sys.argv[2])[0]
    assert h.source_absences(where) == set()
try:
    h.historical_input(where, path)
except FileNotFoundError as error:
    assert Path(error.filename) == where / path
else:
    raise AssertionError(("unexpected history input", path))
"""
    run_r8_history_probe(retired_checkout, tmp_path, script, case)


@pytest.mark.parametrize("case", ["normal", "unavailable", "corrupt"])
def test_r8_ordinary_retirement_blob(retired_checkout, tmp_path, case):
    script = """
import json, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
import pytest
from tests import test_liss_0606_history as t
from tests import test_liss_0584_repair_boundary_red as repair
root, copy, case = Path.cwd(), Path(sys.argv[1]), sys.argv[4]
assert Path(t.history.__file__).resolve().parents[1] == root
path, = set(json.loads(sys.argv[2])).intersection(t.expected_copy_paths("0585"))
spec = sys.argv[3] + ":" + path
expected = t.git(root, "show", spec)
original = subprocess.check_output
failure = subprocess.CalledProcessError(128, ["git", "show", spec])
calls = []

def intercept(command, *args, **kwargs):
    if list(command) == ["git", "show", spec]:
        calls.append(Path(kwargs["cwd"]).resolve())
        if case == "unavailable":
            raise failure
        # Only the initial copy receives the corrupt blob. Later checks read B.
        if case == "corrupt" and len(calls) == 1:
            return expected + b"# corrupt"
    return original(command, *args, **kwargs)

with pytest.MonkeyPatch.context() as patch:
    patch.setattr(subprocess, "check_output", intercept)
    if case == "unavailable":
        with pytest.raises(subprocess.CalledProcessError) as caught:
            t.copy_pipeline("0585", root, copy, patch)
        assert caught.value is failure and not (copy / path).exists()
    else:
        t.copy_pipeline("0585", root, copy, patch)
assert calls and set(calls) == {root}, (spec, calls)
assert not (root / path).exists()
if case != "unavailable":
    paths = t.expected_copy_paths("0585")
    if case == "corrupt":
        with pytest.raises(AssertionError) as mismatch:
            t.check_copy_paths(copy, paths)
        assert str(mismatch.value).splitlines()[0] == path
    else:
        t.check_copy_paths(copy, paths)
    with pytest.MonkeyPatch.context() as patch:
        if case == "normal":
            t.history.verify_copy(copy, path, expected, patch)
        else:
            assert (copy / path).read_bytes() == expected + b"# corrupt"
            patch.setattr(repair, "ROOT", copy)
            with pytest.raises(AssertionError) as rejected:
                repair.test_existing_f05_owner_and_readonly_dependencies_are_preserved()
            assert str(rejected.value).splitlines()[0] == path
"""
    run_r8_history_probe(retired_checkout, tmp_path, script, case)


@pytest.mark.parametrize("case", ["declaration", "restored"])
def test_r8_head_only_mismatch(tmp_path, case):
    if case == "declaration":
        path = retirement.R8_FILE
        root = retirement.r8_checkout(tmp_path, OLD)
        (root / path).write_bytes(retirement.R8_BYTES)
        git(root, "add", "--", path)
        assert not git(root, "ls-tree", "HEAD", "--", path)
        assert git(root, "show", ":" + path) == (root / path).read_bytes() == retirement.R8_BYTES
    else:
        path = OLD[0]
        root = retirement.r8_checkout(tmp_path, OLD[1:], retirement.R8_BYTES)
        git(root, "rm", "-q", "--", path)
        assert git(root, "show", "HEAD:" + path) == git(ROOT, "show", BASE + ":" + path)
        assert not git(root, "ls-files", "--", path)
        assert not (root / path).exists() and not (root / path).is_symlink()
    assert probe_checkout(root, root, retirement.r8_environment()) == ["rejected", case, path]


def test_r8_foreign_checkout_cannot_grant_absence(retired_checkout, tmp_path):
    env = retirement.r8_environment()
    assert probe_checkout(ROOT, retired_checkout, env) == ["accepted", []]
    fake = tmp_path / "fake"
    marker = fake / retirement.R8_FILE
    marker.parent.mkdir(parents=True)
    marker.write_bytes(retirement.R8_BYTES)
    (fake / ".git").mkdir()
    assert probe_checkout(retired_checkout, fake, env) == ["accepted", []]


@pytest.mark.parametrize("fault", ["unknown", "duplicate", "partial", "order", "baseline", "version", "issue"])
def test_r8_committed_declaration_must_be_exact(tmp_path, fault):
    data = retirement.R8_BYTES
    first, second = (f'    "{path}",\n'.encode() for path in OLD[:2])
    bad = {
        "unknown": data + b"unknown = true\n",
        "duplicate": data.replace(first, first * 2),
        "partial": data.replace(first, b""),
        "order": data.replace(first + second, second + first),
        "baseline": data.replace(retirement.R8_BASE.encode(), BASE.encode()),
        "version": data.replace(b"version = 1", b"version = 2"),
        "issue": data.replace(b"LISS-0606", b"LISS-0605"),
    }[fault]
    assert bad != data
    root = retirement.r8_checkout(tmp_path, OLD, bad)
    assert probe_checkout(root, root, retirement.r8_environment()) == [
        "rejected", "declaration", retirement.R8_FILE
    ]


@pytest.mark.parametrize("fault", ["untracked", "index", "worktree", "deleted", "link"])
def test_r8_declaration_requires_three_matching_copies(tmp_path, fault):
    data = retirement.R8_BYTES
    root = retirement.r8_checkout(tmp_path, OLD, None if fault == "untracked" else data)
    target = root / retirement.R8_FILE
    if fault == "untracked":
        target.write_bytes(data)
    elif fault in ("index", "worktree"):
        target.write_bytes(data + b"# drift\n")
        if fault == "index":
            git(root, "add", "--", retirement.R8_FILE)
            target.write_bytes(data)
    else:
        target.unlink()
        if fault == "link":
            other = tmp_path / "same"
            other.write_bytes(data)
            target.symlink_to(other)
    assert probe_checkout(root, root, retirement.r8_environment()) == [
        "rejected", "declaration", retirement.R8_FILE
    ]


@pytest.mark.parametrize("number", range(8))
def test_r8_reject_each_restored_name(tmp_path, number):
    path = OLD[number]
    root = retirement.r8_checkout(tmp_path, tuple(p for p in OLD if p != path), retirement.R8_BYTES)
    assert (root / path).read_bytes() == git(ROOT, "show", f"{BASE}:{path}")
    assert probe_checkout(root, root, retirement.r8_environment()) == ["rejected", "restored", path]


@pytest.mark.parametrize("fault", ["untracked", "ignored", "index", "link", "directory", "package"])
def test_r8_reject_disguised_restoration(tmp_path, fault):
    root = retirement.r8_checkout(tmp_path, OLD, retirement.R8_BYTES)
    path = OLD[0]
    target = root / path
    if fault == "link":
        target.symlink_to(tmp_path / "dangling")
    elif fault == "directory":
        target.mkdir()
    elif fault == "package":
        package = target.with_suffix("")
        package.mkdir()
        (package / "__init__.py").write_bytes(b"")
    else:
        target.write_bytes(git(ROOT, "show", f"{BASE}:{path}"))
        if fault == "index":
            git(root, "add", "--", path)
            target.unlink()
        elif fault == "ignored":
            with (root / ".git/info/exclude").open("a") as stream:
                stream.write(f"\n/{path}\n")
            git(root, "check-ignore", "--", path)
    assert probe_checkout(root, root, retirement.r8_environment()) == ["rejected", "restored", path]


@pytest.mark.parametrize("key", EXPECTED_INVENTORY_IDS)
def test_r8_real_inventory_without_receipts(retired_checkout, tmp_path, key):
    result, report = run_inventory_node(
        retired_checkout, retirement.r8_environment(), key, tmp_path / "inventory.xml"
    )
    check_inventory_success(key, result, report)


def run_r8_child(root, node, report):
    """Select one existing consumer. Never collect the enclosing R8 test recursively."""
    import xml.etree.ElementTree as xml

    result = subprocess.run(
        [sys.executable, "-B", "-m", "pytest", "-q", "--tb=short",
         f"--junitxml={report}", "tests/test_liss_" + node],
        cwd=root, env=retirement.r8_environment(), text=True,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
    )
    cases = xml.parse(report).findall(".//testcase")
    assert [case.get("classname") + "::" + case.get("name") for case in cases] == [
        "tests.test_liss_" + node.replace(".py::", "::")
    ]
    assert result.returncode == 0, result.stdout
    assert not any(child.tag in {"failure", "error", "skipped"} for child in cases[0])


def test_r8_retired_c06_live(retired_checkout, tmp_path):
    run_r8_child(retired_checkout, "0606_legacy_retirement.py::test_c06_live_successors_match_reviewed_tree",
                 tmp_path / "c06.xml")


def test_r8_retired_r7_receipt_control(retired_checkout, tmp_path):
    run_r8_child(retired_checkout, R7_RECEIPT_NODE, tmp_path / "receipt.xml")


@pytest.mark.parametrize("fault", ["missing", "changed", "extra"])
def test_r8_retired_successor_protection(tmp_path, fixed, fault):
    root = retirement.r8_checkout(tmp_path, OLD, retirement.R8_BYTES)
    path = "compiler/staqex/runtime/evaluation/when_binding.py"
    target = root / path
    if fault == "missing":
        target.unlink()
    elif fault == "changed":
        target.write_bytes(target.read_bytes() + b"\n")
    else:
        target = target.with_name("unexpected_owner.py")
        target.write_bytes(b"")
    script = """
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
from tests.liss_0606_retirement_support import check_successors
try:
    check_successors(Path.cwd(), Path(sys.argv[1]))
except AssertionError as error:
    print(json.dumps(error.args, default=str))
else:
    print("null")
"""
    output = subprocess.check_output(
        [sys.executable, "-IB", "-c", script, str(fixed)], cwd=root, env=retirement.r8_environment()
    )
    relative = target.relative_to(root).as_posix()
    assert json.loads(output) == [[fault, [relative] if fault == "extra" else relative]]
