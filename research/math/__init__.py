"""Unified mathematical framework for the QuranFrontier corpora.

Three complementary layers over one shared primitive set:

    research.math.quran    — per-surah framework from raw ayah text; also holds
                             the shared primitives (entropy, Zipf fit,
                             periodogram, graph statistics, spectral radius)
                             that the other layers import.
    research.math.corpus   — per-surah framework from the corpus annotation
                             layers (word list, roots, semantic fields,
                             clusters, qiraat variants).
    research.math.hadith   — framework over the hadith collection and isnad
                             chains.

Reproduce:
    python3 -m research.math.quran.generate
    python3 -m research.math.corpus.generate
    python3 -m research.math.hadith.generate
"""
