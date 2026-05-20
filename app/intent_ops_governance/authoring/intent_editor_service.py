from __future__ import annotations

from app.intent_ops_governance.contracts import IntentCatalog
from app.intent_ops_governance.review.intent_quality_review_service import IntentQualityReviewService


class IntentEditorService:
    def __init__(self, intent_catalog: IntentCatalog, intent_quality_review: IntentQualityReviewService) -> None:
        self.intent_catalog = intent_catalog
        self.intent_quality_review = intent_quality_review

    def save_draft(self, intent: dict) -> dict:
        draft = dict(intent)
        draft["status"] = "draft"
        review = self.intent_quality_review.review(draft, {"compare_with_existing_intents": False})
        return {"draft_intent": draft, "review": review}

    def list_intents(self) -> dict:
        intents = self.intent_catalog.load()
        return {
            "intents": [
                {
                    "intent_id": intent.get("intent_id"),
                    "name": intent.get("name", intent.get("intent_id")),
                    "status": intent.get("status", "active"),
                }
                for intent in intents
            ]
        }
