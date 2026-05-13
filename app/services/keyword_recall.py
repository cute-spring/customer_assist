import json
from pathlib import Path


class KeywordRecallService:
    def __init__(self, index_dir: Path) -> None:
        self.index_dir = index_dir
        self.keyword_index = json.loads((self.index_dir / 'keyword_index.json').read_text(encoding='utf-8'))

    def recall(self, query_text: str, top_k: int = 20) -> dict:
        results = []
        for intent_id, payload in self.keyword_index.items():
            keywords = payload.get('keywords', [])
            strong_triggers = payload.get('strong_triggers', [])
            exclusion_keywords = payload.get('exclusion_keywords', [])
            matched_keywords = [k for k in keywords if k and k in query_text]
            matched_strong = [s for s in strong_triggers if s and s in query_text]
            if any(ex and ex in query_text for ex in exclusion_keywords):
                continue
            score = 0.0
            if keywords:
                score += len(matched_keywords) / len(keywords)
            if strong_triggers:
                score += 0.5 * (len(matched_strong) / len(strong_triggers))
            if score > 0:
                results.append(
                    {
                        'intent_id': intent_id,
                        'keyword_score': round(min(score, 1.0), 4),
                        'matched_keywords': matched_keywords + matched_strong,
                        'source': 'keyword',
                    }
                )

        results.sort(key=lambda x: x['keyword_score'], reverse=True)
        return {'keyword_candidates': results[:top_k]}
