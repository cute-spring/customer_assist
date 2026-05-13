from fastapi import APIRouter
from pydantic import BaseModel

from app.services.confusion_matrix_service import ConfusionMatrixService
from app.services.intent_authoring_assistant_service import IntentAuthoringAssistantService
from app.services.intent_quality_review_service import IntentQualityReviewService
from app.services.intent_similarity_explorer_service import IntentSimilarityExplorerService
from app.services.release_gate_service import ReleaseGateService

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
