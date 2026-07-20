"""Review routes (M21)."""

from fastapi import APIRouter, Depends

from shopmind.auth import verify_admin_token
from shopmind.db.session import get_session
from shopmind.schemas import AnalyzeReviewsRequest, SummarizeReviewsRequest
from shopmind.services import analyze_reviews, summarize_reviews

router = APIRouter(tags=["reviews"])


@router.post("/reviews/summarize")
async def summarize(
    body: SummarizeReviewsRequest,
    session=Depends(get_session),
    _admin: str = Depends(verify_admin_token),
):
    return await summarize_reviews(session, body.model_dump())


@router.post("/reviews/analyze")
async def analyze(
    body: AnalyzeReviewsRequest,
    session=Depends(get_session),
    _admin: str = Depends(verify_admin_token),
):
    return await analyze_reviews(session, body.model_dump())
