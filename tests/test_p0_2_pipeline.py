import sys
from pathlib import Path

sys.path.insert(0, '/Users/gavinzhang/ws-ai-recharge-2026/customer_assist')

from app.services.intent_index_builder import IntentIndexBuilder
from app.services.keyword_recall import KeywordRecallService
from app.services.reranking_service import RerankingService
from app.services.vector_recall import VectorRecallService


QUERY = '手机银行，今天换了新手机登录，然后转账提示账户存在安全风险'


def test_build_index_and_top3_contains_expected_intents(tmp_path: Path):
    out_dir = tmp_path / 'index'
    builder = IntentIndexBuilder(output_dir=out_dir)
    result = builder.build()

    assert result['keyword_index_status'] == 'success'
    assert result['vector_index_status'] == 'success'
    assert result['embedding_mode'] == 'fallback'

    keyword = KeywordRecallService(out_dir).recall(QUERY, top_k=20)['keyword_candidates']
    vector = VectorRecallService(out_dir).recall(QUERY, top_k=20)['vector_candidates']

    scores = {}
    for c in keyword:
        scores.setdefault(c['intent_id'], {'keyword_score': 0.0, 'vector_score': 0.0})
        scores[c['intent_id']]['keyword_score'] = c.get('keyword_score', 0.0)
    for c in vector:
        scores.setdefault(c['intent_id'], {'keyword_score': 0.0, 'vector_score': 0.0})
        scores[c['intent_id']]['vector_score'] = c.get('vector_score', 0.0)

    rerank_input = [
        {
            'intent_id': intent_id,
            'recall_score': 0.6 * v['keyword_score'] + 0.4 * v['vector_score'],
            'keyword_score': v['keyword_score'],
            'vector_score': v['vector_score'],
            'sources': ['keyword', 'vector'],
            'why_recalled': [],
        }
        for intent_id, v in scores.items()
    ]

    reranked = RerankingService().rerank(rerank_input, QUERY)['reranked_candidates']
    top3_ids = [item['intent_id'] for item in reranked[:3]]

    assert 'risk_control_new_device_transfer_limit' in top3_ids
    assert 'risk_control_account_limit' in top3_ids
    assert 'account_transfer_restriction' in top3_ids
