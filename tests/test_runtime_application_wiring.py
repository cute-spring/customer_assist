import sys

sys.path.insert(0, '/Users/gavinzhang/ws-ai-recharge-2026/customer_assist')

import app.runtime_application as runtime_app_module


def test_create_runtime_application_injects_replaceable_runtime_core_dependencies(monkeypatch):
    captured: dict[str, object] = {}

    class FakeIntentCatalog:
        def load(self):
            return [{"intent_id": "intent_a"}]

    class FakeVectorStore:
        def __init__(self, db_path):
            self.db_path = db_path
            self.available = True
            self.load_error = None

        def search(self, query_embedding, top_k=20):
            return [("intent_a", 0.9)]

    class FakeEmbeddingProvider:
        def embed_texts(self, texts):
            return [[0.1, 0.2]]

    class FakeRerankerProvider:
        def score(self, query_text, candidate_texts):
            return [0.8 for _ in candidate_texts]

    class FakeStateManager:
        pass

    class FakeTranscriptStore:
        pass

    class FakeFeedbackStore:
        pass

    class FakeTurnProcessor:
        def __init__(self, **kwargs):
            captured.update(kwargs)

        def process_turn(self, session_id, turn):
            return {"session_id": session_id, "turn": turn, "status": "ok"}

    monkeypatch.setattr(runtime_app_module, "ensure_runtime_index", lambda *args, **kwargs: None)
    monkeypatch.setattr(runtime_app_module, "IntentConfigLoader", lambda: FakeIntentCatalog())
    monkeypatch.setattr(runtime_app_module, "SqliteVecStore", FakeVectorStore)
    monkeypatch.setattr(runtime_app_module, "get_embedding_provider", lambda: FakeEmbeddingProvider())
    monkeypatch.setattr(runtime_app_module, "get_reranker_provider", lambda: FakeRerankerProvider())
    monkeypatch.setattr(runtime_app_module, "state_manager", FakeStateManager())
    monkeypatch.setattr(runtime_app_module, "transcript_store", FakeTranscriptStore())
    monkeypatch.setattr(runtime_app_module, "feedback_store", FakeFeedbackStore())
    monkeypatch.setattr(runtime_app_module, "TurnProcessor", FakeTurnProcessor)

    app = runtime_app_module.create_runtime_application()

    assert app.session_app.__class__.__name__ == "RuntimeSessionApplication"
    assert app.feedback_app.__class__.__name__ == "RuntimeFeedbackApplication"
    assert captured["intent_catalog"].__class__ is FakeIntentCatalog
    assert captured["state_manager_dep"].__class__ is FakeStateManager
    assert captured["transcript_store_dep"].__class__ is FakeTranscriptStore
    assert hasattr(captured["keyword_recall_cls"], "keywords")
    assert hasattr(captured["vector_recall_cls"], "keywords")
    assert hasattr(captured["reranking_service_cls"], "keywords")

    vector_recall_kwargs = captured["vector_recall_cls"].keywords
    assert vector_recall_kwargs["embedding_provider"].__class__ is FakeEmbeddingProvider
    assert vector_recall_kwargs["vector_store"].__class__ is FakeVectorStore

    rerank_kwargs = captured["reranking_service_cls"].keywords
    assert rerank_kwargs["reranker_provider"].__class__ is FakeRerankerProvider
    assert rerank_kwargs["intent_catalog"].__class__ is FakeIntentCatalog

    out = app.process_turn("s-1", {"speaker": "customer", "text": "hi"})
    assert out["session_id"] == "s-1"
    assert out["status"] == "ok"
