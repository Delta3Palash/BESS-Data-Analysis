"""
BESS Data Analysis API - Main Application

FastAPI application for BESS battery cell data analysis with PostgreSQL and Qdrant vector search.
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from datetime import datetime
import logging

from config import settings
from database import engine, init_db
from qdrant_setup import qdrant_manager
from routers import cells, search
from schemas import HealthCheckResponse

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="BESS Data Analysis API",
    description="""
    API for Battery Energy Storage System (BESS) data analysis.

    Features:
    - PostgreSQL database for structured cell measurements
    - Qdrant vector search for semantic queries
    - RESTful endpoints for CRUD operations
    - Analytics and aggregation endpoints
    - Time-series data support

    ## Data Sources
    - **Task 1**: BMU/SBMU measurements (4,915 records)
    - **Task 2**: Rack-level cell measurements (78,425 records)

    ## Getting Started
    1. Start services: `docker-compose up -d`
    2. Seed database: `python seed_postgres.py`
    3. Seed vector search: `python seed_qdrant.py`
    4. Start API: `uvicorn main:app --reload`

    ## Environment Variables
    All environment variables are optional with sensible defaults.
    See `.env.example` for configuration options.
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(cells.router)
app.include_router(search.router)


# Exception handlers
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "error": str(exc) if settings.environment == "development" else "An error occurred"
        }
    )


# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize services on startup."""
    logger.info("Starting BESS Data Analysis API...")
    logger.info(f"Environment: {settings.environment}")
    logger.info(f"Database: {settings.database_url.split('@')[-1] if '@' in settings.database_url else 'configured'}")
    logger.info(f"Qdrant: {settings.qdrant_host}:{settings.qdrant_port}")

    # Test database connection
    try:
        engine.connect()
        logger.info("✓ Database connection successful")
    except Exception as e:
        logger.warning(f"✗ Database connection failed: {e}")
        logger.warning("  Database endpoints will not work until PostgreSQL is available")

    # Test Qdrant connection
    if qdrant_manager.is_available():
        logger.info("✓ Qdrant connection successful")
    else:
        logger.warning("✗ Qdrant connection failed")
        logger.warning("  Vector search endpoints will not work until Qdrant is available")

    logger.info("API ready! Visit /docs for interactive documentation")


# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    logger.info("Shutting down BESS Data Analysis API...")


# Root endpoint
@app.get("/", tags=["general"])
async def root():
    """API root endpoint."""
    return {
        "message": "BESS Data Analysis API",
        "version": "1.0.0",
        "documentation": "/docs",
        "health": "/health"
    }


# Health check endpoint
@app.get("/health", response_model=HealthCheckResponse, tags=["general"])
async def health_check():
    """
    Health check endpoint.

    Checks the status of database and Qdrant connections.
    """
    # Check database
    db_status = "healthy"
    try:
        engine.connect()
    except Exception as e:
        db_status = f"unhealthy: {str(e)}"
        logger.warning(f"Database health check failed: {e}")

    # Check Qdrant
    qdrant_status = "healthy" if qdrant_manager.is_available() else "unavailable"

    # Overall status
    overall_status = "healthy" if db_status == "healthy" else "degraded"

    return HealthCheckResponse(
        status=overall_status,
        timestamp=datetime.utcnow(),
        database=db_status,
        qdrant=qdrant_status,
        version="1.0.0"
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.api_reload,
        log_level=settings.log_level.lower()
    )
