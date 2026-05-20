class IntentDecisionLite:
    def decide(self, current_state: dict, reranked_candidates: list[dict], slots: dict) -> dict:
        if not reranked_candidates:
            current_primary = current_state.get("current_primary_intent")
            return {
                "primary_intent": current_primary,
                "candidate_intents": [],
                "switch_reason": "no_candidates_keep_current",
                "intent_changed": False,
            }

        top = reranked_candidates[0]
        current_primary = current_state.get("current_primary_intent")
        candidate_intents = reranked_candidates[:5]

        if not current_primary:
            return {
                "primary_intent": {
                    "intent_id": top["intent_id"],
                    "name": top.get("name", top["intent_id"]),
                    "confidence": top.get("rerank_score", 0.0),
                    "intent_status": "medium_high_confidence",
                },
                "candidate_intents": candidate_intents,
                "switch_reason": "initial_selection",
                "intent_changed": True,
            }

        current_id = current_primary.get("intent_id")
        current_score = current_primary.get("confidence", 0.0)
        for item in reranked_candidates:
            if item.get("intent_id") == current_id:
                current_score = item.get("rerank_score", current_score)
                break
        top_score = top.get("rerank_score", 0.0)
        strong_trigger_hit = (
            any("keyword_match:" in value for value in top.get("why_recalled", []))
            and top["intent_id"] != current_id
        )

        can_switch = (top_score - current_score) > 0.12 or strong_trigger_hit
        if top["intent_id"] != current_id and can_switch:
            return {
                "primary_intent": {
                    "intent_id": top["intent_id"],
                    "name": top.get("name", top["intent_id"]),
                    "confidence": top_score,
                    "intent_status": "medium_high_confidence",
                },
                "candidate_intents": candidate_intents,
                "switch_reason": "strong_trigger_or_score_delta",
                "intent_changed": True,
            }

        return {
            "primary_intent": current_primary,
            "candidate_intents": candidate_intents,
            "switch_reason": "keep_current_intent",
            "intent_changed": False,
        }
