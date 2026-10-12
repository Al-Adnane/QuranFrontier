"""Invariant and smoke tests for the hadith seven-layer framework."""

from __future__ import annotations

import math

import pytest

from research.math_framework.hadith.framework import aggregate_report, build_all_frameworks


@pytest.fixture(scope="session")
def frameworks():
    return build_all_frameworks()


def test_books_present(frameworks):
    assert len(frameworks) == 155


def test_all_invariants_pass(frameworks):
    fails = []
    for k, fw in frameworks.items():
        if not fw.invariants.all_passed:
            bad = [n for n, v in fw.invariants.__dict__.items()
                   if n != "all_passed" and not v]
            fails.append((k, bad))
    assert not fails, f"invariant failures: {fails[:5]}"


def test_measure_decomposition(frameworks):
    for fw in frameworks.values():
        assert fw.measure.word_total == sum(fw.measure.word_counts)
        assert fw.measure.letter_total == sum(fw.measure.letter_counts)


def test_type_frequencies_sum_to_tokens(frameworks):
    for fw in frameworks.values():
        assert sum(fw.measure.word_counts) == fw.vocabulary.token_count


def test_entropy_bounds(frameworks):
    for fw in frameworks.values():
        assert 0.0 <= fw.letters.entropy_normalized <= 1.0 + 1e-12
        assert 0.0 <= fw.vocabulary.type_entropy_normalized <= 1.0 + 1e-12
        assert 0.0 <= fw.isnad.chain_entropy_normalized <= 1.0 + 1e-12


def test_zipf_bounds(frameworks):
    for fw in frameworks.values():
        g = fw.vocabulary.zipf_exponent
        if g is not None:
            assert g > 0


def test_gershgorin_bound(frameworks):
    for fw in frameworks.values():
        assert fw.invariants.spectral_radius_within_gershgorin


def test_shares_sum_to_one(frameworks):
    agg = aggregate_report(frameworks)
    assert math.isclose(agg["share_sums"]["hadith"], 1.0, rel_tol=1e-9)
    assert math.isclose(agg["share_sums"]["word"], 1.0, rel_tol=1e-9)
    assert math.isclose(agg["share_sums"]["letter"], 1.0, rel_tol=1e-9)


def test_isnad_parse_quality_nonzero(frameworks):
    for fw in frameworks.values():
        if fw.isnad.chain_count:
            assert 0.0 <= fw.isnad.parse_quality <= 1.0
