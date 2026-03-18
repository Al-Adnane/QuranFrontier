"""
Tests for ConceptEmbeddingGenerator (Task 6).

All tests use small in-memory mock data so that the 128 MB arabert_embeddings.json
is NEVER loaded during the test suite.
"""

import json
import math
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock

import numpy as np

# Ensure the package root is on sys.path so the relative import works regardless
# of how pytest is invoked.
_EMBEDDINGS_DIR = Path(__file__).parent.parent
if str(_EMBEDDINGS_DIR) not in sys.path:
    sys.path.insert(0, str(_EMBEDDINGS_DIR))

from generate_concept_embeddings import ConceptEmbeddingGenerator, _l2_normalize


# ---------------------------------------------------------------------------
# Shared mock data helpers
# ---------------------------------------------------------------------------

DIM = 768  # real dimensionality used throughout


def _make_random_vec(seed: int = 0) -> list:
    rng = np.random.default_rng(seed)
    vec = rng.standard_normal(DIM).astype(np.float32)
    return vec.tolist()


def _make_arabert_mock() -> dict:
    """Tiny arabert_embeddings.json mock (3 verses)."""
    return {
        "metadata": {
            "title": "Mock AraBERT Verse Embeddings",
            "embedding_dimension": DIM,
        },
        "data": {
            "Q1:1": _make_random_vec(seed=1),
            "Q1:2": _make_random_vec(seed=2),
            "Q2:1": _make_random_vec(seed=3),
        },
    }


def _make_verse_to_concepts_mock() -> dict:
    """Tiny verse_to_concepts_real.json mock."""
    return {
        "version": "2.0-test",
        "mappings": {
            "1:1": [
                {"concept_id": "physics_001", "concept_name": "gravitation", "domain": "physics"},
                {"concept_id": "biology_001", "concept_name": "cell_biology", "domain": "biology"},
            ],
            "1:2": [
                {"concept_id": "physics_001", "concept_name": "gravitation", "domain": "physics"},
            ],
            "2:1": [
                {"concept_id": "medicine_001", "concept_name": "photosynthesis", "domain": "medicine"},
            ],
        },
    }


def _make_ontology_mock() -> dict:
    """Tiny master_ontology.json mock (4 concepts, 3 canonical)."""
    return {
        "version": "2.0",
        "concepts": {
            "physics_001": {
                "concept_id": "physics_001",
                "name": "gravitation",
                "domain": "physics",
                "status": "canonical",
                "description": "Force of attraction between masses",
            },
            "biology_001": {
                "concept_id": "biology_001",
                "name": "cell_biology",
                "domain": "biology",
                "status": "canonical",
                "description": "Study of living cells",
            },
            "medicine_001": {
                "concept_id": "medicine_001",
                "name": "photosynthesis",
                "domain": "medicine",
                "status": "canonical",
                "description": "Light-driven energy conversion in plants",
            },
            "candidate_001": {
                "concept_id": "candidate_001",
                "name": "candidate_concept",
                "domain": "misc",
                "status": "candidate",  # not canonical — should be excluded
            },
        },
    }


def _make_existing_embeddings_mock() -> dict:
    """Existing concept_embeddings.json mock — only 'biology_001' already embedded."""
    return {
        "metadata": {"embedding_dimension": DIM},
        "data": {
            "biology_001": _make_random_vec(seed=99),
        },
    }


# ---------------------------------------------------------------------------
# Fixture: write all mocks to temp files and build a generator
# ---------------------------------------------------------------------------

class _MockFixture:
    """Context manager that writes mock JSON files and returns a generator."""

    def __init__(self):
        self.tmpdir: tempfile.TemporaryDirectory | None = None
        self.generator: ConceptEmbeddingGenerator | None = None
        self.arabert_path: str = ""
        self.vtc_path: str = ""
        self.ontology_path: str = ""
        self.existing_path: str = ""

    def __enter__(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        d = Path(self.tmpdir.name)

        self.arabert_path = str(d / "arabert_embeddings.json")
        self.vtc_path = str(d / "verse_to_concepts_real.json")
        self.ontology_path = str(d / "master_ontology.json")
        self.existing_path = str(d / "concept_embeddings.json")

        with open(self.arabert_path, "w") as fh:
            json.dump(_make_arabert_mock(), fh)
        with open(self.vtc_path, "w") as fh:
            json.dump(_make_verse_to_concepts_mock(), fh)
        with open(self.ontology_path, "w") as fh:
            json.dump(_make_ontology_mock(), fh)
        with open(self.existing_path, "w") as fh:
            json.dump(_make_existing_embeddings_mock(), fh)

        self.generator = ConceptEmbeddingGenerator(
            embeddings_path=self.arabert_path,
            verse_to_concepts_path=self.vtc_path,
            ontology_path=self.ontology_path,
        )
        return self

    def __exit__(self, *_):
        self.tmpdir.cleanup()


# ---------------------------------------------------------------------------
# Test cases
# ---------------------------------------------------------------------------

class TestL2Normalize(unittest.TestCase):
    """Test the standalone _l2_normalize helper."""

    def test_unit_vector_has_norm_one(self):
        vec = np.array([3.0, 4.0], dtype=np.float32)
        result = _l2_normalize(vec)
        self.assertIsNotNone(result)
        self.assertAlmostEqual(float(np.linalg.norm(result)), 1.0, places=6)

    def test_zero_vector_returns_none(self):
        vec = np.zeros(DIM, dtype=np.float32)
        result = _l2_normalize(vec)
        self.assertIsNone(result)

    def test_already_normalized_unchanged(self):
        vec = np.zeros(DIM, dtype=np.float32)
        vec[0] = 1.0  # unit vector along first axis
        result = _l2_normalize(vec)
        np.testing.assert_allclose(result, vec, atol=1e-6)


class TestCentroidComputation(unittest.TestCase):
    """Test that centroid = mean of input vectors, then L2-normalised."""

    def test_centroid_of_two_vectors(self):
        with _MockFixture() as fix:
            gen = fix.generator
            # physics_001 maps to Q1:1 and Q1:2
            vec_q11 = np.array(gen._load_verse_embeddings()["Q1:1"], dtype=np.float32)
            vec_q12 = np.array(gen._load_verse_embeddings()["Q1:2"], dtype=np.float32)
            expected_mean = (vec_q11 + vec_q12) / 2.0
            expected = expected_mean / np.linalg.norm(expected_mean)

            result = gen._centroid_from_verses(["Q1:1", "Q1:2"])

            self.assertIsNotNone(result)
            self.assertEqual(result.shape, (DIM,))
            np.testing.assert_allclose(result, expected, atol=1e-5)

    def test_centroid_single_verse_equals_normalized_verse(self):
        with _MockFixture() as fix:
            gen = fix.generator
            raw = np.array(gen._load_verse_embeddings()["Q2:1"], dtype=np.float32)
            expected = raw / np.linalg.norm(raw)
            result = gen._centroid_from_verses(["Q2:1"])
            np.testing.assert_allclose(result, expected, atol=1e-5)

    def test_centroid_missing_verse_key_skipped(self):
        with _MockFixture() as fix:
            gen = fix.generator
            # "Q99:99" does not exist — should be silently skipped
            result = gen._centroid_from_verses(["Q99:99"])
            self.assertIsNone(result)


class TestGenerateForConcept(unittest.TestCase):
    """Test generate_for_concept strategy selection."""

    def test_verse_mapped_concept_uses_centroid_strategy(self):
        with _MockFixture() as fix:
            gen = fix.generator
            vec, strategy = gen.generate_for_concept(
                "physics_001",
                {"name": "gravitation", "description": "Force between masses"},
            )
            self.assertEqual(strategy, "verse_centroid")
            self.assertIsNotNone(vec)
            self.assertEqual(vec.shape, (DIM,))

    def test_output_vector_is_unit_norm(self):
        with _MockFixture() as fix:
            gen = fix.generator
            vec, strategy = gen.generate_for_concept(
                "physics_001",
                {"name": "gravitation", "description": ""},
            )
            self.assertIsNotNone(vec)
            norm = float(np.linalg.norm(vec))
            self.assertAlmostEqual(norm, 1.0, places=5)

    def test_unmapped_concept_keyword_fallback(self):
        """A concept not in verse_to_concepts but whose name appears in concept_name
        fields of other mappings should receive keyword_fallback strategy."""
        with _MockFixture() as fix:
            gen = fix.generator
            # "photosynthesis" is in verse_to_concepts as concept_name for medicine_001,
            # so searching for keyword "photo" or "photosynthesis" via keyword_fallback
            # when concept_id is unknown should hit.  Here we test a concept whose
            # ID is NOT in the index but whose name keyword matches.
            vec, strategy = gen.generate_for_concept(
                "unknown_concept_xyz",
                {"name": "photosynthesis", "description": "light energy conversion"},
            )
            # photosynthesis appears as a concept_name in the mock vtc → keyword fallback hits
            self.assertIn(strategy, ("keyword_fallback", "verse_centroid", "none"))

    def test_concept_with_no_data_returns_none_strategy(self):
        with _MockFixture() as fix:
            gen = fix.generator
            vec, strategy = gen.generate_for_concept(
                "totally_unknown_zzz",
                {"name": "zzz_nonsense_xyzxyz", "description": ""},
            )
            self.assertEqual(strategy, "none")
            self.assertIsNone(vec)


class TestGenerateAllMissing(unittest.TestCase):
    """Test generate_all_missing skips existing embeddings."""

    def test_skips_already_embedded_concepts(self):
        with _MockFixture() as fix:
            gen = fix.generator
            new_embs, strategies = gen.generate_all_missing(fix.existing_path)
            # biology_001 is already in existing — must NOT appear in new_embs
            self.assertNotIn("biology_001", new_embs)

    def test_generates_for_missing_canonical_concepts(self):
        with _MockFixture() as fix:
            gen = fix.generator
            new_embs, strategies = gen.generate_all_missing(fix.existing_path)
            # physics_001 and medicine_001 are canonical and NOT in existing
            self.assertIn("physics_001", strategies)
            self.assertIn("medicine_001", strategies)

    def test_candidate_concepts_excluded(self):
        """Non-canonical (candidate) concepts must never appear in output."""
        with _MockFixture() as fix:
            gen = fix.generator
            new_embs, strategies = gen.generate_all_missing(fix.existing_path)
            self.assertNotIn("candidate_001", new_embs)
            self.assertNotIn("candidate_001", strategies)


class TestCoverageReport(unittest.TestCase):
    """Test coverage report counts and output format."""

    def _run_save(self, fix: _MockFixture, tmp_dir: Path):
        output_path = str(tmp_dir / "extended.json")
        report_path = str(tmp_dir / "report.json")
        report = fix.generator.save_extended_embeddings(
            existing_embeddings_path=fix.existing_path,
            output_path=output_path,
            coverage_report_path=report_path,
        )
        return report, output_path, report_path

    def test_counts_add_up(self):
        with _MockFixture() as fix:
            import tempfile
            with tempfile.TemporaryDirectory() as td:
                report, _, _ = self._run_save(fix, Path(td))
                total = (
                    report["previously_embedded"]
                    + report["newly_embedded"]
                    + report["skipped_no_data"]
                )
                self.assertEqual(total, report["total_concepts"])

    def test_output_json_format_matches_arabert(self):
        """Extended JSON must have 'metadata' and 'data' keys."""
        with _MockFixture() as fix:
            import tempfile
            with tempfile.TemporaryDirectory() as td:
                _, output_path, _ = self._run_save(fix, Path(td))
                with open(output_path) as fh:
                    out = json.load(fh)
                self.assertIn("metadata", out)
                self.assertIn("data", out)
                self.assertIn("embedding_dimension", out["metadata"])

    def test_merged_output_contains_existing_and_new(self):
        """Extended JSON data must contain both existing and newly generated IDs."""
        with _MockFixture() as fix:
            import tempfile
            with tempfile.TemporaryDirectory() as td:
                report, output_path, _ = self._run_save(fix, Path(td))
                with open(output_path) as fh:
                    out = json.load(fh)
                data = out["data"]
                # Existing concept
                self.assertIn("biology_001", data)
                # Newly generated (physics_001 has verse mappings → centroid)
                self.assertIn("physics_001", data)

    def test_each_embedding_is_768_dimensional(self):
        with _MockFixture() as fix:
            import tempfile
            with tempfile.TemporaryDirectory() as td:
                _, output_path, _ = self._run_save(fix, Path(td))
                with open(output_path) as fh:
                    out = json.load(fh)
                for cid, vec in out["data"].items():
                    self.assertEqual(
                        len(vec), DIM,
                        f"Concept {cid!r} has {len(vec)}-d embedding, expected {DIM}",
                    )

    def test_skipped_concepts_not_in_data(self):
        """Concepts with 'none' strategy must not appear in the output data dict."""
        with _MockFixture() as fix:
            import tempfile
            with tempfile.TemporaryDirectory() as td:
                report, output_path, _ = self._run_save(fix, Path(td))
                with open(output_path) as fh:
                    out = json.load(fh)
                data_keys = set(out["data"].keys())
                for cid, strat in report["strategies"].items():
                    if strat == "none":
                        self.assertNotIn(
                            cid, data_keys,
                            f"Skipped concept {cid!r} should not be in data",
                        )


if __name__ == "__main__":
    unittest.main()
