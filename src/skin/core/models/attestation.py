"""Human attestation workflows"""

from enum import Enum
from typing import Optional, List
from datetime import datetime, timezone
from pydantic import BaseModel, Field

from .base import SKINBaseModel


class AttestationStatus(str, Enum):
    PENDING = "pending"
    IN_REVIEW = "in_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    EXPIRED = "expired"
    SUPERSEDED = "superseded"


class AttestationLevel(str, Enum):
    NONE = "none"
    SELF = "self"
    PEER = "peer"
    PROFESSIONAL = "professional"
    THIRD_PARTY = "third_party"


class Attestor(BaseModel):
    """Person or entity providing attestation"""
    id: str
    name: str
    email: str
    credential_id: Optional[str] = None
    organization: Optional[str] = None
    title: Optional[str] = None


class Attestation(SKINBaseModel):
    """Attestation record"""
    
    attestation_id: str
    entity_id: str
    entity_type: str
    
    status: AttestationStatus = AttestationStatus.PENDING
    level: AttestationLevel
    
    requested_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    requested_by: str
    
    attestor: Optional[Attestor] = None
    attested_at: Optional[datetime] = None
    
    comments: Optional[str] = None
    conditions: Optional[str] = None
    expiry_date: Optional[datetime] = None
    
    review_history: List[dict] = Field(default_factory=list)
    
    digital_signature: Optional[str] = None
    
    @property
    def is_valid(self) -> bool:
        """Check if attestation is still valid"""
        if self.status != AttestationStatus.APPROVED:
            return False
        if self.expiry_date and self.expiry_date < datetime.now(timezone.utc):
            return False
        return True
    
    def approve(self, attestor: Attestor, comments: Optional[str] = None) -> "Attestation":
        """Approve the attestation"""
        return self.model_copy(update={
            "status": AttestationStatus.APPROVED,
            "attestor": attestor,
            "attested_at": datetime.now(timezone.utc),
            "comments": comments,
            "review_history": self.review_history + [{
                "action": "approve",
                "attestor": attestor.name,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "comments": comments
            }]
        })
    
    def reject(self, attestor: Attestor, reason: str) -> "Attestation":
        """Reject the attestation"""
        return self.model_copy(update={
            "status": AttestationStatus.REJECTED,
            "attestor": attestor,
            "comments": reason,
            "review_history": self.review_history + [{
                "action": "reject",
                "attestor": attestor.name,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "reason": reason
            }]
        })
