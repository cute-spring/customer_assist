from pathlib import Path
import sys
import urllib.error

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.runtime_infrastructure.config.intent_index_builder import IntentIndexBuilder
from app.runtime_infrastructure.providers.model_provider import FallbackEmbeddingProvider
from app.runtime_core.recall.reranking_service import RerankingService
from app.runtime_core.recall.vector_recall import VectorRecallService
from app.settings import settings


class StubIntentCatalog:
    def load(self) -> list[dict]:
        return [
            {
                "intent_id": "a",
                "name": "Intent A",
                "description": "alpha transfer help",
                "keywords": ["alpha"],
                "strong_triggers": [],
            },
            {
                "intent_id": "b",
                "name": "Intent B",
                "description": "beta transfer help",
                "keywords": ["beta"],
                "strong_triggers": [],
            },
        ]


def test_fallback_embedding_provider_returns_deterministic_vectors():
    provider = FallbackEmbeddingProvider()
    a = provider.embed_texts(["新设备 登录 风险"])[0]
    b = provider.embed_texts(["新设备 登录 风险"])[0]

    assert len(a) == 32
    assert a == b


def test_index_builder_reports_selected_embedding_provider(tmp_path):
    old_provider = settings.embedding_provider
    old_mode = settings.embedding_mode
    try:
        settings.embedding_provider = "fallback"
        settings.embedding_mode = "fallback"
        out_dir = tmp_path / "index"
        versions_dir = tmp_path / "versions"

        result = IntentIndexBuilder(output_dir=out_dir, versions_dir=versions_dir).build()

        assert result["embedding_provider"] == "fallback"
        assert result["embedding_mode"] == "fallback"
    finally:
        settings.embedding_provider = old_provider
        settings.embedding_mode = old_mode


def test_reranking_uses_provider_score_when_available(monkeypatch):
    calls = {"count": 0}

    class StubProvider:
        def score(self, query_text: str, candidate_texts: list[str]) -> list[float]:
            calls["count"] += 1
            return [0.0, 1.0]

    merged = [
        {
            "intent_id": "a",
            "recall_score": 0.8,
            "keyword_score": 0.8,
            "why_recalled": [],
        },
        {
            "intent_id": "b",
            "recall_score": 0.79,
            "keyword_score": 0.79,
            "why_recalled": [],
        },
    ]

    result = RerankingService(
        reranker_provider=StubProvider(),
        intent_catalog=StubIntentCatalog(),
    ).rerank(merged, "query")
    ids = [item["intent_id"] for item in result["reranked_candidates"]]

    assert ids[0] == "b"
    assert calls["count"] == 1
    assert any(item["reranker_score"] == 1.0 for item in result["reranked_candidates"])


def test_reranking_always_uses_provider_order(monkeypatch):
    calls = {"count": 0}

    class StubProvider:
        def score(self, query_text: str, candidate_texts: list[str]) -> list[float]:
            calls["count"] += 1
            return [1.0, 0.0]

    merged = [
        {
            "intent_id": "a",
            "recall_score": 0.95,
            "keyword_score": 0.95,
            "why_recalled": [],
        },
        {
            "intent_id": "b",
            "recall_score": 0.6,
            "keyword_score": 0.5,
            "why_recalled": [],
        },
    ]

    result = RerankingService(
        reranker_provider=StubProvider(),
        intent_catalog=StubIntentCatalog(),
    ).rerank(merged, "query")

    assert result["reranked_candidates"][0]["intent_id"] == "a"
    assert calls["count"] == 1
    assert result["reranked_candidates"][0]["rerank_score"] == 1.0


def test_vector_recall_returns_explicit_status_when_sqlite_vec_unavailable(monkeypatch, tmp_path, caplog):
    class StubSqliteStore:
        def __init__(self, *_args, **_kwargs):
            self.available = False
            self.load_error = "sqlite_vec load failed: missing extension"

    class StubEmbeddingProvider:
        def embed_texts(self, _texts: list[str]) -> list[list[float]]:
            return [[0.1, 0.2]]

    caplog.set_level("ERROR")
    out = VectorRecallService(
        embedding_provider=StubEmbeddingProvider(),
        vector_store=StubSqliteStore(),
    ).recall("query")

    assert out["vector_candidates"] == []
    assert out["vector_status"] == "sqlite_vec_unavailable"
    assert "missing extension" in (out["vector_error"] or "")
    assert any("vector_recall.sqlite_vec_unavailable" in rec.message for rec in caplog.records)


def test_vector_recall_returns_explicit_status_when_sqlite_search_empty(monkeypatch, tmp_path, caplog):
    class StubSqliteStore:
        def __init__(self, *_args, **_kwargs):
            self.available = True
            self.load_error = None

        def search(self, _query_embedding: list[float], top_k: int = 20) -> list[tuple[str, float]]:
            assert top_k == 20
            return []

    class StubEmbeddingProvider:
        def embed_texts(self, _texts: list[str]) -> list[list[float]]:
            return [[0.1, 0.2]]

    caplog.set_level("WARNING")
    out = VectorRecallService(
        embedding_provider=StubEmbeddingProvider(),
        vector_store=StubSqliteStore(),
    ).recall("query")

    assert out["vector_candidates"] == []
    assert out["vector_status"] == "empty_results"
    assert out["vector_error"] is None
    assert any("vector_recall.empty_results" in rec.message for rec in caplog.records)


def test_reranking_returns_explicit_status_on_provider_timeout(monkeypatch, caplog):
    class TimeoutProvider:
        def score(self, query_text: str, candidate_texts: list[str]) -> list[float]:
            raise TimeoutError("provider timed out")

    merged = [{"intent_id": "a", "recall_score": 0.95, "keyword_score": 0.95, "why_recalled": []}]
    caplog.set_level("ERROR")
    out = RerankingService(
        reranker_provider=TimeoutProvider(),
        intent_catalog=StubIntentCatalog(),
    ).rerank(merged, "query")

    assert out["reranked_candidates"] == []
    assert out["rerank_status"] == "provider_error"
    assert "TimeoutError" in (out["rerank_error"] or "")
    assert any("rerank.provider_error" in rec.message for rec in caplog.records)


def test_reranking_returns_explicit_status_on_empty_provider_scores(monkeypatch, caplog):
    class EmptyProvider:
        def score(self, query_text: str, candidate_texts: list[str]) -> list[float]:
            return []

    merged = [{"intent_id": "a", "recall_score": 0.95, "keyword_score": 0.95, "why_recalled": []}]
    caplog.set_level("WARNING")
    out = RerankingService(
        reranker_provider=EmptyProvider(),
        intent_catalog=StubIntentCatalog(),
    ).rerank(merged, "query")

    assert out["reranked_candidates"] == []
    assert out["rerank_status"] == "empty_provider_scores"
    assert "empty scores" in (out["rerank_error"] or "")
    assert any("rerank.empty_provider_scores" in rec.message for rec in caplog.records)


def test_reranking_openrouter_transport_failure_is_provider_error(monkeypatch, caplog):
    class BrokenOpenRouterProvider:
        def score(self, query_text: str, candidate_texts: list[str]) -> list[float]:
            raise RuntimeError(
                "openrouter_rerank_request_failed: URLError: connection refused"
            ) from urllib.error.URLError("connection refused")

    merged = [{"intent_id": "a", "recall_score": 0.95, "keyword_score": 0.95, "why_recalled": []}]
    caplog.set_level("ERROR")
    out = RerankingService(
        reranker_provider=BrokenOpenRouterProvider(),
        intent_catalog=StubIntentCatalog(),
    ).rerank(merged, "query")

    assert out["reranked_candidates"] == []
    assert out["rerank_status"] == "provider_error"
    assert "openrouter_rerank_request_failed" in (out["rerank_error"] or "")
    assert any("rerank.provider_error" in rec.message for rec in caplog.records)
