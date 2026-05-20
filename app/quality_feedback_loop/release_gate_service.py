from __future__ import annotations


class ReleaseGateService:
    def evaluate(
        self,
        new_intent: dict | None = None,
        eval_result: dict | None = None,
        overlap_resolved: bool = False,
        *,
        candidate_intent: dict | None = None,
        validation: dict | None = None,
        quality_review: dict | None = None,
        eval_report: dict | None = None,
    ) -> dict:
        candidate = candidate_intent or new_intent or {}
        eval_data = eval_report or eval_result or {}
        blocking_reasons = []

        validation_data = validation or {"validation_passed": True, "errors": []}
        if not validation_data["validation_passed"]:
            for error in validation_data["errors"]:
                blocking_reasons.append(f"Config validation failed: {error}")

        review = quality_review or {
            "quality_score": 100,
            "similar_existing_intents": [],
        }
        quality_score = review["quality_score"]
        if quality_score < 75:
            blocking_reasons.append(f"Quality score {quality_score} is below required threshold 75.")

        high_overlap = [
            item for item in review["similar_existing_intents"] if item.get("similarity_score", 0.0) >= 0.85
        ]
        if high_overlap and not overlap_resolved:
            top = high_overlap[0]
            blocking_reasons.append(
                f"High overlap with {top['intent_id']} ({top['similarity_score']}) is unresolved."
            )

        top1_delta = eval_data.get("top1_delta")
        if top1_delta is not None and top1_delta < -0.03:
            blocking_reasons.append("Golden eval Top-1 dropped by more than 3%.")

        top3_hit_rate = eval_data.get("top3_hit_rate")
        if top3_hit_rate is not None and top3_hit_rate < 0.85:
            blocking_reasons.append(f"Top-3 hit rate {top3_hit_rate} is below required threshold 0.85.")

        if candidate.get("risk_level") == "high" and not candidate.get("compliance_notes"):
            blocking_reasons.append(f"High-risk intent {candidate.get('intent_id')} must include compliance_notes.")

        result = {
            "release_gate": "blocked" if blocking_reasons else "passed",
            "blocking_reasons": blocking_reasons,
        }
        return result
