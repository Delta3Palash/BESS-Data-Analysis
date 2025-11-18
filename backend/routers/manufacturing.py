"""
Manufacturing router for BESS manufacturing process tracking API endpoints
"""
from fastapi import APIRouter, HTTPException, Query, status
from typing import List, Optional
from backend.schemas.manufacturing import (
    ManufacturingStage,
    ManufacturingStageCreate,
    ManufacturingStageUpdate,
    ManufacturingStageList,
    ManufacturingStageEnum,
    StageStatus,
    ProductionBatch,
    ProductionBatchCreate
)
from backend.services.manufacturing import manufacturing_service

router = APIRouter(
    prefix="/api/manufacturing",
    tags=["manufacturing"]
)


@router.post("/stages", response_model=ManufacturingStage, status_code=status.HTTP_201_CREATED)
async def create_manufacturing_stage(stage: ManufacturingStageCreate):
    """
    Create a new manufacturing stage record.

    This endpoint allows you to track a specific manufacturing stage
    for a production batch.
    """
    return manufacturing_service.create_manufacturing_stage(stage)


@router.get("/stages", response_model=ManufacturingStageList)
async def list_manufacturing_stages(
    page: int = Query(1, ge=1, description="Page number (starting from 1)"),
    page_size: int = Query(10, ge=1, le=100, description="Number of items per page"),
    batch_id: Optional[str] = Query(None, description="Filter by batch ID"),
    stage: Optional[ManufacturingStageEnum] = Query(None, description="Filter by stage type"),
    status: Optional[StageStatus] = Query(None, description="Filter by status")
):
    """
    List manufacturing stages with pagination and filtering.

    Parameters:
    - page: Page number (default: 1)
    - page_size: Items per page (default: 10, max: 100)
    - batch_id: Filter by production batch ID
    - stage: Filter by manufacturing stage type
    - status: Filter by stage status

    Returns paginated list with metadata.
    """
    return manufacturing_service.list_manufacturing_stages(
        page=page,
        page_size=page_size,
        batch_id=batch_id,
        stage=stage,
        status=status
    )


@router.get("/stages/{stage_id}", response_model=ManufacturingStage)
async def get_manufacturing_stage(stage_id: int):
    """
    Get a specific manufacturing stage by ID.
    """
    stage = manufacturing_service.get_manufacturing_stage(stage_id)
    if not stage:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Manufacturing stage with ID {stage_id} not found"
        )
    return stage


@router.patch("/stages/{stage_id}", response_model=ManufacturingStage)
async def update_manufacturing_stage(stage_id: int, updates: ManufacturingStageUpdate):
    """
    Update a manufacturing stage.

    Use this endpoint to update the status, operator, notes, or completion time
    of a manufacturing stage. Only provided fields will be updated.
    """
    stage = manufacturing_service.update_manufacturing_stage(stage_id, updates)
    if not stage:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Manufacturing stage with ID {stage_id} not found"
        )
    return stage


@router.post("/batches", response_model=ProductionBatch, status_code=status.HTTP_201_CREATED)
async def create_production_batch(batch: ProductionBatchCreate):
    """
    Create a new production batch.

    This endpoint creates a new production batch for tracking
    manufacturing progress across multiple stages.
    """
    return manufacturing_service.create_production_batch(batch)


@router.get("/batches", response_model=List[ProductionBatch])
async def list_production_batches():
    """
    List all production batches.

    Returns all production batches with their current status and completion percentage.
    """
    return manufacturing_service.list_production_batches()


@router.get("/batches/{batch_id}", response_model=ProductionBatch)
async def get_production_batch(batch_id: int):
    """
    Get a specific production batch by ID.
    """
    batch = manufacturing_service.get_production_batch(batch_id)
    if not batch:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Production batch with ID {batch_id} not found"
        )
    return batch
