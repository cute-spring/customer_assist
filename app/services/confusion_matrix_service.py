from __future__ import annotations

from collections import Counter
from pathlib import Path


class ConfusionMatrixService:
    def from_eval_cases(self, cases_path: str | Path) -> dict:
        from scripts.run_eval import run_eval

        result = run_eval(Path(cases_path))
        return self.build(result.get("confusion_pairs", []))

    def build(self, records: list[dict] | None) -> dict:
        counter: Counter[tuple[str, str]] = Counter()

        for record in records or []:
            pair = self._extract_pair(record)
            if pair is None:
                continue
            counter[pair] += 1

        return {
            "confusion_pairs": [
                {"expected": expected, "predicted": predicted, "count": count}
                for (expected, predicted), count in counter.most_common()
            ]
        }

    def _extract_pair(self, record: dict) -> tuple[str, str] | None:
        expected = record.get("expected") or record.get("expected_intent")
        predicted = record.get("predicted") or record.get("predicted_intent")
        if expected and predicted and expected != predicted:
            return str(expected), str(predicted)

        feedback = record.get("feedback")
        if not isinstance(feedback, dict) or feedback.get("type") != "wrong_intent":
            return None

        expected = feedback.get("correct_intent")
        predicted = record.get("displayed_intent")
        if expected and predicted and expected != predicted:
            return str(expected), str(predicted)
        return None
