class CandidateMerger:
    def merge(self, keyword_candidates: list[dict], vector_candidates: list[dict], intent_status: dict[str, str]) -> list[dict]:
        merged: dict[str, dict] = {}

        for item in keyword_candidates:
            intent_id = item['intent_id']
            if intent_status.get(intent_id, 'active') != 'active':
                continue
            merged.setdefault(
                intent_id,
                {
                    'intent_id': intent_id,
                    'recall_score': 0.0,
                    'keyword_score': 0.0,
                    'vector_score': 0.0,
                    'sources': [],
                    'why_recalled': [],
                },
            )
            merged[intent_id]['keyword_score'] = item.get('keyword_score', 0.0)
            merged[intent_id]['sources'].append('keyword')
            for kw in item.get('matched_keywords', []):
                merged[intent_id]['why_recalled'].append(f'keyword_match: {kw}')

        for item in vector_candidates:
            intent_id = item['intent_id']
            if intent_status.get(intent_id, 'active') != 'active':
                continue
            merged.setdefault(
                intent_id,
                {
                    'intent_id': intent_id,
                    'recall_score': 0.0,
                    'keyword_score': 0.0,
                    'vector_score': 0.0,
                    'sources': [],
                    'why_recalled': [],
                },
            )
            merged[intent_id]['vector_score'] = item.get('vector_score', 0.0)
            merged[intent_id]['sources'].append('vector')
            merged[intent_id]['why_recalled'].append(f"vector_similarity: {item.get('vector_score', 0.0):.2f}")

        output = []
        for intent_id, item in merged.items():
            item['sources'] = sorted(set(item['sources']))
            item['recall_score'] = round(0.6 * item['keyword_score'] + 0.4 * item['vector_score'], 4)
            output.append(item)

        output.sort(key=lambda x: x['recall_score'], reverse=True)
        return output
