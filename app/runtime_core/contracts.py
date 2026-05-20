from typing import Any, Protocol


class IntentCatalog(Protocol):
    def load(self) -> list[dict[str, Any]]:
        ...


class IntentStatusProvider(Protocol):
    def load_statuses(self) -> dict[str, str]:
        ...


class KeywordIndexProvider(Protocol):
    def load_keyword_index(self) -> dict[str, dict[str, Any]]:
        ...


class ConversationStateStore(Protocol):
    def get_state(self, session_id: str) -> dict[str, Any]:
        ...

    def apply_state_patch(self, session_id: str, patch: dict[str, Any]) -> dict[str, Any]:
        ...


class TranscriptStore(Protocol):
    def append_turn(self, session_id: str, turn: dict[str, Any]) -> None:
        ...

    def get_recent_turns(self, session_id: str, n: int = 4) -> list[dict[str, Any]]:
        ...


class EmbeddingProvider(Protocol):
    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        ...


class RerankerProvider(Protocol):
    def score(self, query_text: str, candidate_texts: list[str]) -> list[float]:
        ...


class VectorStore(Protocol):
    available: bool
    load_error: str | None

    def search(self, query_embedding: list[float], top_k: int = 20) -> list[tuple[str, float]]:
        ...

