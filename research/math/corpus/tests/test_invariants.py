"""Invariant and smoke tests for the corpus annotation framework."""

from __future__ import annotations

import math

import pytest

from research.math.corpus.framework import aggregate_report, build_all_frameworks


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
        assert fw.semantic_fields is None          # no valid source: absent, never zero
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


def test_counts_match_the_morphology_files(frameworks):
    """Expected values are read straight from the source JSON."""
    import json
    from collections import Counter
    from research.math.quran._paths import ARTIFACTS_OUT
    every = Counter()
    for s, fw in frameworks.items():
        doc = json.loads((ARTIFACTS_OUT / f"qurancom_morphology_{s:03d}.json").read_text(encoding="utf-8"))
        ws = [w for v in doc["verses"].values() for w in v["words"]]
        roots = Counter(w["root"] for w in ws if w["root"])
        every += roots
        assert fw.measure.word_count == len(ws)
        assert fw.roots.root_type_count == len(roots)
        assert fw.roots.hapax_roots == sum(1 for n in roots.values() if n == 1)
        assert fw.morphology.rootless_token_count == len(ws) - sum(roots.values())
    assert sum(fw.measure.word_count for fw in frameworks.values()) == 77429
    assert len(every) == 1642
