from pathlib import Path
import sys

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.main import app
from app.intent_ops_governance.authoring.intent_authoring_assistant_service import IntentAuthoringAssistantService
from app.intent_ops_governance.authoring.intent_editor_service import IntentEditorService
from app.intent_ops_governance.review.intent_quality_review_service import IntentQualityReviewService
from app.intent_ops_governance.review.intent_similarity_explorer_service import IntentSimilarityExplorerService


class FakeIntentCatalog:
    def load(self) -> list[dict]:
        return [
            {
                "intent_id": "fake_transfer_limit",
                "name": "转账受限",
                "description": "客户换设备后转账受限",
                "positive_examples": ["换手机后不能转账", "新设备转账提示风险", "账户转账被限制"],
                "negative_examples": ["忘记密码", "查询余额"],
                "keywords": ["换手机", "转账", "风险"],
                "clarification_questions": [{"slot": "new_device_login", "question": "是否刚换过设备？"}],
                "compliance_notes": ["避免透露具体风控规则。"],
                "status": "active",
            },
            {
                "intent_id": "fake_password_reset",
                "name": "密码重置",
                "description": "客户忘记登录密码",
                "positive_examples": ["忘记密码", "登录密码输错"],
                "keywords": ["密码", "登录"],
                "status": "active",
            },
        ]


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


def test_governance_services_accept_injected_intent_catalog():
    catalog = FakeIntentCatalog()
    quality_review = IntentQualityReviewService(intent_catalog=catalog)
    editor = IntentEditorService(intent_catalog=catalog, intent_quality_review=quality_review)

    assert editor.list_intents()["intents"][0]["intent_id"] == "fake_transfer_limit"
    assert IntentAuthoringAssistantService(intent_catalog=catalog).generate_draft("换手机以后转账风险提示")[
        "draft_intent"
    ]["status"] == "draft"
    assert IntentSimilarityExplorerService(intent_catalog=catalog).find_similar("fake_transfer_limit")["similar_intents"][
        0
    ]["intent_id"] == "fake_password_reset"
