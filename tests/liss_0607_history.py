"""Validate the R1 source generation before supplying released evidence."""

from functools import lru_cache
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import subprocess
import tarfile

from tests.liss_0606_retirement_support import RETIRED_PATHS

ROOT = Path(__file__).resolve().parents[1]
BASE = "f10f9dfd719b39cb3eca34fbb1e4c80f413ff488"
PACKAGE = "compiler/staqex"
CHANGED = {
    f"{PACKAGE}/host.py": "0a71c216fa551b376d8cdc3ef0d2b8f8d4074ef73f0f2aa4efbfb2eed3f914e5",
    f"{PACKAGE}/workflow.py": "ddeb743ff93e9764fb23bdbcc2f22981912612d98a7452413c571c85883faead",
    f"{PACKAGE}/runtime/evaluation/execution.py": "ddfa94e6ae6d4750c1612e7310c553eba00c139a971e35d1afccf754e6f10389",
}
ADDED = {
    f"{PACKAGE}/local_iteration.py": "073e404a35d15a4841fd5893f572b2e790fe04c9eb0f9bea53a558858986215c",
    f"{PACKAGE}/local_iteration_checkpoint.py": "445fc9c1cc42320a64ab36840442212710287e90800d90a11befcc2222ccd24c",
    f"{PACKAGE}/local_iteration_sampling.py": "5f9205d2b8abea895b5a38b2c19405f4cbd1348d46c6bc80051003e84b7810fc",
}
TEST_CHANGED = {
    "tests/liss_0591_guard_support.py": "143b08007bf1f87bdcfff75b12b8e76db9ba5d41cd10b5abd636655dbf36df92",
    "tests/test_liss_0583_guard_migration_red.py": "aac2ba492e5654cfb91b79ac7e50a9b912833c32c27c53053c6d2d03f3300226",
    "tests/test_liss_0588_closed_consumers_red.py": "ea63569ec55d15c87953cc5ba7bed7527121c1d397d79d18c486870b8f6f4d9c",
}
TEST_ADDED = frozenset({
    "tests/liss_0607_history.py",
    "tests/test_liss_0607_history_boundary_red.py",
    "tests/test_liss_0607_local_iteration_red.py",
})


@lru_cache(maxsize=None)
def released_bytes(path):
    return subprocess.check_output(["git", "show", f"{BASE}:{path}"], cwd=ROOT)


@lru_cache(maxsize=1)
def _released_package():
    archive = subprocess.check_output(["git", "archive", BASE, PACKAGE], cwd=ROOT)
    with tarfile.open(fileobj=BytesIO(archive)) as tree:
        return {member.name: tree.extractfile(member).read() for member in tree if member.isfile()}


def _inventory(root):
    return {
        path.relative_to(root).as_posix(): path.read_bytes()
        for path in (root / PACKAGE).rglob("*")
        if path.is_file() and "__pycache__" not in path.parts
        and path.suffix not in {".pyc", ".pyo"} and path.name != ".DS_Store"
    }


def _check_paths(root, files, expected):
    retired = (RETIRED_PATHS & files.keys()) | {
        path for path in RETIRED_PATHS
        if (root / path).exists() or (root / path).is_symlink()
    }
    assert not retired, ("retired", min(retired, default=""))
    extra = files.keys() - expected
    absent = expected - files.keys()
    assert not extra, ("unexpected", min(extra, default=""))
    assert not absent, ("missing", min(absent, default=""))


def _check_r1(root, files):
    context = f"{PACKAGE}/runtime/evaluation/context.py"
    for path, expected in (ADDED | CHANGED).items():
        assert path in files, ("missing", path)
        assert not (root / path).is_symlink(), ("changed", path)
        assert sha256(files[path]).hexdigest() == expected, ("changed", path)
    assert files.get(context) == released_bytes(context), ("changed", context)


def has_r1_paths(root):
    return any((Path(root) / path).exists() or (Path(root) / path).is_symlink() for path in ADDED)


def owner_paths(root):
    if not has_r1_paths(root):
        return set()
    root = Path(root)
    related = {path: (root / path).read_bytes() for path in (
        *(ADDED | CHANGED), f"{PACKAGE}/runtime/evaluation/context.py",
    ) if (root / path).is_file()}
    _check_r1(root, related)
    return set(ADDED)


def _validate_complete_r1(root, files):
    baseline = _released_package()
    _check_paths(root, files, baseline.keys() | ADDED.keys())
    _check_r1(root, files)
    for path in baseline.keys() - CHANGED.keys():
        assert not (root / path).is_symlink() and files[path] == baseline[path], ("changed", path)


def project_files(root, files, *, source_root=None):
    """Return exact published evidence from a verified live root or full copy."""
    root = Path(root).resolve()
    if not (files.keys() & ADDED.keys()) and source_root is None:
        baseline = _released_package()
        _check_paths(root, files, baseline.keys())
        for path, data in baseline.items():
            assert not (root / path).is_symlink() and files[path] == data, ("changed", path)
    else:
        if root != ROOT and source_root is None:
            raise AssertionError(("wrong-root", str(root)))
        if source_root is not None:
            source = Path(source_root).resolve()
            assert has_r1_paths(source), ("wrong-root", str(root))
            _validate_complete_r1(source, _inventory(source))
        _validate_complete_r1(root, files)
    return dict(_released_package())


def historical_bytes(root, path, *, source_root=None):
    """Single-file entry with the same root and content checks as the inventory."""
    root = Path(root).resolve()
    return project_files(root, _inventory(root), source_root=source_root)[path]


def project_r1_layer(root, files):
    """Peel this layer while leaving unrelated evidence to inherited guards."""
    if not (files.keys() & ADDED.keys()):
        return
    root = Path(root)
    _check_r1(root, files)
    for path in ADDED:
        del files[path]
    for path in CHANGED:
        files[path] = released_bytes(path)


def prior_source_bytes(root, path, data):
    """Project only approved R1 bytes; an older partial fixture stays itself."""
    if path in CHANGED and has_r1_paths(root):
        owner_paths(root)
        assert sha256(data).hexdigest() == CHANGED[path], ("changed", path)
        return released_bytes(path)
    return data


def prior_test_bytes(path, data):
    if path not in TEST_CHANGED:
        return data
    released = released_bytes(path)
    if data != released:
        assert sha256(data).hexdigest() == TEST_CHANGED[path], ("changed", path)
    return released



def prior_test_paths(paths):
    """Move the exact R1 additions out of the old test inventory."""
    paths = set(paths)
    added = paths & TEST_ADDED
    assert not added or added == TEST_ADDED, "unexpected/missing new test path"
    return paths - added
