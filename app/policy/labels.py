from enum import Enum


class VerdictLabel(str, Enum):
    """Tập nhãn chính thức của SoiTin theo đặc tả Giai đoạn 0."""

    SUPPORTED = "SUPPORTED"
    REFUTED = "REFUTED"
    CONFLICTING = "CONFLICTING"
    INSUFFICIENT = "INSUFFICIENT"
    UNVERIFIED_INPUT = "UNVERIFIED_INPUT"
    SYSTEM_ERROR = "SYSTEM_ERROR"


class EvidenceRelation(str, Enum):
    """Quan hệ giữa một đoạn bằng chứng và claim."""

    SUPPORT = "SUPPORT"
    REFUTE = "REFUTE"
    NEUTRAL = "NEUTRAL"


VERDICT_DISPLAY: dict[VerdictLabel, dict[str, str]] = {
    VerdictLabel.SUPPORTED: {
        "title": "Được hỗ trợ",
        "description": "Có bằng chứng từ ít nhất 2 nhóm nguồn độc lập phù hợp với câu.",
    },
    VerdictLabel.REFUTED: {
        "title": "Bị bác bỏ",
        "description": "Có bằng chứng từ ít nhất 2 nhóm nguồn độc lập mâu thuẫn trực tiếp với câu.",
    },
    VerdictLabel.CONFLICTING: {
        "title": "Có bằng chứng trái chiều",
        "description": "Các nguồn ghi nhận bằng chứng đáng chú ý ở cả hai phía.",
    },
    VerdictLabel.INSUFFICIENT: {
        "title": "Chưa đủ bằng chứng",
        "description": (
            "Chưa tìm thấy đủ căn cứ từ các nguồn độc lập để kết luận. "
            "Nhãn này không đồng nghĩa với việc câu thông tin sai."
        ),
    },
    VerdictLabel.UNVERIFIED_INPUT: {
        "title": "Chưa thể kiểm chứng",
        "description": "Câu là ý kiến, dự đoán, câu hỏi hoặc thuộc chủ đề ngoài phạm vi.",
    },
    VerdictLabel.SYSTEM_ERROR: {
        "title": "Lỗi hệ thống",
        "description": "Không thể hoàn tất kiểm chứng lúc này. Vui lòng thử lại sau.",
    },
}
