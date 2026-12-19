"""History test observers and isolated rehearsal validation for LISS-0606."""

REQUEST_ENV = "LISS_0606_REHEARSAL_FILE"


class InvalidRehearsal(AssertionError):
    """The supplied checkout identity or declared absence is not authorized."""


class CompletedSelection:
    """Sorted JSON node IDs from B's archived audit_dynamic selection, with duplicates."""

    digest = "c7f8ebdf8c0d5d44db53b6fdc37366c1e2d80f45385524c116e4b1184cb12b4c"

    def __init__(self):
        self.selected = []
        self.excluded = []
        self.passed = {stage: [] for stage in ("setup", "call", "teardown")}

    def pytest_collection_finish(self, session):
        self.selected = [item.nodeid for item in session.items]

    def pytest_deselected(self, items):
        self.excluded.extend(item.nodeid for item in items)

    def pytest_runtest_logreport(self, report):
        if report.passed and not hasattr(report, "wasxfail"):
            self.passed[report.when].append(report.nodeid)

    def verify(self):
        import hashlib
        import json

        assert not self.excluded, self.excluded
        for stage, ids in {"selected": self.selected, **self.passed}.items():
            assert len(ids) == len(set(ids)) == 344, stage
            assert hashlib.sha256(json.dumps(sorted(ids)).encode()).hexdigest() == self.digest, stage


def observe_pipeline(patch, root, base, path, live):
    """Observe Git blob provenance and reject live-file reads during the copy."""
    import builtins
    import io
    from pathlib import Path
    import subprocess

    reads = []
    forbidden = {(directory / path).resolve() for directory in (live, root)}

    def guarded(opener):
        def checked(file, *args, **kwargs):
            if not isinstance(file, int) and Path(file).name == Path(path).name:
                assert Path(file).resolve() not in forbidden, ("live pipeline read", file)
            return opener(file, *args, **kwargs)
        return checked

    original = subprocess.check_output

    def observe(command, *args, **kwargs):
        data = original(command, *args, **kwargs)
        if list(command) == ["git", "show", f"{base}:{path}"]:
            reads.append((Path(kwargs.get("cwd") or ".").resolve(), data))
        return data

    patch.setattr(io, "open", guarded(io.open))
    patch.setattr(builtins, "open", guarded(builtins.open))
    patch.setattr(subprocess, "check_output", observe)
    return reads


def require_invalid(root, fixed, reason, target):
    import pytest
    from tests import liss_0606_retirement_support as support

    with pytest.raises(InvalidRehearsal) as caught:
        support.check_successors(root, fixed)
    assert caught.value.args == (reason, target)


def verify_copy(copy, path, expected, monkeypatch):
    import hashlib
    import pytest
    from tests import test_liss_0584_repair_boundary_red as repair

    from tests.liss_0604_history import historical_bytes

    target = copy / path
    assert target.read_bytes() == expected
    projected = historical_bytes(copy, path)
    assert hashlib.sha256(projected).hexdigest() == repair.boundary()["readonly_sha256"][path]
    monkeypatch.setattr(repair, "ROOT", copy)
    check = repair.test_existing_f05_owner_and_readonly_dependencies_are_preserved
    check()
    changed = expected + b"# drift"
    target.write_bytes(changed)
    with pytest.raises(AssertionError) as drift:
        check()
    assert str(drift.value).splitlines()[0] == path
    assert target.read_bytes() == changed
    target.unlink()
    with pytest.raises(FileNotFoundError) as missing:
        check()
    assert missing.value.filename == str(target)
    assert not target.exists()


# Only the declared, clean child of this snapshot may omit retired modules.
BASE = "5faaec8c52b130a9619ef12736d4cf12027bae82"


def _paths(declared, allowed):
    if not isinstance(declared, list) or not all(isinstance(p, str) for p in declared):
        raise InvalidRehearsal("paths", declared)
    if not declared:
        raise InvalidRehearsal("empty", declared)
    if len(declared) != len(set(declared)):
        raise InvalidRehearsal("duplicate", declared)
    if not set(declared) <= allowed:
        raise InvalidRehearsal("other-file", declared)
    if len(declared) not in (1, len(allowed)):
        raise InvalidRehearsal("pair", declared)
    return set(declared)


def _git(root, *args):
    import subprocess

    try:
        return subprocess.check_output(["git", *args], cwd=root).decode().rstrip("\n")
    except (OSError, subprocess.CalledProcessError) as error:
        raise InvalidRehearsal("git", args) from error


def _check_identity(root, request, allowed):
    from pathlib import Path

    if (request["root"] != str(root) or root == Path(__file__).resolve().parents[1]
            or not (root / ".git").is_dir() or (root / ".git").is_symlink()):
        raise InvalidRehearsal("root", request["root"])
    parent = request["parent"]
    host = Path(__file__).resolve().parents[1]
    if parent != BASE and parent != _git(host, "rev-parse", "HEAD"):
        raise InvalidRehearsal("parent", parent)
    head = _git(root, "rev-parse", "HEAD")
    if request["head"] != head:
        raise InvalidRehearsal("head", request["head"])
    try:
        _git(root, "cat-file", "-e", parent + "^{commit}")
    except InvalidRehearsal as error:
        raise InvalidRehearsal("missing-parent", parent) from error
    if _git(root, "show", "-s", "--format=%P", head) != parent:
        raise InvalidRehearsal("parent", parent)
    original = _git(root, "ls-tree", "-r", BASE, "--", *sorted(allowed))
    if len(original.splitlines()) != 8 or original != _git(root, "ls-tree", "-r", parent, "--", *sorted(allowed)):
        raise InvalidRehearsal("parent", parent)


def _check_delta(root, paths, parent):
    delta = _git(root, "diff", "--no-renames", "--name-status", "-z", parent, "HEAD").split("\0")
    removed = set()
    for kind, name in zip(delta[::2], delta[1::2]):
        if kind != "D":
            raise InvalidRehearsal("other-diff", name)
        removed.add(name)
    if removed != paths:
        return removed
    for path in sorted(paths):
        target = root / path
        if target.is_symlink():
            raise InvalidRehearsal("link", path)
        if target.exists():
            raise InvalidRehearsal("restore", path)
    for args, cause in [
        (("diff", "--name-only", "-z", "HEAD"), "drift"),
        (("diff", "--cached", "--name-only", "-z", "HEAD"), "drift"),
        (("ls-files", "--others", "--exclude-standard", "-z"), "untracked"),
    ]:
        changed = _git(root, *args)
        if changed:
            raise InvalidRehearsal(cause, changed.split("\0")[0])
    return removed


def _read_request():
    import json
    import os
    from pathlib import Path

    receipt = os.environ.get(REQUEST_ENV)
    if receipt is None:
        return None
    try:
        request = json.loads(Path(receipt).read_bytes())
    except (OSError, ValueError) as error:
        raise InvalidRehearsal("receipt", receipt) from error
    if not isinstance(request, dict) or set(request) != {"parent", "head", "root", "paths"}:
        raise InvalidRehearsal("receipt", receipt)
    return request


def _validated_absences(root, request):
    from tests.liss_0606_retirement_support import RETIRED

    allowed = {name.replace(".", "/") + ".py" for name in RETIRED}
    _check_identity(root, request, allowed)
    paths = _paths(request["paths"], allowed)
    removed = _check_delta(root, paths, request["parent"])
    if removed != paths:
        extra = removed - paths - allowed
        if extra:
            raise InvalidRehearsal("other-diff", min(extra))
        raise InvalidRehearsal("paths", request["paths"])
    return paths


def authorized_absences(root):
    """Direct authorization must reject a receipt for any other checkout."""
    from pathlib import Path

    request = _read_request()
    if request is None:
        return set()
    return _validated_absences(Path(root).resolve(), request)


def historical_input(root, path):
    import subprocess
    from pathlib import Path

    root = Path(root)
    target = root / path
    if target.is_symlink():
        raise InvalidRehearsal("link", path)
    # A copied tree owns its bytes, including any deliberate deletions.
    request = _read_request()
    if request is not None and request["root"] == str(root.resolve()):
        if path in _validated_absences(root.resolve(), request):
            return subprocess.check_output(["git", "show", f"{BASE}:{path}"], cwd=root)
    return target.read_bytes()
