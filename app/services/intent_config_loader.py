import json
from pathlib import Path
from typing import Any


class IntentConfigLoader:
    def __init__(self, config_path: Path | None = None) -> None:
        self.config_path = config_path or Path(__file__).resolve().parents[1] / 'config' / 'intents.json'

    def load(self) -> list[dict[str, Any]]:
        with self.config_path.open('r', encoding='utf-8') as f:
            data = json.load(f)
        if not isinstance(data, list):
            raise ValueError('intents.json must be a list')
        return data
