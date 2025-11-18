"""Tests for BESS analysis endpoints."""
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from app.services.database import BESSReading


@pytest.mark.unit
async def test_detect_anomalies_no_data(client: AsyncClient):
    """Test anomaly detection with no data."""
    response = await client.post(
        "/api/v1/analysis/detect-anomalies",
        json={
            "analysis_type": "anomaly_detection",
        },
    )

    assert response.status_code == 404


@pytest.mark.unit
async def test_detect_anomalies_with_data(
    client: AsyncClient, db_session: AsyncSession, sample_bess_data
):
    """Test anomaly detection with sample data."""
    # Insert sample data
    for item in sample_bess_data:
        reading = BESSReading(**item)
        db_session.add(reading)
    await db_session.commit()

    response = await client.post(
        "/api/v1/analysis/detect-anomalies",
        json={
            "analysis_type": "anomaly_detection",
        },
    )

    assert response.status_code == 200
    data = response.json()

    assert data["analysis_type"] == "anomaly_detection"
    assert "data_points_analyzed" in data
    assert data["data_points_analyzed"] == 3
    assert "anomalies" in data
    assert "summary" in data
    assert "recommendations" in data


@pytest.mark.unit
async def test_detect_flat_soc_anomaly(
    client: AsyncClient, db_session: AsyncSession
):
    """Test detection of flat SOC anomaly."""
    # Create data with flat SOC
    readings = [
        BESSReading(
            timestamp=datetime(2024, 1, 1, 12, 0, 0),
            bmu_total_current=100.0,
            soc=50.0,
            rack_voltage_deviation_mv=30.0,
            temperature=22.0,
        ),
        BESSReading(
            timestamp=datetime(2024, 1, 1, 12, 1, 0),
            bmu_total_current=100.0,
            soc=50.0,  # Flat SOC despite current
            rack_voltage_deviation_mv=30.0,
            temperature=22.0,
        ),
    ]

    for reading in readings:
        db_session.add(reading)
    await db_session.commit()

    response = await client.post(
        "/api/v1/analysis/detect-anomalies",
        json={
            "analysis_type": "anomaly_detection",
        },
    )

    assert response.status_code == 200
    data = response.json()

    # Should detect flat SOC anomaly
    flat_soc_anomalies = [
        a for a in data["anomalies"]
        if a["anomaly_type"] == "flat_soc_during_current_flow"
    ]
    assert len(flat_soc_anomalies) > 0


@pytest.mark.unit
async def test_detect_voltage_deviation_anomaly(
    client: AsyncClient, db_session: AsyncSession
):
    """Test detection of high voltage deviation anomaly."""
    reading = BESSReading(
        timestamp=datetime(2024, 1, 1, 12, 0, 0),
        bmu_total_current=100.0,
        soc=50.0,
        rack_voltage_deviation_mv=80.0,  # High deviation
        temperature=22.0,
    )
    db_session.add(reading)
    await db_session.commit()

    response = await client.post(
        "/api/v1/analysis/detect-anomalies",
        json={
            "analysis_type": "anomaly_detection",
        },
    )

    assert response.status_code == 200
    data = response.json()

    # Should detect voltage deviation anomaly
    voltage_anomalies = [
        a for a in data["anomalies"]
        if a["anomaly_type"] == "high_voltage_deviation"
    ]
    assert len(voltage_anomalies) > 0


@pytest.mark.unit
async def test_get_current_status_no_data(client: AsyncClient):
    """Test getting current status with no data."""
    response = await client.get("/api/v1/analysis/current-status")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "no_data"


@pytest.mark.unit
async def test_get_current_status_with_data(
    client: AsyncClient, db_session: AsyncSession
):
    """Test getting current status with data."""
    reading = BESSReading(
        timestamp=datetime(2024, 1, 1, 12, 0, 0),
        bmu_total_current=100.0,
        soc=50.0,
        rack_voltage_deviation_mv=30.0,
        temperature=22.0,
    )
    db_session.add(reading)
    await db_session.commit()

    response = await client.get("/api/v1/analysis/current-status")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] in ["normal", "warning", "caution"]
    assert "metrics" in data
    assert data["metrics"]["soc"] == 50.0


@pytest.mark.unit
async def test_get_current_status_low_soc_warning(
    client: AsyncClient, db_session: AsyncSession
):
    """Test warning for low SOC."""
    reading = BESSReading(
        timestamp=datetime(2024, 1, 1, 12, 0, 0),
        bmu_total_current=100.0,
        soc=5.0,  # Low SOC
        rack_voltage_deviation_mv=30.0,
        temperature=22.0,
    )
    db_session.add(reading)
    await db_session.commit()

    response = await client.get("/api/v1/analysis/current-status")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "warning"
    assert "Low SOC" in data["warnings"]
