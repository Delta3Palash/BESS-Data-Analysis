"""Tests for health check endpoints."""
import pytest
from httpx import AsyncClient


@pytest.mark.unit
async def test_health_check(client: AsyncClient):
    """Test comprehensive health check endpoint."""
    response = await client.get("/api/v1/health")

    assert response.status_code == 200
    data = response.json()

    assert "status" in data
    assert "timestamp" in data
    assert "services" in data
    assert "version" in data

    # Check services
    assert len(data["services"]) == 4
    service_names = [s["service"] for s in data["services"]]
    assert "postgresql" in service_names
    assert "redis" in service_names
    assert "qdrant" in service_names
    assert "openai" in service_names

    # All mock services should be healthy
    for service in data["services"]:
        assert service["status"] == "healthy"
        assert "latency_ms" in service


@pytest.mark.unit
async def test_liveness_probe(client: AsyncClient):
    """Test liveness probe endpoint."""
    response = await client.get("/api/v1/health/liveness")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "alive"


@pytest.mark.unit
async def test_readiness_probe(client: AsyncClient):
    """Test readiness probe endpoint."""
    response = await client.get("/api/v1/health/readiness")

    assert response.status_code == 200
    data = response.json()
    assert "status" in data


@pytest.mark.unit
async def test_health_check_service_details(client: AsyncClient):
    """Test that health check returns service details."""
    response = await client.get("/api/v1/health")

    assert response.status_code == 200
    data = response.json()

    for service in data["services"]:
        assert "details" in service
        if service["status"] == "healthy":
            assert service["latency_ms"] >= 0
