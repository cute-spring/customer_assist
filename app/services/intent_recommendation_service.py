from __future__ import annotations


class IntentRecommendationService:
    def recommend(self, confusion_pairs: list[dict], similar_intents: list[dict]) -> dict:
        recommendations = []
        similarity_by_id = {item["intent_id"]: item.get("similarity", 0.0) for item in similar_intents}

        for pair in confusion_pairs:
            predicted = pair.get("predicted")
            expected = pair.get("expected")
            count = pair.get("count", 0)
            similarity = similarity_by_id.get(predicted, 0.0)
            if count >= 5 and similarity >= 0.85:
                recommendation_type = "split"
                reason = f"{predicted} is repeatedly confused with {expected} and has high similarity."
            else:
                recommendation_type = "merge"
                reason = f"{predicted} and {expected} need boundary review."
            recommendations.append(
                {
                    "recommendation_type": recommendation_type,
                    "target_intent": predicted,
                    "reason": reason,
                }
            )

        return {"recommendations": recommendations}
