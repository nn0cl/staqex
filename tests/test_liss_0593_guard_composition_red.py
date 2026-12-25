"""F07–F10: real guard readers on distinct raw roots; no proposed runtime import."""

import ast
import hashlib
import importlib
from pathlib import Path
import shutil
import subprocess
import sys
import types

import pytest

from tests import liss_0593_guard_support as guard


def make_shape(directory, shape):
    sources = ({path: guard.evidence(path) for path in guard.SOURCES}
               if shape == "pre" else guard.expected_sources())
    for path, data in sources.items():
        target = directory / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    assert guard.source_shape(directory) == shape
    return directory


def carrier_module(number, proposed):
    path = guard.CARRIERS[number]
    if proposed:
        raw = guard.carrier_after(path)
        if number == 1:
            raw = g_liss0596_support(g_liss0595_support(raw))
    else:
        raw = (guard.ROOT / path).read_bytes()
    module = types.ModuleType("staged_test_carrier_" + str(number))
    module.__file__ = str(guard.ROOT / path)
    # Only proposed TEST plumbing executes; proposed production stays raw data.
    exec(compile(raw, module.__file__, "exec"), module.__dict__)
    if number == 1 and proposed:
        prior_carrier_after = module.carrier_after
        module.carrier_after = lambda candidate: guard.evidence(candidate) if candidate == guard.CARRIERS[0] else prior_carrier_after(candidate)
    return module


@pytest.mark.parametrize("path", guard.SOURCES)
@pytest.mark.parametrize("reader", [0, 1], ids=["0590", "0591"])
def test_f09_actual_unmodified_reader_accepts_future_shape(tmp_path, reader, path):
    root = make_shape(tmp_path / "post", "post")
    actual = importlib.import_module("tests.liss_0590_guard_support" if reader == 0 else "tests.liss_0591_guard_support")
    assert actual.readonly_bytes(root, path) == guard.evidence(path), "carrier integration intentionally pending test acceptance"


@pytest.mark.parametrize("shape", ["pre", "post"])
@pytest.mark.parametrize("reader", [0, 1], ids=["0590", "0591"])
@pytest.mark.parametrize("path", guard.SOURCES)
def test_f07_f09_proposed_real_readers_accept_each_intact_shape(tmp_path, shape, reader, path):
    root = make_shape(tmp_path / shape, shape)
    carrier = carrier_module(reader, True)
    assert carrier.readonly_bytes(root, path) == guard.evidence(path)
    assert guard.source_shape(root) == shape


MUTATIONS = ("missing", "crlf", "mixed-newline", "comment", "body", "order", "wiring", "duplicate", "extra-import")


def mutate(path, mutation):
    raw = path.read_bytes()
    if mutation == "missing":
        path.unlink()
        return
    if mutation == "crlf":
        raw = raw.replace(b"\n", b"\r\n")
    elif mutation == "mixed-newline":
        raw = raw.replace(b"\n", b"\r\n", 1)
    elif mutation == "comment":
        raw += b"\n# unauthorized bytes\n"
    elif mutation == "body":
        assert b"return " in raw
        raw = raw.replace(b"return ", b"raise ", 1)
    elif mutation == "order":
        lines = raw.splitlines(keepends=True)
        lines[0], lines[1] = lines[1], lines[0]
        raw = b"".join(lines)
    elif mutation == "wiring":
        name = b"semantic_fingerprint" if b"semantic_fingerprint" in raw else b"build_inspection"
        raw = raw.replace(name, name + b"_wrong", 1)
    elif mutation == "duplicate":
        raw += raw.splitlines(keepends=True)[0]
    else:
        assert mutation == "extra-import"
        raw += b"\nimport os\n"
    path.write_bytes(raw)


@pytest.mark.parametrize("shape", ["pre", "post"])
@pytest.mark.parametrize("reader", [0, 1], ids=["0590", "0591"])
@pytest.mark.parametrize("path", guard.SOURCES)
@pytest.mark.parametrize("mutation", MUTATIONS)
def test_f07_f09_each_real_reader_rejects_source_mutations(tmp_path, shape, reader, path, mutation):
    root = make_shape(tmp_path / shape, shape)
    carrier = carrier_module(reader, True)
    assert carrier.readonly_bytes(root, path) == guard.evidence(path)
    mutate(root / path, mutation)
    with pytest.raises((AssertionError, OSError)):
        carrier.readonly_bytes(root, path)


@pytest.mark.parametrize("shape", ["pre", "post"])
@pytest.mark.parametrize("reader", [0, 1], ids=["0590", "0591"])
def test_f07_complete_shape_requires_real_siblings_too(tmp_path, shape, reader):
    root = make_shape(tmp_path / shape, shape)
    carrier = carrier_module(reader, True)
    assert carrier.readonly_bytes(root, guard.FINGERPRINT) == guard.evidence(guard.FINGERPRINT)
    (root / guard.BUILDER).unlink()
    with pytest.raises(OSError):
        carrier.readonly_bytes(root, guard.FINGERPRINT)


def test_f09_pre_and_post_are_not_labels_for_the_same_shape(tmp_path):
    pre, post = make_shape(tmp_path / "pre", "pre"), make_shape(tmp_path / "post", "post")
    for path in guard.SOURCES:
        assert (pre / path).read_bytes() != (post / path).read_bytes()
        assert guard.readonly_bytes(pre, path) == guard.readonly_bytes(post, path)
    legacy = ast.parse((post / guard.LEGACY).read_bytes())
    assert not ({n.name for n in legacy.body if isinstance(n, ast.FunctionDef)} & set(guard.FUNCTIONS))
    for name, path in guard.FUNCTIONS.items():
        assert guard.definition((post / path).read_bytes(), name) == guard.definition(guard.evidence(guard.LEGACY), name)


@pytest.mark.parametrize("path", guard.CARRIERS)
@pytest.mark.parametrize("proposed", [False, True], ids=["original", "composed"])
def test_f07_f09_carrier_inverse_retains_only_exact_approved_substitutions(tmp_path, path, proposed):
    target = tmp_path / path
    target.parent.mkdir(parents=True, exist_ok=True)
    data = guard.carrier_after(path) if proposed else guard.evidence(path)
    target.write_bytes(data)
    assert guard.historical_carrier_bytes(tmp_path, path, data) == guard.evidence(path)
    changed = data + b"\n# unrelated carrier mutation\n"
    target.write_bytes(changed)
    with pytest.raises(AssertionError):
        guard.historical_carrier_bytes(tmp_path, path, changed)
    target.unlink()
    with pytest.raises(OSError):
        guard.historical_carrier_bytes(tmp_path, path, data)


def closure_root(directory):
    for path in (guard.CARRIERS[1], "tests/liss_0593_guard_support.py"):
        target = directory / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(guard.carrier_after(path) if path == guard.CARRIERS[1] else (guard.ROOT / path).read_bytes())
    guard.assert_inverse_closure(directory)
    return directory


def test_f08_exact_pure_closure_preserves_no_production_execution(tmp_path):
    guard.assert_inverse_closure(closure_root(tmp_path))


@pytest.mark.parametrize("path", [guard.CARRIERS[1], "tests/liss_0593_guard_support.py"])
@pytest.mark.parametrize("addition", [
    b"\nfrom compiler.staqex import pipeline\n", b"\nfrom tests import canonical_execution\n",
    b"\nexec('pass')\n", b"\n__import__('compiler.staqex')\n",
    b"\ncompile('pass', 'x', 'exec')\n", b"\nfrom . import other\n",
])
def test_f08_no_transitive_project_import_or_dynamic_execution_escape(tmp_path, path, addition):
    root = closure_root(tmp_path)
    target = root / path
    target.write_bytes(target.read_bytes() + addition)
    with pytest.raises(AssertionError):
        guard.assert_inverse_closure(root)


def full_guard_root(destination, shape):
    """Real local file/Git inventory; never import proposed production files."""
    paths = subprocess.check_output(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "compiler", "tests"],
        cwd=guard.ROOT, text=True,
    ).splitlines()
    from tests.liss_0606_history import authorized_absences, historical_input
    from tests import liss_0607_history as iteration

    # This complete historical fixture includes compiler and tests only.
    paths = [path for path in paths if path not in iteration.TEST_ADDED
             and path not in iteration.ADDED]
    paths.extend(sorted(authorized_absences(guard.ROOT)))
    for relative in paths:
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        data = historical_input(guard.ROOT, relative)
        data = iteration.prior_source_bytes(guard.ROOT, relative, data)
        target.write_bytes(iteration.prior_test_bytes(relative, data))
    make_shape(destination, shape)
    for path in guard.CARRIERS:
        carrier = guard.carrier_after(path)
        if path == guard.CARRIERS[1]:
            carrier = g_liss0596_support(g_liss0595_support(carrier))
        (destination / path).write_bytes(carrier)
    subprocess.run(["git", "init", "-q", str(destination)], check=True, capture_output=True)
    subprocess.run(["git", "add", "compiler", "tests"], cwd=destination, check=True, capture_output=True)
    return destination


@pytest.mark.parametrize("shape", ["pre", "post"])
def test_f09_real_frozen_loops_and_0592_test_cohort_on_copied_roots(tmp_path, monkeypatch, shape):
    root = full_guard_root(tmp_path / shape, shape)
    # Initialize real consumer globals before temporary module substitution;
    # selection order must not leak staged modules into later tests.
    old90 = importlib.import_module("tests.test_liss_0590_operator_ownership_red")
    old92 = importlib.import_module("tests.test_liss_0592_boundary_red")
    repair = importlib.import_module("tests.liss_0592_guard_support")
    stage90, stage91, stage_ownership = (carrier_module(i, True) for i in range(3))
    for stage, number in ((stage90, "0590"), (stage91, "0591")):
        stage.ROOT = root
        stage.FIXTURES = root / ("tests/fixtures/liss_" + number)
    tests_package = importlib.import_module("tests")
    for name, stage in (("liss_0590_guard_support", stage90), ("liss_0591_guard_support", stage91)):
        monkeypatch.setitem(sys.modules, "tests." + name, stage)
        monkeypatch.setattr(tests_package, name, stage)
    monkeypatch.setattr(old90, "guard", stage90)
    monkeypatch.setattr(old92, "primary", stage91)
    monkeypatch.setattr(repair, "ROOT", root)
    stage_ownership.guard = stage91
    old90.test_o07_original_facade_bytes_and_other_production_are_preserved()
    stage_ownership.test_p10_unrelated_production_and_all_six_carriers_keep_frozen_bytes()
    stage_ownership.test_b06_pure_inverse_has_no_project_import_or_executable_proposal()
    old92.test_r06_original_parser_and_other_production_are_frozen()
    old92.test_r06_only_two_reviewed_carrier_substitutions_and_old_tests_unchanged()
    # Negative controls exercise the real loops after their intact positives.
    unrelated = root / "compiler/staqex/unitarity_check.py"
    raw = unrelated.read_bytes()
    unrelated.write_bytes(raw + b"\n# forbidden unrelated source\n")
    for check in (old90.test_o07_original_facade_bytes_and_other_production_are_preserved,
                  stage_ownership.test_p10_unrelated_production_and_all_six_carriers_keep_frozen_bytes,
                  old92.test_r06_original_parser_and_other_production_are_frozen):
        with pytest.raises(AssertionError):
            check()
    unrelated.write_bytes(raw)
    old_test = root / "tests/test_liss_0548_scientific_semantic_ir_red.py"
    old_test.write_bytes(old_test.read_bytes() + b"\n# forbidden old-test mutation\n")
    with pytest.raises(AssertionError):
        old92.test_r06_only_two_reviewed_carrier_substitutions_and_old_tests_unchanged()


def test_f06_evidence_is_actual_baseline_git_not_self_generated_hashes():
    for path in (*guard.SOURCES, *guard.CARRIERS):
        original = subprocess.check_output(["git", "show", guard.baseline()["base"] + ":" + path], cwd=guard.ROOT)
        assert original == guard.evidence(path)
    for filename, digest in guard.baseline()["evidence_sha256"].items():
        assert hashlib.sha256((guard.FIXTURES / filename).read_bytes()).hexdigest() == digest


# G01–G09: supplement TEST data only. Live helper/caller repair is Green work.
STALE_PRIMARY_SHA = "ceb6de3592e42f3fa9cca29157d58ee65fe3840f6da9798debf5bf64336fd489"
SEMANTIC_TESTS = {
    "tests/liss_0593_guard_support.py", "tests/test_liss_0593_pure_families_red.py",
    "tests/test_liss_0593_guard_composition_red.py",
}
SEMANTIC_FIXTURES = {"tests/fixtures/liss_0593/" + name for name in (
    "baseline.json", "source-legacy.txt", "source-fingerprint.txt",
    "source-builder.txt", "carrier-0.txt", "carrier-1.txt", "carrier-2.txt")}
SEMANTIC_PATHS = tuple(sorted(SEMANTIC_TESTS | SEMANTIC_FIXTURES))
FOLLOW_ON_TEST_PATH = "tests/test_liss_0594_unitarity_family_red.py"
_REAL_CHECK_OUTPUT = subprocess.check_output


def g_assert_follow_on_inventory(primary, root, shape):
    assert guard.source_shape(root) == shape
    assert (root / FOLLOW_ON_TEST_PATH).is_file()
    actual = _REAL_CHECK_OUTPUT(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "tests"],
        cwd=root,
        text=True,
    ).splitlines()
    assert FOLLOW_ON_TEST_PATH in actual
    assert set(primary.historical_test_paths(actual)) == set(
        primary.baseline()["test_paths"]
    )


CONTEXT_MESSAGE = "unapproved carrier change"
DEFAULT_MESSAGE = "unauthorized carrier edit"
CONTEXT_CALL = b"    data = historical_carrier_bytes(directory, path, data, rejection_message='unapproved carrier change')\n"
CONSTANT_IMPORT = b"from tests.liss_0593_guard_support import NEW_TESTS as _semantic_tests, NEW_FIXTURES as _semantic_fixtures\n"
CONSTANT_UNIONS = b"NEW_TESTS = NEW_TESTS | _semantic_tests\nNEW_FIXTURES = NEW_FIXTURES | _semantic_fixtures\n\n\n"
CONTEXT_FUNCTION = b'''def historical_carrier_bytes(directory, path, data, *, rejection_message="unauthorized carrier edit"):
    assert (Path(directory) / path).read_bytes() == data, "requested carrier missing/changed"
    if (
        path in LISS_0596_CARRIER_SHA256
        and (sha(data) == LISS_0596_CARRIER_SHA256[path]
             or (path in {"tests/test_liss_0590_operator_ownership_red.py",
                          "tests/test_liss_0592_boundary_red.py"}
                 and sha(data) == LISS_0596_LIVE_CARRIER_SHA256[path]))
    ):
        if path == "tests/test_liss_0592_boundary_red.py" and sha(data) == LISS_0596_CARRIER_SHA256[path]:
            return data
        if path in CARRIERS:
            return evidence(path)
        from tests.liss_0591_guard_support import carrier_after as predecessor_carrier_after
        return predecessor_carrier_after(path)
    if path in CARRIERS:
        original = evidence(path)
        assert data in (original, carrier_after(path)), rejection_message
        return original
    return data
'''


def g_original_additions():
    source = ast.parse(guard.evidence(guard.CARRIERS[1]))
    node = next(n for n in source.body if isinstance(n, ast.Assign) and any(
        isinstance(t, ast.Name) and t.id == "NEW_TESTS" for t in n.targets))
    tests = ast.literal_eval(node.value)
    fixtures = {"tests/fixtures/liss_0591/" + name for name in (
        "baseline.json", "original-primary.txt", "original-operators.txt",
        *("carrier-%d.txt" % i for i in range(6)), "behavior.json")}
    assert len(tests) == 6 and len(fixtures) == 10
    return tests, fixtures


def g_stale_primary():
    """Reconstruct V1 from immutable bytes, not the current V2 generator."""
    data = guard.evidence(guard.CARRIERS[1])
    dispatch = ("    if path in " + repr(guard.SOURCES) + ":\n"
                "        from tests.liss_0593_guard_support import readonly_bytes as semantic_bytes\n"
                "        return semantic_bytes(directory, path)\n").encode()
    changes = (
        (b"def readonly_bytes(directory, path):\n", b"def readonly_bytes(directory, path):\n" + dispatch),
        (b"    data = (Path(directory) / path).read_bytes()\n",
         b"    data = (Path(directory) / path).read_bytes()\n    from tests.liss_0593_guard_support import historical_carrier_bytes\n    data = historical_carrier_bytes(directory, path, data)\n"),
        (b"    assert actual - old == NEW_TESTS | NEW_FIXTURES,",
         b"    from tests.liss_0593_guard_support import new_test_paths\n    assert actual - old == NEW_TESTS | NEW_FIXTURES | new_test_paths(),"),
        (b"        assert (Path(directory) / path).read_bytes() == carrier_after(path), path",
         b"        from tests.liss_0593_guard_support import historical_carrier_bytes\n        assert historical_carrier_bytes(directory, path, (Path(directory) / path).read_bytes()) == carrier_after(path), path"),
    )
    for original, replacement in changes:
        data = guard.replace_once(data, original, replacement)
    assert guard.sha(data) == STALE_PRIMARY_SHA
    return data


def g_liss0595_support(data, *, evidence_root=None):
    """Compose the exact Unitarity projection delta over the repaired 0593 carrier."""
    data = guard.replace_once(data, b"import copy\n", b"")
    root_anchor = b"ROOT = Path(__file__).resolve().parents[1]\n"
    evidence_root_source = (
        b"SOURCE_EVIDENCE_ROOT = ROOT\n" if evidence_root is None
        else b"SOURCE_EVIDENCE_ROOT = Path(" + repr(str(evidence_root)).encode() + b")\n"
    )
    data = guard.replace_once(data, root_anchor, root_anchor + evidence_root_source)
    anchor = b'CONTEXT = "compiler/staqex/parsing/operator_context.py"\n'
    constants = b'''UNITARITY_FACADE = "compiler/staqex/unitarity_check.py"
UNITARITY_SUCCESSORS = {
    "compiler/staqex/unitarity_ast.py": "21c64e253974e7a6654b340fa47eb7d1b0505ba9388796f5874311d2c2a88476",
    "compiler/staqex/unitarity_closed.py": "35c760036dd633887404b57fc3a363bfb211a93c3c263f58dc2f1625b760e927",
    "compiler/staqex/unitarity_expression.py": "9da5269596155f334cefd4641d491eebbebe43cd681c2bda9cd9173c89c998d6",
    "compiler/staqex/unitarity_lineage.py": "07007ed7709482254859067826d07fb6ddb6a6e9875d4b02245535a03273b9df",
    "compiler/staqex/unitarity_operators.py": "06d86fee8520d344636db717cae9fcde20cef79ed1ef6b51f5230e5cd5ce600a",
    "compiler/staqex/unitarity_transparency.py": "88856953ceb5013244fe8ab1ba9e2ae79034ac1ca64ad652fc967503150c6359",
}
UNITARITY_SOURCE_PATHS = {UNITARITY_FACADE, *UNITARITY_SUCCESSORS}
UNITARITY_FACADE_SHA256 = "aa81cb2059c4637cda4b4b586bcbb27deb85a8608b8b35a0ae8413d3fcf48102"
'''
    data = guard.replace_once(data, anchor, anchor + constants)
    reader_anchor = b"def readonly_bytes(directory, path):\n"
    reader_addition = b'''    path = str(path)
    if path == UNITARITY_FACADE:
        return historical_unitarity_facade_bytes(directory)
    if path in UNITARITY_SUCCESSORS:
        assert unitarity_source_shape(directory) == "post", "successor source missing"
        return (Path(directory) / path).read_bytes()
'''
    data = guard.replace_once(data, reader_anchor, reader_anchor + reader_addition)
    functions_anchor = b"def parser_context_paths(directory):\n"
    functions = b'''def unitarity_source_shape(directory):
    """Validate the exact original or reviewed split source tree from real files."""
    directory = Path(directory)
    facade = directory / UNITARITY_FACADE
    assert facade.is_file(), "unitarity facade missing"
    source_files = {
        path.relative_to(directory).as_posix()
        for path in (directory / "compiler/staqex").glob("unitarity_*.py")
    }
    original_hash = baseline()["readonly_sha256"][UNITARITY_FACADE]
    facade_hash = sha(facade.read_bytes())
    if source_files == {UNITARITY_FACADE} and facade_hash == original_hash:
        return "pre"

    assert source_files == UNITARITY_SOURCE_PATHS, "unauthorized/mixed unitarity source paths"
    for relative, expected in UNITARITY_SUCCESSORS.items():
        source = directory / relative
        assert source.is_file(), f"unitarity successor missing: {relative}"
        assert sha(source.read_bytes()) == expected, f"unapproved unitarity successor bytes: {relative}"
    assert facade_hash == UNITARITY_FACADE_SHA256, "unapproved unitarity facade bytes"
    return "post"


def unitarity_source_paths(directory):
    """Return only added successor modules; the historical facade stays frozen."""
    if unitarity_source_shape(directory) == "pre":
        return set()
    return set(UNITARITY_SUCCESSORS)


def historical_unitarity_facade_bytes(directory):
    """Project the exact old facade bytes while validating the live source shape."""
    directory = Path(directory)
    shape = unitarity_source_shape(directory)
    current = (directory / UNITARITY_FACADE).read_bytes()
    if shape == "pre":
        return current
    original = subprocess.check_output(
        ["git", "show", f"{baseline()['base']}:{UNITARITY_FACADE}"],
        cwd=SOURCE_EVIDENCE_ROOT,
    )
    assert sha(original) == baseline()["readonly_sha256"][UNITARITY_FACADE], "historical unitarity evidence changed"
    return original


'''
    data = guard.replace_once(data, functions_anchor, functions + functions_anchor)
    old_inventory = b'''    paths = set(paths)
    assert paths - parser_context_paths(directory) == set(baseline()["production_paths"]), "unexpected production path"
    return paths - parser_context_paths(directory)
'''
    new_inventory = b'''    paths = set(paths)
    parser_context = parser_context_paths(directory)
    successors = set(UNITARITY_SUCCESSORS) & paths
    if successors:
        assert successors == set(UNITARITY_SUCCESSORS), "missing unitarity successor path"
        assert unitarity_source_shape(directory) == "post"
    expected = set(baseline()["production_paths"]) | successors
    assert paths - parser_context == expected, "unexpected production path"
    # Keep the predecessor API's historical inventory as its return value;
    # the successor paths are validated here and exposed separately.
    return set(baseline()["production_paths"])
'''
    if old_inventory in data:
        data = guard.replace_once(data, old_inventory, new_inventory)
    else:
        # The accepted LISS-0596 class-body correction already projects the
        # complete residual and mixin inventories in this carrier layer.
        assert b"class_body_successors" in data and b"residual_successors" in data
    old_consumer_inventory = (
        b'text = replace_once(text, "import importlib\\n", "import importlib\\n'
        b'from tests.liss_0591_guard_support import parser_context_paths\\n")\n'
        b'        text = replace_once(text, "<= {guard.CONTEXT}", "<= {guard.CONTEXT} | parser_context_paths(guard.ROOT)")\n'
    )
    new_consumer_inventory = (
        b'text = replace_once(text, "import importlib\\n", "import importlib\\n'
        b'from tests.liss_0591_guard_support import parser_context_paths, unitarity_source_paths\\n")\n'
        b'        text = replace_once(text, "<= {guard.CONTEXT}", "<= {guard.CONTEXT} | parser_context_paths(guard.ROOT) | unitarity_source_paths(guard.ROOT)")\n'
    )
    data = guard.replace_once(data, old_consumer_inventory, new_consumer_inventory)
    copy_anchor = b'''        if source.is_file() and not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(source.read_bytes())
'''
    copy_addition = b'''        if source.is_file() and not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(source.read_bytes())
    destination = Path(destination)
    facade = destination / UNITARITY_FACADE
    source_files = {
        path.relative_to(destination).as_posix()
        for path in (destination / "compiler/staqex").glob("unitarity_*.py")
    }
    successors = set(UNITARITY_SUCCESSORS)
    if not facade.is_file():
        assert not source_files, "orphan unitarity sources without facade"
        return

    facade_sha = sha(facade.read_bytes())
    original_sha = baseline()["readonly_sha256"][UNITARITY_FACADE]
    if facade_sha == original_sha:
        assert source_files == {UNITARITY_FACADE}, "mixed pre-split unitarity source shape"
        return

    assert facade_sha == UNITARITY_FACADE_SHA256, "unapproved unitarity facade bytes"
    assert source_files <= UNITARITY_SOURCE_PATHS, "unauthorized unitarity source path"
    for relative in source_files & successors:
        assert sha((destination / relative).read_bytes()) == UNITARITY_SUCCESSORS[relative], (
            f"unapproved copied unitarity source: {relative}"
        )
    for relative, expected in UNITARITY_SUCCESSORS.items():
        source = SOURCE_EVIDENCE_ROOT / relative
        target = destination / relative
        assert sha(source.read_bytes()) == expected, f"unapproved unitarity source: {relative}"
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(source.read_bytes())
        assert sha(target.read_bytes()) == expected, f"unapproved copied unitarity source: {relative}"
    assert unitarity_source_shape(destination) == "post"
'''
    return guard.replace_once(data, copy_anchor, copy_addition)


def g_liss0596_support(data):
    """Layer the reviewed residual-source reader projection over 0595 bytes."""
    from tests.liss_0596_guard_support import successor_support_carrier
    return successor_support_carrier(guard.CARRIERS[1], data)


def g_repaired_carriers():
    data = g_stale_primary()
    data = guard.replace_once(data, b"import ast\n", b"import ast\n" + CONSTANT_IMPORT)
    data = guard.replace_once(data, b"def sha(data):\n", CONSTANT_UNIONS + b"def sha(data):\n")
    data = guard.replace_once(data, b"    data = historical_carrier_bytes(directory, path, data)\n", CONTEXT_CALL)
    return {p: data if p == guard.CARRIERS[1] else guard.carrier_after(p) for p in guard.CARRIERS}


def g_proposed_helper(carriers):
    """Pure temporary TEST module; static raw carrier data has no project callback."""
    raw = (guard.ROOT / "tests/liss_0593_guard_support.py").read_bytes()
    generator = ("def carrier_after(path):\n    return " + repr(carriers) + "[path]\n").encode()
    raw = guard.replace_once(raw, guard.definition(raw, "carrier_after"), generator)
    return guard.replace_once(raw, guard.definition(raw, "historical_carrier_bytes"), CONTEXT_FUNCTION)


def g_load(raw, path, root):
    module = types.ModuleType("supplement_" + Path(path).stem)
    module.__file__ = str(root / path)
    exec(compile(raw, module.__file__, "exec"), module.__dict__)
    return module


def g_stage(root, monkeypatch, shape="post", full=False):
    importlib.import_module("tests.liss_0591_guard_support")
    if full:
        full_guard_root(root, shape)
        # The staged helper predates the three LISS-0604 test projections.
        from tests import liss_0604_history as history
        for path in history.TESTS:
            data = history.historical_bytes(root, path)
            assert data == history.original(path), path
            (root / path).write_bytes(data)
    else:
        from tests import liss_0607_history as iteration

        paths = {*guard.NEW_TESTS, *guard.NEW_FIXTURES}
        paths.add(FOLLOW_ON_TEST_PATH)
        from tests.liss_0596_guard_support import NEW_TESTS as liss0596_tests, NEW_FIXTURES as liss0596_fixtures
        paths.update(liss0596_tests | liss0596_fixtures)
        paths.update(str(p.relative_to(guard.ROOT)) for p in (guard.ROOT / "tests/fixtures/liss_0591").iterdir() if p.is_file())
        for path in paths:
            target = root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(iteration.prior_test_bytes(path, (guard.ROOT / path).read_bytes()))
        # J03: the staged helpers load the R1 history layer and its one dependency.
        for name in ("tests/liss_0607_history.py", "tests/liss_0606_retirement_support.py"):
            shutil.copyfile(guard.ROOT / name, root / name)
        make_shape(root, shape)
    carriers = g_repaired_carriers()
    carriers[guard.CARRIERS[0]] = guard.carrier_after(guard.CARRIERS[0])
    # The copied-root consumer stage must include the same exact 0595 helper
    # delta as the direct F09 carrier stage above.
    carriers[guard.CARRIERS[1]] = g_liss0596_support(
        g_liss0595_support(carriers[guard.CARRIERS[1]], evidence_root=guard.ROOT)
    )
    helper_path = "tests/liss_0593_guard_support.py"
    helper_raw = g_proposed_helper(carriers)
    (root / helper_path).write_bytes(helper_raw)
    for path, raw in carriers.items():
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
    helper = g_load(helper_raw, helper_path, root)
    package = importlib.import_module("tests")
    monkeypatch.setitem(sys.modules, "tests.liss_0593_guard_support", helper)
    monkeypatch.setattr(package, "liss_0593_guard_support", helper)
    primary = g_load(carriers[guard.CARRIERS[1]], guard.CARRIERS[1], root)
    prior_carrier_after = primary.carrier_after
    primary.carrier_after = lambda path: guard.evidence(path) if path == guard.CARRIERS[0] else prior_carrier_after(path)
    monkeypatch.setitem(sys.modules, "tests.liss_0591_guard_support", primary)
    monkeypatch.setattr(package, "liss_0591_guard_support", primary)
    return helper, primary


def g_listing(primary, monkeypatch):
    tests, fixtures = g_original_additions()
    old = set(primary.baseline()["test_paths"])
    from tests.liss_0596_guard_support import NEW_TESTS as liss0596_tests, NEW_FIXTURES as liss0596_fixtures
    actual = old | tests | fixtures | set(SEMANTIC_PATHS) | {FOLLOW_ON_TEST_PATH} | liss0596_tests | liss0596_fixtures
    assert (primary.ROOT / FOLLOW_ON_TEST_PATH).is_file()
    monkeypatch.setattr(primary.subprocess, "check_output", lambda *args, **kwargs: "\n".join(sorted(actual)) + "\n")
    assert set(primary.historical_test_paths(sorted(actual))) == old
    return old, actual


def g_follow_on_listing(primary, monkeypatch):
    old, actual = g_listing(primary, monkeypatch)
    assert FOLLOW_ON_TEST_PATH in actual
    return old, actual


def g_inventory_contract(helper, primary, monkeypatch, mode, path=None):
    old, actual = g_listing(primary, monkeypatch)
    if mode == "listing-missing":
        actual.remove(path)
    elif mode == "artifact-missing":
        (helper.ROOT / path).unlink()
    elif mode == "extra":
        actual.add("tests/unexpected.py")
    else:
        assert mode == "original-missing"
        actual.remove(sorted(old)[0])
    rejected = False
    try:
        primary.historical_test_paths(sorted(actual))
    except AssertionError:
        rejected = True
    assert rejected, "inventory negative control was accepted"


def g_diagnostic_contract(primary, target):
    path = guard.CARRIERS[0]
    target = target / path
    target.parent.mkdir(parents=True, exist_ok=True)
    from tests import liss_0593_guard_support as successor
    target.write_bytes(successor.carrier_after(path))
    assert primary.historical_test_bytes(target.parents[1], path) == primary.evidence(primary.baseline()["carriers"][path])
    target.write_bytes(target.read_bytes() + b"\n# unapproved carrier bytes\n")
    with pytest.raises(AssertionError) as caught:
        primary.historical_test_bytes(target.parents[1], path)
    assert caught.value.args == (CONTEXT_MESSAGE,)


def g_stale_contract(helper, root):
    path = guard.CARRIERS[1]
    target = root / path
    assert helper.historical_carrier_bytes(root, path, target.read_bytes()) == guard.evidence(path)
    # Pin the known stale post independently of the newly composed projection;
    # deriving it by subtracting unrelated byte deltas would mask drift.
    stale = g_stale_primary()
    assert stale == g_stale_primary() and guard.sha(stale) == STALE_PRIMARY_SHA
    target.write_bytes(stale)
    rejected = False
    try:
        helper.historical_carrier_bytes(root, path, stale)
    except AssertionError:
        rejected = True
    assert rejected, "stale-post negative control was accepted"


def test_g01_g06_production_and_original_consumer_contracts_remain_fixed():
    expected = {
        guard.LEGACY: "aba64717dfcf9026d446fea40c62fe3f95fb53beb0b7f277c94fd3f783d16c33",
        guard.FINGERPRINT: "c236a961f4a0dc5c9a680f74d9c0e46e8f60f40f5005bb3ee51286818201fdd6",
        guard.BUILDER: "fb74b724a9cdd9cc6cac0748b863d7f7b09d551f06a410dfaa2b5e425ae90bee",
        guard.CARRIERS[2]: "04d967380221caad8b83894ec5c05cd53317ce7339036129a1952f3bfc559eec",
        "tests/test_liss_0593_pure_families_red.py": "a457c1213e121ad231acf1ee534f2925b07884f3fefb559e7e757b1aed1e108b",
    }
    for path, digest in expected.items():
        from tests.liss_0604_history import historical_bytes
        assert guard.sha(historical_bytes(guard.ROOT, path)) == digest, path
    support_path = guard.CARRIERS[0]
    expected_support = guard.carrier_after(support_path)
    assert guard.reviewed_liss0593_carrier_bytes(
        guard.ROOT, support_path, (guard.ROOT / support_path).read_bytes()
    ) == expected_support, support_path
    old_test = "tests/test_liss_0591_guard_migration_red.py"
    original_test = subprocess.check_output(["git", "show", guard.baseline()["base"] + ":" + old_test], cwd=guard.ROOT)
    old_inventory = b"    actual = old | guard.NEW_TESTS | guard.NEW_FIXTURES\n"
    new_inventory = (
        b"    from tests.liss_0593_guard_support import new_test_paths\n"
        b"    actual = old | guard.NEW_TESTS | guard.NEW_FIXTURES | new_test_paths()\n"
    )
    assert original_test.count(old_inventory) == 1, "ambiguous follow-on inventory anchor"
    expected_test = original_test.replace(old_inventory, new_inventory, 1)
    assert (guard.ROOT / old_test).read_bytes() == expected_test
    prefix = r6_reviewed_prefix(Path(__file__).read_bytes())
    assert guard.sha(prefix) == "4366338f72aa9b3a8dc2fb8856ecd30a64b4b80e1e7d55b57c38f561996418b8"


def test_g02_live_keyword_only_diagnostic_api():
    import inspect
    parameter = inspect.signature(guard.historical_carrier_bytes).parameters.get("rejection_message")
    assert parameter is not None, "keyword-only diagnostic contract not installed"
    assert parameter.kind is inspect.Parameter.KEYWORD_ONLY and parameter.default == DEFAULT_MESSAGE


@pytest.mark.parametrize("kind", ["tests", "fixtures"])
def test_g03_live_public_inventory_matches_exact_composed_contract(kind):
    primary = importlib.import_module("tests.liss_0591_guard_support")
    tests, fixtures = g_original_additions()
    expected = tests | SEMANTIC_TESTS if kind == "tests" else fixtures | SEMANTIC_FIXTURES
    assert getattr(primary, "NEW_TESTS" if kind == "tests" else "NEW_FIXTURES") == expected


def test_g03_live_semantic_additions_are_not_mutated_by_composition():
    importlib.import_module("tests.liss_0591_guard_support")
    assert guard.NEW_TESTS == SEMANTIC_TESTS and guard.NEW_FIXTURES == SEMANTIC_FIXTURES


def test_g05_live_generator_and_installed_caller_match_exact_repaired_bytes():
    path = guard.CARRIERS[1]
    expected_0593 = g_repaired_carriers()[path]
    expected_0595 = g_liss0595_support(expected_0593)
    expected_0596 = g_liss0596_support(expected_0595)
    assert guard.sha(expected_0595) == guard.LISS_0595_CARRIER_SHA256
    # The independent 0593/0595/0596 generator layers stay pinned separately.
    assert guard.sha(expected_0596) == "3b7c3f8c132410aaeeea27b2101645fdb9b3ec43b016927b51250a7093f480e9"
    assert guard.sha(guard.carrier_after(path)) == "dc150dad94dce3e473dc952a3dcb817840449dfef93754bd1a4a4bd416369257"
    from tests import liss_0607_history as iteration

    current = (guard.ROOT / path).read_bytes()
    assert guard.sha(current) == "143b08007bf1f87bdcfff75b12b8e76db9ba5d41cd10b5abd636655dbf36df92"
    assert guard.sha(guard.prior_inventory_reader(path, current)) == guard.LISS_0596_LIVE_CARRIER_SHA256[path]
    installed = iteration.released_bytes(path)
    assert guard.sha(installed) == "d881d729c87e980fe67ee312330604266b64780ddeecdfc5a93dcff141ece6e9"
    actual_0596 = guard.prior_inventory_reader(path, installed)
    assert guard.sha(actual_0596) == guard.LISS_0596_LIVE_CARRIER_SHA256[path]


def test_f10_exact_liss0595_carrier_is_the_only_new_historical_shape(tmp_path):
    path = guard.CARRIERS[1]
    candidate = g_liss0595_support(g_repaired_carriers()[path])
    target = tmp_path / path
    target.parent.mkdir(parents=True, exist_ok=True)

    mutated = candidate + b"\n# unapproved extra bytes\n"
    target.write_bytes(mutated)
    with pytest.raises(AssertionError):
        guard.historical_carrier_bytes(tmp_path, path, mutated)

    target.write_bytes(candidate)
    assert guard.historical_carrier_bytes(tmp_path, path, candidate) == guard.evidence(path)


def test_g05_live_inverse_does_not_accept_the_failing_stale_post(tmp_path):
    path = guard.CARRIERS[1]
    target = tmp_path / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(guard.evidence(path))
    assert guard.historical_carrier_bytes(tmp_path, path, target.read_bytes()) == guard.evidence(path)
    stale = g_stale_primary()
    target.write_bytes(stale)
    with pytest.raises(AssertionError):
        guard.historical_carrier_bytes(tmp_path, path, stale)


@pytest.mark.parametrize("path", guard.CARRIERS)
@pytest.mark.parametrize("shape", ["original", "corrected"])
@pytest.mark.parametrize("context", [False, True], ids=["default", "caller-context"])
def test_g02_staged_default_and_context_keep_intact_bytes_and_exact_rejection(tmp_path, monkeypatch, path, shape, context):
    helper, _ = g_stage(tmp_path / "stage", monkeypatch)
    target = helper.ROOT / path
    data = guard.evidence(path) if shape == "original" else helper.carrier_after(path)
    target.write_bytes(data)
    kwargs = {"rejection_message": CONTEXT_MESSAGE} if context else {}
    assert helper.historical_carrier_bytes(helper.ROOT, path, data, **kwargs) == guard.evidence(path)
    changed = data + b"\n# unapproved extra bytes\n"
    target.write_bytes(changed)
    with pytest.raises(AssertionError) as caught:
        helper.historical_carrier_bytes(helper.ROOT, path, changed, **kwargs)
    assert caught.value.args == (CONTEXT_MESSAGE if context else DEFAULT_MESSAGE,)


@pytest.mark.parametrize("path", guard.CARRIERS)
def test_g02_staged_context_does_not_swallow_missing_or_evidence_failures(tmp_path, monkeypatch, path):
    helper, _ = g_stage(tmp_path / "stage", monkeypatch)
    target = helper.ROOT / path
    data = target.read_bytes()
    assert helper.historical_carrier_bytes(helper.ROOT, path, data, rejection_message=CONTEXT_MESSAGE) == guard.evidence(path)
    target.unlink()
    with pytest.raises(OSError):
        helper.historical_carrier_bytes(helper.ROOT, path, data, rejection_message=CONTEXT_MESSAGE)
    target.write_bytes(data)
    manifest = helper.FIXTURES / "baseline.json"
    manifest.write_bytes(manifest.read_bytes() + b"\n")
    with pytest.raises(AssertionError) as caught:
        helper.historical_carrier_bytes(helper.ROOT, path, data, rejection_message=CONTEXT_MESSAGE)
    assert caught.value.args == ("0593 evidence changed",)


@pytest.mark.parametrize("path", SEMANTIC_PATHS)
@pytest.mark.parametrize("mode", ["listing-missing", "artifact-missing"])
def test_g04_staged_each_semantic_path_requires_listing_and_real_artifact(tmp_path, monkeypatch, path, mode):
    helper, primary = g_stage(tmp_path / "stage", monkeypatch)
    g_inventory_contract(helper, primary, monkeypatch, mode, path)


@pytest.mark.parametrize("mode", ["extra", "original-missing"])
def test_g04_staged_retains_original_extra_and_missing_rejections(tmp_path, monkeypatch, mode):
    helper, primary = g_stage(tmp_path / "stage", monkeypatch)
    g_inventory_contract(helper, primary, monkeypatch, mode)


@pytest.mark.parametrize("path", guard.CARRIERS)
@pytest.mark.parametrize("shape", ["original", "corrected"])
@pytest.mark.parametrize("mutation", ["comment", "crlf", "mixed-newline", "body", "extra-import"])
def test_g05_staged_carrier_raw_mutations_are_not_normalized(tmp_path, monkeypatch, path, shape, mutation):
    helper, _ = g_stage(tmp_path / "stage", monkeypatch)
    target = helper.ROOT / path
    raw = guard.evidence(path) if shape == "original" else helper.carrier_after(path)
    target.write_bytes(raw)
    assert helper.historical_carrier_bytes(helper.ROOT, path, raw) == guard.evidence(path)
    mutate(target, mutation)
    with pytest.raises(AssertionError):
        helper.historical_carrier_bytes(helper.ROOT, path, target.read_bytes())


def test_g05_staged_stale_post_is_independently_reconstructed_and_rejected(tmp_path, monkeypatch):
    helper, primary = g_stage(tmp_path / "stage", monkeypatch)
    g_stale_contract(helper, helper.ROOT)
    with pytest.raises(AssertionError):
        primary.historical_test_bytes(helper.ROOT, guard.CARRIERS[1])


@pytest.mark.parametrize("shape", ["parser-only", "pre", "post"])
def test_g05_copy_parser_dependencies_projects_only_matching_unitarity_shape(tmp_path, shape):
    primary = importlib.import_module("tests.liss_0591_guard_support")
    origin = guard.ROOT
    destination = tmp_path / shape
    destination.mkdir()

    if shape == "pre":
        facade = destination / primary.UNITARITY_FACADE
        facade.parent.mkdir(parents=True, exist_ok=True)
        facade.write_bytes(primary.historical_unitarity_facade_bytes(origin))
    elif shape == "post":
        facade = destination / primary.UNITARITY_FACADE
        facade.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(origin / primary.UNITARITY_FACADE, facade)

    primary.copy_parser_dependencies(origin, destination)

    successors = {destination / path for path in primary.UNITARITY_SUCCESSORS}
    if shape == "post":
        assert all(path.is_file() for path in successors)
        assert primary.unitarity_source_shape(destination) == "post"
    else:
        assert not any(path.exists() for path in successors)
        if shape == "pre":
            assert primary.unitarity_source_shape(destination) == "pre"
        else:
            assert not (destination / primary.UNITARITY_FACADE).exists()


@pytest.mark.parametrize("first", ["liss_0591_guard_support", "liss_0593_guard_support"])
def test_g03_g07_staged_declared_inventory_is_pure_and_import_order_independent(tmp_path, monkeypatch, first):
    helper, primary = g_stage(tmp_path / "stage", monkeypatch)
    tests, fixtures = g_original_additions()
    assert primary.NEW_TESTS == tests | helper.NEW_TESTS and primary.NEW_FIXTURES == fixtures | helper.NEW_FIXTURES
    assert len(primary.NEW_TESTS | primary.NEW_FIXTURES) == 26
    assert helper.NEW_TESTS == SEMANTIC_TESTS and helper.NEW_FIXTURES == SEMANTIC_FIXTURES
    helper.assert_inverse_closure(helper.ROOT)
    command = [sys.executable, "-c", "import sys,tests,importlib; tests.__path__=[" + repr(str(helper.ROOT / "tests")) + "]; importlib.import_module('tests." + first + "'); p=importlib.import_module('tests.liss_0591_guard_support'); s=importlib.import_module('tests.liss_0593_guard_support'); assert s.NEW_TESTS <= p.NEW_TESTS and s.NEW_FIXTURES <= p.NEW_FIXTURES"]
    result = subprocess.run(command, cwd=guard.ROOT, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize("fault", ["permissive-inventory", "ignored-artifact-delete", "wrong-diagnostic", "stale-accepted"])
def test_g08_contracts_reject_boundary_specific_counterexamples(tmp_path, fault):
    def contract(helper, primary, patch, root):
        if fault in {"permissive-inventory", "ignored-artifact-delete"}:
            mode = "extra" if fault == "permissive-inventory" else "artifact-missing"
            g_inventory_contract(helper, primary, patch, mode, SEMANTIC_PATHS[0])
        elif fault == "wrong-diagnostic":
            g_diagnostic_contract(primary, root / "exercise")
        else:
            g_stale_contract(helper, helper.ROOT)

    with pytest.MonkeyPatch.context() as patch:
        helper, primary = g_stage(tmp_path / "intact", patch)
        contract(helper, primary, patch, tmp_path / "intact")
    with pytest.MonkeyPatch.context() as patch:
        helper, primary = g_stage(tmp_path / "counterexample", patch)
        calls = []
        g_inject_fault(helper, primary, patch, fault, calls)
        with pytest.raises(AssertionError):
            contract(helper, primary, patch, tmp_path / "counterexample")
        assert len(calls) == 2, "must reach intact positive and mutated negative,not fail in setup"


def g_inject_fault(helper, primary, patch, fault, calls):
    if fault == "permissive-inventory":
        def permissive(paths):
            calls.append("inventory")
            return [p for p in paths if p in primary.baseline()["test_paths"]]
        patch.setattr(primary, "historical_test_paths", permissive)
    elif fault == "ignored-artifact-delete":
        def unchecked():
            calls.append("existence")
            from tests.liss_0596_guard_support import NEW_TESTS as liss0596_tests, NEW_FIXTURES as liss0596_fixtures
            return helper.NEW_TESTS | helper.NEW_FIXTURES | helper.FOLLOW_ON_TESTS | liss0596_tests | liss0596_fixtures
        patch.setattr(helper, "new_test_paths", unchecked)
    else:
        original = helper.historical_carrier_bytes
        def broken(directory, path, data, **kwargs):
            calls.append(fault)
            if fault == "stale-accepted" and guard.sha(data) == STALE_PRIMARY_SHA:
                return guard.evidence(path)
            try:
                return original(directory, path, data, **kwargs)
            except AssertionError:
                assert fault == "wrong-diagnostic"
                raise AssertionError("wrong-diagnostic")
        patch.setattr(helper, "historical_carrier_bytes", broken)


@pytest.mark.parametrize("shape", ["pre", "post"])
def test_g07_original_consumers_and_negative_controls_on_repaired_copied_roots(tmp_path, monkeypatch, shape):
    old90 = importlib.import_module("tests.test_liss_0590_operator_ownership_red")
    old91 = importlib.import_module("tests.test_liss_0591_guard_migration_red")
    old92 = importlib.import_module("tests.test_liss_0592_boundary_red")
    repair = importlib.import_module("tests.liss_0592_guard_support")
    helper, primary = g_stage(tmp_path / shape, monkeypatch, shape, full=True)
    root = helper.ROOT
    with pytest.MonkeyPatch.context() as listing_patch:
        g_follow_on_listing(primary, listing_patch)
    stage90 = g_load(helper.carrier_after(guard.CARRIERS[0]), guard.CARRIERS[0], root)
    ownership = g_load(helper.carrier_after(guard.CARRIERS[2]), guard.CARRIERS[2], root)
    monkeypatch.setattr(old90, "guard", stage90)
    monkeypatch.setattr(old91, "guard", primary)
    monkeypatch.setattr(ownership, "guard", primary)
    monkeypatch.setattr(old92, "primary", primary)
    monkeypatch.setattr(repair, "ROOT", root)
    checks = (old90.test_o07_original_facade_bytes_and_other_production_are_preserved,
              ownership.test_p10_unrelated_production_and_all_six_carriers_keep_frozen_bytes,
              old92.test_r06_original_parser_and_other_production_are_frozen)
    for check in checks:
        g_assert_follow_on_inventory(primary, root, shape)
        check()
    ownership.test_b06_pure_inverse_has_no_project_import_or_executable_proposal()
    old92.test_r06_only_two_reviewed_carrier_substitutions_and_old_tests_unchanged()
    for path in primary.baseline()["carriers"]:
        old91.test_b04_b05_each_of_six_carriers_rejects_extra_edits(tmp_path / "old-cases", path)
    with pytest.MonkeyPatch.context() as context:
        old91.test_b08_closed_new_test_inventory_rejects_extra_or_missing_paths(context)
    g_original_consumer_mutations(root, checks, old92, primary)


def g_original_consumer_mutations(root, checks, old92, primary):
    unrelated = root / "compiler/staqex/unitarity_check.py"
    original = unrelated.read_bytes()
    unrelated.write_bytes(original + b"\n# forbidden unrelated source\n")
    for check in checks:
        with pytest.raises(AssertionError):
            check()
    unrelated.write_bytes(original)
    parser = root / primary.PARSER
    original = parser.read_bytes()
    assert primary.readonly_bytes(root, primary.PARSER)
    parser.write_bytes(original + b"\ninvalid (\n")
    with pytest.raises(SyntaxError):
        primary.readonly_bytes(root, primary.PARSER)
    parser.write_bytes(original)
    old_test = root / "tests/test_liss_0548_scientific_semantic_ir_red.py"
    old_test.write_bytes(old_test.read_bytes() + b"\n# forbidden old-test mutation\n")
    with pytest.raises(AssertionError):
        old92.test_r06_only_two_reviewed_carrier_substitutions_and_old_tests_unchanged()


def r6_reviewed_prefix(data):
    """Undo exactly the four inserted lines and one replaced F09 copy."""
    prefix = b"".join(data.splitlines(keepends=True)[:240])
    before = b"    ).splitlines()\n"
    after = b"    make_shape(destination, shape)\n"
    loop = (
        b"    for relative in paths:\n"
        b"        target = destination / relative\n"
        b"        target.parent.mkdir(parents=True, exist_ok=True)\n"
    )
    extra = (
        b"    from tests.liss_0606_history import authorized_absences, historical_input\n"
        b"    from tests import liss_0607_history as iteration\n\n"
        b"    # This complete historical fixture includes compiler and tests only.\n"
        b"    paths = [path for path in paths if path not in iteration.TEST_ADDED\n"
        b"             and path not in iteration.ADDED]\n"
        b"    paths.extend(sorted(authorized_absences(guard.ROOT)))\n"
    )
    read = (
        b"        data = historical_input(guard.ROOT, relative)\n"
        b"        data = iteration.prior_source_bytes(guard.ROOT, relative, data)\n"
        b"        target.write_bytes(iteration.prior_test_bytes(relative, data))\n"
    )
    copy = b"        shutil.copyfile(guard.ROOT / relative, target)\n"
    reviewed = before + extra + loop + read + after
    assert prefix.count(reviewed) == 1, "unexpected full_guard_root layout"
    original = prefix.replace(reviewed, before + loop + copy + after, 1)
    assert len(original.splitlines()) == 231
    return original


def test_r6_a06_frozen_prefix_independent_of_family_projection():
    data = Path(__file__).read_bytes()
    frozen = subprocess.check_output(
        ["git", "show", "1ccb75fd049f0e7223349fa3bd2b3876132b1297:tests/test_liss_0593_guard_composition_red.py"],
        cwd=guard.ROOT,
    )
    expected = b"".join(frozen.splitlines(keepends=True)[:231])
    assert guard.sha(expected) == "4366338f72aa9b3a8dc2fb8856ecd30a64b4b80e1e7d55b57c38f561996418b8"
    assert r6_reviewed_prefix(data) == expected
    for altered in (data.replace(b"paths.extend", b"paths.append", 1),
                    data.replace(b"historical_input", b"changed_input", 1),
                    b"# drift\n" + data, data.replace(b"\n", b"\r\n")):
        with pytest.raises(AssertionError):
            assert r6_reviewed_prefix(altered) == expected


def test_r6_a06_reject_same_length_move_after_copy():
    data = Path(__file__).read_bytes()
    start = data.index(b"    from tests.liss_0606_history import authorized_absences", data.index(b"def full_guard_root("))
    loop = data.index(b"    for relative in paths:", start)
    end = data.index(b"    make_shape(destination, shape)", loop)
    moved = data[:start] + data[loop:end] + data[start:loop] + data[end:]
    assert moved != data and len(moved) == len(data)
    assert len(moved.splitlines()) == len(data.splitlines())
    with pytest.raises(AssertionError, match="unexpected full_guard_root layout"):
        r6_reviewed_prefix(moved)
