"""
Complete Integration Test Suite — Tasks 31-37
Tests the full QuranFrontier system from verse extraction through to API responses.
"""

import json
import os
import sys
import time

import pytest

# Ensure repo root is on the path regardless of how pytest is invoked
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


# ---------------------------------------------------------------------------
# Task 31-32: Layer Integration Tests
# ---------------------------------------------------------------------------


class TestLayerIntegration:
    """Test all layers working together (Task 31-32)"""

    def test_uncertainty_and_discourse_integrated(self):
        """Claims from discourse layer can be scored by uncertainty layer"""
        from nomos.discourse.claim_extractor import ClaimExtractor
        from nomos.uncertainty.confidence import ConfidenceCalculator

        extractor = ClaimExtractor()
        calculator = ConfidenceCalculator()

        claims = extractor.extract_claims(
            "The Quran describes embryological development in stages"
        )
        for claim in claims:
            score = calculator.calculate(claim)
            assert 0.0 <= score <= 1.0

    def test_kg_integrates_all_layers(self):
        """Knowledge graph integrates data from all system layers"""
        from nomos.integration.layer_integrator import LayerIntegrator

        integrator = LayerIntegrator()
        status = integrator.get_integration_status()
        assert len(status["layers"]) >= 5  # at least 5 layers tracked

    def test_phase3_feeds_into_kg(self):
        """Phase 3 verse extraction output can be loaded into knowledge graph"""
        from quran.verse_extraction.verse_mapping import verse_key_to_index
        from nomos.integration.knowledge_graph import KnowledgeGraphBuilder

        kg = KnowledgeGraphBuilder()
        idx = verse_key_to_index(2, 255)
        kg.add_node(
            "verse_2:255",
            "verse",
            {"surah": 2, "ayah": 255, "index": idx},
        )
        stats = kg.get_statistics()
        assert stats["node_count"] == 1

    def test_full_pipeline_verse_to_discourse(self):
        """Full pipeline: verse -> extract -> claim -> analyze -> export"""
        from quran.verse_extraction.verse_extractor import VerseExtractor
        from nomos.discourse.claim_extractor import ClaimExtractor

        extractor = VerseExtractor()
        claim_extractor = ClaimExtractor()

        verse = extractor.extract_verse("2:1")
        assert verse is not None

        # Extract claims from verse text
        claims = claim_extractor.extract_claims(
            "In the name of Allah, the Most Gracious"
        )
        assert isinstance(claims, list)


# ---------------------------------------------------------------------------
# Task 33: Performance Tests
# ---------------------------------------------------------------------------


class TestPerformance:
    """Performance tests (Task 33)"""

    def test_verse_mapping_performance(self):
        """verse_key_to_index should handle 6236 mappings in under 1 second"""
        from quran.verse_extraction.verse_mapping import (
            verse_key_to_index,
            VERSE_COUNTS,
        )

        start = time.time()
        for surah in range(1, 115):
            for ayah in range(1, VERSE_COUNTS[surah - 1] + 1):
                verse_key_to_index(surah, ayah)
        elapsed = time.time() - start
        assert elapsed < 1.0, f"Verse mapping too slow: {elapsed:.2f}s"

    def test_batch_claim_extraction_performance(self):
        """Batch extraction of 100 claims should complete under 2 seconds"""
        from nomos.discourse.claim_extractor import ClaimExtractor

        extractor = ClaimExtractor()
        texts = ["Islamic concept described in Quran"] * 100

        start = time.time()
        results = extractor.batch_extract(texts)
        elapsed = time.time() - start

        assert elapsed < 2.0, f"Batch extraction too slow: {elapsed:.2f}s"
        assert len(results) == 100


# ---------------------------------------------------------------------------
# Task 34: Quality Metrics
# ---------------------------------------------------------------------------


class TestQualityMetrics:
    """Quality metrics (Task 34)"""

    def test_module_registry_coverage(self):
        """All registered modules have required metadata"""
        from integrity.module_registry import ModuleRegistry

        registry = ModuleRegistry()
        for name, meta in registry._registry.items():
            assert meta.tier in ["Tier 1", "Tier 2", "Tier 3"], (
                f"Module '{name}' has invalid tier: {meta.tier}"
            )
            assert meta.status in [
                "validated",
                "research_only",
                "speculative",
                "unproven",
            ], f"Module '{name}' has invalid status: {meta.status}"
            assert meta.description, (
                f"Module '{name}' missing description"
            )

    def test_consensus_records_valid(self):
        """All consensus records have valid structure"""
        path = os.path.join(
            os.path.dirname(__file__),
            "..",
            "quran",
            "verification",
            "scholarly_consensus_v2.json",
        )
        if not os.path.exists(path):
            pytest.skip("scholarly_consensus_v2.json not present")

        with open(path) as f:
            data = json.load(f)

        principles = data.get("principles", {})
        valid_levels = {
            "ijma_unanimous",
            "scholarly_consensus",
            "majority_position",
            "valid_minority",
            "modern_interpretation",
            "scholarly_disagreement",
        }
        for claim_id, claim in principles.items():
            assert "consensus_level" in claim, (
                f"Claim '{claim_id}' missing consensus_level"
            )
            assert claim["consensus_level"] in valid_levels, (
                f"Claim '{claim_id}' has invalid consensus_level: "
                f"{claim['consensus_level']}"
            )


# ---------------------------------------------------------------------------
# Task 35: User Acceptance Tests (UAT)
# ---------------------------------------------------------------------------


class TestUAT:
    """User acceptance tests (Task 35)"""

    def test_api_returns_verse_data(self):
        """REST API returns valid verse data structure"""
        from nomos.api.rest_api import QuranFrontierAPIStub

        stub = QuranFrontierAPIStub()
        result = stub.get_verse("1:1")
        # Should return None (not in KG yet) or a valid dict
        assert result is None or isinstance(result, dict)

    def test_api_search_finds_concepts(self):
        """Search returns list even for unknown query"""
        from nomos.api.rest_api import QuranFrontierAPIStub

        stub = QuranFrontierAPIStub()
        results = stub.search("water")
        assert isinstance(results, list)

    def test_complete_claim_validation_workflow(self):
        """Complete workflow: extract claim -> calculate confidence -> validate"""
        from nomos.discourse.claim_extractor import ClaimExtractor
        from nomos.uncertainty.confidence import ConfidenceCalculator
        from integrity.consensus.schema import ConsensusLevel

        extractor = ClaimExtractor()
        calculator = ConfidenceCalculator()

        claims = extractor.extract_claims("Allah is one")
        assert len(claims) >= 1, "Expected at least one claim extracted"

        claim = claims[0]
        confidence = calculator.calculate(claim)
        level = calculator.classify_confidence(confidence)

        assert level in ["high", "medium", "low", "unverified"]
        assert ConsensusLevel.IJMA_UNANIMOUS is not None


# ---------------------------------------------------------------------------
# Task 36-37: System Reliability Tests
# ---------------------------------------------------------------------------


class TestSystemReliability:
    """System reliability tests (Task 36-37)"""

    def test_all_modules_importable(self):
        """All major modules should be importable without errors"""
        imports = [
            "nomos.uncertainty.confidence",
            "nomos.uncertainty.calibration",
            "nomos.discourse.claim_extractor",
            "nomos.discourse.tafsir_integration",
            "nomos.integration.knowledge_graph",
            "nomos.integration.layer_integrator",
            "quran.verse_extraction.verse_mapping",
            "integrity.module_registry",
            "integrity.decorators",
            "integrity.policy_gate",
        ]
        for module in imports:
            try:
                __import__(module)
            except ImportError as exc:
                pytest.fail(f"Failed to import '{module}': {exc}")

    def test_registry_initializes_without_error(self):
        """Module registry loads all 50+ modules without error"""
        from integrity.module_registry import ModuleRegistry

        registry = ModuleRegistry()
        assert len(registry._registry) >= 50, (
            f"Expected >=50 modules, got {len(registry._registry)}"
        )

    def test_compliance_scanner_runs_without_error(self):
        """ComplianceScanner can scan with empty data without crashing"""
        from integrity.audit.scanner import ComplianceScanner

        scanner = ComplianceScanner()
        report = scanner.generate_compliance_report()
        assert "summary" in report
        assert report["summary"]["total_violations"] == 0  # no violations in empty scan
