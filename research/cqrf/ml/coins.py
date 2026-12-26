"""c(d): the fewest coins that sum to exactly d.

A letter of abjad value a contributes one coin worth a - 1, so for a verse with letter count
ell and abjad weight alpha, c(alpha - ell) is the fewest letters that can carry the excess.
"""
from __future__ import annotations

from typing import List, Sequence


def coin_minima(d_max: int, coins: Sequence[int]) -> List[int]:
    """[c(0), ..., c(d_max)] for the given coin values."""
    c = [0] + [10 ** 9] * d_max
    for e in coins:
        for x in range(e, d_max + 1):
            c[x] = min(c[x], c[x - e] + 1)
    return c
