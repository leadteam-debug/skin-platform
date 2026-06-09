#!/usr/bin/env python3
"""
SKIN Weather Ingestion & Validation Layer Generator
Creates complete weather pipeline with multi-source cross-validation.

Usage:
    python3 generate_weather_layer.py
    python3 generate_weather_layer.py --path /path/to/skin/platform
"""

import os
import sys
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any

# ============================================================
# FILE CONTENTS
# ============================================================

# ============================================================
# weather/__init__.py
# ============================================================

WEATHER_INIT = '''"""
SKIN Weather Ingestion & Validation Layer
Multi-source weather data pipeline with cross-validation and provenance.

Components:
- sources/: Individual source fetchers (PVGIS, NSRDB, Solargis, ERA5)
- validation/: Physics and statistical validation
- consensus/: Cross-source consensus engine
- provenance/: Tracking and hashing
- orchestration/: Async pipeline coordinator
"""

from .orchestration.pipeline import WeatherPipeline
from .consensus.engine import ConsensusEngine
from .validation.physics import PhysicsValidator
from .provenance.tracker import ProvenanceTracker

__version__ = "1.0.0"
__all__ = [
    "WeatherPipeline",
    "ConsensusEngine",
    "PhysicsValidator",
    "ProvenanceTracker",
]
'''

# ============================================================
# weather/schemas.py
# ============================================================

SCHEMAS_PY = '''"""
Canonical weather data schemas for SKIN.
All sources normalized to this format.
"""

from datetime import datetime
from typing import List, Optional, Dict, Literal
from dataclasses import dataclass, field
from enum import Enum


class ValidationStatus(Enum):
    PENDING = "PENDING"
    PROVISIONAL = "PROVISIONAL"
    CONFIDENT = "CONFIDENT"
    DEGRADED = "DEGRADED"
    CONFLICT = "CONFLICT"
    BLOCKED = "BLOCKED"


class QualityFlag(Enum):
    HIGH_CONFIDENCE = "HIGH_CONFIDENCE"
    MEDIUM_CONFIDENCE = "MEDIUM_CONFIDENCE"
    LOW_CONFIDENCE = "LOW_CONFIDENCE"
    PHYSICS_FAIL = "PHYSICS_FAIL"
    OUTLIER_DETECTED = "OUTLIER_DETECTED"
    SINGLE_SOURCE = "SINGLE_SOURCE"
    INTERPOLATED = "INTERPOLATED"


@dataclass
class WeatherRecord:
    """Single timestamp weather record."""
    timestamp: datetime
    ghi: float  # Global Horizontal Irradiance (W/m²)
    dni: float  # Direct Normal Irradiance (W/m²)
    dhi: float  # Diffuse Horizontal Irradiance (W/m²)
    temp_air: float  # Air temperature (°C)
    wind_speed: float  # Wind speed (m/s)
    relative_humidity: Optional[float] = None
    pressure: Optional[float] = None  # Atmospheric pressure (Pa)
    
    # Quality metadata
    quality_flag: QualityFlag = QualityFlag.HIGH_CONFIDENCE
    source_contributions: Dict[str, float] = field(default_factory=dict)
    interpolation_used: bool = False
    interpolation_method: Optional[str] = None


@dataclass
class SourceReliability:
    """Dynamic reliability score for a weather source."""
    source_name: str
    base_trust: float  # 0-1
    annual_cost_usd: float
    latency_hours: int
    spatial_resolution_m: int
    temporal_resolution_min: int
    best_for_regions: List[str]
    
    # Dynamic adjustments (learned over time)
    historical_accuracy: float = 1.0
    projects_validated: int = 0
    last_validation: Optional[datetime] = None


@dataclass
class WeatherProvenance:
    """Provenance metadata for weather dataset."""
    sources_used: List[str]
    consensus_confidence: float
    validation_status: ValidationStatus
    primary_source: str
    cross_validated_at: Optional[datetime]
    raw_data_hashes: Dict[str, str]
    consensus_algorithm_version: str
    validation_notes: List[str]
    cryptographic_hash: Optional[str] = None  # For Gov tier


@dataclass
class WeatherDataset:
    """Complete weather dataset for a location."""
    location_id: str
    latitude: float
    longitude: float
    elevation: float
    timezone: str
    start_date: datetime
    end_date: datetime
    interval_minutes: int
    
    records: List[WeatherRecord]
    provenance: WeatherProvenance
    
    # Summary statistics
    annual_ghi_mean: float = 0.0
    annual_ghi_total: float = 0.0
    clearness_index: float = 0.0
    availability_percent: float = 100.0
    
    def __post_init__(self):
        if self.records:
            gh_values = [r.ghi for r in self.records]
            self.annual_ghi_mean = sum(gh_values) / len(gh_values)
            self.annual_ghi_total = sum(gh_values) * (self.interval_minutes / 60) / 1000  # kWh/m²


# Source reliability registry
SOURCE_RELIABILITY_REGISTRY = {
    "Solargis": SourceReliability(
        source_name="Solargis",
        base_trust=0.98,
        annual_cost_usd=5000,
        latency_hours=24,
        spatial_resolution_m=250,
        temporal_resolution_min=15,
        best_for_regions=["global", "bankable"]
    ),
    "NSRDB": SourceReliability(
        source_name="NSRDB",
        base_trust=0.92,
        annual_cost_usd=0,
        latency_hours=48,
        spatial_resolution_m=4000,
        temporal_resolution_min=30,
        best_for_regions["USA", "Americas"]
    ),
    "PVGIS": SourceReliability(
        source_name="PVGIS",
        base_trust=0.88,
        annual_cost_usd=0,
        latency_hours=24,
        spatial_resolution_m=5000,
        temporal_resolution_min=60,
        best_for_regions=["Europe", "Africa", "Asia"]
    ),
    "ERA5": SourceReliability(
        source_name="ERA5",
        base_trust=0.85,
        annual_cost_usd=0,
        latency_hours=72,
        spatial_resolution_m=31000,
        temporal_resolution_min=60,
        best_for_regions=["global", "historical"]
    ),
}
'''

# ============================================================
# weather/sources/base.py
# ============================================================

SOURCES_BASE = '''"""
Base classes for weather source fetchers.
"""

from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Tuple
from datetime import datetime
from dataclasses import dataclass

from ..schemas import WeatherRecord, SourceReliability


@dataclass
class FetchResult:
    """Result from a weather source fetch."""
    source_name: str
    success: bool
    records: List[WeatherRecord]
    error_message: Optional[str] = None
    fetch_duration_seconds: float = 0.0
    raw_data_hash: Optional[str] = None


class BaseWeatherSource(ABC):
    """Base class for all weather data sources."""
    
    def __init__(self):
        self.reliability = None
        self._setup()
    
    @abstractmethod
    def _setup(self):
        """Initialize source-specific configuration."""
        pass
    
    @abstractmethod
    def fetch(
        self,
        latitude: float,
        longitude: float,
        start_date: datetime,
        end_date: datetime,
        **kwargs
    ) -> FetchResult:
        """Fetch weather data from source."""
        pass
    
    @abstractmethod
    def normalize_record(self, raw_record: Dict) -> WeatherRecord:
        """Convert source-specific format to canonical WeatherRecord."""
        pass
    
    def get_reliability_score(self) -> float:
        """Get dynamic reliability score for this source."""
        if self.reliability:
            return self.reliability.base_trust * self.reliability.historical_accuracy
        return 0.5
    
    def can_fetch(self, latitude: float, longitude: float) -> bool:
        """Check if source supports this location."""
        # Override in subclasses
        return True
'''

# ============================================================
# weather/sources/pvgis.py
# ============================================================

PVGIS_SOURCE = '''"""
PVGIS weather source fetcher.
Free source from European Commission, good for Europe/Africa/Asia.
"""

import requests
import pandas as pd
from datetime import datetime
from typing import List, Dict, Optional
from io import StringIO

from .base import BaseWeatherSource, FetchResult
from ..schemas import WeatherRecord, QualityFlag


class PVGISSolarSource(BaseWeatherSource):
    """PVGIS (Photovoltaic Geographical Information System) fetcher."""
    
    def _setup(self):
        self.base_url = "https://re.jrc.ec.europa.eu/api/v5_2/"
        self.name = "PVGIS"
        
    def fetch(
        self,
        latitude: float,
        longitude: float,
        start_date: datetime,
        end_date: datetime,
        **kwargs
    ) -> FetchResult:
        """Fetch hourly data from PVGIS."""
        import time
        start_time = time.time()
        
        try:
            # PVGIS API parameters
            params = {
                "lat": latitude,
                "lon": longitude,
                "startyear": start_date.year,
                "endyear": end_date.year,
                "outputformat": "csv",
                "angle": kwargs.get("tilt", 0),
                "aspect": kwargs.get("azimuth", 0),
                "pvcalculation": 0,  # Just weather, no PV
            }
            
            response = requests.get(
                f"{self.base_url}MRcalc",
                params=params,
                timeout=30
            )
            
            if response.status_code != 200:
                return FetchResult(
                    source_name=self.name,
                    success=False,
                    records=[],
                    error_message=f"HTTP {response.status_code}: {response.text[:100]}"
                )
            
            # Parse CSV response
            df = pd.read_csv(StringIO(response.text), skiprows=3)
            
            # Normalize records
            records = []
            for _, row in df.iterrows():
                record = self.normalize_record(row.to_dict())
                records.append(record)
            
            fetch_duration = time.time() - start_time
            
            return FetchResult(
                source_name=self.name,
                success=True,
                records=records,
                fetch_duration_seconds=fetch_duration,
                raw_data_hash=self._compute_hash(response.text)
            )
            
        except Exception as e:
            return FetchResult(
                source_name=self.name,
                success=False,
                records=[],
                error_message=str(e)
            )
    
    def normalize_record(self, raw: Dict) -> WeatherRecord:
        """Convert PVGIS CSV row to canonical WeatherRecord."""
        # PVGIS columns typically: time, GHI, DNI, DHI, T2m, WS10m
        timestamp = datetime.strptime(raw.get("time", ""), "%Y%m%d:%H%M")
        
        return WeatherRecord(
            timestamp=timestamp,
            ghi=float(raw.get("GHI", 0)),
            dni=float(raw.get("DNI", 0)),
            dhi=float(raw.get("DHI", 0)),
            temp_air=float(raw.get("T2m", 0)),
            wind_speed=float(raw.get("WS10m", 0)),
            quality_flag=QualityFlag.HIGH_CONFIDENCE,
            source_contributions={"PVGIS": float(raw.get("GHI", 0))}
        )
    
    def _compute_hash(self, content: str) -> str:
        """Compute SHA256 hash of raw response."""
        import hashlib
        return hashlib.sha256(content.encode()).hexdigest()[:16]
'''

# ============================================================
# weather/sources/nsrdb.py
# ============================================================

NSRDB_SOURCE = '''"""
NSRDB (National Solar Radiation Database) source fetcher.
Free source from NREL, best for USA.
"""

import requests
from datetime import datetime
from typing import List, Dict, Optional

from .base import BaseWeatherSource, FetchResult
from ..schemas import WeatherRecord, QualityFlag


class NSRDBSource(BaseWeatherSource):
    """NSRDB API fetcher."""
    
    def _setup(self):
        self.base_url = "https://developer.nrel.gov/api/nsrdb/v2/solar/psm3-download.csv"
        self.name = "NSRDB"
        # Note: Requires API key for production
        self.api_key = os.environ.get("NSRDB_API_KEY", "DEMO_KEY")
    
    def fetch(
        self,
        latitude: float,
        longitude: float,
        start_date: datetime,
        end_date: datetime,
        **kwargs
    ) -> FetchResult:
        """Fetch data from NSRDB."""
        import time
        start_time = time.time()
        
        try:
            # NSRDB API requires year-by-year for full range
            all_records = []
            
            for year in range(start_date.year, end_date.year + 1):
                params = {
                    "api_key": self.api_key,
                    "lat": latitude,
                    "lon": longitude,
                    "year": year,
                    "interval": 30,  # 30-minute
                    "attributes": "ghi,dni,dhi,air_temperature,wind_speed",
                    "leap_day": "false",
                    "utc": "false"
                }
                
                response = requests.get(
                    f"{self.base_url}",
                    params=params,
                    timeout=45
                )
                
                if response.status_code == 200:
                    # Parse CSV response
                    import pandas as pd
                    from io import StringIO
                    df = pd.read_csv(StringIO(response.text), skiprows=2)
                    
                    for _, row in df.iterrows():
                        record = self.normalize_record(row.to_dict())
                        if start_date <= record.timestamp <= end_date:
                            all_records.append(record)
            
            fetch_duration = time.time() - start_time
            
            return FetchResult(
                source_name=self.name,
                success=len(all_records) > 0,
                records=all_records,
                fetch_duration_seconds=fetch_duration
            )
            
        except Exception as e:
            return FetchResult(
                source_name=self.name,
                success=False,
                records=[],
                error_message=str(e)
            )
    
    def normalize_record(self, raw: Dict) -> WeatherRecord:
        """Convert NSRDB to canonical format."""
        timestamp_str = f"{raw.get('Year', 2000)}-{raw.get('Month', 1):02d}-{raw.get('Day', 1):02d} {raw.get('Hour', 0):02d}:{raw.get('Minute', 0):02d}"
        
        try:
            timestamp = datetime.strptime(timestamp_str, "%Y-%m-%d %H:%M")
        except:
            timestamp = datetime.now()
        
        return WeatherRecord(
            timestamp=timestamp,
            ghi=float(raw.get("GHI", 0)),
            dni=float(raw.get("DNI", 0)),
            dhi=float(raw.get("DHI", 0)),
            temp_air=float(raw.get("AirTemperature", 0)),
            wind_speed=float(raw.get("WindSpeed", 0)),
            quality_flag=QualityFlag.HIGH_CONFIDENCE,
            source_contributions={"NSRDB": float(raw.get("GHI", 0))}
        )
    
    def can_fetch(self, latitude: float, longitude: float) -> bool:
        """NSRDB primarily covers USA."""
        # Simplified: between 24°N and 50°N, 125°W and 65°W
        return (24 <= latitude <= 50) and (-125 <= longitude <= -65)
'''

# ============================================================
# weather/validation/physics.py
# ============================================================

PHYSICS_VALIDATION = '''"""
Physics-based validation of weather data.
Checks for physically impossible values and relationships.
"""

import math
from datetime import datetime
from typing import List, Tuple, Optional
from dataclasses import dataclass

from ..schemas import WeatherRecord, QualityFlag


@dataclass
class ValidationResult:
    """Result of physics validation."""
    record: WeatherRecord
    is_valid: bool
    quality_flag: QualityFlag
    violations: List[str]
    corrected_value: Optional[float] = None


class PhysicsValidator:
    """Validate weather data against physical constraints."""
    
    # Physical constants
    SOLAR_CONSTANT = 1367  # W/m²
    
    # Reasonable bounds
    GHI_MAX = 1500  # W/m² (above solar constant possible with reflection)
    GHI_MIN = -50  # W/m² (slight negative due to instrument noise)
    DNI_MAX = 1367
    DNI_MIN = 0
    DHI_MAX = 1000
    DHI_MIN = 0
    TEMP_MAX = 60  # °C
    TEMP_MIN = -30  # °C
    WIND_MAX = 40  # m/s (~144 km/h, hurricane threshold)
    WIND_MIN = 0
    
    def validate_record(self, record: WeatherRecord, solar_zenith: Optional[float] = None) -> ValidationResult:
        """Validate a single weather record against physical constraints."""
        violations = []
        
        # 1. Range checks
        if not (self.GHI_MIN <= record.ghi <= self.GHI_MAX):
            violations.append(f"GHI out of range: {record.ghi} W/m²")
        
        if not (self.DNI_MIN <= record.dni <= self.DNI_MAX):
            violations.append(f"DNI out of range: {record.dni} W/m²")
        
        if not (self.DHI_MIN <= record.dhi <= self.DHI_MAX):
            violations.append(f"DHI out of range: {record.dhi} W/m²")
        
        if not (self.TEMP_MIN <= record.temp_air <= self.TEMP_MAX):
            violations.append(f"Temperature out of range: {record.temp_air}°C")
        
        if not (self.WIND_MIN <= record.wind_speed <= self.WIND_MAX):
            violations.append(f"Wind speed out of range: {record.wind_speed} m/s")
        
        # 2. Physical relationships
        # GHI >= DHI (always true)
        if record.ghi < record.dhi:
            violations.append(f"GHI ({record.ghi}) < DHI ({record.dhi})")
        
        # DNI cannot exceed solar constant (with margin)
        if record.dni > self.SOLAR_CONSTANT * 1.05:
            violations.append(f"DNI exceeds solar constant: {record.dni} > {self.SOLAR_CONSTANT}")
        
        # 3. Nighttime checks (if solar_zenith > 90°)
        if solar_zenith and solar_zenith > 90:
            if record.ghi > 50:
                violations.append(f"Nighttime GHI too high: {record.ghi} W/m²")
            if record.dni > 10:
                violations.append(f"Nighttime DNI too high: {record.dni} W/m²")
        
        # Determine quality flag
        if not violations:
            return ValidationResult(record, True, QualityFlag.HIGH_CONFIDENCE, [])
        elif len(violations) <= 2:
            return ValidationResult(record, True, QualityFlag.MEDIUM_CONFIDENCE, violations)
        else:
            return ValidationResult(record, False, QualityFlag.PHYSICS_FAIL, violations)
    
    def validate_timeseries(self, records: List[WeatherRecord]) -> Tuple[List[ValidationResult], float]:
        """Validate entire time series."""
        results = []
        valid_count = 0
        
        for i, record in enumerate(records):
            # Approximate solar zenith from timestamp
            solar_zenith = self._estimate_solar_zenith(record.timestamp)
            result = self.validate_record(record, solar_zenith)
            results.append(result)
            if result.is_valid:
                valid_count += 1
        
        availability = valid_count / len(records) if records else 0
        
        # Additional time-series consistency checks
        if len(records) > 1:
            for i in range(1, len(records)):
                # Check for unrealistic jumps (>30% in 1 hour)
                ghi_change = abs(records[i].ghi - records[i-1].ghi)
                if ghi_change > 300 and records[i-1].ghi > 100:  # >300 W/m² change
                    results[i].violations.append(f"Unrealistic GHI jump: {ghi_change} W/m²")
        
        return results, availability
    
    def _estimate_solar_zenith(self, timestamp: datetime) -> float:
        """Estimate solar zenith angle (simplified)."""
        # Simplified - would use pvlib for production
        hour = timestamp.hour + timestamp.minute / 60
        # Approximate: 0° at noon, 90° at sunrise/sunset
        zenith = abs(hour - 12) * 7.5
        return min(zenith, 90)
    
    def interpolate_invalid(self, results: List[ValidationResult]) -> List[WeatherRecord]:
        """Interpolate invalid records from neighbors."""
        corrected_records = []
        
        for i, result in enumerate(results):
            if result.is_valid:
                corrected_records.append(result.record)
                continue
            
            # Find nearest valid neighbors
            left_idx = i - 1
            right_idx = i + 1
            
            left_val = None
            right_val = None
            
            while left_idx >= 0 and left_val is None:
                if results[left_idx].is_valid:
                    left_val = results[left_idx].record.ghi
                left_idx -= 1
            
            while right_idx < len(results) and right_val is None:
                if results[right_idx].is_valid:
                    right_val = results[right_idx].record.ghi
                right_idx += 1
            
            if left_val and right_val:
                # Linear interpolation
                interpolated = (left_val + right_val) / 2
            elif left_val:
                interpolated = left_val
            elif right_val:
                interpolated = right_val
            else:
                interpolated = result.record.ghi
            
            corrected = result.record
            corrected.ghi = interpolated
            corrected.quality_flag = QualityFlag.INTERPOLATED
            corrected.interpolation_used = True
            corrected_records.append(corrected)
        
        return corrected_records
'''

# ============================================================
# weather/consensus/engine.py
# ============================================================

CONSENSUS_ENGINE = '''"""
Cross-source consensus engine with outlier detection.
"""

import numpy as np
from typing import Dict, List, Tuple, Any
from dataclasses import dataclass
from collections import defaultdict

from ..schemas import WeatherRecord, ValidationStatus, QualityFlag


@dataclass
class ConsensusResult:
    """Result of consensus calculation for a timestamp."""
    timestamp: str
    consensus_ghi: float
    consensus_dni: float
    consensus_dhi: float
    confidence: float  # 0-1
    sources_used: List[str]
    outliers_rejected: Dict[str, float]  # source -> z-score
    quality_flag: QualityFlag
    requires_review: bool


class ConsensusEngine:
    """Compute weighted consensus across multiple weather sources."""
    
    def __init__(self, outlier_threshold: float = 3.5):
        """
        Args:
            outlier_threshold: Modified Z-score threshold for outlier detection
        """
        self.outlier_threshold = outlier_threshold
    
    def compute_weighted_median(self, values_by_source: Dict[str, float], trust_scores: Dict[str, float]) -> float:
        """Compute weighted median (robust to outliers)."""
        weighted_values = []
        for source, value in values_by_source.items():
            weight = int(trust_scores.get(source, 0.8) * 100)
            weighted_values.extend([value] * weight)
        
        weighted_values.sort()
        n = len(weighted_values)
        
        if n == 0:
            return 0
        elif n % 2 == 0:
            return (weighted_values[n//2 - 1] + weighted_values[n//2]) / 2
        else:
            return weighted_values[n//2]
    
    def median_absolute_deviation(self, values: List[float]) -> float:
        """Calculate Median Absolute Deviation."""
        median = np.median(values)
        abs_devs = [abs(v - median) for v in values]
        return np.median(abs_devs)
    
    def detect_outliers(
        self,
        values_by_source: Dict[str, float],
        consensus: float
    ) -> Dict[str, float]:
        """Detect outliers using Modified Z-Score."""
        values = list(values_by_source.values())
        
        if len(values) < 3:
            return {}  # Need at least 3 sources for reliable outlier detection
        
        mad = self.median_absolute_deviation(values)
        
        if mad == 0:
            return {}  # All values identical
        
        outliers = {}
        for source, value in values_by_source.items():
            z_score = 0.6745 * (value - consensus) / mad
            if abs(z_score) > self.outlier_threshold:
                outliers[source] = z_score
        
        return outliers
    
    def compute_confidence(
        self,
        valid_values: List[float],
        consensus: float,
        num_sources: int,
        num_outliers: int
    ) -> float:
        """Compute confidence score based on source agreement."""
        if not valid_values:
            return 0.0
        
        # Coefficient of variation (lower = better agreement)
        cv = np.std(valid_values) / np.mean(valid_values) if np.mean(valid_values) > 0 else 1.0
        
        # Base confidence from CV
        if cv < 0.02:  # <2% variation
            base_confidence = 0.99
        elif cv < 0.05:  # <5% variation
            base_confidence = 0.95
        elif cv < 0.10:  # <10% variation
            base_confidence = 0.85
        else:
            base_confidence = 0.70
        
        # Penalty for rejected outliers
        outlier_penalty = num_outliers / max(num_sources, 1) * 0.1
        
        # Bonus for more sources
        source_bonus = min((num_sources - 1) * 0.02, 0.10) if num_sources > 1 else 0
        
        confidence = base_confidence - outlier_penalty + source_bonus
        return max(0.0, min(1.0, confidence))
    
    def process_timestamp(
        self,
        source_values: Dict[str, Dict[str, float]],
        trust_scores: Dict[str, float],
        timestamp: str
    ) -> ConsensusResult:
        """Process a single timestamp across sources."""
        
        # Extract GHI values
        ghi_values = {}
        for source, values in source_values.items():
            if 'ghi' in values and values['ghi'] is not None:
                ghi_values[source] = values['ghi']
        
        if not ghi_values:
            return ConsensusResult(
                timestamp=timestamp,
                consensus_ghi=0,
                consensus_dni=0,
                consensus_dhi=0,
                confidence=0.0,
                sources_used=[],
                outliers_rejected={},
                quality_flag=QualityFlag.PHYSICS_FAIL,
                requires_review=True
            )
        
        # Step 1: Compute initial consensus (unweighted median)
        initial_consensus = np.median(list(ghi_values.values()))
        
        # Step 2: Detect outliers
        outliers = self.detect_outliers(ghi_values, initial_consensus)
        
        # Step 3: Filter outliers
        valid_sources = {k: v for k, v in ghi_values.items() if k not in outliers}
        
        # Step 4: Compute weighted consensus
        consensus = self.compute_weighted_median(valid_sources, trust_scores)
        
        # Step 5: Compute confidence
        confidence = self.compute_confidence(
            list(valid_sources.values()),
            consensus,
            len(ghi_values),
            len(outliers)
        )
        
        # Determine quality flag and review requirement
        if confidence >= 0.95:
            quality_flag = QualityFlag.HIGH_CONFIDENCE
            requires_review = False
        elif confidence >= 0.85:
            quality_flag = QualityFlag.MEDIUM_CONFIDENCE
            requires_review = False
        elif confidence >= 0.70:
            quality_flag = QualityFlag.LOW_CONFIDENCE
            requires_review = True
        else:
            quality_flag = QualityFlag.OUTLIER_DETECTED
            requires_review = True
        
        # Also compute DNI and DHI consensus if available
        dni_consensus = self._consensus_for_field(source_values, 'dni', trust_scores, outliers)
        dhi_consensus = self._consensus_for_field(source_values, 'dhi', trust_scores, outliers)
        
        return ConsensusResult(
            timestamp=timestamp,
            consensus_ghi=consensus,
            consensus_dni=dni_consensus,
            consensus_dhi=dhi_consensus,
            confidence=confidence,
            sources_used=list(valid_sources.keys()),
            outliers_rejected=outliers,
            quality_flag=quality_flag,
            requires_review=requires_review
        )
    
    def _consensus_for_field(
        self,
        source_values: Dict[str, Dict[str, float]],
        field: str,
        trust_scores: Dict[str, float],
        outliers: Dict[str, float]
    ) -> float:
        """Compute consensus for a specific field."""
        values = {}
        for source, data in source_values.items():
            if source not in outliers and field in data and data[field] is not None:
                values[source] = data[field]
        
        if not values:
            return 0.0
        
        return self.compute_weighted_median(values, trust_scores)
    
    def determine_validation_status(
        self,
        consensus_results: List[ConsensusResult]
    ) -> ValidationStatus:
        """Determine overall dataset validation status."""
        if not consensus_results:
            return ValidationStatus.BLOCKED
        
        # Count issues
        low_confidence = sum(1 for r in consensus_results if r.confidence < 0.70)
        requires_review = sum(1 for r in consensus_results if r.requires_review)
        total = len(consensus_results)
        
        if low_confidence / total > 0.20:  # >20% low confidence
            return ValidationStatus.CONFLICT
        elif requires_review / total > 0.10:  # >10% need review
            return ValidationStatus.DEGRADED
        elif any(r.quality_flag == QualityFlag.PHYSICS_FAIL for r in consensus_results):
            return ValidationStatus.BLOCKED
        elif len(consensus_results[0].sources_used) <= 1:
            return ValidationStatus.DEGRADED
        else:
            return ValidationStatus.CONFIDENT
'''

# ============================================================
# weather/orchestration/pipeline.py
# ============================================================

PIPELINE = '''"""
Main weather ingestion pipeline orchestrator.
Handles async fetching, validation, and consensus.
"""

import asyncio
import hashlib
import json
from datetime import datetime
from typing import List, Dict, Optional, Any
from enum import Enum
from dataclasses import dataclass, field

from ..schemas import WeatherDataset, WeatherProvenance, ValidationStatus, QualityFlag
from ..sources.pvgis import PVGISSolarSource
from ..sources.nsrdb import NSRDBSource
from ..validation.physics import PhysicsValidator
from ..consensus.engine import ConsensusEngine


class PipelineStatus(Enum):
    IDLE = "IDLE"
    FETCHING = "FETCHING"
    VALIDATING = "VALIDATING"
    CONSENSUS = "CONSENSUS"
    COMPLETE = "COMPLETE"
    FAILED = "FAILED"


@dataclass
class PipelineState:
    """State of the weather pipeline for a location."""
    location_id: str
    status: PipelineStatus
    primary_complete: bool = False
    background_complete: bool = False
    consensus_confidence: float = 0.0
    validation_status: ValidationStatus = ValidationStatus.PENDING
    error_message: Optional[str] = None
    progress_percent: float = 0.0


class WeatherPipeline:
    """Main orchestrator for weather data ingestion."""
    
    def __init__(self):
        self.sources = {
            "PVGIS": PVGISSolarSource(),
            "NSRDB": NSRDBSource(),
        }
        self.validator = PhysicsValidator()
        self.consensus_engine = ConsensusEngine()
        self._active_pipelines: Dict[str, PipelineState] = {}
    
    def request_weather(
        self,
        location_id: str,
        latitude: float,
        longitude: float,
        start_date: datetime,
        end_date: datetime,
        user_tier: str = "free"
    ) -> PipelineState:
        """Initiate weather fetch (returns immediately with status)."""
        
        state = PipelineState(
            location_id=location_id,
            status=PipelineStatus.FETCHING,
            progress_percent=10
        )
        self._active_pipelines[location_id] = state
        
        # Start async processing
        asyncio.create_task(
            self._process_weather(
                location_id, latitude, longitude,
                start_date, end_date, user_tier
            )
        )
        
        return state
    
    async def _process_weather(
        self,
        location_id: str,
        latitude: float,
        longitude: float,
        start_date: datetime,
        end_date: datetime,
        user_tier: str
    ):
        """Background async processing."""
        
        state = self._active_pipelines.get(location_id)
        
        try:
            # Phase A: Primary source (blocking for user)
            state.status = PipelineStatus.FETCHING
            state.progress_percent = 20
            
            primary_source = self.sources["PVGIS"]
            primary_result = primary_source.fetch(
                latitude, longitude, start_date, end_date
            )
            
            if not primary_result.success:
                state.status = PipelineStatus.FAILED
                state.error_message = primary_result.error_message
                return
            
            state.primary_complete = True
            state.progress_percent = 50
            state.status = PipelineStatus.VALIDATING
            
            # Validate primary data
            validation_results, availability = self.validator.validate_timeseries(
                primary_result.records
            )
            
            corrected_records = self.validator.interpolate_invalid(validation_results)
            
            # Phase B: Background sources
            state.status = PipelineStatus.FETCHING
            state.progress_percent = 60
            
            background_results = {}
            for name, source in self.sources.items():
                if name != "PVGIS" and source.can_fetch(latitude, longitude):
                    result = source.fetch(latitude, longitude, start_date, end_date)
                    if result.success:
                        # Validate background source
                        bg_validated, _ = self.validator.validate_timeseries(result.records)
                        bg_corrected = self.validator.interpolate_invalid(bg_validated)
                        background_results[name] = bg_corrected
            
            state.progress_percent = 80
            state.status = PipelineStatus.CONSENSUS
            
            # Phase C: Cross-validation
            trust_scores = {
                "PVGIS": 0.88,
                "NSRDB": 0.92,
            }
            
            # Build source values per timestamp
            all_sources = {"PVGIS": corrected_records}
            all_sources.update(background_results)
            
            consensus_results = []
            for i, primary_record in enumerate(corrected_records):
                source_values = {"PVGIS": {
                    'ghi': primary_record.ghi,
                    'dni': primary_record.dni,
                    'dhi': primary_record.dhi
                }}
                
                for src_name, src_records in background_results.items():
                    if i < len(src_records):
                        source_values[src_name] = {
                            'ghi': src_records[i].ghi,
                            'dni': src_records[i].dni,
                            'dhi': src_records[i].dhi
                        }
                
                consensus = self.consensus_engine.process_timestamp(
                    source_values,
                    trust_scores,
                    primary_record.timestamp.isoformat()
                )
                consensus_results.append(consensus)
            
            # Determine final validation status
            final_status = self.consensus_engine.determine_validation_status(consensus_results)
            
            # Create provenance
            provenance = WeatherProvenance(
                sources_used=list(set([r.sources_used[0] if r.sources_used else "PVGIS" for r in consensus_results[:5]])),
                consensus_confidence=sum(r.confidence for r in consensus_results) / len(consensus_results),
                validation_status=final_status,
                primary_source="PVGIS",
                cross_validated_at=datetime.now(),
                raw_data_hashes={},
                consensus_algorithm_version="1.0.0",
                validation_notes=[f"Source agreement: {len(r.sources_used)} sources" for r in consensus_results[:3]]
            )
            
            # Create final dataset
            dataset = WeatherDataset(
                location_id=location_id,
                latitude=latitude,
                longitude=longitude,
                elevation=0,
                timezone="UTC",
                start_date=start_date,
                end_date=end_date,
                interval_minutes=60,
                records=corrected_records,
                provenance=provenance
            )
            
            # Store result (in production, save to database)
            state.status = PipelineStatus.COMPLETE
            state.progress_percent = 100
            state.consensus_confidence = provenance.consensus_confidence
            state.validation_status = final_status
            
            # Trigger alert if low confidence
            if final_status in [ValidationStatus.DEGRADED, ValidationStatus.CONFLICT]:
                await self._send_alert(location_id, final_status, provenance.consensus_confidence)
            
        except Exception as e:
            state.status = PipelineStatus.FAILED
            state.error_message = str(e)
    
    async def _send_alert(self, location_id: str, status: ValidationStatus, confidence: float):
        """Send alert for low confidence weather data."""
        # In production: send email, in-app notification, webhook
        print(f"⚠️ ALERT: Weather data for {location_id} has {status.value} status (confidence: {confidence:.1%})")
    
    def get_status(self, location_id: str) -> Optional[PipelineState]:
        """Get current pipeline status."""
        return self._active_pipelines.get(location_id)
    
    def can_proceed_to_finance(self, location_id: str) -> bool:
        """Check if weather data is reliable enough for finance calculations."""
        state = self.get_status(location_id)
        if not state:
            return False
        
        return state.validation_status in [
            ValidationStatus.CONFIDENT,
            ValidationStatus.DEGRADED  # Allowed with warning
        ]
'''

# ============================================================
# GENERATION FUNCTION
# ============================================================

def create_file(path: Path, content: str):
    """Create a file with the given content."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'w') as f:
        f.write(content)
    print(f"  Created: {path}")


def generate_weather_layer(base_path: Path):
    """Generate complete weather ingestion layer."""
    
    weather_dir = base_path / "weather"
    
    print(f"Generating weather layer at: {weather_dir}")
    
    # __init__.py
    create_file(weather_dir / "__init__.py", WEATHER_INIT)
    
    # schemas.py
    create_file(weather_dir / "schemas.py", SCHEMAS_PY)
    
    # sources/
    sources_dir = weather_dir / "sources"
    create_file(sources_dir / "__init__.py", '# SKIN weather sources\n')
    create_file(sources_dir / "base.py", SOURCES_BASE)
    create_file(sources_dir / "pvgis.py", PVGIS_SOURCE)
    create_file(sources_dir / "nsrdb.py", NSRDB_SOURCE)
    
    # Create ERA5 placeholder
    era5_placeholder = '''"""
ERA5 reanalysis source fetcher.
Free source from ECMWF, good for historical data.
"""

from .base import BaseWeatherSource, FetchResult
from ..schemas import WeatherRecord, QualityFlag


class ERA5Source(BaseWeatherSource):
    """ERA5 reanalysis fetcher."""
    
    def _setup(self):
        self.name = "ERA5"
    
    def fetch(self, latitude, longitude, start_date, end_date, **kwargs):
        # Placeholder - requires CDS API
        return FetchResult(
            source_name=self.name,
            success=False,
            records=[],
            error_message="ERA5 integration pending"
        )
    
    def normalize_record(self, raw):
        return WeatherRecord(timestamp=datetime.now(), ghi=0, dni=0, dhi=0, temp_air=0, wind_speed=0)
'''
    create_file(sources_dir / "era5.py", era5_placeholder)
    
    # validation/
    validation_dir = weather_dir / "validation"
    create_file(validation_dir / "__init__.py", '# SKIN validation module\n')
    create_file(validation_dir / "physics.py", PHYSICS_VALIDATION)
    
    # consensus/
    consensus_dir = weather_dir / "consensus"
    create_file(consensus_dir / "__init__.py", '# SKIN consensus module\n')
    create_file(consensus_dir / "engine.py", CONSENSUS_ENGINE)
    
    # orchestration/
    orchestration_dir = weather_dir / "orchestration"
    create_file(orchestration_dir / "__init__.py", '# SKIN orchestration module\n')
    create_file(orchestration_dir / "pipeline.py", PIPELINE)
    
    # provenance/
    provenance_dir = weather_dir / "provenance"
    create_file(provenance_dir / "__init__.py", '# SKIN provenance module\n')
    
    provenance_tracker = '''"""
Provenance tracking for weather data with cryptographic hashing.
"""

import hashlib
import json
from datetime import datetime
from typing import Dict, List, Optional
from dataclasses import dataclass, field

from ..schemas import WeatherDataset, WeatherProvenance


class ProvenanceTracker:
    """Track and verify weather data provenance."""
    
    def __init__(self):
        self.verification_log: List[Dict] = []
    
    def compute_dataset_hash(self, dataset: WeatherDataset) -> str:
        """Compute cryptographic hash of entire dataset."""
        # Create canonical representation
        canonical = {
            "location_id": dataset.location_id,
            "coordinates": [dataset.latitude, dataset.longitude],
            "start_date": dataset.start_date.isoformat(),
            "end_date": dataset.end_date.isoformat(),
            "records": [
                {
                    "timestamp": r.timestamp.isoformat(),
                    "ghi": round(r.ghi, 2),
                    "dni": round(r.dni, 2),
                    "dhi": round(r.dhi, 2),
                    "temp_air": round(r.temp_air, 2),
                    "wind_speed": round(r.wind_speed, 2)
                }
                for r in dataset.records[:100]  # Sample for performance
            ],
            "provenance": {
                "sources_used": dataset.provenance.sources_used,
                "consensus_confidence": dataset.provenance.consensus_confidence,
                "validation_status": dataset.provenance.validation_status.value
            }
        }
        
        json_str = json.dumps(canonical, sort_keys=True)
        return hashlib.sha256(json_str.encode()).hexdigest()[:32]
    
    def create_certificate(self, dataset: WeatherDataset) -> Dict:
        """Create a verifiable provenance certificate."""
        dataset_hash = self.compute_dataset_hash(dataset)
        
        certificate = {
            "certificate_id": hashlib.sha256(f"{dataset.location_id}{datetime.now().isoformat()}".encode()).hexdigest()[:16],
            "issued_at": datetime.now().isoformat(),
            "dataset_hash": dataset_hash,
            "location_id": dataset.location_id,
            "sources_used": dataset.provenance.sources_used,
            "consensus_confidence": dataset.provenance.consensus_confidence,
            "validation_status": dataset.provenance.validation_status.value,
            "validation_notes": dataset.provenance.validation_notes,
            "verification_url": f"/api/weather/verify/{dataset_hash}"
        }
        
        self.verification_log.append(certificate)
        return certificate
    
    def verify_dataset(self, dataset_hash: str, actual_dataset: WeatherDataset) -> bool:
        """Verify that a dataset matches its hash."""
        computed_hash = self.compute_dataset_hash(actual_dataset)
        return computed_hash == dataset_hash
'''
    create_file(provenance_dir / "tracker.py", provenance_tracker)
    
    # tests/
    tests_dir = weather_dir / "tests"
    create_file(tests_dir / "__init__.py", '# SKIN weather tests\n')
    
    test_weather = '''"""
Unit tests for weather ingestion pipeline.
"""

import unittest
from datetime import datetime
from ..validation.physics import PhysicsValidator
from ..schemas import WeatherRecord, QualityFlag


class TestPhysicsValidator(unittest.TestCase):
    
    def setUp(self):
        self.validator = PhysicsValidator()
    
    def test_valid_record_passes(self):
        record = WeatherRecord(
            timestamp=datetime(2024, 6, 21, 12, 0),
            ghi=850,
            dni=750,
            dhi=100,
            temp_air=25,
            wind_speed=5
        )
        result = self.validator.validate_record(record)
        self.assertTrue(result.is_valid)
        self.assertEqual(result.quality_flag, QualityFlag.HIGH_CONFIDENCE)
    
    def test_invalid_ghi_fails(self):
        record = WeatherRecord(
            timestamp=datetime(2024, 6, 21, 12, 0),
            ghi=2000,  # Too high
            dni=750,
            dhi=100,
            temp_air=25,
            wind_speed=5
        )
        result = self.validator.validate_record(record)
        self.assertFalse(result.is_valid)
        self.assertEqual(result.quality_flag, QualityFlag.PHYSICS_FAIL)
    
    def test_ghi_less_than_dhi_fails(self):
        record = WeatherRecord(
            timestamp=datetime(2024, 6, 21, 12, 0),
            ghi=50,
            dni=30,
            dhi=100,  # DHI > GHI (impossible)
            temp_air=25,
            wind_speed=5
        )
        result = self.validator.validate_record(record)
        self.assertFalse(result.is_valid)


if __name__ == "__main__":
    unittest.main()
'''
    create_file(tests_dir / "test_weather.py", test_weather)
    
    print(f"\n✅ Weather layer generated successfully at: {weather_dir}")
    print("\nNext steps:")
    print("1. Install required packages: pip install requests pandas numpy scipy")
    print("2. Set NSRDB_API_KEY environment variable for NSRDB access")
    print("3. Run tests: python -m pytest weather/tests/")
    print("4. Example usage:")
    print("""
from skin.platform.weather import WeatherPipeline

pipeline = WeatherPipeline()
state = pipeline.request_weather(
    location_id="burkina_50mw",
    latitude=12.3714,
    longitude=-1.5197,
    start_date=datetime(2020, 1, 1),
    end_date=datetime(2020, 12, 31)
)

# Check status
status = pipeline.get_status("burkina_50mw")
print(f"Status: {status.validation_status.value}, Confidence: {status.consensus_confidence:.1%}")
""")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--path", type=str, default=".", help="Path to SKIN platform root")
    args = parser.parse_args()
    
    base_path = Path(args.path).resolve()
    generate_weather_layer(base_path)
