import sys

sys.path.insert(0, '/Users/gavinzhang/ws-ai-recharge-2026/customer_assist')

from fastapi.testclient import TestClient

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
