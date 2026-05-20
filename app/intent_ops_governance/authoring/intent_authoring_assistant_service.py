from __future__ import annotations

from app.intent_ops_governance.contracts import IntentCatalog
from app.intent_ops_governance.review.intent_similarity_service import IntentSimilarityService


class IntentAuthoringAssistantService:
    def __init__(self, intent_catalog: IntentCatalog) -> None:
        self.intent_catalog = intent_catalog
        self.similarity = IntentSimilarityService()

    def generate_draft(self, business_description: str) -> dict:
        existing_intents = self.intent_catalog.load()
        pseudo_intent = {
            "name": business_description,
            "description": business_description,
            "positive_examples": [business_description],
            "keywords": [token for token in business_description.split() if token],
        }

        best_match = None
        best_score = -1.0
        for intent in existing_intents:
            result = self.similarity.compare(pseudo_intent, intent)
            score = float(result["overlap_score"])
            if score > best_score:
                best_score = score
                best_match = intent

        if best_match is None:
            best_match = {
                "intent_id": "new_intent_draft",
                "name": "新意图草稿",
            }

        return {
            "draft_intent": {
                "intent_id": best_match.get("intent_id", "new_intent_draft"),
                "name": best_match.get("name", "新意图草稿"),
                "description": "",
                "positive_examples": [],
                "negative_examples": [],
                "keywords": [],
                "required_slots": [],
                "clarification_questions": [],
                "compliance_notes": [],
                "status": "draft",
            }
        }
