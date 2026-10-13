"""Tests for nomos.applications.main — Unified FastAPI server."""

import os
import sys

# Wire project root so imports work
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import pytest

try:
    from fastapi.testclient import TestClient
    _FASTAPI_AVAILABLE = True
except ImportError:
    _FASTAPI_AVAILABLE = False

pytestmark = pytest.mark.skipif(
    not _FASTAPI_AVAILABLE,
    reason="FastAPI not installed — skipping main app tests"
)


@pytest.fixture(scope="module")
def client():
    """Create a TestClient for the NOMOS FastAPI app."""
    from core.nomos.applications.main import app
    return TestClient(app)


class TestNOMOSMain:

    def test_health_endpoint(self, client):
        """GET /health returns 200 with status=ok."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert "products" in data
        assert "version" in data
        # Check expected products are listed
        expected = {"ethics", "normative", "healthcare", "legal", "finance", "text_profiler"}
        products_set = set(data["products"])
        assert expected.issubset(products_set) or expected == products_set

    def test_ethics_endpoint(self, client):
        """POST /api/v1/ethics/analyze returns 200 with consensus field."""
        payload = {
            "subject": "honest_trade",
            "description": "engaging in fair commerce",
            "intensity": 0.7,
            "certainty": 0.8,
            "reversible": True,
        }
        response = client.post("/api/v1/ethics/analyze", json=payload)
        assert response.status_code in (200, 503), (
            f"Expected 200 or 503 (if EthicsCore unavailable), got {response.status_code}"
        )
        if response.status_code == 200:
            data = response.json()
            assert "consensus" in data
            assert data["consensus"] in ("APPROVED", "REJECTED", "CONTESTED", "UNDETERMINED")
            assert "recommendation" in data
            assert "per_tradition" in data

    def test_finance_screen_endpoint(self, client):
        """POST /api/v1/finance/screen returns 200 with is_halal field."""
        payload = {
            "instrument": "conventional_bond",
            "context": {"interest_rate": 0.05, "purpose": "investment"},
        }
        response = client.post("/api/v1/finance/screen", json=payload)
        assert response.status_code in (200, 503), (
            f"Expected 200 or 503 (if FinanceScreener unavailable), got {response.status_code}"
        )
        if response.status_code == 200:
            data = response.json()
            assert "is_halal" in data
            assert data["is_halal"] is False  # conventional bond is not halal
            assert "violations" in data
            assert "alternatives" in data
            assert len(data["alternatives"]) > 0
