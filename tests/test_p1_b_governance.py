from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.quality_feedback_loop.confusion_matrix_service import ConfusionMatrixService
from app.quality_feedback_loop.release_gate_service import ReleaseGateService


def _valid_intent(intent_id: str, *, risk_level: str = "medium", compliance_notes: list[str] | None = None) -> dict:
    return {
        "intent_id": intent_id,
        "name": f"{intent_id} name",
        "description": f"{intent_id} description with enough detail",
        "positive_examples": [f"{intent_id} example one", f"{intent_id} example two"],
        "keywords": [intent_id, "keyword"],
        "required_slots": [],
        "status": "active",
        "risk_level": risk_level,
        "compliance_notes": compliance_notes if compliance_notes is not None else ["follow policy"],
    }


def test_confusion_matrix_aggregates_eval_failures_and_wrong_intent_feedback():
    records = [
        {"expected_intent": "risk_control_new_device_transfer_limit", "predicted_intent": "risk_control_account_limit"},
        {"expected": "risk_control_new_device_transfer_limit", "predicted": "risk_control_account_limit"},
        {
            "displayed_intent": "risk_control_account_limit",
            "feedback": {
                "type": "wrong_intent",
                "correct_intent": "risk_control_new_device_transfer_limit",
            },
        },
        {
            "displayed_intent": "account_transfer_restriction",
            "feedback": {"type": "irrelevant_knowledge", "correct_intent": "risk_control_account_limit"},
        },
        {"expected_intent": "daily_transfer_limit", "predicted_intent": "account_transfer_restriction"},
    ]

    body = ConfusionMatrixService().build(records)

    assert body == {
        "confusion_pairs": [
            {
                "expected": "risk_control_new_device_transfer_limit",
                "predicted": "risk_control_account_limit",
                "count": 3,
            },
            {
                "expected": "daily_transfer_limit",
                "predicted": "account_transfer_restriction",
                "count": 1,
            },
        ]
    }



def test_release_gate_blocks_on_config_quality_overlap_eval_and_compliance_rules():
    intent = _valid_intent("draft_high_risk", risk_level="high", compliance_notes=[])
    body = ReleaseGateService().evaluate(
        candidate_intent=intent,
        validation={
            "validation_passed": False,
            "errors": ["draft_high_risk: invalid status"],
        },
        quality_review={
            "quality_score": 74,
            "similar_existing_intents": [
                {"intent_id": "risk_control_account_limit", "similarity_score": 0.89}
            ],
        },
        eval_report={"top3_hit_rate": 0.84},
    )

    assert body["release_gate"] == "blocked"
    assert body["blocking_reasons"] == [
        "Config validation failed: draft_high_risk: invalid status",
        "Quality score 74 is below required threshold 75.",
        "High overlap with risk_control_account_limit (0.89) is unresolved.",
        "Top-3 hit rate 0.84 is below required threshold 0.85.",
        "High-risk intent draft_high_risk must include compliance_notes.",
    ]



def test_release_gate_passes_when_all_rules_are_satisfied():
    intent = _valid_intent(
        "draft_safe_publish",
        risk_level="high",
        compliance_notes=["Verify identity before disclosing account status."],
    )
    body = ReleaseGateService().evaluate(
        candidate_intent=intent,
        validation={"validation_passed": True, "errors": []},
        quality_review={
            "quality_score": 88,
            "similar_existing_intents": [
                {"intent_id": "risk_control_account_limit", "similarity_score": 0.72}
            ],
        },
        eval_report={"top3_hit_rate": 0.91},
    )

    assert body == {
        "release_gate": "passed",
        "blocking_reasons": [],
    }
