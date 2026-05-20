import sys
from functools import partial

sys.path.insert(0, '/Users/gavinzhang/ws-ai-recharge-2026/customer_assist')

from fastapi.testclient import TestClient

import app.api.runtime.sessions as sessions_api
from app.runtime_core.recall.reranking_service import RerankingService
from app.runtime_infrastructure.config.intent_config_loader import IntentConfigLoader
from app.main import app


def test_turns_pipeline_progression_and_stability():
    client = TestClient(app)
    session_id = client.post('/sessions').json()['session_id']

    r1 = client.post(f'/sessions/{session_id}/turns', json={'speaker': 'customer', 'text': '我转账转不出去'})
    assert r1.status_code == 200
    i1 = r1.json()['conversation_state']['current_primary_intent']['intent_id']
    assert i1 in {'transfer_failure_general', 'account_transfer_restriction'}

    r2 = client.post(f'/sessions/{session_id}/turns', json={'speaker': 'customer', 'text': '提示账户存在安全风险'})
    i2 = r2.json()['conversation_state']['current_primary_intent']['intent_id']
    assert i2 in {'risk_control_account_limit', 'risk_control_new_device_transfer_limit'}

    r3 = client.post(f'/sessions/{session_id}/turns', json={'speaker': 'customer', 'text': '我今天换了新手机登录'})
    i3 = r3.json()['conversation_state']['current_primary_intent']['intent_id']
    assert i3 == 'risk_control_new_device_transfer_limit'

    r4 = client.post(f'/sessions/{session_id}/turns', json={'speaker': 'customer', 'text': '能不能马上解除'})
    body4 = r4.json()
    i4 = body4['conversation_state']['current_primary_intent']['intent_id']
    assert i4 == 'risk_control_new_device_transfer_limit'
    assert body4['conversation_state']['slots']['customer_goal']['value'] == 'release_limit'
    assert body4['debug']['full_transcript_sent_to_model'] is False


def test_turns_pipeline_debug_passes_vector_and_rerank_metadata(monkeypatch):
    client = TestClient(app)
    session_id = client.post('/sessions').json()['session_id']

    class FakeVectorRecall:
        def __init__(self, *_args, **_kwargs):
            pass

        def recall(self, query_text, top_k=20):
            return {
                'vector_candidates': [],
                'vector_status': 'empty_results',
                'vector_error': '',
            }

    class FakeRerankingService:
        def __init__(self, *_args, **_kwargs):
            pass

        def rerank(self, merged_candidates, query_text):
            return {
                'reranked_candidates': [],
                'rerank_status': 'empty_candidates',
                'rerank_error': '',
            }

    monkeypatch.setattr(sessions_api.turn_processor, 'vector_recall_cls', FakeVectorRecall)
    monkeypatch.setattr(sessions_api.turn_processor, 'reranking_service_cls', FakeRerankingService)

    resp = client.post(f'/sessions/{session_id}/turns', json={'speaker': 'customer', 'text': '任意问题'})
    assert resp.status_code == 200
    debug = resp.json()['debug']
    assert debug['vector_status'] == 'empty_results'
    assert debug['vector_error'] == ''
    assert debug['rerank_status'] == 'empty_candidates'
    assert debug['rerank_error'] == ''


def test_turns_pipeline_reproduces_empty_provider_scores_event(monkeypatch):
    client = TestClient(app)
    session_id = client.post('/sessions').json()['session_id']

    class FlakyProvider:
        def __init__(self):
            self.calls = 0

        def score(self, query_text: str, candidate_texts: list[str]) -> list[float]:
            self.calls += 1
            if self.calls == 3:
                return []
            return [0.8 for _ in candidate_texts]

    provider = FlakyProvider()
    monkeypatch.setattr(
        sessions_api.turn_processor,
        "reranking_service_cls",
        partial(
            RerankingService,
            reranker_provider=provider,
            intent_catalog=IntentConfigLoader(),
        ),
    )

    turns = [
        '我转账转不出去',
        '提示账户存在安全风险',
        '我今天换了新手机登录',
        '能不能马上解除',
    ]

    responses = [
        client.post(f'/sessions/{session_id}/turns', json={'speaker': 'customer', 'text': text})
        for text in turns
    ]
    assert all(resp.status_code == 200 for resp in responses)

    body3 = responses[2].json()
    assert body3['debug']['rerank_status'] == 'empty_provider_scores'
    assert 'empty scores' in (body3['debug']['rerank_error'] or '')
