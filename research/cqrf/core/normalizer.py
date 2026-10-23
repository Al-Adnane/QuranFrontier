"""Text normalization for indexing and concordance.

Normalization NEVER mutates the canonical Uthmani text; it produces a derived form
for search/statistics only.

Dagger-alif policy (corrected, CQRF v1.2 — REVERSES the v1.1 pin)
-----------------------------------------------------------------
The dagger alif (alif khanjariyya, U+0670) is **a real letter**, not a combining mark, and
it is COUNTED. So ``ذَٰلِكَ`` is 4 letters (ذالك), and 2:2 is **28 letters / Abjad 2222**.

v1.1 stripped it, on the reasoning that U+0670 is a combining mark. That reasoning was
wrong, and it was wrong across most of the corpus: **4,367 of 6,236 verses (70%) carry a
dagger alif, 9,726 in total**, so the pinned rule was deleting a letter from 70% of the
Qur'an — and every count, every Lean lemma about ℓ, and every rendered document inherited
it.

The correction, per Ansari (ansari.chat, 2026-10-12; classical scholarship of *rasm
al-muṣḥaf*):

  * ``كِتَـٰب`` — the alif is a genuine letter; the dagger is how the Uthmani rasm writes
    it. **4 letters: ك-ت-ا-ب.** Stripping it deleted a real letter, which is why the old
    policy produced ``الكتب`` where the word is ``الكتاب``.
  * ``ذَٰلِكَ`` — the alif is *also* a real letter of the demonstrative, written in
    miniature form. **4 letters: ذ-ا-ل-ك.** It is not an omitted baseline alif being
    "marked".
  * Scholars of rasm distinguish *lafẓ* (sound) from *rasm* (written form); the dagger
    represents a phonetic long ā that is structurally part of the word.
  * **For counting: dagger alifs are counted.**

``strip_dagger_alif=True`` is retained only for reproducing the v1.1 figures, and is NOT
the default.
"""
from __future__ import annotations

import re
import unicodedata
from typing import Any

# Sigma-28: the 28 canonical Arabic letters (Abjad order).
ARABIC_ALPHABET_28 = tuple("ابتثجحخدذرزسشصضطظعغفقكلمنهوي")
_SET28 = frozenset(ARABIC_ALPHABET_28)
assert len(ARABIC_ALPHABET_28) == 28, "Sigma-28 must have 28 letters"

# harakat/tanwin/shadda/sukun + tatweel + Quranic marks; dagger alif handled separately
_TASHKEEL = re.compile(r"[\u064B-\u0652\u0640\u06D6-\u06ED]")
_TATWEEL = "\u0640"
_DAGGER = "\u0670"
_FOLD = {"\u0671": "ا", "\u0622": "ا", "\u0623": "ا", "\u0625": "ا", "\u0621": "ا",
         "\u0624": "و", "\u0626": "ي", "\u0649": "ي", "\u0629": "ه"}


def _as_text(text: Any) -> str:
    return text if isinstance(text, str) else ""


def strip_tashkeel(text: Any, *, strip_dagger_alif: bool = False) -> str:
    """Remove diacritics, tatweel and Quranic marks.

    The dagger alif is a LETTER, so it is kept unless ``strip_dagger_alif=True`` is passed
    to reproduce the superseded v1.1 figures.
    """
    s = _TASHKEEL.sub("", _as_text(text)).replace(_TATWEEL, "")
    return s.replace(_DAGGER, "") if strip_dagger_alif else s


def normalize_sigma28(text: Any, *, strip_dagger_alif: bool = False) -> str:
    """Map text onto Sigma_28*.

    The dagger alif (U+0670) maps to ا and IS COUNTED (default). Folds alef/hamza/wasla
    variants to alef, waw-hamza to waw, ya-hamza and alif maqsura to ya, ta-marbuta to ha;
    drops everything not in Sigma_28.

    ``strip_dagger_alif=True`` restores the superseded v1.1 behaviour (dagger dropped) for
    reproducing old figures only.
    """
    s = _as_text(text)
    if strip_dagger_alif:
        s = s.replace(_DAGGER, "")
    else:
        s = s.replace(_DAGGER, "ا")          # a real letter: count it as alef
    s = strip_tashkeel(s, strip_dagger_alif=True)   # dagger already handled above
    out = []
    for ch in s:
        if unicodedata.category(ch) == "Mn":
            continue
        f = _FOLD.get(ch, ch)
        if f in _SET28:
            out.append(f)
    return "".join(out)


def count_letters_sigma28(text: Any, *, strip_dagger_alif: bool = False) -> int:
    """Canonical CQRF letter count: |normalize_sigma28(text)|."""
    return len(normalize_sigma28(text, strip_dagger_alif=strip_dagger_alif))


def count_chars_uthmani(text: Any) -> int:
    """All non-whitespace characters (letters *and* diacritics). NOT a letter count."""
    return len(re.sub(r"\s+", "", _as_text(text)))


def tokenize(text: Any) -> list:
    """Whitespace tokens of the diacritic-stripped text."""
    return [t for t in strip_tashkeel(text).split() if t]


def word_count(text: Any) -> int:
    """Number of whitespace tokens containing at least one Sigma-28 letter."""
    return len([t for t in tokenize(text) if normalize_sigma28(t)])
