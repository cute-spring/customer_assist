#!/usr/bin/env python
import argparse
import json
import sys
from pathlib import Path

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.main import app  # noqa: E402


def _slot_value(slots: dict, key: str):
    slot = slots.get(key)
    if isinstance(slot, dict):
        return slot.get("value")
    return slot


def run_eval(cases_path: Path) -> dict:
    cases = json.loads(cases_path.read_text(encoding="utf-8"))
    client = TestClient(app)

    top1_hits = 0
    top3_hits = 0
    slot_total = 0
    slot_hits = 0
    failed_cases = []

    for case in cases:
        session_id = client.post("/sessions").json()["session_id"]
        final_turn = None
        for turn in case["turns"]:
            final_turn = client.post(f"/sessions/{session_id}/turns", json=turn).json()

        expected_intent = case["expected_primary_intent"]
        expected_slots = case.get("expected_slots", {})

        predicted_intent = final_turn["conversation_state"]["current_primary_intent"]["intent_id"]
        candidates = [x["intent_id"] for x in final_turn["conversation_state"]["candidate_intents"][:3]]
        predicted_slots = final_turn["conversation_state"].get("slots", {})

        top1_ok = predicted_intent == expected_intent
        top3_ok = expected_intent in candidates
        if top1_ok:
            top1_hits += 1
        if top3_ok:
            top3_hits += 1

        mismatched_slots = {}
        for slot_key, expected_value in expected_slots.items():
            slot_total += 1
            actual_value = _slot_value(predicted_slots, slot_key)
            if actual_value == expected_value:
                slot_hits += 1
            else:
                mismatched_slots[slot_key] = {
                    "expected": expected_value,
                    "actual": actual_value,
                }

        if not top1_ok or mismatched_slots:
            failed_cases.append(
                {
                    "case_id": case.get("case_id"),
                    "expected_intent": expected_intent,
                    "predicted_intent": predicted_intent,
                    "top3_candidates": candidates,
                    "slot_mismatches": mismatched_slots,
                }
            )

    total_cases = len(cases)
    return {
        "total_cases": total_cases,
        "top1_accuracy": round(top1_hits / total_cases, 4) if total_cases else 0.0,
        "top3_hit_rate": round(top3_hits / total_cases, 4) if total_cases else 0.0,
        "slot_accuracy": round(slot_hits / slot_total, 4) if slot_total else 1.0,
        "failed_cases": failed_cases,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Run intent evaluation cases for Customer Assist MVP0+.")
    parser.add_argument(
        "--cases",
        default=str(ROOT / "examples" / "eval_cases.json"),
        help="Path to eval case JSON file.",
    )
    args = parser.parse_args()

    result = run_eval(Path(args.cases))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
