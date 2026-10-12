#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Mathematical framework for the hadith corpus.

Converts the hadith collection held in ``hadith/corpus/normalized_hadith.json``
(15,152 authenticated hadiths from Sahih al-Bukhari and Sahih Muslim) into a
formal mathematical framework.  Every layer is *computed* from the stored text
and isnad chains; nothing is hard-coded.

Layers
======
======  ==========================================================
Layer   Object
======  ==========================================================
H1      Measure space on the hadith set: the word-count and letter-count
        measures, and the Shannon entropy of the induced distribution.
H2      Vocabulary space: type/token ratio, hapax, type entropy, and the
        Zipf exponent from log-log least squares.
H3      Letter distribution over the 28-letter alphabet (27-simplex).
H4      Isnad layer: chain-length distribution and entropy, plus the
        narrator co-occurrence graph (density, largest component, spectral
        radius by power iteration).
H5      Collection layer: Bukhari/Muslim share and per-book measure.
H6      Verse-link layer: the bipartite hadith<->Quran-verse relation and
        the verse co-reference graph induced by shared hadith linkage.
H7      Position of the collection inside the whole hadith measure.
======  ==========================================================

Tiering follows the repository vocabulary: ``ENGINE`` for statistics computed
by a fixed rule from the text, ``MODEL`` for conventional lookups or any
interpretive reading.  Nothing here is a claim about the meaning or
authenticity of the text -- see the "What This Does NOT Establish" section of
the generated document.

The shared mathematical primitives (entropy, Zipf fit, periodogram, graph
statistics, spectral radius) live in ``research/math_framework/quran/framework.py`` and
are imported rather than re-implemented, so there is a single source of truth
for the repository's core statistics.

Reproduce with::

    python3 -m math_framework.hadith.generate
"""

from .loader import (
    Hadith,
    HadithCorpus,
    load_corpus,
)
from .framework import (
    HadithBookFramework,
    aggregate_report,
    build_all_frameworks,
    corpus_totals,
)

__all__ = [
    "Hadith",
    "HadithCorpus",
    "HadithBookFramework",
    "aggregate_report",
    "build_all_frameworks",
    "corpus_totals",
    "load_corpus",
]

__version__ = "1.0.0"
