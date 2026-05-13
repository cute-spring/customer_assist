from __future__ import annotations

from app.services.intent_quality_review_service import IntentQualityReviewService


class IntentEditorService:
    def save_draft(self, intent: dict) -> dict:
        draft = dict(intent)
        draft["status"] = "draft"
        review = IntentQualityReviewService().review(draft, {"compare_with_existing_intents": False})
        return {"draft_intent": draft, "review": review}
