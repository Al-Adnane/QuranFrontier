#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Mathematical framework for every surah of the Quran.

This package *converts each of the 114 surahs into a formal mathematical
framework*: a seven-layer structured object computed from the real ayah text
held in ``corpus/normalized_quran_searchable.json`` (surfaced inside the
``quran`` folder as the ``normalized_quran.json`` symlink).

The seven layers, in the order they are constructed:

======  ==========================================================
Layer   Object
======  ==========================================================
L1      Measure space on the ayah set with word/letter measures and
        Shannon entropy of the induced ayah distribution.
L2      Vocabulary space: type/token ratio, hapax, type entropy and
        the Zipf exponent obtained by log-log least squares.
L3      Letter distribution: a point of the 27-simplex over the
        documented 28-letter alphabet ``SIGMA28``.
L4      Ayah sequence: first/second moments, burstiness and the
        discrete periodogram of the centred word-count sequence.
L5      Lexical co-occurrence graph: density, degree statistics,
        largest connected component and spectral radius by power
        iteration.
L6      Abjad letter-value layer (traditional lookup, tier ``MODEL``).
L7      Position of the surah inside the whole-corpus measure.
======  ==========================================================

Every layer is *computed*, never hard-coded.  The generated artifacts live in
``research/math_framework/quran/research/science/artifacts/output/``:

* ``surah_001.json`` .. ``surah_114.json`` -- one framework per surah
* ``index.json``                            -- all 114 side by side
* ``MATHEMATICAL_FRAMEWORK_BY_SURAH.md``    -- formal whitepaper rendering

Reproduce with::

    python3 -m math_framework.quran.generate

Tiering follows the repository vocabulary in ``research/science/domains.py``:
``ENGINE`` for statistics computed by a fixed rule from the text, and
``MODEL`` for the abjad lookup and for any interpretive reading of the numbers.
Nothing here is a claim about the meaning of the text -- see the
"What This Does NOT Establish" section of the generated document.
"""

from .alphabet import (
    ABJAD_VALUES,
    ALPHABET_SIZE,
    HAMZA_AS_ALEF,
    SIGMA28,
    abjad_value,
    normalize_to_alphabet,
    normalize_token,
)
from .framework import (
    SurahFramework,
    build_all_frameworks,
    build_surah_framework,
)
from .loader import (
    load_chapters,
    load_corpus,
    load_surah_metadata,
)
from .render import render_markdown

__all__ = [
    "ABJAD_VALUES",
    "ALPHABET_SIZE",
    "HAMZA_AS_ALEF",
    "SIGMA28",
    "SurahFramework",
    "abjad_value",
    "build_all_frameworks",
    "build_surah_framework",
    "load_chapters",
    "load_corpus",
    "load_surah_metadata",
    "normalize_to_alphabet",
    "normalize_token",
    "render_markdown",
]

__version__ = "1.0.0"
__author__ = "QuranFrontier Team"
