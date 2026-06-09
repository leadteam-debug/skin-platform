"""Standardized request/response models for CONCORDIA"""

from enum import Enum
from typing import Optional, Dict, Any, List
from datetime import datetime, timezone
from pydantic import BaseModel, Field, field_validator


class AgentType(str, Enum):
    SENTIUS = "sentius"
    SOLARA = "solara"
    VIGILIS = "vigilis"
    CONCORDIA = "concordia"


class RequestPriority(str, Enum):
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    CRITICAL = "critical"


class RoutingDecision(BaseModel):
    selected_agent: AgentType
    confidence: float = Field(ge=0, le=1)
    reasoning: str
    requires_attestation: bool = False
    requires_tier_upgrade: Optional[str] = None


class OrchestratorRequest(BaseModel):
    """Standard request format to CONCORDIA - tier is a string, validated at governance layer"""
    
    request_id: str = Field(default_factory=lambda: f"req_{int(datetime.now(timezone.utc).timestamp())}")
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    
    user_id: str
    user_tier: str = "free"  # String, validated by governance (no blocking, just filtering)
    session_id: Optional[str] = None
    project_id: Optional[str] = None
    
    intent: str
    query: str
    context: Dict[str, Any] = Field(default_factory=dict)
    
    preferred_agent: Optional[AgentType] = None
    priority: RequestPriority = RequestPriority.NORMAL
    
    require_attestation: bool = False
    audit_required: bool = True
    
    @field_validator('user_tier', mode='before')
    @classmethod
    def validate_tier(cls, v):
        """Accept any tier string - governance will handle filtering"""
        if v is None:
            return "free"
        return str(v).lower()


class OrchestratorResponse(BaseModel):
    response_id: str = Field(default_factory=lambda: f"resp_{int(datetime.now(timezone.utc).timestamp())}")
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    
    request_id: str
    user_id: str
    
    handling_agent: AgentType
    routing_decision: Optional[RoutingDecision] = None
    
    status: str
    message: str
    data: Dict[str, Any] = Field(default_factory=dict)
    
    processing_time_ms: float = 0
    yamupata_queries: List[Dict[str, Any]] = Field(default_factory=list)
    
    audit_id: Optional[str] = None
    attestation_required: bool = False
    attestation_id: Optional[str] = None
