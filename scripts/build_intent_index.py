import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.runtime_infrastructure.config.intent_index_builder import IntentIndexBuilder


if __name__ == '__main__':
    result = IntentIndexBuilder().build()
    print(json.dumps(result, ensure_ascii=False, indent=2))
