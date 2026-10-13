"""
Tests for quran/api/extractors_router.py.

Tests the /api/v1/extractors/extract endpoint with mocked extractors.
"""

from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient


# Create mock extractors
def _create_mock_extractors():
    """Create a dict of mock extractors with proper interfaces."""
    mocks = {}

    # TIER_1_CLASSICAL
    for name in ["naskh", "asbab", "balagha", "qiraat", "cross_reference", "asmaul_husna"]:
        mock = MagicMock()
        mock.SCHOLARLY_TIER = "TIER_1_CLASSICAL"
        mock.SOURCE = f"Source for {name}"
        mock.extract = MagicMock(return_value={"result": f"data_{name}"})
        mocks[name] = mock

    # TIER_2_MODERATE
    for name in ["maqasid", "addressee", "emotional_valence", "geographic", "qawaid", "botany"]:
        mock = MagicMock()
        mock.SCHOLARLY_TIER = "TIER_2_MODERATE"
        mock.SOURCE = f"Source for {name}"
        mock.extract = MagicMock(return_value={"result": f"data_{name}"})
        mocks[name] = mock

    # TIER_3_MODERN
    for name in ["ring_composition", "ecological_ethics", "character_network", "pedagogical",
                 "biblical_intertextuality", "translation_variance"]:
        mock = MagicMock()
        mock.SCHOLARLY_TIER = "TIER_3_MODERN"
        mock.SOURCE = f"Source for {name}"
        mock.extract = MagicMock(return_value={"result": f"data_{name}"})
        mocks[name] = mock

    # TIER_4_SPECULATIVE
    for name in ["embryology", "phonosemantics"]:
        mock = MagicMock()
        mock.SCHOLARLY_TIER = "TIER_4_SPECULATIVE"
        mock.SOURCE = f"Source for {name}"
        mock.extract = MagicMock(return_value={"result": f"data_{name}"})
        mocks[name] = mock

    return mocks


class TestExtractorsEndpoint:
    """Test the /api/v1/extractors/extract endpoint."""

    @pytest.fixture
    def client(self):
        """Create a TestClient with mocked registry."""
        mock_extractors = _create_mock_extractors()

        # Create a mock registry
        mock_registry = MagicMock()
        mock_registry.all_extractors.return_value = mock_extractors
        mock_registry.list_extractors.return_value = sorted(list(mock_extractors.keys()))
        mock_registry.get_extractor.side_effect = lambda name: mock_extractors.get(
            name, MagicMock(side_effect=ValueError(f"Unknown extractor: {name}"))
        )

        # Import and patch
        from data.quran.api import extractors_router
        from fastapi import FastAPI

        app = FastAPI()
        app.include_router(extractors_router.router, prefix="/api/v1")

        with patch.object(extractors_router, "registry", mock_registry):
            yield TestClient(app)

    def test_list_available_extractors(self, client):
        """Test listing all available extractors."""
        response = client.get("/api/v1/extractors/extract", params={"verse": "test"})
        assert response.status_code == 200
        data = response.json()
        # Verify all 20 extractors are available
        assert data["total_extractors"] == 20

    def test_extract_all_extractors_on_verse(self, client):
        """Test extracting all 20 extractors on a verse."""
        verse_text = "الحمد لله رب العالمين"
        response = client.get(
            "/api/v1/extractors/extract",
            params={"verse": verse_text}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["verse"] == verse_text
        assert data["total_extractors"] == 20
        assert len(data["extractions"]) == 20

    def test_extract_filters_by_extractor_names(self, client):
        """Test filtering to specific extractors."""
        verse_text = "بسم الله"
        response = client.get(
            "/api/v1/extractors/extract",
            params={
                "verse": verse_text,
                "extractors": "naskh,balagha,qiraat"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data["extractions"]) == 3
        extractor_names = [e["extractor_name"] for e in data["extractions"]]
        assert set(extractor_names) == {"naskh", "balagha", "qiraat"}

    def test_extract_response_includes_source_attribution(self, client):
        """Test that each extraction includes source_attribution."""
        response = client.get(
            "/api/v1/extractors/extract",
            params={
                "verse": "test verse",
                "extractors": "naskh"
            }
        )
        assert response.status_code == 200
        data = response.json()
        extraction = data["extractions"][0]
        assert "source_attribution" in extraction
        assert extraction["source_attribution"] == "Source for naskh"

    def test_extract_response_includes_ansari_validated(self, client):
        """Test that each extraction includes ansari_validated boolean."""
        response = client.get(
            "/api/v1/extractors/extract",
            params={
                "verse": "test verse",
                "extractors": "balagha"
            }
        )
        assert response.status_code == 200
        data = response.json()
        extraction = data["extractions"][0]
        assert "ansari_validated" in extraction
        assert isinstance(extraction["ansari_validated"], bool)

    def test_extract_response_includes_scholarly_tier(self, client):
        """Test that each extraction includes scholarly_tier."""
        response = client.get(
            "/api/v1/extractors/extract",
            params={
                "verse": "test verse",
                "extractors": "naskh,maqasid,ring_composition,embryology"
            }
        )
        assert response.status_code == 200
        data = response.json()
        tiers = {e["extractor_name"]: e["scholarly_tier"] for e in data["extractions"]}
        assert tiers["naskh"] == "TIER_1_CLASSICAL"
        assert tiers["maqasid"] == "TIER_2_MODERATE"
        assert tiers["ring_composition"] == "TIER_3_MODERN"
        assert tiers["embryology"] == "TIER_4_SPECULATIVE"

    def test_extract_missing_verse_param_fails(self, client):
        """Test that missing verse parameter returns 400."""
        response = client.get("/api/v1/extractors/extract")
        assert response.status_code == 422  # Pydantic validation error

    def test_extract_counts_successful_and_total(self, client):
        """Test that response includes total and successful extraction counts."""
        response = client.get(
            "/api/v1/extractors/extract",
            params={
                "verse": "test",
                "extractors": "naskh,balagha"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["total_extractors"] == 2
        assert data["successful_extractions"] == 2

    def test_extract_with_invalid_extractor_name(self, client):
        """Test querying with an invalid extractor name."""
        response = client.get(
            "/api/v1/extractors/extract",
            params={
                "verse": "test verse",
                "extractors": "invalid_extractor"
            }
        )
        # Should either be 400 or include error in response
        assert response.status_code in [400, 200]
        if response.status_code == 200:
            data = response.json()
            # If 200, response should contain error info
            extraction = data["extractions"][0]
            assert "error" in extraction or extraction.get("error") is not None

    def test_extract_response_json_valid(self, client):
        """Test that response JSON matches ExtractionResponse schema."""
        response = client.get(
            "/api/v1/extractors/extract",
            params={
                "verse": "فاتحة الكتاب",
                "verse_reference": "1:1",
                "extractors": "naskh"
            }
        )
        assert response.status_code == 200
        data = response.json()
        # Check required fields exist
        assert "verse" in data
        assert "extractions" in data
        assert "total_extractors" in data
        assert "successful_extractions" in data
        # Check extraction structure
        extraction = data["extractions"][0]
        assert "extractor_name" in extraction
        assert "data" in extraction
        assert "scholarly_tier" in extraction
        assert "source_attribution" in extraction
        assert "ansari_validated" in extraction

    def test_extract_openapi_documentation(self, client):
        """Test that OpenAPI documentation is available."""
        response = client.get("/openapi.json")
        assert response.status_code == 200
        spec = response.json()
        assert "paths" in spec
        assert "/api/v1/extractors/extract" in spec["paths"]


class TestExtractorsTiers:
    """Test tier-specific behavior."""

    @pytest.fixture
    def client(self):
        """Create TestClient with tier-aware mock."""
        mock_extractors = _create_mock_extractors()

        mock_registry = MagicMock()
        mock_registry.all_extractors.return_value = mock_extractors
        mock_registry.list_extractors.return_value = sorted(list(mock_extractors.keys()))
        mock_registry.get_extractor.side_effect = lambda name: mock_extractors.get(name)

        from data.quran.api import extractors_router
        from fastapi import FastAPI

        app = FastAPI()
        app.include_router(extractors_router.router, prefix="/api/v1")

        with patch.object(extractors_router, "registry", mock_registry):
            yield TestClient(app)

    def test_all_four_tiers_represented(self, client):
        """Test that all four Ansari tiers are represented in response."""
        response = client.get(
            "/api/v1/extractors/extract",
            params={"verse": "test"}
        )
        assert response.status_code == 200
        data = response.json()
        tiers = {e["scholarly_tier"] for e in data["extractions"]}
        assert "TIER_1_CLASSICAL" in tiers
        assert "TIER_2_MODERATE" in tiers
        assert "TIER_3_MODERN" in tiers
        assert "TIER_4_SPECULATIVE" in tiers


class TestExtractorsErrorHandling:
    """Test error handling in extractors endpoint."""

    @pytest.fixture
    def client(self):
        """Create TestClient with error-prone mock."""
        mock_extractors = _create_mock_extractors()

        # Make one extractor fail
        mock_extractors["naskh"].extract.side_effect = Exception("Test error")

        mock_registry = MagicMock()
        mock_registry.all_extractors.return_value = mock_extractors
        mock_registry.list_extractors.return_value = sorted(list(mock_extractors.keys()))
        mock_registry.get_extractor.side_effect = lambda name: mock_extractors.get(name)

        from data.quran.api import extractors_router
        from fastapi import FastAPI

        app = FastAPI()
        app.include_router(extractors_router.router, prefix="/api/v1")

        with patch.object(extractors_router, "registry", mock_registry):
            yield TestClient(app)

    def test_handles_extractor_failure_gracefully(self, client):
        """Test that endpoint handles individual extractor failures gracefully."""
        response = client.get(
            "/api/v1/extractors/extract",
            params={
                "verse": "test verse",
                "extractors": "naskh,balagha"
            }
        )
        assert response.status_code == 200
        data = response.json()
        # Should still return 200 with error in extraction
        naskh_result = next(e for e in data["extractions"] if e["extractor_name"] == "naskh")
        assert naskh_result.get("error") is not None
        # Other should succeed
        balagha_result = next(e for e in data["extractions"] if e["extractor_name"] == "balagha")
        assert balagha_result.get("error") is None


class TestExtractorsListEndpoint:
    """Test the /api/v1/extractors/list endpoint."""

    @pytest.fixture
    def client(self):
        """Create TestClient with mocked registry."""
        mock_extractors = _create_mock_extractors()

        mock_registry = MagicMock()
        mock_registry.all_extractors.return_value = mock_extractors
        mock_registry.list_extractors.return_value = sorted(list(mock_extractors.keys()))
        mock_registry.get_extractor.side_effect = lambda name: mock_extractors.get(name)

        from data.quran.api import extractors_router
        from fastapi import FastAPI

        app = FastAPI()
        app.include_router(extractors_router.router, prefix="/api/v1")

        with patch.object(extractors_router, "registry", mock_registry):
            yield TestClient(app)

    def test_list_endpoint_exists(self, client):
        """Test that the list endpoint is accessible."""
        response = client.get("/api/v1/extractors/list")
        assert response.status_code == 200

    def test_list_returns_all_extractors(self, client):
        """Test that list endpoint returns all 20 extractors."""
        response = client.get("/api/v1/extractors/list")
        assert response.status_code == 200
        data = response.json()
        assert data["total_extractors"] == 20
        assert len(data["extractors"]) == 20

    def test_list_includes_required_fields(self, client):
        """Test that each extractor in list includes required fields."""
        response = client.get("/api/v1/extractors/list")
        assert response.status_code == 200
        data = response.json()
        for extractor in data["extractors"]:
            assert "name" in extractor
            assert "scholarly_tier" in extractor
            assert "source_attribution" in extractor
            assert "description" in extractor

    def test_list_includes_all_tiers(self, client):
        """Test that list includes extractors from all four tiers."""
        response = client.get("/api/v1/extractors/list")
        assert response.status_code == 200
        data = response.json()
        tiers = {e["scholarly_tier"] for e in data["extractors"]}
        assert "TIER_1_CLASSICAL" in tiers
        assert "TIER_2_MODERATE" in tiers
        assert "TIER_3_MODERN" in tiers
        assert "TIER_4_SPECULATIVE" in tiers

    def test_list_response_json_valid(self, client):
        """Test that list response matches ExtractorListResponse schema."""
        response = client.get("/api/v1/extractors/list")
        assert response.status_code == 200
        data = response.json()
        # Check required top-level fields
        assert "total_extractors" in data
        assert "extractors" in data
        # Verify it's a list
        assert isinstance(data["extractors"], list)
        assert data["total_extractors"] == len(data["extractors"])
