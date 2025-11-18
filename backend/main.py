"""
Main FastAPI application for BESS Data Analysis Platform

This application provides REST API endpoints for:
- Configurator: Battery configuration management
- Manufacturing: Production tracking and quality control
- Simulator: BESS simulation and testing
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routers import configurator, manufacturing, simulator

# Create FastAPI application
app = FastAPI(
    title="BESS Data Analysis API",
    description="""
    Battery Energy Storage System (BESS) Management Platform API

    This API provides comprehensive functionality for:

    ## Configurator
    * Create and manage battery configurations
    * Define system parameters and safety thresholds
    * Track configuration versions

    ## Manufacturing
    * Track manufacturing stages and processes
    * Monitor production batches
    * Quality control and testing workflows
    * Pagination and filtering for manufacturing data

    ## Simulator
    * Configure and run BESS simulations
    * Track simulation runs with status monitoring
    * Analyze simulation results and metrics
    * Pagination and filtering for simulation data

    Built for fault detection, operational analysis, and performance optimization.
    """,
    version="1.0.0",
    contact={
        "name": "BESS Data Analysis Team",
        "url": "https://github.com/Delta3Palash/BESS-Data-Analysis"
    },
    license_info={
        "name": "MIT",
    }
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(configurator.router)
app.include_router(manufacturing.router)
app.include_router(simulator.router)


@app.get("/", tags=["root"])
async def root():
    """
    Root endpoint - API information and health check
    """
    return {
        "name": "BESS Data Analysis API",
        "version": "1.0.0",
        "status": "operational",
        "endpoints": {
            "configurator": "/api/configurator",
            "manufacturing": "/api/manufacturing",
            "simulator": "/api/simulator",
            "docs": "/docs",
            "openapi": "/openapi.json"
        },
        "description": "Battery Energy Storage System Management and Simulation Platform"
    }


@app.get("/health", tags=["health"])
async def health_check():
    """
    Health check endpoint for monitoring
    """
    return {
        "status": "healthy",
        "services": {
            "configurator": "operational",
            "manufacturing": "operational",
            "simulator": "operational"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "backend.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
