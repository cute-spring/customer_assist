from __future__ import annotations

import json
from pathlib import Path

from app.settings import CONFIG_DIR


class SlotQualityReviewService:
    def __init__(self, slot_rules_path: Path | None = None) -> None:
        self.slot_rules_path = slot_rules_path or CONFIG_DIR / "slot_rules.json"

    def review(self, intents: list[dict]) -> dict:
        valid_slots = self._load_slots()
        issues = []
        slot_usage: dict[str, list[str]] = {}

        for intent in intents:
            intent_id = intent.get("intent_id", "<missing>")
            required_slots = intent.get("required_slots", [])
            if len(required_slots) == 0:
                issues.append({"intent_id": intent_id, "type": "required_slots_too_few", "message": "No required slots."})
            if len(required_slots) > 3:
                issues.append(
                    {"intent_id": intent_id, "type": "required_slots_too_many", "message": "Too many required slots."}
                )

            for slot in required_slots:
                slot_usage.setdefault(slot, []).append(intent_id)
                if slot not in valid_slots:
                    issues.append(
                        {"intent_id": intent_id, "type": "required_slot_unknown", "message": f"{slot} is unknown."}
                    )

        for slot, intent_ids in slot_usage.items():
            if len(intent_ids) > 3:
                issues.append(
                    {
                        "intent_id": ",".join(intent_ids),
                        "type": "slot_reused_across_many_intents",
                        "message": f"{slot} is reused across many intents.",
                    }
                )

        return {"issues": issues, "issue_count": len(issues)}

    def _load_slots(self) -> set[str]:
        data = json.loads(self.slot_rules_path.read_text(encoding="utf-8"))
        return set(data.get("slots", []))
