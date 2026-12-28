import time
import uuid

from app.api.schemas import CheckResponse, SentenceCandidate, SplitResponse
from app.core.config import Settings
from app.policy.labels import VERDICT_DISPLAY, VerdictLabel
from app.policy.splitter import split_sentences


class InvalidInput(ValueError):
    """Nội dung trống hoặc vượt quá giới hạn xử lý."""


def split_text(text: str, settings: Settings) -> SplitResponse:
    """Kiểm tra đầu vào và tách đoạn văn thành các câu để người dùng chọn."""
    text = text.strip()
    if not text:
        raise InvalidInput("Vui lòng nhập nội dung cần kiểm chứng.")
    if len(text) > settings.max_input_length:
        raise InvalidInput(f"Nội dung vượt quá giới hạn {settings.max_input_length} ký tự.")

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


def check_claim(claim: str, settings: Settings) -> CheckResponse:
    """Kiểm chứng một câu thông tin.

    Ở bản khung mã nguồn (v0.1.0-scaffold), hệ thống chưa kết nối kho dữ liệu RSS
    và mô hình NLI nên luôn trả về nhãn INSUFFICIENT kèm giải thích minh bạch.
    """
    started = time.perf_counter()
    claim = claim.strip()

    if not claim:
        raise InvalidInput("Vui lòng chọn hoặc nhập một câu cần kiểm chứng.")
    if len(claim) > settings.max_claim_length:
        raise InvalidInput(
            f"Câu kiểm chứng vượt quá giới hạn {settings.max_claim_length} ký tự.",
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
