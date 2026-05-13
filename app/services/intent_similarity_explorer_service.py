from __future__ import annotations

from fastapi import HTTPException

from app.services.intent_config_loader import IntentConfigLoader
from app.services.intent_similarity_service import IntentSimilarityService


class IntentSimilarityExplorerService:
    def __init__(self) -> None:
        self.intent_loader = IntentConfigLoader()
        self.similarity = IntentSimilarityService()

    def find_similar(self, intent_id: str, top_k: int = 10) -> dict:
        intents = self.intent_loader.load()
        intent_map = {item["intent_id"]: item for item in intents}
        target = intent_map.get(intent_id)

        if target is None:
            raise HTTPException(status_code=404, detail=f"intent_id not found: {intent_id}")

        similar_intents = []
        for item in intents:
            if item["intent_id"] == intent_id:
                continue

            compared = self.similarity.compare(target, item)
            dims = compared["overlap_dimensions"]
            similar_intents.append(
                {
                    "intent_id": item["intent_id"],
                    "similarity": compared["overlap_score"],
                    "overlap_reason": (
                        f"name={dims['name_similarity']}, "
                        f"description={dims['description_similarity']}, "
                        f"keywords={dims['keyword_overlap']}"
                    ),
                }
            )

        similar_intents.sort(key=lambda x: x["similarity"], reverse=True)
        return {
            "intent_id": intent_id,
            "similar_intents": similar_intents[:top_k],
        }
