"""Weather records and validation"""

from enum import Enum
from typing import Optional, List, Dict
from datetime import datetime, timezone
from pydantic import Field

from .base import SKINBaseModel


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


class WeatherRecord(SKINBaseModel):
    """Single timestamp weather reading"""
    
    timestamp: datetime
    ghi: float = Field(ge=0, le=1400)  # W/m²
    dni: float = Field(ge=0, le=1400)  # W/m²
    dhi: float = Field(ge=0, le=800)   # W/m²
    temp_air: float = Field(ge=-30, le=60)  # °C
    wind_speed: float = Field(ge=0, le=50)  # m/s
    quality: QualityFlag = QualityFlag.GOOD


class WeatherDataset(SKINBaseModel):
    """Complete weather dataset"""
    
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
        return sum(r.temp_air for r in self.records) / len(self.records) if self.records else 0


class WeatherProvenance(SKINBaseModel):
    """Weather data reliability metadata"""
    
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
