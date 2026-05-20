from fastapi import APIRouter
from pydantic import BaseModel

from app.ops_application import ops_application

router = APIRouter(tags=["admin"])


class ReviewIntentRequest(BaseModel):
    new_intent: dict
    review_options: dict = {}


class GenerateIntentDraftRequest(BaseModel):
    business_description: str


class ConfusionMatrixRequest(BaseModel):
    cases_path: str


class ReleaseGateRequest(BaseModel):
    new_intent: dict
    eval_result: dict = {}
    overlap_resolved: bool = False


class IntentEditorDraftRequest(BaseModel):
    intent: dict


class CsvPathRequest(BaseModel):
    csv_path: str


class JsonExportRequest(BaseModel):
    items: list[dict]


class SlotQualityRequest(BaseModel):
    intents: list[dict]


class RecommendationRequest(BaseModel):
    confusion_pairs: list[dict]
    similar_intents: list[dict] = []


class FeedbackRecommendationRequest(BaseModel):
    feedback_records: list[dict]
    similar_intents: list[dict] = []


class ExperimentCompareRequest(BaseModel):
    experiment: str
    variants: dict


@router.post("/admin/review-intent")
def review_intent(request: ReviewIntentRequest) -> dict:
    return ops_application.review_intent(
        new_intent=request.new_intent,
        review_options=request.review_options,
    )


@router.get("/admin/intents")
def list_intents() -> dict:
    return ops_application.list_intents()


@router.post("/admin/generate-intent-draft")
def generate_intent_draft(request: GenerateIntentDraftRequest) -> dict:
    return ops_application.generate_intent_draft(request.business_description)


@router.get("/admin/intents/{intent_id}/similar")
def get_similar_intents(intent_id: str, top_k: int = 10) -> dict:
    return ops_application.find_similar_intents(intent_id=intent_id, top_k=top_k)


@router.post("/admin/confusion-matrix")
def build_confusion_matrix(request: ConfusionMatrixRequest) -> dict:
    return ops_application.build_confusion_matrix(request.cases_path)


@router.post("/admin/release-gate")
def evaluate_release_gate(request: ReleaseGateRequest) -> dict:
    return ops_application.evaluate_release_gate(
        new_intent=request.new_intent,
        eval_result=request.eval_result,
        overlap_resolved=request.overlap_resolved,
    )


@router.post("/admin/intent-editor/drafts")
def save_intent_editor_draft(request: IntentEditorDraftRequest) -> dict:
    return ops_application.save_intent_editor_draft(request.intent)


@router.post("/admin/import/intents-csv")
def import_intents_csv(request: CsvPathRequest) -> dict:
    return ops_application.import_intents_csv(request.csv_path)


@router.post("/admin/import/eval-cases-csv")
def import_eval_cases_csv(request: CsvPathRequest) -> dict:
    return ops_application.import_eval_cases_csv(request.csv_path)


@router.post("/admin/export/json")
def export_json(request: JsonExportRequest) -> dict:
    return ops_application.export_json(request.items)


@router.post("/admin/slot-quality-review")
def review_slot_quality(request: SlotQualityRequest) -> dict:
    return ops_application.review_slot_quality(request.intents)


@router.post("/admin/intent-recommendations")
def recommend_intent_changes(request: RecommendationRequest) -> dict:
    return ops_application.recommend_intent_changes(request.confusion_pairs, request.similar_intents)


@router.post("/admin/intent-recommendations/from-feedback")
def recommend_intent_changes_from_feedback(request: FeedbackRecommendationRequest) -> dict:
    return ops_application.recommend_from_feedback_records(
        feedback_records=request.feedback_records,
        similar_intents=request.similar_intents,
    )


@router.post("/admin/experiments/compare")
def compare_experiments(request: ExperimentCompareRequest) -> dict:
    return ops_application.compare_experiments(request.experiment, request.variants)
