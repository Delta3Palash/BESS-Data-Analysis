"""Pytest configuration and fixtures."""
import pytest
import asyncio
from datetime import datetime
from typing import AsyncGenerator
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from app.main import app
from app.services.database import Base, get_db
from app.services.redis_service import RedisService, get_redis
from app.services.qdrant_service import QdrantService, get_qdrant
from app.services.openai_service import OpenAIService, get_openai

# Test database URL
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


# Create test engine
test_engine = create_async_engine(
    TEST_DATABASE_URL,
    echo=False,
)

# Create test session maker
TestSessionLocal = async_sessionmaker(
    test_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    """Create a test database session."""
    # Create tables
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # Create session
    async with TestSessionLocal() as session:
        yield session

    # Drop tables
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
def mock_redis():
    """Mock Redis service."""
    class MockRedis(RedisService):
        def __init__(self):
            self.cache = {}

        async def connect(self):
            pass

        async def disconnect(self):
            pass

        async def get(self, key: str):
            return self.cache.get(key)

        async def set(self, key: str, value, expire_seconds: int = 300):
            self.cache[key] = value
            return True

        async def delete(self, key: str):
            self.cache.pop(key, None)
            return True

        async def check_health(self):
            return True, 1.0, {"mock": True}

    return MockRedis()


@pytest.fixture
def mock_qdrant():
    """Mock Qdrant service."""
    class MockQdrant(QdrantService):
        async def connect(self):
            pass

        async def disconnect(self):
            pass

        async def check_health(self):
            return True, 1.0, {"mock": True}

    return MockQdrant()


@pytest.fixture
def mock_openai():
    """Mock OpenAI service."""
    class MockOpenAI(OpenAIService):
        async def connect(self):
            pass

        async def disconnect(self):
            pass

        async def check_health(self):
            return True, 1.0, {"mock": True}

        async def get_embedding(self, text: str):
            return [0.1] * 1536  # Mock embedding

        async def analyze_anomaly(self, anomaly_data: dict):
            return "Mock analysis"

    return MockOpenAI()


@pytest.fixture
async def client(db_session, mock_redis, mock_qdrant, mock_openai) -> AsyncGenerator[AsyncClient, None]:
    """Create test client with dependency overrides."""

    async def override_get_db():
        yield db_session

    async def override_get_redis():
        return mock_redis

    async def override_get_qdrant():
        return mock_qdrant

    async def override_get_openai():
        return mock_openai

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_redis] = override_get_redis
    app.dependency_overrides[get_qdrant] = override_get_qdrant
    app.dependency_overrides[get_openai] = override_get_openai

    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()


@pytest.fixture
def sample_bess_data():
    """Sample BESS data for testing."""
    return [
        {
            "timestamp": datetime(2024, 1, 1, 12, 0, 0),
            "bmu_total_current": 100.0,
            "soc": 50.0,
            "rack_voltage_deviation_mv": 30.0,
            "temperature": 22.0,
        },
        {
            "timestamp": datetime(2024, 1, 1, 12, 1, 0),
            "bmu_total_current": 150.0,
            "soc": 50.0,  # Flat SOC
            "rack_voltage_deviation_mv": 60.0,  # High deviation
            "temperature": 23.0,
        },
        {
            "timestamp": datetime(2024, 1, 1, 12, 2, 0),
            "bmu_total_current": -50.0,
            "soc": 49.5,
            "rack_voltage_deviation_mv": 25.0,
            "temperature": 28.0,  # High temperature
        },
    ]
