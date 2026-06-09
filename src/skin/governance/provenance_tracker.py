import hashlib
import json
from datetime import datetime, timezone
from typing import Optional, Dict, Any, List
from uuid import uuid4
from dataclasses import dataclass, field


@dataclass
class ProvenanceRecord:
    id: str
    timestamp: datetime
    source: str
    source_endpoint: Optional[str]
    source_version: Optional[str]
    user_id: str
    user_tier: str
    query: str
    response_hash: str
    confidence_score: float
    processing_time_ms: float
    yamupata_query_id: Optional[str] = None
    citations: List[Dict[str, str]] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "timestamp": self.timestamp.isoformat(),
            "source": self.source,
            "source_endpoint": self.source_endpoint,
            "user_id": self.user_id,
            "user_tier": self.user_tier,
            "query": self.query,
            "response_hash": self.response_hash,
            "confidence_score": self.confidence_score,
        }


class ProvenanceTracker:
    def __init__(self):
        self._records: List[ProvenanceRecord] = []
    
    def create_record(self, source: str, user_id: str, user_tier: str, 
                      query: str, response_data: Dict, confidence: float = 1.0,
                      source_endpoint: str = None, yamupata_query_id: str = None) -> ProvenanceRecord:
        
        response_hash = hashlib.sha256(
            json.dumps(response_data, sort_keys=True, default=str).encode()
        ).hexdigest()
        
        record = ProvenanceRecord(
            id=str(uuid4()),
            timestamp=datetime.now(timezone.utc),
            source=source,
            source_endpoint=source_endpoint,
            source_version="1.0.0",
            user_id=user_id,
            user_tier=user_tier,
            query=query,
            response_hash=response_hash,
            confidence_score=confidence,
            processing_time_ms=0,
            yamupata_query_id=yamupata_query_id,
        )
        
        self._records.append(record)
        return record
    
    def get_record(self, record_id: str) -> Optional[ProvenanceRecord]:
        for record in self._records:
            if record.id == record_id:
                return record
        return None
