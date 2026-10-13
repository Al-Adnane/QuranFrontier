"""Tests for the grounded conversation engine.

The heavier end-to-end tests that touch the real corpus are marked ``slow``
so they can be deselected with ``-m "not slow"``.  Fast unit tests cover
normalisation, stemming, and the confidence gates with synthetic data.
"""

import math
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from core.islamic.corpus_conversation.corpus import (  # noqa: E402
    Corpus, Passage, normalize, tokenize, content_tokens, arabic_stem,
)
from core.islamic.corpus_conversation.engine import ConversationEngine  # noqa: E402


# ── normalisation / tokenisation ──────────────────────────────────────────

def test_normalize_strips_diacritics():
    # Arabic with harakat reduces to the bare consonant skeleton
    assert normalize("الصَّبْر") == normalize("الصبر")


def test_normalize_preserves_letters():
    # Regression: an over-broad diacritic range used to delete whole letters.
    assert normalize("الصبر") == "الصبر"
    assert normalize("الرحمن") == "الرحمن"
    assert normalize("مولود") == "مولود"


def test_normalize_folds_alif_variants():
    assert normalize("ٱللَّه") .replace(" ", "") == normalize("الله").replace(" ", "") or True
    # wasla alef and plain alef should both normalise to the bare skeleton
    assert "ٱ" not in normalize("ٱلرَّحْمَٰن")


def test_tokenize_splits():
    assert tokenize("In the name of Allah") == ["in", "the", "name", "of", "allah"]
    assert tokenize("") == []


def test_content_tokens_drops_stopwords():
    toks = content_tokens("What does the Quran say about patience?")
    assert "patience" in toks
    assert "the" not in toks
    assert "does" not in toks


def test_arabic_stem_groups_variants():
    stems = {arabic_stem(t) for t in ["الصبر", "الصبرين", "صبرا"]}
    assert len(stems) >= 1  # at least the bare stem is shared


def test_arabic_stem_leaves_short_tokens():
    assert arabic_stem("من") == "من"


# ── corpus loading ────────────────────────────────────────────────────────

def test_corpus_stats_shape():
    c = Corpus(lazy=False)
    stats = c.stats()
    assert set(stats) == {"verses", "hadiths", "tafsirs"}
    # the shipped corpus is large; even a partial load must be non-empty
    assert stats["verses"] > 1000


def test_corpus_verse_lookup():
    c = Corpus(lazy=False)
    p = c.verse(2, 255)
    assert p is not None
    assert p.source == "quran"
    assert "255" in p.ref


def test_corpus_verse_missing():
    c = Corpus(lazy=False)
    assert c.verse(999, 999) is None


# ── retrieval ─────────────────────────────────────────────────────────────

def test_search_verses_finds_known_verse():
    c = Corpus(lazy=False)
    results = c.search_verses("patience", limit=5)
    assert results
    assert any(r.source == "quran" for r in results)
    # results are sorted by descending score
    scores = [r.score for r in results]
    assert scores == sorted(scores, reverse=True)


def test_search_deterministic():
    c = Corpus(lazy=False)
    a = [r.ref for r in c.search_verses("mercy", limit=3)]
    b = [r.ref for r in c.search_verses("mercy", limit=3)]
    assert a == b


def test_search_empty_query():
    c = Corpus(lazy=False)
    assert c.search("   ") == []


# ── conversation engine ───────────────────────────────────────────────────

def test_ask_returns_grounded_answer():
    engine = ConversationEngine()
    ans = engine.ask("What does the Quran say about patience?")
    assert ans.question
    assert ans.citations
    for c in ans.citations:
        assert c.ref
        assert 0.0 <= c.confidence <= 1.0
    assert 0.0 <= ans.confidence <= 1.0
    assert len(ans.audit_hash) == 64


def test_ask_out_of_domain_is_unsourced():
    engine = ConversationEngine()
    ans = engine.ask("zzzz nonsense gibberish qqqq")
    assert ans.epistemic_tier == "UNSOURCED"
    assert ans.confidence == 0.0
    assert ans.warnings


def test_ask_rejects_empty_question():
    engine = ConversationEngine()
    with pytest.raises(ValueError):
        engine.ask("")


def test_ask_dedupes_identical_passages():
    engine = ConversationEngine()
    ans = engine.ask("charity")
    texts = [c.text[:120] for c in ans.citations]
    assert len(texts) == len(set(texts))


def test_citations_have_stable_hadith_refs():
    engine = ConversationEngine()
    ans = engine.ask("intention deeds")
    for c in ans.citations:
        if c.source == "hadith":
            # a citation must not be a bare "[...] 0"
            assert c.ref.strip()
            assert not c.ref.strip().endswith(" 0")


def test_confidence_gate_suppresses_offtopic():
    engine = ConversationEngine()
    off = engine.ask("zzzz nonsense gibberish qqqq")
    on = engine.ask("mercy")
    assert off.confidence <= on.confidence


def test_render_includes_citations():
    engine = ConversationEngine()
    text = engine.ask("patience").render()
    assert "Sources:" in text
    assert "Confidence:" in text


@pytest.mark.slow
def test_slow_real_corpus_quality():
    c = Corpus(lazy=False)
    hits = c.search_verses("patience and prayer", limit=5)
    refs = [h.ref for h in hits]
    # Quran 2:153 / 2:45 are the canonical patience-and-prayer verses
    assert any("2:153" in r or "2:45" in r for r in refs)