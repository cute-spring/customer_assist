import sys

sys.path.insert(0, '/Users/gavinzhang/ws-ai-recharge-2026/customer_assist')

from fastapi.testclient import TestClient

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
    assert i2 == 'risk_control_account_limit'

    r3 = client.post(f'/sessions/{session_id}/turns', json={'speaker': 'customer', 'text': '我今天换了新手机登录'})
    i3 = r3.json()['conversation_state']['current_primary_intent']['intent_id']
    assert i3 == 'risk_control_new_device_transfer_limit'

    r4 = client.post(f'/sessions/{session_id}/turns', json={'speaker': 'customer', 'text': '能不能马上解除'})
    body4 = r4.json()
    i4 = body4['conversation_state']['current_primary_intent']['intent_id']
    assert i4 == 'risk_control_new_device_transfer_limit'
    assert body4['conversation_state']['slots']['customer_goal']['value'] == 'release_limit'
    assert body4['debug']['full_transcript_sent_to_model'] is False
