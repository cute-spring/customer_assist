import json
from pathlib import Path
from typing import Any

from app.settings import CONFIG_DIR


class IntentConfigLoader:
    def __init__(self, config_path: Path | None = None) -> None:
        self.config_path = config_path or CONFIG_DIR / "intents.json"

    def load(self) -> list[dict[str, Any]]:
        with self.config_path.open("r", encoding="utf-8") as file:
            data = json.load(file)
        if not isinstance(data, list):
            raise ValueError("intents.json must be a list")
        return data
