import csv
import json
import sys
from pathlib import Path

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.main import app
from app.intent_ops_governance.review.slot_quality_review_service import SlotQualityReviewService
from app.quality_feedback_loop.intent_recommendation_service import IntentRecommendationService
from app.quality_feedback_loop.model_experiment_service import ModelExperimentService


def test_business_friendly_editor_can_save_draft_and_review_it():
    client = TestClient(app)
    payload = {
        "intent": {
            "intent_id": "draft_editor_intent",
            "name": "编辑器草稿意图",
            "description": "客户更换设备后反馈转账受限，需要坐席核实安全风险提示。",
            "positive_examples": ["我换手机以后转不了账", "新设备登录后提示安全风险"],
            "negative_examples": ["忘记密码", "查询转账记录"],
            "keywords": ["新设备", "换手机", "安全风险"],
            "strong_triggers": ["新设备登录"],
            "required_slots": ["new_device_login"],
            "clarification_questions": [{"slot": "new_device_login", "question": "近期是否更换过登录设备？"}],
            "compliance_notes": ["避免透露具体风控规则。"],
            "related_knowledge": [{"asset_id": "faq_new_device_001", "title": "新设备转账限制说明", "type": "FAQ"}],
            "status": "active",
        }
    }

    response = client.post("/admin/intent-editor/drafts", json=payload)

    assert response.status_code == 200
    body = response.json()
    assert body["draft_intent"]["status"] == "draft"
    assert body["review"]["can_publish"] is True


def test_csv_import_export_round_trip_intents_and_eval_cases(tmp_path):
    intent_csv = tmp_path / "intents.csv"
    with intent_csv.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=["intent_id", "name", "description", "keywords", "status"])
        writer.writeheader()
        writer.writerow(
            {
                "intent_id": "csv_intent",
                "name": "CSV 意图",
                "description": "通过 CSV 导入的意图",
                "keywords": "csv|导入",
                "status": "draft",
            }
        )

    client = TestClient(app)
    import_response = client.post("/admin/import/intents-csv", json={"csv_path": str(intent_csv)})
    assert import_response.status_code == 200
    assert import_response.json()["intents"][0]["keywords"] == ["csv", "导入"]

    export_response = client.post(
        "/admin/export/json",
        json={"items": import_response.json()["intents"]},
    )
    assert export_response.status_code == 200
    assert export_response.json()["items"][0]["intent_id"] == "csv_intent"


def test_slot_quality_review_flags_missing_and_oversized_required_slots():
    result = SlotQualityReviewService().review(
        [
            {
                "intent_id": "too_many_slots",
                "required_slots": ["channel", "error_message", "new_device_login", "unknown_slot"],
            },
            {"intent_id": "no_slots", "required_slots": []},
        ]
    )

    issue_types = {issue["type"] for issue in result["issues"]}
    assert "required_slots_too_many" in issue_types
    assert "required_slot_unknown" in issue_types
    assert "required_slots_too_few" in issue_types


def test_merge_split_recommendation_uses_confusion_and_similarity_signals():
    result = IntentRecommendationService().recommend(
        confusion_pairs=[
            {
                "expected": "risk_control_new_device_transfer_limit",
                "predicted": "risk_control_account_limit",
                "count": 12,
            }
        ],
        similar_intents=[
            {
                "intent_id": "risk_control_account_limit",
                "similarity": 0.88,
            }
        ],
    )

    assert result["recommendations"][0]["recommendation_type"] in {"split", "merge"}
    assert result["recommendations"][0]["target_intent"] == "risk_control_account_limit"


def test_model_experiment_compare_reports_metric_by_variant():
    result = ModelExperimentService().compare(
        experiment="fallback_vs_candidate",
        variants={
            "fallback": {"top1_accuracy": 0.68},
            "candidate": {"top1_accuracy": 0.76},
        },
    )

    assert result["experiment"] == "fallback_vs_candidate"
    assert result["top1_accuracy"] == {"fallback": 0.68, "candidate": 0.76}
