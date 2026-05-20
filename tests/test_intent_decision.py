import sys

sys.path.insert(0, '/Users/gavinzhang/ws-ai-recharge-2026/customer_assist')

from app.runtime_core.decision.intent_decision_lite import IntentDecisionLite


def test_switch_only_when_delta_or_strong_trigger():
    svc = IntentDecisionLite()
    current_state = {'current_primary_intent': {'intent_id': 'risk_control_account_limit', 'confidence': 0.82}}

    reranked = [
        {'intent_id': 'account_transfer_restriction', 'rerank_score': 0.88, 'reason': 'x', 'why_recalled': []},
        {'intent_id': 'risk_control_account_limit', 'rerank_score': 0.83, 'reason': 'y', 'why_recalled': []},
    ]
    out = svc.decide(current_state=current_state, reranked_candidates=reranked, slots={})
    assert out['primary_intent']['intent_id'] == 'risk_control_account_limit'

    reranked2 = [
        {'intent_id': 'risk_control_new_device_transfer_limit', 'rerank_score': 0.89, 'reason': 'z', 'why_recalled': ['keyword_match: 新设备登录']},
        {'intent_id': 'risk_control_account_limit', 'rerank_score': 0.83, 'reason': 'y', 'why_recalled': []},
    ]
    out2 = svc.decide(current_state=current_state, reranked_candidates=reranked2, slots={'new_device_login': {'value': True}})
    assert out2['primary_intent']['intent_id'] == 'risk_control_new_device_transfer_limit'
    assert out2['intent_changed'] is True
