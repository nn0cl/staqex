# LISS-0609: test classification

Under [ADR 0230](../architecture/adr/0230-historical-evidence-is-verified-at-pinned-commits.md). Approved by the Adjudicator on 2026-12-27.

Scope: all test functions in `tests/test_liss_0582*` to `0607*`. Parametrized cases count once.
Keep 187 (unchanged), rewrite 81 (same invariant, no history dependency), remove 279.

## Where protection becomes weaker

- An edit to a file is no longer detected just because its bytes differ. Logic added back to a facade under a new name is left to code review.
- Comparisons with an old implementation become literal expected values (LISS-0593, 0604, 0605, 0606). These must be captured and reviewed during the rewrite.
- LISS-0606 dynamic imports: reviewed files are allowed by path, so a later edit inside an allowed file is not re-reviewed by the test.

## Method and limits

- Static reading of test names and helper dependencies, with selected test bodies read. Not every body was read; if a rewrite shows a different intent, it returns for approval.
- Pinned source comparisons outside LISS-0582 to 0607 were not found: the hashes there cover examples, artifacts and fixtures. A static search can miss one.
- Not yet run. Acceptance is LISS-0609 step 4.
- Helper modules (`liss_*_history.py`, guard and retirement support) are deleted only when no kept test imports them.

## Found during the rewrite (removals approved 2026-12-27)

- Two tests listed as rewrite have no live equivalent and were removed in the working tree: `test_f04_old_legacy_callable_pickle_resolves_current_binding` (LISS-0593; the recorded pickles name a retired module) and `test_c05_historical_evidence_stays_in_fixed_roots` (LISS-0606; runs only old source). Actual result: keep and rewrite 266, remove 281.
- `test_c01_dynamic_resolution_fails_closed` was listed as keep but relied on a content digest, so it was rewritten.
- 30 files with computed import targets are now allowed by path in the LISS-0606 test. The earlier run that observed their actual targets is gone.
- Public contract comparisons with a predecessor (LISS-0604 m02, LISS-0606 c02) now check consistency between import orders, not literal recorded names.

## Summary

| Test file | Keep | Rewrite | Remove |
|---|---|---|---|
| `test_liss_0582_public_import_repair_red` | 8 | 0 | 4 |
| `test_liss_0582_runtime_plan_eligibility_red` | 5 | 0 | 0 |
| `test_liss_0583_guard_migration_red` | 0 | 0 | 9 |
| `test_liss_0583_repair_boundary_migration_red` | 0 | 0 | 9 |
| `test_liss_0583_static_foreach_behavior_red` | 10 | 0 | 0 |
| `test_liss_0583_static_foreach_successor_red` | 8 | 0 | 0 |
| `test_liss_0584_opaque_wire_arithmetic_red` | 8 | 0 | 0 |
| `test_liss_0584_repair_boundary_red` | 0 | 0 | 4 |
| `test_liss_0585_tensor_behavior_red` | 13 | 0 | 0 |
| `test_liss_0585_tensor_guard_migration_red` | 0 | 0 | 8 |
| `test_liss_0585_tensor_ownership_red` | 3 | 0 | 1 |
| `test_liss_0586_host_behavior_red` | 18 | 0 | 0 |
| `test_liss_0586_host_guard_migration_red` | 0 | 0 | 6 |
| `test_liss_0586_host_ownership_red` | 0 | 3 | 1 |
| `test_liss_0587_partial_behavior_red` | 5 | 1 | 0 |
| `test_liss_0587_partial_guard_migration_red` | 0 | 0 | 6 |
| `test_liss_0587_partial_ownership_red` | 0 | 4 | 2 |
| `test_liss_0588_closed_behavior_red` | 12 | 0 | 0 |
| `test_liss_0588_closed_consumers_red` | 3 | 0 | 0 |
| `test_liss_0588_closed_guard_migration_red` | 0 | 0 | 6 |
| `test_liss_0588_closed_ownership_red` | 0 | 4 | 2 |
| `test_liss_0589_capture_behavior_red` | 18 | 0 | 0 |
| `test_liss_0589_capture_consumers_red` | 5 | 0 | 0 |
| `test_liss_0589_capture_guard_migration_red` | 0 | 0 | 6 |
| `test_liss_0589_capture_ownership_red` | 0 | 4 | 3 |
| `test_liss_0590_operator_behavior_red` | 13 | 0 | 0 |
| `test_liss_0590_operator_consumers_red` | 4 | 1 | 0 |
| `test_liss_0590_operator_guard_migration_red` | 0 | 0 | 6 |
| `test_liss_0590_operator_ownership_red` | 2 | 3 | 2 |
| `test_liss_0591_behavior_red` | 9 | 1 | 0 |
| `test_liss_0591_consumers_red` | 3 | 4 | 0 |
| `test_liss_0591_guard_migration_red` | 0 | 0 | 11 |
| `test_liss_0591_ownership_red` | 2 | 2 | 2 |
| `test_liss_0592_boundary_red` | 0 | 1 | 3 |
| `test_liss_0592_consumers_red` | 0 | 2 | 0 |
| `test_liss_0592_guard_migration_red` | 0 | 0 | 6 |
| `test_liss_0592_serialization_red` | 7 | 0 | 0 |
| `test_liss_0593_guard_composition_red` | 0 | 0 | 29 |
| `test_liss_0593_pure_families_red` | 0 | 16 | 2 |
| `test_liss_0594_unitarity_family_red` | 9 | 0 | 10 |
| `test_liss_0596_residual_body_split_red` | 10 | 14 | 46 |
| `test_liss_0604_legacy_migration` | 1 | 8 | 3 |
| `test_liss_0605_responsibilities` | 0 | 2 | 2 |
| `test_liss_0606_history` | 0 | 0 | 63 |
| `test_liss_0606_legacy_retirement` | 3 | 11 | 18 |
| `test_liss_0607_history_boundary_red` | 0 | 0 | 9 |
| `test_liss_0607_local_iteration_red` | 8 | 0 | 0 |

## Rewrites and removals

Every test not listed here is kept unchanged.

### `test_liss_0582_public_import_repair_red`

Removed: evaluator/compatibility AST and file digests are frozen. Replaced by the public import identity tests kept in this file.

- `test_only_original_facade_imports_are_restored`
- `test_evaluator_executable_ast_is_unchanged`
- `test_compatibility_ast_preserves_existing_wiring`
- `test_accepted_ownership_and_baseline_files_are_unchanged`

### `test_liss_0583_guard_migration_red`

Removed: projection of the LISS-0583 move. Replaced by test_liss_0583_static_foreach_successor_red (ownership, hook identity).

- `test_fixture_provenance_and_original_guard_audit`
- `test_evaluator_projection_accepts_only_body_removal_and_private_setup`
- `test_evaluator_guard_detects_unapproved_mutations`
- `test_evaluator_guard_rejects_changed_or_reintroduced_foreach_body`
- `test_compatibility_projection_accepts_only_exact_new_mapping`
- `test_compatibility_guard_detects_mapping_or_unrelated_changes`
- `test_context_and_adjacent_owners_remain_preserved`
- `test_context_projection_accepts_only_the_two_typed_declarations`
- `test_context_projection_rejects_unapproved_declarations`

### `test_liss_0583_repair_boundary_migration_red`

Removed: Tests of the historical reader or projection helpers, or byte/AST freezes of source. No product invariant of their own. Replaced by: Ownership, public import, behavior and retirement tests that are kept or rewritten.

- `test_real_guard_accepts_only_reviewed_positive_shapes`
- `test_real_guard_delegates_to_existing_f08_projections`
- `test_each_persistent_byte_dependency_still_rejects_change`
- `test_real_guard_keeps_adoption_metadata`
- `test_original_fixture_cannot_be_rewritten`
- `test_real_guard_rejects_unapproved_source_mutations`
- `test_real_guard_rejects_duplicate_installer`
- `test_real_guard_rejects_changed_retained_old_body`
- `test_original_guard_is_not_excluded_from_blocking_root`

### `test_liss_0584_repair_boundary_red`

Removed: typechecker must equal old bytes outside one body. Behavior is covered by test_liss_0584_opaque_wire_arithmetic_red.

- `test_existing_f05_owner_and_readonly_dependencies_are_preserved`
- `test_typechecker_outside_numeric_inference_is_preserved`
- `test_boundary_detects_unapproved_typechecker_changes`
- `test_boundary_allows_only_numeric_body_change_not_signature`

### `test_liss_0585_tensor_guard_migration_red`

Removed: Tests of the historical reader or projection helpers, or byte/AST freezes of source. No product invariant of their own. Replaced by: Ownership, public import, behavior and retirement tests that are kept or rewritten.

- `test_t09_real_shared_and_readonly_guards_accept_authorized_shapes`
- `test_t09_real_guards_reject_wiring_export_state_and_algorithm_mutations`
- `test_t09_real_guards_reject_duplicate_or_missing_ownership`
- `test_t09_changed_original_method_is_not_an_allowed_projection`
- `test_t09_guard_fixture_and_old_body_mutation_work_before_and_after_extraction`
- `test_t09_all_five_repair_byte_dependencies_remain_frozen`
- `test_t09_original_tensor_fixture_is_immutable`
- `test_t09_adjacent_dispatch_context_and_original_evidence_bytes_are_frozen`

### `test_liss_0585_tensor_ownership_red`

Removed: successor AST equals the original method. Ownership is covered by the t07 tests.

- `test_t09_actual_successor_algorithm_is_original_except_declared_ownership_changes`

### `test_liss_0586_host_guard_migration_red`

Removed: Tests of the historical reader or projection helpers, or byte/AST freezes of source. No product invariant of their own. Replaced by: Ownership, public import, behavior and retirement tests that are kept or rewritten.

- `test_h09_real_guards_and_actual_fixture_copies_in_distinct_shapes`
- `test_h09_rejects_algorithm_export_state_and_wiring_mutations`
- `test_h09_rejects_missing_or_duplicate_ownership`
- `test_h09_old_body_change_rejected_before_and_after_move`
- `test_h09_original_host_fixture_is_immutable`
- `test_h09_five_persistent_byte_dependencies_remain_protected`

### `test_liss_0586_host_ownership_red`

Rewrite. Invariant: Each moved name is defined only in its successor, and the original path binds the same object. No comparison with old source text.

- `test_h08_stateless_successor_and_narrow_context`
- `test_h08_old_body_absent`
- `test_h08_exact_installer_and_live_private_identity`

Removed: successor AST equals the original method.

- `test_h09_actual_algorithm_matches_immutable_original`

### `test_liss_0587_partial_behavior_red`

Rewrite. Invariant: Legacy pickle and dataclass compatibility, using a fixed expected value instead of a helper-built old tree.

- `test_p06_legacy_and_current_pickle_dataclass_compatibility`

### `test_liss_0587_partial_guard_migration_red`

Removed: Tests of the historical reader or projection helpers, or byte/AST freezes of source. No product invariant of their own. Replaced by: Ownership, public import, behavior and retirement tests that are kept or rewritten.

- `test_p09_real_guard_and_existing_copy_fixtures_keep_distinct_shapes`
- `test_p09_real_guard_rejects_successor_and_wiring_mutations`
- `test_p09_rejects_missing_duplicate_and_extra_ownership`
- `test_p09_changed_retained_body_and_class_rejected_in_each_shape`
- `test_p09_original_fixture_hash_and_whole_ast_are_fixed`
- `test_p09_existing_five_byte_dependencies_still_reject_changes`

### `test_liss_0587_partial_ownership_red`

Rewrite. Invariant: Each moved name is defined only in its successor, and the original path binds the same object. No comparison with old source text.

- `test_p07_successor_owns_exact_class_and_algorithm`
- `test_p07_old_class_and_method_bodies_absent`
- `test_p06_exact_reexport_and_static_successor_identity`
- `test_p07_both_cold_import_orders_have_single_class_and_hook`

Removed: unrelated evaluator AST, tests and fixtures frozen. No replacement needed.

- `test_p08_unaffected_evaluator_ast_and_imports_stay_protected`
- `test_p05_p08_consumers_behavior_tests_and_unrelated_owners_are_readonly`

### `test_liss_0588_closed_guard_migration_red`

Removed: Tests of the historical reader or projection helpers, or byte/AST freezes of source. No product invariant of their own. Replaced by: Ownership, public import, behavior and retirement tests that are kept or rewritten.

- `test_c09_real_guard_and_four_actual_copy_fixtures`
- `test_c09_real_guard_rejects_algorithm_protocol_dependency_and_hook_mutations`
- `test_c09_missing_duplicate_and_extra_state_rejected`
- `test_c09_retained_old_body_and_original_foreach_mutation_setup`
- `test_c09_original_fixture_is_immutable`
- `test_c09_persistent_byte_guards_still_reject_changes`

### `test_liss_0588_closed_ownership_red`

Rewrite. Invariant: Each moved name is defined only in its successor, and the original path binds the same object. No comparison with old source text.

- `test_c07_successor_owns_exact_algorithm_and_protocol`
- `test_c07_old_algorithm_absent_and_exact_class_assignment`
- `test_c07_runtime_class_and_bound_instance_identity`
- `test_c07_both_cold_requested_import_orders_and_actual_consumers`

Removed: unrelated sources, tests and fixtures frozen. No replacement needed.

- `test_c08_unaffected_evaluator_ast_and_exports_still_protected`
- `test_c08_readonly_sources_adjacent_tests_and_prior_fixtures`

### `test_liss_0589_capture_guard_migration_red`

Removed: Tests of the historical reader or projection helpers, or byte/AST freezes of source. No product invariant of their own. Replaced by: Ownership, public import, behavior and retirement tests that are kept or rewritten.

- `test_s09_real_guard_and_four_actual_copied_fixtures`
- `test_s09_real_guard_rejects_algorithm_exception_protocol_dependency_hook_mutations`
- `test_s09_missing_duplicate_and_extra_state_rejected`
- `test_s09_original_body_and_inherited_mutation_setup_are_effective`
- `test_s09_original_fixture_is_immutable`
- `test_s09_persistent_byte_guards_still_reject_changes`

### `test_liss_0589_capture_ownership_red`

Rewrite. Invariant: Each moved name is defined only in its successor, and the original path binds the same object. No comparison with old source text.

- `test_s07_successor_owns_exact_algorithm_protocol_and_dependencies`
- `test_s07_old_body_absent_and_exact_class_assignment`
- `test_s07_actual_class_and_bound_instance_identity`
- `test_s07_both_cold_requested_import_orders_and_actual_consumer_imports`

Removed: 39 sources and evaluator AST frozen. No replacement needed.

- `test_s08_original_whole_method_and_unaffected_evaluator_ast`
- `test_s08_all_39_readonly_sources_tests_and_fixtures`
- `test_s08_whole_evaluator_guard_rejects_unrelated_changes`

### `test_liss_0590_operator_consumers_red`

Rewrite. Invariant: Cold import order, without the helper-built tree.

- `test_o06_cold_import_orders_pipeline_and_hir`

### `test_liss_0590_operator_guard_migration_red`

Removed: Tests of the historical reader or projection helpers, or byte/AST freezes of source. No product invariant of their own. Replaced by: Ownership, public import, behavior and retirement tests that are kept or rewritten.

- `test_o09_distinct_roots_reconstruct_original_bytes`
- `test_o09_real_repair_guard_and_original_mutations`
- `test_o09_real_readonly_carriers_with_inherited_copy_setup`
- `test_o09_post_projection_rejects_unapproved_wiring`
- `test_o09_unrelated_bytes_and_carrier_mutation_not_erased`
- `test_o09_changed_original_evidence_is_rejected`

### `test_liss_0590_operator_ownership_red`

Rewrite. Invariant: Each moved name is defined only in its successor, and the original path binds the same object. No comparison with old source text.

- `test_o01_sole_successor_owns_exact_original_algorithm`
- `test_o01_old_class_body_is_absent_with_exact_alias_and_factory`
- `test_o07_previous_real_public_exports_remain_available`

Removed: facade and other production bytes frozen; pinned evidence.

- `test_o07_original_facade_bytes_and_other_production_are_preserved`
- `test_o09_exact_four_carriers_and_pinned_original_evidence`

### `test_liss_0591_behavior_red`

Rewrite. Invariant: Parser behavior, without loading a comparison tree through a guard helper.

- `test_p02_p05_exact_ast_span_errors_callback_order_cursor_and_remainder`

### `test_liss_0591_consumers_red`

Rewrite. Invariant: Public imports, export names and identity, checked on the live tree only.

- `test_p08_actual_pipeline_module_access_nested_parser_consumers`
- `test_p08_all_original_public_exports_and_reexport_identity`
- `test_p08_two_requested_cold_import_orders`
- `test_e01_e06_actual_operator_wildcard_exports_keep_exact_names_and_identity`

### `test_liss_0591_guard_migration_red`

Removed: Tests of the historical reader or projection helpers, or byte/AST freezes of source. No product invariant of their own. Replaced by: Ownership, public import, behavior and retirement tests that are kept or rewritten.

- `test_b03_b07_real_readonly_copy_consumers_cross_eight_distinct_shapes`
- `test_b07_distinct_primary_roots_and_repair_normalization_are_real`
- `test_b09_p09_post_shape_rejects_every_unapproved_owner_wiring_or_repair_change`
- `test_b09_raw_newline_changes_rejected_by_both_real_readers`
- `test_b04_b05_each_of_six_carriers_rejects_extra_edits`
- `test_b08_production_path_projection_rejects_unexpected_additions`
- `test_b08_closed_new_test_inventory_rejects_extra_or_missing_paths`
- `test_b01_b04_immutable_evidence_mutations_are_rejected`
- `test_b01_p01_fixture_and_inverse_algorithm_match_independent_git_ast`
- `test_r1_named_operators_read_requires_actual_file_on_all_shapes`
- `test_e02_e03_e04_e06_exact_owner_exports_and_eof_through_real_readers`

### `test_liss_0591_ownership_red`

Rewrite. Invariant: Each moved name is defined only in its successor, and the original path binds the same object. No comparison with old source text.

- `test_p01_sole_successor_owns_original_algorithm_and_declaration_context`
- `test_p01_facade_body_removed_exact_alias_factory_and_raw_inverse`

Removed: other production bytes frozen; test-helper inverse.

- `test_p10_unrelated_production_and_all_six_carriers_keep_frozen_bytes`
- `test_b06_pure_inverse_has_no_project_import_or_executable_proposal`

### `test_liss_0592_boundary_red`

Rewrite. Invariant: Public exports and class identity on the live tree.

- `test_r04_actual_public_exports_and_class_identity_stay_available`

Removed: parser and other production frozen.

- `test_r06_actual_parser_has_exact_reducer_and_restorer`
- `test_r06_original_parser_and_other_production_are_frozen`
- `test_r06_only_two_reviewed_carrier_substitutions_and_old_tests_unchanged`

### `test_liss_0592_consumers_red`

Rewrite. Invariant: Exact ordered diagnostics against the recorded fixture, without the history helper.

- `test_r05_real_consumer_status_and_exact_ordered_diagnostics`
- `test_r05_modified_consumer_evidence_is_rejected`

### `test_liss_0592_guard_migration_red`

Removed: Tests of the historical reader or projection helpers, or byte/AST freezes of source. No product invariant of their own. Replaced by: Ownership, public import, behavior and retirement tests that are kept or rewritten.

- `test_r06_real_readonly_and_copy_consumers_cross_both_distinct_shapes`
- `test_r06_parser_pre_and_post_are_really_distinct`
- `test_r06_inverse_rejects_unapproved_changes`
- `test_r06_raw_newline_mutations_are_rejected_on_both_shapes`
- `test_r06_changed_original_manifest_is_rejected`
- `test_r06_changed_original_carrier_is_rejected`

### `test_liss_0593_guard_composition_red`

Removed: Tests of the historical reader or projection helpers, or byte/AST freezes of source. No product invariant of their own. Replaced by: Ownership, public import, behavior and retirement tests that are kept or rewritten.

- `test_f09_actual_unmodified_reader_accepts_future_shape`
- `test_f07_f09_proposed_real_readers_accept_each_intact_shape`
- `test_f07_f09_each_real_reader_rejects_source_mutations`
- `test_f07_complete_shape_requires_real_siblings_too`
- `test_f09_pre_and_post_are_not_labels_for_the_same_shape`
- `test_f07_f09_carrier_inverse_retains_only_exact_approved_substitutions`
- `test_f08_exact_pure_closure_preserves_no_production_execution`
- `test_f08_no_transitive_project_import_or_dynamic_execution_escape`
- `test_f09_real_frozen_loops_and_0592_test_cohort_on_copied_roots`
- `test_f06_evidence_is_actual_baseline_git_not_self_generated_hashes`
- `test_g01_g06_production_and_original_consumer_contracts_remain_fixed`
- `test_g02_live_keyword_only_diagnostic_api`
- `test_g03_live_public_inventory_matches_exact_composed_contract`
- `test_g03_live_semantic_additions_are_not_mutated_by_composition`
- `test_g05_live_generator_and_installed_caller_match_exact_repaired_bytes`
- `test_f10_exact_liss0595_carrier_is_the_only_new_historical_shape`
- `test_g05_live_inverse_does_not_accept_the_failing_stale_post`
- `test_g02_staged_default_and_context_keep_intact_bytes_and_exact_rejection`
- `test_g02_staged_context_does_not_swallow_missing_or_evidence_failures`
- `test_g04_staged_each_semantic_path_requires_listing_and_real_artifact`
- `test_g04_staged_retains_original_extra_and_missing_rejections`
- `test_g05_staged_carrier_raw_mutations_are_not_normalized`
- `test_g05_staged_stale_post_is_independently_reconstructed_and_rejected`
- `test_g05_copy_parser_dependencies_projects_only_matching_unitarity_shape`
- `test_g03_g07_staged_declared_inventory_is_pure_and_import_order_independent`
- `test_g08_contracts_reject_boundary_specific_counterexamples`
- `test_g07_original_consumers_and_negative_controls_on_repaired_copied_roots`
- `test_r6_a06_frozen_prefix_independent_of_family_projection`
- `test_r6_a06_reject_same_length_move_after_copy`

### `test_liss_0593_pure_families_red`

Rewrite. Invariant: Fingerprint serialization, inspection order, errors and imports, checked against literal expected values instead of the old implementation loaded from git.

- `test_f01_f05_sole_owner_contains_the_complete_original_algorithm`
- `test_f02_complete_fingerprint_matches_original_without_mutation`
- `test_f02_each_serialized_core_field_changes_the_original_digest`
- `test_f02_each_serialized_node_field_is_preserved`
- `test_f02_each_serialized_relation_field_is_preserved`
- `test_f02_each_serialized_operation_field_is_preserved`
- `test_f02_default_str_preserves_each_realization_record_field`
- `test_f02_sequence_order_and_projection_boundary`
- `test_f02_json_parameters_default_and_hash_input_are_unchanged`
- `test_f03_inspection_order_exactness_and_original_object_identity`
- `test_f03_rejection_uses_original_first_diagnostic_and_order`
- `test_f02_f03_malformed_inputs_keep_original_failure_boundary`
- `test_f02_circular_json_keeps_original_error`
- `test_f04_signatures_wildcards_and_shared_model_classes`
- `test_f04_old_legacy_callable_pickle_resolves_current_binding`
- `test_f04_f05_cold_actual_consumer_imports`

Removed: other source and tests frozen.

- `test_f06_other_production_and_original_non_target_bodies_are_frozen`
- `test_f10_no_production_test_guard_or_historical_fixture_edit_during_red`

### `test_liss_0594_unitarity_family_red`

Removed: Tests of the historical reader or projection helpers, or byte/AST freezes of source. No product invariant of their own. Replaced by: Ownership, public import, behavior and retirement tests that are kept or rewritten.

- `test_guard_compatibility_declares_one_exact_follow_on_path`
- `test_historical_reader_accepts_follow_on_without_expanding_old_cohort`
- `test_follow_on_inventory_has_positive_and_missing_artifact_controls`
- `test_follow_on_stays_outside_the_26_path_semantic_cohort`
- `test_guard_compatibility_rejects_a_missing_follow_on_artifact`
- `test_s01_s03_real_source_roots_preserve_distinct_historical_and_successor_shapes`
- `test_s04_historical_readonly_consumer_keeps_the_original_facade_bytes`
- `test_s05_production_inventory_accepts_only_the_exact_successor_modules`
- `test_s08_successor_reader_rejects_missing_or_mutated_source`
- `test_s08_successor_inventory_rejects_an_unexpected_module`

### `test_liss_0596_residual_body_split_red`

Rewrite. Invariant: Facade identity, single owner per moved body, public and private aliases, parser port behavior.

- `test_c01_public_facade_class_identity_remains_stable`
- `test_c03_all_declared_residual_bodies_have_exactly_one_successor_owner`
- `test_c09_approved_class_body_methods_have_one_exact_mixin_owner`
- `test_c09_class_body_paths_reject_a_partial_owner_set`
- `test_r03_all_54_added_owner_mappings_keep_one_exact_ast_owner`
- `test_r04_successor_rejects_a_moved_body_left_in_its_previous_owner`
- `test_c03_shared_definitions_have_one_exact_owner_and_facade_alias`
- `test_c15_unit_setup_checks_explicit_function_bodies_before_main`
- `test_c05_shared_compatibility_symbols_keep_the_phase0_destinations`
- `test_c05_scientific_successor_binds_nested_parser_to_the_context_port`
- `test_c05_unregistered_nested_parser_fails_clearly_in_an_isolated_context`
- `test_c10_public_exports_and_private_facade_aliases_are_exact`
- `test_operator_helper_split_preserves_single_exact_bodies`
- `test_six_owner_exports_and_projection`

Removed: projection/reader machinery and source snapshots.

- `test_c09_class_body_scope_is_the_approved_sixteen_path_inventory`
- `test_c14_predecessor_facade_restores_class_header_and_moved_methods`
- `test_r01_successor_production_inventory_matches_the_accepted_shape`
- `test_r02_new_owner_modules_are_absent_from_the_reconstructed_predecessor`
- `test_c03_shared_helper_import_normalizes_only_exact_owner_projection`
- `test_c03_shared_helper_import_rejects_unreviewed_projection`
- `test_c03_relative_import_manifest_matches_immutable_source_evidence`
- `test_c03_normalizes_only_pinned_relative_import_depth`
- `test_c03_relative_import_normalization_rejects_changed_target`
- `test_c03_relative_import_normalization_rejects_changed_import_name`
- `test_c03_relative_import_normalization_rejects_changed_import_order`
- `test_c05_phase0_source_snapshot_is_exact_and_complete`
- `test_c05_facade_projection_accepts_immutable_pre_shape`
- `test_c05_facade_projection_accepts_post_shape_with_all_methods_reachable`
- `test_c05_facade_projection_rejects_unreviewed_post_shape`
- `test_c05_facade_projection_rejects_missing_facade_method_alias`
- `test_c05_facade_projection_rejects_removed_original_import`
- `test_c05_facade_projection_rejects_changed_original_import`
- `test_c05_facade_projection_allows_only_owned_successor_imports`
- `test_c05_shared_facade_projection_rejects_a_definition_left_in_facade`
- `test_c05_shared_facade_projection_rejects_an_import_from_wrong_owner`
- `test_c05_shared_facade_projection_requires_the_accepted_reexport`
- `test_c05_facade_projection_allows_only_the_private_constructor_registration_import`
- `test_c05_facade_projection_rejects_invalid_constructor_registration`
- `test_c05_facade_projection_rejects_an_unapproved_constructor_import_alias`
- `test_c05_facade_projection_allows_exact_c10_private_aliases`
- `test_c05_facade_projection_rejects_alternate_c10_private_aliases`
- `test_c03_baseline_method_hashes_match_immutable_source_snapshots`
- `test_c03_baseline_method_hashes_reject_incomplete_or_changed_map`
- `test_c05_historical_source_reader_requires_the_real_requested_file`
- `test_c05_source_reader_rejects_unreviewed_bytes`
- `test_c05_phase1_carrier_inventory_matches_the_accepted_closed_path_set`
- `test_c06_carrier16_uses_only_the_exact_b08_inventory_projection`
- `test_c06_carrier16_reader_rejects_any_other_bytes`
- `test_c07_live_successor_matches_the_declared_production_shape`
- `test_c08_predecessor_readers_project_exact_bytes_from_the_successor`
- `test_c08_successor_builder_is_repeatable_from_immutable_predecessors`
- `test_c09_successor_inventory_rejects_unreviewed_source_shapes`
- `test_c09_historical_reader_rejects_altered_predecessor_bytes`
- `test_c09_historical_reader_rejects_missing_predecessor_artifact`
- `test_c09_inherited_reader_rejects_an_invalid_successor_tree`
- `test_c11_predecessor_projection_preserves_parent_package_context`
- `test_c12_projection_distinguishes_partial_consumers_from_invalid_successors`
- `test_c13_parser_dependency_copy_preserves_exact_shape`
- `test_operator_helper_copied_root_roundtrip`
- `test_r06_reads_verified_predecessor_even_after_commit`

### `test_liss_0604_legacy_migration`

Rewrite. Invariant: Retired modules stay absent; remaining names, identities and compile/run behavior, asserted directly instead of against a predecessor checkout.

- `test_m02_cold_import_contracts`
- `test_m03_historical_class_references_and_values`
- `test_m04_compilation_and_runtime`
- `test_m01_m07_retained_paths_have_no_implementation`
- `test_m05_binding_identity`
- `test_ast_identity_and_forward_annotations`
- `test_m08_public_ast_without_old_module`
- `test_remaining_owners_and_saved_globals`

Removed: AST history reader and migration-completeness projection.

- `test_m06_ast_history_fails_closed`
- `test_m06_inherited_typechecker_copies_ast_model`
- `test_remaining_history_requires_complete_migration`

### `test_liss_0605_responsibilities`

Rewrite. Invariant: Each responsibility lives in its successor; cold imports work. No predecessor comparison.

- `test_cold_imports_and_behavior`
- `test_successor_owns_responsibility`

Removed: exact projection controls.

- `test_exact_projection_controls`
- `test_d11_real_history_and_mutations`

### `test_liss_0606_history`

Removed: rehearsal, clone and receipt authority for reading retired history. Retirement itself stays covered by test_liss_0606_legacy_retirement (rewritten: absent modules, denied names, distribution).

- `test_h01_h02_h09_only_explicit_rehearsals_allow_absence`
- `test_h02_invalid_request_is_not_a_waiver`
- `test_h01_ordinary_root_still_protects_retained_paths`
- `test_h03_unavailable_parent_is_rejected_as_invalid_history`
- `test_h02_request_is_local_and_revalidated`
- `test_h03_h04_pipeline_evidence_is_copied_once`
- `test_r5_02_copy_rejects_extra_legacy_input`
- `test_r5_02_failed_blob_read_has_no_fallback`
- `test_h03_h04_partial_input_cannot_borrow_the_live_copy`
- `test_h05_h06_h07_predecessor_inventory_matches_intact`
- `test_h05_h07_model_drift_is_not_repaired_from_history`
- `test_h08_dynamic_inventory_has_not_lost_sites`
- `test_h10_archive_runs_without_old_names`
- `test_h11_h12_rehearsal_diff_and_absent_imports`
- `test_r5_01_reappearing_input_cannot_bypass_authorization`
- `test_r5_03_missing_copy_stays_local`
- `test_r5_04_only_the_complete_r4_edit_projects_to_base`
- `test_r5_05_inherited_bytes_match_the_independent_0591_tree`
- `test_r5_06_carrier_04_checks_live_bytes_and_path`
- `test_r6_01_02_parent_and_isolated_clone_agree`
- `test_r6_02_03_clone_rejects_unbound_authority`
- `test_r6_04_initial_history_is_not_a_copy_repair`
- `test_r6_05_08_real_consumers_inside_clone`
- `test_r6_a01_protected_alias`
- `test_r6_a01_common_directory_is_not_an_independent_clone`
- `test_r6_a02_matching_sha_cannot_replace_host`
- `test_r6_a02_moved_parent_head`
- `test_r6_a03_copy_is_independent_of_initial_read`
- `test_r6_a04_independent_inventory`
- `test_r6_a04_reject_incomplete_or_failed_consumer`
- `test_r6_a05_only_copy_joins_0604_inventory`
- `test_r6_a05_a06_exact_generation`
- `test_r6_a05_a06_nonmatching_bytes_stay_local`
- `test_r6_i01_i06_real_inventory`
- `test_r6_i09_selector_controls`
- `test_r6_i09_result_controls`
- `test_r6_i04_f06_rejects_content_only_change`
- `test_r6_i03_i04_digests_without_inventory`
- `test_r6_i02_invalid_physical_inventory`
- `test_r7_copy_restores_outer_receipts`
- `test_r7_valid_semantic_evidence_matches_inventory`
- `test_r7_semantic_evidence_is_exact`
- `test_r7_other_semantic_inputs`
- `test_r7_same_count_semantic_substitution`
- `test_r7_outer_evidence_cannot_hide_inner_drift`
- `test_r7_o09_carrier_projection`
- `test_r7_o09_no_partial_projection`
- `test_r7_o09_copy_rejects_drift`
- `test_r8_ordinary_retirement_has_no_rehearsal_authority`
- `test_r8_ordinary_retirement_invalid_request`
- `test_r8_retired_history_is_exact_and_local`
- `test_r8_ordinary_retirement_missing_input`
- `test_r8_ordinary_retirement_blob`
- `test_r8_head_only_mismatch`
- `test_r8_foreign_checkout_cannot_grant_absence`
- `test_r8_committed_declaration_must_be_exact`
- `test_r8_declaration_requires_three_matching_copies`
- `test_r8_reject_each_restored_name`
- `test_r8_reject_disguised_restoration`
- `test_r8_real_inventory_without_receipts`
- `test_r8_retired_c06_live`
- `test_r8_retired_r7_receipt_control`
- `test_r8_retired_successor_protection`

### `test_liss_0606_legacy_retirement`

Rewrite. Invariant: No live consumer of a retired module; retired names absent from tree and distribution; compile/run behavior. Reviewed dynamic-import files are listed by path, not by content digest.

- `test_c01_no_remaining_current_consumers`
- `test_c02_cold_public_contracts`
- `test_c02_each_denied_name_is_observable`
- `test_c03_compile_qasm_seeded_run_and_when_fallback`
- `test_c04_live_consumer_order_targets_and_exceptions`
- `test_c05_current_values_without_legacy`
- `test_c05_historical_evidence_stays_in_fixed_roots`
- `test_c06_legacy_presence_and_unrelated_edits`
- `test_c01_indirect_and_unresolved_controls`
- `test_c06_historical_evidence_cannot_hide_live_use`
- `test_r8_retired_source_and_distribution`

Removed: pinned reader inputs, exact test inventory, live-equals-reviewed-tree.

- `test_c01_baseline_classifies_live_and_archived_references`
- `test_r6_i07_inventory_only_exact_candidate`
- `test_r6_07_dynamic_projection_requires_exact_path_and_bytes`
- `test_j05_r1_reader_requires_complete_exact_input`
- `test_r5_07_reader_rejects_incomplete_or_unrelated_edits`
- `test_c01_r1_audit_rejects_unreviewed_input_and_observations`
- `test_c06_live_successors_match_reviewed_tree`
- `test_c06_successor_mutations_are_detected`
- `test_r3_exact_test_inventory`
- `test_c01_exact_test_projections`
- `test_c01_family_projection_uses_the_later_snapshot`
- `test_r6_i07_live_inventory_reader`
- `test_r6_i07_inventory_reader_controls`
- `test_r6_a07_live_reader_matches_complete_candidate`
- `test_r6_a07_only_complete_reader_reaches_r5_comparison`
- `test_r6_a07_r5_mutations_from_both_generations`
- `test_r8_c01_only_exact_tracked_declaration`
- `test_r8_ordinary_c06_rejects_unannounced_removal`

### `test_liss_0607_history_boundary_red`

Removed: every test projects the live tree back to release f10f9dfd. Retired-module absence stays covered by the LISS-0606 retirement tests; R1 behavior by test_liss_0607_local_iteration_red.

- `test_released_checkout_projects_to_itself`
- `test_live_r1_projection_matches_release_without_replacing_live_bytes`
- `test_complete_copy_requires_explicit_origin`
- `test_r1_projection_rejects_invalid_copy`
- `test_matching_origin_drift_cannot_authorize_copy`
- `test_historical_execution_read_matches_fixed_blob`
- `test_historical_execution_read_rejects_invalid_copy`
- `test_historical_test_inventory_uses_exact_paths`
- `test_changed_test_bytes_preserve_independent_historical_digest`
