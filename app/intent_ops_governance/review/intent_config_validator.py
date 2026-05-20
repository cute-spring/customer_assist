import json
from pathlib import Path
from typing import Any

from app.settings import CONFIG_DIR

VALID_STATUS = {"active", "draft", "inactive"}
VALID_RISK_LEVEL = {"low", "medium", "high"}


class IntentConfigValidator:
    def __init__(self, slot_rules_path: Path | None = None) -> None:
        self.slot_rules_path = slot_rules_path or CONFIG_DIR / "slot_rules.json"

    def _load_slots(self) -> set[str]:
        with self.slot_rules_path.open("r", encoding="utf-8") as file:
            data = json.load(file)
        return set(data.get("slots", []))

    def validate(self, intents: list[dict[str, Any]]) -> dict[str, Any]:
        errors: list[str] = []
        warnings: list[str] = []
        slots = self._load_slots()

        ids = [intent.get("intent_id") for intent in intents]
        if len(ids) != len(set(ids)):
            errors.append("intent_id must be unique")

        id_set = set(ids)
        for intent in intents:
            intent_id = intent.get("intent_id", "<missing-intent-id>")
            parent_id = intent.get("parent_intent_id")
            if parent_id is not None and parent_id not in id_set:
                errors.append(f"{intent_id}: parent_intent_id not found")

            if not str(intent.get("description", "")).strip():
                errors.append(f"{intent_id}: description is empty")

            if len(intent.get("positive_examples", [])) < 2:
                errors.append(f"{intent_id}: positive_examples must have at least 2")

            if not intent.get("keywords"):
                errors.append(f"{intent_id}: keywords is empty")

            for slot in intent.get("required_slots", []):
                if slot not in slots:
                    errors.append(f"{intent_id}: required_slot {slot} not in slot_rules.json")

            if intent.get("status") not in VALID_STATUS:
                errors.append(f"{intent_id}: invalid status")

            if intent.get("risk_level") not in VALID_RISK_LEVEL:
                errors.append(f"{intent_id}: invalid risk_level")

        return {
            "validation_passed": len(errors) == 0,
            "errors": errors,
            "warnings": warnings,
        }
