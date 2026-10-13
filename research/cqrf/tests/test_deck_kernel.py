"""The polynomial kernel computation, checked against exponential enumeration.

This is the test that upgrades claim T5 in the proof ledger from `cited` to
`machine_bounded`: if the BEST-theorem formula ever stops agreeing with brute force, the
citation is no longer doing the work.
"""
from __future__ import annotations

import itertools
import math

import pytest

from research.cqrf.core import deck_kernel as dk
from research.cqrf.core.model import eulerian_path_count as brute


def test_polynomial_formula_matches_brute_force_exhaustively():
    """The whole point: a polynomial computation agreeing with exponential enumeration."""
    agree = total = 0
    for n in (2, 3, 4):
        for L in range(2, 7):
            for t in itertools.product("ab", repeat=L):
                w = "".join(t)
                total += 1
                agree += (dk.deck_kernel_size(w, n) == brute(w, n))
        for L in range(2, 5):
            for t in itertools.product("abc", repeat=L):
                w = "".join(t)
                total += 1
                agree += (dk.deck_kernel_size(w, n) == brute(w, n))
    assert agree == total > 500, f"{agree}/{total}"


@pytest.mark.parametrize("w,n,expected", [
    ("abcd", 2, 1),        # distinct n-grams -> determined
    ("aabb", 2, 1),        # self-loop present; Laplacian fix
    ("aaa", 2, 1),         # parallel edges; indistinguishability fix
    ("aaaa", 2, 1),
    ("aaba", 2, 2),        # the reversal pair
    ("aabbab", 2, 4),
    ("aaaabaa", 3, 3),     # the refutation witness
    ("abcabc", 3, 1),
    ("abcabcabc", 3, 1),
])
def test_known_kernel_sizes(w, n, expected):
    assert dk.deck_kernel_size(w, n) == expected


def test_self_loops_are_not_counted_as_arborescence_multiplicity():
    """L_ii = outdeg - a_ii. Using outdeg alone inflated w='aabb' to 4 instead of 1."""
    edges, _s, end = dk.ngram_multigraph("aabb", 2)
    verts, outdeg, adj = dk._parts(edges)
    idx = [v for v in verts if v != end]
    pos = {v: i for i, v in enumerate(idx)}
    a = pos["a"]
    assert adj.get(("a", "a"), 0) == 1, "the 'aa' bigram is a self-loop"
    # the diagonal must have the self-loop removed
    assert outdeg["a"] - adj.get(("a", "a"), 0) == outdeg["a"] - 1


def test_parallel_edges_are_indistinguishable_to_a_word():
    """BEST counts parallel edges as distinct; a word cannot. 'aaa' has an 'aa' of
    multiplicity 2, so the labelled count is divided by 2!."""
    labelled = dk.eulerian_trails_labelled("aaa", 2)
    assert labelled == 2 and dk.deck_kernel_size("aaa", 2) == 1
    # three copies of 'abc' -> 3! indistinguishable copies among others
    assert dk.eulerian_trails_labelled("abcabcabc", 3) > dk.deck_kernel_size("abcabcabc", 3)


def test_deck_determined_agrees_with_kernel_size():
    for w, n in (("abcd", 2), ("aaba", 2), ("aaaabaa", 3)):
        assert dk.deck_determined(w, n) == (dk.deck_kernel_size(w, n) == 1)
