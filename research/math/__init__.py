"""Unified mathematical framework for the QuranFrontier corpora.

Three complementary layers over one shared primitive set:

    math_framework.quran    — per-surah framework from raw ayah text; also holds
                              the shared primitives (entropy, Zipf fit,
                              periodogram, graph statistics, spectral radius)
                              that the other layers import.
    math_framework.corpus   — per-surah framework from the corpus annotation
                              layers (word list, roots, semantic fields,
                              clusters, qiraat variants).
    math_framework.hadith   — framework over the hadith collection and isnad
                              chains.

Reproduce:
    python3 -m math_framework.quran.generate
    python3 -m math_framework.corpus.generate
    python3 -m math_framework.hadith.generate
"""
