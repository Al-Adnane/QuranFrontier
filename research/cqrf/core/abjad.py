"""Abjad (al-Hisab al-Jumali) for manuscript indexing. No theological authority."""
from __future__ import annotations

from typing import Any, Dict, Tuple

from .normalizer import ARABIC_ALPHABET_28, normalize_sigma28

ABJAD_MASHRIQI: Dict[str, int] = {
    "ا": 1, "ب": 2, "ج": 3, "د": 4, "ه": 5, "و": 6, "ز": 7, "ح": 8, "ط": 9,
    "ي": 10, "ك": 20, "ل": 30, "م": 40, "ن": 50, "س": 60, "ع": 70, "ف": 80,
    "ص": 90, "ق": 100, "ر": 200, "ش": 300, "ت": 400, "ث": 500, "خ": 600,
    "ذ": 700, "ض": 800, "ظ": 900, "غ": 1000,
}
# import-time invariants: the table is exactly Sigma-28, with the al-Hisab sequence
assert set(ABJAD_MASHRIQI) == set(ARABIC_ALPHABET_28), "Abjad table must cover Sigma-28 exactly"
assert sorted(ABJAD_MASHRIQI.values()) == [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 20, 30, 40, 50, 60,
                                           70, 80, 90, 100, 200, 300, 400, 500, 600, 700, 800,
                                           900, 1000], "Abjad values must be the al-Hisab sequence"

DISCLAIMER = ("Historical scribal notation (al-Hisab al-Jumali) for manuscript indexing "
              "and concordance only. No intrinsic theological authority; Ibn Taymiyyah "
              "warned against 'ilm al-huruf speculation. CQRF Level 4 auxiliary metric.")


def calculate_abjad(text: Any) -> Tuple[int, str]:
    """Return (total, breakdown) over Sigma-28 letters of the normalized text."""
    letters = normalize_sigma28(text)
    parts = [f"{c}({ABJAD_MASHRIQI[c]})" for c in letters]
    total = sum(ABJAD_MASHRIQI[c] for c in letters)
    breakdown = " + ".join(parts) + f" = {total}" if parts else "0"
    return total, breakdown


def get_abjad_disclaimer() -> str:
    return DISCLAIMER
