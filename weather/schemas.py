
"""Pydantic schemas for weather data and validation."""
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List, Dict
from datetime import datetime
from enum import Enum


class ValidationStatus(str, Enum):
    PENDING = "pending"
    PROVISIONAL = "provisional"
    CONFIDENT = "confident"
    DEGRADED = "degraded"
    CONFLICT = "conflict"
    BLOCKED = "blocked"


class QualityFlag(str, Enum):
    GOOD = "good"
    SUSPECT = "suspect"
    BAD = "bad"
    INTERPOLATED = "interpolated"
    MISSING = "missing"


class SourceName(str, Enum):
    PVGIS = "pvgis"
    NSRDB = "nsrdb"
    ERA5 = "era5"
    SOLARGIS = "solargis"
    USER = "user"


class WeatherRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")
    timestamp: datetime
    ghi: float = Field(ge=0, le=1400)
    dni: float = Field(ge=0, le=1400)
    dhi: float = Field(ge=0, le=800)
    temp_air: float = Field(ge=-30, le=60)
    wind_speed: float = Field(ge=0, le=50)
    quality: QualityFlag = QualityFlag.GOOD


class WeatherDataset(BaseModel):
    model_config = ConfigDict(extra="forbid")
    location_id: str
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    start_date: datetime
    end_date: datetime
    records: List[WeatherRecord]
    
    @property
    def annual_ghi_kwh(self) -> float:
        return sum(r.ghi for r in self.records) / 1000 if self.records else 0
    @property
    def average_temp(self) -> float:
        """Average temperature in °C."""
        return sum(r.temp_air for r in self.records) / len(self.records) if self.records else 0
    


class WeatherProvenance(BaseModel):
    model_config = ConfigDict(extra="forbid")
    validation_status: ValidationStatus = ValidationStatus.PENDING
    consensus_confidence: float = Field(default=0.0, ge=0, le=1)
    sources_used: List[SourceName] = Field(default_factory=list)
    primary_source: Optional[SourceName] = None
    cross_validated_at: Optional[datetime] = None
    raw_data_hashes: Dict[str, str] = Field(default_factory=dict)
    consensus_algorithm_version: str = "1.0.0"
    validation_notes: List[str] = Field(default_factory=list)
    
    @property
    def is_bankable(self) -> bool:
        return self.consensus_confidence >= 0.90 and self.validation_status == ValidationStatus.CONFIDENT


class WeatherRequest(BaseModel):
    location_id: str
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    start_date: datetime
    end_date: datetime
    force_refresh: bool = False
    require_bankable: bool = False


class WeatherResponse(BaseModel):
    request_id: str
    location_id: str
    status: ValidationStatus
    confidence: float
    dataset: Optional[WeatherDataset] = None
    provenance: Optional[WeatherProvenance] = None
    errors: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)


class FetchResult(BaseModel):
    source: SourceName
    success: bool
    records: Optional[List[WeatherRecord]] = None
    error: Optional[str] = None
    fetch_duration_ms: float = 0
    hash: Optional[str] = None

    @property
    def total_records(self) -> int:
        """Total number of records."""
        return len(self.records)
