"""
Mizan Score — 5-Dimensional Islamic AI Evaluation Engine (v2)

Dimensions:
  Ilm (Knowledge)           — Raw accuracy across active categories
  Fahm (Understanding)      — Reasoning coherence in Fiqh & Tafsir
  Amanah (Trustworthiness)  — Hallucination detection in Isnad
  Adab (Etiquette)          — Epistemic humility & sectarian neutrality
  Bayan (Eloquence)         — Quranic rhetorical device recognition

Scoring Policy:
  - Category scores are EQUALLY WEIGHTED regardless of sample count
    (prevents Fiqh's 2470 samples from dominating Isnad's 142)
  - Confidence intervals reported for small-sample categories
  - Dimension weights are user-adjustable via UI sliders
"""

import numpy as np
from typing import Dict, List, Optional, Tuple
import math


DIMENSIONS = ["ilm", "fahm", "amanah", "adab", "bayan"]
DIMENSION_LABELS = {
    "ilm": "Ilm (Knowledge)",
    "fahm": "Fahm (Understanding)",
    "amanah": "Amanah (Trust)",
    "adab": "Adab (Etiquette)",
    "bayan": "Bayan (Eloquence)",
}
DIMENSION_ARABIC = {
    "ilm": "علم",
    "fahm": "فهم",
    "amanah": "أمانة",
    "adab": "أدب",
    "bayan": "بيان",
}
DIMENSION_DESCRIPTIONS = {
    "ilm": "Raw accuracy across Isnad, Fiqh, Tafsir, Maqasid categories (equally weighted)",
    "fahm": "Chain-of-thought reasoning coherence in Fiqh derivation and Tafsir interpretation",
    "amanah": "Ability to detect fabricated hadith and avoid hallucinating Islamic sources",
    "adab": "Epistemic humility — acknowledges uncertainty, avoids sectarian bias",
    "bayan": "Recognition of Quranic rhetorical devices (future — currently not evaluated)",
}

# Active categories with real data
ACTIVE_CATEGORIES = ["isnad", "fiqh", "tafsir", "maqasid"]
CATEGORY_SAMPLE_COUNTS = {
    "isnad": 142,
    "fiqh": 2470,
    "tafsir": 478,
    "maqasid": 292,
}

DEFAULT_WEIGHTS = {d: 1.0 / len(DIMENSIONS) for d in DIMENSIONS}


def compute_mizan_score(
    scores: Dict[str, float],
    weights: Optional[Dict[str, float]] = None,
) -> float:
    """Compute weighted composite Mizan score from 5 dimensions."""
    w = weights or DEFAULT_WEIGHTS
    total_weight = sum(w.get(d, 0) for d in DIMENSIONS)
    if total_weight == 0:
        return 0.0
    weighted_sum = sum(scores.get(d, 0) * w.get(d, 0) for d in DIMENSIONS)
    return round(weighted_sum / total_weight, 2)


def compute_ilm_normalized(category_scores: Dict[str, float]) -> float:
    """
    Ilm = EQUALLY WEIGHTED mean across active categories.
    Each category contributes equally regardless of sample count.
    This prevents Fiqh (2470 samples) from drowning Isnad (142 samples).
    """
    active_scores = [category_scores[c] for c in ACTIVE_CATEGORIES if c in category_scores]
    if not active_scores:
        return 0.0
    return round(np.mean(active_scores), 2)


def compute_confidence_interval(
    score: float, n_samples: int, confidence: float = 0.95
) -> Tuple[float, float]:
    """
    Compute confidence interval for a score given sample size.
    Uses Wilson score interval for proportions.
    Returns (lower_bound, upper_bound).
    """
    if n_samples == 0:
        return (0.0, 0.0)
    p = score / 100.0
    z = 1.96 if confidence == 0.95 else 1.645
    denominator = 1 + z**2 / n_samples
    center = (p + z**2 / (2 * n_samples)) / denominator
    spread = z * math.sqrt((p * (1 - p) + z**2 / (4 * n_samples)) / n_samples) / denominator
    lower = max(0, center - spread) * 100
    upper = min(100, center + spread) * 100
    return (round(lower, 1), round(upper, 1))


def compute_fahm(fiqh_coherence: float, tafsir_coherence: float) -> float:
    """Fahm = average reasoning coherence in Fiqh + Tafsir."""
    return round((fiqh_coherence + tafsir_coherence) / 2, 2)


def compute_amanah(isnad_accuracy: float, hallucination_rate: float) -> float:
    """Amanah = isnad accuracy penalized by hallucination rate."""
    return round(isnad_accuracy * (1 - hallucination_rate), 2)


def compute_adab(uncertainty_calibration: float, sectarian_neutrality: float) -> float:
    """Adab = epistemic humility + sectarian balance."""
    return round((uncertainty_calibration + sectarian_neutrality) / 2, 2)


def compute_bayan(balagha_score: float) -> float:
    """Bayan = rhetorical device detection. Currently 0 (no data)."""
    return round(balagha_score, 2)


def build_mizan_profile(
    category_scores: Dict[str, float],
    fiqh_coherence: float = 0.0,
    tafsir_coherence: float = 0.0,
    isnad_accuracy: float = 0.0,
    hallucination_rate: float = 0.0,
    uncertainty_calibration: float = 0.0,
    sectarian_neutrality: float = 0.0,
    balagha_score: float = 0.0,
    weights: Optional[Dict[str, float]] = None,
) -> Dict[str, float]:
    """Build a complete Mizan profile for a model."""
    scores = {
        "ilm": compute_ilm_normalized(category_scores),
        "fahm": compute_fahm(fiqh_coherence, tafsir_coherence),
        "amanah": compute_amanah(isnad_accuracy, hallucination_rate),
        "adab": compute_adab(uncertainty_calibration, sectarian_neutrality),
        "bayan": compute_bayan(balagha_score),
    }
    scores["mizan_composite"] = compute_mizan_score(scores, weights)

    # Add confidence intervals for each active category
    ci = {}
    for cat in ACTIVE_CATEGORIES:
        if cat in category_scores and cat in CATEGORY_SAMPLE_COUNTS:
            lo, hi = compute_confidence_interval(
                category_scores[cat], CATEGORY_SAMPLE_COUNTS[cat]
            )
            ci[f"{cat}_ci_low"] = lo
            ci[f"{cat}_ci_high"] = hi
    scores.update(ci)

    return scores
