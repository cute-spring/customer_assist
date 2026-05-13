from collections import defaultdict
from typing import Any


class TranscriptStore:
    def __init__(self) -> None:
        self._sessions: dict[str, list[dict[str, Any]]] = defaultdict(list)

    def append_turn(self, session_id: str, turn: dict[str, Any]) -> None:
        self._sessions[session_id].append(turn)

    def get_recent_turns(self, session_id: str, n: int = 4) -> list[dict[str, Any]]:
        return self._sessions.get(session_id, [])[-n:]

    def get_full_transcript(self, session_id: str) -> list[dict[str, Any]]:
        return self._sessions.get(session_id, [])
