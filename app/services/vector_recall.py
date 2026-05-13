import json
import math
from collections import Counter
from pathlib import Path


class VectorRecallService:
    def __init__(self, index_dir: Path) -> None:
        self.index_dir = index_dir
        self.vector_index = json.loads((self.index_dir / 'vector_index.json').read_text(encoding='utf-8'))

    def _tokenize(self, text: str) -> Counter:
        cleaned = text.replace('，', ' ').replace('。', ' ').replace('、', ' ').replace('：', ' ')
        return Counter([tok.strip() for tok in cleaned.split() if tok.strip()])

    def _cosine(self, a: Counter, b: Counter) -> float:
        common = set(a) & set(b)
        dot = sum(a[t] * b[t] for t in common)
        norm_a = math.sqrt(sum(v * v for v in a.values()))
        norm_b = math.sqrt(sum(v * v for v in b.values()))
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return dot / (norm_a * norm_b)

    def recall(self, query_text: str, top_k: int = 20) -> dict:
        q = self._tokenize(query_text)
        scored = []
        for intent_id, payload in self.vector_index.items():
            c = Counter(payload.get('token_counter', {}))
            sim = self._cosine(q, c)
            if sim > 0:
                scored.append({'intent_id': intent_id, 'vector_score': round(sim, 4), 'source': 'vector'})

        scored.sort(key=lambda x: x['vector_score'], reverse=True)
        return {'vector_candidates': scored[:top_k]}
