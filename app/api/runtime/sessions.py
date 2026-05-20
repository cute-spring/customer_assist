from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.runtime_application import runtime_application

router = APIRouter(tags=["sessions"])


class TurnIn(BaseModel):
    speaker: str
    text: str


class FeedbackBody(BaseModel):
    state_version: int
    displayed_intent: str
    feedback: dict


turn_processor = runtime_application.turn_processor


@router.post("/sessions")
def create_session() -> dict:
    return runtime_application.create_session()


@router.get("/samples/dialogues")
def list_sample_dialogues() -> dict:
    return runtime_application.list_sample_dialogues()


@router.get("/sessions/{session_id}/state")
def get_state(session_id: str) -> dict:
    try:
        return runtime_application.get_state(session_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="session not found") from exc


@router.post("/sessions/{session_id}/state/patch")
def patch_state(session_id: str, patch: dict) -> dict:
    try:
        return runtime_application.patch_state(session_id, patch)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="session not found") from exc


@router.post("/sessions/{session_id}/transcript")
def append_transcript(session_id: str, turn: TurnIn) -> dict:
    try:
        return runtime_application.append_transcript(session_id, turn.model_dump())
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="session not found") from exc


@router.get("/sessions/{session_id}/transcript")
def get_transcript(session_id: str) -> dict:
    try:
        return runtime_application.get_transcript(session_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="session not found") from exc


@router.post("/sessions/{session_id}/feedback")
def submit_feedback(session_id: str, body: FeedbackBody) -> dict:
    try:
        return runtime_application.submit_feedback(session_id, body.model_dump())
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="session not found") from exc


@router.post("/sessions/{session_id}/turns")
def process_turn(session_id: str, turn: TurnIn) -> dict:
    try:
        return runtime_application.process_turn(session_id, turn.model_dump())
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="session not found") from exc
