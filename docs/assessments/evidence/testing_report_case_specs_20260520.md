# Detailed Test Case Specification Report (2026-05-20)

This report is generated from test source code to provide case-level review evidence: purpose, representative inputs, expected checks, and why each case exists.

- Total test cases: `77`
- Generated at: `2026-05-20T21:08:37`

## Review Notes
- `Input` captures representative request/setup snippets from each test, not every fixture line.
- `Expected output/behavior` is derived from explicit assertions.

## tests/test_api_sessions.py

### 1. `test_create_session_and_fetch_state_and_transcript`
- Purpose: Create session and fetch state and transcript
- Input / setup evidence:
  - `create_resp = client.post('/sessions')`
  - `state_resp = client.get(f'/sessions/{session_id}/state')`
  - `transcript_resp = client.get(f'/sessions/{session_id}/transcript')`
- Expected output / behavior (assertions):
  - `assert create_resp.status_code == 200`
  - `assert state_resp.status_code == 200`
  - `assert state['session_id'] == session_id`
  - `assert state['state_version'] == 1`
  - `assert transcript_resp.status_code == 200`
- Why this case is needed: Protects external API behavior and user-facing session stability.

### 2. `test_append_turn_and_state_version_increment`
- Purpose: Append turn and state version increment
- Input / setup evidence:
  - `append_resp = client.post( f'/sessions/{session_id}/transcript', json={'speaker': 'customer', 'text': '我转账失败了'}, )`
  - `patch_resp = client.post( f'/sessions/{session_id}/state/patch', json={'customer_goal': 'resolve_transfer_issue'}, )`
  - `state_resp = client.get(f'/sessions/{session_id}/state')`
- Expected output / behavior (assertions):
  - `assert append_resp.status_code == 200`
  - `assert patch_resp.status_code == 200`
  - `assert state['state_version'] == 2`
  - `assert state['customer_goal'] == 'resolve_transfer_issue'`
  - `assert len(turns) == 1`
- Why this case is needed: Protects external API behavior and user-facing session stability.

### 3. `test_turns_debug_includes_vector_and_rerank_status_fields`
- Purpose: Turns debug includes vector and rerank status fields
- Input / setup evidence:
  - `resp = client.post(f'/sessions/{session_id}/turns', json={'speaker': 'customer', 'text': '测试 debug 字段透传'})`
  - `return { 'vector_candidates': [], 'vector_status': 'sqlite_vec_unavailable', 'vector_error': 'mock vector backend unavailable', }`
  - `return { 'reranked_candidates': [], 'rerank_status': 'provider_error', 'rerank_error': 'mock rerank provider timeout', }`
- Expected output / behavior (assertions):
  - `assert resp.status_code == 200`
  - `assert debug['vector_status'] == 'sqlite_vec_unavailable'`
  - `assert debug['vector_error'] == 'mock vector backend unavailable'`
  - `assert debug['rerank_status'] == 'provider_error'`
  - `assert debug['rerank_error'] == 'mock rerank provider timeout'`
- Why this case is needed: Protects model/provider behavior under normal and failure paths.

### 4. `test_turns_debug_defaults_status_fields_when_service_metadata_is_missing`
- Purpose: Turns debug defaults status fields when service metadata is missing
- Input / setup evidence:
  - `resp = client.post(f'/sessions/{session_id}/turns', json={'speaker': 'customer', 'text': '测试默认 debug 字段'})`
  - `session_id = client.post('/sessions').json()['session_id']`
- Expected output / behavior (assertions):
  - `assert resp.status_code == 200`
  - `assert debug['vector_status'] == 'unknown'`
  - `assert debug['vector_error'] is None`
  - `assert debug['rerank_status'] == 'unknown'`
  - `assert debug['rerank_error'] is None`
- Why this case is needed: Protects external API behavior and user-facing session stability.

### 5. `test_list_sample_dialogues_returns_valid_example_json_files`
- Purpose: List sample dialogues returns valid example json files
- Input / setup evidence:
  - `resp = client.get('/samples/dialogues')`
- Expected output / behavior (assertions):
  - `assert resp.status_code == 200`
  - `assert isinstance(samples, list)`
  - `assert any(sample['id'] == 'new_device_transfer_limit_dialogue' for sample in samples)`
  - `assert 'turns' in first`
  - `assert 'speaker' in first['turns'][0]`
- Why this case is needed: Protects external API behavior and user-facing session stability.

### 6. `test_admin_intents_list_endpoint_returns_items`
- Purpose: Admin intents list endpoint returns items
- Input / setup evidence:
  - `resp = client.get('/admin/intents')`
  - `assert any(item.get('intent_id') == 'transfer_failure_general' for item in body['intents'])`
- Expected output / behavior (assertions):
  - `assert resp.status_code == 200`
  - `assert 'intents' in body`
  - `assert isinstance(body['intents'], list)`
  - `assert any(item.get('intent_id') == 'transfer_failure_general' for item in body['intents'])`
- Why this case is needed: Protects external API behavior and user-facing session stability.

## tests/test_architecture_boundaries.py

### 1. `test_ops_admin_route_stays_http_adapter_only`
- Purpose: Ops admin route stays http adapter only
- Input / setup evidence: (implicit via fixtures/module setup)
- Expected output / behavior (assertions):
  - `assert "app.ops_application" in imported_modules`
  - `assert not any( module.startswith( ( "app.intent_ops_governance", "app.quality_feedback_loop", "app.runtime_infrastructure", legacy_services_module, ) ) for module in imported_modules )`
- Why this case is needed: Prevents architecture regression and protects layer boundaries.

### 2. `test_runtime_sessions_route_stays_http_adapter_only`
- Purpose: Runtime sessions route stays http adapter only
- Input / setup evidence: (implicit via fixtures/module setup)
- Expected output / behavior (assertions):
  - `assert "app.runtime_application" in imported_modules`
  - `assert not any( module.startswith( ( "app.runtime_core", "app.runtime_infrastructure", "app.intent_ops_governance", "app.quality_feedback_loop", legacy_services_module, ) ) for module in imported_modules )`
- Why this case is needed: Prevents architecture regression and protects layer boundaries.

### 3. `test_turn_processor_does_not_read_concrete_index_files`
- Purpose: Turn processor does not read concrete index files
- Input / setup evidence: (implicit via fixtures/module setup)
- Expected output / behavior (assertions):
  - `assert "app.runtime_core.contracts" in imported_modules`
  - `assert "json" not in imported_modules`
  - `assert "intent_status.json" not in source`
  - `assert ".read_text(" not in source`
- Why this case is needed: Protects external API behavior and user-facing session stability.

### 4. `test_keyword_recall_does_not_read_concrete_index_files`
- Purpose: Keyword recall does not read concrete index files
- Input / setup evidence: (implicit via fixtures/module setup)
- Expected output / behavior (assertions):
  - `assert "app.runtime_core.contracts" in imported_modules`
  - `assert "json" not in imported_modules`
  - `assert "keyword_index.json" not in source`
  - `assert ".read_text(" not in source`
- Why this case is needed: Prevents functional regressions in the corresponding feature flow.

### 5. `test_vector_recall_does_not_construct_or_locate_vector_index_files`
- Purpose: Vector recall does not construct or locate vector index files
- Input / setup evidence: (implicit via fixtures/module setup)
- Expected output / behavior (assertions):
  - `assert "app.runtime_core.contracts" in imported_modules`
  - `assert "app.runtime_infrastructure.stores.sqlite_vec_store" not in imported_modules`
  - `assert "vector_index.sqlite" not in source`
  - `assert "index_dir" not in source`
- Why this case is needed: Protects model/provider behavior under normal and failure paths.

### 6. `test_runtime_core_respects_layer_dependencies`
- Purpose: Runtime core respects layer dependencies
- Input / setup evidence: (implicit via fixtures/module setup)
- Expected output / behavior (assertions):
  - `assert not violations, f"runtime_core forbidden imports: {violations}"`
- Why this case is needed: Prevents architecture regression and protects layer boundaries.

### 7. `test_runtime_infrastructure_respects_layer_dependencies`
- Purpose: Runtime infrastructure respects layer dependencies
- Input / setup evidence: (implicit via fixtures/module setup)
- Expected output / behavior (assertions):
  - `assert not violations, f"runtime_infrastructure forbidden imports: {violations}"`
- Why this case is needed: Prevents architecture regression and protects layer boundaries.

### 8. `test_intent_ops_governance_respects_layer_dependencies`
- Purpose: Intent ops governance respects layer dependencies
- Input / setup evidence: (implicit via fixtures/module setup)
- Expected output / behavior (assertions):
  - `assert not violations, f"intent_ops_governance forbidden imports: {violations}"`
- Why this case is needed: Prevents architecture regression and protects layer boundaries.

### 9. `test_quality_feedback_loop_respects_layer_dependencies`
- Purpose: Quality feedback loop respects layer dependencies
- Input / setup evidence: (implicit via fixtures/module setup)
- Expected output / behavior (assertions):
  - `assert not violations, f"quality_feedback_loop forbidden imports: {violations}"`
- Why this case is needed: Prevents architecture regression and protects layer boundaries.

### 10. `test_runtime_application_respects_composition_boundary`
- Purpose: Runtime application respects composition boundary
- Input / setup evidence: (implicit via fixtures/module setup)
- Expected output / behavior (assertions):
  - `assert not any( module.startswith( ( "app.api", "app.ops_application", "app.intent_ops_governance", ) ) for module in imported_modules )`
- Why this case is needed: Prevents architecture regression and protects layer boundaries.

### 11. `test_ops_application_respects_composition_boundary`
- Purpose: Ops application respects composition boundary
- Input / setup evidence: (implicit via fixtures/module setup)
- Expected output / behavior (assertions):
  - `assert not any( module.startswith( ( "app.api", "app.runtime_core", "app.runtime_application", ) ) for module in imported_modules )`
- Why this case is needed: Prevents architecture regression and protects layer boundaries.

## tests/test_candidate_merger.py

### 1. `test_candidate_merger_merges_and_filters_inactive`
- Purpose: Candidate merger merges and filters inactive
- Input / setup evidence:
  - `intent_status = { 'risk_control_new_device_transfer_limit': 'active', 'risk_control_account_limit': 'active', 'inactive_intent': 'inactive', }`
  - `{ 'intent_id': 'risk_control_new_device_transfer_limit', 'keyword_score': 0.88, 'matched_keywords': ['新手机'], 'source': 'keyword', },`
  - `{ 'intent_id': 'inactive_intent', 'keyword_score': 0.9, 'matched_keywords': ['测试'], 'source': 'keyword', },`
- Expected output / behavior (assertions):
  - `assert 'inactive_intent' not in ids`
  - `assert 'risk_control_new_device_transfer_limit' in ids`
  - `assert 'risk_control_account_limit' in ids`
  - `assert 'keyword' in target['sources']`
  - `assert 'vector' in target['sources']`
- Why this case is needed: Prevents functional regressions in the corresponding feature flow.

## tests/test_context_builder.py

### 1. `test_context_builder_returns_version_and_parts`
- Purpose: Context builder returns version and parts
- Input / setup evidence:
  - `new_turns=[{'speaker': 'customer', 'text': '我今天换了新手机登录，然后转不出去。'}],`
- Expected output / behavior (assertions):
  - `assert output['query_text_version'] == 'v0.1'`
  - `assert 'query_parts' in output`
  - `assert 'latest_customer_turn' in output['query_parts']`
  - `assert 'full_transcript' not in output['query_parts']`
- Why this case is needed: Protects external API behavior and user-facing session stability.

## tests/test_frontend_demo.py

### 1. `test_demo_ui_served_from_root_with_three_panels`
- Purpose: Demo ui served from root with three panels
- Input / setup evidence:
  - `response = client.get('/')`
- Expected output / behavior (assertions):
  - `assert response.status_code == 200`
  - `assert 'Customer Assist MVP0+' in html`
  - `assert 'Create Session' in html`
  - `assert 'Start Sample' in html`
  - `assert 'Next Turn' in html`
- Why this case is needed: Prevents functional regressions in the corresponding feature flow.

### 2. `test_demo_static_assets_are_served`
- Purpose: Demo static assets are served
- Input / setup evidence:
  - `style_response = client.get('/static/style.css')`
  - `script_response = client.get('/static/app.js')`
- Expected output / behavior (assertions):
  - `assert style_response.status_code == 200`
  - `assert '.dashboard' in style_response.text`
  - `assert script_response.status_code == 200`
  - `assert 'vector-status' in script_response.text`
  - `assert 'rerank-status' in script_response.text`
- Why this case is needed: Prevents functional regressions in the corresponding feature flow.

### 3. `test_admin_ui_is_served`
- Purpose: Admin ui is served
- Input / setup evidence:
  - `response = client.get('/admin-ui')`
- Expected output / behavior (assertions):
  - `assert response.status_code == 200`
  - `assert 'Intent Governance Console' in html`
  - `assert 'Run Quality Review' in html`
  - `assert 'Run Similarity Check' in html`
  - `assert '/static/admin.js' in html`
- Why this case is needed: Prevents functional regressions in the corresponding feature flow.

## tests/test_intent_decision.py

### 1. `test_switch_only_when_delta_or_strong_trigger`
- Purpose: Switch only when delta or strong trigger
- Input / setup evidence:
  - `current_state = {'current_primary_intent': {'intent_id': 'risk_control_account_limit', 'confidence': 0.82}}`
  - `{'intent_id': 'account_transfer_restriction', 'rerank_score': 0.88, 'reason': 'x', 'why_recalled': []},`
  - `{'intent_id': 'risk_control_account_limit', 'rerank_score': 0.83, 'reason': 'y', 'why_recalled': []},`
- Expected output / behavior (assertions):
  - `assert out['primary_intent']['intent_id'] == 'risk_control_account_limit'`
  - `assert out2['primary_intent']['intent_id'] == 'risk_control_new_device_transfer_limit'`
  - `assert out2['intent_changed'] is True`
- Why this case is needed: Prevents functional regressions in the corresponding feature flow.

## tests/test_ops_application_wiring.py

### 1. `test_ops_application_splits_governance_and_feedback_wiring`
- Purpose: Ops application splits governance and feedback wiring
- Input / setup evidence:
  - `review = app.review_intent({"intent_id": "x"}, {"strict": True})`
  - `gate = app.evaluate_release_gate({"intent_id": "x"}, {"metric": 1}, overlap_resolved=True)`
  - `return {"ok": True, "count": len(intents)}`
- Expected output / behavior (assertions):
  - `assert app.governance_app.__class__.__name__ == "OpsGovernanceApplication"`
  - `assert app.feedback_app.__class__.__name__ == "OpsFeedbackApplication"`
  - `assert review["intent_id"] == "x"`
  - `assert review["opts"] == {"strict": True}`
  - `assert gate["gate"] == "ok"`
- Why this case is needed: Protects quality feedback loop and continuous improvement workflow.

## tests/test_p0_2_pipeline.py

### 1. `test_build_index_and_top3_contains_expected_intents`
- Purpose: Build index and top3 contains expected intents
- Input / setup evidence:
  - `scores[c['intent_id']]['keyword_score'] = c.get('keyword_score', 0.0)`
  - `scores[c['intent_id']]['vector_score'] = c.get('vector_score', 0.0)`
  - `{ 'intent_id': intent_id, 'recall_score': 0.6 * v['keyword_score'] + 0.4 * v['vector_score'], 'keyword_score': v['keyword_score'], 'vector_score': v['vector_score'], 'sources': ['keyword', 'vector'], 'why_recalled': [], `
- Expected output / behavior (assertions):
  - `assert result['keyword_index_status'] == 'success'`
  - `assert result['vector_index_status'] == 'success'`
  - `assert result['embedding_mode'] == 'fallback'`
  - `assert 'risk_control_new_device_transfer_limit' in top3_ids`
  - `assert len(top3_ids) == 3`
- Why this case is needed: Prevents functional regressions in the corresponding feature flow.

## tests/test_p0_5_delivery.py

### 1. `test_p0_5_required_artifacts_exist`
- Purpose: P0 5 required artifacts exist
- Input / setup evidence: (implicit via fixtures/module setup)
- Expected output / behavior (assertions):
  - `assert path.exists(), f"missing required P0-5 artifact: {path}"`
- Why this case is needed: Prevents functional regressions in the corresponding feature flow.

### 2. `test_run_eval_outputs_required_metrics_json`
- Purpose: Run eval outputs required metrics json
- Input / setup evidence:
  - `result = subprocess.run( command, check=True, capture_output=True, text=True, timeout=30, env=env, )`
- Expected output / behavior (assertions):
  - `assert metrics["total_cases"] >= 1`
  - `assert 0.0 <= metrics["top1_accuracy"] <= 1.0`
  - `assert 0.0 <= metrics["top3_hit_rate"] <= 1.0`
  - `assert 0.0 <= metrics["slot_accuracy"] <= 1.0`
  - `assert isinstance(metrics["failed_cases"], list)`
- Why this case is needed: Prevents functional regressions in the corresponding feature flow.

## tests/test_p1_a_governance.py

### 1. `test_admin_review_intent_flags_low_quality_and_overlap`
- Purpose: Admin review intent flags low quality and overlap
- Input / setup evidence:
  - `response = client.post("/admin/review-intent", json=payload)`
  - `"new_intent": { "intent_id": "new_transfer_problem", "name": "转账问题", "description": "客户转账有问题", "positive_examples": ["转账不行"], "keywords": ["转账"], },`
  - `"review_options": { "compare_with_existing_intents": True, "top_k_similar": 5, "generate_improvement_suggestions": True, },`
- Expected output / behavior (assertions):
  - `assert response.status_code == 200`
  - `assert body["quality_score"] < 75`
  - `assert body["can_publish"] is False`
  - `assert "description_too_generic" in issue_types`
  - `assert "positive_examples_insufficient" in issue_types`
- Why this case is needed: Prevents functional regressions in the corresponding feature flow.

### 2. `test_turn_response_includes_debug_explanation`
- Purpose: Turn response includes debug explanation
- Input / setup evidence:
  - `response = client.post( f"/sessions/{session_id}/turns", json={"speaker": "customer", "text": "我今天换了新手机登录，提示账户存在安全风险"}, )`
  - `json={"speaker": "customer", "text": "我今天换了新手机登录，提示账户存在安全风险"},`
  - `session_id = client.post("/sessions").json()["session_id"]`
- Expected output / behavior (assertions):
  - `assert response.status_code == 200`
  - `assert "explanation" in debug`
  - `assert "why_selected" in debug["explanation"]`
  - `assert "why_not_others" in debug["explanation"]`
  - `assert len(debug["explanation"]["why_selected"]) >= 1`
- Why this case is needed: Protects external API behavior and user-facing session stability.

### 3. `test_feedback_capture_endpoint`
- Purpose: Feedback capture endpoint
- Input / setup evidence:
  - `feedback_payload = { "state_version": version, "displayed_intent": displayed_intent, "feedback": { "type": "wrong_intent", "correct_intent": "risk_control_new_device_transfer_limit", "comment": "客户明确说换新手机后不能转账", }, }`
  - `feedback_resp = client.post(f"/sessions/{session_id}/feedback", json=feedback_payload)`
  - `"feedback": { "type": "wrong_intent", "correct_intent": "risk_control_new_device_transfer_limit", "comment": "客户明确说换新手机后不能转账", },`
- Expected output / behavior (assertions):
  - `assert feedback_resp.status_code == 200`
  - `assert feedback_resp.json()["saved"] is True`
- Why this case is needed: Protects quality feedback loop and continuous improvement workflow.

### 4. `test_feedback_to_recommendation_loop_end_to_end`
- Purpose: Feedback to recommendation loop end to end
- Input / setup evidence:
  - `feedback_payload = { "state_version": turn_resp["state_version"], "displayed_intent": displayed_intent, "feedback": { "type": "wrong_intent", "correct_intent": "risk_control_new_device_transfer_limit", "comment": "客户明确说换`
  - `save_feedback = client.post(f"/sessions/{session_id}/feedback", json=feedback_payload)`
  - `rec_resp = client.post( "/admin/intent-recommendations/from-feedback", json={"feedback_records": records, "similar_intents": []}, )`
- Expected output / behavior (assertions):
  - `assert save_feedback.status_code == 200`
  - `assert save_feedback.json()["saved"] is True`
  - `assert records, "feedback records should be stored for the session"`
  - `assert rec_resp.status_code == 200`
  - `assert isinstance(recommendations, list)`
- Why this case is needed: Protects quality feedback loop and continuous improvement workflow.

### 5. `test_build_index_generates_intent_version_record`
- Purpose: Build index generates intent version record
- Input / setup evidence: (implicit via fixtures/module setup)
- Expected output / behavior (assertions):
  - `assert result["intent_version"]`
  - `assert version_files`
  - `assert payload["intent_version"]`
  - `assert "created_at" in payload`
- Why this case is needed: Prevents functional regressions in the corresponding feature flow.

### 6. `test_run_eval_includes_confusion_pairs_and_debug_cases`
- Purpose: Run eval includes confusion pairs and debug cases
- Input / setup evidence:
  - `result = subprocess.run( command, check=True, capture_output=True, text=True, timeout=30, env=env, )`
- Expected output / behavior (assertions):
  - `assert "confusion_pairs" in body`
  - `assert isinstance(body["confusion_pairs"], list)`
  - `assert debug_dir.exists()`
  - `assert list(debug_dir.glob("*.json"))`
- Why this case is needed: Prevents functional regressions in the corresponding feature flow.

## tests/test_p1_b_5_golden_dataset.py

### 1. `test_normalize_eval_case_supports_legacy_schema`
- Purpose: Normalize eval case supports legacy schema
- Input / setup evidence:
  - `case = { "case_id": "legacy_case", "turns": [{"speaker": "customer", "text": "x"}], "expected_primary_intent": "intent_legacy", "expected_slots": {"k": "v"}, }`
  - `"expected_slots": {"k": "v"},`
  - `assert normalized["expected"]["expected_slots"] == {"k": "v"}`
- Expected output / behavior (assertions):
  - `assert normalized["case_type"] == "golden"`
  - `assert normalized["expected"]["final_intent"] == "intent_legacy"`
  - `assert normalized["expected"]["acceptable_intents"] == ["intent_legacy"]`
  - `assert normalized["expected"]["expected_slots"] == {"k": "v"}`
- Why this case is needed: Prevents functional regressions in the corresponding feature flow.

### 2. `test_normalize_eval_case_supports_enhanced_schema`
- Purpose: Normalize eval case supports enhanced schema
- Input / setup evidence:
  - `"expected": { "final_intent": "intent_primary", "acceptable_intents": ["intent_primary", "intent_fallback"], "expected_slots": {"flag": True}, },`
  - `assert normalized["expected"]["expected_slots"] == {"flag": True}`
  - `"turns": [{"speaker": "customer", "text": "x"}],`
- Expected output / behavior (assertions):
  - `assert normalized["case_type"] == "regression"`
  - `assert normalized["expected"]["final_intent"] == "intent_primary"`
  - `assert normalized["expected"]["acceptable_intents"] == ["intent_primary", "intent_fallback"]`
  - `assert normalized["expected"]["expected_slots"] == {"flag": True}`
- Why this case is needed: Prevents functional regressions in the corresponding feature flow.

### 3. `test_group_cases_by_type_uses_default_golden_for_missing_case_type`
- Purpose: Group cases by type uses default golden for missing case type
- Input / setup evidence:
  - `{"case_id": "a", "case_type": "golden", "expected": {"final_intent": "i", "acceptable_intents": ["i"], "expected_slots": {}}},`
  - `{"case_id": "b", "expected": {"final_intent": "j", "acceptable_intents": ["j"], "expected_slots": {}}},`
  - `{"case_id": "c", "case_type": "edge", "expected": {"final_intent": "k", "acceptable_intents": ["k"], "expected_slots": {}}},`
- Expected output / behavior (assertions):
  - `assert set(grouped.keys()) == {"golden", "edge"}`
  - `assert [x["case_id"] for x in grouped["golden"]] == ["a", "b"]`
  - `assert [x["case_id"] for x in grouped["edge"]] == ["c"]`
- Why this case is needed: Prevents functional regressions in the corresponding feature flow.

### 4. `test_run_eval_supports_enhanced_expected_structure_and_case_type`
- Purpose: Run eval supports enhanced expected structure and case type
- Input / setup evidence:
  - `result = run_eval_module.run_eval(cases_path)`
  - `"expected": { "final_intent": "intent_primary", "acceptable_intents": ["intent_primary", "intent_fallback"], "expected_slots": {"flag": True}, },`
  - `"turns": [{"speaker": "customer", "text": "primary"}],`
- Expected output / behavior (assertions):
  - `assert result["total_cases"] == 2`
  - `assert result["top1_accuracy"] == 1.0`
  - `assert result["top3_hit_rate"] == 1.0`
  - `assert result["slot_accuracy"] == 1.0`
  - `assert result["failed_cases"] == []`
- Why this case is needed: Prevents functional regressions in the corresponding feature flow.

## tests/test_p1_b_authoring_similarity.py

### 1. `test_generate_intent_draft_is_draft_only`
- Purpose: Generate intent draft is draft only
- Input / setup evidence:
  - `response = client.post( "/admin/generate-intent-draft", json={"business_description": "客户换手机后无法转账，页面提示账户存在安全风险"}, )`
- Expected output / behavior (assertions):
  - `assert response.status_code == 200`
  - `assert draft_intent["status"] == "draft"`
  - `assert draft_intent["status"] != "active"`
  - `assert draft_intent["intent_id"]`
  - `assert draft_intent["name"]`
- Why this case is needed: Prevents functional regressions in the corresponding feature flow.

### 2. `test_similarity_explorer_returns_top_similar_intents`
- Purpose: Similarity explorer returns top similar intents
- Input / setup evidence:
  - `response = client.get("/admin/intents/risk_control_new_device_transfer_limit/similar")`
- Expected output / behavior (assertions):
  - `assert response.status_code == 200`
  - `assert body["intent_id"] == "risk_control_new_device_transfer_limit"`
  - `assert similar_intents`
  - `assert len(similar_intents) <= 10`
  - `assert all(item["intent_id"] != body["intent_id"] for item in similar_intents)`
- Why this case is needed: Protects external API behavior and user-facing session stability.

### 3. `test_governance_services_accept_injected_intent_catalog`
- Purpose: Governance services accept injected intent catalog
- Input / setup evidence: (implicit via fixtures/module setup)
- Expected output / behavior (assertions):
  - `assert editor.list_intents()["intents"][0]["intent_id"] == "fake_transfer_limit"`
  - `assert IntentAuthoringAssistantService(intent_catalog=catalog).generate_draft("换手机以后转账风险提示")[ "draft_intent" ]["status"] == "draft"`
  - `assert IntentSimilarityExplorerService(intent_catalog=catalog).find_similar("fake_transfer_limit")["similar_intents"][ 0 ]["intent_id"] == "fake_password_reset"`
- Why this case is needed: Prevents functional regressions in the corresponding feature flow.

## tests/test_p1_b_governance.py

### 1. `test_confusion_matrix_aggregates_eval_failures_and_wrong_intent_feedback`
- Purpose: Confusion matrix aggregates eval failures and wrong intent feedback
- Input / setup evidence:
  - `{"expected_intent": "risk_control_new_device_transfer_limit", "predicted_intent": "risk_control_account_limit"},`
  - `{"expected": "risk_control_new_device_transfer_limit", "predicted": "risk_control_account_limit"},`
  - `{ "displayed_intent": "risk_control_account_limit", "feedback": { "type": "wrong_intent", "correct_intent": "risk_control_new_device_transfer_limit", }, },`
- Expected output / behavior (assertions):
  - `assert body == { "confusion_pairs": [ { "expected": "risk_control_new_device_transfer_limit", "predicted": "risk_control_account_limit", "count": 3, }, { "expected": "daily_transfer_limit", "predicted": "account_transfer`
- Why this case is needed: Protects quality feedback loop and continuous improvement workflow.

### 2. `test_release_gate_blocks_on_config_quality_overlap_eval_and_compliance_rules`
- Purpose: Release gate blocks on config quality overlap eval and compliance rules
- Input / setup evidence:
  - `validation={ "validation_passed": False, "errors": ["draft_high_risk: invalid status"], },`
  - `quality_review={ "quality_score": 74, "similar_existing_intents": [ {"intent_id": "risk_control_account_limit", "similarity_score": 0.89} ], },`
  - `{"intent_id": "risk_control_account_limit", "similarity_score": 0.89}`
- Expected output / behavior (assertions):
  - `assert body["release_gate"] == "blocked"`
  - `assert body["blocking_reasons"] == [ "Config validation failed: draft_high_risk: invalid status", "Quality score 74 is below required threshold 75.", "High overlap with risk_control_account_limit (0.89) is unresolved.", `
- Why this case is needed: Prevents functional regressions in the corresponding feature flow.

### 3. `test_release_gate_passes_when_all_rules_are_satisfied`
- Purpose: Release gate passes when all rules are satisfied
- Input / setup evidence:
  - `quality_review={ "quality_score": 88, "similar_existing_intents": [ {"intent_id": "risk_control_account_limit", "similarity_score": 0.72} ], },`
  - `{"intent_id": "risk_control_account_limit", "similarity_score": 0.72}`
- Expected output / behavior (assertions):
  - `assert body == { "release_gate": "passed", "blocking_reasons": [], }`
- Why this case is needed: Prevents functional regressions in the corresponding feature flow.

## tests/test_p1_c_enhancements.py

### 1. `test_business_friendly_editor_can_save_draft_and_review_it`
- Purpose: Business friendly editor can save draft and review it
- Input / setup evidence:
  - `response = client.post("/admin/intent-editor/drafts", json=payload)`
- Expected output / behavior (assertions):
  - `assert response.status_code == 200`
  - `assert body["draft_intent"]["status"] == "draft"`
  - `assert body["review"]["can_publish"] is True`
- Why this case is needed: Prevents functional regressions in the corresponding feature flow.

### 2. `test_csv_import_export_round_trip_intents_and_eval_cases`
- Purpose: Csv import export round trip intents and eval cases
- Input / setup evidence:
  - `import_response = client.post("/admin/import/intents-csv", json={"csv_path": str(intent_csv)})`
  - `export_response = client.post( "/admin/export/json", json={"items": import_response.json()["intents"]}, )`
  - `{ "intent_id": "csv_intent", "name": "CSV 意图", "description": "通过 CSV 导入的意图", "keywords": "csv|导入", "status": "draft", }`
- Expected output / behavior (assertions):
  - `assert import_response.status_code == 200`
  - `assert import_response.json()["intents"][0]["keywords"] == ["csv", "导入"]`
  - `assert export_response.status_code == 200`
  - `assert export_response.json()["items"][0]["intent_id"] == "csv_intent"`
- Why this case is needed: Prevents functional regressions in the corresponding feature flow.

### 3. `test_slot_quality_review_flags_missing_and_oversized_required_slots`
- Purpose: Slot quality review flags missing and oversized required slots
- Input / setup evidence:
  - `{ "intent_id": "too_many_slots", "required_slots": ["channel", "error_message", "new_device_login", "unknown_slot"], },`
  - `{"intent_id": "no_slots", "required_slots": []},`
- Expected output / behavior (assertions):
  - `assert "required_slots_too_many" in issue_types`
  - `assert "required_slot_unknown" in issue_types`
  - `assert "required_slots_too_few" in issue_types`
- Why this case is needed: Prevents functional regressions in the corresponding feature flow.

### 4. `test_merge_split_recommendation_uses_confusion_and_similarity_signals`
- Purpose: Merge split recommendation uses confusion and similarity signals
- Input / setup evidence:
  - `{ "expected": "risk_control_new_device_transfer_limit", "predicted": "risk_control_account_limit", "count": 12, }`
  - `{ "intent_id": "risk_control_account_limit", "similarity": 0.88, }`
- Expected output / behavior (assertions):
  - `assert result["recommendations"][0]["recommendation_type"] in {"split", "merge"}`
  - `assert result["recommendations"][0]["target_intent"] == "risk_control_account_limit"`
- Why this case is needed: Protects quality feedback loop and continuous improvement workflow.

### 5. `test_model_experiment_compare_reports_metric_by_variant`
- Purpose: Model experiment compare reports metric by variant
- Input / setup evidence: (implicit via fixtures/module setup)
- Expected output / behavior (assertions):
  - `assert result["experiment"] == "fallback_vs_candidate"`
  - `assert result["top1_accuracy"] == {"fallback": 0.68, "candidate": 0.76}`
- Why this case is needed: Prevents functional regressions in the corresponding feature flow.

## tests/test_p2_provider_abstraction.py

### 1. `test_fallback_embedding_provider_returns_deterministic_vectors`
- Purpose: Fallback embedding provider returns deterministic vectors
- Input / setup evidence: (implicit via fixtures/module setup)
- Expected output / behavior (assertions):
  - `assert len(a) == 32`
  - `assert a == b`
- Why this case is needed: Protects model/provider behavior under normal and failure paths.

### 2. `test_index_builder_reports_selected_embedding_provider`
- Purpose: Index builder reports selected embedding provider
- Input / setup evidence: (implicit via fixtures/module setup)
- Expected output / behavior (assertions):
  - `assert result["embedding_provider"] == "fallback"`
  - `assert result["embedding_mode"] == "fallback"`
- Why this case is needed: Protects model/provider behavior under normal and failure paths.

### 3. `test_reranking_uses_provider_score_when_available`
- Purpose: Reranking uses provider score when available
- Input / setup evidence:
  - `{ "intent_id": "a", "recall_score": 0.8, "keyword_score": 0.8, "why_recalled": [], },`
  - `{ "intent_id": "b", "recall_score": 0.79, "keyword_score": 0.79, "why_recalled": [], },`
- Expected output / behavior (assertions):
  - `assert ids[0] == "b"`
  - `assert calls["count"] == 1`
  - `assert any(item["reranker_score"] == 1.0 for item in result["reranked_candidates"])`
- Why this case is needed: Protects model/provider behavior under normal and failure paths.

### 4. `test_reranking_always_uses_provider_order`
- Purpose: Reranking always uses provider order
- Input / setup evidence:
  - `{ "intent_id": "a", "recall_score": 0.95, "keyword_score": 0.95, "why_recalled": [], },`
  - `{ "intent_id": "b", "recall_score": 0.6, "keyword_score": 0.5, "why_recalled": [], },`
- Expected output / behavior (assertions):
  - `assert result["reranked_candidates"][0]["intent_id"] == "a"`
  - `assert calls["count"] == 1`
  - `assert result["reranked_candidates"][0]["rerank_score"] == 1.0`
- Why this case is needed: Protects model/provider behavior under normal and failure paths.

### 5. `test_vector_recall_returns_explicit_status_when_sqlite_vec_unavailable`
- Purpose: Vector recall returns explicit status when sqlite vec unavailable
- Input / setup evidence: (implicit via fixtures/module setup)
- Expected output / behavior (assertions):
  - `assert out["vector_candidates"] == []`
  - `assert out["vector_status"] == "sqlite_vec_unavailable"`
  - `assert "missing extension" in (out["vector_error"] or "")`
  - `assert any("vector_recall.sqlite_vec_unavailable" in rec.message for rec in caplog.records)`
- Why this case is needed: Protects model/provider behavior under normal and failure paths.

### 6. `test_vector_recall_returns_explicit_status_when_sqlite_search_empty`
- Purpose: Vector recall returns explicit status when sqlite search empty
- Input / setup evidence: (implicit via fixtures/module setup)
- Expected output / behavior (assertions):
  - `assert out["vector_candidates"] == []`
  - `assert out["vector_status"] == "empty_results"`
  - `assert out["vector_error"] is None`
  - `assert any("vector_recall.empty_results" in rec.message for rec in caplog.records)`
  - `assert top_k == 20`
- Why this case is needed: Protects model/provider behavior under normal and failure paths.

### 7. `test_reranking_returns_explicit_status_on_provider_timeout`
- Purpose: Reranking returns explicit status on provider timeout
- Input / setup evidence:
  - `merged = [{"intent_id": "a", "recall_score": 0.95, "keyword_score": 0.95, "why_recalled": []}]`
- Expected output / behavior (assertions):
  - `assert out["reranked_candidates"] == []`
  - `assert out["rerank_status"] == "provider_error"`
  - `assert "TimeoutError" in (out["rerank_error"] or "")`
  - `assert any("rerank.provider_error" in rec.message for rec in caplog.records)`
- Why this case is needed: Protects model/provider behavior under normal and failure paths.

### 8. `test_reranking_returns_explicit_status_on_empty_provider_scores`
- Purpose: Reranking returns explicit status on empty provider scores
- Input / setup evidence:
  - `merged = [{"intent_id": "a", "recall_score": 0.95, "keyword_score": 0.95, "why_recalled": []}]`
- Expected output / behavior (assertions):
  - `assert out["reranked_candidates"] == []`
  - `assert out["rerank_status"] == "empty_provider_scores"`
  - `assert "empty scores" in (out["rerank_error"] or "")`
  - `assert any("rerank.empty_provider_scores" in rec.message for rec in caplog.records)`
- Why this case is needed: Protects model/provider behavior under normal and failure paths.

### 9. `test_reranking_openrouter_transport_failure_is_provider_error`
- Purpose: Reranking openrouter transport failure is provider error
- Input / setup evidence:
  - `merged = [{"intent_id": "a", "recall_score": 0.95, "keyword_score": 0.95, "why_recalled": []}]`
- Expected output / behavior (assertions):
  - `assert out["reranked_candidates"] == []`
  - `assert out["rerank_status"] == "provider_error"`
  - `assert "openrouter_rerank_request_failed" in (out["rerank_error"] or "")`
  - `assert any("rerank.provider_error" in rec.message for rec in caplog.records)`
- Why this case is needed: Protects model/provider behavior under normal and failure paths.

## tests/test_phase11_env_evidence_generation.py

### 1. `test_generate_phase11_env_evidence_success`
- Purpose: Generate phase11 env evidence success
- Input / setup evidence:
  - `result = subprocess.run( [ sys.executable, str(script), "--environment", "staging", "--output", str(output), "--executed-by", "alice", "--drill-type", "provider_failure", "--scenario", "staging provider timeout drill", "`
- Expected output / behavior (assertions):
  - `assert body["ok"] is True`
  - `assert output.exists()`
- Why this case is needed: Ensures release governance and operational readiness checks remain trustworthy.

### 2. `test_generate_phase11_env_evidence_fails_without_required_owner`
- Purpose: Generate phase11 env evidence fails without required owner
- Input / setup evidence:
  - `result = subprocess.run( [ sys.executable, str(script), "--environment", "prod", "--output", str(output), "--executed-by", "alice", "--drill-type", "release_gate", "--scenario", "prod release gate check", "--commands-exe`
- Expected output / behavior (assertions):
  - `assert result.returncode != 0`
- Why this case is needed: Ensures release governance and operational readiness checks remain trustworthy.

## tests/test_phase11_evidence_audit.py

### 1. `test_audit_phase11_evidence_dir_skips_template_and_passes`
- Purpose: Audit phase11 evidence dir skips template and passes
- Input / setup evidence:
  - `result = subprocess.run( [sys.executable, str(script), "--dir", str(evidence_dir)], check=True, capture_output=True, text=True, )`
- Expected output / behavior (assertions):
  - `assert body["ok"] is True`
  - `assert body["total_records"] == 0`
- Why this case is needed: Ensures release governance and operational readiness checks remain trustworthy.

## tests/test_phase11_evidence_generation.py

### 1. `test_generate_phase11_local_evidence_and_validate`
- Purpose: Generate phase11 local evidence and validate
- Input / setup evidence:
  - `gen = subprocess.run( [ sys.executable, str(ROOT / "scripts" / "generate_phase11_local_evidence.py"), "--output", str(output), "--executed-by", "ci-test", ], check=True, capture_output=True, text=True, )`
  - `validate = subprocess.run( [sys.executable, str(ROOT / "scripts" / "validate_phase11_evidence.py"), str(output)], check=True, capture_output=True, text=True, )`
- Expected output / behavior (assertions):
  - `assert gen_body["ok"] is True`
  - `assert output.exists()`
  - `assert payload["environment"] == "local-dev"`
  - `assert payload["executed_by"] == "ci-test"`
  - `assert validate_body["ok"] is True`
- Why this case is needed: Ensures release governance and operational readiness checks remain trustworthy.

## tests/test_phase11_evidence_validation.py

### 1. `test_phase11_evidence_template_exists_and_is_valid_json`
- Purpose: Phase11 evidence template exists and is valid json
- Input / setup evidence: (implicit via fixtures/module setup)
- Expected output / behavior (assertions):
  - `assert template.exists(), f"missing evidence template: {template}"`
  - `assert payload["environment"] in {"local-dev", "staging", "prod"}`
- Why this case is needed: Ensures release governance and operational readiness checks remain trustworthy.

### 2. `test_validate_phase11_evidence_script_accepts_template`
- Purpose: Validate phase11 evidence script accepts template
- Input / setup evidence:
  - `result = subprocess.run( [sys.executable, str(script), str(template)], check=True, capture_output=True, text=True, )`
- Expected output / behavior (assertions):
  - `assert body["ok"] is True`
- Why this case is needed: Ensures release governance and operational readiness checks remain trustworthy.

### 3. `test_validate_phase11_evidence_rejects_staging_record_with_tbd_owners`
- Purpose: Validate phase11 evidence rejects staging record with tbd owners
- Input / setup evidence:
  - `result = subprocess.run( [sys.executable, str(script), str(target)], capture_output=True, text=True, )`
- Expected output / behavior (assertions):
  - `assert result.returncode != 0`
- Why this case is needed: Ensures release governance and operational readiness checks remain trustworthy.

### 4. `test_validate_phase11_evidence_rejects_staging_record_without_evidence_links`
- Purpose: Validate phase11 evidence rejects staging record without evidence links
- Input / setup evidence:
  - `result = subprocess.run( [sys.executable, str(script), str(target)], capture_output=True, text=True, )`
- Expected output / behavior (assertions):
  - `assert result.returncode != 0`
- Why this case is needed: Ensures release governance and operational readiness checks remain trustworthy.

## tests/test_phase11_preflight.py

### 1. `test_phase11_preflight_dry_run_outputs_expected_structure`
- Purpose: Phase11 preflight dry run outputs expected structure
- Input / setup evidence:
  - `result = subprocess.run( [sys.executable, str(script), "--dry-run"], check=True, capture_output=True, text=True, )`
- Expected output / behavior (assertions):
  - `assert body["ok"] is True`
  - `assert body["dry_run"] is True`
  - `assert body["target_level"] == "local-ready"`
  - `assert body["meets_target"] is True`
  - `assert body["readiness_level"] == "dry-run"`
- Why this case is needed: Ensures release governance and operational readiness checks remain trustworthy.

## tests/test_phase11_production_governance.py

### 1. `test_phase11_runbook_exists`
- Purpose: Phase11 runbook exists
- Input / setup evidence: (implicit via fixtures/module setup)
- Expected output / behavior (assertions):
  - `assert runbook.exists(), f"missing production governance runbook: {runbook}"`
- Why this case is needed: Prevents functional regressions in the corresponding feature flow.

### 2. `test_phase11_runbook_contains_required_gates_and_rollback_steps`
- Purpose: Phase11 runbook contains required gates and rollback steps
- Input / setup evidence: (implicit via fixtures/module setup)
- Expected output / behavior (assertions):
  - `assert marker in text, f"missing required runbook marker: {marker}"`
- Why this case is needed: Prevents functional regressions in the corresponding feature flow.

## tests/test_phase11_readiness.py

### 1. `test_phase11_readiness_not_ready_without_local_record`
- Purpose: Phase11 readiness not ready without local record
- Input / setup evidence:
  - `result = subprocess.run( [sys.executable, str(script), "--dir", str(tmp_path)], capture_output=True, text=True, )`
- Expected output / behavior (assertions):
  - `assert result.returncode != 0`
  - `assert body["readiness_level"] == "not-ready"`
- Why this case is needed: Ensures release governance and operational readiness checks remain trustworthy.

### 2. `test_phase11_readiness_local_ready_with_only_local_record`
- Purpose: Phase11 readiness local ready with only local record
- Input / setup evidence:
  - `result = subprocess.run( [sys.executable, str(script), "--dir", str(tmp_path)], check=True, capture_output=True, text=True, )`
- Expected output / behavior (assertions):
  - `assert body["readiness_level"] == "local-ready"`
  - `assert body["meets_target"] is True`
- Why this case is needed: Ensures release governance and operational readiness checks remain trustworthy.

### 3. `test_phase11_readiness_production_ready_with_all_env_records`
- Purpose: Phase11 readiness production ready with all env records
- Input / setup evidence:
  - `result = subprocess.run( [sys.executable, str(script), "--dir", str(tmp_path)], check=True, capture_output=True, text=True, )`
- Expected output / behavior (assertions):
  - `assert body["readiness_level"] == "production-ready"`
  - `assert body["meets_target"] is True`
- Why this case is needed: Ensures release governance and operational readiness checks remain trustworthy.

### 4. `test_phase11_readiness_fails_when_target_is_production_ready_but_only_local_exists`
- Purpose: Phase11 readiness fails when target is production ready but only local exists
- Input / setup evidence:
  - `result = subprocess.run( [sys.executable, str(script), "--dir", str(tmp_path), "--target-level", "production-ready"], capture_output=True, text=True, )`
- Expected output / behavior (assertions):
  - `assert result.returncode != 0`
  - `assert body["readiness_level"] == "local-ready"`
  - `assert body["meets_target"] is False`
- Why this case is needed: Ensures release governance and operational readiness checks remain trustworthy.

## tests/test_runtime_application_wiring.py

### 1. `test_create_runtime_application_injects_replaceable_runtime_core_dependencies`
- Purpose: Create runtime application injects replaceable runtime core dependencies
- Input / setup evidence:
  - `out = app.process_turn("s-1", {"speaker": "customer", "text": "hi"})`
  - `return {"session_id": session_id, "turn": turn, "status": "ok"}`
  - `return [{"intent_id": "intent_a"}]`
- Expected output / behavior (assertions):
  - `assert app.session_app.__class__.__name__ == "RuntimeSessionApplication"`
  - `assert app.feedback_app.__class__.__name__ == "RuntimeFeedbackApplication"`
  - `assert captured["intent_catalog"].__class__ is FakeIntentCatalog`
  - `assert captured["state_manager_dep"].__class__ is FakeStateManager`
  - `assert captured["transcript_store_dep"].__class__ is FakeTranscriptStore`
- Why this case is needed: Prevents functional regressions in the corresponding feature flow.

## tests/test_slot_extractor.py

### 1. `test_extract_required_slots_from_text`
- Purpose: Extract required slots from text
- Input / setup evidence: (implicit via fixtures/module setup)
- Expected output / behavior (assertions):
  - `assert slots['channel']['value'] == 'mobile_banking'`
  - `assert slots['new_device_login']['value'] is True`
  - `assert slots['error_message']['value'] == 'security_risk_limit'`
  - `assert slots['amount']['value'] == 2000`
  - `assert slots['customer_goal']['value'] == 'release_limit'`
- Why this case is needed: Prevents functional regressions in the corresponding feature flow.

## tests/test_turns_pipeline.py

### 1. `test_turns_pipeline_progression_and_stability`
- Purpose: Turns pipeline progression and stability
- Input / setup evidence:
  - `r1 = client.post(f'/sessions/{session_id}/turns', json={'speaker': 'customer', 'text': '我转账转不出去'})`
  - `r2 = client.post(f'/sessions/{session_id}/turns', json={'speaker': 'customer', 'text': '提示账户存在安全风险'})`
  - `r3 = client.post(f'/sessions/{session_id}/turns', json={'speaker': 'customer', 'text': '我今天换了新手机登录'})`
- Expected output / behavior (assertions):
  - `assert r1.status_code == 200`
  - `assert i1 in {'transfer_failure_general', 'account_transfer_restriction'}`
  - `assert i2 in {'risk_control_account_limit', 'risk_control_new_device_transfer_limit'}`
  - `assert i3 == 'risk_control_new_device_transfer_limit'`
  - `assert i4 == 'risk_control_new_device_transfer_limit'`
- Why this case is needed: Protects external API behavior and user-facing session stability.

### 2. `test_turns_pipeline_debug_passes_vector_and_rerank_metadata`
- Purpose: Turns pipeline debug passes vector and rerank metadata
- Input / setup evidence:
  - `resp = client.post(f'/sessions/{session_id}/turns', json={'speaker': 'customer', 'text': '任意问题'})`
  - `return { 'vector_candidates': [], 'vector_status': 'empty_results', 'vector_error': '', }`
  - `return { 'reranked_candidates': [], 'rerank_status': 'empty_candidates', 'rerank_error': '', }`
- Expected output / behavior (assertions):
  - `assert resp.status_code == 200`
  - `assert debug['vector_status'] == 'empty_results'`
  - `assert debug['vector_error'] == ''`
  - `assert debug['rerank_status'] == 'empty_candidates'`
  - `assert debug['rerank_error'] == ''`
- Why this case is needed: Protects model/provider behavior under normal and failure paths.

### 3. `test_turns_pipeline_reproduces_empty_provider_scores_event`
- Purpose: Turns pipeline reproduces empty provider scores event
- Input / setup evidence:
  - `client.post(f'/sessions/{session_id}/turns', json={'speaker': 'customer', 'text': text})`
  - `session_id = client.post('/sessions').json()['session_id']`
- Expected output / behavior (assertions):
  - `assert all(resp.status_code == 200 for resp in responses)`
  - `assert body3['debug']['rerank_status'] == 'empty_provider_scores'`
  - `assert 'empty scores' in (body3['debug']['rerank_error'] or '')`
- Why this case is needed: Protects model/provider behavior under normal and failure paths.

