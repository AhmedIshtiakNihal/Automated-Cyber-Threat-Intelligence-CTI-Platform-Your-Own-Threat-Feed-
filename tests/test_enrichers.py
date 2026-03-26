"""Unit tests for enrichers."""

from src.enrichment_service.scoring import compute_threat_score


def test_threat_score_range():
    score = compute_threat_score(0.5, 0.7, 0.9, 1.0)
    assert 0 <= score <= 10
