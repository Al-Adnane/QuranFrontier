"""Null baselines that actually discriminate.

v4.7 shipped a null that sampled letters uniformly over Σ₂₈. That is degenerate:
Arabic is dominated by low-Abjad frequent letters (ا=1, ل=30, ن=50) while a uniform
draw hits غ=1000 at 1/28, so **99.7% of its 297 verses fell below the 5th
percentile** — a statistic that returns a constant is a tautology, not a contrast.

Two nulls are needed, because two different questions are being asked:

  * **frequency null** — sample letters from the CORPUS's own letter distribution,
    same length. Tests whether a verse's letter *mix* is unusual. This is the right
    null for ℓ and α, which are invariant under reordering, so a permutation null
    would return the observed value exactly (a constant, i.e. degenerate).

  * **permutation null** — shuffle the verse's OWN letters. Preserves the letter
    multiset, destroys order. This is the right null for order-sensitive statistics
    (n-gram entropy), and is *meaningless* for ℓ/α for the same reason.

Using the wrong null for a statistic is how v4.7 got a constant. Every baseline
here carries `degenerate: bool` computed from the sample spread, so a null that
collapses is reported rather than shipped silently.
"""
from __future__ import annotations

import math
import random
from collections import Counter
from typing import Any, Dict, Iterable, List, Optional, Sequence

DEFAULT_SAMPLES = 400


def letter_frequencies(texts: Iterable[str]) -> Dict[str, int]:
    """Letter counts over normalised corpus text (the frequency null's source)."""
    from .normalizer import normalize_sigma28
    counts: Counter = Counter()
    for t in texts:
        counts.update(normalize_sigma28(t))
    return dict(counts)


def _weights(freq: Dict[str, int], alphabet: Sequence[str]) -> List[float]:
    return [max(freq.get(c, 0), 0) for c in alphabet] or [1.0] * len(alphabet)


def _percentile(samples: List[float], value: float) -> float:
    if not samples:
        return float("nan")
    return sum(1 for x in samples if x <= value) / len(samples)


def _z(samples: List[float], value: float) -> Optional[float]:
    """Standardised effect size (how many null SDs from the null mean)."""
    n = len(samples)
    if n < 2:
        return None
    m = sum(samples) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in samples) / n)
    return round((value - m) / sd, 3) if sd else None


def _spread(samples: List[float]) -> float:
    """Relative spread of a sample; ~0 means the null is a constant."""
    if len(samples) < 2:
        return 0.0
    m = sum(samples) / len(samples)
    if m == 0:
        return 0.0
    return math.sqrt(sum((x - m) ** 2 for x in samples) / len(samples)) / abs(m)


def frequency_null(text: str, freq: Dict[str, int], alphabet: Sequence[str], *,
                   n_samples: int = DEFAULT_SAMPLES, seed: int = 0) -> Dict[str, Any]:
    """Is the verse's letter MIX unusual, given the corpus distribution?

    Draws same-length samples from the corpus letter distribution and reports where
    the observed Abjad total falls. Non-degenerate by construction: the corpus
    distribution is broad, so the sample mean and spread are both substantial.
    """
    from .abjad import calculate_abjad
    from .normalizer import normalize_sigma28

    letters = normalize_sigma28(text)
    if not letters:
        return {"defined": False, "reason": "no letters"}
    rng = random.Random(seed)
    w = _weights(freq, alphabet)
    obs = calculate_abjad(letters)[0]
    samples = []
    for _ in range(n_samples):
        s = "".join(rng.choices(list(alphabet), weights=w, k=len(letters)))
        samples.append(float(calculate_abjad(s)[0]))
    mean = sum(samples) / len(samples)
    return {
        "defined": True,
        "model": "corpus_frequency",
        "tests": "letter mix (choice of letters), given the corpus distribution",
        "observedAlpha": obs,
        "nullMean": round(mean, 2),
        "nullP05": round(sorted(samples)[int(0.05 * n_samples)], 2),
        "nullP95": round(sorted(samples)[min(n_samples - 1, int(0.95 * n_samples))], 2),
        "percentile": round(_percentile(samples, obs), 4),
        "zScore": _z(samples, float(obs)),
        "degenerate": _spread(samples) < 1e-6,
        "disclaimer": "Descriptive contrast only — not evidence of design or miracle.",
    }


def bigram_entropy(letters: str) -> float:
    """Shannon entropy of the bigram distribution (an order-sensitive statistic)."""
    if len(letters) < 2:
        return 0.0
    grams = Counter(letters[i:i + 2] for i in range(len(letters) - 1))
    n = sum(grams.values())
    return -sum((c / n) * math.log(c / n, 2) for c in grams.values())


def permutation_null(text: str, *, n_samples: int = DEFAULT_SAMPLES,
                     seed: int = 0) -> Dict[str, Any]:
    """Is the verse's ORDER unusual, given its own letters?

    Shuffles the verse's letters (preserving the multiset) and reports where the
    observed bigram entropy falls. α is invariant under this null, so it is not
    reported here — that is exactly why the frequency null above exists.
    """
    from .normalizer import normalize_sigma28

    letters = normalize_sigma28(text)
    if len(letters) < 3:
        return {"defined": False, "reason": "too short for a bigram statistic"}
    rng = random.Random(seed)
    obs = bigram_entropy(letters)
    pool = list(letters)
    samples = []
    for _ in range(n_samples):
        rng.shuffle(pool)
        samples.append(bigram_entropy("".join(pool)))
    mean = sum(samples) / len(samples)
    return {
        "defined": True,
        "model": "letter_permutation",
        "tests": "order, given the letter multiset",
        "observedBigramEntropy": round(obs, 4),
        "nullMean": round(mean, 4),
        "nullP05": round(sorted(samples)[int(0.05 * n_samples)], 4),
        "nullP95": round(sorted(samples)[min(n_samples - 1, int(0.95 * n_samples))], 4),
        "percentile": round(_percentile(samples, obs), 4),
        "zScore": _z(samples, obs),
        "degenerate": _spread(samples) < 1e-6,
        "percentileSaturated": True,
        "saturationNote": ("natural text has MORE ordered, lower-entropy bigrams than a "
                           "shuffle of its own letters, so the observed value sits at the "
                           "low end for ~all verses. That is a real corpus-level property, "
                           "not a per-verse discriminator: use zScore, which varies "
                           "(observed range ≈ −14 … +2)."),
        "note": "alpha and ell are invariant under this shuffle; use the frequency "
                "null for those.",
        "disclaimer": "Descriptive contrast only — not evidence of design or miracle.",
    }


def _seed_for(verse_key: str) -> int:
    import hashlib
    return int(hashlib.sha256(verse_key.encode()).hexdigest()[:8], 16)


def contrast(verse_key: str, text: str, freq: Dict[str, int], alphabet: Sequence[str],
             *, n_samples: int = DEFAULT_SAMPLES) -> Dict[str, Any]:
    """Both nulls for one verse, with deterministic per-verse seeding."""
    sd = _seed_for(verse_key)
    return {
        "frequency": frequency_null(text, freq, alphabet, n_samples=n_samples, seed=sd),
        "permutation": permutation_null(text, n_samples=n_samples, seed=sd + 1),
    }
