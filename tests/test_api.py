"""API endpoint tests."""

from fastapi.testclient import TestClient


def test_health_check(client: TestClient) -> None:
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data


def test_readiness_check(client: TestClient) -> None:
    """Test readiness check endpoint."""
    response = client.get("/health/ready")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ready"
    assert "checks" in data


def test_analyze_image_not_implemented(client: TestClient) -> None:
    """Test that analyze endpoint returns 501 until implemented."""
    response = client.post(
        "/v1/analyze/image",
        json={
            "image": {"url": "https://example.com/image.jpg"},
            "options": {"room_type": True},
        },
    )
    # Should return 501 Not Implemented for now
    assert response.status_code == 501


def test_analyze_batch_not_implemented(client: TestClient) -> None:
    """Test that batch endpoint returns 501 until implemented."""
    response = client.post(
        "/v1/analyze/batch",
        json={
            "images": [{"url": "https://example.com/image1.jpg"}],
            "options": {"room_type": True},
        },
    )
    assert response.status_code == 501


def test_analyze_property_not_implemented(client: TestClient) -> None:
    """Test that property endpoint returns 501 until implemented."""
    response = client.post(
        "/v1/analyze/property",
        json={
            "property_id": "test_123",
            "images": [{"url": "https://example.com/image1.jpg"}],
            "property_type": "apartment",
        },
    )
    assert response.status_code == 501
