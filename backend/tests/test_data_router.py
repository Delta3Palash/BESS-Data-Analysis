"""Tests for data management endpoints."""
import pytest
from fastapi import status
from datetime import datetime, timedelta


class TestBESSDataEndpoints:
    """Test suite for BESS data endpoints."""

    def test_get_bess_data_empty(self, client):
        """Test getting BESS data when database is empty."""
        response = client.get("/api/v1/data/bess")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 0

    def test_get_bess_data_with_records(self, client, sample_bess_data):
        """Test getting BESS data with existing records."""
        response = client.get("/api/v1/data/bess")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()

        assert isinstance(data, list)
        assert len(data) == 10  # Should match sample data

        # Validate record structure
        first_record = data[0]
        assert "id" in first_record
        assert "timestamp" in first_record
        assert "soc" in first_record
        assert "bmu1_total_current" in first_record

    def test_get_bess_data_pagination(self, client, sample_bess_data):
        """Test pagination of BESS data."""
        # Get first 5 records
        response = client.get("/api/v1/data/bess?limit=5")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 5

        # Get next 5 records
        response = client.get("/api/v1/data/bess?skip=5&limit=5")
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 5

    def test_get_bess_data_with_date_filter(self, client, sample_bess_data):
        """Test filtering BESS data by date range."""
        start_date = "2023-12-01T00:10:00"
        end_date = "2023-12-01T00:30:00"

        response = client.get(
            f"/api/v1/data/bess?start_date={start_date}&end_date={end_date}"
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()

        # Should have records within date range
        for record in data:
            timestamp = datetime.fromisoformat(record["timestamp"].replace('Z', '+00:00'))
            assert timestamp >= datetime.fromisoformat(start_date)
            assert timestamp <= datetime.fromisoformat(end_date)

    def test_get_bess_data_with_soc_filter(self, client, sample_bess_data):
        """Test filtering BESS data by SOC range."""
        response = client.get("/api/v1/data/bess?min_soc=55&max_soc=65")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()

        # Validate SOC range
        for record in data:
            if record["soc"] is not None:
                assert record["soc"] >= 55
                assert record["soc"] <= 65

    def test_get_bess_data_invalid_pagination(self, client):
        """Test invalid pagination parameters."""
        # Negative skip
        response = client.get("/api/v1/data/bess?skip=-1")
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

        # Limit too large
        response = client.get("/api/v1/data/bess?limit=2000")
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_get_bess_stats(self, client, sample_bess_data):
        """Test BESS data statistics endpoint."""
        response = client.get("/api/v1/data/bess/stats")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()

        assert "total_records" in data
        assert data["total_records"] == 10

        assert "date_range" in data
        assert data["date_range"]["min"] is not None
        assert data["date_range"]["max"] is not None

        assert "soc_range" in data
        assert data["soc_range"]["min"] is not None
        assert data["soc_range"]["max"] is not None

    def test_get_bess_stats_empty(self, client):
        """Test BESS statistics with empty database."""
        response = client.get("/api/v1/data/bess/stats")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()

        assert data["total_records"] == 0
        assert data["date_range"]["min"] is None
        assert data["date_range"]["max"] is None


class TestWarningDataEndpoints:
    """Test suite for warning data endpoints."""

    def test_get_warning_data(self, client, sample_warning_data):
        """Test getting warning data."""
        response = client.get("/api/v1/data/warnings")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()

        assert isinstance(data, list)
        assert len(data) == 20

        # Validate structure
        first_record = data[0]
        assert "id" in first_record
        assert "timestamp" in first_record
        assert "soc" in first_record
        assert "voltage_deviation" in first_record
        assert "warning_triggered" in first_record

    def test_get_warning_data_warnings_only(self, client, sample_warning_data):
        """Test filtering for warnings only."""
        response = client.get("/api/v1/data/warnings?warnings_only=true")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()

        # All returned records should have warning_triggered = 1
        for record in data:
            assert record["warning_triggered"] == 1

    def test_get_warning_data_date_filter(self, client, sample_warning_data):
        """Test filtering warnings by date."""
        start_date = "2023-12-10T05:00:00"

        response = client.get(f"/api/v1/data/warnings?start_date={start_date}")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()

        # Validate dates
        for record in data:
            timestamp = datetime.fromisoformat(record["timestamp"].replace('Z', '+00:00'))
            assert timestamp >= datetime.fromisoformat(start_date)

    def test_get_warning_stats(self, client, sample_warning_data):
        """Test warning data statistics."""
        response = client.get("/api/v1/data/warnings/stats")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()

        assert "total_records" in data
        assert data["total_records"] == 20

        assert "soc_range" in data
        assert "total_warnings" in data["soc_range"]
        assert "warning_rate" in data["soc_range"]

    def test_pagination_warnings(self, client, sample_warning_data):
        """Test warning data pagination."""
        response = client.get("/api/v1/data/warnings?limit=10")

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 10


class TestDataUpload:
    """Test suite for data upload endpoints."""

    def test_upload_non_csv_file(self, client):
        """Test uploading non-CSV file."""
        files = {"file": ("test.txt", b"test data", "text/plain")}
        response = client.post("/api/v1/data/upload/bess", files=files)

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "CSV" in response.json()["detail"]

    def test_upload_csv_file(self, client):
        """Test uploading valid CSV file."""
        csv_content = b"timestamp,soc,current\n2023-12-01 00:00:00,50.0,100.0"
        files = {"file": ("test.csv", csv_content, "text/csv")}

        response = client.post("/api/v1/data/upload/bess", files=files)

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "success"
        assert "rows_processed" in data
