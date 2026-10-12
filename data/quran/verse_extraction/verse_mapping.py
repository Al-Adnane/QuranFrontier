"""Bidirectional mapping of Quran verse references.

Maps Surah:Ayah format to sequential verse numbers (1-6236) and back.
The Quran has 114 suras containing a total of 6236 verses.

Sequential index convention:
  - Index 1 corresponds to surah 1, ayah 1 (Al-Fatiha 1:1)
  - Index 6236 corresponds to surah 114, ayah 6 (An-Nas 114:6)
"""

from typing import Tuple, List, Dict

# Verse counts per surah (index 0 = surah 1, index 113 = surah 114).
# Source: standard Uthmani mushaf, total = 6236.
VERSE_COUNTS: List[int] = [
    7, 286, 200, 176, 120, 165, 206, 75, 129, 109,
    123, 111, 43, 52, 99, 128, 111, 110, 98, 135,
    112, 78, 118, 64, 77, 227, 93, 88, 69, 60,
    34, 30, 73, 54, 45, 83, 182, 88, 75, 85,
    54, 53, 89, 59, 37, 35, 38, 29, 18, 45,
    60, 49, 62, 55, 78, 96, 29, 22, 24, 13,
    14, 11, 11, 18, 12, 12, 30, 52, 52, 44,
    28, 28, 20, 56, 40, 31, 50, 40, 46, 42,
    29, 19, 36, 25, 22, 17, 19, 26, 30, 20,
    15, 21, 11, 8, 8, 19, 5, 8, 8, 11,
    11, 8, 3, 9, 5, 4, 7, 3, 6, 3,
    5, 4, 5, 6,
]

assert len(VERSE_COUNTS) == 114, "VERSE_COUNTS must have exactly 114 entries"
assert sum(VERSE_COUNTS) == 6236, f"Expected 6236 verses, got {sum(VERSE_COUNTS)}"

# Total verse count in the Quran (exported as a named constant for convenience).
TOTAL_VERSES: int = 6236

# Pre-computed cumulative offsets so that look-ups are O(1).
# _OFFSETS[i] = sequential index of the first verse of surah (i+1).
_OFFSETS: List[int] = []
_running = 0
for _vc in VERSE_COUNTS:
    _OFFSETS.append(_running + 1)
    _running += _vc


def verse_key_to_index(surah: int, ayah: int) -> int:
    """Convert a Surah:Ayah reference to a sequential verse index (1-6236).

    Args:
        surah: Surah number (1-114)
        ayah: Ayah number within the surah (1-N)

    Returns:
        Sequential verse index (1-6236)

    Raises:
        ValueError: If surah or ayah is out of range
    """
    if not (1 <= surah <= 114):
        raise ValueError(f"Surah must be between 1 and 114, got {surah}")
    max_ayah = VERSE_COUNTS[surah - 1]
    if not (1 <= ayah <= max_ayah):
        raise ValueError(
            f"Ayah must be between 1 and {max_ayah} for surah {surah}, got {ayah}"
        )
    return _OFFSETS[surah - 1] + (ayah - 1)


def index_to_verse_key(index: int) -> Tuple[int, int]:
    """Convert a sequential verse index (1-6236) to a (surah, ayah) tuple.

    Args:
        index: Sequential verse index (1-6236)

    Returns:
        Tuple of (surah, ayah), both 1-based

    Raises:
        ValueError: If index is out of range
    """
    if not (1 <= index <= 6236):
        raise ValueError(f"Index must be between 1 and 6236, got {index}")

    # Binary search over _OFFSETS for the correct surah
    lo, hi = 0, 113
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if _OFFSETS[mid] <= index:
            lo = mid
        else:
            hi = mid - 1

    surah = lo + 1
    ayah = index - _OFFSETS[lo] + 1
    return surah, ayah


def get_surah_range(surah: int) -> Tuple[int, int]:
    """Return the inclusive sequential index range for a given surah.

    Args:
        surah: Surah number (1-114)

    Returns:
        Tuple of (first_index, last_index), both inclusive and 1-based

    Raises:
        ValueError: If surah is out of range
    """
    if not (1 <= surah <= 114):
        raise ValueError(f"Surah must be between 1 and 114, got {surah}")
    first = _OFFSETS[surah - 1]
    last = first + VERSE_COUNTS[surah - 1] - 1
    return first, last


def get_surah_metadata() -> Dict[int, Dict]:
    """Return a dictionary of surah metadata keyed by surah number.

    Returns:
        Dict mapping surah number -> {verse_count, first_index, last_index}
    """
    return {
        surah: {
            "verse_count": VERSE_COUNTS[surah - 1],
            "first_index": _OFFSETS[surah - 1],
            "last_index": _OFFSETS[surah - 1] + VERSE_COUNTS[surah - 1] - 1,
        }
        for surah in range(1, 115)
    }
