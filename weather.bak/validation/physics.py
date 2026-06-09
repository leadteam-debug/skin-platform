"""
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
