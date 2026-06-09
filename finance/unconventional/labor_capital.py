"""Labor vs capital intensity analysis."""
from decimal import Decimal
from typing import Dict, List
from dataclasses import dataclass

from finance.schemas.finance_inputs import LaborCapitalAssumptions, ESGAssumptions


@dataclass
class LaborCapitalResult:
    """Labor vs capital metrics."""
    labor_cost_total_usd: Decimal
    capital_cost_total_usd: Decimal
    labor_intensity_ratio: float
    capital_intensity_ratio: float
    jobs_per_mw: float
    jobs_per_million_usd: float
    local_employment_percentage: float
    wage_multiplier_effect: float  # Economic ripple effect
    skill_development_investment: Decimal
    
    def to_dict(self) -> Dict:
        return {
            "labor_cost_usd": float(self.labor_cost_total_usd),
            "capital_cost_usd": float(self.capital_cost_total_usd),
            "labor_intensity": self.labor_intensity_ratio,
            "capital_intensity": self.capital_intensity_ratio,
            "jobs_per_mw": self.jobs_per_mw,
            "jobs_per_m_usd": self.jobs_per_million_usd,
            "local_employment_pct": self.local_employment_percentage,
            "wage_multiplier": self.wage_multiplier_effect
        }


class LaborCapitalEngine:
    """Analyze labor vs capital intensity of the project."""
    
    def __init__(self, labor_capital: LaborCapitalAssumptions, esg: ESGAssumptions):
        self.lc = labor_capital
        self.esg = esg
    
    def calculate(self, 
                  total_capex: Decimal,
                  annual_opex: Decimal,
                  project_mw: float,
                  years: int = 20) -> LaborCapitalResult:
        """Calculate labor vs capital metrics."""
        
        # Total cost over project life
        total_opex = annual_opex * years
        total_cost = total_capex + total_opex
        
        # Split into labor and capital based on ratios
        labor_cost = total_cost * Decimal(self.lc.labor_intensity_ratio)
        capital_cost = total_cost * Decimal(self.lc.capital_intensity_ratio)
        
        # Jobs metrics
        direct_jobs = self.esg.jobs_direct_construction + self.esg.jobs_direct_operations
        jobs_per_mw = direct_jobs / project_mw if project_mw > 0 else 0
        jobs_per_million_usd = float(direct_jobs / (total_capex / Decimal(1_000_000))) if total_capex > 0 else 0
        
        # Wage multiplier (economic ripple effect)
        # Typical multiplier: 1.5x to 2.5x for renewable energy
        base_multiplier = 1.8
        wage_multiplier = base_multiplier * (1 + self.lc.wage_premium_vs_regional)
        
        return LaborCapitalResult(
            labor_cost_total_usd=labor_cost,
            capital_cost_total_usd=capital_cost,
            labor_intensity_ratio=self.lc.labor_intensity_ratio,
            capital_intensity_ratio=self.lc.capital_intensity_ratio,
            jobs_per_mw=jobs_per_mw,
            jobs_per_million_usd=jobs_per_million_usd,
            local_employment_percentage=self.lc.local_labor_percentage,
            wage_multiplier_effect=wage_multiplier,
            skill_development_investment=self.lc.skill_development_training_usd
        )
