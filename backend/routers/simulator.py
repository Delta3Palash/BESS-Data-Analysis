"""
Simulator router for BESS simulation and testing API endpoints
"""
from fastapi import APIRouter, HTTPException, Query, status
from typing import List, Optional
from backend.schemas.simulator import (
    SimulationConfig,
    SimulationConfigCreate,
    SimulationRun,
    SimulationRunCreate,
    SimulationRunUpdate,
    SimulationRunList,
    SimulationType,
    SimulationStatus,
    SimulationResult,
    SimulationResultCreate
)
from backend.services.simulator import simulator_service

router = APIRouter(
    prefix="/api/simulator",
    tags=["simulator"]
)


@router.post("/configs", response_model=SimulationConfig, status_code=status.HTTP_201_CREATED)
async def create_simulation_config(config: SimulationConfigCreate):
    """
    Create a new simulation configuration.

    This endpoint allows you to define a simulation scenario with parameters
    like simulation type, duration, initial conditions, and custom parameters.
    """
    return simulator_service.create_simulation_config(config)


@router.get("/configs", response_model=List[SimulationConfig])
async def list_simulation_configs(
    simulation_type: Optional[SimulationType] = Query(None, description="Filter by simulation type")
):
    """
    List all simulation configurations.

    Parameters:
    - simulation_type: Filter by simulation type (optional)
    """
    return simulator_service.list_simulation_configs(simulation_type=simulation_type)


@router.get("/configs/{config_id}", response_model=SimulationConfig)
async def get_simulation_config(config_id: int):
    """
    Get a specific simulation configuration by ID.
    """
    config = simulator_service.get_simulation_config(config_id)
    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Simulation configuration with ID {config_id} not found"
        )
    return config


@router.post("/runs", response_model=SimulationRun, status_code=status.HTTP_201_CREATED)
async def create_simulation_run(run: SimulationRunCreate):
    """
    Create a new simulation run.

    This endpoint queues a new simulation run based on an existing configuration.
    The simulation will be executed asynchronously.
    """
    result = simulator_service.create_simulation_run(run)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Simulation configuration with ID {run.config_id} not found"
        )
    return result


@router.get("/runs", response_model=SimulationRunList)
async def list_simulation_runs(
    page: int = Query(1, ge=1, description="Page number (starting from 1)"),
    page_size: int = Query(10, ge=1, le=100, description="Number of items per page"),
    config_id: Optional[int] = Query(None, description="Filter by configuration ID"),
    status: Optional[SimulationStatus] = Query(None, description="Filter by run status"),
    simulation_type: Optional[SimulationType] = Query(None, description="Filter by simulation type")
):
    """
    List simulation runs with pagination and filtering.

    Parameters:
    - page: Page number (default: 1)
    - page_size: Items per page (default: 10, max: 100)
    - config_id: Filter by simulation configuration ID
    - status: Filter by run status
    - simulation_type: Filter by simulation type

    Returns paginated list with metadata including total count and pages.
    """
    return simulator_service.list_simulation_runs(
        page=page,
        page_size=page_size,
        config_id=config_id,
        status=status,
        simulation_type=simulation_type
    )


@router.get("/runs/{run_id}", response_model=SimulationRun)
async def get_simulation_run(run_id: int):
    """
    Get a specific simulation run by ID.

    Returns detailed information about the simulation run including
    status, progress, timing, and any error messages.
    """
    run = simulator_service.get_simulation_run(run_id)
    if not run:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Simulation run with ID {run_id} not found"
        )
    return run


@router.patch("/runs/{run_id}", response_model=SimulationRun)
async def update_simulation_run(run_id: int, updates: SimulationRunUpdate):
    """
    Update a simulation run.

    Use this endpoint to update the status, progress, or error message
    of a running simulation. Only provided fields will be updated.
    """
    run = simulator_service.update_simulation_run(run_id, updates)
    if not run:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Simulation run with ID {run_id} not found"
        )
    return run


@router.post("/results", response_model=SimulationResult, status_code=status.HTTP_201_CREATED)
async def create_simulation_result(result: SimulationResultCreate):
    """
    Create simulation results for a completed run.

    This endpoint stores the results, metrics, warnings, and detected anomalies
    from a completed simulation.
    """
    created_result = simulator_service.create_simulation_result(result)
    if not created_result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Simulation run with ID {result.run_id} not found"
        )
    return created_result


@router.get("/results/{run_id}", response_model=SimulationResult)
async def get_simulation_result(run_id: int):
    """
    Get simulation results for a specific run.

    Returns detailed metrics, warnings, and analysis from the simulation.
    """
    result = simulator_service.get_simulation_result(run_id)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Simulation results for run ID {run_id} not found"
        )
    return result
