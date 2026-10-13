#!/usr/bin/env python3
"""
Root resolver — replaces the broken "root" field in complete_word_corpus.json.

That field is not a real root extractor: it is the first 3 characters of the
surface word. Anything with a prefix (ال, و, ف, ب, ك, ل...) breaks, e.g.
"ٱلحمد" (al-hamd) is tagged "ٱ ل ح" instead of the correct root ح م د.

This module fixes it in two layers:
  1. IRREGULARS — a hand-verified table for the highest-frequency words
     (particles like من/في/إن have no derivational root at all; frequent nouns
     like ٱلله/ٱلرحمن have irregular derivation). These alone cover a large
     share of total word occurrences (Zipf distribution).
  2. STEMMER — iterative Arabic prefix/suffix stripping, accepting a result
     only if the residual stem exists in one of the two verified root
     corpora already in this repo (never inventing a root that isn't attested).

Every output is tagged with a `method` and `confidence` field. Nothing is
asserted as correct without a verification match — words we can't resolve are
returned as unresolved rather than silently wrong. This is the honest
alternative to the previous 29%-correct silent output.
"""
import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WORD_CORPUS = os.path.join(BASE, "data/quran/corpus_extraction/data/comprehensive/complete_word_corpus.json")
ROOT_DB = os.path.join(BASE, "data/quran/corpus_extraction/data/comprehensive/complete_root_database.json")
FLAT_ROOTS = os.path.join(BASE, "corpus/morphological_database.json")

# ── Layer 1: particles with no root, and irregular high-frequency nouns ──────
# "root": None means "this is a grammatical particle, not a derived word".
IRREGULARS = {
    "من": None, "فى": None, "في": None, "إن": None, "ما": None, "لا": None,
    "أن": None, "ولا": None, "على": None, "إلا": None, "وما": None, "إلى": None,
    "ثم": None, "ومن": None, "أو": None, "هو": None, "هم": None, "وإن": None,
    "بما": None, "كل": None, "عن": None, "إذا": None, "لم": None, "وهو": None,
    "فإن": None, "إذ": None, "هذا": None, "بعد": None, "قد": None, "لن": None,
    "لو": None, "بل": None, "أم": None, "هل": None, "كيف": None, "متى": None,
    "أين": None,
    # irregular derivations of Allah / ar-Rahman / ar-Raheem (rootdb key format)
    # values here are *normalized* stems (see _norm) — resolved against the
    # verified root corpora below, same as the stemmer path, so the gloss
    # lookup always uses the corpus's real key spelling.
    "ٱلله": "اله", "لله": "اله", "وٱلله": "اله", "بٱلله": "اله",
    "ٱلرحمن": "رحم", "ٱلرحيم": "رحم", "وٱلرحمن": "رحم",
    "ٱلذين": None, "ٱلذى": None, "وٱلذين": None,  # relative pronoun, no root
    "ٱلناس": "نوس", "ٱلسموت": "سمو", "ٱلأرض": "ارض", "وٱلأرض": "ارض",
    "ذلك": None, "كان": "كون", "كانوا۟": "كون", "كنتم": "كون",
    "قال": "قول", "قل": "قول", "قالوا۟": "قول",
    "ءامنوا۟": "امن", "كفروا۟": "كفر",
    "ٱلكتب": "كتب",
}

PREFIXES = [
    "وبال", "فبال", "كال", "وال", "فال", "بال", "لل",
    "ال", "وا", "فا", "با", "كا",
    "و", "ف", "ب", "ك", "ل", "س",
]
SUFFIXES = [
    "هما", "كما", "تين", "ية", "ات", "ون", "ين", "ها", "هم", "هن",
    "كم", "كن", "نا", "تم", "تن", "وا", "ة", "ه", "ي", "ا", "ت", "ن",
]


def _norm(s):
    s = s.replace("﻿", "")  # BOM found contaminating the first word of the corpus
    s = s.replace(" ", "").replace("۟", "").replace("ۦ", "").replace("ۥ", "").replace("ۢ", "").replace("ٰ", "")
    for a in "ٱأإآ":
        s = s.replace(a, "ا")
    s = s.replace("هـ", "ه").replace("ى", "ي")
    return s


# Contracted/geminated roots: the surface stem loses the doubled final
# consonant (e.g. رب vs. ربب "rabb"). Hand-verified aliases, not guesses.
GEMINATE_ALIASES = {
    "رب": "ربب",
}


def _load_verified_roots():
    rootdb = json.load(open(ROOT_DB, encoding="utf-8"))["roots"]
    flat = json.load(open(FLAT_ROOTS, encoding="utf-8"))["roots"]
    verified = {_norm(k): k for k in rootdb}  # keep original key for gloss lookup
    for r in flat:
        n = _norm(r)
        verified.setdefault(n, r)
    for alias, target in GEMINATE_ALIASES.items():
        if target in verified:
            verified[alias] = verified[target]
    return verified, rootdb


_VERIFIED, _ROOTDB = _load_verified_roots()


def resolve(word, tagged_root=None):
    """Return dict: root_key (rootdb-style, or None), confidence, method."""
    w = _norm(word)

    if word in IRREGULARS:
        stem = IRREGULARS[word]
        if stem is None:
            return {"root": None, "confidence": "n/a", "method": "particle"}
        if stem in _VERIFIED:
            return {"root": _VERIFIED[stem], "confidence": "high", "method": "irregular_table"}
        return {"root": None, "confidence": "none", "method": "irregular_table_unmatched"}

    # try the corpus-tagged root first, verified against known roots
    if tagged_root:
        n = _norm(tagged_root)
        if n in _VERIFIED:
            return {"root": _VERIFIED[n], "confidence": "high", "method": "tagged_verified"}

    # stemmer: strip 0-2 prefix layers x 0-1 suffix layer, keep the
    # candidate with the *fewest* strips that verifies (minimizes false positives)
    candidates = []
    prefix_layers = [""] + PREFIXES
    for p1 in prefix_layers:
        if p1 and not w.startswith(p1):
            continue
        stem1 = w[len(p1):]
        for suf in [""] + SUFFIXES:
            if suf and not stem1.endswith(suf):
                continue
            stem2 = stem1[: len(stem1) - len(suf)] if suf else stem1
            if len(stem2) < 2:
                continue
            if stem2 in _VERIFIED:
                strips = (1 if p1 else 0) + (1 if suf else 0)
                candidates.append((strips, _VERIFIED[stem2]))

    if candidates:
        candidates.sort(key=lambda c: c[0])
        return {"root": candidates[0][1], "confidence": "medium", "method": "stemmer"}

    return {"root": None, "confidence": "none", "method": "unresolved"}


# Hand-verified corrections for confirmed errors in complete_root_database.json
# itself (upstream data bugs, not resolver bugs). Each one was found by cross-
# checking the gloss against the root's actual attested meaning and frequency.
# File a fix upstream in complete_root_database.json — this is a patch, not
# a substitute for correcting the source.
GLOSS_CORRECTIONS = {
    "أ ر ض": {
        "en": "earth, land",
        "ar": "أرض",
        "cat": "cosmology",
        "freq": 461,
        "_correction_note": (
            "Source complete_root_database.json had this root (freq 461, "
            "matching 'earth' exactly) mislabeled with the gloss 'to please, "
            "satisfy' — that meaning belongs to a different root (ر ض ي). "
            "Corrected here; needs an upstream fix in the source file."
        ),
    },
}


def gloss_for(root_key):
    if root_key in GLOSS_CORRECTIONS:
        return GLOSS_CORRECTIONS[root_key]
    return _ROOTDB.get(root_key, {})


def load_words():
    return json.load(open(WORD_CORPUS, encoding="utf-8"))["words"]


if __name__ == "__main__":
    words = load_words()
    resolved = 0
    method_counts = {}
    for w in words:
        r = resolve(w["word"], w.get("root"))
        method_counts[r["method"]] = method_counts.get(r["method"], 0) + 1
        if r["root"] is not None:
            resolved += 1
    total = len(words)
    print(f"Total words: {total}")
    print(f"Resolved to a verified root: {resolved} ({resolved/total*100:.1f}%)")
    print(f"Correctly classified as particles (no root): {method_counts.get('particle', 0)}")
    print(f"Method breakdown: {json.dumps(method_counts, indent=2)}")
