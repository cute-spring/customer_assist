from __future__ import annotations

import csv
from pathlib import Path


class CsvExchangeService:
    def import_intents(self, csv_path: str | Path) -> dict:
        intents = []
        with Path(csv_path).open("r", encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                item = dict(row)
                item["keywords"] = self._split_list(item.get("keywords", ""))
                item["positive_examples"] = self._split_list(item.get("positive_examples", ""))
                item["negative_examples"] = self._split_list(item.get("negative_examples", ""))
                item["required_slots"] = self._split_list(item.get("required_slots", ""))
                item["status"] = item.get("status") or "draft"
                intents.append(item)
        return {"intents": intents}

    def import_eval_cases(self, csv_path: str | Path) -> dict:
        cases = []
        with Path(csv_path).open("r", encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh):
                cases.append(
                    {
                        "case_id": row.get("case_id"),
                        "case_type": row.get("case_type") or "golden",
                        "turns": [{"speaker": row.get("speaker", "customer"), "text": row.get("text", "")}],
                        "expected": {
                            "final_intent": row.get("final_intent"),
                            "acceptable_intents": self._split_list(row.get("acceptable_intents", "")),
                            "expected_slots": {},
                        },
                    }
                )
        return {"cases": cases}

    def export_json(self, items: list[dict]) -> dict:
        return {"items": items}

    def _split_list(self, value: str) -> list[str]:
        return [item.strip() for item in str(value or "").split("|") if item.strip()]
