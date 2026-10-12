"""
Tests for reconcile_ontology.py

Uses mock data (small dicts) — does NOT load actual large files.
"""

import json
import sys
from pathlib import Path
from typing import Any, Dict
from unittest.mock import MagicMock, patch

import pytest

# Make sure the module is importable
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from reconcile_ontology import OntologyReconciler


# ---------------------------------------------------------------------------
# Mock data fixtures
# ---------------------------------------------------------------------------

MOCK_EMBEDDINGS = {
    "metadata": {
        "title": "AraBERT Concept Embeddings",
        "embedding_dimension": 768,
    },
    "data": {
        "mercy": [0.1, 0.2, 0.3],
        "guidance": [0.4, 0.5, 0.6],
        "creation": [0.7, 0.8, 0.9],
    },
}

MOCK_KG_MAPPINGS = {
    "metadata": {
        "total_concepts": 400,
        "mapped_verses": 3500,
    },
    "mappings": [
        {
            "verse_id": "1:1",
            "concept_ids": ["concept_0", "concept_1", "concept_2"],
            "themes": ["theology"],
        },
        {
            "verse_id": "2:255",
            "concept_ids": ["concept_0", "concept_3"],
            "themes": ["theology"],
        },
    ],
}

MOCK_DOMAIN_MAPPINGS = {
    "metadata": {"version": "1.0"},
    "global_statistics": {
        "total_concepts": 10,
        "total_domains": 2,
    },
    "domains": {
        "physics": {
            "name": "Physics",
            "concept_count": 3,
            "tier_distribution": {"empirical": 3},
            "key_areas": ["gravitation"],
        },
        "biology": {
            "name": "Biology",
            "concept_count": 2,
            "tier_distribution": {"empirical": 2},
            "key_areas": ["cell"],
        },
    },
}

MOCK_SCIENTIFIC_CONCEPTS = {
    "metadata": {
        "version": "1.1",
        "total_concepts": 5,
        "domains": ["physics", "biology"],
    },
    "concepts": [
        {
            "id": "physics_001",
            "name": "gravitation",
            "domain": "physics",
            "tier": 1,
            "definition": "The force of attraction between masses",
            "quranic_references": ["21:33"],
        },
        {
            "id": "physics_002",
            "name": "expansion",
            "domain": "physics",
            "tier": 1,
            "definition": "Expansion of the universe",
            "quranic_references": ["51:47"],
        },
        {
            "id": "biology_001",
            "name": "creation",
            "domain": "biology",
            "tier": 1,
            "definition": "Origin of life",
            "quranic_references": ["2:30"],
        },
        {
            "id": "biology_002",
            "name": "cell",
            "domain": "biology",
            "tier": 2,
            "definition": "Fundamental unit of life",
            "quranic_references": [],
        },
        {
            "id": "physics_003",
            "name": "electromagnetism",
            "domain": "physics",
            "tier": 1,
            "definition": "Electromagnetic force",
            "quranic_references": [],
        },
    ],
}

MOCK_VERSE_TO_CONCEPTS = {
    "metadata": {
        "total_concepts": 5,
        "verses_with_concepts": 2,
    },
    "verse_concept_mappings": [
        {
            "verse_id": "1:1",
            "concepts": [
                {"concept_id": "physics_001", "concept_name": "gravitation", "domain": "physics", "tier": 1, "mapping_confidence": 0.9},
                {"concept_id": "biology_001", "concept_name": "creation", "domain": "biology", "tier": 1, "mapping_confidence": 0.8},
            ],
        },
        {
            "verse_id": "2:255",
            "concepts": [
                {"concept_id": "physics_002", "concept_name": "expansion", "domain": "physics", "tier": 1, "mapping_confidence": 0.85},
            ],
        },
    ],
}


# ---------------------------------------------------------------------------
# Helper: build a reconciler that uses mock sources without file I/O
# ---------------------------------------------------------------------------

def make_reconciler_with_mocks() -> OntologyReconciler:
    """Return a reconciler pre-loaded with mock sources (no file I/O)."""
    reconciler = OntologyReconciler("/tmp/mock_worktree")
    reconciler._sources = {
        "embeddings": MOCK_EMBEDDINGS,
        "kg_mappings": MOCK_KG_MAPPINGS,
        "domain_mappings": MOCK_DOMAIN_MAPPINGS,
        "scientific_concepts": MOCK_SCIENTIFIC_CONCEPTS,
        "verse_to_concepts": MOCK_VERSE_TO_CONCEPTS,
    }
    return reconciler


# ---------------------------------------------------------------------------
# Test 1: extract_concept_ids returns a set
# ---------------------------------------------------------------------------

class TestExtractConceptIds:
    def setup_method(self):
        self.reconciler = OntologyReconciler("/tmp/mock")

    def test_returns_set_for_embeddings(self):
        result = self.reconciler.extract_concept_ids("embeddings", MOCK_EMBEDDINGS)
        assert isinstance(result, set)

    def test_returns_set_for_kg_mappings(self):
        result = self.reconciler.extract_concept_ids("kg_mappings", MOCK_KG_MAPPINGS)
        assert isinstance(result, set)

    def test_returns_set_for_domain_mappings(self):
        result = self.reconciler.extract_concept_ids("domain_mappings", MOCK_DOMAIN_MAPPINGS)
        assert isinstance(result, set)

    def test_returns_set_for_scientific_concepts(self):
        result = self.reconciler.extract_concept_ids("scientific_concepts", MOCK_SCIENTIFIC_CONCEPTS)
        assert isinstance(result, set)

    def test_returns_set_for_verse_to_concepts(self):
        result = self.reconciler.extract_concept_ids("verse_to_concepts", MOCK_VERSE_TO_CONCEPTS)
        assert isinstance(result, set)

    def test_embeddings_extracts_correct_count(self):
        result = self.reconciler.extract_concept_ids("embeddings", MOCK_EMBEDDINGS)
        # 3 embed entries -> 3 IDs prefixed with embed_
        assert len(result) == 3

    def test_kg_extracts_unique_concept_ids(self):
        result = self.reconciler.extract_concept_ids("kg_mappings", MOCK_KG_MAPPINGS)
        # concept_0..3 from both mappings; concept_0 appears twice -> 4 unique
        assert result == {"concept_0", "concept_1", "concept_2", "concept_3"}

    def test_scientific_concepts_extracts_all_ids(self):
        result = self.reconciler.extract_concept_ids("scientific_concepts", MOCK_SCIENTIFIC_CONCEPTS)
        expected = {"physics_001", "physics_002", "physics_003", "biology_001", "biology_002"}
        assert result == expected

    def test_verse_to_concepts_extracts_mapped_ids(self):
        result = self.reconciler.extract_concept_ids("verse_to_concepts", MOCK_VERSE_TO_CONCEPTS)
        assert "physics_001" in result
        assert "biology_001" in result
        assert "physics_002" in result

    def test_domain_mappings_derives_synthetic_ids(self):
        result = self.reconciler.extract_concept_ids("domain_mappings", MOCK_DOMAIN_MAPPINGS)
        # physics has 3 concepts -> physics_001, physics_002, physics_003
        # biology has 2 concepts -> biology_001, biology_002
        assert "physics_001" in result
        assert "biology_001" in result
        assert len(result) == 5  # 3 + 2

    def test_raises_on_unknown_source(self):
        with pytest.raises(ValueError, match="Unknown source"):
            self.reconciler.extract_concept_ids("nonexistent_source", {})

    def test_returns_empty_set_for_empty_data(self):
        result = self.reconciler.extract_concept_ids("scientific_concepts", {"concepts": []})
        assert result == set()


# ---------------------------------------------------------------------------
# Test 2: build_master returns dict with required keys
# ---------------------------------------------------------------------------

class TestBuildMaster:
    def setup_method(self):
        self.reconciler = make_reconciler_with_mocks()

    def test_returns_dict(self):
        result = self.reconciler.build_master()
        assert isinstance(result, dict)

    def test_has_version_key(self):
        result = self.reconciler.build_master()
        assert "version" in result

    def test_has_total_concepts_key(self):
        result = self.reconciler.build_master()
        assert "total_concepts" in result

    def test_has_concepts_key(self):
        result = self.reconciler.build_master()
        assert "concepts" in result

    def test_concepts_is_dict(self):
        result = self.reconciler.build_master()
        assert isinstance(result["concepts"], dict)

    def test_version_is_2_0(self):
        result = self.reconciler.build_master()
        assert result["version"] == "2.0"

    def test_total_concepts_matches_concepts_dict_length(self):
        result = self.reconciler.build_master()
        assert result["total_concepts"] == len(result["concepts"])


# ---------------------------------------------------------------------------
# Test 3: Master has at least 113 concepts (the embedded ones)
# ---------------------------------------------------------------------------

class TestMasterConceptCount:
    def setup_method(self):
        self.reconciler = make_reconciler_with_mocks()

    def test_master_has_all_scientific_concepts(self):
        """All 5 mock scientific concepts must appear in master."""
        result = self.reconciler.build_master()
        concepts = result["concepts"]
        for sci_id in ["physics_001", "physics_002", "physics_003", "biology_001", "biology_002"]:
            assert sci_id in concepts, f"Missing scientific concept: {sci_id}"

    def test_embedding_only_concepts_included(self):
        """Embedding concepts with no scientific counterpart must be in master."""
        result = self.reconciler.build_master()
        concepts = result["concepts"]
        # "mercy" and "guidance" have no match in mock sci concepts
        embed_ids = {k for k in concepts if k.startswith("embed_")}
        assert len(embed_ids) >= 1, "Expected at least one embedding-only concept"

    def test_master_has_at_least_sci_count_concepts(self):
        """Master must have at least as many concepts as scientific_concepts."""
        result = self.reconciler.build_master()
        sci_count = len(MOCK_SCIENTIFIC_CONCEPTS["concepts"])
        assert result["total_concepts"] >= sci_count

    def test_creation_concept_covered_by_scientific(self):
        """'creation' exists in both embeddings and scientific_concepts -> no duplicate."""
        result = self.reconciler.build_master()
        concepts = result["concepts"]
        # biology_001 has name 'creation', embed also has 'creation'
        assert "biology_001" in concepts
        assert concepts["biology_001"]["has_embedding"] is True
        # There should NOT be a separate embed_creation entry
        assert "embed_creation" not in concepts


# ---------------------------------------------------------------------------
# Test 4: discrepancy_report has 'in_all_three' key
# ---------------------------------------------------------------------------

class TestDiscrepancyReport:
    def setup_method(self):
        self.reconciler = make_reconciler_with_mocks()

    def test_report_has_in_all_three_key(self):
        report = self.reconciler.generate_report()
        assert "in_all_three" in report

    def test_report_has_embedded_only_key(self):
        report = self.reconciler.generate_report()
        assert "embedded_only" in report

    def test_report_has_kg_only_key(self):
        report = self.reconciler.generate_report()
        assert "kg_only" in report

    def test_report_has_domain_only_key(self):
        report = self.reconciler.generate_report()
        assert "domain_only" in report

    def test_report_has_in_two_of_three_key(self):
        report = self.reconciler.generate_report()
        assert "in_two_of_three" in report

    def test_report_has_summary(self):
        report = self.reconciler.generate_report()
        assert "summary" in report

    def test_report_in_all_three_is_list(self):
        report = self.reconciler.generate_report()
        assert isinstance(report["in_all_three"], list)

    def test_report_source_counts(self):
        report = self.reconciler.generate_report()
        counts = report["source_counts"]
        assert counts["embeddings"] == 3  # 3 mock embed concepts
        assert counts["kg_canonical"] == 5  # 5 mock sci concepts


# ---------------------------------------------------------------------------
# Test 5: No concept appears twice (unique concept_ids)
# ---------------------------------------------------------------------------

class TestUniqueness:
    def setup_method(self):
        self.reconciler = make_reconciler_with_mocks()

    def test_no_duplicate_concept_ids(self):
        result = self.reconciler.build_master()
        concept_ids = list(result["concepts"].keys())
        assert len(concept_ids) == len(set(concept_ids)), "Duplicate concept_ids found!"

    def test_concept_id_field_matches_dict_key(self):
        """The 'concept_id' field inside each entry must match its dict key."""
        result = self.reconciler.build_master()
        for key, concept in result["concepts"].items():
            assert concept["concept_id"] == key, (
                f"Mismatch: key={key!r} but concept_id={concept['concept_id']!r}"
            )


# ---------------------------------------------------------------------------
# Test 6: Each concept has required fields
# ---------------------------------------------------------------------------

class TestRequiredFields:
    REQUIRED_FIELDS = ("concept_id", "name", "domain", "tier")

    def setup_method(self):
        self.reconciler = make_reconciler_with_mocks()

    def test_all_concepts_have_required_fields(self):
        result = self.reconciler.build_master()
        for cid, concept in result["concepts"].items():
            for field in self.REQUIRED_FIELDS:
                assert field in concept, (
                    f"Concept {cid!r} missing required field {field!r}"
                )

    def test_tier_is_integer(self):
        result = self.reconciler.build_master()
        for cid, concept in result["concepts"].items():
            assert isinstance(concept["tier"], int), (
                f"Concept {cid!r} has non-integer tier: {concept['tier']!r}"
            )

    def test_domain_is_non_empty_string(self):
        result = self.reconciler.build_master()
        for cid, concept in result["concepts"].items():
            assert isinstance(concept["domain"], str) and concept["domain"], (
                f"Concept {cid!r} has invalid domain: {concept['domain']!r}"
            )

    def test_has_embedding_flag_is_bool(self):
        result = self.reconciler.build_master()
        for cid, concept in result["concepts"].items():
            assert isinstance(concept.get("has_embedding"), bool), (
                f"Concept {cid!r} missing or non-bool has_embedding"
            )

    def test_has_kg_mapping_flag_is_bool(self):
        result = self.reconciler.build_master()
        for cid, concept in result["concepts"].items():
            assert isinstance(concept.get("has_kg_mapping"), bool), (
                f"Concept {cid!r} missing or non-bool has_kg_mapping"
            )

    def test_has_domain_mapping_flag_is_bool(self):
        result = self.reconciler.build_master()
        for cid, concept in result["concepts"].items():
            assert isinstance(concept.get("has_domain_mapping"), bool), (
                f"Concept {cid!r} missing or non-bool has_domain_mapping"
            )

    def test_quranic_references_is_list(self):
        result = self.reconciler.build_master()
        for cid, concept in result["concepts"].items():
            assert isinstance(concept.get("quranic_references", []), list), (
                f"Concept {cid!r} has non-list quranic_references"
            )


# ---------------------------------------------------------------------------
# Additional: Test candidate status for domain-only concepts
# ---------------------------------------------------------------------------

class TestCandidateConcepts:
    def setup_method(self):
        self.reconciler = make_reconciler_with_mocks()

    def test_candidate_concepts_have_tier_3(self):
        result = self.reconciler.build_master()
        for cid, concept in result["concepts"].items():
            if concept.get("status") == "candidate":
                assert concept["tier"] == 3, (
                    f"Candidate concept {cid!r} should have tier=3, got {concept['tier']}"
                )

    def test_canonical_concepts_have_status_canonical(self):
        result = self.reconciler.build_master()
        for sci_id in ["physics_001", "biology_001"]:
            assert result["concepts"][sci_id]["status"] == "canonical"


# ---------------------------------------------------------------------------
# Test 7: in_all_three only contains IDs genuinely in all 3 sources
# ---------------------------------------------------------------------------

class TestInAllThreeSemantics:
    def setup_method(self):
        self.reconciler = make_reconciler_with_mocks()

    def test_in_all_three_ids_are_in_all_three_sources(self):
        """Every ID in in_all_three must be verifiably present in each source."""
        report = self.reconciler.generate_report()
        sources = self.reconciler._sources

        sci_ids = {
            c["id"] for c in sources["scientific_concepts"].get("concepts", []) if "id" in c
        }
        domain_data = sources.get("domain_mappings", {})
        domain_ids = self.reconciler.extract_concept_ids("domain_mappings", domain_data)
        embed_raw = sources.get("embeddings", {}).get("data", {})
        sci_name_map = {
            c["name"].lower().replace(" ", "_"): c["id"]
            for c in sources["scientific_concepts"].get("concepts", [])
            if "id" in c and "name" in c
        }
        embed_sci_ids = {sci_name_map[n.lower().replace(" ", "_")] for n in embed_raw if n.lower().replace(" ", "_") in sci_name_map}

        for cid in report["in_all_three"]:
            assert cid in sci_ids, f"{cid!r} not in sci_ids"
            assert cid in domain_ids, f"{cid!r} not in domain_ids"
            assert cid in embed_sci_ids, f"{cid!r} not covered by any embedding"

    def test_embed_only_ids_not_in_all_three(self):
        """embed_-prefixed IDs must never appear in in_all_three."""
        report = self.reconciler.generate_report()
        for cid in report["in_all_three"]:
            assert not cid.startswith("embed_"), (
                f"embed_-prefixed ID {cid!r} incorrectly classified as in_all_three"
            )


# ---------------------------------------------------------------------------
# Test 8: Pass 2 updates sources list when embedding matches scientific concept
# ---------------------------------------------------------------------------

class TestPass2SourcesUpdate:
    def setup_method(self):
        self.reconciler = make_reconciler_with_mocks()

    def test_sources_list_updated_when_embedding_matches_sci(self):
        """When an embedding name matches a scientific concept, sources must include 'embeddings'."""
        result = self.reconciler.build_master()
        # 'creation' is in both MOCK_EMBEDDINGS["data"] and MOCK_SCIENTIFIC_CONCEPTS
        # as biology_001. Its sources list must contain 'embeddings'.
        biology_001 = result["concepts"]["biology_001"]
        assert "embeddings" in biology_001["sources"], (
            "biology_001 (creation) should have 'embeddings' in its sources list"
        )

    def test_has_embedding_true_when_embedding_matches_sci(self):
        """has_embedding must be True for a scientific concept matched by name in embeddings."""
        result = self.reconciler.build_master()
        assert result["concepts"]["biology_001"]["has_embedding"] is True


# ---------------------------------------------------------------------------
# Test 9: run() writes to output file
# ---------------------------------------------------------------------------

class TestRunWritesOutput:
    def test_run_writes_output_file(self, tmp_path):
        """run() must create the output file with valid JSON content."""
        worktree = str(tmp_path)

        # Set up minimal directory structure with required files
        ontology_dir = tmp_path / "quran" / "corpus_extraction" / "ontology"
        ontology_dir.mkdir(parents=True)

        (ontology_dir / "domain_mappings.json").write_text(
            json.dumps(MOCK_DOMAIN_MAPPINGS)
        )
        (ontology_dir / "scientific_concepts.json").write_text(
            json.dumps(MOCK_SCIENTIFIC_CONCEPTS)
        )
        (ontology_dir / "verse_to_concepts.json").write_text(
            json.dumps(MOCK_VERSE_TO_CONCEPTS)
        )

        # Create a fake main_repo with embeddings and KG files
        main_repo = tmp_path / "main_repo"
        embed_dir = main_repo / "quran" / "embeddings"
        embed_dir.mkdir(parents=True)
        (embed_dir / "concept_embeddings.json").write_text(
            json.dumps(MOCK_EMBEDDINGS)
        )
        kg_dir = main_repo / "quran" / "knowledge-graph"
        kg_dir.mkdir(parents=True)
        (kg_dir / "verse_concept_mappings_enhanced.json").write_text(
            json.dumps(MOCK_KG_MAPPINGS)
        )

        reconciler = OntologyReconciler(worktree, main_repo_path=str(main_repo))
        reconciler.run()

        output_file = ontology_dir / "master_ontology.json"
        assert output_file.exists(), "master_ontology.json was not created"
        content = json.loads(output_file.read_text())
        assert "concepts" in content
        assert "total_concepts" in content


# ---------------------------------------------------------------------------
# Test 10: Report summary counts add up correctly
# ---------------------------------------------------------------------------

class TestReportSummaryCounts:
    def setup_method(self):
        self.reconciler = make_reconciler_with_mocks()

    def test_summary_counts_add_up(self):
        """in_all_three + in_two_of_three + unique_to_one must equal total distinct IDs."""
        report = self.reconciler.generate_report()
        s = report["summary"]

        total_accounted = (
            s["in_all_three_count"]
            + s["in_two_of_three_count"]
            + s["unique_to_one_source_count"]
        )

        # Collect all distinct IDs across the three sets
        all_ids: set = set()
        all_ids.update(report["in_all_three"])
        all_ids.update(report["in_two_of_three"]["embeddings_and_kg_only"])
        all_ids.update(report["in_two_of_three"]["embeddings_and_domain_only"])
        all_ids.update(report["in_two_of_three"]["kg_and_domain_only"])
        all_ids.update(report["embedded_only"])
        all_ids.update(report["kg_only"])
        all_ids.update(report["domain_only"])

        assert total_accounted == len(all_ids), (
            f"Summary counts ({total_accounted}) do not match total distinct IDs ({len(all_ids)})"
        )

    def test_unique_to_one_breakdown_adds_up(self):
        """embedded_only + kg_only + domain_only must equal unique_to_one_source_count."""
        report = self.reconciler.generate_report()
        s = report["summary"]
        assert (
            s["embedded_only_count"] + s["kg_only_count"] + s["domain_only_count"]
            == s["unique_to_one_source_count"]
        )
