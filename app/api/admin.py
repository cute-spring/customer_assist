from fastapi import APIRouter
from pydantic import BaseModel

from app.services.confusion_matrix_service import ConfusionMatrixService
from app.services.csv_exchange_service import CsvExchangeService
from app.services.intent_authoring_assistant_service import IntentAuthoringAssistantService
from app.services.intent_editor_service import IntentEditorService
from app.services.intent_quality_review_service import IntentQualityReviewService
from app.services.intent_recommendation_service import IntentRecommendationService
from app.services.intent_similarity_explorer_service import IntentSimilarityExplorerService
from app.services.model_experiment_service import ModelExperimentService
from app.services.release_gate_service import ReleaseGateService
from app.services.slot_quality_review_service import SlotQualityReviewService

router = APIRouter(tags=['admin'])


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


class ExperimentCompareRequest(BaseModel):
    experiment: str
    variants: dict


@router.post('/admin/review-intent')
def review_intent(request: ReviewIntentRequest) -> dict:
    return IntentQualityReviewService().review(
        new_intent=request.new_intent,
        review_options=request.review_options,
    )


@router.post('/admin/generate-intent-draft')
def generate_intent_draft(request: GenerateIntentDraftRequest) -> dict:
    return IntentAuthoringAssistantService().generate_draft(request.business_description)


@router.get('/admin/intents/{intent_id}/similar')
def get_similar_intents(intent_id: str, top_k: int = 10) -> dict:
    return IntentSimilarityExplorerService().find_similar(intent_id=intent_id, top_k=top_k)


@router.post('/admin/confusion-matrix')
def build_confusion_matrix(request: ConfusionMatrixRequest) -> dict:
    return ConfusionMatrixService().from_eval_cases(request.cases_path)


@router.post('/admin/release-gate')
def evaluate_release_gate(request: ReleaseGateRequest) -> dict:
    return ReleaseGateService().evaluate(
        new_intent=request.new_intent,
        eval_result=request.eval_result,
        overlap_resolved=request.overlap_resolved,
    )


@router.post('/admin/intent-editor/drafts')
def save_intent_editor_draft(request: IntentEditorDraftRequest) -> dict:
    return IntentEditorService().save_draft(request.intent)


@router.post('/admin/import/intents-csv')
def import_intents_csv(request: CsvPathRequest) -> dict:
    return CsvExchangeService().import_intents(request.csv_path)


@router.post('/admin/import/eval-cases-csv')
def import_eval_cases_csv(request: CsvPathRequest) -> dict:
    return CsvExchangeService().import_eval_cases(request.csv_path)


@router.post('/admin/export/json')
def export_json(request: JsonExportRequest) -> dict:
    return CsvExchangeService().export_json(request.items)


@router.post('/admin/slot-quality-review')
def review_slot_quality(request: SlotQualityRequest) -> dict:
    return SlotQualityReviewService().review(request.intents)


@router.post('/admin/intent-recommendations')
def recommend_intent_changes(request: RecommendationRequest) -> dict:
    return IntentRecommendationService().recommend(request.confusion_pairs, request.similar_intents)


@router.post('/admin/experiments/compare')
def compare_experiments(request: ExperimentCompareRequest) -> dict:
    return ModelExperimentService().compare(request.experiment, request.variants)
