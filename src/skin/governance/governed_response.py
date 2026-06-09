"""Governed response wrapper - adds governance to any intelligence output"""

from typing import Optional, Dict, Any, List
from datetime import datetime, timezone
from pydantic import BaseModel, Field


class GovernedResponse(BaseModel):
    """Wrapper that adds governance to any response"""
    
    data: Dict[str, Any]
    governed_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    governance_version: str = "1.0.0"
    provenance_id: str
    source: str
    source_endpoint: Optional[str] = None
    confidence: float = Field(ge=0, le=1)
    user_tier: str
    features_used: List[str] = Field(default_factory=list)
    attestation_required: bool = False
    attestation_status: str = "pending"
    attestation_id: Optional[str] = None
    audit_id: str
    retention_days: int = 365
    citations: List[Dict[str, str]] = Field(default_factory=list)
    
    @property
    def is_attested(self) -> bool:
        return self.attestation_status == "approved"
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "data": self.data,
            "governance": {
                "governed_at": self.governed_at.isoformat(),
                "provenance_id": self.provenance_id,
                "source": self.source,
                "confidence": self.confidence,
                "user_tier": self.user_tier,
                "attestation_required": self.attestation_required,
                "attestation_status": self.attestation_status,
                "audit_id": self.audit_id,
                "citations": self.citations,
            }
        }
