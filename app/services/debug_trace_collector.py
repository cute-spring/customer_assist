class DebugTraceCollector:
    def collect(
        self,
        query_text: str,
        keyword_candidates: list[dict],
        vector_candidates: list[dict],
        merged_candidates: list[dict],
        reranked_candidates: list[dict],
        selected_primary_intent: str,
        switch_reason: str,
    ) -> dict:
        return {
            'query_text': query_text,
            'keyword_candidates': keyword_candidates,
            'vector_candidates': vector_candidates,
            'merged_candidates': merged_candidates,
            'reranked_candidates': reranked_candidates,
            'selected_primary_intent': selected_primary_intent,
            'switch_reason': switch_reason,
            'full_transcript_sent_to_model': False,
        }
