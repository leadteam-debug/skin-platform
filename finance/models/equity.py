"""Equity returns calculation (IRR, NPV, MOIC)."""
from decimal import Decimal
from typing import List, Tuple
from dataclasses import dataclass

from finance.schemas.finance_inputs import EquityAssumptions, MacroAssumptions


@dataclass
class EquityResult:
    """Equity investor returns."""
    irr_percentage: float
    npv_usd: Decimal
    moic: float  # Multiple on invested capital
    payback_years: float
    dividend_stream: List[Decimal]
    ending_equity_value: Decimal


class EquityEngine:
    """Calculate equity returns."""
    
    def __init__(self, assumptions: EquityAssumptions, macro: MacroAssumptions):
        self.equity = assumptions
        self.macro = macro
    
    def calculate(self, cashflow_before_equity: List[Decimal], 
                  total_capex: Decimal) -> EquityResult:
        """Calculate equity returns."""
        equity_investment = total_capex * Decimal(self.equity.equity_percentage)
        
        # Cashflow after debt service but before equity distribution
        cfads = cashflow_before_equity
        
        # Apply dividend policy
        dividends = []
        retained = Decimal(0)
        
        for cf in cfads:
            available = cf + retained
            dividend = available * Decimal(self.equity.dividend_payout_ratio)
            dividends.append(dividend)
            retained = available - dividend
        
        # Terminal value (simplified - exit multiple)
        terminal_multiple = 10  # 10x last year's cashflow
        terminal_value = cfads[-1] * Decimal(terminal_multiple) if cfads else Decimal(0)
        
        # Equity cashflows: negative investment, then dividends, then terminal
        equity_cfs = [-equity_investment] + dividends[:-1] + [dividends[-1] + terminal_value]
        
        # Calculate IRR
        irr = self._calculate_irr(equity_cfs)
        
        # Calculate NPV
        npv = self._calculate_npv(equity_cfs, self.equity.target_irr_percentage)
        
        # Calculate MOIC (Multiple on Invested Capital)
        total_return = sum(equity_cfs[1:])  # Sum of all positive returns
        moic = float(total_return / equity_investment) if equity_investment > 0 else 0
        
        # Payback period
        payback = self._payback_period(equity_cfs)
        
        return EquityResult(
            irr_percentage=irr,
            npv_usd=npv,
            moic=moic,
            payback_years=payback,
            dividend_stream=dividends,
            ending_equity_value=terminal_value
        )
    
    def _calculate_irr(self, cashflows: List[Decimal], max_iterations=1000) -> float:
        """Calculate Internal Rate of Return."""
        from scipy.optimize import brentq
        
        # Convert to float for scipy
        cf = [float(cf) for cf in cashflows]
        
        def npv(rate):
            return sum(cf[i] / (1 + rate) ** i for i in range(len(cf)))
        
        try:
            # Binary search for IRR
            low, high = -0.99, 1.0  # -99% to 100%
            for _ in range(max_iterations):
                mid = (low + high) / 2
                npv_mid = npv(mid)
                
                if abs(npv_mid) < 0.0001:
                    return mid
                elif npv_mid > 0:
                    low = mid
                else:
                    high = mid
            
            return (low + high) / 2
        except:
            return 0.0
    
    def _calculate_npv(self, cashflows: List[Decimal], rate: float) -> Decimal:
        """Calculate Net Present Value."""
        npv = Decimal(0)
        for i, cf in enumerate(cashflows):
            npv += cf / (Decimal(1 + rate) ** i)
        return npv
    
    def _payback_period(self, cashflows: List[Decimal]) -> float:
        """Calculate discounted payback period."""
        cumulative = Decimal(0)
        for i, cf in enumerate(cashflows[1:], start=1):  # Skip initial investment
            cumulative += cf
            if cumulative >= -cashflows[0]:  # Recovered initial investment
                # Interpolate within the year
                previous = cumulative - cf
                fraction = float((-cashflows[0] - previous) / cf) if cf > 0 else 0
                return i - 1 + fraction
        return float('inf')
