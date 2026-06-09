"""Financial models, cashflows, and metrics"""

from enum import Enum
from typing import Optional, List, Dict
from datetime import datetime, timezone
from pydantic import Field

from .base import SKINBaseModel, VersionedModel, WithProvenance, WithAudit, WithAttestation


class FinancialMetric(str, Enum):
    IRR = "irr"
    NPV = "npv"
    DSCR = "dscr"
    LLCR = "llcr"
    MOIC = "moic"
    PAYBACK = "payback"
    LCOE = "lcoe"
    ROI = "roi"


class Cashflow(VersionedModel):
    """Annual cashflow projection"""
    
    years: List[int]
    revenue: List[float]
    opex: List[float]
    debt_service: List[float]
    tax: List[float]
    capex: List[float]
    net_cashflow: List[float]
    cumulative_cashflow: List[float]
    
    @property
    def total_net_cashflow(self) -> float:
        return sum(self.net_cashflow)
    
    def to_dataframe(self):
        """Convert to pandas DataFrame for analysis"""
        import pandas as pd
        return pd.DataFrame({
            'Year': self.years,
            'Revenue': self.revenue,
            'Opex': self.opex,
            'Debt Service': self.debt_service,
            'Tax': self.tax,
            'Capex': self.capex,
            'Net Cash Flow': self.net_cashflow,
            'Cumulative': self.cumulative_cashflow
        })


class DebtSchedule(VersionedModel):
    """Debt repayment schedule"""
    
    principal_drawn: List[float]
    interest_paid: List[float]
    principal_repaid: List[float]
    outstanding_balance: List[float]
    dscr: List[float]
    llcr: List[float]
    
    @property
    def total_interest(self) -> float:
        return sum(self.interest_paid)
    
    @property
    def min_dscr(self) -> float:
        valid = [d for d in self.dscr if d < 999]
        return min(valid) if valid else 0


class EquityReturn(VersionedModel):
    """Equity investor returns"""
    
    irr_percentage: float
    npv_usd: float
    moic: float
    payback_years: float
    dividend_stream: List[float]
    ending_equity_value: float


class FinancialModel(VersionedModel, WithProvenance, WithAudit, WithAttestation):
    """Complete financial model for a project"""
    
    model_id: str
    project_id: str
    assumption_bundle_id: str
    
    # Core financials
    cashflow: Cashflow
    debt_schedule: DebtSchedule
    equity_return: EquityReturn
    
    # Key metrics
    irr: float
    npv_usd: float
    dscr_min: float
    dscr_avg: float
    llcr_min: float
    payback_years: float
    lcoe_usd_per_mwh: float
    
    # Sensitivity analysis (optional)
    sensitivity_results: Optional[Dict[str, List[float]]] = None
    
    # Metadata
    currency: str = "USD"
    discount_rate: float
    analysis_date: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    model_version: str = "1.0"
    
    @property
    def is_profitable(self) -> bool:
        return self.irr > self.discount_rate
    
    @property
    def is_bankable(self) -> bool:
        return (
            self.dscr_min >= 1.25 and
            self.llcr_min >= 1.0 and
            self.irr > self.discount_rate
        )
