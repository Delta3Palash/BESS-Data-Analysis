"""Database connection and operations."""
import asyncio
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import Column, Integer, Float, DateTime, String, text
from app.config import get_settings

settings = get_settings()


class Base(DeclarativeBase):
    """Base class for SQLAlchemy models."""
    pass


class BESSReading(Base):
    """BESS sensor reading model."""
    __tablename__ = "bess_readings"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, nullable=False, index=True)
    bmu_total_current = Column(Float, nullable=False)
    soc = Column(Float, nullable=False)
    rack_voltage_deviation_mv = Column(Float, nullable=True)
    temperature = Column(Float, nullable=True)
    rack_current = Column(Float, nullable=True)
    data_source = Column(String(50), nullable=True)


# Create async engine
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DATABASE_ECHO,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
)

# Create async session maker
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency for getting database sessions."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


async def init_db() -> None:
    """Initialize database tables."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def check_db_health() -> tuple[bool, float, dict]:
    """
    Check database health.

    Returns:
        tuple: (is_healthy, latency_ms, details)
    """
    import time

    start = time.time()
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
            latency = (time.time() - start) * 1000
            return True, latency, {"pool_size": engine.pool.size()}
    except Exception as e:
        latency = (time.time() - start) * 1000
        return False, latency, {"error": str(e)}


async def close_db() -> None:
    """Close database connections."""
    await engine.dispose()
