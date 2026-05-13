from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services.runtime import state_manager, transcript_store

router = APIRouter(tags=['sessions'])


class TurnIn(BaseModel):
    speaker: str
    text: str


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
