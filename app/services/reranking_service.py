class RerankingService:
    def rerank(self, merged_candidates: list[dict], query_text: str) -> dict:
        reranked = []
        for item in merged_candidates:
            strong_trigger_match = 1.0 if any('keyword_match:' in x for x in item.get('why_recalled', [])) else 0.0
            keyword_overlap = min(item.get('keyword_score', 0.0), 1.0)
            rerank_score = 0.5 * item.get('recall_score', 0.0) + 0.3 * keyword_overlap + 0.2 * strong_trigger_match
            reranked.append(
                {
                    **item,
                    'rerank_score': round(rerank_score, 4),
                    'reason': '命中关键词与向量相似度综合得分较高。',
                }
            )

        reranked.sort(key=lambda x: x['rerank_score'], reverse=True)
        for i, item in enumerate(reranked, start=1):
            item['rank'] = i
        return {'reranked_candidates': reranked}
