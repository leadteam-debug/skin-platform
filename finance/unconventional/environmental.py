"""Environmental impact metrics."""
from decimal import Decimal
from typing import Dict, Optional
from dataclasses import dataclass

from finance.schemas.finance_inputs import ESGAssumptions


@dataclass
class EnvironmentalResult:
    """Environmental impact metrics."""
    annual_co2_avoided_tons: float
    lifetime_co2_avoided_tons: float
    carbon_abatement_cost_usd_per_ton: Optional[float]
    lcoe_usd_per_mwh: float
    water_intensity_m3_per_mwh: float
    land_intensity_hectares_per_mw: float
    biodiversity_impact_score: Optional[float]
    
    def to_dict(self) -> Dict:
        return {
            "annual_co2_avoided_tons": self.annual_co2_avoided_tons,
            "lifetime_co2_avoided_tons": self.lifetime_co2_avoided_tons,
            "carbon_abatement_cost_usd_per_ton": self.carbon_abatement_cost_usd_per_ton,
            "lcoe_usd_per_mwh": self.lcoe_usd_per_mwh,
            "water_intensity_m3_per_mwh": self.water_intensity_m3_per_mwh,
            "land_intensity_hectares_per_mw": self.land_intensity_hectares_per_mw
        }


class EnvironmentalEngine:
    """Calculate environmental impact metrics."""
    
    def __init__(self, esg: ESGAssumptions):
        self.esg = esg
    
    def calculate(self,
                  annual_energy_mwh: float,
                  total_capex: Decimal,
                  annual_opex: Decimal,
                  project_mw: float,
                  project_life_years: int = 20) -> EnvironmentalResult:
        """Calculate environmental metrics."""
        
        # CO2 avoidance
        grid_factor = self.esg.grid_emission_factor_kg_co2_per_mwh
        annual_avoided = (annual_energy_mwh * grid_factor) / 1000  # tons
        lifetime_avoided = annual_avoided * project_life_years
        
        # LCOE (Levelized Cost of Energy)
        discount_rate = 0.08
        total_energy = annual_energy_mwh * sum(1 / (1 + discount_rate) ** y 
                                                for y in range(1, project_life_years + 1))
        
        # PV of costs
        pv_capex = float(total_capex)
        pv_opex = float(annual_opex) * sum(1 / (1 + discount_rate) ** y 
                                           for y in range(1, project_life_years + 1))
        lcoe = (pv_capex + pv_opex) / total_energy if total_energy > 0 else 0
        
        # Carbon abatement cost (if carbon price is negative = benefit)
        carbon_abatement = (lcoe - 50) / (annual_avoided / annual_energy_mwh) if annual_energy_mwh > 0 else None
        
        # Water intensity
        water_intensity = self.esg.water_usage_m3_per_mwh
        
        # Land intensity
        land_intensity = self.esg.land_use_hectares / project_mw if project_mw > 0 else 0
        
        return EnvironmentalResult(
            annual_co2_avoided_tons=annual_avoided,
            lifetime_co2_avoided_tons=lifetime_avoided,
            carbon_abatement_cost_usd_per_ton=carbon_abatement,
            lcoe_usd_per_mwh=lcoe,
            water_intensity_m3_per_mwh=water_intensity,
            land_intensity_hectares_per_mw=land_intensity,
            biodiversity_impact_score=self.esg.biodiversity_impact_score
        )
