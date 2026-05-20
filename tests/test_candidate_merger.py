import sys

sys.path.insert(0, '/Users/gavinzhang/ws-ai-recharge-2026/customer_assist')

from app.runtime_core.recall.candidate_merger import CandidateMerger


def test_candidate_merger_merges_and_filters_inactive():
    merger = CandidateMerger()
    keyword_candidates = [
        {
            'intent_id': 'risk_control_new_device_transfer_limit',
            'keyword_score': 0.88,
            'matched_keywords': ['新手机'],
            'source': 'keyword',
        },
        {
            'intent_id': 'inactive_intent',
            'keyword_score': 0.9,
            'matched_keywords': ['测试'],
            'source': 'keyword',
        },
    ]
    vector_candidates = [
        {
            'intent_id': 'risk_control_new_device_transfer_limit',
            'vector_score': 0.86,
            'source': 'vector',
        },
        {
            'intent_id': 'risk_control_account_limit',
            'vector_score': 0.8,
            'source': 'vector',
        },
    ]
    intent_status = {
        'risk_control_new_device_transfer_limit': 'active',
        'risk_control_account_limit': 'active',
        'inactive_intent': 'inactive',
    }

    merged = merger.merge(keyword_candidates, vector_candidates, intent_status)

    ids = [x['intent_id'] for x in merged]
    assert 'inactive_intent' not in ids
    assert 'risk_control_new_device_transfer_limit' in ids
    assert 'risk_control_account_limit' in ids

    target = next(x for x in merged if x['intent_id'] == 'risk_control_new_device_transfer_limit')
    assert 'keyword' in target['sources']
    assert 'vector' in target['sources']
    assert target['recall_score'] > 0
    assert target['why_recalled']
