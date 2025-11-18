"""
Configurator service layer for BESS configuration management
"""
from typing import List, Optional
from datetime import datetime
from backend.schemas.configurator import (
    BatteryConfig,
    BatteryConfigCreate,
    BatteryConfigUpdate,
    SystemParameters,
    SystemParametersCreate
)


class ConfiguratorService:
    """Service for managing BESS configurations"""

    def __init__(self):
        # In-memory storage (replace with database in production)
        self._battery_configs: List[dict] = []
        self._system_parameters: List[dict] = []
        self._config_id_counter = 1
        self._params_id_counter = 1

        # Initialize with default config
        self._initialize_defaults()

    def _initialize_defaults(self):
        """Initialize with a default configuration"""
        default_config = {
            "id": self._config_id_counter,
            "name": "Default BESS Config",
            "nominal_voltage": 720.0,
            "capacity": 200.0,
            "min_soc": 10.0,
            "max_soc": 90.0,
            "max_charge_current": 1779.0,
            "max_discharge_current": 1779.0,
            "created_at": datetime.utcnow(),
            "updated_at": None,
            "is_active": True
        }
        self._battery_configs.append(default_config)
        self._config_id_counter += 1

        default_params = {
            "id": self._params_id_counter,
            "config_id": 1,
            "voltage_deviation_threshold": 50.0,
            "temperature_max": 45.0,
            "temperature_min": -10.0,
            "current_imbalance_threshold": 5.0,
            "created_at": datetime.utcnow()
        }
        self._system_parameters.append(default_params)
        self._params_id_counter += 1

    def create_battery_config(self, config: BatteryConfigCreate) -> BatteryConfig:
        """Create a new battery configuration"""
        new_config = {
            "id": self._config_id_counter,
            **config.model_dump(),
            "created_at": datetime.utcnow(),
            "updated_at": None,
            "is_active": True
        }
        self._battery_configs.append(new_config)
        self._config_id_counter += 1
        return BatteryConfig(**new_config)

    def get_battery_config(self, config_id: int) -> Optional[BatteryConfig]:
        """Get a battery configuration by ID"""
        for config in self._battery_configs:
            if config["id"] == config_id:
                return BatteryConfig(**config)
        return None

    def list_battery_configs(self, active_only: bool = True) -> List[BatteryConfig]:
        """List all battery configurations"""
        configs = self._battery_configs
        if active_only:
            configs = [c for c in configs if c.get("is_active", True)]
        return [BatteryConfig(**c) for c in configs]

    def update_battery_config(self, config_id: int, updates: BatteryConfigUpdate) -> Optional[BatteryConfig]:
        """Update a battery configuration"""
        for config in self._battery_configs:
            if config["id"] == config_id:
                update_data = updates.model_dump(exclude_unset=True)
                config.update(update_data)
                config["updated_at"] = datetime.utcnow()
                return BatteryConfig(**config)
        return None

    def delete_battery_config(self, config_id: int) -> bool:
        """Soft delete a battery configuration"""
        for config in self._battery_configs:
            if config["id"] == config_id:
                config["is_active"] = False
                config["updated_at"] = datetime.utcnow()
                return True
        return False

    def create_system_parameters(self, params: SystemParametersCreate) -> SystemParameters:
        """Create system parameters for a configuration"""
        new_params = {
            "id": self._params_id_counter,
            **params.model_dump(),
            "created_at": datetime.utcnow()
        }
        self._system_parameters.append(new_params)
        self._params_id_counter += 1
        return SystemParameters(**new_params)

    def get_system_parameters(self, config_id: int) -> Optional[SystemParameters]:
        """Get system parameters for a configuration"""
        for params in self._system_parameters:
            if params["config_id"] == config_id:
                return SystemParameters(**params)
        return None


# Global instance
configurator_service = ConfiguratorService()
