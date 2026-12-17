# LISS-0604 移行後の参照と対応表

基準 699ee028 と未コミットの実装を比較。M01、M02、M03、M07、M08。静的参照は compiler 配下の Python import（関数内も含む）。テスト候補は旧末尾名または階層名を含む Python ファイル。過去版の固定証拠は別集計。実行時の旧モジュール利用は通常経路と復元経路を分けた。外部利用者は不明。

|旧パス|行数 前→後|定義|静的参照元|テスト候補|
|---|---:|---:|---:|---:|
|ast_nodes_legacy.py|1064 → 3|103|0|2|
|hir_legacy.py|1135 → 49|44|0|2|
|finite_binder_legacy.py|1027 → 46|41|0|3|
|quantum_semantic_ir_legacy.py|1372 → 75|61|0|2|
|pipeline_legacy.py|1096 → 25|21|0|7|
|scientific_semantic/legacy.py|1720 → 7|28|0|7|
|backend/qasm/lowering/legacy.py|1520 → 35|28|0|2|
|runtime/evaluation/legacy_control_binding.py|141 → 11|6|0|4|

旧名からの復元が全8件で必要。通常の公開パイプラインでは全8件のロードを禁止。科学的意味解析では旧モジュールを assembly と共有し、差し替えを維持。when 登録は when_binding に移動。削除候補なし。切戻しは対応する所有元、窓口、テスト投影を一緒に基準版へ戻す。

## ast_nodes_legacy.py

テスト候補 tests/liss_0604_ast_support.py, tests/test_liss_0604_legacy_migration.py

- compiler.staqex.ast_model.atoms — Span, LitInt, LitFloat, LitBool, LitString, Var, Coin, Dirac, KetLit, BraLit, Vacuum, KetSumBinder, NormExpr, SetComprehension, SetPowerDomain
- compiler.staqex.ast_model.expressions — BinOp, Call, WhenArm, WhenExpr, SuperposeArm, SuperposeExpr, Pipe, Lambda, Attr, Hole, UnitConvert, Inspect, TupleExpr, BlockExpr, ListExpr, LetBind, EvolveBody, SuzukiPolicy, EvolveExpr, TensorExpr, UnaryNot, MeasureExpr
- compiler.staqex.ast_model.operators — OpPauli, OpNumber, OpQuadrature, OpGridQuad, OpLit, OpIdentity, OpBin, OpPow, OpHop, OpVar, OpAttr, OpCall, OpIndexed, BinderOrigin, OpBinder
- compiler.staqex.ast_model.types — TypeRef, IndexDomain, RevDomain
- compiler.staqex.ast_model.statements — StateBind, Measure, Snapshot, ReturnStmt, ExprStmt, ForEachStmt, DynamicQpuStmt, MatchArm, MatchStmt, ResetStmt, Block
- compiler.staqex.ast_model.declarations — Param, MainDecl, FieldDecl, EnumDecl, StructDecl, AssignStmt, ClassDecl, NamespaceDecl, InterfaceDecl, ImplDecl, FunDecl, ModuleInfoDecl, PackageDecl, ImportDecl, EnumUseDecl
- compiler.staqex.ast_model.scientific — ScientificScopeContract, ScientificScopeDecl, H1ParameterDecl, H1OperatorDecl, H1BasisDecl, H1CoordinateDecl, H1RealizeDecl, H1Prepare, H1Evolve, H1Observable, H1Measure, H1Mixture, H1Superposition, H1CoherentControl, H1DynamicControl, H1TraceOut, H1Uncompute, TheoryDecl, ExperimentDecl, DiscretizationDecl, DiscretizationBridgeDecl
- compiler.staqex.ast_model — CompilationUnit

定数・別名・再公開（基準のトップレベル）

- `from __future__ import annotations`
- `from dataclasses import dataclass, field`
- `from typing import Any, Literal, Union`
- `Visibility`
- `OpExpr`
- `Expr`
- `Stmt`

## hir_legacy.py

テスト候補 tests/liss_0604_history.py, tests/test_liss_0604_legacy_migration.py

- compiler.staqex.hir_analysis.model — HirSpan, HirDecl, HirModule
- compiler.staqex.hir_analysis.construction — _span_from, _build_declarations, build_hir, verify_hir
- compiler.staqex.hir_analysis.linear_state — _LinearUseState, _linear_diag, is_linear_carrier_ty, _is_state_binding, _stmt_binds_state, _is_state_var_alias, _is_zero_reset, _linear_root
- compiler.staqex.hir_analysis.control_flow — _check_finiteize_continuous_reuse, _check_reset_stmt, _is_controller_measure_stmt, _consume_controller_measure_wire, _analyze_dynamic_lane_match, _analyze_dynamic_lane_arm_stmts
- compiler.staqex.hir_analysis.block_analysis — _linear_scopes, _source_declared_uncompute, _analyze_block
- compiler.staqex.hir_analysis.expression_uses — _mark_linear_var_use, _expr_children, _mark_all_linear_vars, _revive_explicit_evolve_outputs, _consume_when_linear_uses, _consume_inspect_linear_uses, _revive_inplace_linear_rebinds
- compiler.staqex.hir_analysis.binding — _call_result_is_linear_carrier, _call_moves_linear_args, _consume_transforming_call_linear_args, _tuple_item_introduces_linear, _check_multi_state_bind, _check_state_bind
- compiler.staqex.hir_analysis.consumption — _consume_tracing_out_leftovers, _check_measure, _consume_trace_out_call_args, _discard_diags
- compiler.staqex.hir_analysis.verification — _user_fun_names, _scopes_with_uncompute_witness, HirLinearVerifier

定数・別名・再公開（基準のトップレベル）

- `from __future__ import annotations`
- `from dataclasses import dataclass, field`
- `from types import MappingProxyType`
- `from typing import Any, Mapping`
- `from .ast_nodes import Attr, BinOp, Block, Call, Coin, CompilationUnit, Dirac, DynamicQpuStmt, EvolveExpr, ForEachStmt, FunDecl, Inspect, KetLit, ListExpr, MatchStmt, Measure, MeasureExpr, Pipe, ResetStmt, ReturnStmt, ScientificScopeContract, Span, StateBind, TensorExpr, TupleExpr, UnaryNot, Vacuum, Var, WhenExpr, SuperposeExpr`
- `from .typecheck import Ty, TypeChecker`
- `from .runtime.uncompute import LINEAR_UNCOMPUTE_AMPLITUDE_TOL`
- `_KERNEL_PHASE`
- `LINEAR_CONSUME_KINDS`
- `LINEAR_ALIAS_POLICY`
- `LINEAR_CARRIER_KINDS`
- `_KNOWN_PHASES`
- `_KNOWN_EFFECTS`
- `_LINEAR_DUPLICATE_USE`
- `_LINEAR_IMPLICIT_DISCARD`
- `_UNCOMPUTE_WITNESS_MISSING`
- `_VERIFIER_DIAGNOSTICS_CODE`

## finite_binder_legacy.py

テスト候補 tests/liss_0604_history.py, tests/test_finite_binder_compatibility_facade.py, tests/test_liss_0604_legacy_migration.py

- compiler.staqex.binder_lowering.bounds — _Context, _diagnostic, _register_sizes, _register_size, operator_declared_space, _is_site_free_identity, _inclusive_bounds, _eval_endpoint, _domain_bounds, _raw_binder_bounds, _binder_bounds
- compiler.staqex.binder_lowering.indices — _resolve_index, _resolve_accessor, _resolve_bound_index, _lower_metadata_expr, _lower_executable_expr
- compiler.staqex.binder_lowering.operators — _fold_operator_terms, _contains_second_quantized, _contains_pauli, _substitute_indices, _static_value, _guard_matches
- compiler.staqex.binder_lowering.arrays — _literal_tensor, _collect_float_arrays, _peel_indexed, _lookup_tensor, _slice_tensor
- compiler.staqex.binder_lowering.expansion — _binder_values, _lower_binder_ast, _candidate_count, _retained_leaf_count, _accessor_names
- compiler.staqex.binder_lowering.metadata — _operator_metadata, lower_finite_binders, identity_acting_space_diagnostics
- compiler.staqex.binder_lowering.coefficients — _host_placeholder_keys, merge_host_coefficient_arrays, _nested_tuple_to_lists
- compiler.staqex.binder_lowering.executable — lower_finite_binder_operators, _lower_operator_expr, _contains_binder

定数・別名・再公開（基準のトップレベル）

- `from __future__ import annotations`
- `from dataclasses import dataclass, field`
- `from typing import Any, Mapping, Sequence`
- `from .ast_nodes import Call, CompilationUnit, IndexDomain, ListExpr, LitFloat, LitInt, LitString, OpBin, OpBinder, OpCall, OpExpr, OpIdentity, OpIndexed, OpLit, OpPauli, OpVar, RevDomain, StateBind, TypeRef, Var`
- `from .second_quantization import SecondQuantizationMappingError, jordan_wigner_map`
- `from .kernel_literals import RELATIONAL as _GUARD_OPERATORS`
- `MAX_EXPANSION_TERMS`
- `_BINDER_KINDS`
- `_INDEX_ACCESSORS`
- `_INDEX_ACCESS_ERROR`
- `IDENTITY_ACTING_SPACE_UNDETERMINED`
- `_REGISTER_TYPES`

## quantum_semantic_ir_legacy.py

テスト候補 tests/liss_0604_history.py, tests/test_liss_0604_legacy_migration.py

- compiler.staqex.quantum_semantics.evidence — SemanticId, SemanticOrigin, Exact, ApproximationRequired, PhysicsEvidenceRef, LinearResourceEvidence
- compiler.staqex.quantum_semantics.values — FiniteCarrierEvidence, ActingFactor, ActingSpace, _JointStateValue, PureJointStateValue, DensityJointStateValue
- compiler.staqex.quantum_semantics.module — QuantumSemanticInput, QuantumSemanticLoweringResult, ParameterSymbol, AncillaDischarge, AncillaScope, UncomputeObligation, JointValueUse, QuantumSemanticModule
- compiler.staqex.quantum_semantics.regions — RegionValidity, _TransformationRegion, UnitaryRegion, IsometryRegion, ChannelRegion, CoherentControlRegion, ProjectorRegion, TimingRegion, SemanticLane, OutcomeIntent, TerminalMeasurementRegion, DynamicMeasurementRegion, DynamicControlRegion
- compiler.staqex.quantum_semantics.lowering — _finite_evidence_diagnostics, _physics_node_ids, _exactness_diagnostics, _linear_resource_diagnostics, _semantic_lane, _module_from_lowering_input, _lowering_diagnostics, lower_physics_to_quantum_semantic_ir
- compiler.staqex.quantum_semantics.validation — _diagnostic, _defined_identities, _origin_is_incomplete, _report_incomplete_origin, _verify_root, _verify_acting_spaces, _verify_joint_values, _verify_value_uses
- compiler.staqex.quantum_semantics.region_validation — _region_signature_diagnostic, _verify_region_references, _verify_unitary, _verify_isometry, _verify_channel, _verify_coherent_control, _verify_terminal_measurement
- compiler.staqex.quantum_semantics.dynamic_validation — _verify_dynamic_regions, _report_dynamic_lane_invalid, _verify_slice_d
- compiler.staqex.quantum_semantics.verification — _verify_regions, verify_quantum_semantic_ir

定数・別名・再公開（基準のトップレベル）

- `from __future__ import annotations`
- `from dataclasses import dataclass, field`
- `from typing import Any`
- `SCHEMA_VERSION`
- `Diagnostic`
- `SEMANTIC_LANES`
- `ANCILLA_DISCHARGE_KINDS`
- `__all__`
- `JointStateValue`
- `SemanticRegion`

## pipeline_legacy.py

テスト候補 tests/liss_0604_history.py, tests/test_liss_0583_repair_boundary_migration_red.py, tests/test_liss_0591_consumers_red.py, tests/test_liss_0592_boundary_red.py, tests/test_liss_0592_serialization_red.py, tests/test_liss_0594_unitarity_family_red.py, tests/test_liss_0604_legacy_migration.py

- compiler.staqex.compilation.result — CompileResult
- compiler.staqex.compilation.diagnostics — _project_povm_observation_rejections, _tag_local_qsem_advisories, _soft_physics_ir, _soft_quantum_semantic_input, _soft_quantum_semantic_ir, _soft_lane_diagnostics
- compiler.staqex.compilation.transforms — _surface_transform_plan
- compiler.staqex.compilation.timing — _append_dynamic_timing_regions, _make_timing_region_witness
- compiler.staqex.compilation.measurement — _append_dynamic_mid_circuit_regions, _controller_measure_bind_name, _make_dynamic_measurement_witness, _make_dynamic_control_witness
- compiler.staqex.compilation.provenance — _contains_explicit_evolve, _formal_limit_provenance, _realize_provenance
- compiler.staqex.compilation.analysis — _analyze_unit
- compiler.staqex.compilation.entrypoints — compile_source, compile_path, analyze_source

定数・別名・再公開（基準のトップレベル）

- `from __future__ import annotations`
- `from dataclasses import dataclass, field, replace`
- `from pathlib import Path`
- `from types import MappingProxyType`
- `from typing import Any, Mapping`
- `from .ast_nodes import Call, CompilationUnit, DiscretizationBridgeDecl, DiscretizationDecl, DynamicQpuStmt, ExprStmt, MatchStmt, Measure, MeasureExpr, StateBind, EvolveExpr, Var, WhenExpr, ScientificScopeDecl, ScientificScopeContract`
- `from .finite_binder import IDENTITY_ACTING_SPACE_UNDETERMINED`
- `from .early_collapse import check_early_collapse`
- `from .lexer import Lexer`
- `from .modules import load_module_graph, merge_modules`
- `from .source_port import SourcePort`
- `from .nested_when import check_nested_when`
- `from .parser import ParseError, Parser`
- `from .physical_axioms import check_physical_axioms`
- `from .symbolic_ir import build_symbolic_compatibility_view, build_symbolic_ir`
- `from .scientific_scopes import resolve_scientific_scopes`
- `from .workflow_surface import WorkflowContract, resolve_workflow_contracts`
- `from .continuous_lowering import GridHamiltonian, lower_discretization_bridges`
- `from .discretization import DiscretizationBridge, DiscretizationContract, resolve_discretization_bridges, resolve_discretization_contracts`
- `from .mixed_state import MixedStateContract, resolve_mixed_state_contracts`
- `from .measurement import POVMContract, resolve_measurement_contracts`
- `from .qpu_ir import build_qpu_ir, qpu_ir_diagnostics`
- `from .hir import build_hir`
- `from .physics_ir import PhysicsModule`
- `from .h1_authoring import H1PlanStep, H1StateTransformPlan`
- `from .physics_ir import SourceOrigin`
- `from .physics_ir_lower import lower_hir_to_physics_ir, verify_lowered_physics_ir`
- `from .quantum_semantic_ir import QuantumSemanticInput, QuantumSemanticModule, TimingRegion, DynamicMeasurementRegion, DynamicControlRegion, ActingFactor, ActingSpace, RegionValidity, SemanticId, SemanticOrigin, lower_physics_to_quantum_semantic_ir`
- `from .typecheck import TypeChecker`
- `from .algorithm_plan_ir import AlgorithmPlanModule`
- `from .unitarity_check import check_unitarity`
- `from .dynamic_capability import reuse_demand_diagnostics`
- `from .scientific_semantic_ir import ScientificSemanticIR, SemanticInspectionResult, SemanticRejection, build_algorithm_plan, build_inspection, build_rejection, build_scientific_semantic_ir`
- `HARD_CODES`
- `_HARD_CODES`
- `_LOCAL_QSEM_ADVISORY_CODES`
- `_POVM_REJECTION_CODES`

## scientific_semantic/legacy.py

テスト候補 tests/liss_0590_guard_support.py, tests/liss_0591_guard_support.py, tests/liss_0604_history.py, tests/test_liss_0445_consumer_migration_red.py, tests/test_liss_0582_public_import_repair_red.py, tests/test_liss_0593_pure_families_red.py, tests/test_liss_0604_legacy_migration.py

- compiler.staqex.scientific_semantic.runtime_nodes — build_runtime_execution_plan, _build_runtime_callable_nodes, _build_runtime_dynamic_lane_nodes, _observation_input_name
- compiler.staqex.scientific_semantic.products — _direct_product_children, _product_kind, _product_dimensions, _has_bounded_non_unitary_product
- compiler.staqex.scientific_semantic.assembly — build_scientific_semantic_ir
- compiler.staqex.scientific_semantic.operation_projection — _build_qpu_projection
- compiler.staqex.scientific_semantic.evolution_operations — _canonical_suzuki_operations, _finite_evolution_operations
- compiler.staqex.scientific_semantic.evolution_policy — _build_lowering_policy, _build_explicit_evolution
- compiler.staqex.scientific_semantic.provenance — _source_node_id_for_span, _binder_source_node_ids, _binder_provenance, _symbolic_operator_provenance, _projection_errors, _register_sizes
- compiler.staqex.scientific_semantic.realization_records — build_algorithm_plan, _build_finite_realization_record
- compiler.staqex.scientific_semantic.roles — _role_for, _type_for, _intent_for, _meaning_kind, _state_role, _has_realize_call

定数・別名・再公開（基準のトップレベル）

- `from __future__ import annotations`
- `from dataclasses import dataclass, field, replace`
- `import hashlib`
- `import json`
- `from typing import TYPE_CHECKING, Any, NamedTuple`
- `from ..ast_nodes import BinOp, Call, EvolveExpr, ExprStmt, ForEachStmt, KetLit, LitFloat, LitInt, Measure, Inspect, OpBin, StateBind, TensorExpr, Var`
- `from ..backend.qasm.trotter import TrotterError, compile_hamiltonian, eval_time_expr, resolve_suzuki_order, resolve_suzuki_steps`
- `from ..finite_binder import lower_finite_binder_operators, lower_finite_binders`
- `from ..backend.qasm.trotter import suzuki_gates`
- `from ..stdlib.prelude import PRELUDE_CONSTANTS`
- `from .model import CanonicalQpuOperation, CanonicalQpuProjection, FiniteRealizationRecord, IdealMeaning, RealizationProvenance, RuntimeBinderNode, RuntimeCallableNode, RuntimeControlNode, RuntimeDynamicLaneNode, RuntimeEvolutionNode, RuntimeExecutionPlan, RuntimePlanNode, RuntimeTransformationNode, ScientificSemanticIR, SemanticInspectionResult, SemanticNode, SemanticProvenance, SemanticRejection, SemanticRelation`
- `QPU_PROJECTION_MAX_QUBITS`
- `MIXTURE_PROJECTION_REJECTION_CODE`
- `MIXTURE_PROJECTION_REJECTION_REASON`
- `from .fingerprint import semantic_fingerprint`
- `_SUZUKI_OPCODE_MAP`
- `from .builder import build_inspection`
- `from .builder import build_rejection`

## backend/qasm/lowering/legacy.py

テスト候補 tests/liss_0604_history.py, tests/test_liss_0604_legacy_migration.py

- compiler.staqex.backend.qasm.lowering.capabilities — EvolutionTargetProfile
- compiler.staqex.backend.qasm.lowering.target_checks — _type_ref_mentions_qudit, qudit_capability_reject, explicit_evolution_capability_reject
- compiler.staqex.backend.qasm.lowering.dispatch — lower_unit_to_circuit
- compiler.staqex.backend.qasm.lowering.formal_limits — formal_limit_capability_reject, _limit_source_for_bind, _realize_call_for_bind, _profile_from_realize, _limit_formula_parts, _lower_formal_limit
- compiler.staqex.backend.qasm.lowering.ast_circuit — _from_ast_patterns
- compiler.staqex.backend.qasm.lowering.evolution_circuit — _lower_explicit_evolve, _explicit_target_rejection, _find_operator_binder, _generic_explicit_provenance, _explicit_provenance, _lower_evolve_under
- compiler.staqex.backend.qasm.lowering.allocation — register_resource_budget_reject, _rejected_target_circuit, _rejected_resource_budget_circuit
- compiler.staqex.backend.qasm.lowering.gate_patterns — _static_register_size, _foreach_apply_call, _dirac_bit, _unitary_gate_name, _rotation_angle
- compiler.staqex.backend.qasm.lowering.dag_circuit — _from_dag, _reject_mixture_projection

定数・別名・再公開（基準のトップレベル）

- `from __future__ import annotations`
- `from dataclasses import dataclass`
- `import re`
- `from ....ast_nodes import Attr, BinOp, Call, Coin, CompilationUnit, Dirac, EvolveExpr, Expr, ExprStmt, ForEachStmt, FunDecl, KetLit, LitFloat, LitInt, Measure, OpExpr, StateBind, Span, SuzukiPolicy, TupleExpr, TypeRef, UnitConvert, Var, WhenExpr`
- `from ....ast_nodes import OpBin, OpBinder`
- `from ....ir.dag import Dag, lower_source_ast`
- `from ....second_quantization import SecondQuantizationMappingError, resolve_mapping_expr`
- `from ....finite_binder import lower_finite_binder_operators`
- `from ..circuit import Circuit, Gate`
- `from ..trotter import TrotterError, compile_hamiltonian, eval_time_expr, suzuki_gates, resolve_suzuki_order, resolve_suzuki_steps`
- `from ....static_hilbert import MVP_MAX_LOGICAL_QUBITS`
- `from ....kernel_literals import SECOND_QUANTIZED_FAMILIES as _SECOND_QUANTIZED_FAMILIES`
- `from ....scientific_semantic.legacy import MIXTURE_PROJECTION_REJECTION_CODE, MIXTURE_PROJECTION_REJECTION_REASON`
- `QASM_TROTTER_STEPS_REQUIRED`
- `QASM_FUNCTION_CALL_UNSUPPORTED`
- `_QASM_FUNCTION_CALL_UNSUPPORTED_MESSAGE`
- `QASM_ROTATION_ANGLE_UNRESOLVED`
- `QASM_EVOLVE_UNTIL_UNSUPPORTED`
- `_QASM_EVOLVE_UNTIL_UNSUPPORTED_MESSAGE`
- `EVOLUTION_TARGET_UNSUPPORTED`
- `EVOLUTION_MAPPING_MISSING`
- `EVOLUTION_BUDGET_EXCEEDED`
- `EVOLUTION_LIMIT_REALIZATION_PENDING`
- `_EVOLUTION_TARGET_UNSUPPORTED_MESSAGE`
- `UNSUPPORTED_LOCAL_DIMENSION`
- `_UNSUPPORTED_LOCAL_DIMENSION_MESSAGE`
- `_QUDIT_TYPE_NAMES`

## runtime/evaluation/legacy_control_binding.py

テスト候補 tests/liss_0583_guard_support.py, tests/liss_0604_history.py, tests/test_liss_0580_legacy_when_binding_red.py, tests/test_liss_0604_legacy_migration.py

- compiler.staqex.runtime.evaluation.when_binding — bind_when, _matching_arm_body, _append_coin_worlds, _append_ket_worlds, _ctrl_masses, _pat_match

定数・別名・再公開（基準のトップレベル）

- `from __future__ import annotations`
- `import cmath`
- `from typing import Any`
- `from ...ast_nodes import Coin, Expr, KetLit, LitBool, LitFloat, LitInt, Var, WhenExpr`
- `from ..joint import EPS, Joint, World, _coalesce`
- `from ..quantum_ops import ket_support`
- `from .context import EvaluatorContext`
- `from .errors import KernelError`
- `from .values import evaluate_value`

## Review Summary / 引き継ぎ

2026-12-17 Feature Path、LISS-0604 M01–M08。人間が8件の定義元変更と旧→新互換、最終検証までの AI 委任を承認。host 実装、same_context レビュー。Phase 1 の承認、補正と再現結果は Issue と trace に記録。Phase 2 Green 受入れ、Phase 3 レビュー受入れ。独立レビューは行っていない。

- AST 103クラスと残り229定義を移行。後者219件は元の構文木と一致。10件は関数内 import の追加、相対深度の調整または5ヘルパーへの抽出。引数と戻り先を確認し、抽出した本体の再展開と import 差分の正規化で10件とも一致。
- 旧データの参照先、公開窓口、旧窓口の同一性を検査。新版の保存データを旧版で読むことは保証しない。build_algorithm_plan の AlgorithmPlanModule は以前から TYPE_CHECKING のみで、単独の get_type_hints では解決できない。今回の仕様では変更しない。
- 新設71ファイル中、QASM ast_circuit.py 352行はレジスタ割当と拒否時の状態を同じ関数内に維持。環境構築と反復展開は分離した。evolution_circuit.py 310行は時間発展に共通する命令列生成と診断順序を維持。その他は300行以下。
- 旧パスへの通常利用は検査した範囲で0。旧版の復元用参照は全8件に残る。科学的意味解析のモックは旧名を使う。旧版履歴検査も残る。削除判断は人間に留保。

## 検証と再開

codex/liss-0604-legacy-migration、基準 699ee028189ed1282a018d34733395e52b07bcd3、Darwin arm64、Python 3.12.6。履歴付き複製に compiler と tests の差分110パスを反映し、実行後に作業ツリーとバイト一致を確認。ソートした各パス、空白、SHA-256、改行を連結した SHA-256 は 46d400cdc09867b3dab1dd7c322a776319e78b1492904f34edddd4cd2ecdca15。既存テンプレート変更とローカルの投影マーカーは複製対象外。

- 重点 LISS-0604 33/33。関連 0590–0592 複製121件、0596回帰124件、0594回帰35件が成功。全体と重複する。
- 全体 python3.12 -m pytest tests/ -q は 3785/3785、除外なし。途中の全体失敗は31件から3件、1件、0件へ。旧所有元の照合と複製環境の不足を修正。過去の固定証拠は維持。
- spec_verification 161/161、Active-Red 0、文書 lifecycle と git diff --check 成功。最終作業ツリー検証を受入れ。
- 未コミット。次は明示承認後に本件だけをコミットし、その実 SHA で全 blocking を再実行する。完了判定、配送、削除は未実施。

Human authorization received for the LISS-0604 local commit and all blocking checks on its SHA. Retain all eight compatibility paths. No delivery authorized.
