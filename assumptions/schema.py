"""Single source of truth for all scenario assumptions"""
from pydantic import BaseModel, Field, ConfigDict, field_validator
from datetime import datetime
from typing import Literal, Optional, Dict, Any
from enum import Enum

# ============================================================================
# ENUMS (Constrained choices)
# ============================================================================

class ModuleType(str, Enum):
    MONO_SI = "mono_si"
    POLY_SI = "poly_si"
    CDTE = "cdte"
    CIGS = "cigs"
    HIT = "hit"

class InverterType(str, Enum):
    CENTRAL = "central"
    STRING = "string"
    MICRO = "micro"

class MountingType(str, Enum):
    FIXED_TILT = "fixed_tilt"
    SINGLE_AXIS = "single_axis"
    DUAL_AXIS = "dual_axis"

class WeatherSource(str, Enum):
    TMY = "tmy"
    ERA5 = "era5"
    NSRDB = "nsrdb"
    PVGIS = "pvgis"
    CUSTOM = "custom"

class TemperatureModel(str, Enum):
    SAPM = "sapm"
    NOCT = "noct"
    FUENTES = "fuentes"

# ============================================================================
# ASSUMPTION GROUPS
# ============================================================================

class SiteAssumptions(BaseModel):
    model_config = ConfigDict(extra="forbid")
    
    name: str = Field(..., description="Project name", min_length=1)
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    elevation: float = Field(0, ge=-500, le=9000)
    timezone: str = Field(..., description="IANA timezone")
    albedo: float = Field(0.2, ge=0, le=1)

class TechnologyAssumptions(BaseModel):
    model_config = ConfigDict(extra="forbid")
    
    module_type: ModuleType = ModuleType.MONO_SI
    module_tilt: float = Field(..., ge=0, le=90)
    module_azimuth: float = Field(180, ge=0, le=360)
    capacity_dc_mw: float = Field(..., gt=0, le=10000)
    inverter_type: InverterType = InverterType.STRING
    inverter_efficiency: float = Field(0.96, ge=0.85, le=0.99)
    mounting_type: MountingType = MountingType.FIXED_TILT
    temperature_model: TemperatureModel = TemperatureModel.SAPM

class LossAssumptions(BaseModel):
    """Performance loss assumptions"""
    model_config = ConfigDict(extra="forbid")
    
    soiling: float = Field(0.02, ge=0, le=0.1)
    shading: float = Field(0.03, ge=0, le=0.2)
    snow: float = Field(0.0, ge=0, le=0.1)
    mismatch: float = Field(0.02, ge=0.01, le=0.05)
    wiring: float = Field(0.02, ge=0.01, le=0.05)
    availability: float = Field(0.97, ge=0.95, le=1.0)
    degradation_annual: float = Field(0.005, ge=0.002, le=0.01)
    
    def total_loss_percent(self) -> float:
        """Calculate total system loss as percentage (0-1 range)"""
        # Losses are additive as percentages
        total = (self.soiling + self.shading + self.snow + 
                self.mismatch + self.wiring + (1 - self.availability))
        # Cap at reasonable range
        return min(max(total, 0.05), 0.30)
    
    def efficiency_factor(self) -> float:
        """Calculate the multiplier to apply (1 - total_loss)"""
        return 1 - self.total_loss_percent()

class WeatherAssumptions(BaseModel):
    model_config = ConfigDict(extra="forbid")
    
    source: WeatherSource = WeatherSource.TMY
    source_url: Optional[str] = None
    year: Optional[int] = Field(None, ge=1990, le=2025)
    use_clearsky: bool = False

class FinanceAssumptions(BaseModel):
    model_config = ConfigDict(extra="forbid")
    
    discount_rate: float = Field(0.08, ge=0.02, le=0.15)
    debt_ratio: float = Field(0.7, ge=0.5, le=0.9)
    debt_interest: float = Field(0.06, ge=0.03, le=0.12)
    tax_rate: float = Field(0.25, ge=0.15, le=0.35)
    analysis_period_years: int = Field(25, ge=10, le=35)

# ============================================================================
# MASTER ASSUMPTION BUNDLE
# ============================================================================

class AssumptionBundle(BaseModel):
    model_config = ConfigDict(extra="forbid")
    
    bundle_id: str
    version: int = 1
    created_at: datetime = Field(default_factory=datetime.now)
    created_by: str = "system"
    description: Optional[str] = None
    
    site: SiteAssumptions
    technology: TechnologyAssumptions
    losses: LossAssumptions
    weather: WeatherAssumptions
    finance: Optional[FinanceAssumptions] = None
    weather_provenance: Optional["WeatherProvenance"] = Field(default=None, description="Weather data reliability metadata")
    
    def model_dump_technical(self) -> dict:
        return {
            "site": self.site.model_dump(),
            "technology": self.technology.model_dump(),
            "losses": {"total_loss_percent": self.losses.total_loss_percent()},
            "weather": self.weather.model_dump(),
        }
    
    def get_engine_profile(self) -> dict:
        return {
            "capacity_mw": self.technology.capacity_dc_mw,
            "module_tilt": self.technology.module_tilt,
            "module_azimuth": self.technology.module_azimuth,
            "inverter_efficiency": self.technology.inverter_efficiency,
            "total_loss_percent": self.losses.total_loss_percent(),
            "degradation_rate": self.losses.degradation_annual,
        }

# Add to the top of the file (after other imports)
from typing import Optional
from weather.schemas import WeatherProvenance

# Then add to AssumptionBundle class (find the class and add this field):
#     weather_provenance: Optional[WeatherProvenance] = Field(default=None, description="Weather data reliability metadata")
