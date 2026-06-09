
"""Pydantic models for all finance module inputs."""
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List, Literal
from datetime import date
from decimal import Decimal

# ============================================================================
# CORE FINANCE INPUTS
# ============================================================================

class RevenueAssumptions(BaseModel):
    """Revenue from energy sales."""
    model_config = ConfigDict(extra="forbid")
    
    ppa_price_usd_per_mwh: Decimal = Field(..., ge=0, description="PPA tariff")
    ppa_escalation_rate: float = Field(0.0, ge=-0.05, le=0.05, description="Annual escalation")
    merchant_price_usd_per_mwh: Optional[Decimal] = Field(None, description="Spot market price")
    merchant_percentage: float = Field(0.0, ge=0, le=1, description="% sold on merchant")
    curtailment_rate: float = Field(0.0, ge=0, le=0.3, description="Expected curtailment")
    
    # Unconventional revenue
    carbon_credit_usd_per_ton: Optional[Decimal] = Field(None)
    ancillary_services_usd_per_mwh: Optional[Decimal] = Field(None)
    renewable_energy_certificate_usd_per_mwh: Optional[Decimal] = Field(None)

class CapexAssumptions(BaseModel):
    """Capital expenditure."""
    model_config = ConfigDict(extra="forbid")
    
    total_capex_usd: Decimal = Field(..., gt=0)
    capex_per_kw_usd: Decimal = Field(..., gt=0)
    
    # Breakdown
    module_cost_usd: Decimal
    inverter_cost_usd: Decimal
    balance_of_system_usd: Decimal
    engineering_procurement_construction_usd: Decimal
    development_cost_usd: Decimal
    contingency_percentage: float = Field(0.1, ge=0, le=0.3)
    
    # Construction timeline (months)
    construction_months: int = Field(12, ge=6, le=36)
    drawdown_profile: List[float]  # % of capex per month

class OpexAssumptions(BaseModel):
    """Operational expenditure."""
    model_config = ConfigDict(extra="forbid")
    
    fixed_opex_usd_per_kw_per_year: Decimal
    variable_opex_usd_per_mwh: Decimal
    insurance_usd_per_year: Decimal
    land_lease_usd_per_year: Decimal
    admin_overhead_usd_per_year: Decimal
    opex_escalation_rate: float = Field(0.02, ge=0, le=0.05)

class DebtAssumptions(BaseModel):
    """Debt financing terms."""
    model_config = ConfigDict(extra="forbid")
    
    debt_percentage: float = Field(0.7, ge=0, le=0.9)
    interest_rate_nominal: float = Field(0.08, ge=0.02, le=0.15)
    interest_rate_real: Optional[float] = None  # If inflation-linked
    tenor_years: int = Field(15, ge=5, le=25)
    grace_period_years: int = Field(2, ge=0, le=5)
    repayment_type: Literal["annuity", "linear", "bullet", "sculpted"] = "annuity"
    upfront_fee_percentage: float = Field(0.01, ge=0, le=0.05)
    dscr_min: float = Field(1.3, ge=1.0, le=2.0)
    dscr_target: float = Field(1.5, ge=1.0, le=2.5)
    
    # Unconventional debt
    concessional_loan_percentage: Optional[float] = Field(None, description="DFI soft loan %")
    concessional_interest_rate: Optional[float] = Field(None)
    grace_period_concessional: Optional[int] = Field(None)
    local_currency_debt_percentage: Optional[float] = Field(None)
    local_interest_rate: Optional[float] = Field(None)

class EquityAssumptions(BaseModel):
    """Equity investor terms."""
    model_config = ConfigDict(extra="forbid")
    
    equity_percentage: float = Field(0.3, ge=0.1, le=1.0)
    target_irr_percentage: float = Field(0.12, ge=0.06, le=0.25)
    dividend_payout_ratio: float = Field(0.5, ge=0, le=1)
    holding_period_years: int = Field(20, ge=10, le=30)
    
    # Multiple investors
    investors: List[dict] = Field(default_factory=list)  # name, percentage, return_hurdle
    
    # Unconventional
    development_equity_percentage: Optional[float] = Field(None)
    vendor_financing_percentage: Optional[float] = Field(None)

class TaxAssumptions(BaseModel):
    """Taxation inputs."""
    model_config = ConfigDict(extra="forbid")
    
    corporate_tax_rate: float = Field(0.21, ge=0, le=0.45)
    tax_holiday_years: int = Field(0, ge=0, le=10)
    depreciation_method: Literal["straight_line", "double_declining", "macrs"] = "straight_line"
    depreciation_years: int = Field(20, ge=5, le=30)
    investment_tax_credit_percentage: float = Field(0.0, ge=0, le=0.3)
    withholding_tax_rate: float = Field(0.0, ge=0, le=0.3)
    vat_rate: float = Field(0.0, ge=0, le=0.25)
    vat_recoverable_percentage: float = Field(1.0, ge=0, le=1)

class SubsidyAssumptions(BaseModel):
    """Grants, subsidies, and soft financing."""
    model_config = ConfigDict(extra="forbid")
    
    # Grants
    upfront_grant_usd: Decimal = Field(0, ge=0)
    grant_disbursement_timing: Literal["pre_construction", "during_construction", "cod"] = "cod"
    
    # Tax-based subsidies
    production_tax_credit_usd_per_mwh: Optional[Decimal] = Field(None)
    investment_tax_credit_claimed: Optional[float] = Field(None)
    accelerated_depreciation_bonus: Optional[float] = Field(None)
    
    # Feed-in tariff (FIT) - replaces PPA
    fit_escalation_rate: Optional[float] = Field(None)
    
    # Soft loans (already captured in DebtAssumptions.concessional)
    
    # Carbon credits
    carbon_credit_price_usd_per_ton: Optional[Decimal] = Field(None)
    carbon_credit_verified_volume_percentage: Optional[float] = Field(None)

class MacroAssumptions(BaseModel):
    """Macroeconomic assumptions."""
    model_config = ConfigDict(extra="forbid")
    
    inflation_rate: float = Field(0.025, ge=0, le=0.15)
    discount_rate_nominal: float = Field(0.08, ge=0.04, le=0.20)
    discount_rate_real: Optional[float] = None  # Calculated if not provided
    currency: Literal["USD", "EUR", "GBP", "LOCAL"] = "USD"
    fx_rate_to_usd: float = Field(1.0, gt=0)
    fx_escalation_rate: float = Field(0.0, ge=-0.10, le=0.10)
    gdp_growth_rate: float = Field(0.03, ge=-0.05, le=0.10)
    sovereign_credit_rating: Literal["AAA", "AA", "A", "BBB", "BB", "B", "CCC"] = "BBB"
    country_risk_premium: float = Field(0.02, ge=0, le=0.15)

# ============================================================================
# UNCONVENTIONAL METRICS (ESG, Social, Environmental)
# ============================================================================

class ESGAssumptions(BaseModel):
    """Environmental, Social, Governance metrics."""
    model_config = ConfigDict(extra="forbid")
    
    # Environmental
    grid_emission_factor_kg_co2_per_mwh: float = Field(500, ge=0)
    avoided_emissions_tons_co2_per_year: Optional[float] = None  # Calculated
    land_use_hectares: float = Field(0, ge=0)
    biodiversity_impact_score: Optional[float] = Field(None, ge=0, le=10)
    water_usage_m3_per_mwh: float = Field(0, ge=0)
    
    # Social
    jobs_direct_construction: int = Field(0, ge=0)
    jobs_direct_operations: int = Field(0, ge=0)
    jobs_indirect: int = Field(0, ge=0)
    local_content_percentage: float = Field(0, ge=0, le=1)
    gender_diversity_target: float = Field(0, ge=0, le=1)
    community_investment_usd_per_year: Decimal = Field(0, ge=0)
    resettlement_households: int = Field(0, ge=0)
    indigenous_land_impact: bool = False
    
    # Governance
    esg_reporting_standard: Literal["GRI", "SASB", "TCFD", "UNPRI", "NONE"] = "GRI"
    third_party_certification: Optional[Literal["B_Corp", "LEED", "Equator_Principles"]] = None
    grievance_mechanism_exists: bool = False

class SovereignWealthAssumptions(BaseModel):
    """Sovereign wealth fund / government investment."""
    model_config = ConfigDict(extra="forbid")
    
    swf_investment_percentage: float = Field(0, ge=0, le=1)
    swf_return_hurdle: float = Field(0.05, ge=0.03, le=0.10)
    strategic_priority: Literal["energy_security", "diversification", "returns", "local_content"] = "returns"
    
    # Tax revenue to government (unconventional)
    tax_revenue_projection_years: int = Field(20, ge=10, le=30)
    include_tax_revenue_in_roi: bool = False  # Government perspective vs investor perspective
    royalty_payments: Optional[Decimal] = Field(None)  # For natural resources
    dividend_to_government_percentage: float = Field(0, ge=0, le=1)

class LaborCapitalAssumptions(BaseModel):
    """Labor vs capital intensity metrics."""
    model_config = ConfigDict(extra="forbid")
    
    labor_intensity_ratio: float = Field(0.2, ge=0, le=1)  # Labor cost / Total cost
    capital_intensity_ratio: float = Field(0.8, ge=0, le=1)  # Capital cost / Total cost
    local_labor_percentage: float = Field(0.7, ge=0, le=1)
    skill_development_training_usd: Decimal = Field(0, ge=0)
    union_coverage_percentage: float = Field(0, ge=0, le=1)
    wage_premium_vs_regional: float = Field(0, ge=-0.2, le=0.5)
