from __future__ import annotations

from app.intent_ops_governance.contracts import IntentCatalog
from app.intent_ops_governance.review.intent_similarity_service import IntentSimilarityService


class IntentQualityReviewService:
    def __init__(self, intent_catalog: IntentCatalog) -> None:
        self.similarity = IntentSimilarityService()
        self.intent_catalog = intent_catalog

    def review(self, new_intent: dict, review_options: dict | None = None) -> dict:
        review_options = review_options or {}
        issues = []
        score = 100

        required_fields = ["intent_id", "name", "description", "positive_examples", "keywords"]
        for field in required_fields:
            value = new_intent.get(field)
            if value is None or value == "" or value == []:
                score -= 15
                issues.append(
                    {"severity": "error", "type": "missing_required_field", "message": f"{field} is required."}
                )

        description = str(new_intent.get("description", ""))
        if len(description) < 12 or "问题" in description:
            score -= 12
            issues.append(
                {
                    "severity": "warning",
                    "type": "description_too_generic",
                    "message": "description is too short or generic.",
                }
            )

        positive_examples = new_intent.get("positive_examples", [])
        if len(positive_examples) < 3:
            score -= 12
            issues.append(
                {
                    "severity": "warning",
                    "type": "positive_examples_insufficient",
                    "message": f"positive_examples has {len(positive_examples)} item(s); suggest at least 3.",
                }
            )

        negative_examples = new_intent.get("negative_examples", [])
        if len(negative_examples) < 2:
            score -= 8
            issues.append(
                {
                    "severity": "warning",
                    "type": "negative_examples_insufficient",
                    "message": f"negative_examples has {len(negative_examples)} item(s); suggest at least 2.",
                }
            )

        if len(new_intent.get("keywords", [])) < 3:
            score -= 8
            issues.append({"severity": "warning", "type": "keywords_insufficient", "message": "keywords are insufficient."})

        if not new_intent.get("clarification_questions"):
            score -= 6
            issues.append(
                {
                    "severity": "warning",
                    "type": "clarification_questions_missing",
                    "message": "clarification_questions are missing.",
                }
            )

        if not new_intent.get("compliance_notes"):
            score -= 6
            issues.append(
                {"severity": "warning", "type": "compliance_notes_missing", "message": "compliance_notes are missing."}
            )

        existing = self.intent_catalog.load()
        similar_existing_intents = []
        if review_options.get("compare_with_existing_intents", True):
            for intent in existing:
                result = self.similarity.compare(new_intent, intent)
                similar_existing_intents.append(
                    {
                        "intent_id": intent["intent_id"],
                        "name": intent.get("name", intent["intent_id"]),
                        "similarity_score": result["overlap_score"],
                        "overlap_reason": (
                            f"name={result['overlap_dimensions']['name_similarity']}, "
                            f"description={result['overlap_dimensions']['description_similarity']}, "
                            f"keywords={result['overlap_dimensions']['keyword_overlap']}"
                        ),
                    }
                )

            similar_existing_intents.sort(key=lambda item: item["similarity_score"], reverse=True)
            top_k = int(review_options.get("top_k_similar", 5))
            similar_existing_intents = similar_existing_intents[:top_k]
            if similar_existing_intents and similar_existing_intents[0]["similarity_score"] >= 0.85:
                score -= 14
                issues.append(
                    {
                        "severity": "warning",
                        "type": "high_overlap_existing_intent",
                        "message": "new intent has high overlap with an existing intent.",
                    }
                )

        score = max(0, min(100, score))
        if score >= 85:
            quality_level = "high"
        elif score >= 75:
            quality_level = "acceptable"
        else:
            quality_level = "needs_improvement"

        can_publish = score >= 75 and not any(item["severity"] == "error" for item in issues)

        summary = (
            "Intent quality looks good."
            if can_publish
            else "Intent needs improvement before publishing due to quality and/or overlap issues."
        )
        improvement_suggestions = {
            "add_positive_examples": len(positive_examples) < 3,
            "add_negative_examples": len(negative_examples) < 2,
            "expand_keywords": len(new_intent.get("keywords", [])) < 3,
            "add_clarification_questions": not bool(new_intent.get("clarification_questions")),
            "add_compliance_notes": not bool(new_intent.get("compliance_notes")),
        }

        return {
            "quality_score": score,
            "quality_level": quality_level,
            "can_publish": can_publish,
            "summary": summary,
            "issues": issues,
            "similar_existing_intents": similar_existing_intents,
            "improvement_suggestions": improvement_suggestions,
        }
