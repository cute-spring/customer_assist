class FeedbackStore:
    def __init__(self) -> None:
        self._feedback_by_session: dict[str, list[dict]] = {}

    def append(self, session_id: str, payload: dict) -> None:
        self._feedback_by_session.setdefault(session_id, []).append(payload)

    def list(self, session_id: str) -> list[dict]:
        return list(self._feedback_by_session.get(session_id, []))
