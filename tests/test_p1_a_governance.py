import json
import os
import subprocess
import sys
from pathlib import Path

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.main import app
from app.quality_feedback_loop import feedback_store
from app.runtime_infrastructure.config.intent_index_builder import IntentIndexBuilder
from app.settings import settings


ROOT = Path(__file__).resolve().parents[1]


def test_admin_review_intent_flags_low_quality_and_overlap():
    client = TestClient(app)
    payload = {
        "new_intent": {
            "intent_id": "new_transfer_problem",
            "name": "转账问题",
            "description": "客户转账有问题",
            "positive_examples": ["转账不行"],
            "keywords": ["转账"],
        },
        "review_options": {
            "compare_with_existing_intents": True,
            "top_k_similar": 5,
            "generate_improvement_suggestions": True,
        },
    }
    response = client.post("/admin/review-intent", json=payload)
    assert response.status_code == 200
    body = response.json()

    assert body["quality_score"] < 75
    assert body["can_publish"] is False
    issue_types = {item["type"] for item in body["issues"]}
    assert "description_too_generic" in issue_types
    assert "positive_examples_insufficient" in issue_types
    assert body["similar_existing_intents"]


def test_turn_response_includes_debug_explanation():
    client = TestClient(app)
    session_id = client.post("/sessions").json()["session_id"]
    response = client.post(
        f"/sessions/{session_id}/turns",
        json={"speaker": "customer", "text": "我今天换了新手机登录，提示账户存在安全风险"},
    )
    assert response.status_code == 200
    debug = response.json()["debug"]

    assert "explanation" in debug
    assert "why_selected" in debug["explanation"]
    assert "why_not_others" in debug["explanation"]
    assert len(debug["explanation"]["why_selected"]) >= 1


def test_feedback_capture_endpoint():
    client = TestClient(app)
    session_id = client.post("/sessions").json()["session_id"]
    turn_resp = client.post(
        f"/sessions/{session_id}/turns",
        json={"speaker": "customer", "text": "账户受限不能转账"},
    ).json()
    version = turn_resp["state_version"]
    displayed_intent = turn_resp["conversation_state"]["current_primary_intent"]["intent_id"]

    feedback_payload = {
        "state_version": version,
        "displayed_intent": displayed_intent,
        "feedback": {
            "type": "wrong_intent",
            "correct_intent": "risk_control_new_device_transfer_limit",
            "comment": "客户明确说换新手机后不能转账",
        },
    }
    feedback_resp = client.post(f"/sessions/{session_id}/feedback", json=feedback_payload)
    assert feedback_resp.status_code == 200
    assert feedback_resp.json()["saved"] is True


def test_feedback_to_recommendation_loop_end_to_end():
    client = TestClient(app)
    session_id = client.post("/sessions").json()["session_id"]
    turn_resp = client.post(
        f"/sessions/{session_id}/turns",
        json={"speaker": "customer", "text": "账户受限不能转账"},
    ).json()

    displayed_intent = turn_resp["conversation_state"]["current_primary_intent"]["intent_id"]
    feedback_payload = {
        "state_version": turn_resp["state_version"],
        "displayed_intent": displayed_intent,
        "feedback": {
            "type": "wrong_intent",
            "correct_intent": "risk_control_new_device_transfer_limit",
            "comment": "客户明确说换新设备后无法转账",
        },
    }
    save_feedback = client.post(f"/sessions/{session_id}/feedback", json=feedback_payload)
    assert save_feedback.status_code == 200
    assert save_feedback.json()["saved"] is True

    records = feedback_store.list(session_id)
    assert records, "feedback records should be stored for the session"

    rec_resp = client.post(
        "/admin/intent-recommendations/from-feedback",
        json={"feedback_records": records, "similar_intents": []},
    )
    assert rec_resp.status_code == 200
    recommendations = rec_resp.json()["recommendations"]
    assert isinstance(recommendations, list)
    assert recommendations
    assert recommendations[0]["target_intent"] == displayed_intent


def test_build_index_generates_intent_version_record(tmp_path):
    old_embedding_mode = settings.embedding_mode
    old_embedding_provider = settings.embedding_provider
    settings.embedding_mode = "fallback"
    settings.embedding_provider = "fallback"

    output_dir = tmp_path / "index"
    versions_dir = tmp_path / "versions"
    try:
        result = IntentIndexBuilder(output_dir=output_dir, versions_dir=versions_dir).build()
        assert result["intent_version"]

        version_files = list(versions_dir.glob("intent_version_*.json"))
        assert version_files
        payload = json.loads(version_files[0].read_text(encoding="utf-8"))
        assert payload["intent_version"]
        assert "created_at" in payload
    finally:
        settings.embedding_mode = old_embedding_mode
        settings.embedding_provider = old_embedding_provider


def test_run_eval_includes_confusion_pairs_and_debug_cases(tmp_path):
    debug_dir = tmp_path / "debug_cases"
    command = [
        sys.executable,
        str(ROOT / "scripts" / "run_eval.py"),
        "--cases",
        str(ROOT / "examples" / "eval_cases.json"),
        "--debug-output-dir",
        str(debug_dir),
    ]
    env = os.environ.copy()
    env["EMBEDDING_MODE"] = "fallback"
    env["EMBEDDING_PROVIDER"] = "fallback"
    env["RERANKING_MODE"] = "fallback"
    env["RERANKER_PROVIDER"] = "fallback"
    env["OPENROUTER_API_KEY"] = ""
    env["OPENAI_API_KEY"] = ""

    result = subprocess.run(
        command,
        check=True,
        capture_output=True,
        text=True,
        timeout=30,
        env=env,
    )
    body = json.loads(result.stdout)

    assert "confusion_pairs" in body
    assert isinstance(body["confusion_pairs"], list)
    assert debug_dir.exists()
    assert list(debug_dir.glob("*.json"))
