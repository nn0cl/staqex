"""R1 source history projection acceptance against the released baseline."""

from hashlib import sha256
from importlib import import_module
from pathlib import Path
import shutil
import subprocess

import pytest

from tests import liss_0591_guard_support as test_history
from tests.liss_0606_retirement_support import RETIRED_PATHS

ROOT = Path(__file__).resolve().parents[1]
BASE = "f10f9dfd719b39cb3eca34fbb1e4c80f413ff488"
PACKAGE = "compiler/staqex"
CHANGED = {
    f"{PACKAGE}/host.py",
    f"{PACKAGE}/workflow.py",
    f"{PACKAGE}/runtime/evaluation/execution.py",
}
ADDED = {
    f"{PACKAGE}/local_iteration.py",
    f"{PACKAGE}/local_iteration_checkpoint.py",
    f"{PACKAGE}/local_iteration_sampling.py",
}
EXECUTION = f"{PACKAGE}/runtime/evaluation/execution.py"
UNCHANGED = f"{PACKAGE}/runtime/evaluation/context.py"
EXTRA = f"{PACKAGE}/unreviewed_r1_module.py"
RETIRED = f"{PACKAGE}/ast_nodes_legacy.py"
TEST_ADDED = {
    "tests/liss_0607_history.py",
    "tests/test_liss_0607_history_boundary_red.py",
    "tests/test_liss_0607_local_iteration_red.py",
}
TEST_CHANGED = {
    "tests/test_liss_0583_guard_migration_red.py",
    "tests/test_liss_0588_closed_consumers_red.py",
}
TEST_EXTRA = "tests/test_liss_0607_unreviewed.py"


def history_adapter():
    """Delay import so an absent implementation is a Red, not a collection error."""
    name = "tests.liss_0607_history"
    try:
        return import_module(name)
    except ModuleNotFoundError as error:
        if error.name != name:
            raise
        pytest.fail("R1 history adapter is missing", pytrace=False)


def checkout_base(tmp_path):
    subprocess.run(["git", "clone", "--shared", "--no-checkout", "-q", str(ROOT),
                    str(tmp_path)], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "checkout", "--quiet", "--detach", BASE],
                   check=True)
    return tmp_path


def files(root):
    return {
        path.relative_to(root).as_posix(): path.read_bytes()
        for path in (root / PACKAGE).rglob("*")
        if path.is_file() and "__pycache__" not in path.parts
        and path.suffix not in {".pyc", ".pyo"} and path.name != ".DS_Store"
    }


@pytest.fixture(scope="module")
def baseline_tree(tmp_path_factory):
    return checkout_base(tmp_path_factory.mktemp("r1-history") / "baseline")


def r1_copy(destination, baseline_tree):
    copy = checkout_base(destination)
    for path in CHANGED | ADDED:
        shutil.copyfile(ROOT / path, copy / path)
    # The approved R1 shape retains the baseline protocol unchanged.
    assert (copy / UNCHANGED).read_bytes() == (baseline_tree / UNCHANGED).read_bytes()
    return copy


def git_bytes(root, path):
    return subprocess.check_output(["git", "show", f"{BASE}:{path}"], cwd=root)


def git_paths(root, prefix):
    output = subprocess.check_output(
        ["git", "ls-tree", "-r", "--name-only", BASE, "--", prefix], cwd=root,
        text=True,
    )
    return set(output.splitlines())


def test_released_checkout_projects_to_itself(baseline_tree):
    evidence = files(baseline_tree)
    expected = {path: git_bytes(baseline_tree, path) for path in git_paths(baseline_tree, PACKAGE)}
    assert evidence == expected
    assert not expected.keys() & (ADDED | RETIRED_PATHS)
    assert history_adapter().project_files(baseline_tree, evidence) == expected
    assert files(baseline_tree) == expected


def test_live_r1_projection_matches_release_without_replacing_live_bytes(baseline_tree):
    before = files(ROOT)
    baseline = files(baseline_tree)
    assert set(before) - set(baseline) == ADDED
    projected = history_adapter().project_files(ROOT, dict(before))
    assert projected == baseline
    assert files(ROOT) == before
    assert before[UNCHANGED] == baseline[UNCHANGED]


@pytest.mark.parametrize("origin", ["correct", "missing", "old"])
def test_complete_copy_requires_explicit_origin(baseline_tree, tmp_path, origin):
    copy = r1_copy(tmp_path / "r1", baseline_tree)
    evidence = files(copy)
    history = history_adapter()
    if origin == "correct":
        assert history.project_files(copy, dict(evidence), source_root=ROOT) == files(baseline_tree)
    else:
        kwargs = {"source_root": baseline_tree} if origin == "old" else {}
        with pytest.raises(AssertionError) as error:
            history.project_files(copy, dict(evidence), **kwargs)
        assert error.value.args == (("wrong-root", str(copy)),)
    assert files(copy) == evidence


@pytest.mark.parametrize(("fault", "path", "reason"), [
    ("extra", EXTRA, "unexpected"),
    ("missing", f"{PACKAGE}/local_iteration_checkpoint.py", "missing"),
    ("changed", f"{PACKAGE}/local_iteration_sampling.py", "changed"),
    ("changed", f"{PACKAGE}/host.py", "changed"),
    ("changed", UNCHANGED, "changed"),
    ("restored", RETIRED, "retired"),
])
def test_r1_projection_rejects_invalid_copy(baseline_tree, tmp_path, fault, path, reason):
    copy = r1_copy(tmp_path / "r1", baseline_tree)
    target = copy / path
    if fault == "missing":
        target.unlink()
    elif fault == "changed":
        target.write_bytes(target.read_bytes() + b"\n# drift\n")
    else:
        assert not target.exists()
        target.write_bytes(b"# unexpected module\n")
    candidate = files(copy)
    with pytest.raises(AssertionError) as error:
        history_adapter().project_files(copy, candidate, source_root=ROOT)
    assert error.value.args == ((reason, path),)
    assert files(copy) == candidate



def test_matching_origin_drift_cannot_authorize_copy(baseline_tree, tmp_path):
    origin = r1_copy(tmp_path / "origin", baseline_tree)
    copy = r1_copy(tmp_path / "copy", baseline_tree)
    file = f"{PACKAGE}/local_iteration_sampling.py"
    history = history_adapter()
    assert history.project_files(copy, files(copy), source_root=origin) == files(baseline_tree)
    for root in (origin, copy):
        target = root / file
        target.write_bytes(target.read_bytes() + b"\n# same drift\n")
    assert files(origin) == files(copy)
    with pytest.raises(AssertionError) as error:
        history.project_files(copy, files(copy), source_root=origin)
    assert error.value.args == (("changed", file),)


@pytest.mark.parametrize("root_kind", ["released", "live", "copy"])
def test_historical_execution_read_matches_fixed_blob(baseline_tree, tmp_path, root_kind):
    root, options = {
        "released": (baseline_tree, {}),
        "live": (ROOT, {}),
        "copy": (tmp_path / "r1", {"source_root": ROOT}),
    }[root_kind]
    if root_kind == "copy":
        r1_copy(root, baseline_tree)
    before = (root / EXECUTION).read_bytes()
    expected = git_bytes(baseline_tree, EXECUTION)
    assert sha256(expected).hexdigest() == "1e109cebe54a0d79e0004121b650a2df29956e40f89f123e675f05ae1589a43e"
    assert history_adapter().historical_bytes(root, EXECUTION, **options) == expected
    assert (root / EXECUTION).read_bytes() == before


@pytest.mark.parametrize("fault", ["changed", "missing", "wrong-root"])
def test_historical_execution_read_rejects_invalid_copy(baseline_tree, tmp_path, fault):
    copy = r1_copy(tmp_path / "r1", baseline_tree)
    target = copy / EXECUTION
    if fault == "missing":
        target.unlink()
    elif fault == "changed":
        target.write_bytes(target.read_bytes() + b"\n# execution drift\n")
    history = history_adapter()
    origin = baseline_tree if fault == "wrong-root" else ROOT
    expected = str(copy) if fault == "wrong-root" else EXECUTION
    with pytest.raises(AssertionError) as error:
        history.historical_bytes(copy, EXECUTION, source_root=origin)
    assert error.value.args == ((fault, expected),)


@pytest.mark.parametrize("variant", ["baseline", "r1", "extra", "missing-original", "missing-r1"])
def test_historical_test_inventory_uses_exact_paths(baseline_tree, monkeypatch, variant):
    released = git_paths(baseline_tree, "tests")
    old = set(test_history.baseline()["test_paths"])
    assert old <= released and not (released & TEST_ADDED)
    valid = released if variant == "baseline" else released | TEST_ADDED
    actual = set(valid)
    if variant == "extra":
        actual |= {TEST_EXTRA}
    elif variant == "missing-original":
        actual -= {min(old)}
    elif variant == "missing-r1":
        actual -= {"tests/test_liss_0607_local_iteration_red.py"}

    command = ["git", "ls-files", "--cached", "--others", "--exclude-standard", "tests"]
    original = subprocess.check_output
    requests = []
    provided = valid

    def inventory(argv, **kwargs):
        if list(argv) == command and kwargs.get("cwd") == ROOT and kwargs.get("text"):
            requests.append(argv)
            return "\n".join(sorted(provided))
        return original(argv, **kwargs)

    monkeypatch.setattr(test_history.subprocess, "check_output", inventory)
    assert test_history.historical_test_paths(sorted(valid)) == sorted(old)
    if variant not in {"baseline", "r1"}:
        provided = actual
        reason = "original test deleted" if variant == "missing-original" else "unexpected/missing new test path"
        with pytest.raises(AssertionError) as error:
            test_history.historical_test_paths(sorted(actual))
        assert error.value.args == (reason,)
    assert requests == [command] * (1 if variant in {"baseline", "r1"} else 2)


@pytest.mark.parametrize("path", sorted(TEST_CHANGED))
def test_changed_test_bytes_preserve_independent_historical_digest(path):
    expected = test_history.baseline()["test_sha256"][path]
    before = (ROOT / path).read_bytes()
    assert sha256(before).hexdigest() != expected
    projected = test_history.historical_test_bytes(ROOT, path)
    assert sha256(projected).hexdigest() == expected
    assert (ROOT / path).read_bytes() == before
