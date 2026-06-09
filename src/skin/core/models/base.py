"""Base classes for all SKIN entities"""

from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import datetime, timezone
import hashlib
import json


class SKINBaseModel(BaseModel):
    """Base model for all SKIN entities"""
    
    id: str = Field(..., description="Unique identifier (UUID)")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    created_by: str = Field(..., description="User or system that created this entity")
    updated_at: Optional[datetime] = None
    updated_by: Optional[str] = None
    
    model_config = ConfigDict(extra="forbid", arbitrary_types_allowed=True)


class VersionedModel(SKINBaseModel):
    """Base model for versioned entities"""
    
    version: int = Field(default=1, ge=1)
    parent_version_id: Optional[str] = None
    version_note: Optional[str] = None
    is_latest: bool = Field(default=True)
    
    def next_version(self, note: Optional[str] = None) -> "VersionedModel":
        """Create a new version instance"""
        return self.model_copy(
            update={
                "version": self.version + 1,
                "parent_version_id": self.id,
                "version_note": note,
                "is_latest": True,
                "updated_at": datetime.now(timezone.utc)
            }
        )


class ImmutableModel(VersionedModel):
    """Model that cannot be changed after commit"""
    
    status: str = Field(default="draft", pattern="^(draft|committed|archived)$")
    committed_at: Optional[datetime] = None
    committed_by: Optional[str] = None
    
    def commit(self, committer: str) -> "ImmutableModel":
        """Mark as immutable"""
        if self.status == "committed":
            raise ValueError(f"Entity {self.id} is already committed")
        
        return self.model_copy(
            update={
                "status": "committed",
                "committed_at": datetime.now(timezone.utc),
                "committed_by": committer
            }
        )


# Pure mixins - do NOT inherit from SKINBaseModel to avoid MRO conflicts
class WithProvenance:
    """Mixin for source provenance tracking"""
    
    source: str = Field(default="skin", description="Source of this data")
    source_id: Optional[str] = None
    source_version: Optional[str] = None
    confidence: float = Field(default=1.0, ge=0, le=1)
    hash: Optional[str] = None
    
    def compute_hash(self) -> str:
        """Compute cryptographic hash of the entity"""
        data = self.model_dump(exclude={"hash"})
        json_str = json.dumps(data, sort_keys=True, default=str)
        return hashlib.sha256(json_str.encode()).hexdigest()


class WithAudit:
    """Mixin for audit trail"""
    
    audit_events: List[str] = Field(default_factory=list)
    last_audit_at: Optional[datetime] = None
    retention_days: int = Field(default=365, ge=0)


class WithAttestation:
    """Mixin for human attestation"""
    
    attestation_required: bool = Field(default=False)
    attestation_status: str = Field(default="pending", pattern="^(pending|approved|rejected|expired)$")
    attestation_id: Optional[str] = None
    attested_at: Optional[datetime] = None
    attested_by: Optional[str] = None
