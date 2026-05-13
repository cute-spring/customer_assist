import json
from datetime import datetime
from collections import Counter
from pathlib import Path

from app.services.intent_config_loader import IntentConfigLoader


class IntentIndexBuilder:
    def __init__(self, output_dir: Path | None = None, versions_dir: Path | None = None) -> None:
        self.output_dir = output_dir or Path(__file__).resolve().parents[2] / 'data' / 'index'
        self.versions_dir = versions_dir or Path(__file__).resolve().parents[2] / 'data' / 'versions'

    def _next_version(self) -> str:
        today = datetime.now().strftime('%Y-%m-%d')
        self.versions_dir.mkdir(parents=True, exist_ok=True)
        today_files = sorted(self.versions_dir.glob(f'intent_version_{today}-*.json'))
        next_seq = len(today_files) + 1
        return f'{today}-{next_seq:03d}'

    def _intent_tokens(self, intent: dict) -> list[str]:
        tokens: list[str] = []
        for field in ('keywords', 'strong_triggers', 'positive_examples', 'description', 'name'):
            value = intent.get(field)
            if isinstance(value, list):
                for item in value:
                    tokens.extend(str(item).replace('，', ' ').replace('。', ' ').split())
            elif isinstance(value, str):
                tokens.extend(value.replace('，', ' ').replace('。', ' ').split())
        return [t.strip() for t in tokens if t.strip()]

    def build(self) -> dict:
        intents = IntentConfigLoader().load()
        self.output_dir.mkdir(parents=True, exist_ok=True)

        keyword_index = {}
        vector_index = {}
        intent_status = {}
        strong_triggers = {}

        for intent in intents:
            intent_id = intent['intent_id']
            tokens = self._intent_tokens(intent)
            token_counter = Counter(tokens)

            keyword_index[intent_id] = {
                'keywords': intent.get('keywords', []),
                'strong_triggers': intent.get('strong_triggers', []),
                'exclusion_keywords': intent.get('exclusion_keywords', []),
            }
            vector_index[intent_id] = {'token_counter': dict(token_counter)}
            intent_status[intent_id] = intent.get('status', 'active')
            strong_triggers[intent_id] = intent.get('strong_triggers', [])

        (self.output_dir / 'keyword_index.json').write_text(
            json.dumps(keyword_index, ensure_ascii=False, indent=2), encoding='utf-8'
        )
        (self.output_dir / 'vector_index.json').write_text(
            json.dumps(vector_index, ensure_ascii=False, indent=2), encoding='utf-8'
        )
        (self.output_dir / 'intent_status.json').write_text(
            json.dumps(intent_status, ensure_ascii=False, indent=2), encoding='utf-8'
        )
        (self.output_dir / 'strong_triggers.json').write_text(
            json.dumps(strong_triggers, ensure_ascii=False, indent=2), encoding='utf-8'
        )
        intent_version = self._next_version()
        version_record = {
            'intent_version': intent_version,
            'changed_by': 'local_admin',
            'change_summary': 'intent index rebuild',
            'changed_intents': [intent['intent_id'] for intent in intents],
            'created_at': datetime.now().isoformat(timespec='seconds'),
        }
        (self.versions_dir / f'intent_version_{intent_version}.json').write_text(
            json.dumps(version_record, ensure_ascii=False, indent=2), encoding='utf-8'
        )

        return {
            'build_id': 'intent_index_001',
            'intent_count': len(intents),
            'keyword_index_status': 'success',
            'vector_index_status': 'success',
            'embedding_mode': 'fallback',
            'intent_version': intent_version,
        }
