import sys

sys.path.insert(0, '/Users/gavinzhang/ws-ai-recharge-2026/customer_assist')

import app.ops_application as ops_app_module


def test_ops_application_splits_governance_and_feedback_wiring(monkeypatch):
    class FakeCatalog:
        def load(self):
            return [{"intent_id": "x"}]

    class FakeIntentValidator:
        def validate(self, intents):
            return {"ok": True, "count": len(intents)}

    class FakeIntentQualityReview:
        def review(self, new_intent, review_options=None):
            return {"score": 90, "intent_id": new_intent.get("intent_id"), "opts": review_options}

    class FakeIntentEditor:
        def list_intents(self):
            return {"intents": []}

        def save_draft(self, intent):
            return {"saved": True, "intent": intent}

    class FakeAuthoringAssistant:
        def generate_draft(self, business_description):
            return {"draft": business_description}

    class FakeSimilarityExplorer:
        def find_similar(self, intent_id, top_k=10):
            return {"intent_id": intent_id, "top_k": top_k, "items": []}

    class FakeCsvExchange:
        def import_intents(self, csv_path):
            return {"imported_intents": csv_path}

        def import_eval_cases(self, csv_path):
            return {"imported_cases": csv_path}

        def export_json(self, items):
            return {"exported": len(items)}

    class FakeSlotQualityReview:
        def review(self, intents):
            return {"reviewed": len(intents)}

    class FakeReleaseGate:
        def evaluate(self, **kwargs):
            return {"gate": "ok", "payload": kwargs}

    class FakeConfusionMatrix:
        def from_eval_cases(self, cases_path):
            return {"matrix_from": cases_path}

        def build(self, records):
            return {
                "confusion_pairs": [
                    {"expected": "intent_a", "predicted": "intent_b", "count": len(records)}
                ]
            }

    class FakeRecommendation:
        def recommend(self, confusion_pairs, similar_intents):
            return {"pairs": len(confusion_pairs), "similar": len(similar_intents)}

    class FakeModelExperiment:
        def compare(self, experiment, variants):
            return {"experiment": experiment, "variants": sorted(variants.keys())}

    app = ops_app_module.OpsApplication(
        governance_app=ops_app_module.OpsGovernanceApplication(
            intent_catalog=FakeCatalog(),
            intent_validator=FakeIntentValidator(),
            intent_quality_review=FakeIntentQualityReview(),
            intent_editor=FakeIntentEditor(),
            intent_authoring_assistant=FakeAuthoringAssistant(),
            intent_similarity_explorer=FakeSimilarityExplorer(),
            csv_exchange=FakeCsvExchange(),
            slot_quality_review=FakeSlotQualityReview(),
            release_gate=FakeReleaseGate(),
        ),
        feedback_app=ops_app_module.OpsFeedbackApplication(
            confusion_matrix=FakeConfusionMatrix(),
            intent_recommendation=FakeRecommendation(),
            model_experiment=FakeModelExperiment(),
        ),
    )

    assert app.governance_app.__class__.__name__ == "OpsGovernanceApplication"
    assert app.feedback_app.__class__.__name__ == "OpsFeedbackApplication"

    review = app.review_intent({"intent_id": "x"}, {"strict": True})
    assert review["intent_id"] == "x"
    assert review["opts"] == {"strict": True}

    gate = app.evaluate_release_gate({"intent_id": "x"}, {"metric": 1}, overlap_resolved=True)
    assert gate["gate"] == "ok"
    assert gate["payload"]["validation"]["ok"] is True

    matrix = app.build_confusion_matrix("/tmp/cases.json")
    assert matrix["matrix_from"] == "/tmp/cases.json"

    feedback_matrix = app.build_feedback_confusion_matrix(
        [
            {
                "displayed_intent": "intent_b",
                "feedback": {"type": "wrong_intent", "correct_intent": "intent_a"},
            }
        ]
    )
    assert feedback_matrix["confusion_pairs"][0]["expected"] == "intent_a"
    assert feedback_matrix["confusion_pairs"][0]["predicted"] == "intent_b"

    rec = app.recommend_intent_changes([{"a": 1}], [])
    assert rec["pairs"] == 1

    rec_from_feedback = app.recommend_from_feedback_records(
        [
            {
                "displayed_intent": "intent_b",
                "feedback": {"type": "wrong_intent", "correct_intent": "intent_a"},
            }
        ],
        [],
    )
    assert rec_from_feedback["pairs"] == 1

    cmp_out = app.compare_experiments("exp-a", {"v1": {}, "v2": {}})
    assert cmp_out["variants"] == ["v1", "v2"]
