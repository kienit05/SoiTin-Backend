from dataclasses import dataclass

from app.policy.labels import EvidenceRelation, VerdictLabel


@dataclass(frozen=True)
class ClassifiedEvidence:
    """Kết quả phân loại một đoạn bằng chứng gắn với nhóm nguồn độc lập."""

    source_group_id: str
    relation: EvidenceRelation
    confidence: float


def aggregate_verdict(
    items: list[ClassifiedEvidence],
    *,
    min_confidence: float = 0.5,
    min_independent_sources: int = 2,
) -> tuple[VerdictLabel, int, int]:
    """Tổng hợp nhãn phán quyết theo số nhóm nguồn độc lập.

    Các bài đăng lại cùng ``source_group_id`` chỉ được tính là một nguồn độc lập.
    Trả về tuple ``(verdict, supporting_groups, refuting_groups)``.
    """
    support_groups: set[str] = set()
    refute_groups: set[str] = set()

    for item in items:
        if item.confidence < min_confidence:
            continue
        group = item.source_group_id.strip()
        if not group:
            continue
        if item.relation is EvidenceRelation.SUPPORT:
            support_groups.add(group)
        elif item.relation is EvidenceRelation.REFUTE:
            refute_groups.add(group)

    n_support = len(support_groups)
    n_refute = len(refute_groups)

    if n_support > 0 and n_refute > 0:
        return VerdictLabel.CONFLICTING, n_support, n_refute
    if n_support >= min_independent_sources:
        return VerdictLabel.SUPPORTED, n_support, n_refute
    if n_refute >= min_independent_sources:
        return VerdictLabel.REFUTED, n_support, n_refute
    return VerdictLabel.INSUFFICIENT, n_support, n_refute
