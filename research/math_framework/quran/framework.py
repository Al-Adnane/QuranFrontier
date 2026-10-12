#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Convert a single surah into a seven-layer mathematical framework.

For a surah ``s`` with ayahs ``a_1 .. a_n`` this module builds

    F_s = (L1, L2, L3, L4, L5, L6, L7)

where:

====  =====================================================================
L1    Measure space ``(Omega_s, mu^w, mu^l)`` on the ayah set, with the two
      induced probability vectors and their Shannon entropies.
L2    Vocabulary space: token/type counts, hapax, type entropy and the Zipf
      exponent from an OLS fit of ``log f`` on ``log rank``.
L3    Letter distribution: a point of the 27-simplex over ``SIGMA28``.
L4    Ayah sequence ``w = (w_1..w_n)``: moments, burstiness and the discrete
      periodogram of the centred sequence.
L5    Lexical co-occurrence graph ``G_s`` with density, degree statistics,
      largest connected component and spectral radius by power iteration.
L6    Abjad letter-value layer (fixed lookup, tier ``MODEL``).
L7    Position of ``s`` inside the whole-corpus measure.
====  =====================================================================

Everything is computed from the corpus text; no per-surah number in any layer
is hard-coded.  The only constants are the alphabet, the Abjad table and the
fold table (in :mod:`math_framework.quran.alphabet`), plus the canonical ayah
counts read from ``islamic/quran_core/src/data/quran_metadata.py``.

A companion :class:`Invariants` record stores the checks that make the object
a *framework* rather than a pile of statistics: the measure decomposes, the
distributions are points of their simplices, the entropies lie inside their
information-theoretic bounds, and the spectral radius sits within the
Gershgorin bound set by the maximum node strength.
"""

from __future__ import annotations

import math
from collections import Counter
from dataclasses import asdict, dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple

from .alphabet import (
    ABJAD_VALUES,
    ALPHABET_SIZE,
    HAMZA_AS_ALEF,
    SIGMA28,
    abjad_value,
    normalize_to_alphabet,
    normalize_token,
)
from .loader import Ayah, Corpus, load_corpus

SCHEMA = "qf.surah_research/math_framework/1.0"

# Tiers follow the vocabulary registered in science/domains.py.
TIER_ENGINE = "ENGINE"  # fixed rule applied to the text
TIER_MODEL = "MODEL"    # proposed / conventional mapping, not derived


# ==========================================================================
# Layer dataclasses
# ==========================================================================
@dataclass
class L1Measure:
    """Measure space on the ayah set (Definition 1.1 of the rendering)."""

    ayah_count: int
    word_total: int
    letter_total: int
    ayah_word_measure: List[int]      # mu^w, ayah order
    ayah_letter_measure: List[int]    # mu^l, ayah order
    ayah_word_prob: List[float]       # p^w, a point of the (n-1)-simplex
    ayah_letter_prob: List[float]     # p^l, a point of the (n-1)-simplex
    word_entropy_nats: float
    word_entropy_normalized: float
    letter_entropy_nats: float
    letter_entropy_normalized: float

    @property
    def word_measure(self) -> List[int]:
        return self.ayah_word_measure

    @property
    def letter_measure(self) -> List[int]:
        return self.ayah_letter_measure


@dataclass
class L2Vocabulary:
    """Vocabulary space of the surah (Definition 2.1)."""

    token_count: int
    type_count: int
    type_token_ratio: float
    hapax_count: int
    hapax_ratio: float
    type_entropy_nats: float
    type_entropy_normalized: float
    zipf_exponent: Optional[float]        # gamma in  log f = a - gamma log rank
    zipf_intercept: Optional[float]
    zipf_points: int
    type_frequencies: Dict[str, int]      # the object the entropy is taken over
    frequency_of_frequencies: Dict[str, int]
    top_types: List[Tuple[str, int]]

    @property
    def total_tokens(self) -> int:
        return self.token_count

    @property
    def entropy_nats(self) -> float:
        return self.type_entropy_nats

    @property
    def entropy_normalized(self) -> float:
        return self.type_entropy_normalized


@dataclass
class L3Letters:
    """Letter distribution over ``SIGMA28`` -- a point of the 27-simplex."""

    alphabet_size: int
    counts: Dict[str, int]
    probabilities: Dict[str, float]
    entropy_nats: float
    entropy_normalized: float
    most_frequent: Tuple[str, int]
    least_frequent: Tuple[str, int]
    letters_absent: List[str]

    @property
    def frequencies(self):
        # yield letter, count in deterministic order
        for k in sorted(self.counts):
            yield k, self.counts[k]

    @property
    def frequency_distribution(self) -> Dict[str, float]:
        return self.probabilities


@dataclass
class L4Sequence:
    """Moments and periodogram of the ayah word-count sequence."""

    n: int
    total: int
    mean: float
    variance: float
    std: float
    cv: float                       # coefficient of variation = burstiness
    minimum: int
    maximum: int
    periodogram: Optional[Dict[str, float]]   # None when n < 4 or constant

    @property
    def sequence_ok(self) -> bool:
        return self.periodogram is not None

    @property
    def dominant_harmonic(self) -> Optional[float]:
        if self.periodogram:
            return self.periodogram.get("harmonic")
        return None

    @property
    def dominant_period(self) -> Optional[float]:
        if self.periodogram:
            return self.periodogram.get("period_ayahs")
        return None

    @property
    def periodogram_sum(self) -> Optional[float]:
        if self.periodogram:
            return self.periodogram.get("band_power")
        return None

    @property
    def stddev(self) -> float:
        return self.std


@dataclass
class L5Graph:
    """Lexical co-occurrence graph of the surah."""

    nodes: int
    edges: int
    weighted_edges: int
    density: float
    mean_degree: float
    max_degree: int
    max_degree_node: str
    max_strength: float
    min_strength_nonisolate: float
    isolates: int
    lcc_nodes: int
    lcc_ratio: float
    spectral_radius: float
    spectral_radius_iterations: int
    spectral_radius_converged: bool


@dataclass
class L6Abjad:
    """Abjad letter-value layer -- a fixed lookup, tier ``MODEL``."""

    tier: str
    hamza_as_alef: bool
    normalized_name: str
    name_abjad: int
    text_abjad: int
    abjad_per_ayah: float
    abjad_per_letter: float

    @property
    def normalized_name_abjad(self) -> int:
        return self.name_abjad

    @property
    def ayah_abjad(self):
        # per-ayah Abjad not stored in current schema; return empty list for compatibility
        return []


@dataclass
class L7Position:
    """Position of the surah inside the whole-corpus measure."""

    revelation_order: int
    ayah_share: float
    word_share: float
    letter_share: float
    cumulative_ayah_share: float
    rank_by_words: Optional[int]
    rank_by_letters: Optional[int]

    @property
    def cumulative_share(self) -> float:
        return self.cumulative_ayah_share


@dataclass
class L8Multidimensional:
    """Multi-dimensional layer: qiraat, tafsir, asbab al-nuzul.

    This layer is intentionally extensible. In the current implementation
    it holds placeholders so the framework remains computable without external
    exegetical corpora. Populating it requires curated qiraat, tafsir embedding
    and asbab labels.
    """

    tier: str = "ENGINE"
    qiraat_variants_available: int = 7
    qiraat_ayah_entropy_mean: Optional[float] = None
    qiraat_mean_edit_distance: Optional[float] = None
    tafsir_embedding_dim: Optional[int] = None
    tafsir_embedding_mean_norm: Optional[float] = None
    asbab_label: Optional[str] = None
    asbab_category: Optional[str] = None
    notes: str = "Placeholder layer – requires external qiraat/tafsir/asbab corpora"


@dataclass
class Invariants:
    """Checks that make the object a framework rather than loose statistics."""

    word_measure_decomposes: bool
    letter_measure_decomposes: bool
    ayah_word_prob_sums_to_one: bool
    ayah_letter_prob_sums_to_one: bool
    letter_prob_sums_to_one: bool
    type_frequencies_sum_to_tokens: bool
    word_entropy_within_bounds: bool
    letter_entropy_within_bounds: bool
    type_entropy_within_bounds: bool
    normalized_entropies_in_unit_interval: bool
    zipf_exponent_positive: bool
    spectral_radius_within_gershgorin: bool
    spectral_radius_positive_iff_edges: bool
    periodogram_power_bounded: bool
    ayah_count_matches_metadata: bool
    all_passed: bool


@dataclass
class SurahFramework:
    """The complete seven-layer framework ``F_s`` for one surah."""

    schema: str
    surah: int
    name_ar: str
    name_en: str
    name_translated: str
    name_complex: str
    revelation_place: str
    revelation_class: str
    revelation_order: int
    bismillah_pre: bool
    pages: List[int]
    surah_type: str
    themes: List[str]
    ayah_count: int
    canonical_ayah_count: int
    measure: L1Measure
    vocabulary: L2Vocabulary
    letters: L3Letters
    sequence: L4Sequence
    graph: L5Graph
    abjad: L6Abjad
    position: L7Position
    multidimensional: L8Multidimensional
    invariants: Invariants
    tiering: Dict[str, str] = field(default_factory=dict)
    auxiliary_levels: Dict[str, Dict] = field(default_factory=dict)

    def to_dict(self) -> Dict:
        """JSON-serializable view of the whole framework."""
        return asdict(self)

    @property
    def all_invariants_passed(self) -> bool:
        """Convenience mirror of :attr:`Invariants.all_passed`."""
        return self.invariants.all_passed

    @property
    def revelation_location(self) -> str:
        return self.revelation_place

    @property
    def revelation_group(self) -> str:
        return self.revelation_class

    @property
    def revelation_type(self) -> str:
        return self.surah_type

    @property
    def bismillah(self) -> bool:
        return self.bismillah_pre

    @property
    def page_start(self) -> Optional[int]:
        return self.pages[0] if self.pages else None

    @property
    def page_end(self) -> Optional[int]:
        return self.pages[-1] if self.pages else None


# ==========================================================================
# Pure-math helpers
# ==========================================================================
_EPS = 1e-9


def shannon_entropy(counts: Sequence[int], total: Optional[int] = None) -> float:
    """Shannon entropy ``-sum p ln p`` in nats of an integer weighting.

    Args:
        counts: non-negative integer weights (need not sum to ``total``).
        total: the denominator; defaults to ``sum(counts)``.

    Returns:
        Entropy in nats.  ``0.0`` for an empty or single-atom weighting.
    """
    if total is None:
        total = sum(counts)
    if total <= 0:
        return 0.0
    h = 0.0
    for c in counts:
        if c <= 0:
            continue
        p = c / total
        h -= p * math.log(p)
    return h


def normalized_entropy(counts: Sequence[int], support_size: int) -> float:
    """``H / ln(support_size)`` clamped to ``[0, 1]``.

    Args:
        counts: integer weights over the support.
        support_size: ``|support|``; the result is ``0.0`` when ``<= 1``.

    Returns:
        A number in ``[0, 1]``; equals ``1.0`` exactly when the weighting is
        uniform over a support of size ``>= 2``.
    """
    if support_size <= 1:
        return 0.0
    h = shannon_entropy(counts)
    return min(1.0, max(0.0, h / math.log(support_size)))


def zipf_fit(counts: Sequence[int]) -> Tuple[Optional[float], Optional[float], int]:
    """Ordinary least-squares fit of ``log f = a - gamma * log rank``.

    Ranks are ``1..V`` over the types sorted by decreasing frequency, the
    standard Zipf construction.  The fit is only attempted when the type
    inventory has at least three members, so ``gamma`` is ``None`` for the
    degenerate case.

    Args:
        counts: frequencies of every type (zeros are ignored).

    Returns:
        ``(gamma, intercept, points)``.  ``gamma`` and ``intercept`` are
        ``None`` when fewer than three positive frequencies are available;
        ``points`` is the number of ranks actually fitted.
    """
    ordered = sorted((c for c in counts if c > 0), reverse=True)
    n = len(ordered)
    if n < 3:
        return None, None, n
    xs = [math.log(r) for r in range(1, n + 1)]
    ys = [math.log(f) for f in ordered]
    mean_x = sum(xs) / n
    mean_y = sum(ys) / n
    sxx = sum((x - mean_x) ** 2 for x in xs)
    if sxx <= 0.0:
        return None, None, n
    sxy = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys))
    syy = sum((y - mean_y) ** 2 for y in ys)
    # degenerate case: all frequencies equal -> no variation to fit
    if syy <= 1e-15:
        return None, None, n
    slope = sxy / sxx
    return -slope, mean_y - slope * mean_x, n


def periodogram(seq: Sequence[int]) -> Optional[Dict[str, float]]:
    """Discrete periodogram of a centred integer sequence.

    With ``x_i = s_i - mean(s)`` and ``E = sum x_i^2`` the normalised power of
    harmonic ``k`` is

        P_k = |sum_j x_j exp(-2 pi i k j / n)|^2 / (n E)  in [0, 1].

    Args:
        seq: the sequence, of length ``n >= 4``.

    Returns:
        ``None`` when ``n < 4`` or the sequence is constant (``E = 0``);
        otherwise a dict with ``harmonic``, ``cycles_per_ayah``,
        ``period_ayahs``, ``normalized_power`` (the argmax) and
        ``band_power`` (``sum_{k=1..floor(n/2)} P_k``, which lies in
        ``[0.5, 1]``).
    """
    n = len(seq)
    if n < 4:
        return None
    mean = sum(seq) / n
    x = [s - mean for s in seq]
    energy = sum(v * v for v in x)
    if energy <= 1e-12:
        return None

    best_k, best_p = 1, -1.0
    band = 0.0
    for k in range(1, n // 2 + 1):
        angle0 = 2.0 * math.pi * k / n
        re = 0.0
        im = 0.0
        for j, v in enumerate(x):
            a = angle0 * j
            re += v * math.cos(a)
            im += v * math.sin(a)
        p = (re * re + im * im) / (n * energy)
        band += p
        if p > best_p:
            best_k, best_p = k, p
    return {
        "harmonic": float(best_k),
        "cycles_per_ayah": best_k / n,
        "period_ayahs": n / best_k,
        "normalized_power": best_p,
        "band_power": band,
    }


# ==========================================================================
# Text -> numeric streams
# ==========================================================================
@dataclass
class Streams:
    """All raw numeric material a single surah contributes to the layers."""

    token_lists: List[List[str]]        # tau(a) per ayah, ayah order
    letter_strings: List[str]           # n(a) per ayah, ayah order
    word_counts: List[int]              # w(a)
    letter_counts: List[int]            # |n(a)|
    type_counts: Dict[str, int]         # c_t over the whole surah
    letter_totals: Dict[str, int]       # q_c over the whole surah
    word_total: int
    letter_total: int


def streams_for(ayahs: Sequence[Ayah]) -> Streams:
    """Compute every raw stream the seven layers consume.

    Args:
        ayahs: the ayahs of one surah, already in ayah order.

    Returns:
        A :class:`Streams` holding token lists, letter streams and their
        totals, the type inventory, and the alphabet-level counts.
    """
    token_lists: List[List[str]] = []
    letter_strings: List[str] = []
    word_counts: List[int] = []
    letter_counts: List[int] = []
    type_counts: Counter = Counter()
    letter_totals = {c: 0 for c in SIGMA28}

    for ayah in ayahs:
        tokens = [normalize_token(t) for t in ayah.text.split()]
        letters = normalize_to_alphabet(ayah.text)
        token_lists.append(tokens)
        letter_strings.append(letters)
        word_counts.append(len(tokens))
        letter_counts.append(len(letters))
        type_counts.update(tokens)
        for c in letters:
            letter_totals[c] += 1

    return Streams(
        token_lists=token_lists,
        letter_strings=letter_strings,
        word_counts=word_counts,
        letter_counts=letter_counts,
        type_counts=dict(type_counts),
        letter_totals=letter_totals,
        word_total=sum(word_counts),
        letter_total=sum(letter_counts),
    )


# ==========================================================================
# Layer 5 -- lexical co-occurrence graph
# ==========================================================================
def cooccurrence_adjacency(
    token_lists: Sequence[Sequence[str]], types: Sequence[str]
) -> Dict[str, Dict[str, int]]:
    """Build the weighted lexical co-occurrence graph of a surah.

    Vertices are the word types of the surah (isolates included).  An edge
    ``{u, v}`` carries weight ``|{a : u, v in tau(a)}|``, the number of ayahs
    in which both types occur.

    Args:
        token_lists: ``tau(a)`` for every ayah, in ayah order.
        types: every word type of the surah -- the vertex set.

    Returns:
        Symmetric adjacency ``u -> {v -> w}`` with ``w >= 1``.
    """
    adj: Dict[str, Dict[str, int]] = {t: {} for t in types}
    for tokens in token_lists:
        unique = sorted(set(tokens))
        if len(unique) < 2:
            continue
        for i, u in enumerate(unique):
            au = adj[u]
            for v in unique[i + 1:]:
                weight = au.get(v, 0) + 1
                au[v] = weight
                adj[v][u] = weight
    return adj


def spectral_radius(
    adj: Dict[str, Dict[str, int]], *, tol: float = 1e-10, max_iter: int = 400
) -> Tuple[float, int, bool]:
    """Largest eigenvalue of a symmetric non-negative adjacency.

    Power iteration ``x <- A x / ||A x||`` from the uniform positive vector.
    By Perron-Frobenius this converges to the root ``rho`` even for bipartite
    graphs, where ``-rho`` is also an eigenvalue: the sign of ``x`` then flips
    but ``||A x||`` still tends to ``rho``.  Isolated vertices are dropped
    first -- they form a zero block and cannot change the Perron root.

    Args:
        adj: symmetric non-negative adjacency from
            :func:`cooccurrence_adjacency`.
        tol: relative convergence tolerance on ``||A x||``.
        max_iter: hard iteration cap.

    Returns:
        ``(rho, iterations, converged)``; ``rho`` is ``0.0`` with no edges.
    """
    nodes = [u for u, nbrs in adj.items() if nbrs]
    if not nodes:
        return 0.0, 0, True
    index = {u: i for i, u in enumerate(nodes)}
    m = len(nodes)

    x = [1.0 / math.sqrt(m)] * m
    rho = 0.0
    iterations = 0
    converged = False

    for iterations in range(1, max_iter + 1):
        y = [0.0] * m
        for u in nodes:
            i = index[u]
            acc = 0.0
            for v, w in adj[u].items():
                acc += w * x[index[v]]
            y[i] = acc
        norm = math.sqrt(sum(v * v for v in y))
        if norm == 0.0:
            return 0.0, iterations, True
        if abs(norm - rho) <= tol * max(1.0, norm):
            rho = norm
            converged = True
            break
        rho = norm
        x = [v / norm for v in y]

    return rho, iterations, converged


def graph_statistics(
    adj: Dict[str, Dict[str, int]]
) -> Tuple[Dict[str, float], float, int, bool]:
    """Combinatorial and spectral statistics of a co-occurrence graph.

    Args:
        adj: symmetric adjacency including isolates.

    Returns:
        ``(stats, rho, iterations, converged)``.  ``stats`` carries ``nodes,
        edges, weighted_edges, density, mean_degree, max_degree,
        max_degree_node, max_strength, min_strength_nonisolate, isolates,
        lcc_nodes, lcc_ratio``.
    """
    nodes = sorted(adj)
    v = len(nodes)
    edges = sum(len(nbrs) for nbrs in adj.values()) // 2
    weighted_edges = sum(sum(nbrs.values()) for nbrs in adj.values()) // 2

    degree = {u: len(adj[u]) for u in nodes}
    strength = {u: float(sum(adj[u].values())) for u in nodes}
    isolates = sum(1 for u in nodes if degree[u] == 0)

    max_degree = max(degree.values()) if v else 0
    max_degree_node = min(
        (u for u in nodes if degree[u] == max_degree), default=""
    )
    max_strength = max(strength.values()) if v else 0.0
    noniso = [strength[u] for u in nodes if degree[u] > 0]
    min_strength = min(noniso) if noniso else 0.0

    # Largest connected component by iterative DFS.
    seen: set = set()
    lcc = 0
    for start in nodes:
        if start in seen or degree[start] == 0:
            continue
        stack = [start]
        seen.add(start)
        size = 0
        while stack:
            u = stack.pop()
            size += 1
            for w in adj[u]:
                if w not in seen:
                    seen.add(w)
                    stack.append(w)
        lcc = max(lcc, size)

    density = (2.0 * edges) / (v * (v - 1)) if v > 1 else 0.0
    mean_degree = (2.0 * edges) / v if v else 0.0

    rho, iterations, converged = spectral_radius(adj)

    stats = {
        "nodes": v,
        "edges": edges,
        "weighted_edges": weighted_edges,
        "density": density,
        "mean_degree": mean_degree,
        "max_degree": max_degree,
        "max_degree_node": max_degree_node,
        "max_strength": max_strength,
        "min_strength_nonisolate": min_strength,
        "isolates": isolates,
        "lcc_nodes": lcc,
        "lcc_ratio": (lcc / v) if v else 0.0,
    }
    return stats, rho, iterations, converged


# ==========================================================================
# Assembly of F_s
# ==========================================================================
@dataclass
class CorpusTotals:
    """Whole-corpus denominators for layer L7."""

    ayahs: int
    words: int
    letters: int


def _close(a: float, b: float, tol: float = 1e-9) -> bool:
    """Absolute closeness test tolerant of float summation drift."""
    return abs(a - b) <= tol * max(1.0, abs(b))


def _cumulative_ayahs(surah: int, verse_counts: Dict[int, int]) -> int:
    """Number of ayahs in surahs ``1..surah`` inclusive."""
    return sum(verse_counts[s] for s in range(1, surah + 1))


def _build(
    surah: int,
    streams: Streams,
    chapter: dict,
    meta: dict,
    totals: CorpusTotals,
    verse_counts: Dict[int, int],
) -> SurahFramework:
    """Assemble all seven layers and their invariants from precomputed streams.

    Args:
        surah: surah number ``1..114``.
        streams: the raw streams of that surah (see :func:`streams_for`).
        chapter: its ``corpus/chapters.json`` entry.
        meta: its ``SURAH_METADATA`` entry.
        totals: whole-corpus denominators.
        verse_counts: the canonical ``VERSE_COUNTS`` mapping.

    Returns:
        The completed :class:`SurahFramework`.
    """
    word_counts = streams.word_counts
    letter_counts = streams.letter_counts
    n = len(word_counts)
    w_tot = streams.word_total
    l_tot = streams.letter_total

    # ---------------- L1: measure space --------------------------------
    ayah_word_prob = [c / w_tot if w_tot else 0.0 for c in word_counts]
    ayah_letter_prob = [c / l_tot if l_tot else 0.0 for c in letter_counts]
    h_word = shannon_entropy(word_counts, w_tot)
    h_letter_ayah = shannon_entropy(letter_counts, l_tot)
    l1 = L1Measure(
        ayah_count=n,
        word_total=w_tot,
        letter_total=l_tot,
        ayah_word_measure=list(word_counts),
        ayah_letter_measure=list(letter_counts),
        ayah_word_prob=ayah_word_prob,
        ayah_letter_prob=ayah_letter_prob,
        word_entropy_nats=h_word,
        word_entropy_normalized=normalized_entropy(word_counts, n),
        letter_entropy_nats=h_letter_ayah,
        letter_entropy_normalized=normalized_entropy(letter_counts, n),
    )

    # ---------------- L2: vocabulary -----------------------------------
    freqs = list(streams.type_counts.values())
    type_count = len(freqs)
    hapax = sum(1 for f in freqs if f == 1)
    h_type = shannon_entropy(freqs, w_tot)
    gamma, intercept, points = zipf_fit(freqs)
    fof: Counter = Counter()
    for f in freqs:
        fof[str(f)] += 1
    top = sorted(
        streams.type_counts.items(), key=lambda kv: (-kv[1], kv[0])
    )[:10]
    l2 = L2Vocabulary(
        token_count=w_tot,
        type_count=type_count,
        type_token_ratio=(type_count / w_tot) if w_tot else 0.0,
        hapax_count=hapax,
        hapax_ratio=(hapax / type_count) if type_count else 0.0,
        type_entropy_nats=h_type,
        type_entropy_normalized=(h_type / math.log(type_count))
        if type_count > 1
        else 0.0,
        zipf_exponent=gamma,
        zipf_intercept=intercept,
        zipf_points=points,
        type_frequencies=dict(
            sorted(streams.type_counts.items(), key=lambda kv: (-kv[1], kv[0]))
        ),
        frequency_of_frequencies=dict(
            sorted(fof.items(), key=lambda kv: int(kv[0]))
        ),
        top_types=top,
    )

    # ---------------- L3: letter distribution --------------------------
    counts = streams.letter_totals
    probs = {c: (counts[c] / l_tot if l_tot else 0.0) for c in SIGMA28}
    h_ltr = shannon_entropy([counts[c] for c in SIGMA28], l_tot)
    most = max(SIGMA28, key=lambda c: (counts[c], -SIGMA28.index(c)))
    least = min(SIGMA28, key=lambda c: (counts[c], SIGMA28.index(c)))
    l3 = L3Letters(
        alphabet_size=ALPHABET_SIZE,
        counts=dict(counts),
        probabilities=probs,
        entropy_nats=h_ltr,
        entropy_normalized=(h_ltr / math.log(ALPHABET_SIZE))
        if ALPHABET_SIZE > 1
        else 0.0,
        most_frequent=(most, counts[most]),
        least_frequent=(least, counts[least]),
        letters_absent=[c for c in SIGMA28 if counts[c] == 0],
    )

    # ---------------- L4: ayah sequence --------------------------------
    mean = (w_tot / n) if n else 0.0
    variance = (sum((x - mean) ** 2 for x in word_counts) / n) if n else 0.0
    std = math.sqrt(variance)
    l4 = L4Sequence(
        n=n,
        total=w_tot,
        mean=mean,
        variance=variance,
        std=std,
        cv=(std / mean) if mean else 0.0,
        minimum=min(word_counts) if word_counts else 0,
        maximum=max(word_counts) if word_counts else 0,
        periodogram=periodogram(word_counts),
    )

    # ---------------- L5: lexical co-occurrence graph -------------------
    types = sorted(streams.type_counts)
    adj = cooccurrence_adjacency(streams.token_lists, types)
    gstats, rho, iterations, converged = graph_statistics(adj)
    l5 = L5Graph(
        nodes=gstats["nodes"],
        edges=gstats["edges"],
        weighted_edges=gstats["weighted_edges"],
        density=gstats["density"],
        mean_degree=gstats["mean_degree"],
        max_degree=gstats["max_degree"],
        max_degree_node=gstats["max_degree_node"],
        max_strength=gstats["max_strength"],
        min_strength_nonisolate=gstats["min_strength_nonisolate"],
        isolates=gstats["isolates"],
        lcc_nodes=gstats["lcc_nodes"],
        lcc_ratio=gstats["lcc_ratio"],
        spectral_radius=rho,
        spectral_radius_iterations=iterations,
        spectral_radius_converged=converged,
    )

    # ---------------- L6: abjad (tier MODEL) ----------------------------
    raw_name = chapter.get("name_ar") or meta.get("name_ar") or ""
    name_letters = normalize_to_alphabet(raw_name)
    name_abjad = abjad_value(raw_name)
    text_abjad = sum(ABJAD_VALUES[c] * counts[c] for c in SIGMA28)
    l6 = L6Abjad(
        tier=TIER_MODEL,
        hamza_as_alef=HAMZA_AS_ALEF,
        normalized_name=name_letters,
        name_abjad=name_abjad,
        text_abjad=text_abjad,
        abjad_per_ayah=(text_abjad / n) if n else 0.0,
        abjad_per_letter=(text_abjad / l_tot) if l_tot else 0.0,
    )

    # ---------------- L7: position in the corpus ------------------------
    cumulative = _cumulative_ayahs(surah, verse_counts)
    l7 = L7Position(
        revelation_order=int(chapter.get("revelation_order", 0)),
        ayah_share=(n / totals.ayahs) if totals.ayahs else 0.0,
        word_share=(w_tot / totals.words) if totals.words else 0.0,
        letter_share=(l_tot / totals.letters) if totals.letters else 0.0,
        cumulative_ayah_share=(cumulative / totals.ayahs)
        if totals.ayahs
        else 0.0,
        rank_by_words=None,
        rank_by_letters=None,
    )

    # ---------------- Invariants ----------------------------------------
    word_bound = math.log(n) if n > 1 else 0.0
    type_bound = math.log(type_count) if type_count > 1 else 0.0
    inv = Invariants(
        word_measure_decomposes=sum(l1.ayah_word_measure) == w_tot,
        letter_measure_decomposes=sum(l1.ayah_letter_measure) == l_tot,
        ayah_word_prob_sums_to_one=_close(sum(ayah_word_prob), 1.0),
        ayah_letter_prob_sums_to_one=_close(sum(ayah_letter_prob), 1.0),
        letter_prob_sums_to_one=_close(sum(probs.values()), 1.0),
        type_frequencies_sum_to_tokens=sum(freqs) == w_tot,
        word_entropy_within_bounds=(
            -_EPS <= l1.word_entropy_nats <= word_bound + _EPS
        ),
        letter_entropy_within_bounds=(
            -_EPS <= l3.entropy_nats <= math.log(ALPHABET_SIZE) + _EPS
        ),
        type_entropy_within_bounds=(
            -_EPS <= l2.type_entropy_nats <= type_bound + _EPS
        ),
        normalized_entropies_in_unit_interval=all(
            -_EPS <= x <= 1.0 + _EPS
            for x in (
                l1.word_entropy_normalized,
                l1.letter_entropy_normalized,
                l3.entropy_normalized,
                l2.type_entropy_normalized,
            )
        ),
        zipf_exponent_positive=(gamma is None or gamma > 0.0),
        spectral_radius_within_gershgorin=(rho <= l5.max_strength + _EPS),
        spectral_radius_positive_iff_edges=((rho > _EPS) == (l5.edges > 0)),
        periodogram_power_bounded=(
            l4.periodogram is None
            or (
                0.5 - _EPS
                <= l4.periodogram["band_power"]
                <= 1.0 + _EPS
                and -_EPS
                <= l4.periodogram["normalized_power"]
                <= l4.periodogram["band_power"] + _EPS
            )
        ),
        ayah_count_matches_metadata=(n == verse_counts[surah]),
        all_passed=False,
    )
    inv.all_passed = all(
        (
            inv.word_measure_decomposes,
            inv.letter_measure_decomposes,
            inv.ayah_word_prob_sums_to_one,
            inv.ayah_letter_prob_sums_to_one,
            inv.letter_prob_sums_to_one,
            inv.type_frequencies_sum_to_tokens,
            inv.word_entropy_within_bounds,
            inv.letter_entropy_within_bounds,
            inv.type_entropy_within_bounds,
            inv.normalized_entropies_in_unit_interval,
            inv.zipf_exponent_positive,
            inv.spectral_radius_within_gershgorin,
            inv.spectral_radius_positive_iff_edges,
            inv.periodogram_power_bounded,
            inv.ayah_count_matches_metadata,
        )
    )

    return SurahFramework(
        schema=SCHEMA,
        surah=surah,
        name_ar=raw_name,
        name_en=chapter.get("name_en") or meta.get("name_en") or "",
        name_translated=chapter.get("name_translated", ""),
        name_complex=chapter.get("name_complex", ""),
        revelation_place=chapter.get("revelation_place", ""),
        revelation_class=meta.get("revelation", ""),
        revelation_order=l7.revelation_order,
        bismillah_pre=bool(chapter.get("bismillah_pre", True)),
        pages=list(chapter.get("pages", [])),
        surah_type=meta.get("type", ""),
        themes=list(meta.get("themes", [])),
        ayah_count=n,
        canonical_ayah_count=verse_counts[surah],
        measure=l1,
        vocabulary=l2,
        letters=l3,
        sequence=l4,
        graph=l5,
        abjad=l6,
        position=l7,
        multidimensional=L8Multidimensional(),
        auxiliary_levels={
            "L9_syntacticGraph": {"tier": TIER_ENGINE, "status": "placeholder"},
            "L10_intraCorpusLinks": {"tier": TIER_ENGINE, "status": "placeholder"},
            "L11_historicalCodicology": {"tier": TIER_MODEL, "status": "placeholder"},
            "L12_comparativeSemantics": {"tier": TIER_MODEL, "status": "placeholder"},
            "L13_structuralMacro": {"tier": TIER_ENGINE, "status": "placeholder"},
            "L14_semanticFields": {"tier": TIER_ENGINE, "status": "placeholder"},
            "L15_grammaticalIkhtilaf": {"tier": TIER_MODEL, "status": "placeholder"},
            "L16_asbabGraph": {"tier": TIER_ENGINE, "status": "placeholder"},
            "L17_receptionHistory": {"tier": TIER_MODEL, "status": "placeholder"},
            "L18_topologicalData": {"tier": TIER_ENGINE, "status": "placeholder"},
            "L19_usulLogic": {"tier": TIER_MODEL, "status": "placeholder"},
            "L20_metaTafsir": {"tier": TIER_MODEL, "status": "placeholder"},
        },
        invariants=inv,
        tiering={
            "L1_measure": TIER_ENGINE,
            "L2_vocabulary": TIER_ENGINE,
            "L3_letters": TIER_ENGINE,
            "L4_sequence": TIER_ENGINE,
            "L5_graph": TIER_ENGINE,
            "L6_abjad": TIER_MODEL,
            "L7_position": TIER_ENGINE,
            "L8_multidimensional": TIER_ENGINE,
        },
    )


def build_surah_framework(
    surah: int,
    ayahs: Sequence[Ayah],
    *,
    chapter: dict,
    metadata: dict,
    totals: CorpusTotals,
    verse_counts: Dict[int, int],
) -> SurahFramework:
    """Build ``F_s`` for one surah from its ayahs.

    This is the single-surah entry point; it recomputes the raw streams from
    the text and then delegates to the shared assembly routine.

    Args:
        surah: surah number ``1..114``.
        ayahs: that surah's ayahs, in ayah order.
        chapter: its ``corpus/chapters.json`` entry.
        metadata: its ``SURAH_METADATA`` entry.
        totals: whole-corpus denominators for L7.
        verse_counts: canonical ``VERSE_COUNTS`` mapping.

    Returns:
        The completed :class:`SurahFramework`.

    Raises:
        ValueError: if ``ayahs`` is empty.
    """
    if not ayahs:
        raise ValueError(f"surah {surah} has no ayahs")
    return _build(
        surah, streams_for(ayahs), chapter, metadata, totals, verse_counts
    )


def corpus_totals(corpus: Corpus) -> CorpusTotals:
    """Whole-corpus word/letter/ayah totals, computed from the text.

    Args:
        corpus: the loaded corpus.

    Returns:
        :class:`CorpusTotals` whose ``words`` and ``letters`` are what the
        corpus *actually* contains under Definitions 0.2/0.3, which may differ
        from the declared ``TOTAL_WORDS``/``TOTAL_LETTERS`` constants in
        ``quran_metadata.py`` (tokenization and normalization conventions
        differ).  Both figures are reported by the renderer.
    """
    words = 0
    letters = 0
    for ayahs in corpus.by_surah.values():
        for ayah in ayahs:
            words += len(ayah.text.split())
            letters += len(normalize_to_alphabet(ayah.text))
    return CorpusTotals(ayahs=len(corpus.ayahs), words=words, letters=letters)


def build_all_frameworks(
    corpus: Optional[Corpus] = None,
) -> Dict[int, SurahFramework]:
    """Build ``F_s`` for every one of the 114 surahs.

    Streams are computed once per surah and reused, so this is a single pass
    over the corpus rather than 114 independent loads.

    Args:
        corpus: a pre-loaded corpus; loaded from disk when omitted.

    Returns:
        Mapping ``1..114 -> SurahFramework``, in surah order.  The two
        ``position.rank_*`` fields, which need the whole collection, are
        filled in here.

    Raises:
        ValueError: if the corpus does not cover exactly 114 surahs.
    """
    if corpus is None:
        corpus = load_corpus()
    totals = corpus_totals(corpus)

    frameworks: Dict[int, SurahFramework] = {}
    for surah in sorted(corpus.by_surah):
        ayahs = corpus.by_surah[surah]
        frameworks[surah] = _build(
            surah,
            streams_for(ayahs),
            corpus.chapters[surah],
            corpus.metadata[surah],
            totals,
            corpus.verse_counts,
        )

    if sorted(frameworks) != list(range(1, 115)):
        raise ValueError(
            f"expected frameworks for surahs 1..114, got {sorted(frameworks)}"
        )

    by_words = sorted(
        frameworks, key=lambda s: (-frameworks[s].vocabulary.token_count, s)
    )
    for rank, surah in enumerate(by_words, start=1):
        frameworks[surah].position.rank_by_words = rank

    by_letters = sorted(
        frameworks, key=lambda s: (-frameworks[s].measure.letter_total, s)
    )
    for rank, surah in enumerate(by_letters, start=1):
        frameworks[surah].position.rank_by_letters = rank

    return frameworks


def aggregate_report(
    frameworks: Dict[int, SurahFramework]
) -> Dict[str, object]:
    """Corpus-wide identities that only make sense over all 114 frameworks.

    Args:
        frameworks: the full collection from :func:`build_all_frameworks`.

    Returns:
        A dict with the additive totals, the share sums (each must be exactly
        ``1.0``), the invariant pass count, and the range of the scalar
        summaries that the renderer tabulates.
    """
    fws = [frameworks[s] for s in sorted(frameworks)]
    words = sum(f.measure.word_total for f in fws)
    letters = sum(f.measure.letter_total for f in fws)
    ayahs = sum(f.measure.ayah_count for f in fws)
    types = sum(f.vocabulary.type_count for f in fws)

    gammas = [
        f.vocabulary.zipf_exponent
        for f in fws
        if f.vocabulary.zipf_exponent is not None
    ]
    return {
        "surahs": len(fws),
        "ayahs": ayahs,
        "words": words,
        "letters": letters,
        "types_with_multiplicity": types,
        "share_sums": {
            "ayah": sum(f.position.ayah_share for f in fws),
            "word": sum(f.position.word_share for f in fws),
            "letter": sum(f.position.letter_share for f in fws),
        },
        "invariants_passed": sum(1 for f in fws if f.all_invariants_passed),
        "invariants_total": len(fws),
        "zipf": {
            "fitted": len(gammas),
            "min": min(gammas) if gammas else None,
            "max": max(gammas) if gammas else None,
            "mean": (sum(gammas) / len(gammas)) if gammas else None,
        },
        "spectral_radius": {
            "min": min(f.graph.spectral_radius for f in fws),
            "max": max(f.graph.spectral_radius for f in fws),
            "total_edges": sum(f.graph.edges for f in fws),
        },
        "entropy": {
            "word_nats_min": min(f.measure.word_entropy_nats for f in fws),
            "word_nats_max": max(f.measure.word_entropy_nats for f in fws),
            "letter_normalized_min": min(
                f.letters.entropy_normalized for f in fws
            ),
            "letter_normalized_max": max(
                f.letters.entropy_normalized for f in fws
            ),
        },
    }


__all__ = [
    "SCHEMA",
    "CorpusTotals",
    "Streams",
    "SurahFramework",
    "aggregate_report",
    "build_all_frameworks",
    "build_surah_framework",
    "cooccurrence_adjacency",
    "corpus_totals",
    "graph_statistics",
    "normalized_entropy",
    "periodogram",
    "shannon_entropy",
    "spectral_radius",
    "streams_for",
    "zipf_fit",
]


