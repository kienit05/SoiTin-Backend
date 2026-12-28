import time
import uuid

from fastapi import APIRouter, HTTPException

from app.api.schemas import (
    CheckRequest,
    CheckResponse,
    FeedbackRequest,
    FeedbackResponse,
    SentenceCandidate,
    SplitRequest,
    SplitResponse,
)
from app.core.config import get_settings
from app.policy.labels import VERDICT_DISPLAY, VerdictLabel
from app.policy.splitter import split_sentences

router = APIRouter(prefix="/api/v1", tags=["soitin"])


@router.post("/split", response_model=SplitResponse)
def split_text(payload: SplitRequest) -> SplitResponse:
    """Kiểm tra đầu vào và tách đoạn văn thành các câu để người dùng chọn."""
    settings = get_settings()
    text = payload.text.strip()
    if not text:
        raise HTTPException(
            status_code=422,
            detail="Vui lòng nhập nội dung cần kiểm chứng.",
        )
    if len(text) > settings.max_input_length:
        raise HTTPException(
            status_code=422,
            detail=f"Nội dung vượt quá giới hạn {settings.max_input_length} ký tự.",
        )

    parts = split_sentences(text)
    candidates = [
        SentenceCandidate(
            index=idx,
            text=sentence,
            within_claim_limit=len(sentence) <= settings.max_claim_length,
        )
        for idx, sentence in enumerate(parts, start=1)
    ]
    return SplitResponse(
        total=len(candidates),
        max_claim_length=settings.max_claim_length,
        sentences=candidates,
    )


@router.post("/check", response_model=CheckResponse)
def check_claim(payload: CheckRequest) -> CheckResponse:
    """Kiểm chứng một câu thông tin.

    Ở bản khung mã nguồn (v0.1.0-scaffold), hệ thống chưa kết nối kho dữ liệu RSS
    và mô hình NLI nên luôn trả về nhãn INSUFFICIENT kèm giải thích minh bạch.
    """
    started = time.perf_counter()
    settings = get_settings()
    claim = payload.claim.strip()

    if not claim:
        raise HTTPException(
            status_code=422,
            detail="Vui lòng chọn hoặc nhập một câu cần kiểm chứng.",
        )
    if len(claim) > settings.max_claim_length:
        raise HTTPException(
            status_code=422,
            detail=f"Câu kiểm chứng vượt quá giới hạn {settings.max_claim_length} ký tự.",
        )

    verdict = VerdictLabel.INSUFFICIENT
    display = VERDICT_DISPLAY[verdict]
    latency_ms = round((time.perf_counter() - started) * 1000, 2)

    return CheckResponse(
        request_id=uuid.uuid4().hex[:16],
        mode=settings.app_mode,
        verdict=verdict,
        verdict_title=display["title"],
        reason=(
            "Đây là bản khung mã nguồn (v0.1.0-scaffold): pipeline thu thập RSS, "
            "truy xuất bằng chứng và mô hình phân loại sẽ được tích hợp ở các giai đoạn tiếp theo."
        ),
        supporting_sources=0,
        refuting_sources=0,
        evidence=[],
        limitation=(
            "Chưa đủ bằng chứng không đồng nghĩa với việc câu thông tin sai. "
            "SoiTin không tự suy đoán khi chưa có căn cứ từ các nguồn độc lập."
        ),
        latency_ms=latency_ms,
    )


@router.post("/feedback", response_model=FeedbackResponse)
def submit_feedback(payload: FeedbackRequest) -> FeedbackResponse:
    """Nhận phản hồi hữu ích / chưa chính xác (không lưu nội dung thô mặc định)."""
    return FeedbackResponse(
        status="received",
        request_id=payload.request_id,
        stored_raw_content=False,
        message=(
            "Đã ghi nhận phản hồi ở chế độ scaffold (chưa lưu vào cơ sở dữ liệu). "
            "Mặc định SoiTin không lưu nội dung thô khi chưa có sự đồng ý."
        ),
    )
