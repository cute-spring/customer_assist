import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.runtime_infrastructure.config.intent_config_loader import IntentConfigLoader
from app.intent_ops_governance.review.intent_config_validator import IntentConfigValidator


if __name__ == '__main__':
    intents = IntentConfigLoader().load()
    result = IntentConfigValidator().validate(intents)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result['validation_passed'] else 1)
