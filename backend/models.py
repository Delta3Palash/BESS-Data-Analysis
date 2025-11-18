"""
SQLAlchemy database models for BESS data.
"""
from sqlalchemy import Column, Integer, Float, DateTime, String, Index, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()


class BMUMeasurement(Base):
    """
    Battery Management Unit measurements (Task 1 data).
    Represents high-level battery system metrics.
    """
    __tablename__ = "bmu_measurements"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, nullable=False, index=True)

    # BMU1 Metrics
    total_current = Column(Float, nullable=True, comment="Total current (A)")
    soc = Column(Float, nullable=True, comment="State of Charge (%)")
    max_charge_current = Column(Float, nullable=True, comment="Max charge current (A)")
    max_disch_current = Column(Float, nullable=True, comment="Max discharge current (A)")
    max_cell_volt = Column(Float, nullable=True, comment="Max cell voltage (V)")
    min_cell_volt = Column(Float, nullable=True, comment="Min cell voltage (V)")
    max_cell_temp = Column(Float, nullable=True, comment="Max cell temperature (°C)")
    min_cell_temp = Column(Float, nullable=True, comment="Min cell temperature (°C)")

    # Relationships
    sbmu_measurements = relationship("SBMUMeasurement", back_populates="bmu_measurement")

    # Indexes for common queries
    __table_args__ = (
        Index('ix_bmu_timestamp_soc', 'timestamp', 'soc'),
        Index('ix_bmu_soc', 'soc'),
    )

    def __repr__(self):
        return f"<BMUMeasurement(timestamp={self.timestamp}, soc={self.soc})>"


class SBMUMeasurement(Base):
    """
    Sub Battery Management Unit measurements (Task 1 data).
    Represents individual SBMU metrics (12 SBMUs per BMU).
    """
    __tablename__ = "sbmu_measurements"

    id = Column(Integer, primary_key=True, index=True)
    bmu_measurement_id = Column(Integer, ForeignKey("bmu_measurements.id"), nullable=False)
    timestamp = Column(DateTime, nullable=False, index=True)

    # SBMU identification
    sbmu_number = Column(Integer, nullable=False, comment="SBMU number (1-12)")

    # SBMU Metrics
    max_allowed_charge_current = Column(Float, nullable=True, comment="Max allowed charge current (A)")
    max_allowed_discharge_current = Column(Float, nullable=True, comment="Max allowed discharge current (A)")
    current = Column(Float, nullable=True, comment="Actual current (A)")

    # Relationships
    bmu_measurement = relationship("BMUMeasurement", back_populates="sbmu_measurements")

    # Indexes for common queries
    __table_args__ = (
        Index('ix_sbmu_timestamp_number', 'timestamp', 'sbmu_number'),
        Index('ix_sbmu_bmu_id', 'bmu_measurement_id'),
    )

    def __repr__(self):
        return f"<SBMUMeasurement(sbmu={self.sbmu_number}, timestamp={self.timestamp})>"


class RackMeasurement(Base):
    """
    Rack-level cell measurements (Task 2 data).
    Represents aggregated rack metrics over time.
    78,425 time-series entries with cell voltage and temperature data.
    """
    __tablename__ = "rack_measurements"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, nullable=False, index=True)

    # State of Charge
    soc = Column(Float, nullable=True, comment="State of Charge (%)")

    # Current
    rack_current = Column(Float, nullable=True, comment="Rack current (A)")

    # Temperature
    rack_max_temp = Column(Float, nullable=True, comment="Max rack temperature (°C)")
    rack_min_temp = Column(Float, nullable=True, comment="Min rack temperature (°C)")

    # Cell Voltage
    rack_avg_cell_volt = Column(Float, nullable=True, comment="Average cell voltage (V)")
    rack_max_cell_volt = Column(Float, nullable=True, comment="Max cell voltage (V)")
    rack_min_cell_volt = Column(Float, nullable=True, comment="Min cell voltage (V)")
    rack_voltage_deviation_mv = Column(Float, nullable=True, comment="Voltage deviation (mV)")

    # Computed fields for easier querying
    @property
    def temp_range(self) -> float:
        """Calculate temperature range."""
        if self.rack_max_temp is not None and self.rack_min_temp is not None:
            return self.rack_max_temp - self.rack_min_temp
        return None

    @property
    def voltage_range(self) -> float:
        """Calculate voltage range in V."""
        if self.rack_max_cell_volt is not None and self.rack_min_cell_volt is not None:
            return self.rack_max_cell_volt - self.rack_min_cell_volt
        return None

    @property
    def is_warning_condition(self) -> bool:
        """Check if this measurement meets warning conditions."""
        # Warning: SOC >= 10% AND voltage_deviation >= 50mV
        return (
            self.soc is not None and self.soc >= 10.0 and
            self.rack_voltage_deviation_mv is not None and self.rack_voltage_deviation_mv >= 50.0
        )

    # Indexes for common queries
    __table_args__ = (
        Index('ix_rack_timestamp_soc', 'timestamp', 'soc'),
        Index('ix_rack_soc_voltage_dev', 'soc', 'rack_voltage_deviation_mv'),
        Index('ix_rack_timestamp', 'timestamp'),
    )

    def __repr__(self):
        return f"<RackMeasurement(timestamp={self.timestamp}, soc={self.soc}, warning={self.is_warning_condition})>"
