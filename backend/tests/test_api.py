"""
Tests for API endpoints.
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


class TestHealthEndpoints:
    """Tests for health check endpoints."""
    
    def test_root_endpoint(self):
        """Test root endpoint."""
        response = client.get("/")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"
    
    def test_health_endpoint(self):
        """Test health endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"


class TestFundsEndpoints:
    """Tests for funds endpoints."""
    
    def test_list_funds(self):
        """Test list funds endpoint."""
        response = client.get("/api/funds")
        assert response.status_code == 200
        data = response.json()
        assert "funds" in data
        assert "count" in data
    
    def test_get_fund_not_found(self):
        """Test get fund with invalid ID."""
        response = client.get("/api/funds/INVALID_FUND")
        assert response.status_code == 404


class TestRebalanceEndpoints:
    """Tests for rebalance endpoints."""
    
    def test_get_horizons(self):
        """Test get horizon options."""
        response = client.get("/api/rebalance/horizons")
        assert response.status_code == 200
        data = response.json()
        assert "horizons" in data
        assert len(data["horizons"]) == 3
    
    def test_rebalance_suggestion(self):
        """Test rebalance suggestion."""
        response = client.post("/api/rebalance", json={
            "goal_horizon": "long",
            "current_allocation": {"equity_pct": 60, "debt_pct": 40},
            "portfolio_value": 1000000,
            "risk_tolerance": "moderate"
        })
        assert response.status_code == 200
        data = response.json()
        assert "needs_rebalance" in data
        assert "rationale" in data
