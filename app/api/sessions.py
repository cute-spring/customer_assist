import json
from pathlib import Path

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services.agent_assist_generator import AgentAssistGenerator
from app.services.candidate_merger import CandidateMerger
from app.services.context_builder import ContextBuilder
from app.services.debug_trace_collector import DebugTraceCollector
from app.services.intent_config_loader import IntentConfigLoader
from app.services.intent_decision_lite import IntentDecisionLite
from app.services.intent_index_builder import IntentIndexBuilder
from app.services.keyword_recall import KeywordRecallService
from app.services.reranking_service import RerankingService
from app.services.runtime import feedback_store, state_manager, transcript_store
from app.services.slot_extractor import SlotExtractor
from app.services.vector_recall import VectorRecallService

router = APIRouter(tags=['sessions'])


class TurnIn(BaseModel):
    speaker: str
    text: str


class FeedbackBody(BaseModel):
    state_version: int
    displayed_intent: str
    feedback: dict


INDEX_DIR = Path(__file__).resolve().parents[2] / 'data' / 'index'


@router.post('/sessions')
def create_session() -> dict:
    return state_manager.create_session()


@router.get('/sessions/{session_id}/state')
def get_state(session_id: str) -> dict:
    try:
        return state_manager.get_state(session_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail='session not found') from exc


@router.post('/sessions/{session_id}/state/patch')
def patch_state(session_id: str, patch: dict) -> dict:
    try:
        return state_manager.apply_state_patch(session_id, patch)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail='session not found') from exc


@router.post('/sessions/{session_id}/transcript')
def append_transcript(session_id: str, turn: TurnIn) -> dict:
    try:
        state_manager.get_state(session_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail='session not found') from exc
    transcript_store.append_turn(session_id, turn.model_dump())
    return {'session_id': session_id, 'appended': True}


@router.get('/sessions/{session_id}/transcript')
def get_transcript(session_id: str) -> dict:
    try:
        state_manager.get_state(session_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail='session not found') from exc
    return {'session_id': session_id, 'turns': transcript_store.get_full_transcript(session_id)}


@router.post('/sessions/{session_id}/feedback')
def submit_feedback(session_id: str, body: FeedbackBody) -> dict:
    try:
        state_manager.get_state(session_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail='session not found') from exc

    payload = body.model_dump()
    payload['session_id'] = session_id
    feedback_store.append(session_id, payload)
    return {'session_id': session_id, 'saved': True}


@router.post('/sessions/{session_id}/turns')
def process_turn(session_id: str, turn: TurnIn) -> dict:
    try:
        current_state = state_manager.get_state(session_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail='session not found') from exc

    if not INDEX_DIR.exists():
        IntentIndexBuilder(output_dir=INDEX_DIR).build()

    transcript_store.append_turn(session_id, turn.model_dump())
    recent_turns = transcript_store.get_recent_turns(session_id, n=4)

    context = ContextBuilder().build(
        new_turns=[turn.model_dump()],
        recent_turns=recent_turns,
        conversation_state=current_state,
    )

    query_text = context['query_text']
    keyword_candidates = KeywordRecallService(INDEX_DIR).recall(query_text, top_k=20)['keyword_candidates']
    vector_candidates = VectorRecallService(INDEX_DIR).recall(query_text, top_k=20)['vector_candidates']

    intent_status = json.loads((INDEX_DIR / 'intent_status.json').read_text(encoding='utf-8'))
    merged_candidates = CandidateMerger().merge(keyword_candidates, vector_candidates, intent_status)
    reranked_candidates = RerankingService().rerank(merged_candidates, query_text)['reranked_candidates']

    slot_out = SlotExtractor().extract(turn.text, current_state.get('slots', {}))
    decision_out = IntentDecisionLite().decide(
        current_state=current_state,
        reranked_candidates=reranked_candidates,
        slots=slot_out['merged_slots'],
    )

    primary_intent = decision_out['primary_intent']
    intents = IntentConfigLoader().load()
    intent_map = {x['intent_id']: x for x in intents}
    selected_intent_id = primary_intent['intent_id'] if primary_intent else None
    selected_config = intent_map.get(selected_intent_id, {}) if selected_intent_id else {}

    new_state = {
        'current_primary_intent': primary_intent,
        'candidate_intents': decision_out['candidate_intents'],
        'slots': slot_out['merged_slots'],
        'missing_slots': slot_out['missing_slots'],
    }
    if 'customer_goal' in slot_out['merged_slots']:
        new_state['customer_goal'] = slot_out['merged_slots']['customer_goal']['value']

    updated_state = state_manager.apply_state_patch(session_id, new_state)

    assist = AgentAssistGenerator().generate(updated_state, selected_config)['agent_assist']

    debug = DebugTraceCollector().collect(
        query_text=query_text,
        keyword_candidates=keyword_candidates,
        vector_candidates=vector_candidates,
        merged_candidates=merged_candidates,
        reranked_candidates=reranked_candidates,
        selected_primary_intent=selected_intent_id or '',
        switch_reason=decision_out['switch_reason'],
    )

    return {
        'session_id': session_id,
        'state_version': updated_state['state_version'],
        'conversation_state': updated_state,
        'agent_assist': assist,
        'debug': debug,
    }
