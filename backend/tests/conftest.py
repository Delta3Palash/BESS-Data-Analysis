"""Pytest configuration and fixtures."""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db
from app.models.bess import BESSData, WarningData
from datetime import datetime, timedelta


# Create in-memory SQLite database for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db():
    """Create a fresh database for each test."""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db):
    """Create a test client with database dependency override."""

    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def sample_bess_data(db):
    """Create sample BESS data for testing."""
    base_time = datetime(2023, 12, 1, 0, 0, 0)

    data = []
    for i in range(10):
        record = BESSData(
            timestamp=base_time + timedelta(minutes=i * 5),
            bmu1_total_current=100.0 + i * 10,
            soc=50.0 + i * 2,
            charge_current_limit=200.0,
            discharge_current_limit=-200.0,
            sbmu5_current=80.0 + i * 5,
            sbmu7_current=75.0 + i * 5,
            sbmu11_current=70.0 + i * 5,
            sbmu12_current=65.0 + i * 5,
            sbmu5_charge_limit=150.0,
            sbmu5_discharge_limit=-150.0,
        )
        data.append(record)
        db.add(record)

    db.commit()
    return data


@pytest.fixture
def sample_warning_data(db):
    """Create sample warning data for testing."""
    base_time = datetime(2023, 12, 10, 0, 0, 0)

    data = []
    for i in range(20):
        # Create warnings with varying SOC and voltage deviation
        soc = 10.0 + (i * 5)
        voltage_dev = 30.0 + (i * 10)
        warning = 1 if (soc >= 10 and voltage_dev >= 50) else 0

        record = WarningData(
            timestamp=base_time + timedelta(hours=i),
            soc=soc,
            rack_current=50.0 + i * 2,
            rack_avg_temp=25.0 + i * 0.5,
            rack_max_temp=30.0 + i * 0.5,
            rack_min_temp=20.0 + i * 0.5,
            max_cell_voltage=3.7 + i * 0.01,
            min_cell_voltage=3.5 + i * 0.01,
            voltage_deviation=voltage_dev,
            warning_triggered=warning,
        )
        data.append(record)
        db.add(record)

    db.commit()
    return data
