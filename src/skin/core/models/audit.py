"""Audit trail and event logging"""

from enum import Enum
from typing import Optional, List, Any
from datetime import datetime, timezone
from pydantic import Field

from .base import SKINBaseModel


class AuditAction(str, Enum):
    CREATE = "create"
    READ = "read"
    UPDATE = "update"
    DELETE = "delete"
    COMMIT = "commit"
    ATTEST = "attest"
    REJECT = "reject"
    EXPORT = "export"
    AGENT_CALL = "agent_call"
    YAMUPATA_QUERY = "yamupata_query"
    TIER_CHECK = "tier_check"
    AUTHENTICATION = "authentication"


class AuditEvent(SKINBaseModel):
    """Single audit event"""
    
    event_id: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    user_id: str
    user_tier: str
    action: AuditAction
    resource_type: str
    resource_id: str
    before_state: Optional[Any] = None
    after_state: Optional[Any] = None
    agent_name: Optional[str] = None
    yamupata_query_id: Optional[str] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    reason: Optional[str] = None
    hash: str = ""
    
    def compute_hash(self, previous_hash: str) -> str:
        """Compute hash for blockchain-style audit chain"""
        import hashlib
        import json
        content = json.dumps({
            "event_id": self.event_id,
            "timestamp": self.timestamp.isoformat(),
            "user_id": self.user_id,
            "action": self.action.value,
            "resource_id": self.resource_id,
            "previous_hash": previous_hash
        }, sort_keys=True)
        return hashlib.sha256(content.encode()).hexdigest()


class AuditLog(SKINBaseModel):
    """Append-only audit log"""
    
    log_id: str
    events: List[AuditEvent] = Field(default_factory=list)
    last_hash: str = "0" * 64
    event_count: int = 0
    
    def append(self, event: AuditEvent) -> str:
        """Append event to log with chained hash"""
        new_hash = event.compute_hash(self.last_hash)
        event.hash = new_hash
        self.events.append(event)
        self.last_hash = new_hash
        self.event_count += 1
        return new_hash
    
    def verify_chain(self) -> bool:
        """Verify the cryptographic chain integrity"""
        if not self.events:
            return True
        
        current_hash = "0" * 64
        for event in self.events:
            expected_hash = event.compute_hash(current_hash)
            if event.hash != expected_hash:
                return False
            current_hash = event.hash
        return True


class AuditRetention(str, Enum):
    FREE = "30d"
    PRO = "90d"
    ENTERPRISE = "3y"
    GOVERNMENT = "10y"
    ULTRA = "25y"
    
    def to_days(self) -> int:
        mapping = {
            AuditRetention.FREE: 30,
            AuditRetention.PRO: 90,
            AuditRetention.ENTERPRISE: 1095,
            AuditRetention.GOVERNMENT: 3650,
            AuditRetention.ULTRA: 9125,
        }
        return mapping[self]
