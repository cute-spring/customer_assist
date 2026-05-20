from copy import deepcopy


class ConversationStateManager:
    def __init__(self) -> None:
        self._states: dict[str, dict] = {}
        self._counter = 0

    def create_session(self) -> dict:
        self._counter += 1
        session_id = f"cs_{self._counter:03d}"
        state = {
            "session_id": session_id,
            "state_version": 1,
            "current_primary_intent": None,
            "candidate_intents": [],
            "confirmed_facts": [],
            "slots": {},
            "missing_slots": [],
            "customer_goal": None,
            "conversation_summary": "",
        }
        self._states[session_id] = state
        return deepcopy(state)

    def get_state(self, session_id: str) -> dict:
        if session_id not in self._states:
            raise KeyError(session_id)
        return deepcopy(self._states[session_id])

    def apply_state_patch(self, session_id: str, patch: dict) -> dict:
        if session_id not in self._states:
            raise KeyError(session_id)
        state = self._states[session_id]
        for key, value in patch.items():
            if key in state:
                state[key] = value
        state["state_version"] += 1
        return deepcopy(state)
