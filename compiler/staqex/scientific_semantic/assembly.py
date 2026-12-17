"""Scientific semantic assembly."""

from __future__ import annotations
from dataclasses import dataclass, field, replace
import hashlib
import json
from typing import TYPE_CHECKING, Any, NamedTuple
if TYPE_CHECKING:
    from ..algorithm_plan_ir import AlgorithmPlanModule
from ..ast_nodes import (
    BinOp,
    Call,
    EvolveExpr,
    ExprStmt,
    ForEachStmt,
    KetLit,
    LitFloat,
    LitInt,
    Measure,
    Inspect,
    OpBin,
    StateBind,
    TensorExpr,
    Var,
)
from ..backend.qasm.trotter import (
    TrotterError,
    compile_hamiltonian,
    eval_time_expr,
    resolve_suzuki_order,
    resolve_suzuki_steps,
)
from ..finite_binder import lower_finite_binder_operators, lower_finite_binders
from ..backend.qasm.trotter import suzuki_gates
from ..stdlib.prelude import PRELUDE_CONSTANTS
from .model import (
    CanonicalQpuOperation,
    CanonicalQpuProjection,
    FiniteRealizationRecord,
    IdealMeaning,
    RealizationProvenance,
    RuntimeBinderNode,
    RuntimeCallableNode,
    RuntimeControlNode,
    RuntimeDynamicLaneNode,
    RuntimeEvolutionNode,
    RuntimeExecutionPlan,
    RuntimePlanNode,
    RuntimeTransformationNode,
    ScientificSemanticIR,
    SemanticInspectionResult,
    SemanticNode,
    SemanticProvenance,
    SemanticRejection,
    SemanticRelation,
)
from .fingerprint import semantic_fingerprint
from .builder import build_inspection
from .builder import build_rejection
from .source_nodes import _collect_source_nodes
from .observations import _collect_observations
from .operation_inputs import _operation_inputs
from .limits import (
    QPU_PROJECTION_MAX_QUBITS,
    MIXTURE_PROJECTION_REJECTION_CODE,
    MIXTURE_PROJECTION_REJECTION_REASON,
)
from .runtime_nodes import (
    build_runtime_execution_plan,
    _build_runtime_callable_nodes,
    _build_runtime_dynamic_lane_nodes,
    _observation_input_name,
)
from .products import (
    _direct_product_children,
    _product_kind,
    _product_dimensions,
    _has_bounded_non_unitary_product,
)
from .operation_projection import _build_qpu_projection
from .evolution_operations import (
    _SUZUKI_OPCODE_MAP,
    _canonical_suzuki_operations,
    _finite_evolution_operations,
)
from .evolution_policy import _build_lowering_policy, _build_explicit_evolution
from .provenance import (
    _source_node_id_for_span,
    _binder_source_node_ids,
    _binder_provenance,
    _symbolic_operator_provenance,
    _projection_errors,
    _register_sizes,
)
from .realization_records import build_algorithm_plan, _build_finite_realization_record
from .roles import (
    _role_for,
    _type_for,
    _intent_for,
    _meaning_kind,
    _state_role,
    _has_realize_call,
)


def build_scientific_semantic_ir(
    unit: Any, *, source_id: str = "<memory>"
) -> ScientificSemanticIR:
    """Build a structural, source-derived projection from the parsed unit."""

    nodes, source_node_ids = _collect_source_nodes(unit)

    if any(node.meaning_kind == "interference" for node in nodes):
        relation_kind = "interference"
    elif any(node.kind == "WhenExpr" for node in nodes):
        relation_kind = "mixture"
    elif any("Binder" in node.kind or node.kind in {"Sigma", "Pi"} for node in nodes):
        relation_kind = "binder"
    else:
        relation_kind = "source"
    core = ScientificSemanticIR(
        schema="ssc-semantic-v1",
        authority="scientific_semantic_ir",
        source_id=source_id,
        nodes=tuple(nodes),
        relations=(SemanticRelation(relation_kind, tuple(node.node_id for node in nodes)),),
        has_explicit_realize=_has_realize_call(unit),
    )
    (
        observation_contracts,
        measurement_envelopes,
        observation_mappings,
        observation_algebra,
        povm_observation_requests,
    ) = _collect_observations(unit, source_node_ids, source_id)

    binder_lowering, binder_diagnostics = lower_finite_binders(unit)
    realize_source_node_id, finite_realization_record, realization_errors = (
        _build_finite_realization_record(unit, core)
    )
    result = ScientificSemanticIR(
        schema=core.schema,
        authority=core.authority,
        source_id=core.source_id,
        nodes=core.nodes,
        relations=core.relations,
        has_explicit_realize=core.has_explicit_realize,
        qpu_projection=_build_qpu_projection(unit, core),
        lowering_policy=_build_lowering_policy(unit, core),
        explicit_evolution=_build_explicit_evolution(unit, core),
        binder_lowering=binder_lowering or None,
        binder_source_node_ids=_binder_source_node_ids(unit, core),
        binder_provenance=_binder_provenance(unit, core),
        symbolic_operator_provenance=_symbolic_operator_provenance(unit, core),
        projection_errors=tuple(
            dict.fromkeys(
                (
                    *_projection_errors(unit, core, binder_diagnostics),
                    *realization_errors,
                )
            )
        ),
        source_unit_identity=id(unit),
        realize_source_node_id=realize_source_node_id,
        finite_realization_record=finite_realization_record,
        observation_contracts=observation_contracts,
        measurement_envelopes=measurement_envelopes,
        observation_mappings=observation_mappings,
        observation_algebra=observation_algebra,
        povm_observation_requests=povm_observation_requests,
    )
    ideal_payload = json.dumps(
        {
            "nodes": [
                (
                    node.node_id,
                    node.kind,
                    node.children,
                    node.role_lane,
                    node.type,
                    node.dimensions,
                    node.exactness,
                    node.intent,
                    node.provenance,
                    node.meaning_kind,
                    node.state_role,
                    node.child_source_node_ids,
                    node.control_source_node_id,
                    node.branch_rules,
                    node.phase_metadata,
                    node.branch_relationship,
                    node.product_kind,
                )
                for node in result.nodes
            ],
            "relations": result.relations,
        },
        sort_keys=True,
        default=str,
        separators=(",", ":"),
    ).encode("utf-8")
    return replace(
        result,
        ideal_meaning=IdealMeaning(hashlib.sha256(ideal_payload).hexdigest()),
    )
