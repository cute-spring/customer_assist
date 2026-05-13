#!/usr/bin/env python
import argparse
import json
import sys
from collections import Counter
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


def normalize_eval_case(case: dict) -> dict:
    expected = case.get("expected", {})
    final_intent = expected.get("final_intent") or case.get("expected_primary_intent")
    acceptable_intents = expected.get("acceptable_intents") or []
    if not acceptable_intents and final_intent:
        acceptable_intents = [final_intent]
    expected_slots = expected.get("expected_slots")
    if expected_slots is None:
        expected_slots = case.get("expected_slots", {})

    return {
        **case,
        "case_type": case.get("case_type", "golden"),
        "expected": {
            "final_intent": final_intent,
            "acceptable_intents": acceptable_intents,
            "expected_slots": expected_slots,
        },
    }


def group_cases_by_type(cases: list[dict]) -> dict[str, list[dict]]:
    grouped: dict[str, list[dict]] = {}
    for case in cases:
        case_type = case.get("case_type", "golden")
        grouped.setdefault(case_type, []).append(case)
    return grouped


def run_eval(cases_path: Path, debug_output_dir: Path | None = None) -> dict:
    raw_cases = json.loads(cases_path.read_text(encoding="utf-8"))
    cases = [normalize_eval_case(case) for case in raw_cases]
    grouped_cases = group_cases_by_type(cases)
    client = TestClient(app)
    if debug_output_dir is not None:
        debug_output_dir.mkdir(parents=True, exist_ok=True)

    top1_hits = 0
    top3_hits = 0
    slot_total = 0
    slot_hits = 0
    failed_cases = []
    confusion_counter: Counter[tuple[str, str]] = Counter()

    for case in cases:
        session_id = client.post("/sessions").json()["session_id"]
        final_turn = None
        for turn in case["turns"]:
            final_turn = client.post(f"/sessions/{session_id}/turns", json=turn).json()

        expected_intent = case["expected"]["final_intent"]
        acceptable_intents = case["expected"]["acceptable_intents"]
        expected_slots = case["expected"]["expected_slots"]

        predicted_intent = final_turn["conversation_state"]["current_primary_intent"]["intent_id"]
        candidates = [x["intent_id"] for x in final_turn["conversation_state"]["candidate_intents"][:3]]
        predicted_slots = final_turn["conversation_state"].get("slots", {})

        top1_ok = predicted_intent in acceptable_intents
        top3_ok = any(intent_id in candidates for intent_id in acceptable_intents)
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
            confusion_counter[(expected_intent, predicted_intent)] += 1

        if debug_output_dir is not None:
            case_id = case.get("case_id", f"case_{len(confusion_counter)}")
            (debug_output_dir / f"{case_id}.json").write_text(
                json.dumps(
                    {
                        "case": case,
                        "predicted_intent": predicted_intent,
                        "top3_candidates": candidates,
                        "slots": predicted_slots,
                        "debug": final_turn.get("debug", {}),
                    },
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )

    total_cases = len(cases)
    confusion_pairs = [
        {"expected_intent": expected, "predicted_intent": predicted, "count": count}
        for (expected, predicted), count in confusion_counter.most_common()
    ]
    return {
        "total_cases": total_cases,
        "top1_accuracy": round(top1_hits / total_cases, 4) if total_cases else 0.0,
        "top3_hit_rate": round(top3_hits / total_cases, 4) if total_cases else 0.0,
        "slot_accuracy": round(slot_hits / slot_total, 4) if slot_total else 1.0,
        "failed_cases": failed_cases,
        "confusion_pairs": confusion_pairs,
        "case_type_counts": {k: len(v) for k, v in grouped_cases.items()},
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Run intent evaluation cases for Customer Assist MVP0+.")
    parser.add_argument(
        "--cases",
        default=str(ROOT / "examples" / "eval_cases.json"),
        help="Path to eval case JSON file.",
    )
    parser.add_argument(
        "--debug-output-dir",
        default=None,
        help="Optional output directory for per-case debug JSON files.",
    )
    args = parser.parse_args()

    debug_output_dir = Path(args.debug_output_dir) if args.debug_output_dir else None
    result = run_eval(Path(args.cases), debug_output_dir=debug_output_dir)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
