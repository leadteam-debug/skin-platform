"""Cash flow generation engine."""
import numpy as np
import pandas as pd
from decimal import Decimal
from typing import Dict, List, Tuple
from dataclasses import dataclass, field

from finance.schemas.finance_inputs import (
    RevenueAssumptions, CapexAssumptions, OpexAssumptions,
    DebtAssumptions, EquityAssumptions, TaxAssumptions,
    SubsidyAssumptions, MacroAssumptions
)


@dataclass
class CashflowResult:
    """Annual cash flow statement."""
    years: List[int]
    revenue: List[Decimal]
    opex: List[Decimal]
    debt_service: List[Decimal]
    tax: List[Decimal]
    capex: List[Decimal]
    net_cashflow: List[Decimal]
    cumulative_cashflow: List[Decimal]
    
    def to_dataframe(self) -> pd.DataFrame:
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


class CashflowEngine:
    """Generates project cash flows over operating period."""
    
    def __init__(self,
                 revenue: RevenueAssumptions,
                 capex: CapexAssumptions,
                 opex: OpexAssumptions,
                 macro: MacroAssumptions,
                 technical_output: Dict):  # From pvlib engine
        self.revenue = revenue
        self.capex = capex
        self.opex = opex
        self.macro = macro
        self.technical = technical_output
        
        self.project_life = 25  # Default, could be configurable
        
    def generate(self) -> CashflowResult:
        """Generate full cash flow projection."""
        years = list(range(1, self.project_life + 1))
        
        revenue = self._calculate_revenue(years)
        opex = self._calculate_opex(years)
        capex = self._calculate_capex(years)
        
        # Initial years may have no revenue (construction)
        # Apply escalation and inflation
        revenue = self._apply_escalation(revenue, years)
        opex = self._apply_escalation(opex, years)
        
        # Net before debt service and tax
        net_before = [r - o - c for r, o, c in zip(revenue, opex, capex)]
        
        # Debt service and tax will be added by other modules
        # Placeholder for now
        debt_service = [Decimal(0)] * len(years)
        tax = [Decimal(0)] * len(years)
        
        net_cashflow = [n - d - t for n, d, t in zip(net_before, debt_service, tax)]
        
        cumulative = []
        running = Decimal(0)
        for cf in net_cashflow:
            running += cf
            cumulative.append(running)
        
        return CashflowResult(
            years=years,
            revenue=revenue,
            opex=opex,
            debt_service=debt_service,
            tax=tax,
            capex=capex,
            net_cashflow=net_cashflow,
            cumulative_cashflow=cumulative
        )
    
    def _calculate_revenue(self, years: List[int]) -> List[Decimal]:
        """Calculate annual revenue from energy production."""
        annual_energy_mwh = Decimal(str(self.technical.get('annual_energy_mwh', 0)))
        ppa_price = self.revenue.ppa_price_usd_per_mwh
        
        # Apply curtailment
        curtailment_factor = Decimal(1 - self.revenue.curtailment_rate)
        sellable_energy = annual_energy_mwh * curtailment_factor
        
        base_revenue = sellable_energy * ppa_price
        
        # Merchant component
        if self.revenue.merchant_price_usd_per_mwh:
            merchant_energy = sellable_energy * Decimal(self.revenue.merchant_percentage)
            merchant_revenue = merchant_energy * self.revenue.merchant_price_usd_per_mwh
            ppa_energy = sellable_energy * Decimal(1 - self.revenue.merchant_percentage)
            ppa_revenue = ppa_energy * ppa_price
            revenue = ppa_revenue + merchant_revenue
        else:
            revenue = base_revenue
        
        # Carbon credits
        if self.revenue.carbon_credit_usd_per_ton:
            emissions_avoided = annual_energy_mwh * Decimal(str(self.technical.get('grid_emission_factor', 0.5)))
            carbon_revenue = emissions_avoided * self.revenue.carbon_credit_usd_per_ton
            revenue += carbon_revenue
        
        # All years same except escalation applied later
        return [revenue] * len(years)
    
    def _calculate_opex(self, years: List[int]) -> List[Decimal]:
        """Calculate annual operational expenditure."""
        capacity_kw = Decimal(str(self.technical.get('capacity_kw', 1000)))
        
        fixed = self.opex.fixed_opex_usd_per_kw_per_year * capacity_kw
        variable = self.opex.variable_opex_usd_per_mwh * Decimal(str(self.technical.get('annual_energy_mwh', 0)))
        insurance = self.opex.insurance_usd_per_year
        land = self.opex.land_lease_usd_per_year
        admin = self.opex.admin_overhead_usd_per_year
        
        total_opex = fixed + variable + insurance + land + admin
        
        return [total_opex] * len(years)
    
    def _calculate_capex(self, years: List[int]) -> List[Decimal]:
        """Capital expenditure (only in construction years)."""
        total_capex = self.capex.total_capex_usd
        construction_months = self.capex.construction_months
        drawdown = self.capex.drawdown_profile
        
        # Capex only in year 1 (simplified - would be more granular)
        capex_profile = [Decimal(0)] * len(years)
        if len(drawdown) >= construction_months:
            # First year gets total capex
            capex_profile[0] = total_capex
        
        return capex_profile
    
    def _apply_escalation(self, values: List[Decimal], years: List[int]) -> List[Decimal]:
        """Apply PPA escalation and inflation."""
        escalated = []
        for i, (val, year) in enumerate(zip(values, years)):
            # PPA escalation
            ppa_factor = (1 + self.revenue.ppa_escalation_rate) ** (year - 1)
            # Inflation
            inflation_factor = (1 + self.macro.inflation_rate) ** (year - 1)
            escalated.append(val * Decimal(ppa_factor) * Decimal(inflation_factor))
        return escalated
