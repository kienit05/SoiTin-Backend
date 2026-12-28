from app.api.schemas import FeedbackRequest, FeedbackResponse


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
