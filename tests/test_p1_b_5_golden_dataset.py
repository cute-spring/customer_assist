import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import scripts.run_eval as run_eval_module


def test_normalize_eval_case_supports_legacy_schema():
    case = {
        "case_id": "legacy_case",
        "turns": [{"speaker": "customer", "text": "x"}],
        "expected_primary_intent": "intent_legacy",
        "expected_slots": {"k": "v"},
    }

    normalized = run_eval_module.normalize_eval_case(case)

    assert normalized["case_type"] == "golden"
    assert normalized["expected"]["final_intent"] == "intent_legacy"
    assert normalized["expected"]["acceptable_intents"] == ["intent_legacy"]
    assert normalized["expected"]["expected_slots"] == {"k": "v"}


def test_normalize_eval_case_supports_enhanced_schema():
    case = {
        "case_id": "enhanced_case",
        "case_type": "regression",
        "turns": [{"speaker": "customer", "text": "x"}],
        "expected": {
            "final_intent": "intent_primary",
            "acceptable_intents": ["intent_primary", "intent_fallback"],
            "expected_slots": {"flag": True},
        },
    }

    normalized = run_eval_module.normalize_eval_case(case)

    assert normalized["case_type"] == "regression"
    assert normalized["expected"]["final_intent"] == "intent_primary"
    assert normalized["expected"]["acceptable_intents"] == ["intent_primary", "intent_fallback"]
    assert normalized["expected"]["expected_slots"] == {"flag": True}


def test_group_cases_by_type_uses_default_golden_for_missing_case_type():
    cases = [
        {"case_id": "a", "case_type": "golden", "expected": {"final_intent": "i", "acceptable_intents": ["i"], "expected_slots": {}}},
        {"case_id": "b", "expected": {"final_intent": "j", "acceptable_intents": ["j"], "expected_slots": {}}},
        {"case_id": "c", "case_type": "edge", "expected": {"final_intent": "k", "acceptable_intents": ["k"], "expected_slots": {}}},
    ]

    grouped = run_eval_module.group_cases_by_type(cases)

    assert set(grouped.keys()) == {"golden", "edge"}
    assert [x["case_id"] for x in grouped["golden"]] == ["a", "b"]
    assert [x["case_id"] for x in grouped["edge"]] == ["c"]


class _FakeResponse:
    def __init__(self, payload):
        self._payload = payload

    def json(self):
        return self._payload


class _FakeTestClient:
    def __init__(self, _app):
        self._session_counter = 0

    def post(self, path, json=None):
        if path == "/sessions":
            self._session_counter += 1
            return _FakeResponse({"session_id": f"s{self._session_counter}"})

        text = json.get("text", "") if json else ""
        if "fallback" in text:
            intent = "intent_fallback"
        else:
            intent = "intent_primary"

        return _FakeResponse(
            {
                "conversation_state": {
                    "current_primary_intent": {"intent_id": intent},
                    "candidate_intents": [
                        {"intent_id": "intent_primary"},
                        {"intent_id": "intent_fallback"},
                        {"intent_id": "other"},
                    ],
                    "slots": {"flag": {"value": True}},
                },
                "debug": {"trace": "ok"},
            }
        )


def test_run_eval_supports_enhanced_expected_structure_and_case_type(tmp_path, monkeypatch):
    monkeypatch.setattr(run_eval_module, "TestClient", _FakeTestClient)

    cases = [
        {
            "case_id": "c1",
            "case_type": "golden",
            "turns": [{"speaker": "customer", "text": "primary"}],
            "expected": {
                "final_intent": "intent_primary",
                "acceptable_intents": ["intent_primary", "intent_fallback"],
                "expected_slots": {"flag": True},
            },
        },
        {
            "case_id": "c2",
            "case_type": "regression",
            "turns": [{"speaker": "customer", "text": "fallback"}],
            "expected": {
                "final_intent": "intent_primary",
                "acceptable_intents": ["intent_primary", "intent_fallback"],
                "expected_slots": {"flag": True},
            },
        },
    ]
    cases_path = tmp_path / "cases.json"
    cases_path.write_text(json.dumps(cases, ensure_ascii=False), encoding="utf-8")

    result = run_eval_module.run_eval(cases_path)

    assert result["total_cases"] == 2
    assert result["top1_accuracy"] == 1.0
    assert result["top3_hit_rate"] == 1.0
    assert result["slot_accuracy"] == 1.0
    assert result["failed_cases"] == []
    assert result["case_type_counts"] == {"golden": 1, "regression": 1}
