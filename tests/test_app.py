from fastapi.testclient import TestClient

from app.main import app
from app.policy.decision import ClassifiedEvidence, aggregate_verdict
from app.policy.labels import EvidenceRelation, VerdictLabel
from app.policy.splitter import split_sentences

client = TestClient(app)


def test_health_live() -> None:
    resp = client.get("/health/live")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_health_ready() -> None:
    resp = client.get("/health/ready")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["app"] == "SoiTin"
    assert body["mode"] == "scaffold"


def test_root_returns_api_info() -> None:
    resp = client.get("/")
    assert resp.status_code == 200
    body = resp.json()
    assert body["app"] == "SoiTin"
    assert body["docs"] == "/docs"
    assert body["health"] == "/health/live"


def test_split_sentences_handles_abbreviations_and_decimals() -> None:
    text = "TS. Nguyễn Văn A công bố số liệu 3.14 ngày hôm qua. Kết quả đã được xác nhận!"
    assert split_sentences(text) == [
        "TS. Nguyễn Văn A công bố số liệu 3.14 ngày hôm qua.",
        "Kết quả đã được xác nhận!",
    ]


def test_split_endpoint_validation() -> None:
    empty_resp = client.post("/api/v1/split", json={"text": "   "})
    assert empty_resp.status_code == 422

    too_long_resp = client.post("/api/v1/split", json={"text": "a" * 2001})
    assert too_long_resp.status_code == 422

    ok_resp = client.post("/api/v1/split", json={"text": "Câu một. Câu hai?"})
    assert ok_resp.status_code == 200
    data = ok_resp.json()
    assert data["total"] == 2
    assert data["sentences"][0]["index"] == 1
    assert data["sentences"][0]["within_claim_limit"] is True


def test_check_endpoint_returns_insufficient_in_scaffold_mode() -> None:
    resp = client.post("/api/v1/check", json={"claim": "Lạm phát năm 2024 dưới 4%."})
    assert resp.status_code == 200
    data = resp.json()
    assert data["verdict"] == VerdictLabel.INSUFFICIENT.value
    assert data["supporting_sources"] == 0
    assert data["refuting_sources"] == 0
    assert data["evidence"] == []
    assert data["mode"] == "scaffold"


def test_check_endpoint_rejects_empty_and_too_long() -> None:
    assert client.post("/api/v1/check", json={"claim": ""}).status_code == 422
    assert client.post("/api/v1/check", json={"claim": "x" * 501}).status_code == 422


def test_feedback_endpoint_does_not_store_raw_content() -> None:
    resp = client.post(
        "/api/v1/feedback",
        json={"request_id": "abc123", "verdict": "helpful", "consent": False},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "received"
    assert data["stored_raw_content"] is False


def test_aggregate_verdict_dedups_reposts_by_source_group() -> None:
    reposts = [
        ClassifiedEvidence("group-a", EvidenceRelation.SUPPORT, 0.9),
        ClassifiedEvidence("group-a", EvidenceRelation.SUPPORT, 0.85),
    ]
    assert aggregate_verdict(reposts) == (VerdictLabel.INSUFFICIENT, 1, 0)

    two_sources = [
        ClassifiedEvidence("group-a", EvidenceRelation.SUPPORT, 0.9),
        ClassifiedEvidence("group-b", EvidenceRelation.SUPPORT, 0.8),
    ]
    assert aggregate_verdict(two_sources) == (VerdictLabel.SUPPORTED, 2, 0)

    refuted = [
        ClassifiedEvidence("group-a", EvidenceRelation.REFUTE, 0.85),
        ClassifiedEvidence("group-b", EvidenceRelation.REFUTE, 0.75),
    ]
    assert aggregate_verdict(refuted) == (VerdictLabel.REFUTED, 0, 2)

    conflicting = [
        ClassifiedEvidence("group-a", EvidenceRelation.SUPPORT, 0.8),
        ClassifiedEvidence("group-b", EvidenceRelation.REFUTE, 0.8),
    ]
    assert aggregate_verdict(conflicting) == (VerdictLabel.CONFLICTING, 1, 1)
