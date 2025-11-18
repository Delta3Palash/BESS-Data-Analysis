"""Tests for analysis endpoints."""
import pytest
from fastapi import status


class TestFlatSOCAnalysis:
    """Test suite for flat SOC detection."""

    def test_detect_flat_soc(self, client, sample_bess_data):
        """Test flat SOC detection endpoint."""
        response = client.get("/api/v1/analysis/flat-soc")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()

        assert isinstance(data, list)
        # Should return anomaly results
        if len(data) > 0:
            record = data[0]
            assert "timestamp" in record
            assert "soc" in record
            assert "current" in record
            assert "issue" in record
            assert "severity" in record

    def test_detect_flat_soc_with_threshold(self, client, sample_bess_data):
        """Test flat SOC detection with custom threshold."""
        response = client.get(
            "/api/v1/analysis/flat-soc?current_threshold=150&soc_change_threshold=0.5"
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)

    def test_detect_flat_soc_empty_db(self, client):
        """Test flat SOC detection with empty database."""
        response = client.get("/api/v1/analysis/flat-soc")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 0


class TestSBMUViolations:
    """Test suite for SBMU violation detection."""

    def test_detect_sbmu_violations(self, client, sample_bess_data):
        """Test SBMU violation detection."""
        response = client.get("/api/v1/analysis/sbmu-violations")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()

        assert isinstance(data, list)
        # Should analyze SBMU5, 7, 11, 12
        assert len(data) >= 4

        if len(data) > 0:
            violation = data[0]
            assert "sbmu_id" in violation
            assert "violation_count" in violation
            assert "violation_type" in violation
            assert "avg_current" in violation

    def test_sbmu_violation_structure(self, client, sample_bess_data):
        """Test SBMU violation response structure."""
        response = client.get("/api/v1/analysis/sbmu-violations")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()

        for violation in data:
            assert isinstance(violation["sbmu_id"], int)
            assert isinstance(violation["violation_count"], int)
            assert isinstance(violation["violation_type"], str)
            assert isinstance(violation["avg_current"], float)


class TestCurrentImbalance:
    """Test suite for current imbalance detection."""

    def test_detect_current_imbalance(self, client, sample_bess_data):
        """Test current imbalance detection."""
        response = client.get("/api/v1/analysis/current-imbalance")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()

        assert "analysis" in data
        assert "threshold" in data
        assert "imbalances_found" in data
        assert "max_imbalance" in data
        assert "avg_imbalance" in data

    def test_current_imbalance_custom_threshold(self, client, sample_bess_data):
        """Test current imbalance with custom threshold."""
        response = client.get("/api/v1/analysis/current-imbalance?threshold=200")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["threshold"] == 200.0


class TestWarningAnalysis:
    """Test suite for warning analysis endpoints."""

    def test_analyze_warnings_by_soc(self, client, sample_warning_data):
        """Test warning analysis by SOC bins."""
        response = client.get("/api/v1/analysis/warnings-by-soc")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()

        assert isinstance(data, list)
        # Should have 10 SOC bins (0-10%, 10-20%, etc.)
        assert len(data) == 10

        for bin_result in data:
            assert "soc_bin" in bin_result
            assert "warning_count" in bin_result
            assert "percentage" in bin_result

            # Percentages should sum to ~100%
            assert bin_result["percentage"] >= 0
            assert bin_result["percentage"] <= 100

    def test_warnings_by_soc_bin_structure(self, client, sample_warning_data):
        """Test SOC bin response structure."""
        response = client.get("/api/v1/analysis/warnings-by-soc")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()

        # Validate bin labels
        expected_bins = [
            "0-10%", "10-20%", "20-30%", "30-40%", "40-50%",
            "50-60%", "60-70%", "70-80%", "80-90%", "90-100%"
        ]

        bin_labels = [item["soc_bin"] for item in data]
        assert bin_labels == expected_bins

    def test_analyze_warnings_by_day(self, client, sample_warning_data):
        """Test warning analysis by day."""
        response = client.get("/api/v1/analysis/warnings-by-day")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()

        assert isinstance(data, list)

        if len(data) > 0:
            day_result = data[0]
            assert "date" in day_result
            assert "warning_count" in day_result

    def test_warnings_by_day_date_filter(self, client, sample_warning_data):
        """Test daily warnings with date filtering."""
        response = client.get(
            "/api/v1/analysis/warnings-by-day"
            "?start_date=2023-12-10T00:00:00"
            "&end_date=2023-12-10T23:59:59"
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)

    def test_analyze_voltage_deviation(self, client, sample_warning_data):
        """Test voltage deviation analysis."""
        response = client.get("/api/v1/analysis/voltage-deviation")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()

        assert "total_records" in data
        assert "warnings_triggered" in data
        assert "warning_rate" in data
        assert "avg_voltage_deviation" in data
        assert "max_voltage_deviation" in data
        assert "thresholds" in data

        # Validate thresholds
        assert data["thresholds"]["soc"] == 10.0
        assert data["thresholds"]["deviation"] == 50.0

    def test_voltage_deviation_custom_thresholds(self, client, sample_warning_data):
        """Test voltage deviation with custom thresholds."""
        response = client.get(
            "/api/v1/analysis/voltage-deviation"
            "?soc_threshold=20&deviation_threshold=100"
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()

        assert data["thresholds"]["soc"] == 20.0
        assert data["thresholds"]["deviation"] == 100.0

    def test_voltage_deviation_empty_db(self, client):
        """Test voltage deviation analysis with empty database."""
        response = client.get("/api/v1/analysis/voltage-deviation")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()

        assert data["total_records"] == 0
        assert data["warnings_triggered"] == 0


class TestAnalysisPerformance:
    """Test suite for analysis endpoint performance."""

    @pytest.mark.asyncio
    async def test_analysis_endpoint_response_time(self, client, sample_warning_data):
        """Test that analysis endpoints respond in reasonable time."""
        import time

        endpoints = [
            "/api/v1/analysis/warnings-by-soc",
            "/api/v1/analysis/warnings-by-day",
            "/api/v1/analysis/voltage-deviation",
        ]

        for endpoint in endpoints:
            start = time.time()
            response = client.get(endpoint)
            duration = time.time() - start

            assert response.status_code == status.HTTP_200_OK
            # Should respond within 2 seconds
            assert duration < 2.0
