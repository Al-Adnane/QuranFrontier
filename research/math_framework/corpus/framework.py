#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The seven-layer mathematical framework for one surah of the multi-layer corpus.

This is the *annotation* framework: where ``research/math_framework/quran`` works from
the raw ayah text, this framework works from the corpus annotation layers --
the morphological word list, the root inventory, the semantic-field tags, the
20 verse clusters, and the documented qiraat variants.  The two are
complementary, not duplicates.

Layers
======
======  ==========================================================
Layer   Object
======  ==========================================================
C1      Word measure: the word-count and letter-count measures of
        the surah, and the entropy of the per-verse word-count
        distribution.
C2      Root layer: root inventory, hapax roots, root entropy and
        Zipf exponent, and the root co-occurrence graph within a
        verse (density, largest component, spectral radius).
C3      Morphology: word-class and verb-form distributions, and the
        definite-article rate.
C4      Semantic-field layer: the field distribution, its entropy,
        and the tagged-word coverage.
C5      Verse-cluster layer: the topical-cluster distribution of the
        surah's verses and its entropy.
C6      Qiraat layer: the count of verses carrying a documented
        recitation variant.
C7      Position of the surah inside the whole-corpus measures.
======  ==========================================================

The shared statistics are imported from ``research/math_framework/quran/framework.py``.
Everything is tiered ``ENGINE`` (fixed rule applied to the stored annotations).
"""

from __future__ import annotations

import math
import sys
from collections import Counter
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

_ROOT = Path(__file__).resolve().parents[3]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from research.math_framework.quran.alphabet import (  # noqa: E402
    SIGMA28,
    normalize_to_alphabet,
)
from research.math_framework.quran.framework import (  # noqa: E402
    cooccurrence_adjacency,
    graph_statistics,
    normalized_entropy,
    shannon_entropy,
    zipf_fit,
)

from .loader import CorpusLayers, Word  # noqa: E402

TIER_ENGINE = "ENGINE"
SCHEMA = "math_framework.corpus/1.0"
_EPS = 1e-9


def _close(a: float, b: float, tol: float = 1e-9) -> bool:
    return abs(a - b) <= tol * max(1.0, abs(b))


# ==========================================================================
# Layer dataclasses
# ==========================================================================
@dataclass
class C1WordMeasure:
    tier: str
    word_count: int
    letter_total: int
    mean_word_length: float
    verse_count: int
    verse_word_counts: List[int]
    verse_word_mean: float
    verse_word_stddev: float
    verse_word_entropy_nats: float
    verse_word_entropy_normalized: float


@dataclass
class C2Roots:
    tier: str
    root_type_count: int
    hapax_roots: int
    root_entropy_nats: float
    root_entropy_normalized: float
    zipf_exponent: Optional[float]
    zipf_points: int
    graph_nodes: int
    graph_edges: int
    graph_density: float
    graph_lcc_ratio: float
    graph_spectral_radius: float


@dataclass
class C3Morphology:
    tier: str
    word_class_counts: Dict[str, int]
    form_counts: Dict[int, int]
    definite_article_rate: float
    rootless_token_count: int


@dataclass
class C4SemanticFields:
    tier: str
    field_counts: Dict[str, int]
    distinct_fields: int
    field_entropy_nats: float
    field_entropy_normalized: float
    tagged_word_coverage: float


@dataclass
class C5VerseClusters:
    tier: str
    cluster_counts: Dict[int, int]
    distinct_clusters: int
    cluster_entropy_nats: float
    cluster_entropy_normalized: float
    dominant_cluster: Optional[int]


@dataclass
class C6Qiraat:
    tier: str
    variant_verse_count: int
    variant_verse_rate: float


@dataclass
class C7Position:
    tier: str
    word_share: float
    root_share: float
    rank_by_words: Optional[int] = None
    rank_by_roots: Optional[int] = None


@dataclass
class Invariants:
    word_measure_decomposes: bool
    verse_measure_decomposes: bool
    root_frequencies_sum_to_rooted_tokens: bool
    root_entropy_within_bounds: bool
    field_entropy_within_bounds: bool
    cluster_entropy_within_bounds: bool
    normalized_entropies_in_unit_interval: bool
    zipf_exponent_nonnegative: bool
    spectral_radius_within_gershgorin: bool
    spectral_radius_positive_iff_edges: bool
    all_passed: bool


@dataclass
class CorpusFramework:
    """The complete seven-layer framework ``F_s`` for one surah (annotation)."""

    schema: str
    surah: int
    name_ar: str
    name_en: str
    name_translated: str
    revelation_place: str
    measure: C1WordMeasure
    roots: C2Roots
    morphology: C3Morphology
    semantic_fields: C4SemanticFields
    clusters: C5VerseClusters
    qiraat: C6Qiraat
    position: C7Position
    invariants: Invariants
    tiering: Dict[str, str] = field(default_factory=dict)

    def to_dict(self) -> Dict:
        return asdict(self)

    @property
    def all_invariants_passed(self) -> bool:
        return self.invariants.all_passed


# ==========================================================================
# Streams
# ==========================================================================
@dataclass
class CorpusStreams:
    word_counts: List[int]             # letters per word
    verse_word_counts: List[int]       # words per verse, verse order
    root_counts: Dict[str, int]
    root_token_total: int
    root_token_lists: List[List[str]]  # roots per verse (for the graph)
    letter_totals: Dict[str, int]
    letter_total: int


def streams_for(words: Sequence[Word], verse_order: Sequence[str]) -> CorpusStreams:
    """Compute the raw streams a surah contributes to the layers.

    Args:
        words: the annotated words of the surah.
        verse_order: the surah's verse keys in canonical order.

    Returns:
        A :class:`CorpusStreams`.
    """
    letter_counts: List[int] = []
    letter_totals = {c: 0 for c in SIGMA28}
    root_counts: Counter = Counter()
    root_token_total = 0

    by_verse: Dict[str, List[str]] = {vk: [] for vk in verse_order}
    for w in words:
        letters = normalize_to_alphabet(w.text)
        letter_counts.append(len(letters))
        for c in letters:
            letter_totals[c] += 1
        if w.root:
            root_counts[w.root] += 1
            root_token_total += 1
            if w.verse_key in by_verse:
                by_verse[w.verse_key].append(w.root)
        else:
            if w.verse_key in by_verse:
                by_verse[w.verse_key].append("")

    root_token_lists = [sorted({r for r in by_verse[vk] if r}) for vk in verse_order]
    verse_word_counts = [len(by_verse[vk]) for vk in verse_order]

    return CorpusStreams(
        word_counts=letter_counts,
        verse_word_counts=verse_word_counts,
        root_counts=dict(root_counts),
        root_token_total=root_token_total,
        root_token_lists=root_token_lists,
        letter_totals=letter_totals,
        letter_total=sum(letter_counts),
    )


# ==========================================================================
# Assembly
# ==========================================================================
def _build(
    surah: int,
    words: Sequence[Word],
    verse_order: Sequence[str],
    chapter: dict,
    cluster_ids: Sequence[int],
    variant_count: int,
    streams: CorpusStreams,
    totals: Dict[str, float],
) -> CorpusFramework:
    n = len(words)

    # ---------------- C1 word measure ----------------
    vwc = streams.verse_word_counts
    mean_v = (sum(vwc) / len(vwc)) if vwc else 0.0
    var_v = (sum((x - mean_v) ** 2 for x in vwc) / len(vwc)) if vwc else 0.0
    measure = C1WordMeasure(
        tier=TIER_ENGINE,
        word_count=n,
        letter_total=streams.letter_total,
        mean_word_length=(streams.letter_total / n) if n else 0.0,
        verse_count=len(verse_order),
        verse_word_counts=vwc,
        verse_word_mean=mean_v,
        verse_word_stddev=math.sqrt(var_v),
        verse_word_entropy_nats=shannon_entropy(list(Counter(vwc).values())),
        verse_word_entropy_normalized=normalized_entropy(
            list(Counter(vwc).values()), len(set(vwc))
        ),
    )

    # ---------------- C2 roots ----------------
    rc = list(streams.root_counts.values())
    gamma, _, points = zipf_fit(rc)
    adj = cooccurrence_adjacency(
        streams.root_token_lists,
        sorted({r for grp in streams.root_token_lists for r in grp}),
    )
    gstats, rho, _, _ = graph_statistics(adj)
    roots = C2Roots(
        tier=TIER_ENGINE,
        root_type_count=len(rc),
        hapax_roots=sum(1 for c in rc if c == 1),
        root_entropy_nats=shannon_entropy(rc),
        root_entropy_normalized=normalized_entropy(rc, len(rc)),
        zipf_exponent=gamma,
        zipf_points=points,
        graph_nodes=gstats["nodes"],
        graph_edges=gstats["edges"],
        graph_density=gstats["density"],
        graph_lcc_ratio=gstats["lcc_ratio"],
        graph_spectral_radius=rho,
    )

    # ---------------- C3 morphology ----------------
    class_counts = Counter(w.word_class for w in words if w.word_class)
    form_counts = Counter(w.form for w in words if w.form)
    morph = C3Morphology(
        tier=TIER_ENGINE,
        word_class_counts=dict(class_counts),
        form_counts={int(k): int(v) for k, v in form_counts.items()},
        definite_article_rate=(sum(1 for w in words if w.definite_article) / n)
        if n else 0.0,
        rootless_token_count=sum(1 for w in words if not w.root),
    )

    # ---------------- C4 semantic fields ----------------
    field_counts: Counter = Counter()
    tagged = 0
    for w in words:
        if w.semantic_fields:
            tagged += 1
            field_counts.update(w.semantic_fields)
    fcounts = list(field_counts.values())
    sem = C4SemanticFields(
        tier=TIER_ENGINE,
        field_counts=dict(field_counts),
        distinct_fields=len(field_counts),
        field_entropy_nats=shannon_entropy(fcounts),
        field_entropy_normalized=normalized_entropy(fcounts, len(fcounts)),
        tagged_word_coverage=(tagged / n) if n else 0.0,
    )

    # ---------------- C5 verse clusters ----------------
    cl_counts = Counter(cluster_ids)
    clvals = list(cl_counts.values())
    dominant = max(cl_counts, key=lambda k: (cl_counts[k], -k)) if cl_counts else None
    clusters = C5VerseClusters(
        tier=TIER_ENGINE,
        cluster_counts={int(k): int(v) for k, v in cl_counts.items()},
        distinct_clusters=len(cl_counts),
        cluster_entropy_nats=shannon_entropy(clvals),
        cluster_entropy_normalized=normalized_entropy(clvals, len(cl_counts)),
        dominant_cluster=dominant,
    )

    # ---------------- C6 qiraat ----------------
    qiraat = C6Qiraat(
        tier=TIER_ENGINE,
        variant_verse_count=variant_count,
        variant_verse_rate=(variant_count / len(verse_order)) if verse_order else 0.0,
    )

    # ---------------- C7 position ----------------
    position = C7Position(
        tier=TIER_ENGINE,
        word_share=(n / totals["words"]) if totals["words"] else 0.0,
        root_share=(streams.root_token_total / totals["root_tokens"])
        if totals["root_tokens"] else 0.0,
    )

    # ---------------- invariants ----------------
    gershgorin = max(
        (sum(abs(w) for w in nbrs.values()) for nbrs in adj.values()),
        default=0.0,
    )
    inv = Invariants(
        word_measure_decomposes=_close(sum(streams.word_counts), streams.letter_total),
        verse_measure_decomposes=_close(sum(vwc), n),
        root_frequencies_sum_to_rooted_tokens=(
            sum(rc) == streams.root_token_total
        ),
        root_entropy_within_bounds=(
            0.0 <= roots.root_entropy_nats <= math.log(max(1, roots.root_type_count)) + _EPS
        ),
        field_entropy_within_bounds=(
            0.0 <= sem.field_entropy_nats <= math.log(max(1, sem.distinct_fields)) + _EPS
        ),
        cluster_entropy_within_bounds=(
            0.0 <= clusters.cluster_entropy_nats
            <= math.log(max(1, clusters.distinct_clusters)) + _EPS
        ),
        normalized_entropies_in_unit_interval=all(
            -_EPS <= x <= 1.0 + _EPS
            for x in (measure.verse_word_entropy_normalized,
                      roots.root_entropy_normalized,
                      sem.field_entropy_normalized,
                      clusters.cluster_entropy_normalized)
        ),
        zipf_exponent_nonnegative=(gamma is None or gamma >= -_EPS),
        spectral_radius_within_gershgorin=(rho <= gershgorin + _EPS),
        spectral_radius_positive_iff_edges=((rho > 0.0) == (gstats["edges"] > 0)),
        all_passed=False,
    )
    inv.all_passed = all(v for k, v in asdict(inv).items() if k != "all_passed")

    return CorpusFramework(
        schema=SCHEMA,
        surah=surah,
        name_ar=str(chapter.get("name_ar", "")),
        name_en=str(chapter.get("name_en", "")),
        name_translated=str(chapter.get("translated_name", chapter.get("name_en", ""))),
        revelation_place=str(chapter.get("revelation_place", "")),
        measure=measure,
        roots=roots,
        morphology=morph,
        semantic_fields=sem,
        clusters=clusters,
        qiraat=qiraat,
        position=position,
        invariants=inv,
        tiering={
            "C1_word_measure": TIER_ENGINE,
            "C2_roots": TIER_ENGINE,
            "C3_morphology": TIER_ENGINE,
            "C4_semantic_fields": TIER_ENGINE,
            "C5_verse_clusters": TIER_ENGINE,
            "C6_qiraat": TIER_ENGINE,
            "C7_position": TIER_ENGINE,
        },
    )


def corpus_totals(layers: CorpusLayers) -> Dict[str, float]:
    """Whole-corpus word and rooted-token totals, computed from the layer."""
    return {
        "words": len(layers.words),
        "root_tokens": sum(1 for w in layers.words if w.root),
    }


def _verse_order(layers: CorpusLayers, surah: int) -> List[str]:
    """The surah's verse keys in canonical (numeric) order."""
    keys = [vk for vk, v in layers.verses.items()
            if int(v.get("surah_number", 0) or 0) == surah]
    keys.sort(key=lambda vk: int(vk.split(":")[1]))
    return keys


def build_all_frameworks(
    layers: Optional[CorpusLayers] = None,
) -> Dict[int, CorpusFramework]:
    """Build ``F_s`` for every one of the 114 surahs."""
    if layers is None:
        from .loader import load_layers as _load
        layers = _load()
    totals = corpus_totals(layers)

    frameworks: Dict[int, CorpusFramework] = {}
    for surah in sorted(layers.by_surah):
        words = layers.by_surah[surah]
        verse_order = _verse_order(layers, surah)
        cluster_ids = [layers.cluster_of.get(vk, -1) for vk in verse_order]
        cluster_ids = [c for c in cluster_ids if c >= 0]
        frameworks[surah] = _build(
            surah,
            words,
            verse_order,
            layers.chapters[surah],
            cluster_ids,
            layers.variant_verses_by_surah.get(surah, 0),
            streams_for(words, verse_order),
            totals,
        )

    if sorted(frameworks) != list(range(1, 115)):
        raise ValueError(f"expected frameworks for 1..114, got {sorted(frameworks)}")

    by_words = sorted(frameworks, key=lambda s: (-frameworks[s].measure.word_count, s))
    for rank, s in enumerate(by_words, start=1):
        frameworks[s].position.rank_by_words = rank
    by_roots = sorted(
        frameworks, key=lambda s: (-frameworks[s].roots.root_type_count, s)
    )
    for rank, s in enumerate(by_roots, start=1):
        frameworks[s].position.rank_by_roots = rank

    return frameworks


def aggregate_report(frameworks: Dict[int, CorpusFramework]) -> Dict[str, object]:
    """Corpus-wide identities that only make sense over all 114 frameworks."""
    fws = [frameworks[s] for s in sorted(frameworks)]
    gammas = [f.roots.zipf_exponent for f in fws if f.roots.zipf_exponent is not None]
    field_totals: Counter = Counter()
    for f in fws:
        field_totals.update(f.semantic_fields.field_counts)
    return {
        "surahs": len(fws),
        "words": sum(f.measure.word_count for f in fws),
        "letters": sum(f.measure.letter_total for f in fws),
        "root_types_with_multiplicity": sum(f.roots.root_type_count for f in fws),
        "share_sums": {
            "word": sum(f.position.word_share for f in fws),
            "root": sum(f.position.root_share for f in fws),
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
            "min": min(f.roots.graph_spectral_radius for f in fws),
            "max": max(f.roots.graph_spectral_radius for f in fws),
            "total_root_edges": sum(f.roots.graph_edges for f in fws),
        },
        "semantic_fields": {
            "distinct_across_corpus": len(field_totals),
            "top": field_totals.most_common(10),
        },
        "qiraat": {
            "variant_verses": sum(f.qiraat.variant_verse_count for f in fws),
        },
    }
