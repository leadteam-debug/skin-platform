"""
Append-only audit trail storage - cryptographic chain for tamper evidence.
"""

import json
import hashlib
from pathlib import Path
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
import uuid


@dataclass
class AuditEntry:
    """Single audit entry with cryptographic chaining"""
    id: str
    timestamp: datetime
    user_id: str
    user_tier: str
    action: str
    resource_type: str
    resource_id: str
    before_state: Optional[Dict] = None
    after_state: Optional[Dict] = None
    agent_name: Optional[str] = None
    yamupata_query_id: Optional[str] = None
    reason: Optional[str] = None
    previous_hash: str = "0" * 64
    hash: str = ""
    
    def compute_hash(self) -> str:
        """Compute SHA256 hash of this entry plus previous hash"""
        content = json.dumps({
            "id": self.id,
            "timestamp": self.timestamp.isoformat(),
            "user_id": self.user_id,
            "action": self.action,
            "resource_id": self.resource_id,
            "previous_hash": self.previous_hash
        }, sort_keys=True)
        return hashlib.sha256(content.encode()).hexdigest()
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "timestamp": self.timestamp.isoformat(),
            "user_id": self.user_id,
            "user_tier": self.user_tier,
            "action": self.action,
            "resource_type": self.resource_type,
            "resource_id": self.resource_id,
            "before_state": self.before_state,
            "after_state": self.after_state,
            "agent_name": self.agent_name,
            "reason": self.reason,
            "previous_hash": self.previous_hash,
            "hash": self.hash
        }


class AuditStore:
    """
    Append-only, tamper-evident audit log.
    Every change is recorded, hashed, and chain-verified.
    """
    
    def __init__(self, storage_path: Path = Path("./data/audit")):
        self.storage_path = storage_path
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self.current_log = self.storage_path / "audit.jsonl"
        self._last_hash = self._get_last_hash()
    
    def _get_last_hash(self) -> str:
        """Get hash of last entry for chaining"""
        if not self.current_log.exists():
            return "0" * 64
        with open(self.current_log, 'r') as f:
            lines = f.readlines()
            if not lines:
                return "0" * 64
            last_entry = json.loads(lines[-1])
            return last_entry.get("hash", "0" * 64)
    
    def record(self, user_id: str, user_tier: str, action: str,
               resource_type: str, resource_id: str,
               before_state: Dict = None, after_state: Dict = None,
               agent_name: str = None, reason: str = None) -> AuditEntry:
        """Record an auditable event"""
        entry = AuditEntry(
            id=f"audit_{uuid.uuid4().hex[:12]}",
            timestamp=datetime.now(timezone.utc),
            user_id=user_id,
            user_tier=user_tier,
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            before_state=before_state,
            after_state=after_state,
            agent_name=agent_name,
            reason=reason,
            previous_hash=self._last_hash
        )
        entry.hash = entry.compute_hash()
        
        with open(self.current_log, 'a') as f:
            f.write(json.dumps(entry.to_dict(), default=str) + '\n')
        
        self._last_hash = entry.hash
        return entry
    
    def verify_chain(self) -> bool:
        """Verify the entire audit chain integrity"""
        if not self.current_log.exists():
            return True
        
        prev_hash = "0" * 64
        with open(self.current_log, 'r') as f:
            for line in f:
                entry = json.loads(line)
                if entry["previous_hash"] != prev_hash:
                    return False
                # Recompute hash
                content = json.dumps({
                    "id": entry["id"],
                    "timestamp": entry["timestamp"],
                    "user_id": entry["user_id"],
                    "action": entry["action"],
                    "resource_id": entry["resource_id"],
                    "previous_hash": prev_hash
                }, sort_keys=True)
                expected = hashlib.sha256(content.encode()).hexdigest()
                if entry["hash"] != expected:
                    return False
                prev_hash = entry["hash"]
        return True
    
    def get_audit_trail(self, resource_id: str = None, limit: int = 100) -> List[Dict]:
        """Get audit trail for a resource or all"""
        entries = []
        if not self.current_log.exists():
            return entries
        
        with open(self.current_log, 'r') as f:
            for line in f:
                entry = json.loads(line)
                if not resource_id or entry["resource_id"] == resource_id:
                    entries.append(entry)
                    if len(entries) >= limit:
                        break
        return entries
    
    def get_audit_summary(self) -> Dict:
        """Get summary statistics for audit log"""
        if not self.current_log.exists():
            return {"total_entries": 0, "verified": True}
        
        entries = []
        with open(self.current_log, 'r') as f:
            for line in f:
                entries.append(json.loads(line))
        
        actions = {}
        for entry in entries:
            action = entry.get("action", "unknown")
            actions[action] = actions.get(action, 0) + 1
        
        return {
            "total_entries": len(entries),
            "verified": self.verify_chain(),
            "actions": actions,
            "oldest_entry": entries[0]["timestamp"] if entries else None,
            "newest_entry": entries[-1]["timestamp"] if entries else None
        }
