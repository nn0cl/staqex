"""F06–F09: closed raw projections, never executable production proposals."""

import ast
import hashlib
import json
from pathlib import Path
import sys
from tests.liss_0596_guard_support import NEW_TESTS as _liss0596_tests
from tests.liss_0596_guard_support import NEW_FIXTURES as _liss0596_fixtures

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests/fixtures/liss_0593"
PREFIX = "compiler/staqex/scientific_semantic/"
LEGACY = PREFIX + "legacy.py"
FINGERPRINT = PREFIX + "fingerprint.py"
BUILDER = PREFIX + "builder.py"
SOURCES = (LEGACY, FINGERPRINT, BUILDER)
CARRIERS = (
    "tests/liss_0590_guard_support.py",
    "tests/liss_0591_guard_support.py",
    "tests/test_liss_0591_ownership_red.py",
)
LISS_0595_CARRIER_SHA256 = "b467e45bb436357d65307637e403759512c4985ee6844f9825f707b874b45cd7"
LISS_0596_CARRIER_SHA256 = {
    CARRIERS[0]: "1ed619b5c6e1e58ab7aaaa7735ef84cd33f06c5db432274a727b36d065301c01",
    CARRIERS[1]: "631ced04c2b96d6a9b819876000815193aa59234696db84b4d63fe83d613d7a7",
    "tests/test_liss_0590_operator_ownership_red.py":
        "172365082a021c41dc42cd3bb9f79ac0b9e9d21f069940458836bb513c7a5a1f",
    "tests/test_liss_0584_repair_boundary_red.py":
        "638462ee7118c5bbbb1ab463282a72e0c4d2ac2bed3abd1ac02311e076e26211",
    "tests/liss_0592_guard_support.py":
        "9d3aaa0e620af826dba3ac09a98f8c2aed62767ceee70ebb386ac04d2683af3a",
    "tests/test_liss_0592_boundary_red.py":
        "9b6eca628ae947dcd3c742f1381440fdeea80b80bdb89337672b94934cb3ddad",
}
LISS_0596_LIVE_CARRIER_SHA256 = {
    "tests/test_liss_0592_boundary_red.py":
        "5013ff88200b192ab117ca608a5505e5abeaaea9def5212811b6e7dd0c4dc1a4",
    "tests/test_liss_0590_operator_ownership_red.py":
        "d431ff7a1a9a56777a16f227403a79edeb9ca51920275a77af817eb505bd4a56",
    CARRIERS[0]: "7e6057524725b2a76844e9225915455e699779de743034808ac0a4bd9a2e4c6c",
    CARRIERS[1]: "9137f807c6148153cdfdae7988fbadcb323c0c59f98fd4f716741b105acd96f1",
}
LISS_0605_CARRIER_SHA256 = {
    CARRIERS[0]: "225fdaec23c4dfdeedb9eed0ce4bdb38676ba19877b7ecc35dca3b9b2ab1adc3",
}
LISS_0604_CARRIER_SHA256 = {
    CARRIERS[0]: "d435dcdeae203cce4b5559b53eafd40fc81416e130f84708f24d268fed9c2650",
}
FUNCTIONS = {
    "semantic_fingerprint": FINGERPRINT,
    "build_inspection": BUILDER,
    "build_rejection": BUILDER,
}


def liss0596_carrier_hashes(path):
    return {
        digest for digest in (
            LISS_0596_CARRIER_SHA256.get(path),
            LISS_0596_LIVE_CARRIER_SHA256.get(path),
            LISS_0604_CARRIER_SHA256.get(path),
            LISS_0605_CARRIER_SHA256.get(path),
        ) if digest is not None
    }
NEW_TESTS = {
    "tests/liss_0593_guard_support.py",
    "tests/test_liss_0593_pure_families_red.py",
    "tests/test_liss_0593_guard_composition_red.py",
}
FOLLOW_ON_TESTS = {"tests/test_liss_0594_unitarity_family_red.py"}
NEW_FIXTURES = {"tests/fixtures/liss_0593/" + name for name in (
    "baseline.json", "source-legacy.txt", "source-fingerprint.txt",
    "source-builder.txt", "carrier-0.txt", "carrier-1.txt", "carrier-2.txt",
)}
def sha(data):
    return hashlib.sha256(data).hexdigest()


def baseline():
    data = (FIXTURES / "baseline.json").read_bytes()
    assert sha(data) == "97738cc8f552787e61d0d4926db54d02af324683ce82f0cf41561997a8c22e6a", "0593 evidence changed"
    return json.loads(data)


def evidence(path):
    record = baseline()
    filename = (record["sources"] | record["carriers"])[path]
    data = (FIXTURES / filename).read_bytes()
    assert sha(data) == record["evidence_sha256"][filename], filename
    return data


def definition(data, name):
    nodes = [n for n in ast.parse(data).body if isinstance(n, ast.FunctionDef) and n.name == name]
    assert len(nodes) == 1, (name, "missing/duplicate definition")
    node = nodes[0]
    return b"".join(data.splitlines(keepends=True)[node.lineno - 1:node.end_lineno])


def replace_once(data, old, new):
    assert data.count(old) == 1, "ambiguous raw anchor"
    return data.replace(old, new, 1)


def expected_sources():
    """AST/raw test data only; consumers must never import these proposals."""
    legacy, fingerprint, builder = (evidence(p) for p in SOURCES)
    originals = {name: definition(legacy, name) for name in FUNCTIONS}
    for name, path in FUNCTIONS.items():
        module = "fingerprint" if path == FINGERPRINT else "builder"
        legacy = replace_once(legacy, originals[name], f"from .{module} import {name}\n".encode())
    exports = json.dumps(baseline()["exports"]["compiler.staqex.scientific_semantic.fingerprint"])
    fingerprint = replace_once(fingerprint, b"from . import legacy as _legacy\n",
                               ("import hashlib\nimport json\n\n__all__ = " + exports + "\n").encode())
    fingerprint = replace_once(fingerprint, definition(fingerprint, "semantic_fingerprint"), originals["semantic_fingerprint"])
    builder = replace_once(builder, b"from . import legacy as _legacy\n", b"")
    builder = replace_once(builder, b"    return _legacy.build_scientific_semantic_ir(unit, *args, **kwargs)\n",
                           b"    from . import legacy as _legacy\n\n    return _legacy.build_scientific_semantic_ir(unit, *args, **kwargs)\n")
    for name in ("build_inspection", "build_rejection"):
        builder = replace_once(builder, definition(builder, name), originals[name])
    result = dict(zip(SOURCES, (legacy, fingerprint, builder)))
    for data in result.values():
        ast.parse(data)
    return result


def source_shape(directory):
    directory = Path(directory)
    # Read all real artifacts on every call; cached inventories are not existence.
    from tests.liss_0596_guard_support import owners

    actual = {p: owners.semantic_source_bytes(directory, p) for p in SOURCES}
    pre = {p: evidence(p) for p in SOURCES}
    if actual == pre:
        return "pre"
    if owners.is_migrated_semantic(actual):
        actual = {p: owners.historical_bytes(directory, p) for p in SOURCES}
    assert actual == expected_sources(), "unauthorized/mixed semantic source shape"
    return "post"


def readonly_bytes(directory, path):
    from tests.liss_0596_guard_support import with_predecessor_projection
    return with_predecessor_projection(directory, _readonly_bytes_before_liss0596, path)


def _readonly_bytes_before_liss0596(directory, path):
    path = str(path)
    data = (Path(directory) / path).read_bytes()
    if path in SOURCES:
        source_shape(directory)
        return evidence(path)
    return data


def project_r1_test_paths(paths):
    from tests.liss_0596_guard_support import iteration

    return iteration.prior_test_paths(paths)


def new_test_paths():
    paths = NEW_TESTS | NEW_FIXTURES | FOLLOW_ON_TESTS | _liss0596_tests | _liss0596_fixtures
    assert all((ROOT / p).is_file() for p in paths), "composed test artifact missing"
    return paths


def carrier_after(path, *, include_liss0596=True):
    """Exact three-carrier proposal; never applied to the working-tree carriers here."""
    data = evidence(path)
    dispatch = (
        "    if path in " + repr(SOURCES) + ":\n"
        "        from tests.liss_0593_guard_support import readonly_bytes as semantic_bytes\n"
        "        return semantic_bytes(directory, path)\n"
    ).encode()

    if path == CARRIERS[0]:
        anchor = b"    data = (directory / path).read_bytes()\n"
        unitary_dispatch = (
            b'    if path == "compiler/staqex/unitarity_check.py":\n'
            b"        from tests.liss_0591_guard_support import readonly_bytes as unitary_bytes\n"
            b"        return unitary_bytes(directory, path)\n"
        )
        data = replace_once(data, anchor, anchor + unitary_dispatch + dispatch)
        if include_liss0596:
            from tests.liss_0596_guard_support import successor_support_carrier
            data = successor_support_carrier(path, data)
        return data
    if path == CARRIERS[1]:
        anchor = b"def readonly_bytes(directory, path):\n"
        data = replace_once(data, anchor, anchor + dispatch)
        data = replace_once(data, b"import ast\n", b"import ast\n" +
                            b"from tests.liss_0593_guard_support import NEW_TESTS as _semantic_tests, NEW_FIXTURES as _semantic_fixtures\n")
        unions = (b"NEW_TESTS = NEW_TESTS | _semantic_tests\n"
                  b"NEW_FIXTURES = NEW_FIXTURES | _semantic_fixtures\n\n\n")
        data = replace_once(data, b"def sha(data):\n", unions + b"def sha(data):\n")
        inventory_anchor = (
            b'    assert paths - parser_context_paths(directory) == '
            b'set(baseline()["production_paths"]), "unexpected production path"\n'
        )
        inventory_projection = (
            b"    from tests import liss_0596_guard_support as residual\n"
            b"    successors = set(UNITARITY_SUCCESSORS) & paths\n"
            b"    if successors:\n"
            b'        assert successors == set(UNITARITY_SUCCESSORS), "missing unitarity successor path"\n'
            b"        assert unitarity_source_shape(directory) == \"post\"\n"
            b"    prior_residual_successors = {\"compiler/staqex/typechecking/calls.py\", \"compiler/staqex/typechecking/statements.py\"}\n"
            b"    addon_residual_successors = {\"compiler/staqex/parsing/dirac.py\", \"compiler/staqex/parsing/evolution.py\", \"compiler/staqex/parsing/operator_domains.py\", \"compiler/staqex/parsing/scientific_workflow.py\", \"compiler/staqex/parsing/type_references.py\", \"compiler/staqex/typechecking/array_bindings.py\", \"compiler/staqex/typechecking/operator_domains.py\", \"compiler/staqex/typechecking/units.py\"}\n"
            b"    residual_successors = (prior_residual_successors | addon_residual_successors) & paths\n"
            b"    if residual_successors:\n"
            b"        assert residual_successors == prior_residual_successors | addon_residual_successors, \"missing residual successor path\"\n"
            b"        residual.assert_successor_inventory(directory)\n"
            b'    class_body_successors = set(residual.baseline()["class_body_paths"]) & paths\n'
            b"    if class_body_successors:\n"
            b'        assert class_body_successors == set(residual.baseline()["class_body_paths"]), "missing class-body successor path"\n'
            b"        residual.assert_successor_inventory(directory)\n"
            b'    expected = set(baseline()["production_paths"]) | successors | residual_successors | class_body_successors\n'
            b'    assert paths - parser_context_paths(directory) == expected, "unexpected production path"\n'
            b'    return set(baseline()["production_paths"])\n'
        )
        data = replace_once(data, inventory_anchor, inventory_projection)
        carrier_anchor = b"def carrier_after(path):\n"
        carrier_projection = (
            b'    if path == "tests/test_liss_0584_repair_boundary_red.py":\n'
            b"        from tests import liss_0596_guard_support as residual\n"
            b"        return residual.evidence(residual.baseline()[\"carriers\"][path])\n"
        )
        data = replace_once(data, carrier_anchor, carrier_anchor + carrier_projection)
        anchor = b"    data = (Path(directory) / path).read_bytes()\n"
        data = replace_once(data, anchor, anchor +
            b"    from tests.liss_0593_guard_support import historical_carrier_bytes\n"
            b"    data = historical_carrier_bytes(directory, path, data, rejection_message='unapproved carrier change')\n")
        data = replace_once(data, b"    assert actual - old == NEW_TESTS | NEW_FIXTURES,",
            b"    from tests.liss_0593_guard_support import new_test_paths\n"
            b"    assert actual - old == NEW_TESTS | NEW_FIXTURES | new_test_paths(),")
        data = replace_once(data, b"        assert (Path(directory) / path).read_bytes() == carrier_after(path), path",
            b"        from tests.liss_0593_guard_support import historical_carrier_bytes\n"
            b"        assert historical_carrier_bytes(directory, path, (Path(directory) / path).read_bytes()) == carrier_after(path), path")
        return data
    assert path == CARRIERS[2]
    data = replace_once(data, b"guard.sha((guard.ROOT / path).read_bytes()) == expected, path",
                        b"guard.sha(guard.readonly_bytes(guard.ROOT, path)) == expected, path")
    old = data[data.index(b"def test_b06_pure_inverse_has_no_project_import_or_executable_proposal():"):]
    new = b'''def test_b06_pure_inverse_has_no_project_import_or_executable_proposal():
    from tests.liss_0593_guard_support import assert_inverse_closure
    assert_inverse_closure(guard.ROOT)
'''
    return replace_once(data, old, new)


def prior_inventory_reader(path, data):
    if path != CARRIERS[1]:
        return data
    from tests.liss_0596_guard_support import iteration

    if sha(data) == iteration.TEST_CHANGED[path]:
        data = iteration.released_bytes(path)
    if sha(data) != "d881d729c87e980fe67ee312330604266b64780ddeecdfc5a93dcff141ece6e9":
        return data
    current = (
        b"    missing = _residual.history.source_absences(directory)\n"
        b'    assert paths - parser_context == expected - missing, "unexpected production path"\n'
    )
    original = b'    assert paths - parser_context == expected, "unexpected production path"\n'
    data = replace_once(data, current, original)
    assert sha(data) == LISS_0596_LIVE_CARRIER_SHA256[path]
    return data


def historical_carrier_bytes(directory, path, data, *, rejection_message="unauthorized carrier edit"):
    requested = Path(directory) / path
    assert requested.read_bytes() == data, "requested carrier missing/changed"
    from tests.liss_0596_guard_support import batch, history, iteration, owners

    if path in iteration.TEST_CHANGED and path != CARRIERS[1] and not (
        path in batch.CALLER_SHA and data == batch.original(path)
    ):
        data = iteration.prior_test_bytes(path, data)
        if path in batch.CALLER_SHA and sha(data) == batch.CALLER_SHA[path]:
            data = batch.original(path)
    data = prior_inventory_reader(path, data)
    data = history.prior_operator_test(path, data)
    if path in owners.TESTS:
        data = owners.historical_bytes(directory, path)
    if (
        path == "tests/test_liss_0592_boundary_red.py"
        and sha(data) == LISS_0596_CARRIER_SHA256[path]
    ):
        return data
    from tests.liss_0591_guard_support import carrier_after as predecessor_carrier_after
    from tests.liss_0591_guard_support import baseline as predecessor_baseline
    if path in predecessor_baseline()["carriers"] and data == predecessor_carrier_after(path):
        return data
    if path not in CARRIERS and path not in LISS_0596_CARRIER_SHA256:
        return data

    original = evidence(path) if path in CARRIERS else None
    allowed_shapes = (
        (original, carrier_after(path)) if path in CARRIERS else ()
    )
    approved_liss_0595_shape = (
        path == CARRIERS[1] and sha(data) == LISS_0595_CARRIER_SHA256
    )
    approved_liss_0596_shape = (
        path in LISS_0596_CARRIER_SHA256
        and sha(data) in liss0596_carrier_hashes(path)
    )
    assert data in allowed_shapes or approved_liss_0595_shape or approved_liss_0596_shape, rejection_message
    if approved_liss_0596_shape and path not in CARRIERS:
        if path in predecessor_baseline()["carriers"]:
            return predecessor_carrier_after(path)
        if path in LISS_0596_CARRIER_SHA256:
            from tests import liss_0596_guard_support as residual
            return residual.evidence(residual.baseline()["carriers"][path])
        return data
    return original if path in CARRIERS else data


def reviewed_liss0593_carrier_bytes(directory, path, data):
    """Return the exact LISS-0593 carrier layer from a reviewed later carrier."""
    requested = Path(directory) / path
    assert requested.read_bytes() == data, "requested carrier missing/changed"
    assert path in CARRIERS, f"unreviewed LISS-0593 carrier path: {path}"
    data = prior_inventory_reader(path, data)
    assert (
        sha(data) in liss0596_carrier_hashes(path)
        or data == carrier_after(path)
        or data == evidence(path)
    ), f"unapproved composed carrier: {path}"
    return carrier_after(path)


def assert_inverse_closure(directory):
    """Only the explicitly accepted pure dependency may cross the 0591 boundary."""
    allowed = {
        CARRIERS[1]: {
            "tests.liss_0591_guard_support",
            "tests.liss_0593_guard_support",
            "tests.liss_0596_guard_support",
        },
        "tests/liss_0593_guard_support.py": {
            "tests.liss_0591_guard_support",
            "tests.liss_0596_guard_support",
        },
    }
    for relative in (CARRIERS[1], "tests/liss_0593_guard_support.py"):
        tree = ast.parse((Path(directory) / relative).read_bytes())
        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                modules = ([n.name for n in node.names] if isinstance(node, ast.Import)
                           else [node.module or ""])
                if isinstance(node, ast.ImportFrom):
                    assert node.level == 0, "relative inverse import"
                    if node.module == "tests":
                        imported = {alias.name for alias in node.names}
                        if "liss_0596_guard_support" in imported:
                            continue
                for name in modules:
                    if name in allowed[relative]:
                        continue
                    assert name.split(".")[0] in sys.stdlib_module_names, (relative, name)
            if isinstance(node, ast.Call):
                name = (node.func.id if isinstance(node.func, ast.Name)
                        else node.func.attr if isinstance(node.func, ast.Attribute) else "")
                assert name not in {"exec", "eval", "compile", "__import__", "import_module"}, (relative, name)
