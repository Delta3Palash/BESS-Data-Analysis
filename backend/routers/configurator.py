"""
Configurator router for BESS configuration management API endpoints
"""
from fastapi import APIRouter, HTTPException, status
from typing import List
from backend.schemas.configurator import (
    BatteryConfig,
    BatteryConfigCreate,
    BatteryConfigUpdate,
    SystemParameters,
    SystemParametersCreate
)
from backend.services.configurator import configurator_service

router = APIRouter(
    prefix="/api/configurator",
    tags=["configurator"]
)


@router.post("/battery-configs", response_model=BatteryConfig, status_code=status.HTTP_201_CREATED)
async def create_battery_configuration(config: BatteryConfigCreate):
    """
    Create a new battery configuration.

    This endpoint allows you to define a new BESS battery configuration
    with voltage, capacity, SOC limits, and current limits.
    """
    return configurator_service.create_battery_config(config)


@router.get("/battery-configs", response_model=List[BatteryConfig])
async def list_battery_configurations(active_only: bool = True):
    """
    List all battery configurations.

    Parameters:
    - active_only: If True, only return active configurations (default: True)
    """
    return configurator_service.list_battery_configs(active_only=active_only)


@router.get("/battery-configs/{config_id}", response_model=BatteryConfig)
async def get_battery_configuration(config_id: int):
    """
    Get a specific battery configuration by ID.
    """
    config = configurator_service.get_battery_config(config_id)
    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Battery configuration with ID {config_id} not found"
        )
    return config


@router.patch("/battery-configs/{config_id}", response_model=BatteryConfig)
async def update_battery_configuration(config_id: int, updates: BatteryConfigUpdate):
    """
    Update a battery configuration.

    Only provided fields will be updated.
    """
    config = configurator_service.update_battery_config(config_id, updates)
    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Battery configuration with ID {config_id} not found"
        )
    return config


@router.delete("/battery-configs/{config_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_battery_configuration(config_id: int):
    """
    Soft delete a battery configuration.

    The configuration will be marked as inactive but not removed from the database.
    """
    success = configurator_service.delete_battery_config(config_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Battery configuration with ID {config_id} not found"
        )
    return None


@router.post("/system-parameters", response_model=SystemParameters, status_code=status.HTTP_201_CREATED)
async def create_system_parameters(params: SystemParametersCreate):
    """
    Create system parameters for a battery configuration.

    This includes safety thresholds like voltage deviation, temperature limits,
    and current imbalance thresholds.
    """
    # Verify config exists
    config = configurator_service.get_battery_config(params.config_id)
    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Battery configuration with ID {params.config_id} not found"
        )
    return configurator_service.create_system_parameters(params)


@router.get("/system-parameters/{config_id}", response_model=SystemParameters)
async def get_system_parameters(config_id: int):
    """
    Get system parameters for a specific battery configuration.
    """
    params = configurator_service.get_system_parameters(config_id)
    if not params:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"System parameters for configuration ID {config_id} not found"
        )
    return params
