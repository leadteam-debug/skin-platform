"""
Attestation storage - human approvals as durable records.
"""

import json
from pathlib import Path
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
import uuid


@dataclass
class AttestationRecord:
    """Record of human attestation"""
    id: str
    resource_id: str
    resource_type: str
    status: str  # pending, approved, rejected, expired
    level: str  # self, peer, professional, third_party
    requested_by: str
    requested_at: datetime
    attested_by: Optional[str] = None
    attested_at: Optional[datetime] = None
    credentials: Optional[str] = None
    comments: Optional[str] = None
    conditions: Optional[str] = None
    expiry_date: Optional[datetime] = None
    digital_signature: Optional[str] = None
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "resource_id": self.resource_id,
            "resource_type": self.resource_type,
            "status": self.status,
            "level": self.level,
            "requested_by": self.requested_by,
            "requested_at": self.requested_at.isoformat(),
            "attested_by": self.attested_by,
            "attested_at": self.attested_at.isoformat() if self.attested_at else None,
            "credentials": self.credentials,
            "comments": self.comments,
            "conditions": self.conditions,
            "expiry_date": self.expiry_date.isoformat() if self.expiry_date else None,
            "digital_signature": self.digital_signature
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> "AttestationRecord":
        return cls(
            id=data["id"],
            resource_id=data["resource_id"],
            resource_type=data["resource_type"],
            status=data["status"],
            level=data["level"],
            requested_by=data["requested_by"],
            requested_at=datetime.fromisoformat(data["requested_at"]),
            attested_by=data.get("attested_by"),
            attested_at=datetime.fromisoformat(data["attested_at"]) if data.get("attested_at") else None,
            credentials=data.get("credentials"),
            comments=data.get("comments"),
            conditions=data.get("conditions"),
            expiry_date=datetime.fromisoformat(data["expiry_date"]) if data.get("expiry_date") else None,
            digital_signature=data.get("digital_signature")
        )


class AttestationStore:
    """Durable storage for human attestations"""
    
    def __init__(self, storage_path: Path = Path("./data/attestations")):
        self.storage_path = storage_path
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self._index = self.storage_path / ".index.json"
        self._load_index()
    
    def _load_index(self):
        """Load or create index of attestations"""
        if self._index.exists():
            with open(self._index) as f:
                self.index = json.load(f)
        else:
            self.index = {}
    
    def _save_index(self):
        """Save index"""
        with open(self._index, 'w') as f:
            json.dump(self.index, f)
    
    def create_request(self, resource_id: str, resource_type: str,
                       requested_by: str, level: str = "professional") -> AttestationRecord:
        """Create an attestation request"""
        record = AttestationRecord(
            id=f"att_{uuid.uuid4().hex[:8]}",
            resource_id=resource_id,
            resource_type=resource_type,
            status="pending",
            level=level,
            requested_by=requested_by,
            requested_at=datetime.now(timezone.utc)
        )
        self._save(record)
        return record
    
    def approve(self, attestation_id: str, attested_by: str,
                credentials: str = None, comments: str = None,
                conditions: str = None, expiry_years: int = 1) -> Optional[AttestationRecord]:
        """Approve an attestation"""
        record = self._load_by_id(attestation_id)
        if not record:
            return None
        
        record.status = "approved"
        record.attested_by = attested_by
        record.attested_at = datetime.now(timezone.utc)
        record.credentials = credentials
        record.comments = comments
        record.conditions = conditions
        record.expiry_date = datetime.now(timezone.utc).replace(year=datetime.now().year + expiry_years)
        
        # Generate digital signature placeholder
        record.digital_signature = f"sig_{uuid.uuid4().hex[:16]}"
        
        self._save(record)
        return record
    
    def reject(self, attestation_id: str, attested_by: str, reason: str) -> Optional[AttestationRecord]:
        """Reject an attestation"""
        record = self._load_by_id(attestation_id)
        if not record:
            return None
        
        record.status = "rejected"
        record.attested_by = attested_by
        record.attested_at = datetime.now(timezone.utc)
        record.comments = reason
        
        self._save(record)
        return record
    
    def get_status(self, resource_id: str) -> Optional[AttestationRecord]:
        """Get attestation status for a resource"""
        if resource_id not in self.index:
            return None
        return self._load_by_id(self.index[resource_id])
    
    def list_pending(self) -> List[AttestationRecord]:
        """List all pending attestations"""
        pending = []
        for att_id in self.index.values():
            record = self._load_by_id(att_id)
            if record and record.status == "pending":
                pending.append(record)
        return pending
    
    def _save(self, record: AttestationRecord):
        """Save attestation record"""
        file_path = self.storage_path / f"{record.id}.json"
        with open(file_path, 'w') as f:
            json.dump(record.to_dict(), f, indent=2)
        self.index[record.resource_id] = record.id
        self._save_index()
    
    def _load_by_id(self, attestation_id: str) -> Optional[AttestationRecord]:
        """Load attestation by ID"""
        file_path = self.storage_path / f"{attestation_id}.json"
        if not file_path.exists():
            return None
        with open(file_path) as f:
            data = json.load(f)
        return AttestationRecord.from_dict(data)
