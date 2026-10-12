#!/usr/bin/env python3
"""Regression tests for root_resolver — run before every release.
Guards against silent coverage/correctness regressions in the e-ink pipeline.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common.root_resolver import resolve, gloss_for, load_words  # noqa: E402


# Hand-verified spot checks — known-correct answers, not just "does it run".
KNOWN_GOOD = [
    ("ٱلحمد", "ح م د", "praise"),
    ("ٱلعلمين", "ع ل م", "knowledge"),
    ("لله", "ا ل هـ", "Allah"),
    ("ٱلرحمن", "ر ح م", None),
    ("ٱلكتب", "ك ت ب", None),
]


def test_known_good_words_resolve_correctly():
    for word, expected_root, expected_gloss_substr in KNOWN_GOOD:
        r = resolve(word)
        assert r["root"] == expected_root, f"{word}: expected root {expected_root}, got {r['root']}"
        if expected_gloss_substr:
            gloss = gloss_for(r["root"]).get("en", "")
            assert expected_gloss_substr in gloss, f"{word}: gloss '{gloss}' missing '{expected_gloss_substr}'"


def test_particles_have_no_root():
    for word in ["من", "فى", "إن", "لا", "على"]:
        r = resolve(word)
        assert r["method"] == "particle"
        assert r["root"] is None


def test_never_returns_unverified_root_as_high_confidence():
    """A root must only be marked high/medium confidence if it exists in a
    verified corpus — never invent a root string that isn't attested."""
    from common.root_resolver import _VERIFIED

    words = load_words()
    for w in words[:2000]:
        r = resolve(w["word"], w.get("root"))
        if r["confidence"] in ("high", "medium"):
            from common.root_resolver import _norm
            assert _norm(r["root"]) in _VERIFIED, f"{w['word']}: unverified root {r['root']} marked {r['confidence']}"


def test_known_upstream_gloss_bugs_are_corrected():
    """أ ر ض (earth, freq 461) was mislabeled 'to please, satisfy' in the
    source complete_root_database.json — a different root's gloss (ر ض ي)
    had been copied onto it. Confirmed by frequency match against the word
    corpus and by the gloss's own Arabic example not matching the root."""
    g = gloss_for("أ ر ض")
    assert "earth" in g.get("en", "") or "land" in g.get("en", "")
    assert "please" not in g.get("en", "")


def test_coverage_does_not_regress():
    """Locks in the fixed baseline (86%+ meaningfully handled) so future
    corpus/stemmer edits can't silently reintroduce the old ~29% bug."""
    words = load_words()
    resolved = sum(1 for w in words if resolve(w["word"], w.get("root"))["root"] is not None)
    particles = sum(1 for w in words if resolve(w["word"], w.get("root"))["method"] == "particle")
    handled_pct = (resolved + particles) / len(words) * 100
    assert handled_pct >= 85.0, f"Coverage regressed to {handled_pct:.1f}% (floor: 85.0%)"


if __name__ == "__main__":
    test_known_good_words_resolve_correctly()
    test_particles_have_no_root()
    test_never_returns_unverified_root_as_high_confidence()
    test_known_upstream_gloss_bugs_are_corrected()
    test_coverage_does_not_regress()
    print("All root_resolver tests passed.")
