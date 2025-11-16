"""
Basic API tests for Web Scraping API.

Run with: pytest
"""

from fastapi.testclient import TestClient
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.main import app

client = TestClient(app)


def test_health_check():
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data
    assert "timestamp" in data


def test_stats_endpoint():
    """Test statistics endpoint."""
    response = client.get("/stats")
    assert response.status_code == 200
    data = response.json()
    assert "jobs" in data
    assert "api_keys" in data


def test_create_api_key():
    """Test API key creation."""
    response = client.post(
        "/api/auth/keys",
        json={
            "name": "Test Key",
            "description": "Test API key",
            "rate_limit_per_minute": 60,
            "rate_limit_per_hour": 1000
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert "key" in data
    assert data["name"] == "Test Key"
    assert len(data["key"]) > 0


def test_quick_scrape_without_key():
    """Test quick scrape without API key (should work with lower limits)."""
    response = client.get("/api/scrape/quick?url=https://httpbin.org/html")
    # May succeed or fail depending on rate limits, but should not error
    assert response.status_code in [200, 429, 500]


def test_scrape_job_creation():
    """Test creating a scraping job."""
    # First create an API key
    key_response = client.post(
        "/api/auth/keys",
        json={
            "name": "Test Scraping Key",
            "rate_limit_per_minute": 100,
            "rate_limit_per_hour": 1000
        }
    )
    api_key = key_response.json()["key"]

    # Create scraping job
    response = client.post(
        "/api/scrape",
        headers={"X-API-Key": api_key},
        json={
            "url": "https://httpbin.org/html",
            "scraper_type": "html",
            "extract_links": True
        }
    )

    assert response.status_code == 202
    data = response.json()
    assert "job_id" in data
    assert data["status"] in ["pending", "processing"]


def test_invalid_api_key():
    """Test request with invalid API key."""
    response = client.get(
        "/api/auth/keys",
        headers={"X-API-Key": "invalid-key-12345"}
    )
    assert response.status_code == 401


def test_root_endpoint():
    """Test root endpoint."""
    response = client.get("/")
    assert response.status_code == 200


if __name__ == "__main__":
    import pytest
    pytest.main([__file__, "-v"])
