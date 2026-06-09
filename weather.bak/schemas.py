"""Pydantic schemas for weather data and validation."""
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List, Dict, Literal
from datetime import datetime
from decimal import Decimal
from enum import Enum


# ============================================================================
# Enums
# ============================================================================

class ValidationStatus(str, Enum):
    """Weather validation status."""
    PENDING = "PENDING"
    PROVISIONAL = "PROVISIONAL"
    CONFIDENT = "CONFIDENT"
    DEGRADED = "DEGRADED"
    CONFLICT = "CONFLICT"
    BLOCKED = "BLOCKED"


class QualityFlag(str, Enum):
    """Per-timestamp quality flags."""
    GOOD = "GOOD"
    SUSPECT = "SUSPECT"
    BAD = "BAD"
    INTERPOLATED = "INTERPOLATED"
    MISSING = "MISSING"


# ============================================================================
# Weather Data Models
# ============================================================================

class WeatherReading(BaseModel):
    """Single timestamp weather reading."""
    model_config = ConfigDict(extra="forbid")
    
    timestamp: datetime
    ghi: float = Field(default=0.0, ge=0, le=1400, description="Global Horizontal Irradiance (W/m²)")
    dni: float = Field(default=0.0, ge=0, le=1400, description="Direct Normal Irradiance (W/m²)")
    dhi: float = Field(default=0.0, ge=0, le=800, description="Diffuse Horizontal Irradiance (W/m²)")
    temp_air: float = Field(default=20.0, ge=-30, le=60, description="Air temperature (°C)")
    wind_speed: float = Field(default=3.0, ge=0, le=50, description="Wind speed (m/s)")
    quality_flag: QualityFlag = Field(default=QualityFlag.GOOD)
    source_contributions: Dict[str, float] = Field(default_factory=dict)


class WeatherDataset(BaseModel):
    """Complete weather dataset with provenance."""
    model_config = ConfigDict(extra="forbid")
    
    location_id: str
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    start_date: datetime
    end_date: datetime
    readings: List[WeatherReading]
    
    @property
    def annual_ghi_kwh(self) -> float:
        """Calculate annual GHI in kWh/m²."""
        return sum(r.ghi for r in self.readings) / 1000
    
    @property
    def average_temp(self) -> float:
        """Average annual temperature."""
        return sum(r.temp_air for r in self.readings) / len(self.readings)


# ============================================================================
# Provenance Models
# ============================================================================

class WeatherProvenance(BaseModel):
    """Weather data reliability metadata."""
    model_config = ConfigDict(extra="forbid")
    
    validation_status: ValidationStatus = Field(default=ValidationStatus.PENDING)
    consensus_confidence: float = Field(default=0.0, ge=0, le=1)
    sources_used: List[str] = Field(default_factory=list)
    primary_source: str = Field(default="unknown")
    cross_validated_at: Optional[datetime] = Field(default=None)
    raw_data_hashes: Dict[str, str] = Field(default_factory=dict)
    consensus_algorithm_version: str = Field(default="1.0.0")
    validation_notes: List[str] = Field(default_factory=list)
    
    @property
    def is_bankable(self) -> bool:
        """Returns True if confidence meets bankable threshold (90%)."""
        return self.consensus_confidence >= 0.90 and self.validation_status == ValidationStatus.CONFIDENT
    
    @property
    def is_provisional(self) -> bool:
        return self.validation_status == ValidationStatus.PROVISIONAL


# ============================================================================
# Request/Response Models
# ============================================================================

class WeatherRequest(BaseModel):
    """User request for weather data."""
    model_config = ConfigDict(extra="forbid")
    
    location_id: str
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    start_date: datetime
    end_date: datetime
    force_refresh: bool = Field(default=False)
    preferred_sources: Optional[List[str]] = Field(default=None)
    require_bankable: bool = Field(default=False)


class WeatherResponse(BaseModel):
    """Response after weather processing."""
    model_config = ConfigDict(extra="forbid")
    
    request_id: str
    location_id: str
    status: ValidationStatus
    confidence: float
    dataset: Optional[WeatherDataset] = Field(default=None)
    provenance: Optional[WeatherProvenance] = Field(default=None)
    errors: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
