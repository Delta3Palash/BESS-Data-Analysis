"""Tests for metrics endpoints."""
import pytest
from httpx import AsyncClient


@pytest.mark.unit
async def test_metrics_endpoint(client: AsyncClient):
    """Test Prometheus metrics endpoint."""
    response = await client.get("/api/v1/metrics")

    assert response.status_code == 200
    # Prometheus metrics should be in text format
    assert response.headers["content-type"].startswith("text/plain")

    # Check for expected metrics
    content = response.text
    assert "http_requests_total" in content or "TYPE" in content
