from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.schemas import (
    CheckRequest,
    CheckResponse,
    FeedbackRequest,
    FeedbackResponse,
    SplitRequest,
    SplitResponse,
)
from app.core.config import Settings, get_settings
from app.services import feedback, verification

router = APIRouter(prefix="/api/v1", tags=["soitin"])
AppSettings = Annotated[Settings, Depends(get_settings)]


@router.post("/split")
def split_text(payload: SplitRequest, settings: AppSettings) -> SplitResponse:
    """Tách văn bản thành các câu và đánh dấu câu vượt giới hạn."""
    return verification.split_text(payload.text, settings)


@router.post("/check")
def check_claim(payload: CheckRequest, settings: AppSettings) -> CheckResponse:
    """Kiểm chứng một câu. Bản scaffold luôn trả về nhãn INSUFFICIENT."""
    return verification.check_claim(payload.claim, settings)


@router.post("/feedback")
def submit_feedback(payload: FeedbackRequest) -> FeedbackResponse:
    """Nhận phản hồi về một kết quả kiểm chứng."""
    return feedback.submit_feedback(payload)
