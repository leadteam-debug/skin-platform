"""Tax revenue projection for government perspective."""
from decimal import Decimal
from typing import List, Dict
from dataclasses import dataclass

from finance.schemas.finance_inputs import TaxAssumptions, MacroAssumptions


@dataclass
class TaxRevenueResult:
    """Tax revenue breakdown by type."""
    years: List[int]
    corporate_tax: List[Decimal]
    withholding_tax: List[Decimal]
    vat: List[Decimal]
    payroll_tax: List[Decimal]
    property_tax: List[Decimal]
    
    @property
    def total_cumulative(self) -> Decimal:
        all_taxes = (
            self.corporate_tax + self.withholding_tax + 
            self.vat + self.payroll_tax + self.property_tax
        )
        return sum(all_taxes)
    
    @property
    def npv_to_government(self, discount_rate: float) -> Decimal:
        """Present value of tax revenue to government."""
        npv = Decimal(0)
        for i, year in enumerate(self.years):
            total_year = (
                self.corporate_tax[i] + self.withholding_tax[i] +
                self.vat[i] + self.payroll_tax[i] + self.property_tax[i]
            )
            npv += total_year / (Decimal(1 + discount_rate) ** year)
        return npv


class TaxRevenueEngine:
    """Calculate tax revenue flowing to government."""
    
    def __init__(self, tax: TaxAssumptions, macro: MacroAssumptions):
        self.tax = tax
        self.macro = macro
    
    def calculate(self, 
                  taxable_income: List[Decimal],
                  revenue: List[Decimal],
                  payroll: List[Decimal],
                  capex: List[Decimal]) -> TaxRevenueResult:
        """Calculate annual tax revenue by type."""
        years = list(range(1, len(taxable_income) + 1))
        
        corporate_tax = []
        withholding_tax = []
        vat = []
        payroll_tax = []
        property_tax = []
        
        for i, year in enumerate(years):
            # Corporate income tax (after tax holiday)
            if year > self.tax.tax_holiday_years:
                corp = taxable_income[i] * Decimal(self.tax.corporate_tax_rate)
                corporate_tax.append(max(Decimal(0), corp))
            else:
                corporate_tax.append(Decimal(0))
            
            # Withholding tax on dividends/interest (simplified)
            wth = revenue[i] * Decimal(self.tax.withholding_tax_rate)
            withholding_tax.append(wth)
            
            # VAT on construction and operations
            vat_on_capex = capex[i] * Decimal(self.tax.vat_rate) * Decimal(self.tax.vat_recoverable_percentage)
            vat_on_revenue = revenue[i] * Decimal(self.tax.vat_rate)
            vat.append(vat_on_capex + vat_on_revenue)
            
            # Payroll taxes (assume 20% of payroll)
            payroll_tax.append(payroll[i] * Decimal(0.20))
            
            # Property tax (assume 1% of capex annually)
            property_tax.append(capex[i] * Decimal(0.01))
        
        return TaxRevenueResult(
            years=years,
            corporate_tax=corporate_tax,
            withholding_tax=withholding_tax,
            vat=vat,
            payroll_tax=payroll_tax,
            property_tax=property_tax
        )
