from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from app.settings import INDEX_DIR


class JsonKeywordIndexProvider:
    def __init__(self, index_dir: Path = INDEX_DIR) -> None:
        self.index_dir = index_dir

    def load_keyword_index(self) -> dict[str, dict[str, Any]]:
        return json.loads((self.index_dir / "keyword_index.json").read_text(encoding="utf-8"))
