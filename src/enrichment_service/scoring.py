"""Threat scoring algorithm."""

from typing import Dict


def compute_threat_score(
    vt_ratio: float,
    source_reliability: float,
    recency_factor: float,
    enrichment_count: float,
) -> float:
    """Compute threat score on a 0-10 scale."""
    score = (vt_ratio * 0.4) + (source_reliability * 0.3) + (recency_factor * 0.2) + (enrichment_count * 0.1)
    return round(score * 10, 2)


def normalize_vt_ratio(detected: int, total: int) -> float:
    if total == 0:
        return 0.0
    return min(detected / total, 1.0)
