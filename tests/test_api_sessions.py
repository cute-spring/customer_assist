import sys

sys.path.insert(0, '/Users/gavinzhang/ws-ai-recharge-2026/customer_assist')

from fastapi.testclient import TestClient

import app.api.runtime.sessions as sessions_api
from app.main import app


def test_create_session_and_fetch_state_and_transcript():
    client = TestClient(app)

    create_resp = client.post('/sessions')
    assert create_resp.status_code == 200
    session_id = create_resp.json()['session_id']

    state_resp = client.get(f'/sessions/{session_id}/state')
    assert state_resp.status_code == 200
    state = state_resp.json()
    assert state['session_id'] == session_id
    assert state['state_version'] == 1

    transcript_resp = client.get(f'/sessions/{session_id}/transcript')
    assert transcript_resp.status_code == 200
    assert transcript_resp.json()['turns'] == []


def test_append_turn_and_state_version_increment():
    client = TestClient(app)
    session_id = client.post('/sessions').json()['session_id']

    append_resp = client.post(
        f'/sessions/{session_id}/transcript',
        json={'speaker': 'customer', 'text': '我转账失败了'},
    )
    assert append_resp.status_code == 200

    patch_resp = client.post(
        f'/sessions/{session_id}/state/patch',
        json={'customer_goal': 'resolve_transfer_issue'},
    )
    assert patch_resp.status_code == 200

    state_resp = client.get(f'/sessions/{session_id}/state')
    state = state_resp.json()
    assert state['state_version'] == 2
    assert state['customer_goal'] == 'resolve_transfer_issue'

    transcript_resp = client.get(f'/sessions/{session_id}/transcript')
    turns = transcript_resp.json()['turns']
    assert len(turns) == 1
    assert turns[0]['speaker'] == 'customer'


def test_turns_debug_includes_vector_and_rerank_status_fields(monkeypatch):
    client = TestClient(app)
    session_id = client.post('/sessions').json()['session_id']

    class FakeVectorRecall:
        def __init__(self, *_args, **_kwargs):
            pass

        def recall(self, query_text, top_k=20):
            return {
                'vector_candidates': [],
                'vector_status': 'sqlite_vec_unavailable',
                'vector_error': 'mock vector backend unavailable',
            }

    class FakeRerankingService:
        def __init__(self, *_args, **_kwargs):
            pass

        def rerank(self, merged_candidates, query_text):
            return {
                'reranked_candidates': [],
                'rerank_status': 'provider_error',
                'rerank_error': 'mock rerank provider timeout',
            }

    monkeypatch.setattr(sessions_api.turn_processor, 'vector_recall_cls', FakeVectorRecall)
    monkeypatch.setattr(sessions_api.turn_processor, 'reranking_service_cls', FakeRerankingService)

    resp = client.post(f'/sessions/{session_id}/turns', json={'speaker': 'customer', 'text': '测试 debug 字段透传'})
    assert resp.status_code == 200
    debug = resp.json()['debug']
    assert debug['vector_status'] == 'sqlite_vec_unavailable'
    assert debug['vector_error'] == 'mock vector backend unavailable'
    assert debug['rerank_status'] == 'provider_error'
    assert debug['rerank_error'] == 'mock rerank provider timeout'


def test_turns_debug_defaults_status_fields_when_service_metadata_is_missing(monkeypatch):
    client = TestClient(app)
    session_id = client.post('/sessions').json()['session_id']

    class FakeVectorRecall:
        def __init__(self, *_args, **_kwargs):
            pass

        def recall(self, query_text, top_k=20):
            return {
                'vector_candidates': [],
            }

    class FakeRerankingService:
        def __init__(self, *_args, **_kwargs):
            pass

        def rerank(self, merged_candidates, query_text):
            return {
                'reranked_candidates': [],
            }

    monkeypatch.setattr(sessions_api.turn_processor, 'vector_recall_cls', FakeVectorRecall)
    monkeypatch.setattr(sessions_api.turn_processor, 'reranking_service_cls', FakeRerankingService)

    resp = client.post(f'/sessions/{session_id}/turns', json={'speaker': 'customer', 'text': '测试默认 debug 字段'})
    assert resp.status_code == 200
    debug = resp.json()['debug']
    assert debug['vector_status'] == 'unknown'
    assert debug['vector_error'] is None
    assert debug['rerank_status'] == 'unknown'
    assert debug['rerank_error'] is None


def test_list_sample_dialogues_returns_valid_example_json_files():
    client = TestClient(app)
    resp = client.get('/samples/dialogues')
    assert resp.status_code == 200
    samples = resp.json()['samples']
    assert isinstance(samples, list)
    assert any(sample['id'] == 'new_device_transfer_limit_dialogue' for sample in samples)
    first = samples[0]
    assert 'turns' in first
    if first['turn_count'] > 0:
        assert 'speaker' in first['turns'][0]
        assert 'text' in first['turns'][0]


def test_admin_intents_list_endpoint_returns_items():
    client = TestClient(app)
    resp = client.get('/admin/intents')
    assert resp.status_code == 200
    body = resp.json()
    assert 'intents' in body
    assert isinstance(body['intents'], list)
    assert any(item.get('intent_id') == 'transfer_failure_general' for item in body['intents'])
