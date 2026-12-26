"""QuranInterlingua: every verse maps to a typed graph embodying all 51 sciences."""
import pytest

from research.cqrf.core.discipline_map import TAXONOMY
from research.cqrf.core.guardrails import assert_epistemologically_safe
from research.cqrf.ml.quran_interlingua import (build_for_surah, section)


@pytest.fixture(scope="module")
def graph():
    return build_for_surah(2)


def test_graph_is_present_and_hash_pinned(graph):
    assert graph["objectType"] == "QuranInterlinguaGraph"
    assert graph["meta"]["verseCount"] == 286
    assert graph["graphSignature"]


def test_all_51_sciences_are_nodes(graph):
    science_nodes = [n for n in graph["nodes"].values() if n["type"] == "science"]
    assert len(science_nodes) == len(TAXONOMY)
    assert {n["payload"]["layer"] for n in science_nodes} == set(range(1, 11))


def test_every_verse_connects_to_every_science(graph):
    verse_ids = {n["id"] for n in graph["nodes"].values() if n["type"] == "verse"}
    science_ids = {n["id"] for n in graph["nodes"].values() if n["type"] == "science"}
    for vid in verse_ids:
        targets = {e["target"] for e in graph["edges"]
                   if e["source"] == vid and e["relation"] == "has_science"}
        assert targets == science_ids, vid


def test_evidence_edges_exist_for_many_sciences(graph):
    evidence_targets = {e["target"] for e in graph["edges"]
                        if e["relation"] == "has_evidence"}
    assert len(evidence_targets) > 100
    science_hits = {e["target"] for e in graph["edges"]
                    if e["relation"] == "evidences"}
    assert len(science_hits) >= 15


def test_graph_is_epistemologically_safe(graph):
    assert_epistemologically_safe(graph)


def test_section_returns_sourced_evidence(graph):
    s = section(graph, "2:255")
    assert s, "2:255 should have evidence"
    for science_id, evidence_ids in s.items():
        assert science_id.startswith("science:")
        assert evidence_ids
        for ev in evidence_ids:
            assert ev in graph["nodes"]


def test_rebuild_is_deterministic(graph):
    again = build_for_surah(2)
    assert again["graphSignature"] == graph["graphSignature"]
