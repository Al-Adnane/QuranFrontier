"""Breadth: the model covers every surah, and each layer declares its own coverage."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

DATA = Path(__file__).resolve().parents[1] / "data"
INDEX = DATA / "quran_index.json"


@pytest.fixture(scope="module")
def idx():
    if not INDEX.exists():
        pytest.skip("run `python3 -m cqrf.tools.build_corpus --all` first")
    return json.loads(INDEX.read_text(encoding="utf-8"))


def test_every_surah_is_built(idx):
    assert idx["surahCount"] == 114
    assert idx["failed"] == {}
    assert set(map(int, idx["surahs"])) == set(range(1, 115))
    assert idx["totals"]["verses"] == 6236


def test_offline_layers_are_complete_for_every_verse(idx):
    """L1 text and the structural L4 layers need no network, so they must cover
    all 6,236 verses. A gap here is a build bug, not a data gap."""
    for layer in ("L1_text", "L4_parikh", "L4_ngram", "L4_nullBaselines"):
        assert idx["totals"][layer] == 6236, layer


def test_network_layers_declare_partial_coverage(idx):
    """L2 (tafsīr spans) and L4 roots depend on fetches. What must hold is not that some
    are missing, but that each surah's provenance HONESTLY says where its roots came
    from — never the letter-split pseudo-root table."""
    t = idx["totals"]
    assert t["L2_located"] <= t["L2_citations"]
    assert 0 <= t["L4_roots"] <= 6236
    for su, v in idx["surahs"].items():
        st = v["L4_rootsStatus"]
        if v["L4_roots"] == 0:
            assert st == "unfetched", (su, st)
        else:
            assert st == "unfetched" or st.startswith("research/science/ops/artifacts/output/qurancom_morphology_"), (su, st)
    # the bad source must never appear
    assert all("word_corpus" not in str(v["L4_rootsStatus"]) for v in idx["surahs"].values())


def test_reception_is_meaningful_across_the_corpus(idx):
    """The status machine must discriminate: a corpus where every verse is the same
    status would be the v4.7 constant again."""
    from collections import Counter
    st = Counter()
    for v in idx["surahs"].values():
        for k, c in (v["L2_receptionStatus"] or {}).items():
            st[k] += c
    assert sum(st.values()) == 6236
    assert len(st) >= 2, f"status is a constant: {dict(st)}"
    assert st["EPISTEMIC_SILENCE"] > 0, "unfetched surahs must report silence"


def test_per_surah_hash_is_recorded(idx):
    for su, v in idx["surahs"].items():
        assert len(v["datasetSha256"]) == 64, su
