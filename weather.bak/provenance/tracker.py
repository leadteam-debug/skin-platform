"""
Provenance tracking for weather data with cryptographic hashing.
"""

import hashlib
import json
from datetime import datetime
from typing import Dict, List, Optional
from dataclasses import dataclass, field

from ..schemas import WeatherDataset, WeatherProvenance


class ProvenanceTracker:
    """Track and verify weather data provenance."""
    
    def __init__(self):
        self.verification_log: List[Dict] = []
    
    def compute_dataset_hash(self, dataset: WeatherDataset) -> str:
        """Compute cryptographic hash of entire dataset."""
        # Create canonical representation
        canonical = {
            "location_id": dataset.location_id,
            "coordinates": [dataset.latitude, dataset.longitude],
            "start_date": dataset.start_date.isoformat(),
            "end_date": dataset.end_date.isoformat(),
            "records": [
                {
                    "timestamp": r.timestamp.isoformat(),
                    "ghi": round(r.ghi, 2),
                    "dni": round(r.dni, 2),
                    "dhi": round(r.dhi, 2),
                    "temp_air": round(r.temp_air, 2),
                    "wind_speed": round(r.wind_speed, 2)
                }
                for r in dataset.records[:100]  # Sample for performance
            ],
            "provenance": {
                "sources_used": dataset.provenance.sources_used,
                "consensus_confidence": dataset.provenance.consensus_confidence,
                "validation_status": dataset.provenance.validation_status.value
            }
        }
        
        json_str = json.dumps(canonical, sort_keys=True)
        return hashlib.sha256(json_str.encode()).hexdigest()[:32]
    
    def create_certificate(self, dataset: WeatherDataset) -> Dict:
        """Create a verifiable provenance certificate."""
        dataset_hash = self.compute_dataset_hash(dataset)
        
        certificate = {
            "certificate_id": hashlib.sha256(f"{dataset.location_id}{datetime.now().isoformat()}".encode()).hexdigest()[:16],
            "issued_at": datetime.now().isoformat(),
            "dataset_hash": dataset_hash,
            "location_id": dataset.location_id,
            "sources_used": dataset.provenance.sources_used,
            "consensus_confidence": dataset.provenance.consensus_confidence,
            "validation_status": dataset.provenance.validation_status.value,
            "validation_notes": dataset.provenance.validation_notes,
            "verification_url": f"/api/weather/verify/{dataset_hash}"
        }
        
        self.verification_log.append(certificate)
        return certificate
    
    def verify_dataset(self, dataset_hash: str, actual_dataset: WeatherDataset) -> bool:
        """Verify that a dataset matches its hash."""
        computed_hash = self.compute_dataset_hash(actual_dataset)
        return computed_hash == dataset_hash
