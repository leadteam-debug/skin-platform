"""
Versioned assumption bundle storage - extended with full traceability.
"""

import json
from pathlib import Path
from datetime import datetime, timezone
from typing import Optional, List, Dict, Any
import uuid


class BundleStore:
    """
    Extended bundle store with full versioning, audit links, and traceability.
    Every bundle change is recorded and traceable.
    """
    
    def __init__(self, storage_path: Path = Path("./data/bundles"), audit_store=None):
        self.storage_path = storage_path
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self.audit_store = audit_store
    
    def save(self, bundle: Dict, user_id: str = "system", reason: str = None) -> str:
        """Save bundle with audit trail"""
        bundle_id = bundle.get("bundle_id")
        version = bundle.get("version", 1)
        
        # Record before state if updating
        before_state = None
        existing = self._load_raw(bundle_id, version - 1)
        if existing:
            before_state = existing
        
        # Save bundle
        file_path = self.storage_path / f"{bundle_id}_v{version:04d}.json"
        with open(file_path, 'w') as f:
            json.dump(bundle, f, indent=2, default=str)
        
        # Audit the change
        if self.audit_store:
            self.audit_store.record(
                user_id=user_id,
                user_tier="system",
                action="save_bundle",
                resource_type="assumption_bundle",
                resource_id=f"{bundle_id}_v{version}",
                before_state=before_state,
                after_state=bundle,
                reason=reason
            )
        
        return str(file_path)
    
    def load(self, bundle_id: str, version: int = None) -> Optional[Dict]:
        """Load bundle by ID and version"""
        if version is None:
            # Get latest
            versions = list(self.storage_path.glob(f"{bundle_id}_v*.json"))
            if not versions:
                return None
            latest = max(versions, key=lambda x: int(x.stem.split('v')[-1]))
            version = int(latest.stem.split('v')[-1])
        
        file_path = self.storage_path / f"{bundle_id}_v{version:04d}.json"
        if not file_path.exists():
            return None
        
        with open(file_path) as f:
            return json.load(f)
    
    def _load_raw(self, bundle_id: str, version: int) -> Optional[Dict]:
        """Load raw bundle data"""
        if version < 1:
            return None
        file_path = self.storage_path / f"{bundle_id}_v{version:04d}.json"
        if not file_path.exists():
            return None
        with open(file_path) as f:
            return json.load(f)
    
    def get_trace(self, bundle_id: str, version: int) -> Dict:
        """Get full traceability for a bundle"""
        bundle = self.load(bundle_id, version)
        if not bundle:
            return {"error": "Bundle not found"}
        
        # Get audit trail if available
        audit_entries = []
        if self.audit_store:
            audit_entries = self.audit_store.get_audit_trail(f"{bundle_id}_v{version}")
        
        return {
            "bundle": bundle,
            "version": version,
            "parent_version": bundle.get("parent_version_id"),
            "audit_trail": audit_entries,
            "traceable_to": bundle.get("parent_version_id") or "original",
            "provenance": {
                "created_by": bundle.get("created_by"),
                "created_at": bundle.get("created_at"),
                "source": bundle.get("source", "skin")
            }
        }
    
    def list_versions(self, bundle_id: str) -> List[int]:
        """List all versions of a bundle"""
        versions = []
        for path in self.storage_path.glob(f"{bundle_id}_v*.json"):
            version = int(path.stem.split('v')[-1])
            versions.append(version)
        return sorted(versions)
    
    def create_new_version(self, bundle_id: str, updates: Dict, user_id: str) -> Dict:
        """Create a new version of a bundle with lineage"""
        current = self.load(bundle_id)
        if not current:
            # Create new bundle
            new_bundle = {
                "bundle_id": bundle_id,
                "version": 1,
                "created_by": user_id,
                "created_at": datetime.now(timezone.utc).isoformat(),
                "parent_version_id": None,
                **updates
            }
        else:
            # Create next version
            new_bundle = current.copy()
            new_bundle["version"] = current["version"] + 1
            new_bundle["parent_version_id"] = f"{bundle_id}_v{current['version']:04d}"
            new_bundle["updated_at"] = datetime.now(timezone.utc).isoformat()
            new_bundle["updated_by"] = user_id
            new_bundle.update(updates)
        
        self.save(new_bundle, user_id, reason=f"New version created")
        return new_bundle
