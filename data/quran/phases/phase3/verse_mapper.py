"""Bidirectional verse mapping for all 6,236 Quranic verses.

Maps between verse keys ("surah:ayah" strings) and structured indices,
and supports batching for parallel extraction.
"""

from __future__ import annotations

import math
from typing import Dict, List, Tuple

# Verse counts per surah (1-indexed, index 0 unused for clarity).
# These are the canonical Hafs Madani counts totalling 6,236 verses.
_SURAH_VERSE_COUNTS: Dict[int, int] = {
    1: 7,    2: 286,  3: 200,  4: 176,  5: 120,
    6: 165,  7: 206,  8: 75,   9: 129,  10: 109,
    11: 123, 12: 111, 13: 43,  14: 52,  15: 99,
    16: 128, 17: 111, 18: 110, 19: 98,  20: 135,
    21: 112, 22: 78,  23: 118, 24: 64,  25: 77,
    26: 227, 27: 93,  28: 88,  29: 69,  30: 60,
    31: 34,  32: 30,  33: 73,  34: 54,  35: 45,
    36: 83,  37: 182, 38: 88,  39: 75,  40: 85,
    41: 54,  42: 53,  43: 89,  44: 59,  45: 37,
    46: 35,  47: 38,  48: 29,  49: 18,  50: 45,
    51: 60,  52: 49,  53: 62,  54: 55,  55: 78,
    56: 96,  57: 29,  58: 22,  59: 24,  60: 13,
    61: 14,  62: 11,  63: 11,  64: 18,  65: 12,
    66: 12,  67: 30,  68: 52,  69: 52,  70: 44,
    71: 28,  72: 28,  73: 20,  74: 56,  75: 40,
    76: 31,  77: 50,  78: 40,  79: 46,  80: 42,
    81: 29,  82: 19,  83: 36,  84: 25,  85: 22,
    86: 17,  87: 19,  88: 26,  89: 30,  90: 20,
    91: 15,  92: 21,  93: 11,  94: 8,   95: 8,
    96: 19,  97: 5,   98: 8,   99: 8,   100: 11,
    101: 11, 102: 8,  103: 3,  104: 9,  105: 5,
    106: 4,  107: 7,  108: 3,  109: 6,  110: 3,
    111: 5,  112: 4,  113: 5,  114: 6,
}

_TOTAL_SURAHS = 114
_TOTAL_VERSES = sum(_SURAH_VERSE_COUNTS.values())  # 6,236


class VerseMapper:
    """Bidirectional mapping between verse keys and (surah, ayah) indices.

    A verse key is the canonical string representation "surah:ayah",
    e.g. "1:1", "2:255", "114:6".

    All methods are O(1) or O(log 114) and are thread-safe (read-only
    after initialisation).
    """

    def __init__(self) -> None:
        self._counts: Dict[int, int] = _SURAH_VERSE_COUNTS.copy()
        # Pre-build ordered list of all verse keys for fast indexed access.
        self._all_keys: List[str] = []
        for surah in range(1, _TOTAL_SURAHS + 1):
            for ayah in range(1, self._counts[surah] + 1):
                self._all_keys.append(f"{surah}:{ayah}")

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def get_all_verse_keys(self) -> List[str]:
        """Return all 6,236 verse keys in canonical order.

        Returns a new list each time so callers cannot mutate internal state.
        """
        return list(self._all_keys)

    def verse_key_to_indices(self, key: str) -> Tuple[int, int]:
        """Convert a verse key to (surah, ayah) tuple.

        Args:
            key: Verse key in "surah:ayah" format, e.g. "2:255".

        Returns:
            Tuple of (surah_number, ayah_number).

        Raises:
            ValueError: If the key is malformed or refers to a non-existent verse.
        """
        try:
            surah_str, ayah_str = key.split(":")
            surah = int(surah_str)
            ayah = int(ayah_str)
        except (ValueError, AttributeError) as exc:
            raise ValueError(f"Malformed verse key: {key!r}") from exc

        if surah < 1 or surah > _TOTAL_SURAHS:
            raise ValueError(f"Surah {surah} out of range [1, {_TOTAL_SURAHS}]")

        max_ayah = self._counts[surah]
        if ayah < 1 or ayah > max_ayah:
            raise ValueError(
                f"Ayah {ayah} out of range [1, {max_ayah}] for surah {surah}"
            )

        return (surah, ayah)

    def indices_to_verse_key(self, surah: int, ayah: int) -> str:
        """Convert (surah, ayah) to a verse key string.

        Args:
            surah: Surah number 1–114.
            ayah:  Ayah number within the surah.

        Returns:
            Verse key string, e.g. "2:255".

        Raises:
            ValueError: If the indices are out of range.
        """
        # Validate via the reverse direction (reuses bounds checking).
        _ = self.verse_key_to_indices(f"{surah}:{ayah}")
        return f"{surah}:{ayah}"

    def get_chapter_verse_count(self) -> Dict[int, int]:
        """Return a mapping of surah number → verse count.

        Returns a copy so callers cannot mutate internal state.
        """
        return dict(self._counts)

    def batch_verses(self, batch_size: int = 195) -> List[List[str]]:
        """Partition all verse keys into batches of at most *batch_size*.

        The default batch_size of 195 produces 32 batches that correspond
        to the 32 parallel extraction agents described in the Phase 3
        architecture (6,236 ÷ 195 ≈ 32).

        Args:
            batch_size: Maximum number of verse keys per batch (>0).

        Returns:
            List of batches; each batch is a list of verse key strings.
        """
        if batch_size <= 0:
            raise ValueError("batch_size must be a positive integer")

        keys = self._all_keys
        n_batches = math.ceil(len(keys) / batch_size)
        return [keys[i * batch_size: (i + 1) * batch_size] for i in range(n_batches)]

    # ------------------------------------------------------------------
    # Convenience helpers
    # ------------------------------------------------------------------

    @property
    def total_verses(self) -> int:
        """Total number of verses across all surahs."""
        return len(self._all_keys)

    @property
    def total_surahs(self) -> int:
        """Total number of surahs."""
        return _TOTAL_SURAHS
