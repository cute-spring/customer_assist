import logging

from app.runtime_core.contracts import IntentCatalog, RerankerProvider

logger = logging.getLogger(__name__)


class RerankingService:
    def __init__(self, *, reranker_provider: RerankerProvider, intent_catalog: IntentCatalog) -> None:
        self.reranker_provider = reranker_provider
        self.intent_catalog = intent_catalog

    def rerank(self, merged_candidates: list[dict], query_text: str) -> dict:
        if not merged_candidates:
            return {
                "reranked_candidates": [],
                "rerank_status": "empty_candidates",
                "rerank_error": None,
            }

        intents = self.intent_catalog.load()
        intent_map = {intent.get("intent_id"): intent for intent in intents}
        candidate_texts = [self._build_candidate_text(item, intent_map) for item in merged_candidates]
        try:
            provider_scores = self.reranker_provider.score(query_text, candidate_texts)
        except Exception as exc:
            logger.exception("rerank.provider_error")
            return {
                "reranked_candidates": [],
                "rerank_status": "provider_error",
                "rerank_error": f"{type(exc).__name__}: {exc}",
            }

        if not provider_scores:
            logger.warning("rerank.empty_provider_scores")
            return {
                "reranked_candidates": [],
                "rerank_status": "empty_provider_scores",
                "rerank_error": "reranker provider returned empty scores",
            }

        reranked = []
        for idx, item in enumerate(merged_candidates):
            reranker_score = 0.0
            if idx < len(provider_scores):
                reranker_score = round(max(0.0, min(1.0, float(provider_scores[idx]))), 4)
            reranked.append(
                {
                    **item,
                    "rerank_score": reranker_score,
                    "reranker_score": reranker_score,
                    "reason": "由外部 reranker 直接评分。",
                }
            )

        reranked.sort(key=lambda item: item["rerank_score"], reverse=True)
        for rank, item in enumerate(reranked, start=1):
            item["rank"] = rank
        return {
            "reranked_candidates": reranked,
            "rerank_status": "success",
            "rerank_error": None,
        }

    def _build_candidate_text(self, item: dict, intent_map: dict[str, dict]) -> str:
        intent_id = item.get("intent_id", "")
        intent = intent_map.get(intent_id, {})
        keywords = intent.get("keywords", [])
        strong_triggers = intent.get("strong_triggers", [])
        description = intent.get("description", "")
        name = intent.get("name", "")
        why = " ".join(item.get("why_recalled", []))
        return (
            f"intent_id: {intent_id}\n"
            f"name: {name}\n"
            f"description: {description}\n"
            f"keywords: {' '.join(str(x) for x in keywords)}\n"
            f"strong_triggers: {' '.join(str(x) for x in strong_triggers)}\n"
            f"why_recalled: {why}"
        )
