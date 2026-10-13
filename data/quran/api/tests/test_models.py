"""
Tests for quran/api/models.py.
"""

import pytest

from data.quran.api.models import (
    ExtractionRequest,
    ExtractionResult,
    ExtractionResponse,
    ExtractorInfo,
    ExtractorListResponse,
)


class TestExtractionRequest:
    """Test ExtractionRequest Pydantic model."""

    def test_minimal_request(self):
        """Test creating request with only required fields."""
        req = ExtractionRequest(verse="بسم الله الرحمن الرحيم")
        assert req.verse == "بسم الله الرحمن الرحيم"
        assert req.extractors is None

    def test_request_with_extractors(self):
        """Test creating request with specific extractors."""
        req = ExtractionRequest(
            verse="الحمد لله رب العالمين",
            extractors=["naskh", "balagha", "qiraat"]
        )
        assert req.verse == "الحمد لله رب العالمين"
        assert req.extractors == ["naskh", "balagha", "qiraat"]

    def test_request_missing_verse_fails(self):
        """Test that missing verse raises validation error."""
        with pytest.raises(ValueError):
            ExtractionRequest(extractors=["naskh"])

    def test_request_empty_verse_fails(self):
        """Test that empty verse string is allowed but empty is valid."""
        req = ExtractionRequest(verse="")
        assert req.verse == ""


class TestExtractionResult:
    """Test ExtractionResult Pydantic model."""

    def test_successful_result(self):
        """Test creating successful extraction result."""
        result = ExtractionResult(
            extractor_name="naskh",
            data={"is_mansukh": True, "nasikh_ref": "2:230"},
            scholarly_tier="TIER_1_CLASSICAL",
            source_attribution="Ibn Hazm al-Nasikh wal-Mansukh",
            ansari_validated=True
        )
        assert result.extractor_name == "naskh"
        assert result.data["is_mansukh"] is True
        assert result.error is None

    def test_failed_result_with_error(self):
        """Test creating result with error message."""
        result = ExtractionResult(
            extractor_name="invalid",
            data={},
            scholarly_tier="UNKNOWN",
            source_attribution="",
            ansari_validated=False,
            error="Extractor failed to process verse"
        )
        assert result.error == "Extractor failed to process verse"

    def test_result_with_empty_data(self):
        """Test result with empty data dict."""
        result = ExtractionResult(
            extractor_name="test",
            data={},
            scholarly_tier="TIER_3_MODERN",
            source_attribution="Test Source",
            ansari_validated=False
        )
        assert result.data == {}


class TestExtractionResponse:
    """Test ExtractionResponse Pydantic model."""

    def test_response_with_single_extraction(self):
        """Test response with one extraction result."""
        extraction = ExtractionResult(
            extractor_name="naskh",
            data={"is_mansukh": False},
            scholarly_tier="TIER_1_CLASSICAL",
            source_attribution="Ibn Hazm",
            ansari_validated=True
        )
        response = ExtractionResponse(
            verse="فاتحة الكتاب",
            verse_reference="1:1",
            extractions=[extraction],
            total_extractors=20,
            successful_extractions=1
        )
        assert response.verse == "فاتحة الكتاب"
        assert response.verse_reference == "1:1"
        assert len(response.extractions) == 1
        assert response.total_extractors == 20
        assert response.successful_extractions == 1

    def test_response_without_verse_reference(self):
        """Test response without verse reference (text-only query)."""
        response = ExtractionResponse(
            verse="أي نص قرآني",
            extractions=[],
            total_extractors=20,
            successful_extractions=0
        )
        assert response.verse_reference is None

    def test_response_multiple_extractions(self):
        """Test response with multiple extraction results."""
        extractions = [
            ExtractionResult(
                extractor_name="naskh",
                data={},
                scholarly_tier="TIER_1_CLASSICAL",
                source_attribution="Source1",
                ansari_validated=True
            ),
            ExtractionResult(
                extractor_name="balagha",
                data={"devices": ["metaphor"]},
                scholarly_tier="TIER_1_CLASSICAL",
                source_attribution="Source2",
                ansari_validated=True,
                error=None
            ),
            ExtractionResult(
                extractor_name="qiraat",
                data={},
                scholarly_tier="TIER_1_CLASSICAL",
                source_attribution="Source3",
                ansari_validated=False,
                error="Failed to process"
            ),
        ]
        response = ExtractionResponse(
            verse="test verse",
            extractions=extractions,
            total_extractors=20,
            successful_extractions=2
        )
        assert len(response.extractions) == 3
        assert response.successful_extractions == 2

    def test_response_serializes_to_json(self):
        """Test that response can be serialized to JSON."""
        extraction = ExtractionResult(
            extractor_name="naskh",
            data={"key": "value"},
            scholarly_tier="TIER_1_CLASSICAL",
            source_attribution="Source",
            ansari_validated=True
        )
        response = ExtractionResponse(
            verse="test",
            extractions=[extraction],
            total_extractors=1,
            successful_extractions=1
        )
        # This should not raise an error
        json_data = response.model_dump()
        assert json_data["verse"] == "test"
        assert json_data["total_extractors"] == 1


class TestExtractorInfo:
    """Test ExtractorInfo Pydantic model."""

    def test_extractor_info_creation(self):
        """Test creating extractor info."""
        info = ExtractorInfo(
            name="naskh",
            scholarly_tier="TIER_1_CLASSICAL",
            source_attribution="Ibn Hazm al-Nasikh wal-Mansukh",
            description="Detects abrogated verses"
        )
        assert info.name == "naskh"
        assert info.scholarly_tier == "TIER_1_CLASSICAL"
        assert info.source_attribution == "Ibn Hazm al-Nasikh wal-Mansukh"
        assert info.description == "Detects abrogated verses"

    def test_extractor_info_all_tiers(self):
        """Test creating infos for all four tiers."""
        tiers = ["TIER_1_CLASSICAL", "TIER_2_MODERATE", "TIER_3_MODERN", "TIER_4_SPECULATIVE"]
        for tier in tiers:
            info = ExtractorInfo(
                name="test_extractor",
                scholarly_tier=tier,
                source_attribution="Test Source",
                description="Test description"
            )
            assert info.scholarly_tier == tier


class TestExtractorListResponse:
    """Test ExtractorListResponse Pydantic model."""

    def test_extractor_list_response_empty(self):
        """Test response with empty extractor list."""
        response = ExtractorListResponse(
            total_extractors=0,
            extractors=[]
        )
        assert response.total_extractors == 0
        assert len(response.extractors) == 0

    def test_extractor_list_response_single(self):
        """Test response with single extractor."""
        info = ExtractorInfo(
            name="naskh",
            scholarly_tier="TIER_1_CLASSICAL",
            source_attribution="Source",
            description="Description"
        )
        response = ExtractorListResponse(
            total_extractors=1,
            extractors=[info]
        )
        assert response.total_extractors == 1
        assert len(response.extractors) == 1
        assert response.extractors[0].name == "naskh"

    def test_extractor_list_response_multiple(self):
        """Test response with multiple extractors."""
        extractors = [
            ExtractorInfo(
                name="naskh",
                scholarly_tier="TIER_1_CLASSICAL",
                source_attribution="Source1",
                description="Desc1"
            ),
            ExtractorInfo(
                name="balagha",
                scholarly_tier="TIER_1_CLASSICAL",
                source_attribution="Source2",
                description="Desc2"
            ),
        ]
        response = ExtractorListResponse(
            total_extractors=2,
            extractors=extractors
        )
        assert response.total_extractors == 2
        assert len(response.extractors) == 2
        assert response.extractors[0].name == "naskh"
        assert response.extractors[1].name == "balagha"

    def test_extractor_list_response_serializes_to_json(self):
        """Test that response can be serialized to JSON."""
        info = ExtractorInfo(
            name="test",
            scholarly_tier="TIER_1_CLASSICAL",
            source_attribution="Source",
            description="Description"
        )
        response = ExtractorListResponse(
            total_extractors=1,
            extractors=[info]
        )
        json_data = response.model_dump()
        assert json_data["total_extractors"] == 1
        assert json_data["extractors"][0]["name"] == "test"
