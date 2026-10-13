"""
Tests for VerseSimilarityEngine.

Uses small mock embeddings so the 128 MB production file is never loaded.
"""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import List

import numpy as np
import pytest

from data.quran.search.verse_similarity_engine import SearchResult, VerseSimilarityEngine


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

# 20 fake verses, 768-dim random embeddings, stored in the same JSON format
# as the real file: {"metadata": {...}, "data": {"Q1:1": [...], ...}}
NUM_MOCK_VERSES = 20
DIM = 768
_MOCK_VERSE_IDS = [f"Q{i}:{j}" for i in range(1, 5) for j in range(1, 6)][:NUM_MOCK_VERSES]


def _make_mock_json(tmp_path: Path) -> str:
    """Write a mock arabert_embeddings.json and return its path."""
    rng = np.random.default_rng(42)
    vectors = rng.standard_normal((NUM_MOCK_VERSES, DIM)).astype(np.float32)
    # Normalise so cosine sim behaves nicely
    norms = np.linalg.norm(vectors, axis=1, keepdims=True)
    vectors /= norms

    data = {vid: vectors[i].tolist() for i, vid in enumerate(_MOCK_VERSE_IDS)}
    payload = {
        "metadata": {
            "title": "Mock embeddings",
            "embedding_dimension": DIM,
        },
        "data": data,
    }

    path = tmp_path / "mock_arabert_embeddings.json"
    with open(path, "w") as fh:
        json.dump(payload, fh)
    return str(path)


@pytest.fixture()
def engine(tmp_path: Path) -> VerseSimilarityEngine:
    """A VerseSimilarityEngine backed by mock embeddings (no FAISS file)."""
    emb_path = _make_mock_json(tmp_path)
    index_path = str(tmp_path / "test_index.faiss")
    return VerseSimilarityEngine(emb_path, index_path=index_path)


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


class TestEngineLoading:
    def test_engine_loads_without_error(self, tmp_path: Path) -> None:
        """Engine initialises successfully from mock embeddings."""
        emb_path = _make_mock_json(tmp_path)
        eng = VerseSimilarityEngine(emb_path, index_path=str(tmp_path / "idx.faiss"))
        assert eng.verse_count == NUM_MOCK_VERSES

    def test_embedding_dimension(self, engine: VerseSimilarityEngine) -> None:
        """Engine reports correct embedding dimensionality."""
        assert engine.embedding_dim == DIM


class TestSearchByVerseId:
    def test_returns_top_k_results(self, engine: VerseSimilarityEngine) -> None:
        """search_by_verse_id returns exactly top_k results."""
        results = engine.search_by_verse_id("1:1", top_k=5)
        assert len(results) == 5

    def test_returns_search_result_objects(self, engine: VerseSimilarityEngine) -> None:
        """Results are SearchResult dataclass instances."""
        results = engine.search_by_verse_id("1:1", top_k=3)
        for r in results:
            assert isinstance(r, SearchResult)

    def test_results_sorted_by_similarity_descending(self, engine: VerseSimilarityEngine) -> None:
        """Similarity scores are in non-increasing order."""
        results = engine.search_by_verse_id("1:1", top_k=10)
        sims = [r.similarity for r in results]
        assert sims == sorted(sims, reverse=True), f"Not sorted: {sims}"

    def test_result_verse_ids_exist_in_dataset(self, engine: VerseSimilarityEngine) -> None:
        """All returned verse_ids correspond to known verses."""
        public_ids = {vid[1:] for vid in _MOCK_VERSE_IDS}  # strip 'Q'
        results = engine.search_by_verse_id("1:2", top_k=5)
        for r in results:
            assert r.verse_id in public_ids, f"Unknown verse_id in result: {r.verse_id}"

    def test_rank_is_1_based_and_sequential(self, engine: VerseSimilarityEngine) -> None:
        """Rank field starts at 1 and is sequential."""
        results = engine.search_by_verse_id("1:1", top_k=5)
        ranks = [r.rank for r in results]
        assert ranks == list(range(1, len(results) + 1))

    def test_self_search_returns_similarity_approx_1(self, engine: VerseSimilarityEngine) -> None:
        """A verse is most similar to itself (similarity ≈ 1.0)."""
        results = engine.search_by_verse_id("1:1", top_k=1)
        assert len(results) == 1
        assert results[0].similarity == pytest.approx(1.0, abs=1e-4)
        assert results[0].verse_id == "1:1"

    def test_unknown_verse_id_raises_key_error(self, engine: VerseSimilarityEngine) -> None:
        """Searching for a non-existent verse_id raises KeyError."""
        with pytest.raises(KeyError):
            engine.search_by_verse_id("999:999")


class TestGetVerseEmbedding:
    def test_returns_correct_shape(self, engine: VerseSimilarityEngine) -> None:
        """get_verse_embedding returns a (768,) array."""
        emb = engine.get_verse_embedding("1:1")
        assert emb is not None
        assert emb.shape == (DIM,)

    def test_returns_numpy_array(self, engine: VerseSimilarityEngine) -> None:
        """Return type is np.ndarray."""
        emb = engine.get_verse_embedding("1:1")
        assert isinstance(emb, np.ndarray)

    def test_returns_none_for_unknown_verse(self, engine: VerseSimilarityEngine) -> None:
        """get_verse_embedding returns None for unknown verse_id."""
        emb = engine.get_verse_embedding("999:1")
        assert emb is None

    def test_embedding_is_unit_norm(self, engine: VerseSimilarityEngine) -> None:
        """Stored embeddings are L2-normalised (norm ≈ 1.0)."""
        emb = engine.get_verse_embedding("2:1")
        assert emb is not None
        norm = float(np.linalg.norm(emb))
        assert norm == pytest.approx(1.0, abs=1e-5)

    def test_q_prefix_and_no_prefix_equivalent(self, engine: VerseSimilarityEngine) -> None:
        """Verse IDs with and without 'Q' prefix are treated identically."""
        emb_no_prefix = engine.get_verse_embedding("1:1")
        emb_q_prefix = engine.get_verse_embedding("Q1:1")
        assert emb_no_prefix is not None
        assert emb_q_prefix is not None
        np.testing.assert_array_equal(emb_no_prefix, emb_q_prefix)


class TestSearchByEmbedding:
    def test_works_with_arbitrary_vector(self, engine: VerseSimilarityEngine) -> None:
        """search_by_embedding accepts an arbitrary numpy vector."""
        rng = np.random.default_rng(0)
        query = rng.standard_normal(DIM).astype(np.float32)
        results = engine.search_by_embedding(query, top_k=5)
        assert len(results) == 5

    def test_results_sorted_descending(self, engine: VerseSimilarityEngine) -> None:
        """Results from search_by_embedding are sorted by similarity."""
        rng = np.random.default_rng(7)
        query = rng.standard_normal(DIM).astype(np.float32)
        results = engine.search_by_embedding(query, top_k=8)
        sims = [r.similarity for r in results]
        assert sims == sorted(sims, reverse=True)

    def test_known_vector_returns_correct_verse(self, engine: VerseSimilarityEngine) -> None:
        """Passing the exact embedding of a verse as query returns that verse first."""
        emb = engine.get_verse_embedding("3:1")
        assert emb is not None
        results = engine.search_by_embedding(emb, top_k=1)
        assert results[0].verse_id == "3:1"
        assert results[0].similarity == pytest.approx(1.0, abs=1e-4)

    def test_2d_input_accepted(self, engine: VerseSimilarityEngine) -> None:
        """search_by_embedding handles (1, 768) shaped input gracefully."""
        rng = np.random.default_rng(99)
        query = rng.standard_normal((1, DIM)).astype(np.float32)
        results = engine.search_by_embedding(query, top_k=3)
        assert len(results) == 3


class TestEdgeCases:
    def test_empty_corpus_raises(self, tmp_path: Path) -> None:
        """Empty embedding file should raise ValueError."""
        payload = {"metadata": {}, "data": {}}
        path = tmp_path / "empty_embeddings.json"
        with open(path, "w") as fh:
            json.dump(payload, fh)
        with pytest.raises(ValueError, match="no verse data"):
            VerseSimilarityEngine(str(path), index_path=str(tmp_path / "idx.faiss"))

    def test_top_k_larger_than_corpus_is_clamped(self, tmp_path: Path) -> None:
        """Requesting more results than corpus size should silently return all available."""
        emb_path = _make_mock_json(tmp_path)
        eng = VerseSimilarityEngine(emb_path, index_path=str(tmp_path / "idx.faiss"))
        results = eng.search_by_verse_id("1:1", top_k=NUM_MOCK_VERSES + 100)
        assert len(results) == NUM_MOCK_VERSES

    def test_faiss_index_reload_produces_same_results(self, tmp_path: Path) -> None:
        """Reloading a saved FAISS index should give identical results to a fresh build."""
        try:
            import faiss  # noqa: F401
        except ImportError:
            pytest.skip("FAISS not installed")

        emb_path = _make_mock_json(tmp_path)
        index_path = str(tmp_path / "shared_index.faiss")

        # First engine builds and saves the index
        eng1 = VerseSimilarityEngine(emb_path, index_path=index_path)
        results1 = eng1.search_by_verse_id("1:1", top_k=5)

        # Second engine loads the existing index from disk
        eng2 = VerseSimilarityEngine(emb_path, index_path=index_path)
        results2 = eng2.search_by_verse_id("1:1", top_k=5)

        assert [r.verse_id for r in results1] == [r.verse_id for r in results2]
        for r1, r2 in zip(results1, results2):
            assert r1.similarity == pytest.approx(r2.similarity, abs=1e-5)


class TestSearchByText:
    def test_raises_not_implemented_without_transformers(
        self, engine: VerseSimilarityEngine
    ) -> None:
        """search_by_text raises NotImplementedError when transformers is unavailable."""
        import unittest.mock as mock

        # Patch the import inside the method so transformers appears missing
        import builtins
        real_import = builtins.__import__

        def blocked_import(name, *args, **kwargs):
            if name in ("transformers", "torch"):
                raise ImportError(f"Blocked: {name}")
            return real_import(name, *args, **kwargs)

        with mock.patch("builtins.__import__", side_effect=blocked_import):
            with pytest.raises(NotImplementedError):
                engine.search_by_text("بسم الله الرحمن الرحيم")
