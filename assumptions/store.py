"""Persistent storage for versioned assumptions"""
import json
import hashlib
from pathlib import Path
from datetime import datetime
from typing import Optional, List
from assumptions.schema import AssumptionBundle
from assumptions.validator import AssumptionValidator

class AssumptionStore:
    """File-based store with versioning"""
    
    def __init__(self, storage_dir: Path = Path("./assumptions/store")):
        self.storage_dir = storage_dir
        self.storage_dir.mkdir(parents=True, exist_ok=True)
    
    def save(self, bundle: AssumptionBundle) -> str:
        """Save bundle to disk with versioning"""
        is_valid, errors = AssumptionValidator.validate(bundle)
        if not is_valid:
            raise ValueError(f"Invalid assumptions: {errors}")
        
        filename = f"{bundle.bundle_id}_v{bundle.version:04d}.json"
        filepath = self.storage_dir / filename
        
        with open(filepath, 'w') as f:
            json.dump(bundle.model_dump(), f, indent=2, default=str)
        
        return str(filepath)
    
    def load(self, bundle_id: str, version: Optional[int] = None) -> AssumptionBundle:
        """Load specific version or latest"""
        if version is None:
            versions = self.list_versions(bundle_id)
            if not versions:
                raise ValueError(f"No versions found for {bundle_id}")
            version = max(versions)
        
        filename = f"{bundle_id}_v{version:04d}.json"
        filepath = self.storage_dir / filename
        
        if not filepath.exists():
            raise FileNotFoundError(f"Bundle not found: {filename}")
        
        with open(filepath, 'r') as f:
            data = json.load(f)
        
        return AssumptionBundle(**data)
    
    def list_versions(self, bundle_id: str) -> List[int]:
        """List all version numbers for a bundle"""
        versions = []
        for f in self.storage_dir.glob(f"{bundle_id}_v*.json"):
            version_str = f.stem.split('_v')[-1]
            versions.append(int(version_str))
        return sorted(versions)
    
    def create_new_version(self, bundle: AssumptionBundle, change_description: str) -> AssumptionBundle:
        """Create new version (immutable - never edit in place)"""
        # Make a fresh copy to avoid reference issues
        new_bundle = bundle.model_copy(deep=True)
        
        # Set version
        try:
            latest = self.load(bundle.bundle_id)
            new_bundle.version = latest.version + 1
        except (ValueError, FileNotFoundError):
            new_bundle.version = 1
        
        new_bundle.created_at = datetime.now()
        new_bundle.description = change_description
        
        self.save(new_bundle)
        return new_bundle
