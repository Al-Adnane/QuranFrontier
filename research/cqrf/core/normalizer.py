"""Text normalization for indexing and concordance.

Normalization NEVER mutates the canonical Uthmani text; it produces a derived form
for search/statistics only.

Dagger-alif policy (pinned, CQRF v1.1): U+0670 is STRIPPED by default -- it is a
combining mark, so ``ذَٰلِكَ`` is 3 letters (ذلك), not 4. This is the single
convention the framework uses everywhere; ``preserve_dagger_alif=True`` is provided
only for alternative counting studies and is NOT the default.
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


def strip_tashkeel(text: Any) -> str:
    """Remove diacritics, tatweel and Quranic marks; drop the dagger alif too."""
    return _TASHKEEL.sub("", _as_text(text)).replace(_DAGGER, "").replace(_TATWEEL, "")


def normalize_sigma28(text: Any, *, preserve_dagger_alif: bool = False) -> str:
    """Map text onto Sigma_28* under the pinned convention.

    Folds alef/hamza/wasla variants to alef, waw-hamza to waw, ya-hamza and alif
    maqsura to ya, ta-marbuta to ha; drops everything not in Sigma_28.
    """
    s = _as_text(text)
    if preserve_dagger_alif:
        s = s.replace(_DAGGER, "ا")          # explicit opt-in: count it as alef
    s = strip_tashkeel(s)
    out = []
    for ch in s:
        if unicodedata.category(ch) == "Mn":
            continue
        f = _FOLD.get(ch, ch)
        if f in _SET28:
            out.append(f)
    return "".join(out)


def count_letters_sigma28(text: Any) -> int:
    """Canonical CQRF letter count: |normalize_sigma28(text)|."""
    return len(normalize_sigma28(text))


def count_chars_uthmani(text: Any) -> int:
    """All non-whitespace characters (letters *and* diacritics). NOT a letter count."""
    return len(re.sub(r"\s+", "", _as_text(text)))


def tokenize(text: Any) -> list:
    """Whitespace tokens of the diacritic-stripped text."""
    return [t for t in strip_tashkeel(text).split() if t]


def word_count(text: Any) -> int:
    """Number of whitespace tokens containing at least one Sigma-28 letter."""
    return len([t for t in tokenize(text) if normalize_sigma28(t)])
