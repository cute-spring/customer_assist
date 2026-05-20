class DebugTraceCollector:
    def _build_explanation(self, reranked_candidates: list[dict], selected_primary_intent: str) -> dict:
        top = reranked_candidates[0] if reranked_candidates else {}
        why_selected = []
        if top.get("intent_id"):
            why_selected.append(f"Top reranker candidate is {top['intent_id']}.")
        if top.get("why_recalled"):
            for reason in top["why_recalled"][:3]:
                why_selected.append(f"Recall signal: {reason}")
        if top.get("rerank_score") is not None:
            why_selected.append(f"Rerank score: {top.get('rerank_score')}")

        why_not_others = []
        for candidate in reranked_candidates[1:4]:
            why_not_others.append(
                {
                    "intent_id": candidate.get("intent_id", ""),
                    "reason": (
                        f"Not selected because rerank score {candidate.get('rerank_score', 0)} "
                        f"is lower than selected intent {selected_primary_intent}."
                    ),
                }
            )

        return {
            "why_selected": why_selected or ["No selection rationale available."],
            "why_not_others": why_not_others,
        }

    def collect(
        self,
        query_text: str,
        keyword_candidates: list[dict],
        vector_candidates: list[dict],
        merged_candidates: list[dict],
        reranked_candidates: list[dict],
        selected_primary_intent: str,
        switch_reason: str,
        vector_status: str = "unknown",
        vector_error: str | None = None,
        rerank_status: str = "unknown",
        rerank_error: str | None = None,
    ) -> dict:
        return {
            "query_text": query_text,
            "keyword_candidates": keyword_candidates,
            "vector_candidates": vector_candidates,
            "vector_status": vector_status,
            "vector_error": vector_error,
            "merged_candidates": merged_candidates,
            "reranked_candidates": reranked_candidates,
            "rerank_status": rerank_status,
            "rerank_error": rerank_error,
            "selected_primary_intent": selected_primary_intent,
            "switch_reason": switch_reason,
            "full_transcript_sent_to_model": False,
            "explanation": self._build_explanation(reranked_candidates, selected_primary_intent),
        }
