"""Risk management items and registers"""

from enum import Enum
from typing import Optional, List
from datetime import datetime, timezone
from pydantic import Field

from .base import SKINBaseModel, VersionedModel, WithProvenance, WithAudit


class RiskCategory(str, Enum):
    TECHNICAL = "technical"
    FINANCIAL = "financial"
    REGULATORY = "regulatory"
    ENVIRONMENTAL = "environmental"
    SOCIAL = "social"
    MARKET = "market"
    POLITICAL = "political"
    CLIMATE = "climate"
    SUPPLY_CHAIN = "supply_chain"
    CONTRACTUAL = "contractual"


class RiskSeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class RiskStatus(str, Enum):
    IDENTIFIED = "identified"
    ANALYZING = "analyzing"
    MITIGATING = "mitigating"
    MONITORING = "monitoring"
    CLOSED = "closed"
    ACCEPTED = "accepted"


class RiskItem(VersionedModel, WithProvenance, WithAudit):
    """Single risk item"""
    
    risk_id: str
    project_id: str
    title: str
    description: str
    category: RiskCategory
    
    probability: float = Field(ge=0, le=1)
    impact_severity: RiskSeverity
    impact_cost_usd: Optional[float] = None
    impact_schedule_days: Optional[int] = None
    
    raw_score: float = Field(default=0, ge=0, le=100)
    mitigated_score: Optional[float] = None
    
    status: RiskStatus = RiskStatus.IDENTIFIED
    
    mitigation_strategy: Optional[str] = None
    mitigation_owner: Optional[str] = None
    mitigation_deadline: Optional[datetime] = None
    
    residual_probability: Optional[float] = None
    residual_impact: Optional[RiskSeverity] = None
    
    trigger_conditions: List[str] = Field(default_factory=list)
    warning_threshold: Optional[float] = None
    
    identified_by: str
    identified_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    last_reviewed_at: Optional[datetime] = None
    
    @property
    def risk_score(self) -> float:
        """Calculate risk score"""
        impact_weight = {
            RiskSeverity.LOW: 0.25,
            RiskSeverity.MEDIUM: 0.5,
            RiskSeverity.HIGH: 0.75,
            RiskSeverity.CRITICAL: 1.0
        }
        return self.probability * impact_weight[self.impact_severity] * 100


class RiskRegister(VersionedModel, WithAudit):
    """Collection of risk items for a project"""
    
    register_id: str
    project_id: str
    name: str
    description: Optional[str] = None
    risks: List[RiskItem] = Field(default_factory=list)
    
    risk_tolerance: float = Field(default=50, ge=0, le=100)
    review_frequency_days: int = Field(default=30)
    last_review_at: Optional[datetime] = None
    
    @property
    def total_risk_score(self) -> float:
        return sum(r.risk_score for r in self.risks)
    
    @property
    def high_risks(self) -> List[RiskItem]:
        return [r for r in self.risks if r.impact_severity in [RiskSeverity.HIGH, RiskSeverity.CRITICAL]]
