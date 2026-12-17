# LISS-0604 Phase 1 追加パスと責務

基準 699ee028。compiler/staqex/ 相対。各定義は同名のまま移動。旧窓口の再公開、型解決、保存済みオブジェクト復元を確認する。

## hir_legacy.py

- `hir_analysis/model.py` — _KERNEL_PHASE, LINEAR_CONSUME_KINDS, LINEAR_ALIAS_POLICY, LINEAR_CARRIER_KINDS, _KNOWN_PHASES, _KNOWN_EFFECTS, _LINEAR_DUPLICATE_USE, _LINEAR_IMPLICIT_DISCARD, _UNCOMPUTE_WITNESS_MISSING, HirSpan, HirDecl, HirModule
- `hir_analysis/construction.py` — _span_from, _build_declarations, build_hir, _VERIFIER_DIAGNOSTICS_CODE, verify_hir
- `hir_analysis/linear_state.py` — _LinearUseState, _linear_diag, is_linear_carrier_ty, _is_state_binding, _stmt_binds_state, _is_state_var_alias, _is_zero_reset, _linear_root
- `hir_analysis/control_flow.py` — _check_finiteize_continuous_reuse, _check_reset_stmt, _is_controller_measure_stmt, _consume_controller_measure_wire, _analyze_dynamic_lane_match, _analyze_dynamic_lane_arm_stmts
- `hir_analysis/block_analysis.py` — _linear_scopes, _source_declared_uncompute, _analyze_block
- `hir_analysis/expression_uses.py` — _mark_linear_var_use, _expr_children, _mark_all_linear_vars, _revive_explicit_evolve_outputs, _consume_when_linear_uses, _consume_inspect_linear_uses, _revive_inplace_linear_rebinds
- `hir_analysis/binding.py` — _call_result_is_linear_carrier, _call_moves_linear_args, _consume_transforming_call_linear_args, _tuple_item_introduces_linear, _check_multi_state_bind, _check_state_bind
- `hir_analysis/consumption.py` — _consume_tracing_out_leftovers, _check_measure, _consume_trace_out_call_args, _discard_diags
- `hir_analysis/verification.py` — _user_fun_names, _scopes_with_uncompute_witness, HirLinearVerifier
- `hir_analysis/__init__.py` — 責務別の抽出または再公開

## finite_binder_legacy.py

- `binder_lowering/bounds.py` — MAX_EXPANSION_TERMS, _BINDER_KINDS, _INDEX_ACCESSORS, _INDEX_ACCESS_ERROR, IDENTITY_ACTING_SPACE_UNDETERMINED, _REGISTER_TYPES, _Context, _diagnostic, _register_sizes, _register_size, operator_declared_space, _is_site_free_identity, _inclusive_bounds, _eval_endpoint, _domain_bounds, _raw_binder_bounds, _binder_bounds
- `binder_lowering/indices.py` — _resolve_index, _resolve_accessor, _resolve_bound_index, _lower_metadata_expr, _lower_executable_expr
- `binder_lowering/operators.py` — _fold_operator_terms, _contains_second_quantized, _contains_pauli, _substitute_indices, _static_value, _guard_matches
- `binder_lowering/arrays.py` — _literal_tensor, _collect_float_arrays, _peel_indexed, _lookup_tensor, _slice_tensor
- `binder_lowering/expansion.py` — _binder_values, _lower_binder_ast, _candidate_count, _retained_leaf_count, _accessor_names
- `binder_lowering/metadata.py` — _operator_metadata, lower_finite_binders, identity_acting_space_diagnostics
- `binder_lowering/coefficients.py` — _host_placeholder_keys, merge_host_coefficient_arrays, _nested_tuple_to_lists
- `binder_lowering/executable.py` — lower_finite_binder_operators, _lower_operator_expr, _contains_binder
- `binder_lowering/__init__.py` — 責務別の抽出または再公開

## quantum_semantic_ir_legacy.py

- `quantum_semantics/evidence.py` — SCHEMA_VERSION, Diagnostic, SEMANTIC_LANES, ANCILLA_DISCHARGE_KINDS, SemanticId, SemanticOrigin, Exact, ApproximationRequired, PhysicsEvidenceRef, LinearResourceEvidence
- `quantum_semantics/__init__.py` — __all__
- `quantum_semantics/values.py` — FiniteCarrierEvidence, ActingFactor, ActingSpace, _JointStateValue, PureJointStateValue, DensityJointStateValue, JointStateValue
- `quantum_semantics/module.py` — QuantumSemanticInput, QuantumSemanticLoweringResult, ParameterSymbol, AncillaDischarge, AncillaScope, UncomputeObligation, SemanticRegion, JointValueUse, QuantumSemanticModule
- `quantum_semantics/regions.py` — RegionValidity, _TransformationRegion, UnitaryRegion, IsometryRegion, ChannelRegion, CoherentControlRegion, ProjectorRegion, TimingRegion, SemanticLane, OutcomeIntent, TerminalMeasurementRegion, DynamicMeasurementRegion, DynamicControlRegion
- `quantum_semantics/lowering.py` — _finite_evidence_diagnostics, _physics_node_ids, _exactness_diagnostics, _linear_resource_diagnostics, _semantic_lane, _module_from_lowering_input, _lowering_diagnostics, lower_physics_to_quantum_semantic_ir
- `quantum_semantics/validation.py` — _diagnostic, _defined_identities, _origin_is_incomplete, _report_incomplete_origin, _verify_root, _verify_acting_spaces, _verify_joint_values, _verify_value_uses
- `quantum_semantics/region_validation.py` — _region_signature_diagnostic, _verify_region_references, _verify_unitary, _verify_isometry, _verify_channel, _verify_coherent_control, _verify_terminal_measurement
- `quantum_semantics/dynamic_validation.py` — _verify_dynamic_regions, _report_dynamic_lane_invalid, _verify_slice_d
- `quantum_semantics/verification.py` — _verify_regions, verify_quantum_semantic_ir

## pipeline_legacy.py

- `compilation/result.py` — HARD_CODES, _HARD_CODES, _LOCAL_QSEM_ADVISORY_CODES, _POVM_REJECTION_CODES, CompileResult
- `compilation/diagnostics.py` — _project_povm_observation_rejections, _tag_local_qsem_advisories, _soft_physics_ir, _soft_quantum_semantic_input, _soft_quantum_semantic_ir, _soft_lane_diagnostics
- `compilation/transforms.py` — _surface_transform_plan
- `compilation/timing.py` — _append_dynamic_timing_regions, _make_timing_region_witness
- `compilation/measurement.py` — _append_dynamic_mid_circuit_regions, _controller_measure_bind_name, _make_dynamic_measurement_witness, _make_dynamic_control_witness
- `compilation/provenance.py` — _contains_explicit_evolve, _formal_limit_provenance, _realize_provenance
- `compilation/analysis.py` — _analyze_unit
- `compilation/entrypoints.py` — compile_source, compile_path, analyze_source
- `compilation/__init__.py` — 責務別の抽出または再公開

## scientific_semantic/legacy.py

- `scientific_semantic/limits.py` — QPU_PROJECTION_MAX_QUBITS, MIXTURE_PROJECTION_REJECTION_CODE, MIXTURE_PROJECTION_REJECTION_REASON
- `scientific_semantic/runtime_nodes.py` — build_runtime_execution_plan, _build_runtime_callable_nodes, _build_runtime_dynamic_lane_nodes, _observation_input_name
- `scientific_semantic/products.py` — _direct_product_children, _product_kind, _product_dimensions, _has_bounded_non_unitary_product
- `scientific_semantic/assembly.py` — build_scientific_semantic_ir
- `scientific_semantic/operation_projection.py` — _build_qpu_projection
- `scientific_semantic/evolution_operations.py` — _SUZUKI_OPCODE_MAP, _canonical_suzuki_operations, _finite_evolution_operations
- `scientific_semantic/evolution_policy.py` — _build_lowering_policy, _build_explicit_evolution
- `scientific_semantic/provenance.py` — _source_node_id_for_span, _binder_source_node_ids, _binder_provenance, _symbolic_operator_provenance, _projection_errors, _register_sizes
- `scientific_semantic/realization_records.py` — build_algorithm_plan, _build_finite_realization_record
- `scientific_semantic/roles.py` — _role_for, _type_for, _intent_for, _meaning_kind, _state_role, _has_realize_call
- `scientific_semantic/source_nodes.py` — 責務別の抽出または再公開
- `scientific_semantic/observations.py` — 責務別の抽出または再公開
- `scientific_semantic/operation_inputs.py` — 責務別の抽出または再公開

## backend/qasm/lowering/legacy.py

- `backend/qasm/lowering/capabilities.py` — QASM_TROTTER_STEPS_REQUIRED, QASM_FUNCTION_CALL_UNSUPPORTED, _QASM_FUNCTION_CALL_UNSUPPORTED_MESSAGE, QASM_ROTATION_ANGLE_UNRESOLVED, QASM_EVOLVE_UNTIL_UNSUPPORTED, _QASM_EVOLVE_UNTIL_UNSUPPORTED_MESSAGE, EVOLUTION_TARGET_UNSUPPORTED, EVOLUTION_MAPPING_MISSING, EVOLUTION_BUDGET_EXCEEDED, EVOLUTION_LIMIT_REALIZATION_PENDING, _EVOLUTION_TARGET_UNSUPPORTED_MESSAGE, EvolutionTargetProfile, UNSUPPORTED_LOCAL_DIMENSION, _UNSUPPORTED_LOCAL_DIMENSION_MESSAGE, _QUDIT_TYPE_NAMES
- `backend/qasm/lowering/target_checks.py` — _type_ref_mentions_qudit, qudit_capability_reject, explicit_evolution_capability_reject
- `backend/qasm/lowering/dispatch.py` — lower_unit_to_circuit
- `backend/qasm/lowering/formal_limits.py` — formal_limit_capability_reject, _limit_source_for_bind, _realize_call_for_bind, _profile_from_realize, _limit_formula_parts, _lower_formal_limit
- `backend/qasm/lowering/ast_circuit.py` — _from_ast_patterns
- `backend/qasm/lowering/evolution_circuit.py` — _lower_explicit_evolve, _explicit_target_rejection, _find_operator_binder, _generic_explicit_provenance, _explicit_provenance, _lower_evolve_under
- `backend/qasm/lowering/allocation.py` — register_resource_budget_reject, _rejected_target_circuit, _rejected_resource_budget_circuit
- `backend/qasm/lowering/gate_patterns.py` — _static_register_size, _foreach_apply_call, _dirac_bit, _unitary_gate_name, _rotation_angle
- `backend/qasm/lowering/dag_circuit.py` — _from_dag, _reject_mixture_projection
- `backend/qasm/lowering/static_environment.py` — 責務別の抽出または再公開
- `backend/qasm/lowering/register_expansion.py` — 責務別の抽出または再公開

## runtime/evaluation/legacy_control_binding.py

- `runtime/evaluation/when_binding.py` — bind_when, _matching_arm_body, _append_coin_worlds, _append_ket_worlds, _ctrl_masses, _pat_match

## 呼び出し元

- `finite_binder.py` — from .finite_binder_legacy import *, from .finite_binder_legacy import _collect_float_arrays, _contains_binder, _host_placeholder_keys, _lower_operator_expr
- `hir.py` — from .hir_legacy import *
- `quantum_semantic_ir.py` — from .quantum_semantic_ir_legacy import *
- `pipeline.py` — from .pipeline_legacy import *
- `scientific_semantic_ir.py` — from .scientific_semantic.legacy import MIXTURE_PROJECTION_REJECTION_CODE, MIXTURE_PROJECTION_REJECTION_REASON, QPU_PROJECTION_MAX_QUBITS
- `backend/qasm/lower.py` — from .lowering.legacy import *
- `runtime/evaluation/compatibility.py` — from .execution import execute_legacy_ast_body, from .legacy_control_binding import bind_when
- `scientific_semantic/builder.py` — from . import legacy as _legacy
- `scientific_semantic/realization.py` — from . import legacy as _legacy
- `scientific_semantic/qpu_projection.py` — from . import legacy as _legacy
- `scientific_semantic/runtime_plan.py` — from . import legacy as _legacy
- `backend/qasm/lowering/profiles.py` — from .legacy import EvolutionTargetProfile as _LegacyEvolutionTargetProfile
- `backend/qasm/lowering/ast_compat.py` — from . import legacy as _legacy
- `backend/qasm/lowering/evolution.py` — from . import legacy as _legacy
- `backend/qasm/lowering/preflight.py` — from . import legacy as _legacy
- `backend/qasm/lowering/resources.py` — from . import legacy as _legacy
- `backend/qasm/lowering/semantic.py` — from . import legacy as _legacy
