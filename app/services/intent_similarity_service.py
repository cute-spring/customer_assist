from __future__ import annotations


class IntentSimilarityService:
    def _tokenize(self, text: str) -> set[str]:
        if not text:
            return set()
        normalized = text.replace("，", " ").replace("。", " ").replace(",", " ").replace(".", " ")
        return {token.strip() for token in normalized.split() if token.strip()}

    def _jaccard(self, a: set[str], b: set[str]) -> float:
        if not a and not b:
            return 1.0
        if not a or not b:
            return 0.0
        return len(a & b) / len(a | b)

    def _field_similarity(self, left: dict, right: dict, field: str) -> float:
        left_value = left.get(field, "")
        right_value = right.get(field, "")
        if isinstance(left_value, list):
            left_value = " ".join(str(x) for x in left_value)
        if isinstance(right_value, list):
            right_value = " ".join(str(x) for x in right_value)
        return self._jaccard(self._tokenize(str(left_value)), self._tokenize(str(right_value)))

    def compare(self, new_intent: dict, existing_intent: dict) -> dict:
        name_similarity = self._field_similarity(new_intent, existing_intent, "name")
        description_similarity = self._field_similarity(new_intent, existing_intent, "description")
        positive_example_similarity = self._field_similarity(new_intent, existing_intent, "positive_examples")
        keyword_overlap = self._field_similarity(new_intent, existing_intent, "keywords")

        overlap_score = (
            name_similarity * 0.2
            + description_similarity * 0.35
            + positive_example_similarity * 0.25
            + keyword_overlap * 0.2
        )
        if overlap_score >= 0.85:
            overlap_level = "high"
        elif overlap_score >= 0.70:
            overlap_level = "medium"
        else:
            overlap_level = "low"

        return {
            "overlap_score": round(overlap_score, 4),
            "overlap_level": overlap_level,
            "overlap_dimensions": {
                "name_similarity": round(name_similarity, 4),
                "description_similarity": round(description_similarity, 4),
                "positive_example_similarity": round(positive_example_similarity, 4),
                "keyword_overlap": round(keyword_overlap, 4),
            },
        }
