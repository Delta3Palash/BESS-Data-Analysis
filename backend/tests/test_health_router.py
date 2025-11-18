"""Tests for health check endpoints."""
import pytest
from fastapi import status


class TestHealthEndpoints:
    """Test suite for health check endpoints."""

    def test_basic_health_check(self, client):
        """Test basic health check endpoint."""
        response = client.get("/api/v1/health")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()

        assert data["status"] == "healthy"
        assert "timestamp" in data
        assert "version" in data
        assert "environment" in data

    def test_detailed_health_check(self, client):
        """Test detailed health check endpoint."""
        response = client.get("/api/v1/health/detailed")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()

        assert "status" in data
        assert "dependencies" in data

        # Check that all expected dependencies are present
        dependencies = data["dependencies"]
        assert "postgres" in dependencies
        assert "qdrant" in dependencies
        assert "redis" in dependencies
        assert "openai" in dependencies

        # Each dependency should have health status
        for dep_name, dep_status in dependencies.items():
            assert "healthy" in dep_status
            assert isinstance(dep_status["healthy"], bool)

    def test_readiness_check(self, client):
        """Test Kubernetes readiness probe."""
        response = client.get("/api/v1/health/ready")

        # Should return 200 or 503 depending on DB connection
        assert response.status_code in [
            status.HTTP_200_OK,
            status.HTTP_503_SERVICE_UNAVAILABLE,
        ]

        data = response.json()
        assert "status" in data

    def test_liveness_check(self, client):
        """Test Kubernetes liveness probe."""
        response = client.get("/api/v1/health/live")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "alive"

    @pytest.mark.asyncio
    async def test_health_check_performance(self, client):
        """Test that health checks respond quickly."""
        import time

        start = time.time()
        response = client.get("/api/v1/health")
        duration = time.time() - start

        assert response.status_code == status.HTTP_200_OK
        # Basic health check should be very fast (< 100ms)
        assert duration < 0.1

    def test_health_check_headers(self, client):
        """Test that health check includes process time header."""
        response = client.get("/api/v1/health")

        assert response.status_code == status.HTTP_200_OK
        assert "x-process-time" in response.headers

        # Process time should be a valid float
        process_time = float(response.headers["x-process-time"])
        assert process_time > 0

    def test_detailed_health_check_structure(self, client):
        """Test detailed health check response structure."""
        response = client.get("/api/v1/health/detailed")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()

        # Validate response structure
        assert isinstance(data["dependencies"], dict)

        # Each dependency should have the correct structure
        for dep_name, dep_status in data["dependencies"].items():
            assert "healthy" in dep_status
            # May have latency_ms or error depending on health status
            if dep_status["healthy"]:
                assert "latency_ms" in dep_status or "error" in dep_status
