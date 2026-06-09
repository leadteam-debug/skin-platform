"""
Risk store for project risk registers.
"""

from pathlib import Path
from typing import List, Dict, Optional
import json
import uuid


class RiskStore:
    """Store for project risk registers."""
    
    def __init__(self, storage_path: Path = Path("./data/risks")):
        self.storage_path = storage_path
        self.storage_path.mkdir(parents=True, exist_ok=True)
    
    def save(self, project_id: str, risk_register: Dict) -> str:
        """Save risk register for a project."""
        file_path = self.storage_path / f"{project_id}.json"
        with open(file_path, 'w') as f:
            json.dump(risk_register, f, indent=2)
        return str(file_path)
    
    def load(self, project_id: str) -> Optional[Dict]:
        """Load risk register."""
        file_path = self.storage_path / f"{project_id}.json"
        if not file_path.exists():
            return None
        with open(file_path) as f:
            return json.load(f)
