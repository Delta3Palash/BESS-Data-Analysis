"""Tests for data management endpoints."""
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime
from app.services.database import BESSReading


@pytest.mark.unit
async def test_query_data_empty(client: AsyncClient):
    """Test querying data when database is empty."""
    response = await client.post(
        "/api/v1/data/query",
        json={
            "limit": 100,
            "offset": 0,
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["total_count"] == 0
    assert data["returned_count"] == 0
    assert data["data"] == []


@pytest.mark.unit
async def test_query_data_with_results(
    client: AsyncClient, db_session: AsyncSession, sample_bess_data
):
    """Test querying data with results."""
    # Insert sample data
    for item in sample_bess_data:
        reading = BESSReading(**item)
        db_session.add(reading)
    await db_session.commit()

    response = await client.post(
        "/api/v1/data/query",
        json={
            "limit": 100,
            "offset": 0,
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["total_count"] == 3
    assert data["returned_count"] == 3
    assert len(data["data"]) == 3


@pytest.mark.unit
async def test_query_data_with_pagination(
    client: AsyncClient, db_session: AsyncSession, sample_bess_data
):
    """Test querying data with pagination."""
    # Insert sample data
    for item in sample_bess_data:
        reading = BESSReading(**item)
        db_session.add(reading)
    await db_session.commit()

    response = await client.post(
        "/api/v1/data/query",
        json={
            "limit": 2,
            "offset": 0,
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["total_count"] == 3
    assert data["returned_count"] == 2


@pytest.mark.unit
async def test_query_data_with_time_filter(
    client: AsyncClient, db_session: AsyncSession, sample_bess_data
):
    """Test querying data with time filters."""
    # Insert sample data
    for item in sample_bess_data:
        reading = BESSReading(**item)
        db_session.add(reading)
    await db_session.commit()

    response = await client.post(
        "/api/v1/data/query",
        json={
            "start_time": "2024-01-01T12:01:00",
            "limit": 100,
            "offset": 0,
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["returned_count"] == 2  # Only 2 readings after 12:01


@pytest.mark.unit
async def test_get_stats_empty(client: AsyncClient):
    """Test getting stats when database is empty."""
    response = await client.get("/api/v1/data/stats")

    assert response.status_code == 200
    data = response.json()
    assert data["total_records"] == 0


@pytest.mark.unit
async def test_get_stats_with_data(
    client: AsyncClient, db_session: AsyncSession, sample_bess_data
):
    """Test getting stats with data."""
    # Insert sample data
    for item in sample_bess_data:
        reading = BESSReading(**item)
        db_session.add(reading)
    await db_session.commit()

    response = await client.get("/api/v1/data/stats")

    assert response.status_code == 200
    data = response.json()
    assert data["total_records"] == 3
    assert "date_range" in data
    assert "averages" in data
    assert data["averages"]["soc"] > 0


@pytest.mark.unit
async def test_clear_data(
    client: AsyncClient, db_session: AsyncSession, sample_bess_data
):
    """Test clearing all data."""
    # Insert sample data
    for item in sample_bess_data:
        reading = BESSReading(**item)
        db_session.add(reading)
    await db_session.commit()

    # Clear data
    response = await client.delete("/api/v1/data/clear")
    assert response.status_code == 200

    # Verify data is cleared
    stats_response = await client.get("/api/v1/data/stats")
    stats = stats_response.json()
    assert stats["total_records"] == 0
