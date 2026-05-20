import sys
from pathlib import Path

sys.path.insert(0, '/Users/gavinzhang/ws-ai-recharge-2026/customer_assist')

from app.runtime_infrastructure.config.intent_index_builder import IntentIndexBuilder
from app.runtime_infrastructure.config.intent_config_loader import IntentConfigLoader
from app.runtime_infrastructure.config.keyword_index_provider import JsonKeywordIndexProvider
from app.runtime_infrastructure.providers.model_provider import get_embedding_provider, get_reranker_provider
from app.runtime_infrastructure.stores.sqlite_vec_store import SqliteVecStore
from app.runtime_core.recall.keyword_recall import KeywordRecallService
from app.runtime_core.recall.reranking_service import RerankingService
from app.runtime_core.recall.vector_recall import VectorRecallService
from app.settings import settings


QUERY = '手机银行，今天换了新手机登录，然后转账提示账户存在安全风险'


def test_build_index_and_top3_contains_expected_intents(tmp_path: Path):
    old_embedding_mode = settings.embedding_mode
    old_embedding_provider = settings.embedding_provider
    old_reranking_mode = settings.reranking_mode
    old_reranker_provider = settings.reranker_provider

    settings.embedding_mode = 'fallback'
    settings.embedding_provider = 'fallback'
    settings.reranking_mode = 'fallback'
    settings.reranker_provider = 'fallback'

    out_dir = tmp_path / 'index'
    try:
        builder = IntentIndexBuilder(output_dir=out_dir)
        result = builder.build()

        assert result['keyword_index_status'] == 'success'
        assert result['vector_index_status'] == 'success'
        assert result['embedding_mode'] == 'fallback'

        keyword = KeywordRecallService(
            keyword_index_provider=JsonKeywordIndexProvider(index_dir=out_dir)
        ).recall(QUERY, top_k=20)['keyword_candidates']
        vector = VectorRecallService(
            embedding_provider=get_embedding_provider(),
            vector_store=SqliteVecStore(out_dir / "vector_index.sqlite"),
        ).recall(QUERY, top_k=20)['vector_candidates']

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

        reranked = RerankingService(
            reranker_provider=get_reranker_provider(),
            intent_catalog=IntentConfigLoader(),
        ).rerank(rerank_input, QUERY)['reranked_candidates']
        top3_ids = [item['intent_id'] for item in reranked[:3]]

        assert 'risk_control_new_device_transfer_limit' in top3_ids
        assert len(top3_ids) == 3
        assert any(
            intent_id in top3_ids
            for intent_id in ('risk_control_account_limit', 'mobile_banking_login_issue')
        )
    finally:
        settings.embedding_mode = old_embedding_mode
        settings.embedding_provider = old_embedding_provider
        settings.reranking_mode = old_reranking_mode
        settings.reranker_provider = old_reranker_provider
