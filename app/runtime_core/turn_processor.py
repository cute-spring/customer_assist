from typing import Any

from app.runtime_core.contracts import (
    ConversationStateStore,
    IntentCatalog,
    IntentStatusProvider,
    TranscriptStore,
)


class TurnProcessor:
    def __init__(
        self,
        *,
        intent_catalog: IntentCatalog,
        intent_status_provider: IntentStatusProvider,
        state_manager_dep: ConversationStateStore,
        transcript_store_dep: TranscriptStore,
        context_builder_cls: type | None = None,
        keyword_recall_cls: type | None = None,
        vector_recall_cls: type | None = None,
        candidate_merger_cls: type | None = None,
        reranking_service_cls: type | None = None,
        slot_extractor_cls: type | None = None,
        intent_decision_cls: type | None = None,
        agent_assist_generator_cls: type | None = None,
        debug_trace_collector_cls: type | None = None,
    ) -> None:
        if None in (
            context_builder_cls,
            keyword_recall_cls,
            vector_recall_cls,
            candidate_merger_cls,
            reranking_service_cls,
            slot_extractor_cls,
            intent_decision_cls,
            agent_assist_generator_cls,
            debug_trace_collector_cls,
        ):
            raise ValueError("TurnProcessor requires concrete runtime_core service classes")

        self.intent_catalog = intent_catalog
        self.intent_status_provider = intent_status_provider
        self.state_manager = state_manager_dep
        self.transcript_store = transcript_store_dep
        self.context_builder_cls = context_builder_cls
        self.keyword_recall_cls = keyword_recall_cls
        self.vector_recall_cls = vector_recall_cls
        self.candidate_merger_cls = candidate_merger_cls
        self.reranking_service_cls = reranking_service_cls
        self.slot_extractor_cls = slot_extractor_cls
        self.intent_decision_cls = intent_decision_cls
        self.agent_assist_generator_cls = agent_assist_generator_cls
        self.debug_trace_collector_cls = debug_trace_collector_cls

    def process_turn(self, session_id: str, turn: dict[str, Any]) -> dict[str, Any]:
        current_state = self.state_manager.get_state(session_id)

        self.transcript_store.append_turn(session_id, turn)
        recent_turns = self.transcript_store.get_recent_turns(session_id, n=4)

        context = self.context_builder_cls().build(
            new_turns=[turn],
            recent_turns=recent_turns,
            conversation_state=current_state,
        )

        query_text = context["query_text"]
        keyword_candidates = self.keyword_recall_cls().recall(query_text, top_k=20)["keyword_candidates"]
        vector_recall_out = self.vector_recall_cls().recall(query_text, top_k=20)
        vector_candidates = vector_recall_out["vector_candidates"]

        intent_status = self.intent_status_provider.load_statuses()
        merged_candidates = self.candidate_merger_cls().merge(keyword_candidates, vector_candidates, intent_status)
        rerank_out = self.reranking_service_cls().rerank(merged_candidates, query_text)
        reranked_candidates = rerank_out["reranked_candidates"]

        slot_out = self.slot_extractor_cls().extract(turn["text"], current_state.get("slots", {}))
        decision_out = self.intent_decision_cls().decide(
            current_state=current_state,
            reranked_candidates=reranked_candidates,
            slots=slot_out["merged_slots"],
        )

        primary_intent = decision_out["primary_intent"]
        intents = self.intent_catalog.load()
        intent_map = {item["intent_id"]: item for item in intents}
        selected_intent_id = primary_intent["intent_id"] if primary_intent else None
        selected_config = intent_map.get(selected_intent_id, {}) if selected_intent_id else {}

        new_state = {
            "current_primary_intent": primary_intent,
            "candidate_intents": decision_out["candidate_intents"],
            "slots": slot_out["merged_slots"],
            "missing_slots": slot_out["missing_slots"],
        }
        if "customer_goal" in slot_out["merged_slots"]:
            new_state["customer_goal"] = slot_out["merged_slots"]["customer_goal"]["value"]

        updated_state = self.state_manager.apply_state_patch(session_id, new_state)
        assist = self.agent_assist_generator_cls().generate(updated_state, selected_config)["agent_assist"]
        debug = self.debug_trace_collector_cls().collect(
            query_text=query_text,
            keyword_candidates=keyword_candidates,
            vector_candidates=vector_candidates,
            vector_status=vector_recall_out.get("vector_status", "unknown"),
            vector_error=vector_recall_out.get("vector_error"),
            merged_candidates=merged_candidates,
            reranked_candidates=reranked_candidates,
            rerank_status=rerank_out.get("rerank_status", "unknown"),
            rerank_error=rerank_out.get("rerank_error"),
            selected_primary_intent=selected_intent_id or "",
            switch_reason=decision_out["switch_reason"],
        )

        return {
            "session_id": session_id,
            "state_version": updated_state["state_version"],
            "conversation_state": updated_state,
            "agent_assist": assist,
            "debug": debug,
        }
