"""Generate dashboard-ready outputs for UI."""
import json
from typing import Dict, Any, List
from datetime import datetime
from decimal import Decimal

from finance.models.cashflow import CashflowResult
from finance.models.debt import DebtResult
from finance.models.equity import EquityResult
from finance.unconventional.tax_revenue import TaxRevenueResult
from finance.unconventional.labor_capital import LaborCapitalResult
from finance.unconventional.environmental import EnvironmentalResult


class DashboardGenerator:
    """Generate standardized dashboard output."""
    
    def __init__(self, project_name: str, scenario_id: str):
        self.project_name = project_name
        self.scenario_id = scenario_id
        self.analysis_type = "debt_equity"  # or "government", "bespoke"
    
    def generate(self,
                 technical: Dict,
                 cashflow: CashflowResult,
                 debt: DebtResult,
                 equity: EquityResult,
                 tax: TaxRevenueResult,
                 labor_capital: LaborCapitalResult,
                 environmental: EnvironmentalResult,
                 sensitivity: Dict = None) -> Dict:
        """Generate complete dashboard output."""
        
        dashboard = {
            "project_info": {
                "project_name": self.project_name,
                "scenario_id": self.scenario_id,
                "currency": "USD",
                "analysis_date": datetime.utcnow().isoformat() + "Z",
                "analysis_type": self.analysis_type
            },
            
            "technical_summary": {
                "capacity_mw": technical.get('capacity_mw', 1),
                "annual_energy_gwh": technical.get('annual_energy_mwh', 0) / 1000,
                "capacity_factor_pct": technical.get('capacity_factor_pct', 0),
                "p50_energy_gwh": technical.get('p50_mwh', 0) / 1000,
                "p90_energy_gwh": technical.get('p90_mwh', 0) / 1000
            },
            
            "financial_summary": {
                "total_capex_usd": float(cashflow.capex[0]) if cashflow.capex else 0,
                "annual_opex_usd": float(cashflow.opex[0]) if cashflow.opex else 0,
                "lcoe_usd_per_mwh": environmental.lcoe_usd_per_mwh,
                "debt_percentage": float(debt.principal_drawn[0] / cashflow.capex[0]) if cashflow.capex[0] > 0 else 0.7,
                "equity_percentage": 1 - (float(debt.principal_drawn[0] / cashflow.capex[0]) if cashflow.capex[0] > 0 else 0.3),
                "debt_amount_usd": float(debt.principal_drawn[0]),
                "equity_amount_usd": float(cashflow.capex[0] - debt.principal_drawn[0]) if cashflow.capex else 0,
                "dscr_min": min(debt.dscr),
                "dscr_avg": sum(debt.dscr) / len([d for d in debt.dscr if d < 999]),
                "llcr_min": min([l for l in debt.llcr if l < 999]) if debt.llcr else 0
            },
            
            "investor_returns": {
                "equity_irr_pct": equity.irr_percentage,
                "equity_npv_usd": float(equity.npv_usd),
                "equity_moic": equity.moic,
                "payback_years": equity.payback_years,
                "project_irr_pct": 0.0,  # TODO: Calculate from project cashflows
                "project_npv_usd": 0.0
            },
            
            "unconventional_metrics": {
                "government": {
                    "total_tax_revenue_usd": float(tax.total_cumulative),
                    "tax_revenue_npv_usd": float(tax.npv_to_government(0.08)),
                    "corporate_tax_usd": float(sum(tax.corporate_tax)),
                    "vat_usd": float(sum(tax.vat)),
                    "royalties_usd": 0
                },
                "employment": labor_capital.to_dict(),
                "environmental": environmental.to_dict(),
                "sovereign_wealth": {
                    "swf_investment_usd": 0,
                    "swf_expected_return_pct": 0,
                    "strategic_alignment": "energy_security"
                }
            },
            
            "cashflow_tables": {
                "annual_cashflows_csv": self._cashflow_to_csv(cashflow),
                "debt_schedule_csv": self._debt_to_csv(debt, cashflow.years),
                "tax_schedule_csv": self._tax_to_csv(tax)
            }
        }
        
        if sensitivity:
            dashboard["sensitivity_analysis"] = sensitivity
        
        return dashboard
    
    def _cashflow_to_csv(self, cashflow: CashflowResult) -> str:
        """Generate CSV string of cashflows."""
        lines = ["Year,Revenue,Opex,DebtService,Tax,Capex,NetCashflow,Cumulative"]
        for i, year in enumerate(cashflow.years):
            lines.append(
                f"{year},{cashflow.revenue[i]},{cashflow.opex[i]},"
                f"{cashflow.debt_service[i]},{cashflow.tax[i]},"
                f"{cashflow.capex[i]},{cashflow.net_cashflow[i]},"
                f"{cashflow.cumulative_cashflow[i]}"
            )
        return "\n".join(lines)
    
    def _debt_to_csv(self, debt: DebtResult, years: List[int]) -> str:
        """Generate CSV string of debt schedule."""
        lines = ["Year,PrincipalDrawn,InterestPaid,PrincipalRepaid,OutstandingBalance,DSCR,LLCR"]
        for i, year in enumerate(years):
            lines.append(
                f"{year},{debt.principal_drawn[i]},{debt.interest_paid[i]},"
                f"{debt.principal_repaid[i]},{debt.outstanding_balance[i]},"
                f"{debt.dscr[i]},{debt.llcr[i]}"
            )
        return "\n".join(lines)
    
    def _tax_to_csv(self, tax: TaxRevenueResult) -> str:
        """Generate CSV string of tax revenue."""
        lines = ["Year,CorporateTax,WithholdingTax,VAT,PayrollTax,PropertyTax,Total"]
        for i, year in enumerate(tax.years):
            total = (tax.corporate_tax[i] + tax.withholding_tax[i] + 
                    tax.vat[i] + tax.payroll_tax[i] + tax.property_tax[i])
            lines.append(
                f"{year},{tax.corporate_tax[i]},{tax.withholding_tax[i]},"
                f"{tax.vat[i]},{tax.payroll_tax[i]},{tax.property_tax[i]},{total}"
            )
        return "\n".join(lines)
    
    def save(self, dashboard: Dict, output_path: str):
        """Save dashboard to JSON file."""
        with open(output_path, 'w') as f:
            json.dump(dashboard, f, indent=2, default=str)
        
        # Also save CSV files
        base = output_path.replace('.json', '')
        with open(f"{base}_cashflow.csv", 'w') as f:
            f.write(dashboard["cashflow_tables"]["annual_cashflows_csv"])
        with open(f"{base}_debt.csv", 'w') as f:
            f.write(dashboard["cashflow_tables"]["debt_schedule_csv"])
        
        return output_path
