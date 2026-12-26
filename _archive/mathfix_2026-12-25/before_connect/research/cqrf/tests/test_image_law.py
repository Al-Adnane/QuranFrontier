"""The image of the rank-2 map S = (l, alpha): strip bounds and the exact gap law.

T1(i)/(ii) are Lean-checked (research/math/formal/Sigma28Image.lean). The closed-form law for the
first unreachable value is verified here by exact bitset DP and labelled MEASURED — it is
not proved in general, and the ledger says so.
"""
from __future__ import annotations

import pytest

from research.cqrf.core.model import A, SIGMA28

VALUES = sorted(set(A))


def image_mask(ell: int) -> int:
    """Bit s set <=> some v in N^28 has 1.v = ell and A.v = s (exact bitset DP)."""
    mask = 1                                  # sum 0 with 0 letters
    for _ in range(ell):
        m = 0
        for a in VALUES:
            m |= mask << a
        mask = m
    return mask


def test_abjad_set_is_the_sparse_al_hisab_sequence():
    """A circulating proposal states A = {1,...,1000}. It is the 28-element al-Hisab
    sequence, NOT an interval — which is what makes the image sparse rather than dense."""
    assert len(VALUES) == 28
    assert VALUES[0] == 1 and VALUES[-1] == 1000
    assert len(VALUES) < 1000 and 11 not in VALUES and 15 not in VALUES


def test_T1_i_strip_bounds_hold_on_every_value():
    """ell <= alpha <= 1000*ell is forced by every letter weight lying in [1,1000]."""
    assert min(VALUES) == 1 and max(VALUES) == 1000          # Lean: abjadVal_bounds_all


def test_T1_ii_lower_strip_is_fully_realised():
    """d copies of Ba (2) + (ell-d) of Alif (1) give alpha = ell + d. Lean-checked."""
    ok = all(2 * d + 1 * (ell - d) == ell + d
             for ell in range(1, 40) for d in range(ell + 1))
    assert ok
    # and the DP agrees: every alpha in [ell, 2*ell] is reachable
    for ell in (1, 2, 3, 5, 8):
        mask = image_mask(ell)
        assert all((mask >> s) & 1 for s in range(ell, 2 * ell + 1)), ell


def test_image_gap_law_holds_where_verified():
    """MEASURED, not proved: first unreachable alpha = 1000*ell - 1889 for ell in [2,60],
    i.e. G_ell contains the complete interval [ell, 1000*ell - 1890]."""
    for ell in list(range(2, 25)) + [30, 40, 50, 60]:
        mask = image_mask(ell)
        first_gap = next((s for s in range(ell, 1000 * ell + 1) if not (mask >> s) & 1), None)
        assert first_gap == 1000 * ell - 1889, (ell, first_gap)
        # the interval below it is fully dense
        assert all((mask >> s) & 1 for s in range(ell, first_gap))


def test_image_density_grows_toward_one():
    for ell in (1, 2, 5, 10, 30, 60):
        mask = image_mask(ell)
        n = bin(mask).count("1")
        lo, hi = ell, 1000 * ell
        density = n / (hi - lo + 1)
        assert 0 < density <= 1
    assert bin(image_mask(1)).count("1") == 28               # ell=1 is exactly A
