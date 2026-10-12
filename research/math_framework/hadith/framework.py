#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The seven-layer mathematical framework for a hadith book.

The object built here is ``F_b`` for one book of one collection (e.g. Book 1 of
Sahih al-Bukhari).  Every layer is computed from the stored text and the isnad
chains -- see the layer table in ``__init__``.

The shared statistics (Shannon entropy, Zipf least-squares fit, additive
co-occurrence adjacency, power-iteration spectral radius, graph statistics) are
imported from ``research/math_framework/quran/framework.py`` so the repository has one
implementation of each primitive.
"""

from __future__ import annotations

import math
import sys
from collections import Counter
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

# Make the repository root importable so the shared primitives resolve no
# matter where this package is invoked from.
_ROOT = Path(__file__).resolve().parents[3]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from research.math_framework.quran.alphabet import (  # noqa: E402
    SIGMA28,
    normalize_to_alphabet,
    normalize_token,
)
from research.math_framework.quran.framework import (  # noqa: E402
    cooccurrence_adjacency,
    graph_statistics,
    normalized_entropy,
    shannon_entropy,
    zipf_fit,
)

from .loader import Hadith, HadithCorpus, load_corpus  # noqa: E402

TIER_ENGINE = "ENGINE"  # fixed rule applied to the stored text
TIER_MODEL = "MODEL"    # conventional lookup / interpretive reading

SCHEMA = "math_framework.hadith/1.0"

#: Canonical Quran verse count, for the coverage denominator in layer H6.
TOTAL_QURAN_VERSES = 6236

_EPS = 1e-9


def _close(a: float, b: float, tol: float = 1e-9) -> bool:
    """Absolute closeness test tolerant of float summation drift."""
    return abs(a - b) <= tol * max(1.0, abs(b))


# ==========================================================================
# Layer dataclasses
# ==========================================================================
@dataclass
class H1Measure:
    """Measure space on the hadith set of the book."""

    tier: str
    hadith_count: int
    word_counts: List[int]
    letter_counts: List[int]
    word_total: int
    letter_total: int
    word_mean: float
    word_stddev: float
    word_entropy_nats: float
    word_entropy_normalized: float
    letter_mean: float


@dataclass
class H2Vocabulary:
    """Vocabulary space of the book under :func:`normalize_token`."""

    tier: str
    type_count: int
    token_count: int
    hapax_count: int
    type_entropy_nats: float
    type_entropy_normalized: float
    type_token_ratio: float
    zipf_exponent: Optional[float]
    zipf_intercept: Optional[float]
    zipf_points: int


@dataclass
class H3Letters:
    """Letter distribution over the 28-letter alphabet."""

    tier: str
    counts: Dict[str, int]
    total: int
    frequencies: Dict[str, float]
    entropy_nats: float
    entropy_normalized: float


@dataclass
class H4Isnad:
    """Transmission-chain layer: chain lengths and the narrator graph."""

    tier: str
    chain_count: int
    chain_lengths: List[int]
    chain_length_hist: Dict[int, int]
    mean_chain_length: float
    max_chain_length: int
    truncated_chains: int          # chains with 0 narrators
    chain_entropy_nats: float
    chain_entropy_normalized: float
    narrator_nodes: int
    narrator_edges: int
    narrator_density: float
    narrator_lcc_ratio: float
    narrator_spectral_radius: float
    parse_quality: float           # fraction of chain links with a usable name


@dataclass
class H5Collection:
    """Collection / book provenance of the book."""

    tier: str
    collection: str
    book: int
    hadith_count: int
    grade_counts: Dict[str, int]


@dataclass
class H6VerseLink:
    """Bipartite hadith<->verse relation and the induced verse co-reference."""

    tier: str
    linked_hadith_count: int
    distinct_verse_count: int
    verse_coverage: float          # distinct_verse_count / 6236
    verse_coref_edges: int
    verse_coref_lcc_ratio: float
    verse_coref_nodes: int


@dataclass
class H7Position:
    """Position of the book inside the whole hadith measure."""

    tier: str
    hadith_share: float
    word_share: float
    letter_share: float
    rank_by_words: Optional[int] = None
    rank_by_letters: Optional[int] = None


@dataclass
class Invariants:
    """Checks that make the object a framework rather than loose statistics."""

    word_measure_decomposes: bool
    letter_measure_decomposes: bool
    type_frequencies_sum_to_tokens: bool
    word_entropy_within_bounds: bool
    type_entropy_within_bounds: bool
    letter_entropy_within_bounds: bool
    normalized_entropies_in_unit_interval: bool
    zipf_exponent_nonnegative: bool
    chain_entropy_within_bounds: bool
    spectral_radius_within_gershgorin: bool
    spectral_radius_positive_iff_edges: bool
    all_passed: bool


@dataclass
class HadithBookFramework:
    """The complete framework ``F_b`` for one (collection, book)."""

    schema: str
    book_key: str
    collection: str
    book: int
    measure: H1Measure
    vocabulary: H2Vocabulary
    letters: H3Letters
    isnad: H4Isnad
    provenance: H5Collection
    verse_link: H6VerseLink
    position: H7Position
    invariants: Invariants
    tiering: Dict[str, str] = field(default_factory=dict)

    def to_dict(self) -> Dict:
        """JSON-serializable view of the whole framework."""
        return asdict(self)

    @property
    def all_invariants_passed(self) -> bool:
        return self.invariants.all_passed


# ==========================================================================
# Streams
# ==========================================================================
@dataclass
class HadithStreams:
    """Raw numeric material a book contributes to the layers."""

    token_lists: List[List[str]]
    word_counts: List[int]
    letter_counts: List[int]
    type_counts: Dict[str, int]
    letter_totals: Dict[str, int]
    word_total: int
    letter_total: int
    chain_token_lists: List[List[str]]       # non-empty narrator chains only
    verse_lists: List[List[str]]             # verse co-reference groups
    chain_links: int
    chain_links_parsed: int


def streams_for(hadiths: Sequence[Hadith]) -> HadithStreams:
    """Compute every raw stream the layers consume for one book.

    Args:
        hadiths: the hadiths of one (collection, book).

    Returns:
        A :class:`HadithStreams` holding token/letter streams, type inventory,
        narrator chains and verse groups.
    """
    token_lists: List[List[str]] = []
    word_counts: List[int] = []
    letter_counts: List[int] = []
    type_counts: Counter = Counter()
    letter_totals = {c: 0 for c in SIGMA28}
    chain_token_lists: List[List[str]] = []
    verse_lists: List[List[str]] = []
    chain_links = 0
    chain_links_parsed = 0

    for h in hadiths:
        tokens = [normalize_token(t) for t in h.text.split()]
        letters = normalize_to_alphabet(h.text)
        token_lists.append(tokens)
        word_counts.append(len(tokens))
        letter_counts.append(len(letters))
        type_counts.update(tokens)
        for c in letters:
            letter_totals[c] += 1

        names = [n.clean for n in h.chain if n.clean]
        chain_links += len(h.chain)
        chain_links_parsed += len(names)
        if len(names) >= 2:
            chain_token_lists.append(names)

        if h.verses:
            verse_lists.append(list(h.verses))

    return HadithStreams(
        token_lists=token_lists,
        word_counts=word_counts,
        letter_counts=letter_counts,
        type_counts=dict(type_counts),
        letter_totals=letter_totals,
        word_total=sum(word_counts),
        letter_total=sum(letter_counts),
        chain_token_lists=chain_token_lists,
        verse_lists=verse_lists,
        chain_links=chain_links,
        chain_links_parsed=chain_links_parsed,
    )


# ==========================================================================
# Assembly
# ==========================================================================
def book_key(collection: str, book: int) -> str:
    """Stable string key for a (collection, book) pair."""
    slug = collection.replace("sahih_", "")
    return f"{slug}_book_{book:03d}"


def _build(
    collection: str,
    book: int,
    hadiths: Sequence[Hadith],
    streams: HadithStreams,
    totals: Dict[str, float],
    verse_counts_ok: bool = True,
) -> HadithBookFramework:
    """Assemble ``F_b`` from precomputed streams and whole-corpus totals."""
    n = len(hadiths)

    # ---------------- H1 measure ----------------
    wc = streams.word_counts
    lc = streams.letter_counts
    mean_w = streams.word_total / n if n else 0.0
    var_w = (sum((w - mean_w) ** 2 for w in wc) / n) if n else 0.0
    measure = H1Measure(
        tier=TIER_ENGINE,
        hadith_count=n,
        word_counts=wc,
        letter_counts=lc,
        word_total=streams.word_total,
        letter_total=streams.letter_total,
        word_mean=mean_w,
        word_stddev=math.sqrt(var_w),
        word_entropy_nats=shannon_entropy(list(Counter(wc).values())),
        word_entropy_normalized=normalized_entropy(
            list(Counter(wc).values()), len(set(wc))
        ),
        letter_mean=(streams.letter_total / n) if n else 0.0,
    )

    # ---------------- H2 vocabulary ----------------
    counts = list(streams.type_counts.values())
    gamma, intercept, points = zipf_fit(counts)
    vocab = H2Vocabulary(
        tier=TIER_ENGINE,
        type_count=len(counts),
        token_count=sum(counts),
        hapax_count=sum(1 for c in counts if c == 1),
        type_entropy_nats=shannon_entropy(counts),
        type_entropy_normalized=normalized_entropy(counts, len(counts)),
        type_token_ratio=(len(counts) / sum(counts)) if counts else 0.0,
        zipf_exponent=gamma,
        zipf_intercept=intercept,
        zipf_points=points,
    )

    # ---------------- H3 letters ----------------
    letter_counts_all = [streams.letter_totals[c] for c in SIGMA28]
    ltotal = sum(letter_counts_all)
    letters = H3Letters(
        tier=TIER_ENGINE,
        counts=dict(streams.letter_totals),
        total=ltotal,
        frequencies=(
            {c: (streams.letter_totals[c] / ltotal) for c in SIGMA28}
            if ltotal
            else {c: 0.0 for c in SIGMA28}
        ),
        entropy_nats=shannon_entropy(letter_counts_all),
        entropy_normalized=normalized_entropy(letter_counts_all, len(SIGMA28)),
    )

    # ---------------- H4 isnad ----------------
    lengths = [h.chain_length for h in hadiths]
    hist = dict(Counter(lengths))
    narr_adj = cooccurrence_adjacency(
        streams.chain_token_lists,
        sorted({nm for chain in streams.chain_token_lists for nm in chain}),
    )
    nstats, nrho, _, _ = graph_statistics(narr_adj)
    isnad = H4Isnad(
        tier=TIER_ENGINE,
        chain_count=n,
        chain_lengths=lengths,
        chain_length_hist=hist,
        mean_chain_length=(sum(lengths) / n) if n else 0.0,
        max_chain_length=max(lengths) if lengths else 0,
        truncated_chains=sum(1 for x in lengths if x == 0),
        chain_entropy_nats=shannon_entropy(list(hist.values())),
        chain_entropy_normalized=normalized_entropy(list(hist.values()), len(hist)),
        narrator_nodes=nstats["nodes"],
        narrator_edges=nstats["edges"],
        narrator_density=nstats["density"],
        narrator_lcc_ratio=nstats["lcc_ratio"],
        narrator_spectral_radius=nrho,
        parse_quality=(streams.chain_links_parsed / streams.chain_links)
        if streams.chain_links
        else 0.0,
    )

    # ---------------- H5 collection ----------------
    provenance = H5Collection(
        tier=TIER_ENGINE,
        collection=collection,
        book=book,
        hadith_count=n,
        grade_counts=dict(Counter(h.grade for h in hadiths)),
    )

    # ---------------- H6 verse link ----------------
    distinct_verses = {v for h in hadiths for v in h.verses}
    v_adj = cooccurrence_adjacency(
        streams.verse_lists,
        sorted({v for grp in streams.verse_lists for v in grp}),
    )
    vstats, _, _, _ = graph_statistics(v_adj)
    verse_link = H6VerseLink(
        tier=TIER_ENGINE,
        linked_hadith_count=sum(1 for h in hadiths if h.verses),
        distinct_verse_count=len(distinct_verses),
        verse_coverage=(len(distinct_verses) / TOTAL_QURAN_VERSES) if verse_counts_ok else 0.0,
        verse_coref_edges=vstats["edges"],
        verse_coref_lcc_ratio=vstats["lcc_ratio"],
        verse_coref_nodes=vstats["nodes"],
    )

    # ---------------- H7 position ----------------
    position = H7Position(
        tier=TIER_ENGINE,
        hadith_share=(n / totals["hadiths"]) if totals["hadiths"] else 0.0,
        word_share=(streams.word_total / totals["words"]) if totals["words"] else 0.0,
        letter_share=(streams.letter_total / totals["letters"]) if totals["letters"] else 0.0,
    )

    # ---------------- invariants ----------------
    gershgorin = max(
        (sum(abs(w) for w in nbrs.values()) for nbrs in narr_adj.values()),
        default=0.0,
    )
    inv = Invariants(
        word_measure_decomposes=_close(sum(wc), streams.word_total),
        letter_measure_decomposes=_close(sum(lc), streams.letter_total),
        type_frequencies_sum_to_tokens=(sum(counts) == vocab.token_count),
        word_entropy_within_bounds=(
            0.0 <= measure.word_entropy_nats <= math.log(max(1, measure.hadith_count))
            + _EPS
        ),
        type_entropy_within_bounds=(
            0.0 <= vocab.type_entropy_nats <= math.log(max(1, vocab.type_count)) + _EPS
        ),
        letter_entropy_within_bounds=(
            0.0 <= letters.entropy_nats <= math.log(len(SIGMA28)) + _EPS
        ),
        normalized_entropies_in_unit_interval=all(
            -_EPS <= x <= 1.0 + _EPS
            for x in (measure.word_entropy_normalized,
                      vocab.type_entropy_normalized,
                      letters.entropy_normalized,
                      isnad.chain_entropy_normalized)
        ),
        zipf_exponent_nonnegative=(gamma is None or gamma >= -_EPS),
        chain_entropy_within_bounds=(
            0.0 <= isnad.chain_entropy_nats
            <= math.log(max(1, len(hist))) + _EPS
        ),
        spectral_radius_within_gershgorin=(nrho <= gershgorin + _EPS),
        spectral_radius_positive_iff_edges=(
            (nrho > 0.0) == (nstats["edges"] > 0)
        ),
        all_passed=False,
    )
    inv.all_passed = all(
        v for k, v in asdict(inv).items() if k != "all_passed"
    )

    return HadithBookFramework(
        schema=SCHEMA,
        book_key=book_key(collection, book),
        collection=collection,
        book=book,
        measure=measure,
        vocabulary=vocab,
        letters=letters,
        isnad=isnad,
        provenance=provenance,
        verse_link=verse_link,
        position=position,
        invariants=inv,
        tiering={
            "H1_measure": TIER_ENGINE,
            "H2_vocabulary": TIER_ENGINE,
            "H3_letters": TIER_ENGINE,
            "H4_isnad": TIER_ENGINE,
            "H5_collection": TIER_ENGINE,
            "H6_verse_link": TIER_ENGINE,
            "H7_position": TIER_ENGINE,
        },
    )


def corpus_totals(corpus: HadithCorpus) -> Dict[str, float]:
    """Whole-corpus hadith/word/letter totals, computed from the text."""
    words = 0
    letters = 0
    for h in corpus.hadiths:
        words += len(h.text.split())
        letters += len(normalize_to_alphabet(h.text))
    return {"hadiths": len(corpus.hadiths), "words": words, "letters": letters}


def build_all_frameworks(
    corpus: Optional[HadithCorpus] = None,
) -> Dict[str, HadithBookFramework]:
    """Build ``F_b`` for every (collection, book) in the corpus.

    Args:
        corpus: a pre-loaded corpus; loaded from disk when omitted.

    Returns:
        Mapping ``book_key -> HadithBookFramework``.  The two
        ``position.rank_*`` fields, which need the whole collection, are filled
        in here.
    """
    if corpus is None:
        corpus = load_corpus()
    totals = corpus_totals(corpus)

    frameworks: Dict[str, HadithBookFramework] = {}
    for (collection, book), hadiths in sorted(corpus.by_book.items()):
        streams = streams_for(hadiths)
        frameworks[book_key(collection, book)] = _build(
            collection, book, hadiths, streams, totals
        )

    by_words = sorted(
        frameworks, key=lambda k: (-frameworks[k].measure.word_total, k)
    )
    for rank, key in enumerate(by_words, start=1):
        frameworks[key].position.rank_by_words = rank
    by_letters = sorted(
        frameworks, key=lambda k: (-frameworks[k].measure.letter_total, k)
    )
    for rank, key in enumerate(by_letters, start=1):
        frameworks[key].position.rank_by_letters = rank

    return frameworks


def aggregate_report(
    frameworks: Dict[str, HadithBookFramework]
) -> Dict[str, object]:
    """Corpus-wide identities that only make sense over all books."""
    fws = [frameworks[k] for k in sorted(frameworks)]
    gammas = [
        f.vocabulary.zipf_exponent for f in fws
        if f.vocabulary.zipf_exponent is not None
    ]
    return {
        "books": len(fws),
        "hadiths": sum(f.measure.hadith_count for f in fws),
        "words": sum(f.measure.word_total for f in fws),
        "letters": sum(f.measure.letter_total for f in fws),
        "share_sums": {
            "hadith": sum(f.position.hadith_share for f in fws),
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
            "min": min(f.isnad.narrator_spectral_radius for f in fws),
            "max": max(f.isnad.narrator_spectral_radius for f in fws),
            "total_narrator_edges": sum(f.isnad.narrator_edges for f in fws),
        },
        "isnad": {
            "mean_chain_length": (
                sum(f.isnad.mean_chain_length * f.measure.hadith_count for f in fws)
                / max(1, sum(f.measure.hadith_count for f in fws))
            ),
            "truncated_chains": sum(f.isnad.truncated_chains for f in fws),
            "parse_quality_mean": (
                sum(f.isnad.parse_quality * f.isnad.chain_count for f in fws)
                / max(1, sum(f.isnad.chain_count for f in fws))
            ),
        },
    }
