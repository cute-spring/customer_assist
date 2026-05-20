# Detailed Testing Evidence Report (2026-05-20)

## Execution Summary
- Command: `pytest -vv`
- Result: `77 passed, 2 warnings`
- Duration: `87.69s (0:01:27)`
- Collected tests: `77`

## Environment
- Working directory: `/Users/gavinzhang/ws-ai-recharge-2026/customer_assist`
- Generated at: `2026-05-20T20:49:45`

## Test Case Breakdown by File
- `tests/test_api_sessions.py`: `6` cases
- `tests/test_architecture_boundaries.py`: `11` cases
- `tests/test_candidate_merger.py`: `1` cases
- `tests/test_context_builder.py`: `1` cases
- `tests/test_frontend_demo.py`: `3` cases
- `tests/test_intent_decision.py`: `1` cases
- `tests/test_ops_application_wiring.py`: `1` cases
- `tests/test_p0_2_pipeline.py`: `1` cases
- `tests/test_p0_5_delivery.py`: `2` cases
- `tests/test_p1_a_governance.py`: `6` cases
- `tests/test_p1_b_5_golden_dataset.py`: `4` cases
- `tests/test_p1_b_authoring_similarity.py`: `3` cases
- `tests/test_p1_b_governance.py`: `3` cases
- `tests/test_p1_c_enhancements.py`: `5` cases
- `tests/test_p2_provider_abstraction.py`: `9` cases
- `tests/test_phase11_env_evidence_generation.py`: `2` cases
- `tests/test_phase11_evidence_audit.py`: `1` cases
- `tests/test_phase11_evidence_generation.py`: `1` cases
- `tests/test_phase11_evidence_validation.py`: `4` cases
- `tests/test_phase11_preflight.py`: `1` cases
- `tests/test_phase11_production_governance.py`: `2` cases
- `tests/test_phase11_readiness.py`: `4` cases
- `tests/test_runtime_application_wiring.py`: `1` cases
- `tests/test_slot_extractor.py`: `1` cases
- `tests/test_turns_pipeline.py`: `3` cases

## Full Detailed Test Case List
- `tests/test_api_sessions.py::test_create_session_and_fetch_state_and_transcript`
- `tests/test_api_sessions.py::test_append_turn_and_state_version_increment`
- `tests/test_api_sessions.py::test_turns_debug_includes_vector_and_rerank_status_fields`
- `tests/test_api_sessions.py::test_turns_debug_defaults_status_fields_when_service_metadata_is_missing`
- `tests/test_api_sessions.py::test_list_sample_dialogues_returns_valid_example_json_files`
- `tests/test_api_sessions.py::test_admin_intents_list_endpoint_returns_items`
- `tests/test_architecture_boundaries.py::test_ops_admin_route_stays_http_adapter_only`
- `tests/test_architecture_boundaries.py::test_runtime_sessions_route_stays_http_adapter_only`
- `tests/test_architecture_boundaries.py::test_turn_processor_does_not_read_concrete_index_files`
- `tests/test_architecture_boundaries.py::test_keyword_recall_does_not_read_concrete_index_files`
- `tests/test_architecture_boundaries.py::test_vector_recall_does_not_construct_or_locate_vector_index_files`
- `tests/test_architecture_boundaries.py::test_runtime_core_respects_layer_dependencies`
- `tests/test_architecture_boundaries.py::test_runtime_infrastructure_respects_layer_dependencies`
- `tests/test_architecture_boundaries.py::test_intent_ops_governance_respects_layer_dependencies`
- `tests/test_architecture_boundaries.py::test_quality_feedback_loop_respects_layer_dependencies`
- `tests/test_architecture_boundaries.py::test_runtime_application_respects_composition_boundary`
- `tests/test_architecture_boundaries.py::test_ops_application_respects_composition_boundary`
- `tests/test_candidate_merger.py::test_candidate_merger_merges_and_filters_inactive`
- `tests/test_context_builder.py::test_context_builder_returns_version_and_parts`
- `tests/test_frontend_demo.py::test_demo_ui_served_from_root_with_three_panels`
- `tests/test_frontend_demo.py::test_demo_static_assets_are_served`
- `tests/test_frontend_demo.py::test_admin_ui_is_served`
- `tests/test_intent_decision.py::test_switch_only_when_delta_or_strong_trigger`
- `tests/test_ops_application_wiring.py::test_ops_application_splits_governance_and_feedback_wiring`
- `tests/test_p0_2_pipeline.py::test_build_index_and_top3_contains_expected_intents`
- `tests/test_p0_5_delivery.py::test_p0_5_required_artifacts_exist`
- `tests/test_p0_5_delivery.py::test_run_eval_outputs_required_metrics_json`
- `tests/test_p1_a_governance.py::test_admin_review_intent_flags_low_quality_and_overlap`
- `tests/test_p1_a_governance.py::test_turn_response_includes_debug_explanation`
- `tests/test_p1_a_governance.py::test_feedback_capture_endpoint`
- `tests/test_p1_a_governance.py::test_feedback_to_recommendation_loop_end_to_end`
- `tests/test_p1_a_governance.py::test_build_index_generates_intent_version_record`
- `tests/test_p1_a_governance.py::test_run_eval_includes_confusion_pairs_and_debug_cases`
- `tests/test_p1_b_5_golden_dataset.py::test_normalize_eval_case_supports_legacy_schema`
- `tests/test_p1_b_5_golden_dataset.py::test_normalize_eval_case_supports_enhanced_schema`
- `tests/test_p1_b_5_golden_dataset.py::test_group_cases_by_type_uses_default_golden_for_missing_case_type`
- `tests/test_p1_b_5_golden_dataset.py::test_run_eval_supports_enhanced_expected_structure_and_case_type`
- `tests/test_p1_b_authoring_similarity.py::test_generate_intent_draft_is_draft_only`
- `tests/test_p1_b_authoring_similarity.py::test_similarity_explorer_returns_top_similar_intents`
- `tests/test_p1_b_authoring_similarity.py::test_governance_services_accept_injected_intent_catalog`
- `tests/test_p1_b_governance.py::test_confusion_matrix_aggregates_eval_failures_and_wrong_intent_feedback`
- `tests/test_p1_b_governance.py::test_release_gate_blocks_on_config_quality_overlap_eval_and_compliance_rules`
- `tests/test_p1_b_governance.py::test_release_gate_passes_when_all_rules_are_satisfied`
- `tests/test_p1_c_enhancements.py::test_business_friendly_editor_can_save_draft_and_review_it`
- `tests/test_p1_c_enhancements.py::test_csv_import_export_round_trip_intents_and_eval_cases`
- `tests/test_p1_c_enhancements.py::test_slot_quality_review_flags_missing_and_oversized_required_slots`
- `tests/test_p1_c_enhancements.py::test_merge_split_recommendation_uses_confusion_and_similarity_signals`
- `tests/test_p1_c_enhancements.py::test_model_experiment_compare_reports_metric_by_variant`
- `tests/test_p2_provider_abstraction.py::test_fallback_embedding_provider_returns_deterministic_vectors`
- `tests/test_p2_provider_abstraction.py::test_index_builder_reports_selected_embedding_provider`
- `tests/test_p2_provider_abstraction.py::test_reranking_uses_provider_score_when_available`
- `tests/test_p2_provider_abstraction.py::test_reranking_always_uses_provider_order`
- `tests/test_p2_provider_abstraction.py::test_vector_recall_returns_explicit_status_when_sqlite_vec_unavailable`
- `tests/test_p2_provider_abstraction.py::test_vector_recall_returns_explicit_status_when_sqlite_search_empty`
- `tests/test_p2_provider_abstraction.py::test_reranking_returns_explicit_status_on_provider_timeout`
- `tests/test_p2_provider_abstraction.py::test_reranking_returns_explicit_status_on_empty_provider_scores`
- `tests/test_p2_provider_abstraction.py::test_reranking_openrouter_transport_failure_is_provider_error`
- `tests/test_phase11_env_evidence_generation.py::test_generate_phase11_env_evidence_success`
- `tests/test_phase11_env_evidence_generation.py::test_generate_phase11_env_evidence_fails_without_required_owner`
- `tests/test_phase11_evidence_audit.py::test_audit_phase11_evidence_dir_skips_template_and_passes`
- `tests/test_phase11_evidence_generation.py::test_generate_phase11_local_evidence_and_validate`
- `tests/test_phase11_evidence_validation.py::test_phase11_evidence_template_exists_and_is_valid_json`
- `tests/test_phase11_evidence_validation.py::test_validate_phase11_evidence_script_accepts_template`
- `tests/test_phase11_evidence_validation.py::test_validate_phase11_evidence_rejects_staging_record_with_tbd_owners`
- `tests/test_phase11_evidence_validation.py::test_validate_phase11_evidence_rejects_staging_record_without_evidence_links`
- `tests/test_phase11_preflight.py::test_phase11_preflight_dry_run_outputs_expected_structure`
- `tests/test_phase11_production_governance.py::test_phase11_runbook_exists`
- `tests/test_phase11_production_governance.py::test_phase11_runbook_contains_required_gates_and_rollback_steps`
- `tests/test_phase11_readiness.py::test_phase11_readiness_not_ready_without_local_record`
- `tests/test_phase11_readiness.py::test_phase11_readiness_local_ready_with_only_local_record`
- `tests/test_phase11_readiness.py::test_phase11_readiness_production_ready_with_all_env_records`
- `tests/test_phase11_readiness.py::test_phase11_readiness_fails_when_target_is_production_ready_but_only_local_exists`
- `tests/test_runtime_application_wiring.py::test_create_runtime_application_injects_replaceable_runtime_core_dependencies`
- `tests/test_slot_extractor.py::test_extract_required_slots_from_text`
- `tests/test_turns_pipeline.py::test_turns_pipeline_progression_and_stability`
- `tests/test_turns_pipeline.py::test_turns_pipeline_debug_passes_vector_and_rerank_metadata`
- `tests/test_turns_pipeline.py::test_turns_pipeline_reproduces_empty_provider_scores_event`

## Warning Evidence
```text
=============================== warnings summary ===============================
../../../../opt/anaconda3/lib/python3.11/site-packages/fastapi/applications.py:18
  /opt/anaconda3/lib/python3.11/site-packages/fastapi/applications.py:18: DeprecationWarning: 'HTTP_422_UNPROCESSABLE_ENTITY' is deprecated. Use 'HTTP_422_UNPROCESSABLE_CONTENT' instead.
    from fastapi.exception_handlers import (

../../../../opt/anaconda3/lib/python3.11/site-packages/fastapi/applications.py:30
  /opt/anaconda3/lib/python3.11/site-packages/fastapi/applications.py:30: DeprecationWarning: 'HTTP_422_UNPROCESSABLE_ENTITY' is deprecated. Use 'HTTP_422_UNPROCESSABLE_CONTENT' instead.
    from fastapi.openapi.utils import get_openapi

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
================== 77 passed, 2 warnings in 87.69s (0:01:27) ===================
```

## Raw Evidence Files
- `docs/assessments/evidence/pytest_vv_latest.txt`
- `docs/assessments/evidence/pytest_collect_latest.txt`
