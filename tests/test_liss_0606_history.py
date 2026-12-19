"""H01–H12. Exercise actual history readers without removing checkout files."""

import ast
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


def test_h05_h06_h07_predecessor_inventory_matches_intact(rehearsal, fixed, tmp_path, monkeypatch):
    from tests import liss_0596_guard_support as residual

    root, record = rehearsal
    expected = residual.assert_successor_inventory(fixed)
    assert expected
    declare(monkeypatch, tmp_path, record)
    try:
        actual = residual.assert_successor_inventory(root)
    except FileNotFoundError as error:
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
