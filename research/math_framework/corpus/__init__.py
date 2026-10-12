#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Mathematical framework for the multi-layer Quranic corpus.

Where ``research/math_framework/quran`` converts each surah from its raw ayah text, this
package converts each surah from the corpus *annotation layers*: the 77,647-word
morphological list, the root inventory, the semantic-field tags, the 20 verse
clusters, and the documented qiraat variants.  The two frameworks are
complementary.

Reproduce with::

    python3 -m math_framework.corpus.generate
"""

from .loader import CorpusLayers, Word, load_layers
from .framework import (
    CorpusFramework,
    aggregate_report,
    build_all_frameworks,
    corpus_totals,
)

__all__ = [
    "CorpusFramework",
    "CorpusLayers",
    "Word",
    "aggregate_report",
    "build_all_frameworks",
    "corpus_totals",
    "load_layers",
]

__version__ = "1.0.0"
