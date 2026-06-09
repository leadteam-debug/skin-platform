"""Assumption Bundle - The heart of SKIN governance"""

from enum import Enum
from typing import Optional, List, Dict
from pydantic import Field

from .base import VersionedModel, WithProvenance, WithAudit, WithAttestation


class AssumptionType(str, Enum):
    SITE = "site"
    TECHNICAL = "technical"
    FINANCIAL = "financial"
    LEGAL = "legal"
    WEATHER = "weather"
    RISK = "risk"
    MARKET = "market"


class TechnicalAssumptions(VersionedModel):
    """Technical design assumptions"""
    capacity_mw: float = Field(gt=0)
    module_type: str = "mono_si"
    module_tilt: float = Field(default=20, ge=0, le=90)
    module_azimuth: float = Field(default=180, ge=0, le=360)
    inverter_type: str = "string"
    mounting_type: str = "fixed_tilt"
    dc_ac_ratio: float = Field(default=1.2, gt=0)
    degradation_rate: float = Field(default=0.005, ge=0, le=0.02)


class FinancialAssumptions(VersionedModel):
    """Financial model assumptions"""
    ppa_price_usd_per_mwh: float = Field(gt=0)
    discount_rate: float = Field(default=0.10, ge=0.04, le=0.20)
    debt_ratio: float = Field(default=0.70, ge=0, le=0.90)
    debt_interest_rate: float = Field(default=0.08, ge=0.02, le=0.15)
    debt_tenor_years: int = Field(default=15, ge=5, le=25)
    tax_rate: float = Field(default=0.25, ge=0, le=0.45)


class LegalAssumptions(VersionedModel):
    """Legal assumptions"""
    jurisdiction: str = "International"
    ppa_term_years: int = Field(default=20, ge=10, le=30)


class WeatherAssumptions(VersionedModel):
    """Weather assumptions"""
    source: str = "pvgis"
    year: int = 2024


class RiskAssumptions(VersionedModel):
    """Risk assumptions"""
    risk_tolerance: str = "moderate"
    include_climate_risk: bool = True
    include_political_risk: bool = True


class AssumptionBundle(VersionedModel, WithProvenance, WithAudit, WithAttestation):
    """Complete set of assumptions for a scenario"""
    
    bundle_id: str
    name: str
    description: Optional[str] = None
    project_id: Optional[str] = None
    
    technical: TechnicalAssumptions
    financial: FinancialAssumptions
    legal: LegalAssumptions
    weather: WeatherAssumptions
    risk: Optional[RiskAssumptions] = None
    
    tags: List[str] = Field(default_factory=list)
    
    @property
    def display_name(self) -> str:
        return f"{self.name} v{self.version}"
