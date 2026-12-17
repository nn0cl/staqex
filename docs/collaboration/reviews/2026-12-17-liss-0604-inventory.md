# LISS-0604 移行前の依存関係

基準は main 699ee028、CPython 3.12。git ls-files compiler の Python ファイルを ast.parse し、関数内を含む import / from import の相対名を解決した。直接参照はファイル単位。間接候補は逆方向に到達するモジュール集合から直接参照と自己を除いた件数。実行時の利用を証明する値ではない。各定義の行はデコレータを除く開始位置。pickle はクラス自体の直列化に旧モジュール名が含まれるかを確認した。外部の保存データは未調査。

## compiler/staqex/ast_nodes_legacy.py

- 1064 行、クラス 103、関数 0、pickle 旧名 103。間接候補 167。
- SHA-256 `41979816eecebec8294e8cd9a79d7f2a4df36b1c74c526aaab0df128cab88806`
- 直接参照 `compiler/staqex/ast_nodes.py`

| 定義 | 行 | 種類 |
|---|---:|---|
| `Span` | 17 | class |
| `LitInt` | 26 | class |
| `LitFloat` | 32 | class |
| `LitBool` | 38 | class |
| `LitString` | 44 | class |
| `Var` | 50 | class |
| `Coin` | 56 | class |
| `Dirac` | 61 | class |
| `KetLit` | 67 | class |
| `BraLit` | 75 | class |
| `Vacuum` | 83 | class |
| `KetSumBinder` | 88 | class |
| `NormExpr` | 105 | class |
| `SetComprehension` | 118 | class |
| `SetPowerDomain` | 136 | class |
| `BinOp` | 150 | class |
| `Call` | 158 | class |
| `WhenArm` | 167 | class |
| `WhenExpr` | 175 | class |
| `SuperposeArm` | 182 | class |
| `SuperposeExpr` | 192 | class |
| `Pipe` | 203 | class |
| `Lambda` | 210 | class |
| `Attr` | 219 | class |
| `Hole` | 228 | class |
| `UnitConvert` | 235 | class |
| `Inspect` | 244 | class |
| `TupleExpr` | 253 | class |
| `BlockExpr` | 261 | class |
| `ListExpr` | 270 | class |
| `LetBind` | 278 | class |
| `EvolveBody` | 287 | class |
| `SuzukiPolicy` | 294 | class |
| `EvolveExpr` | 305 | class |
| `OpPauli` | 321 | class |
| `OpNumber` | 330 | class |
| `OpQuadrature` | 337 | class |
| `OpGridQuad` | 345 | class |
| `OpLit` | 353 | class |
| `OpIdentity` | 361 | class |
| `OpBin` | 370 | class |
| `OpPow` | 378 | class |
| `OpHop` | 385 | class |
| `OpVar` | 394 | class |
| `OpAttr` | 402 | class |
| `OpCall` | 411 | class |
| `OpIndexed` | 420 | class |
| `BinderOrigin` | 429 | class |
| `OpBinder` | 438 | class |
| `TensorExpr` | 469 | class |
| `UnaryNot` | 478 | class |
| `MeasureExpr` | 486 | class |
| `TypeRef` | 498 | class |
| `IndexDomain` | 508 | class |
| `RevDomain` | 517 | class |
| `StateBind` | 563 | class |
| `Measure` | 583 | class |
| `Snapshot` | 593 | class |
| `ReturnStmt` | 600 | class |
| `ExprStmt` | 608 | class |
| `ForEachStmt` | 616 | class |
| `DynamicQpuStmt` | 626 | class |
| `MatchArm` | 636 | class |
| `MatchStmt` | 645 | class |
| `ResetStmt` | 657 | class |
| `Block` | 683 | class |
| `Param` | 692 | class |
| `MainDecl` | 698 | class |
| `FieldDecl` | 706 | class |
| `EnumDecl` | 718 | class |
| `StructDecl` | 735 | class |
| `AssignStmt` | 752 | class |
| `ClassDecl` | 761 | class |
| `NamespaceDecl` | 779 | class |
| `InterfaceDecl` | 788 | class |
| `ImplDecl` | 795 | class |
| `FunDecl` | 803 | class |
| `ModuleInfoDecl` | 822 | class |
| `PackageDecl` | 836 | class |
| `ImportDecl` | 842 | class |
| `EnumUseDecl` | 851 | class |
| `ScientificScopeContract` | 859 | class |
| `ScientificScopeDecl` | 870 | class |
| `H1ParameterDecl` | 887 | class |
| `H1OperatorDecl` | 896 | class |
| `H1BasisDecl` | 910 | class |
| `H1CoordinateDecl` | 920 | class |
| `H1RealizeDecl` | 931 | class |
| `H1Prepare` | 939 | class |
| `H1Evolve` | 947 | class |
| `H1Observable` | 955 | class |
| `H1Measure` | 961 | class |
| `H1Mixture` | 967 | class |
| `H1Superposition` | 975 | class |
| `H1CoherentControl` | 983 | class |
| `H1DynamicControl` | 991 | class |
| `H1TraceOut` | 999 | class |
| `H1Uncompute` | 1007 | class |
| `TheoryDecl` | 1015 | class |
| `ExperimentDecl` | 1027 | class |
| `DiscretizationDecl` | 1037 | class |
| `DiscretizationBridgeDecl` | 1046 | class |
| `CompilationUnit` | 1056 | class |

## compiler/staqex/backend/qasm/lowering/legacy.py

- 1520 行、クラス 1、関数 27、pickle 旧名 1。間接候補 16。
- SHA-256 `26ff051ff2918eaf1cf9473732d1a5e7e539bb730d7cb10ccb611f5bc9b33b89`
- 直接参照 `compiler/staqex/backend/qasm/lower.py`, `compiler/staqex/backend/qasm/lowering/ast_compat.py`, `compiler/staqex/backend/qasm/lowering/evolution.py`, `compiler/staqex/backend/qasm/lowering/preflight.py`, `compiler/staqex/backend/qasm/lowering/profiles.py`, `compiler/staqex/backend/qasm/lowering/resources.py`, `compiler/staqex/backend/qasm/lowering/semantic.py`

| 定義 | 行 | 種類 |
|---|---:|---|
| `EvolutionTargetProfile` | 91 | class |
| `_type_ref_mentions_qudit` | 116 | def |
| `qudit_capability_reject` | 124 | def |
| `explicit_evolution_capability_reject` | 148 | def |
| `lower_unit_to_circuit` | 257 | def |
| `formal_limit_capability_reject` | 282 | def |
| `_limit_source_for_bind` | 358 | def |
| `_realize_call_for_bind` | 381 | def |
| `_profile_from_realize` | 397 | def |
| `_limit_formula_parts` | 419 | def |
| `_lower_formal_limit` | 443 | def |
| `_from_ast_patterns` | 510 | def |
| `_lower_explicit_evolve` | 958 | def |
| `_explicit_target_rejection` | 1046 | def |
| `_find_operator_binder` | 1143 | def |
| `_generic_explicit_provenance` | 1151 | def |
| `_explicit_provenance` | 1170 | def |
| `register_resource_budget_reject` | 1179 | def |
| `_rejected_target_circuit` | 1287 | def |
| `_rejected_resource_budget_circuit` | 1299 | def |
| `_static_register_size` | 1319 | def |
| `_foreach_apply_call` | 1338 | def |
| `_lower_evolve_under` | 1354 | def |
| `_from_dag` | 1409 | def |
| `_reject_mixture_projection` | 1457 | def |
| `_dirac_bit` | 1479 | def |
| `_unitary_gate_name` | 1487 | def |
| `_rotation_angle` | 1502 | def |

## compiler/staqex/finite_binder_legacy.py

- 1027 行、クラス 1、関数 40、pickle 旧名 1。間接候補 56。
- SHA-256 `467e61d1e29a1daf4bd764eddda9d7e0f397dccf8383bdb5248262f09e25de19`
- 直接参照 `compiler/staqex/finite_binder.py`

| 定義 | 行 | 種類 |
|---|---:|---|
| `_Context` | 44 | class |
| `_diagnostic` | 55 | def |
| `_register_sizes` | 64 | def |
| `_register_size` | 87 | def |
| `operator_declared_space` | 94 | def |
| `_is_site_free_identity` | 115 | def |
| `_inclusive_bounds` | 121 | def |
| `_eval_endpoint` | 130 | def |
| `_domain_bounds` | 157 | def |
| `_raw_binder_bounds` | 190 | def |
| `_binder_bounds` | 204 | def |
| `_resolve_index` | 220 | def |
| `_resolve_accessor` | 233 | def |
| `_resolve_bound_index` | 246 | def |
| `_lower_metadata_expr` | 254 | def |
| `_lower_executable_expr` | 301 | def |
| `_fold_operator_terms` | 352 | def |
| `_contains_second_quantized` | 372 | def |
| `_contains_pauli` | 385 | def |
| `_substitute_indices` | 395 | def |
| `_static_value` | 423 | def |
| `_guard_matches` | 435 | def |
| `_literal_tensor` | 460 | def |
| `_collect_float_arrays` | 472 | def |
| `_peel_indexed` | 512 | def |
| `_lookup_tensor` | 522 | def |
| `_slice_tensor` | 533 | def |
| `_binder_values` | 543 | def |
| `_lower_binder_ast` | 577 | def |
| `_candidate_count` | 600 | def |
| `_retained_leaf_count` | 620 | def |
| `_accessor_names` | 630 | def |
| `_operator_metadata` | 645 | def |
| `lower_finite_binders` | 761 | def |
| `identity_acting_space_diagnostics` | 781 | def |
| `_host_placeholder_keys` | 822 | def |
| `merge_host_coefficient_arrays` | 868 | def |
| `_nested_tuple_to_lists` | 939 | def |
| `lower_finite_binder_operators` | 945 | def |
| `_lower_operator_expr` | 983 | def |
| `_contains_binder` | 1022 | def |

## compiler/staqex/hir_legacy.py

- 1135 行、クラス 5、関数 39、pickle 旧名 5。間接候補 21。
- SHA-256 `438bf4d811a43d13a8037ef467fd0a8948ecea5b9b52f631a45e6af46b04d4f2`
- 直接参照 `compiler/staqex/hir.py`

| 定義 | 行 | 種類 |
|---|---:|---|
| `HirSpan` | 79 | class |
| `HirDecl` | 87 | class |
| `HirModule` | 97 | class |
| `_span_from` | 106 | def |
| `_build_declarations` | 113 | def |
| `build_hir` | 161 | def |
| `verify_hir` | 212 | def |
| `_LinearUseState` | 242 | class |
| `_linear_diag` | 255 | def |
| `is_linear_carrier_ty` | 264 | def |
| `_is_state_binding` | 275 | def |
| `_stmt_binds_state` | 280 | def |
| `_is_state_var_alias` | 338 | def |
| `_is_zero_reset` | 350 | def |
| `_linear_root` | 357 | def |
| `_check_finiteize_continuous_reuse` | 364 | def |
| `_check_reset_stmt` | 394 | def |
| `_is_controller_measure_stmt` | 419 | def |
| `_consume_controller_measure_wire` | 434 | def |
| `_analyze_dynamic_lane_match` | 444 | def |
| `_analyze_dynamic_lane_arm_stmts` | 457 | def |
| `_linear_scopes` | 491 | def |
| `_source_declared_uncompute` | 509 | def |
| `_analyze_block` | 517 | def |
| `_mark_linear_var_use` | 641 | def |
| `_expr_children` | 649 | def |
| `_mark_all_linear_vars` | 679 | def |
| `_revive_explicit_evolve_outputs` | 690 | def |
| `_consume_when_linear_uses` | 728 | def |
| `_consume_inspect_linear_uses` | 740 | def |
| `_revive_inplace_linear_rebinds` | 749 | def |
| `_call_result_is_linear_carrier` | 780 | def |
| `_call_moves_linear_args` | 795 | def |
| `_consume_transforming_call_linear_args` | 814 | def |
| `_tuple_item_introduces_linear` | 848 | def |
| `_check_multi_state_bind` | 874 | def |
| `_check_state_bind` | 900 | def |
| `_consume_tracing_out_leftovers` | 941 | def |
| `_check_measure` | 1000 | def |
| `_consume_trace_out_call_args` | 1025 | def |
| `_discard_diags` | 1039 | def |
| `_user_fun_names` | 1054 | def |
| `_scopes_with_uncompute_witness` | 1060 | def |
| `HirLinearVerifier` | 1080 | class |

## compiler/staqex/pipeline_legacy.py

- 1096 行、クラス 1、関数 20、pickle 旧名 1。間接候補 19。
- SHA-256 `58c1cc721d0f0fbc625d2930a70571cf5fbc6c81026cd91dc559ca88cfb07405`
- 直接参照 `compiler/staqex/pipeline.py`

| 定義 | 行 | 種類 |
|---|---:|---|
| `CompileResult` | 229 | class |
| `_project_povm_observation_rejections` | 275 | def |
| `_tag_local_qsem_advisories` | 306 | def |
| `_soft_physics_ir` | 326 | def |
| `_soft_quantum_semantic_input` | 336 | def |
| `_soft_quantum_semantic_ir` | 350 | def |
| `_surface_transform_plan` | 361 | def |
| `_append_dynamic_timing_regions` | 437 | def |
| `_make_timing_region_witness` | 490 | def |
| `_append_dynamic_mid_circuit_regions` | 530 | def |
| `_controller_measure_bind_name` | 613 | def |
| `_make_dynamic_measurement_witness` | 626 | def |
| `_make_dynamic_control_witness` | 674 | def |
| `_soft_lane_diagnostics` | 698 | def |
| `_contains_explicit_evolve` | 732 | def |
| `_formal_limit_provenance` | 754 | def |
| `_realize_provenance` | 789 | def |
| `_analyze_unit` | 841 | def |
| `compile_source` | 1008 | def |
| `compile_path` | 1057 | def |
| `analyze_source` | 1094 | def |

## compiler/staqex/quantum_semantic_ir_legacy.py

- 1372 行、クラス 33、関数 28、pickle 旧名 33。間接候補 22。
- SHA-256 `961fffc0496aacac8c6857c6d90d875c2c4b60541af8402a7b3ca3d483bc3a5c`
- 直接参照 `compiler/staqex/quantum_semantic_ir.py`

| 定義 | 行 | 種類 |
|---|---:|---|
| `SemanticId` | 70 | class |
| `SemanticOrigin` | 87 | class |
| `Exact` | 101 | class |
| `ApproximationRequired` | 109 | class |
| `PhysicsEvidenceRef` | 119 | class |
| `LinearResourceEvidence` | 129 | class |
| `FiniteCarrierEvidence` | 141 | class |
| `QuantumSemanticInput` | 157 | class |
| `QuantumSemanticLoweringResult` | 177 | class |
| `ActingFactor` | 188 | class |
| `ActingSpace` | 197 | class |
| `_JointStateValue` | 210 | class |
| `PureJointStateValue` | 229 | class |
| `DensityJointStateValue` | 238 | class |
| `RegionValidity` | 250 | class |
| `_TransformationRegion` | 266 | class |
| `UnitaryRegion` | 279 | class |
| `IsometryRegion` | 284 | class |
| `ChannelRegion` | 289 | class |
| `CoherentControlRegion` | 294 | class |
| `ProjectorRegion` | 306 | class |
| `TimingRegion` | 313 | class |
| `SemanticLane` | 328 | class |
| `OutcomeIntent` | 339 | class |
| `TerminalMeasurementRegion` | 353 | class |
| `DynamicMeasurementRegion` | 364 | class |
| `DynamicControlRegion` | 384 | class |
| `ParameterSymbol` | 401 | class |
| `AncillaDischarge` | 413 | class |
| `AncillaScope` | 427 | class |
| `UncomputeObligation` | 438 | class |
| `JointValueUse` | 461 | class |
| `QuantumSemanticModule` | 474 | class |
| `_finite_evidence_diagnostics` | 541 | def |
| `_physics_node_ids` | 611 | def |
| `_exactness_diagnostics` | 620 | def |
| `_linear_resource_diagnostics` | 663 | def |
| `_semantic_lane` | 688 | def |
| `_module_from_lowering_input` | 692 | def |
| `_lowering_diagnostics` | 712 | def |
| `lower_physics_to_quantum_semantic_ir` | 728 | def |
| `_diagnostic` | 751 | def |
| `_defined_identities` | 757 | def |
| `_origin_is_incomplete` | 782 | def |
| `_report_incomplete_origin` | 791 | def |
| `_verify_root` | 805 | def |
| `_verify_acting_spaces` | 848 | def |
| `_verify_joint_values` | 899 | def |
| `_verify_value_uses` | 948 | def |
| `_region_signature_diagnostic` | 991 | def |
| `_verify_region_references` | 1002 | def |
| `_verify_unitary` | 1059 | def |
| `_verify_isometry` | 1086 | def |
| `_verify_channel` | 1126 | def |
| `_verify_coherent_control` | 1143 | def |
| `_verify_terminal_measurement` | 1169 | def |
| `_verify_dynamic_regions` | 1199 | def |
| `_report_dynamic_lane_invalid` | 1244 | def |
| `_verify_slice_d` | 1257 | def |
| `_verify_regions` | 1323 | def |
| `verify_quantum_semantic_ir` | 1357 | def |

## compiler/staqex/runtime/evaluation/legacy_control_binding.py

- 141 行、クラス 0、関数 6、pickle 旧名 0。間接候補 51。
- SHA-256 `64b0b3be36e06e217c84c18e4e041accb77c5a451afec0da92fc20e4bbd9fb7f`
- 直接参照 `compiler/staqex/runtime/evaluation/compatibility.py`

| 定義 | 行 | 種類 |
|---|---:|---|
| `bind_when` | 16 | def |
| `_matching_arm_body` | 55 | def |
| `_append_coin_worlds` | 71 | def |
| `_append_ket_worlds` | 84 | def |
| `_ctrl_masses` | 108 | def |
| `_pat_match` | 130 | def |

## compiler/staqex/scientific_semantic/legacy.py

- 1720 行、クラス 0、関数 28、pickle 旧名 0。間接候補 45。
- SHA-256 `aba64717dfcf9026d446fea40c62fe3f95fb53beb0b7f277c94fd3f783d16c33`
- 直接参照 `compiler/staqex/backend/qasm/lowering/legacy.py`, `compiler/staqex/scientific_semantic/builder.py`, `compiler/staqex/scientific_semantic/qpu_projection.py`, `compiler/staqex/scientific_semantic/realization.py`, `compiler/staqex/scientific_semantic/runtime_plan.py`, `compiler/staqex/scientific_semantic_ir.py`

| 定義 | 行 | 種類 |
|---|---:|---|
| `build_runtime_execution_plan` | 60 | def |
| `_build_runtime_callable_nodes` | 197 | def |
| `_build_runtime_dynamic_lane_nodes` | 232 | def |
| `_observation_input_name` | 284 | def |
| `_direct_product_children` | 297 | def |
| `_product_kind` | 315 | def |
| `_product_dimensions` | 325 | def |
| `_has_bounded_non_unitary_product` | 333 | def |
| `build_scientific_semantic_ir` | 358 | def |
| `_build_qpu_projection` | 720 | def |
| `_canonical_suzuki_operations` | 1044 | def |
| `_finite_evolution_operations` | 1070 | def |
| `_build_lowering_policy` | 1220 | def |
| `_build_explicit_evolution` | 1289 | def |
| `_source_node_id_for_span` | 1318 | def |
| `_binder_source_node_ids` | 1328 | def |
| `_binder_provenance` | 1340 | def |
| `_symbolic_operator_provenance` | 1361 | def |
| `_projection_errors` | 1388 | def |
| `_register_sizes` | 1460 | def |
| `build_algorithm_plan` | 1484 | def |
| `_build_finite_realization_record` | 1556 | def |
| `_role_for` | 1627 | def |
| `_type_for` | 1641 | def |
| `_intent_for` | 1655 | def |
| `_meaning_kind` | 1673 | def |
| `_state_role` | 1691 | def |
| `_has_realize_call` | 1705 | def |
