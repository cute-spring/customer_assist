import logging

from app.runtime_core.contracts import EmbeddingProvider, VectorStore

logger = logging.getLogger(__name__)


class VectorRecallService:
    def __init__(
        self,
        *,
        embedding_provider: EmbeddingProvider,
        vector_store: VectorStore,
    ) -> None:
        self.embedding_provider = embedding_provider
        self.vector_store = vector_store

    def recall(self, query_text: str, top_k: int = 20) -> dict:
        query_embedding = self.embedding_provider.embed_texts([query_text])
        query_dense = query_embedding[0] if query_embedding else []
        if not query_dense:
            logger.warning("vector_recall.empty_embedding")
            return {
                "vector_candidates": [],
                "vector_status": "empty_embedding",
                "vector_error": "embedding provider returned empty query embedding",
            }

        if not self.vector_store.available:
            logger.error("vector_recall.sqlite_vec_unavailable: %s", self.vector_store.load_error)
            return {
                "vector_candidates": [],
                "vector_status": "sqlite_vec_unavailable",
                "vector_error": self.vector_store.load_error or "sqlite-vec is unavailable",
            }

        sqlite_results = self.vector_store.search([float(x) for x in query_dense], top_k=top_k)
        if not sqlite_results:
            logger.warning("vector_recall.empty_results: %s", self.vector_store.load_error)
            return {
                "vector_candidates": [],
                "vector_status": "empty_results",
                "vector_error": self.vector_store.load_error,
            }

        return {
            "vector_candidates": [
                {"intent_id": intent_id, "vector_score": score, "source": "vector"}
                for intent_id, score in sqlite_results
            ],
            "vector_status": "success",
            "vector_error": None,
        }
