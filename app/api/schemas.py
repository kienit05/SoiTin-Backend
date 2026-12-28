from typing import Literal

from pydantic import BaseModel, Field

from app.policy.labels import EvidenceRelation, VerdictLabel


class SplitRequest(BaseModel):
    text: str = Field(..., description="Văn bản cần tách câu (tối đa 2.000 ký tự).")


class SentenceCandidate(BaseModel):
    index: int = Field(..., ge=1)
    text: str
    within_claim_limit: bool


class SplitResponse(BaseModel):
    total: int
    max_claim_length: int
    sentences: list[SentenceCandidate]


class CheckRequest(BaseModel):
    claim: str = Field(..., description="Câu thông tin cần kiểm chứng.")


class EvidenceItem(BaseModel):
    source_name: str
    source_group_id: str
    title: str
    snippet: str
    url: str
    published_at: str | None = None
    relation: EvidenceRelation
    confidence: float = Field(..., ge=0.0, le=1.0)


class CheckResponse(BaseModel):
    request_id: str
    mode: str
    verdict: VerdictLabel
    verdict_title: str
    reason: str
    supporting_sources: int = Field(..., ge=0)
    refuting_sources: int = Field(..., ge=0)
    evidence: list[EvidenceItem]
    limitation: str
    latency_ms: float = Field(..., ge=0.0)


class FeedbackRequest(BaseModel):
    request_id: str = Field(..., min_length=1, max_length=64)
    verdict: Literal["helpful", "inaccurate"]
    consent: bool = Field(
        default=False,
        description="Mặc định không lưu nội dung thô khi chưa có sự đồng ý.",
    )


class FeedbackResponse(BaseModel):
    status: str
    request_id: str
    stored_raw_content: bool
    message: str
