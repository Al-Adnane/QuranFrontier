#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The 28-letter Arabic alphabet, its normalizer, and the Abjad values.

Definition 0.1 (Alphabet).  ``SIGMA28`` is the 28-letter Arabic (Abjad)
alphabet used as the codomain of every letter-level statistic in this
package.  ``ALPHABET_SIZE == len(SIGMA28) == 28``.

Definition 0.2 (Normalization).  The corpus text
(``corpus/normalized_quran_searchable.json``) is diacritic-stripped but still
contains presentation characters.  ``normalize_to_alphabet`` maps a raw string
onto ``SIGMA28*`` by, in order:

1. dropping ``U+0640`` ARABIC TATWEEL (kashida) -- a presentation character,
   not a letter;
2. dropping every combining mark (Unicode general category ``Mn``), which in
   this corpus is ``U+0653`` ARABIC MADDAH ABOVE and ``U+0654`` ARABIC HAMZA
   ABOVE; dropping them leaves the base alef behind, so ``آ`` written as
   alef+maddah normalizes to ``ا``;
3. folding hamzated forms and alef variants onto their base letter via
   ``_FOLD`` (table below);
4. discarding any character that is not in ``SIGMA28``.

The fold table is: ``ا آ أ إ ٱ`` -> ``ا``; ``ء`` -> ``ا`` (hamza counted as
alef, the Abjad convention); ``ؤ`` -> ``و``; ``ئ ى`` -> ``ي``; ``ة`` -> ``ه``.

``HAMZA_AS_ALEF`` records the one genuinely conventional choice in that table.
Setting it to ``False`` makes :func:`normalize_to_alphabet` *drop* standalone
hamza instead of folding it.  All letter counts, entropies and abjad sums
change with this flag; no theorem in the framework depends on which of the two
conventions is chosen.  The flag is module-level and reported in every
generated artifact so the run is reproducible.

Definition 0.3 (Abjad values).  ``ABJAD_VALUES`` is the classical Abjad
al-Hisab table restricted to ``SIGMA28``.  It is a *fixed lookup* on the
alphabet, not a quantity derived from any text, which is why the layer built
from it is tiered ``MODEL`` rather than ``ENGINE``.
"""

from __future__ import annotations

import unicodedata
from typing import Dict, Optional

# --------------------------------------------------------------------------
# Definition 0.1 -- the alphabet
# --------------------------------------------------------------------------
SIGMA28 = (
    "ا",  # alef       1
    "ب",  # ba         2
    "ت",  # ta         3
    "ث",  # tha        4
    "ج",  # jim        5
    "ح",  # ha         6
    "خ",  # kha        7
    "د",  # dal        8
    "ذ",  # dhal       9
    "ر",  # ra        10
    "ز",  # zay       11
    "س",  # sin       12
    "ش",  # shin      13
    "ص",  # sad       14
    "ض",  # dad       15
    "ط",  # ta'       16
    "ظ",  # za'       17
    "ع",  # 'ayn      18
    "غ",  # ghayn     19
    "ف",  # fa        20
    "ق",  # qaf       21
    "ك",  # kaf       22
    "ل",  # lam       23
    "م",  # mim       24
    "ن",  # nun       25
    "ه",  # ha        26
    "و",  # waw       27
    "ي",  # ya        28
)
ALPHABET_SIZE = len(SIGMA28)
_SIGMA28_SET = frozenset(SIGMA28)

assert ALPHABET_SIZE == 28, f"expected 28 letters, got {ALPHABET_SIZE}"

# --------------------------------------------------------------------------
# Definition 0.2 -- normalization
# --------------------------------------------------------------------------
_TATWEEL = "\u0640"

_FOLD: Dict[str, str] = {
    "\u0622": "ا",  # آ   alef with madda
    "\u0623": "ا",  # أ   alef with hamza above
    "\u0625": "ا",  # إ   alef with hamza below
    "\u0671": "ا",  # ٱ   alef wasla
    "\u0672": "ا",  # ٲ
    "\u0673": "ا",  # ٳ
    "\u0624": "و",  # ؤ   waw with hamza
    "\u0626": "ي",  # ئ   ya with hamza
    "\u0649": "ي",  # ى   alef maqsura
    "\u0629": "ه",  # ة   ta marbuta
    "\u0621": "ا",  # ء   hamza -> alef (Abjad convention)
}

# When False the hamza is dropped rather than folded onto alef.
HAMZA_AS_ALEF = True


def normalize_to_alphabet(text: str) -> str:
    """Map ``text`` onto ``SIGMA28*`` per Definition 0.2.

    Args:
        text: raw corpus string (Arabic, diacritics already stripped).

    Returns:
        A string over ``SIGMA28`` only.  Characters that are not letters of
        the 28-letter alphabet (spaces, tatweel, combining marks, anything
        outside the block) are discarded.
    """
    out = []
    for ch in text:
        if ch == _TATWEEL:
            continue
        if unicodedata.category(ch) == "Mn":
            continue
        if ch == "\u0621" and not HAMZA_AS_ALEF:
            continue
        folded = _FOLD.get(ch, ch)
        if folded in _SIGMA28_SET:
            out.append(folded)
    return "".join(out)


def normalize_token(token: str) -> str:
    """Normalize a whitespace token for use as a word *type*.

    Word types use a deliberately weaker normalization than the letter layer:
    tatweel and combining marks are removed (they are not part of the word's
    identity), but hamzated forms are **not** folded, so ``الله`` and
    ``ٱلله`` remain distinct types.  This keeps the type inventory an
    attribute of the source string rather than of the alphabet model.

    Args:
        token: a whitespace-delimited token of ``text_ar_searchable``.

    Returns:
        The token with tatweel and combining marks removed.
    """
    return "".join(
        ch
        for ch in token
        if ch != _TATWEEL and unicodedata.category(ch) != "Mn"
    )


# --------------------------------------------------------------------------
# Definition 0.3 -- Abjad al-Hisab
# --------------------------------------------------------------------------
ABJAD_VALUES: Dict[str, int] = {
    "ا": 1,   "ب": 2,   "ج": 3,   "د": 4,   "ه": 5,
    "و": 6,   "ز": 7,   "ح": 8,   "ط": 9,   "ي": 10,
    "ك": 20,  "ل": 30,  "م": 40,  "ن": 50,  "س": 60,
    "ع": 70,  "ف": 80,  "ص": 90,  "ق": 100, "ر": 200,
    "ش": 300, "ت": 400, "ث": 500, "خ": 600, "ذ": 700,
    "ض": 800, "ظ": 900, "غ": 1000,
}

assert set(ABJAD_VALUES) == _SIGMA28_SET, "abjad table must cover SIGMA28 exactly"
assert sorted(ABJAD_VALUES.values()) == [
    1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 20, 30, 40, 50, 60, 70, 80, 90,
    100, 200, 300, 400, 500, 600, 700, 800, 900, 1000,
], "abjad values must be the classical al-Hisab sequence"


def abjad_value(text: str, *, normalize: bool = True) -> int:
    """Sum of Abjad values of the letters of ``text``.

    Args:
        text: string to value.  When ``normalize`` is true the string is first
            mapped onto ``SIGMA28`` by :func:`normalize_to_alphabet`; pass
            ``False`` to value a string that is already over ``SIGMA28``.
        normalize: whether to apply :func:`normalize_to_alphabet` first.

    Returns:
        ``sum(ABJAD_VALUES[c] for c in letters)``, ``0`` for an empty stream.
    """
    letters = normalize_to_alphabet(text) if normalize else text
    return sum(ABJAD_VALUES[c] for c in letters)


def letter_counts(text: str, *, normalize: bool = True) -> Dict[str, int]:
    """Count occurrences of every letter of ``SIGMA28`` in ``text``.

    Args:
        text: string to count.
        normalize: whether to apply :func:`normalize_to_alphabet` first.

    Returns:
        A dict with **all 28 keys present** (absent letters map to ``0``), so
        it is directly usable as a vector of the 27-simplex.
    """
    counts: Dict[str, int] = {c: 0 for c in SIGMA28}
    letters = normalize_to_alphabet(text) if normalize else text
    for c in letters:
        if c in counts:
            counts[c] += 1
    return counts


def letter_of(ch: str) -> Optional[str]:
    """Return the ``SIGMA28`` image of a single character, or ``None``."""
    if ch == _TATWEEL or unicodedata.category(ch) == "Mn":
        return None
    if ch == "\u0621" and not HAMZA_AS_ALEF:
        return None
    folded = _FOLD.get(ch, ch)
    return folded if folded in _SIGMA28_SET else None
