from __future__ import annotations

import json
import math
import urllib.error
import urllib.request
from collections import Counter

from app.settings import settings


class EmbeddingProvider:
    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        raise NotImplementedError


class RerankerProvider:
    def score(self, query_text: str, candidate_texts: list[str]) -> list[float]:
        raise NotImplementedError


class FallbackEmbeddingProvider(EmbeddingProvider):
    def _tokenize(self, text: str) -> Counter:
        cleaned = text.replace("，", " ").replace("。", " ").replace("、", " ").replace("：", " ")
        return Counter([token.strip() for token in cleaned.split() if token.strip()])

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        vectors: list[list[float]] = []
        for text in texts:
            token_counter = self._tokenize(text)
            total = sum(token_counter.values()) or 1
            vec = [0.0] * 32
            for token, count in token_counter.items():
                idx = hash(token) % len(vec)
                vec[idx] += count / total
            vectors.append(vec)
        return vectors


class OpenRouterEmbeddingProvider(EmbeddingProvider):
    def __init__(self, api_key: str, base_url: str, model: str, timeout_sec: float) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout_sec = timeout_sec

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []

        payload = {
            "model": self.model,
            "input": texts,
        }
        request = urllib.request.Request(
            url=f"{self.base_url}/embeddings",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout_sec) as response:
                body = json.loads(response.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, ValueError):
            return []

        data = body.get("data", [])
        vectors: list[list[float]] = []
        for row in data:
            embedding = row.get("embedding")
            if isinstance(embedding, list) and embedding:
                vectors.append([float(value) for value in embedding])
        return vectors


class OpenRouterRerankerProvider(RerankerProvider):
    def __init__(self, api_key: str, base_url: str, model: str, timeout_sec: float) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout_sec = timeout_sec

    def score(self, query_text: str, candidate_texts: list[str]) -> list[float]:
        if not candidate_texts:
            return []

        payload = {
            "model": self.model,
            "query": query_text,
            "documents": candidate_texts,
            "top_n": len(candidate_texts),
        }
        request = urllib.request.Request(
            url=f"{self.base_url}/rerank",
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout_sec) as response:
                body = json.loads(response.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, ValueError) as exc:
            raise RuntimeError(f"openrouter_rerank_request_failed: {type(exc).__name__}: {exc}") from exc

        results = body.get("results", [])
        if not isinstance(results, list):
            raise RuntimeError("openrouter_rerank_invalid_results_shape")

        normalized = [0.0] * len(candidate_texts)
        for row in results:
            try:
                index = int(row.get("index"))
                score = float(row.get("relevance_score", 0.0))
            except (TypeError, ValueError):
                continue
            if 0 <= index < len(normalized):
                normalized[index] = max(0.0, min(1.0, score))
        return normalized


class GCPEmbeddingProvider(EmbeddingProvider):
    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        return []


class GCPRerankerProvider(RerankerProvider):
    def score(self, query_text: str, candidate_texts: list[str]) -> list[float]:
        return []


class FallbackRerankerProvider(RerankerProvider):
    def score(self, query_text: str, candidate_texts: list[str]) -> list[float]:
        query_tokens = set(query_text.replace("，", " ").replace("。", " ").split())
        scores = []
        for text in candidate_texts:
            candidate_tokens = set(text.replace("，", " ").replace("。", " ").split())
            if not query_tokens:
                scores.append(0.0)
                continue
            overlap = len(query_tokens & candidate_tokens) / len(query_tokens)
            scores.append(round(max(0.0, min(1.0, overlap)), 4))
        return scores


def cosine_similarity(a: list[float], b: list[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


def get_embedding_provider() -> EmbeddingProvider:
    provider = settings.embedding_provider.lower().strip()
    api_key = settings.openai_api_key or settings.openrouter_api_key
    base_url = settings.openai_base_url or settings.openrouter_base_url
    if provider == "openrouter" and api_key:
        return OpenRouterEmbeddingProvider(
            api_key=api_key,
            base_url=base_url,
            model=settings.openrouter_embedding_model,
            timeout_sec=settings.provider_timeout_sec,
        )
    if provider == "gcp":
        return GCPEmbeddingProvider()
    return FallbackEmbeddingProvider()


def get_reranker_provider() -> RerankerProvider:
    provider = settings.reranker_provider.lower().strip()
    api_key = settings.openai_api_key or settings.openrouter_api_key
    base_url = settings.openai_base_url or settings.openrouter_base_url
    if provider == "openrouter" and api_key:
        return OpenRouterRerankerProvider(
            api_key=api_key,
            base_url=base_url,
            model=settings.openrouter_reranker_model,
            timeout_sec=settings.provider_timeout_sec,
        )
    if provider == "gcp":
        return GCPRerankerProvider()
    return FallbackRerankerProvider()
