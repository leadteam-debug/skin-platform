"""Debt sizing and repayment scheduling."""
from decimal import Decimal
from typing import List, Tuple
from dataclasses import dataclass

from finance.schemas.finance_inputs import DebtAssumptions, MacroAssumptions


@dataclass
class DebtResult:
    """Debt schedule output."""
    principal_drawn: List[Decimal]
    interest_paid: List[Decimal]
    principal_repaid: List[Decimal]
    outstanding_balance: List[Decimal]
    dscr: List[float]
    llcr: List[float]  # Loan life coverage ratio
    
    @property
    def total_interest(self) -> Decimal:
        return sum(self.interest_paid)
    
    @property
    def max_dscr_deficit(self) -> float:
        return min(self.dscr) if self.dscr else 999


class DebtEngine:
    """Size debt and generate repayment schedules."""
    
    def __init__(self, assumptions: DebtAssumptions, macro: MacroAssumptions):
        self.debt = assumptions
        self.macro = macro
        
    def size_debt(self, capex: Decimal, cfads: List[Decimal]) -> Tuple[Decimal, DebtResult]:
        """
        Size maximum debt based on DSCR constraint.
        
        Args:
            capex: Total project cost
            cfads: Cash flow available for debt service (annual)
        
        Returns:
            (max_debt_amount, debt_schedule)
        """
        target_dscr = self.debt.dscr_target
        interest_rate = self._get_real_interest_rate()
        
        # Binary search for maximum debt
        low = Decimal(0)
        high = capex * Decimal(self.debt.debt_percentage * 1.2)
        
        for _ in range(50):  # 50 iterations
            mid = (low + high) / 2
            schedule = self._generate_schedule(mid, cfads, interest_rate)
            
            if min(schedule.dscr) >= target_dscr - 0.01:  # Allow tiny tolerance
                low = mid
            else:
                high = mid
        
        final_schedule = self._generate_schedule(low, cfads, interest_rate)
        return low, final_schedule
    
    def _generate_schedule(self, principal: Decimal, cfads: List[Decimal], 
                           interest_rate: float) -> DebtResult:
        """Generate repayment schedule for given principal."""
        years = len(cfads)
        grace_years = self.debt.grace_period_years
        tenor = self.debt.tenor_years
        
        outstanding = principal
        principal_drawn = [Decimal(0)] * years
        interest_paid = [Decimal(0)] * years
        principal_repaid = [Decimal(0)] * years
        outstanding_balance = [outstanding] * years
        dscr = [999.0] * years
        
        # Drawdown in year 0/1 (simplified)
        principal_drawn[0] = principal
        
        # Calculate annual payment (annuity)
        if self.debt.repayment_type == "annuity":
            annual_payment = self._annuity_payment(principal, interest_rate, tenor)
        elif self.debt.repayment_type == "linear":
            annual_payment = principal / Decimal(tenor) + principal * Decimal(interest_rate)
        else:
            annual_payment = principal / Decimal(tenor)  # Simplified
        
        # Apply payments
        for year in range(years):
            if year < grace_years:
                # Interest-only during grace
                interest = outstanding * Decimal(interest_rate)
                interest_paid[year] = interest
                principal_repaid[year] = Decimal(0)
                outstanding = outstanding  # No reduction
            elif year - grace_years < tenor:
                # Repayment period
                interest = outstanding * Decimal(interest_rate)
                principal_this_year = min(annual_payment - interest, outstanding)
                
                interest_paid[year] = interest
                principal_repaid[year] = principal_this_year
                outstanding -= principal_this_year
                
                # Calculate DSCR
                available = cfads[year]
                if available > 0:
                    total_service = interest + principal_this_year
                    dscr[year] = float(available / total_service) if total_service > 0 else 999
            else:
                # Debt fully repaid
                break
            
            outstanding_balance[year] = outstanding
        
        return DebtResult(
            principal_drawn=principal_drawn,
            interest_paid=interest_paid,
            principal_repaid=principal_repaid,
            outstanding_balance=outstanding_balance,
            dscr=dscr,
            llcr=self._calculate_llcr(cfads, outstanding_balance)
        )
    
    def _annuity_payment(self, principal: Decimal, rate: float, years: int) -> Decimal:
        """Calculate constant annual payment for annuity loan."""
        r = Decimal(rate)
        n = Decimal(years)
        
        if rate == 0:
            return principal / n
        
        annuity_factor = (r * (1 + r) ** n) / ((1 + r) ** n - 1)
        return principal * annuity_factor
    
    def _calculate_llcr(self, cfads: List[Decimal], balances: List[Decimal]) -> List[float]:
        """Loan Life Coverage Ratio = PV(future CFADS) / Outstanding Debt."""
        llcr = []
        discount_rate = self.macro.discount_rate_nominal
        
        for i, balance in enumerate(balances):
            if balance <= 0:
                llcr.append(999.0)
                continue
            
            # PV of remaining CFADS
            pv_remaining = Decimal(0)
            for j, cf in enumerate(cfads[i:], start=1):
                pv_remaining += cf / (Decimal(1 + discount_rate) ** j)
            
            llcr.append(float(pv_remaining / balance) if balance > 0 else 999)
        
        return llcr
    
    def _get_real_interest_rate(self) -> float:
        """Convert nominal to real if needed."""
        if self.debt.interest_rate_real:
            return self.debt.interest_rate_real
        # Fisher equation: (1 + nominal) = (1 + real) * (1 + inflation)
        inflation = self.macro.inflation_rate
        nominal = self.debt.interest_rate_nominal
        real = (1 + nominal) / (1 + inflation) - 1
        return real
