from __future__ import annotations

import json
from pathlib import Path

from app.settings import INDEX_DIR


class JsonIntentStatusProvider:
    def __init__(self, index_dir: Path = INDEX_DIR) -> None:
        self.index_dir = index_dir

    def load_statuses(self) -> dict[str, str]:
        return json.loads((self.index_dir / "intent_status.json").read_text(encoding="utf-8"))
