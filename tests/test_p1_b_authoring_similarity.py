from pathlib import Path
import sys

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.main import app


def test_generate_intent_draft_is_draft_only():
    client = TestClient(app)

    response = client.post(
        "/admin/generate-intent-draft",
        json={"business_description": "客户换手机后无法转账，页面提示账户存在安全风险"},
    )

    assert response.status_code == 200
    body = response.json()
    draft_intent = body["draft_intent"]

    assert draft_intent["status"] == "draft"
    assert draft_intent["status"] != "active"
    assert draft_intent["intent_id"]
    assert draft_intent["name"]


def test_similarity_explorer_returns_top_similar_intents():
    client = TestClient(app)

    response = client.get("/admin/intents/risk_control_new_device_transfer_limit/similar")

    assert response.status_code == 200
    body = response.json()

    assert body["intent_id"] == "risk_control_new_device_transfer_limit"
    similar_intents = body["similar_intents"]
    assert similar_intents
    assert len(similar_intents) <= 10
    assert all(item["intent_id"] != body["intent_id"] for item in similar_intents)
    assert similar_intents[0]["intent_id"] == "risk_control_account_limit"
    assert all("similarity" in item for item in similar_intents)
