"""History test observers and isolated rehearsal validation for LISS-0606."""

REQUEST_ENV = "LISS_0606_REHEARSAL_FILE"
HOST_ENV = "LISS_0606_REHEARSAL_HOST_FILE"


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


def _git_path(root, *args):
    from pathlib import Path

    return Path(_git(root, "rev-parse", "--path-format=absolute", *args)).resolve()


def _host_anchor(root, request):
    """The clone cannot infer its protected host from its own HEAD."""
    import json
    import os
    from pathlib import Path

    location = os.environ.get(HOST_ENV)
    if not location:
        raise InvalidRehearsal("anchor-missing", str(root))
    try:
        source = Path(location).resolve(strict=True)
        if source.is_relative_to(root):
            raise InvalidRehearsal("anchor", location)
        anchor = json.loads(source.read_bytes())
    except (OSError, ValueError) as error:
        raise InvalidRehearsal("anchor", location) from error
    if not isinstance(anchor, dict) or set(anchor) != set(request) | {"host", "common"}:
        raise InvalidRehearsal("anchor", location)
    for key in ("parent", "head", "root", "paths"):
        if anchor[key] != request[key]:
            raise InvalidRehearsal("anchor-" + key, anchor[key])
    if not isinstance(anchor["host"], str):
        raise InvalidRehearsal("anchor-host", anchor["host"])
    host = Path(anchor["host"]).resolve()
    if host == root and anchor["common"] == str(_git_path(root, "--git-common-dir")):
        raise InvalidRehearsal("root", str(root))
    if host == root or str(host) != anchor["host"] or _git_path(host, "--show-toplevel") != host:
        raise InvalidRehearsal("anchor-host", anchor["host"])
    common = _git_path(host, "--git-common-dir")
    if str(common) != anchor["common"]:
        raise InvalidRehearsal("anchor-common", anchor["common"])
    if _git_path(root, "--git-common-dir") == common:
        raise InvalidRehearsal("shared-common", str(root))
    alternates = root / ".git/objects/info/alternates"
    try:
        references = alternates.read_text().splitlines()
    except OSError as error:
        raise InvalidRehearsal("host-objects", str(host)) from error
    if references != [str(_git_path(host, "--git-path", "objects"))]:
        raise InvalidRehearsal("host-objects", str(host))
    if _git(host, "rev-parse", "HEAD") != request["parent"]:
        raise InvalidRehearsal("host-head", request["parent"])
    return host


def _check_identity(root, request, allowed):
    from pathlib import Path

    local = Path(__file__).resolve().parents[1]
    parent = request["parent"]
    if request["root"] != str(root) or not (root / ".git").is_dir() or (root / ".git").is_symlink():
        raise InvalidRehearsal("root", request["root"])
    if parent == BASE:
        # Older, externally inspected fixtures never authorize their own root.
        if root == local:
            raise InvalidRehearsal("root", request["root"])
    else:
        if local != root and parent != _git(local, "rev-parse", "HEAD"):
            raise InvalidRehearsal("parent", parent)
        host = _host_anchor(root, request)
        if local not in (host, root):
            raise InvalidRehearsal("anchor-host", str(host))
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
    from tests.liss_0606_retirement_support import RETIRED_PATHS

    allowed = RETIRED_PATHS
    _check_identity(root, request, allowed)
    paths = _paths(request["paths"], allowed)
    removed = _check_delta(root, paths, request["parent"])
    if removed != paths:
        extra = removed - paths - allowed
        if extra:
            raise InvalidRehearsal("other-diff", min(extra))
        raise InvalidRehearsal("paths", request["paths"])
    return paths


RETIREMENT_FILE = "docs/testing/legacy-retirement.toml"
# Exact version 1 declaration, including the reviewed baseline and sorted paths.
RETIREMENT_DIGEST = "67433ace95ab09116c2954aaf1e658c8a85fe7d79d1d18e318001b6de7c8c411"


def _ordinary_absences(root):
    """A copied marker cannot confer the executing checkout's retirement state."""
    import os
    import subprocess
    from hashlib import sha256
    from pathlib import Path
    from tests.liss_0606_retirement_support import RETIRED_PATHS, check_retired_names

    if root != Path(__file__).resolve().parents[1] or not (root / ".git").exists():
        return set()
    marker = root / RETIREMENT_FILE
    head = _git(root, "ls-tree", "HEAD", "--", RETIREMENT_FILE)
    index = _git(root, "ls-files", "--stage", "--", RETIREMENT_FILE)
    if not (head or index or marker.exists() or marker.is_symlink()):
        return set()

    invalid = InvalidRehearsal("declaration", RETIREMENT_FILE)
    if (os.environ.get(HOST_ENV) is not None or _git_path(root, "--show-toplevel") != root
            or not marker.is_file() or marker.is_symlink() or marker.resolve() != marker):
        raise invalid
    data = marker.read_bytes()
    if sha256(data).hexdigest() != RETIREMENT_DIGEST:
        raise invalid
    blob = subprocess.check_output(["git", "hash-object", "--stdin"], input=data, cwd=root).decode().strip()
    if head != f"100644 blob {blob}\t{RETIREMENT_FILE}" or index != f"100644 {blob} 0\t{RETIREMENT_FILE}":
        raise invalid
    check_retired_names(root)
    return set(RETIRED_PATHS)


def authorized_absences(root):
    """Direct authorization must reject a receipt for any other checkout."""
    from pathlib import Path

    request = _read_request()
    if request is None:
        return _ordinary_absences(Path(root).resolve())
    return _validated_absences(Path(root).resolve(), request)


def source_absences(root):
    """Only the declared source may supply historical package inputs."""
    from pathlib import Path

    request = _read_request()
    root = Path(root).resolve()
    if request is None:
        return _ordinary_absences(root)
    if request["root"] != str(root):
        return set()
    return _validated_absences(root, request)


def _prior_o09_test(data):
    """Invert only the two reviewed edits in the O09 copy setup."""
    from hashlib import sha256

    if sha256(data).hexdigest() != "d4cd5053e90c0da820e82e7bbba610b83787aebb12103dca945fa76189da1bdb":
        return data
    imports = b"""    from tests import liss_0604_ast_support as model
    from tests.liss_0606_history import historical_input, source_absences

"""
    setup = b"""            source = guard.ROOT / path
            assert not source.is_symlink(), path
            if path == model.LEGACY and path in source_absences(guard.ROOT):
                # The copied model needs its shim. The inherited reader projects the original.
                original = model.historical_ast(guard.ROOT)
                assert hashlib.sha256(original).hexdigest() == evidence["readonly_sha256"][path]
                target.write_bytes(historical_input(guard.ROOT, path))
            else:
                shutil.copyfile(source, target)
"""
    assert data.count(imports) == data.count(setup) == 1
    prior = data.replace(imports, b"", 1).replace(
        setup, b"            shutil.copyfile(guard.ROOT / path, target)\n", 1
    )
    assert sha256(prior).hexdigest() == "7c7f57a747b7d93a6ae15e2269a905c85f5bedf6953d167c6b6414ac8403026f"
    return prior


def prior_operator_test(path, data):
    """Undo the approved O07 or O09 edits for historical consumers."""
    from hashlib import sha256

    if path == "tests/test_liss_0590_operator_guard_migration_red.py":
        return _prior_o09_test(data)
    if path != "tests/test_liss_0590_operator_ownership_red.py":
        return data
    if sha256(data).hexdigest() != "a3032b987da422886bb36251208189590473eb84e5c617bd78afac7c1440b3f6":
        return data
    edits = (
        (b"from tests.liss_0606_history import source_absences\n", b"\n"),
        (b'assert set(evidence["production_paths"]) - source_absences(guard.ROOT) <= paths',
         b'assert set(evidence["production_paths"]) <= paths'),
    )
    for current, prior in edits:
        assert data.count(current) == 1, path
        data = data.replace(current, prior, 1)
    assert sha256(data).hexdigest() == "d431ff7a1a9a56777a16f227403a79edeb9ca51920275a77af817eb505bd4a56"
    return data


def historical_input(root, path):
    import subprocess
    from pathlib import Path

    root = Path(root)
    target = root / path
    if target.is_symlink():
        raise InvalidRehearsal("link", path)
    # A copied tree owns its bytes, including any deliberate deletions.
    # Ordinary files require no historical authority. Never substitute for a
    # missing non-legacy path, even inside a verified rehearsal.
    from tests.liss_0606_retirement_support import RETIRED_PATHS

    if path not in RETIRED_PATHS:
        return prior_operator_test(path, target.read_bytes())
    if path in source_absences(root):
        return subprocess.check_output(["git", "show", f"{BASE}:{path}"], cwd=root)
    return target.read_bytes()
