from fastapi import APIRouter
from pydantic import BaseModel

from app.services.intent_quality_review_service import IntentQualityReviewService

router = APIRouter(tags=['admin'])


class ReviewIntentRequest(BaseModel):
    new_intent: dict
    review_options: dict = {}


@router.post('/admin/review-intent')
def review_intent(request: ReviewIntentRequest) -> dict:
    return IntentQualityReviewService().review(
        new_intent=request.new_intent,
        review_options=request.review_options,
    )
