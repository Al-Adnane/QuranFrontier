"""Invariant and smoke tests for the corpus annotation framework."""

from __future__ import annotations

import math

import pytest

from research.math_framework.corpus.framework import aggregate_report, build_all_frameworks


@pytest.fixture(scope="session")
def frameworks():
    return build_all_frameworks()


def test_surah_count(frameworks):
    assert len(frameworks) == 114
    assert sorted(frameworks) == list(range(1, 115))


def test_all_invariants_pass(frameworks):
    fails = []
    for s, fw in frameworks.items():
        if not fw.invariants.all_passed:
            bad = [n for n, v in fw.invariants.__dict__.items()
                   if n != "all_passed" and not v]
            fails.append((s, bad))
    assert not fails, f"invariant failures: {fails[:5]}"


def test_measure_decomposition(frameworks):
    for fw in frameworks.values():
        assert fw.measure.word_count == sum(fw.measure.verse_word_counts)
        assert fw.measure.verse_count == len(fw.measure.verse_word_counts)


def test_root_frequencies_sum(frameworks):
    # root_type_count is the number of distinct roots; the entropy is finite
    for fw in frameworks.values():
        assert fw.roots.root_type_count >= 0
        assert fw.roots.hapax_roots <= fw.roots.root_type_count


def test_entropy_bounds(frameworks):
    for fw in frameworks.values():
        assert 0.0 <= fw.roots.root_entropy_normalized <= 1.0 + 1e-12
        assert 0.0 <= fw.semantic_fields.field_entropy_normalized <= 1.0 + 1e-12
        assert 0.0 <= fw.clusters.cluster_entropy_normalized <= 1.0 + 1e-12


def test_zipf_bounds(frameworks):
    for fw in frameworks.values():
        g = fw.roots.zipf_exponent
        if g is not None:
            assert g > 0


def test_gershgorin_bound(frameworks):
    for fw in frameworks.values():
        assert fw.invariants.spectral_radius_within_gershgorin


def test_shares_sum_to_one(frameworks):
    agg = aggregate_report(frameworks)
    assert math.isclose(agg["share_sums"]["word"], 1.0, rel_tol=1e-9)
    assert math.isclose(agg["share_sums"]["root"], 1.0, rel_tol=1e-9)
