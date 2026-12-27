"""F01–F06/F10: real behavior contracts and three independent ownership Reds."""

import copy
from dataclasses import fields, replace
import hashlib
import importlib
import inspect
import json
import subprocess
import sys
from types import SimpleNamespace

import pytest

from compiler.staqex.scientific_semantic import model
from tests.ownership_support import ROOT, top_level_names

FIXTURE = ROOT / "tests/fixtures/liss_0593/baseline.json"
EXPORTS = json.loads(FIXTURE.read_bytes())["exports"]
SIGNATURES = json.loads(FIXTURE.read_bytes())["signatures"]
FUNCTIONS = {
    "semantic_fingerprint": "compiler/staqex/scientific_semantic/fingerprint.py",
    "build_inspection": "compiler/staqex/scientific_semantic/builder.py",
    "build_rejection": "compiler/staqex/scientific_semantic/builder.py",
}
ASSEMBLY = "compiler.staqex.scientific_semantic.assembly"
# The fixture records the assembly's exports under its retired module name.
HISTORICAL, = [key for key in EXPORTS if key.endswith(".legacy")]
MODULES = tuple(ASSEMBLY if key == HISTORICAL else key for key in EXPORTS)
CORE_FIELDS = (
    "schema", "authority", "has_explicit_realize", "lowering_policy",
    "explicit_evolution", "realize_source_node_id", "finite_realization_record",
    "binder_lowering", "binder_source_node_ids", "binder_provenance", "projection_errors",
)
# Recorded from the implementation that the LISS-0593 comparison verified.
EMPTY_DIGEST = "acae75b6c554d624c4ba3220f4abec874e667a441906a75a8fa2e37f4f6686da"
POPULATED_DIGEST = "7305269dd142dfdfb9c8ed42896c6865536128c687ad3e181b43e7ca78b40c1f"


def entrypoints(name):
    return [getattr(importlib.import_module(module), name)
            for module in MODULES if hasattr(importlib.import_module(module), name)]


def populated():
    provenance = model.SemanticProvenance("理論.sqx", 2, 5, "n1")
    node = model.SemanticNode(
        "n1", "StateBind", ("c1", "c2"), "quantum", "State<T>", "2",
        "exact", "source", provenance, "coin", "mixture_source", ("c1",),
        "control", ((("branch", "left"),),), (("phase", 0.5),), "siblings", "tensor_product",
    )
    operation = model.CanonicalQpuOperation(
        "gate", (("source", "理論"),), "n1", "rx", (0,), 0.5, 2, 1, 1, 0, False,
    )
    record = model.FiniteRealizationRecord("r", "x", "y", "Suzuki", 2, 3, 0.1, (("source", "sqx"),))
    return model.ScientificSemanticIR(
        "ssc-v1", "scientific_semantic_ir", (node, replace(node, node_id="n2")),
        (model.SemanticRelation("flow", ("n1", "n2")), model.SemanticRelation("use", ("n2", "n1"))),
        has_explicit_realize=True,
        qpu_projection=model.CanonicalQpuProjection(2, (operation, replace(operation, opcode="ry"))),
        lowering_policy={"policy": "finite"}, explicit_evolution={"duration": 2},
        binder_lowering={"count": 3}, binder_source_node_ids=("b1", "b2"),
        binder_provenance=((("source", "binder"),),), projection_errors=("e1", "e2"),
        realize_source_node_id="r", finite_realization_record=record,
    )


def empty():
    return model.ScientificSemanticIR("ssc-v1", "scientific_semantic_ir", (), ())


def mixed_inspection():
    core = populated()
    node = core.nodes[0]
    nodes = (
        replace(node, node_id="n1", role_lane="quantum", type="State<Qubit>", dimensions="2"),
        replace(node, node_id="n2", role_lane="classical", type="Float", dimensions="3", exactness="unresolved"),
        replace(node, node_id="n3", role_lane="quantum", type="State<Int>", dimensions="5"),
    )
    return replace(core, nodes=nodes)


def different(value):
    if value is None:
        return "changed"
    if isinstance(value, bool):
        return not value
    if isinstance(value, str):
        return value + "!"
    if isinstance(value, (float, int)):
        return value + 1
    if isinstance(value, dict):
        return value | {"mutation": "changed"}
    if isinstance(value, tuple):
        return value + ("changed",)
    if isinstance(value, model.FiniteRealizationRecord):
        return replace(value, error_budget=0.2)
    raise AssertionError(type(value))


def assert_fingerprint_matches(core):
    """Every public entry point returns one digest and leaves its input alone."""
    before = copy.deepcopy(core)
    digests = {function(core) for function in entrypoints("semantic_fingerprint")}
    assert core == before and len(digests) == 1
    return digests.pop()


@pytest.mark.parametrize("name", FUNCTIONS)
def test_f01_f05_sole_owner_contains_the_complete_original_algorithm(name):
    destination = ROOT / FUNCTIONS[name]
    assert top_level_names(FUNCTIONS[name]).count(name) == 1
    assert name not in top_level_names("compiler/staqex/scientific_semantic/assembly.py")
    owner = importlib.import_module("compiler.staqex.scientific_semantic." + destination.stem)
    retained = importlib.import_module(ASSEMBLY)
    assert getattr(retained, name) is getattr(owner, name)
    assert getattr(owner, name).__module__ == owner.__name__


@pytest.mark.parametrize(
    "core,digest", [(empty(), EMPTY_DIGEST), (populated(), POPULATED_DIGEST)], ids=["empty", "populated"]
)
def test_f02_complete_fingerprint_matches_original_without_mutation(core, digest):
    assert assert_fingerprint_matches(core) == digest


@pytest.mark.parametrize("field", CORE_FIELDS)
def test_f02_each_serialized_core_field_changes_the_original_digest(field):
    core = populated()
    mutated = replace(core, **{field: different(getattr(core, field))})
    assert assert_fingerprint_matches(mutated) != assert_fingerprint_matches(core)


@pytest.mark.parametrize("field", [f.name for f in fields(model.SemanticNode)])
def test_f02_each_serialized_node_field_is_preserved(field):
    core = populated()
    changed = replace(core.nodes[0], **{field: different(getattr(core.nodes[0], field))})
    assert assert_fingerprint_matches(replace(core, nodes=(changed, *core.nodes[1:]))) != assert_fingerprint_matches(core)


@pytest.mark.parametrize("field", [f.name for f in fields(model.SemanticRelation)])
def test_f02_each_serialized_relation_field_is_preserved(field):
    core = populated()
    relation = core.relations[0]
    changed = replace(relation, **{field: different(getattr(relation, field))})
    assert [f.name for f in fields(relation) if getattr(changed, f.name) != getattr(relation, f.name)] == [field]
    mutated = replace(core, relations=(changed, *core.relations[1:]))
    assert assert_fingerprint_matches(mutated) != assert_fingerprint_matches(core)


@pytest.mark.parametrize("field", [f.name for f in fields(model.CanonicalQpuOperation)])
def test_f02_each_serialized_operation_field_is_preserved(field):
    core = populated()
    projection = core.qpu_projection
    changed = replace(projection.operations[0], **{field: different(getattr(projection.operations[0], field))})
    mutated = replace(core, qpu_projection=replace(projection, operations=(changed, *projection.operations[1:])))
    assert assert_fingerprint_matches(mutated) != assert_fingerprint_matches(core)


@pytest.mark.parametrize("field", [f.name for f in fields(model.FiniteRealizationRecord)])
def test_f02_default_str_preserves_each_realization_record_field(field):
    core = populated()
    record = replace(core.finite_realization_record, **{field: different(getattr(core.finite_realization_record, field))})
    assert assert_fingerprint_matches(replace(core, finite_realization_record=record)) != assert_fingerprint_matches(core)


@pytest.mark.parametrize("part", ["nodes", "relations", "operations", "logical_qubits", "projection_error", "projection_none"])
def test_f02_sequence_order_and_projection_boundary(part):
    core = populated()
    if part in {"nodes", "relations"}:
        mutated = replace(core, **{part: tuple(reversed(getattr(core, part)))})
    elif part == "projection_none":
        mutated = replace(core, qpu_projection=None)
    else:
        projection = core.qpu_projection
        value = tuple(reversed(projection.operations)) if part == "operations" else 3 if part == "logical_qubits" else "rejected"
        mutated = replace(core, qpu_projection=replace(projection, **{part: value}))
    assert assert_fingerprint_matches(mutated) != assert_fingerprint_matches(core)


def test_f02_json_parameters_default_and_hash_input_are_unchanged(monkeypatch):
    class Opaque:
        def __str__(self):
            return "非JSON値"

    core = replace(populated(), lowering_policy={"custom": Opaque()})
    dumps, digest = json.dumps, hashlib.sha256
    calls, inputs = [], []

    def recording_json(value, **kwargs):
        calls.append(kwargs)
        return dumps(value, **kwargs)

    def recording_hash(value):
        inputs.append(value)
        return digest(value)

    monkeypatch.setattr(json, "dumps", recording_json)
    monkeypatch.setattr(hashlib, "sha256", recording_hash)
    for function in entrypoints("semantic_fingerprint"):
        assert function(core) == digest(inputs[-1]).hexdigest()
    assert all(call == {"sort_keys": True, "separators": (",", ":"), "default": str} for call in calls)
    assert len(calls) == len(inputs) == len(entrypoints("semantic_fingerprint"))
    assert all(value == inputs[0] and value.decode("utf-8").encode("utf-8") == value for value in inputs)
    assert "非JSON値".encode("unicode_escape") in inputs[0]


@pytest.mark.parametrize(
    "core",
    [empty(), populated(),
     replace(populated(), nodes=tuple(replace(n, exactness="unresolved") for n in populated().nodes)),
     mixed_inspection()],
    ids=["empty", "duplicate-lanes", "unresolved", "mixed-lanes-exactness-dimensions"],
)
def test_f03_inspection_order_exactness_and_original_object_identity(core):
    for function in entrypoints("build_inspection"):
        actual = function(core)
        assert type(actual) is model.SemanticInspectionResult
        assert actual.structural_tree is core.nodes
        assert actual.role_lanes == tuple(dict.fromkeys(n.role_lane for n in core.nodes))
        assert actual.type_dimensions == tuple((n.type, n.dimensions) for n in core.nodes)
        assert actual.exactness == ("exact" if all(n.exactness == "exact" for n in core.nodes) else "unresolved")


@pytest.mark.parametrize("diagnostics", [[], [{}], [{"code": None}], [{"code": 42}], [{"code": "first"}, {"code": "second"}], [{"message": "ignored"}, {"code": "later"}]])
@pytest.mark.parametrize("core", [empty(), populated()], ids=["empty", "populated"])
def test_f03_rejection_uses_original_first_diagnostic_and_order(core, diagnostics):
    before = copy.deepcopy(diagnostics)
    for function in entrypoints("build_rejection"):
        actual = function(core, diagnostics)
        if diagnostics:
            assert actual == model.SemanticRejection(
                code=str(diagnostics[0].get("code", "SSC_UNRESOLVED_MEANING")),
                source_node_ids=tuple(n.node_id for n in core.nodes),
                spans=tuple((n.provenance[1], n.provenance[2]) for n in core.nodes),
                message_key="semantic_rejection",
            )
        else:
            assert actual is None
        assert diagnostics == before


def outcome(function, *args):
    try:
        return ("result", function(*args))
    except Exception as error:
        return ("error", type(error), error.args)


def missing(owner, name):
    return ("error", AttributeError, (f"'{owner}' object has no attribute '{name}'",))


@pytest.mark.parametrize("name,args,expected", [
    ("semantic_fingerprint", (None,), missing("NoneType", "schema")),
    ("semantic_fingerprint", (SimpleNamespace(schema="s"),), missing("types.SimpleNamespace", "authority")),
    ("build_inspection", (None,), missing("NoneType", "nodes")),
    ("build_inspection", (replace(empty(), nodes=(object(),)),), missing("object", "node_id")),
    ("build_rejection", (None, []), ("result", None)),
    ("build_rejection", (populated(), [None]), missing("NoneType", "get")),
    ("build_rejection", (populated(), [42]), missing("int", "get")),
    ("build_rejection", (replace(populated(), nodes=(replace(populated().nodes[0], provenance=()),)), [{}]),
     ("error", IndexError, ("tuple index out of range",))),
])
def test_f02_f03_malformed_inputs_keep_original_failure_boundary(name, args, expected):
    for function in entrypoints(name):
        assert outcome(function, *args) == expected


def test_f02_circular_json_keeps_original_error():
    recursive = {}
    recursive["self"] = recursive
    core = replace(populated(), lowering_policy=recursive)
    for function in entrypoints("semantic_fingerprint"):
        assert outcome(function, core) == ("error", ValueError, ("Circular reference detected",))


@pytest.mark.parametrize("module_name", MODULES)
def test_f04_signatures_wildcards_and_shared_model_classes(module_name):
    expected = HISTORICAL if module_name == ASSEMBLY else module_name
    module = importlib.import_module(module_name)
    namespace = {}
    exec("from " + module_name + " import *", namespace)
    assert sorted(n for n in namespace if not n.startswith("_")) == EXPORTS[expected]
    for name, signature in SIGNATURES[expected].items():
        assert str(inspect.signature(getattr(module, name))) == signature
    for name, value in vars(model).items():
        if isinstance(value, type) and value.__module__ == model.__name__ and hasattr(module, name):
            assert getattr(module, name) is value


@pytest.mark.parametrize("first", MODULES)
def test_f04_f05_cold_actual_consumer_imports(first):
    consumers = [first, *MODULES, "compiler.staqex.pipeline", "compiler.staqex.qpu_ir",
                 "compiler.staqex.physics_ir_lower", "compiler.staqex.symbolic_ir",
                 "compiler.staqex.backend.qasm.emitter", "compiler.staqex.realization_artifact"]
    result = subprocess.run([sys.executable, "-c", "import importlib; [importlib.import_module(n) for n in " + repr(consumers) + "]"],
                            cwd=ROOT, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
