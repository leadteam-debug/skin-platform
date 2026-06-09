"""
Report store for generated reports.
"""

from pathlib import Path
from typing import List, Dict, Optional
import json
import uuid


class ReportStore:
    """Store for generated reports."""
    
    def __init__(self, storage_path: Path = Path("./data/reports")):
        self.storage_path = storage_path
        self.storage_path.mkdir(parents=True, exist_ok=True)
    
    def save(self, project_id: str, report_type: str, content: Dict) -> str:
        """Save a report."""
        report_id = f"{project_id}_{report_type}_{uuid.uuid4().hex[:8]}"
        file_path = self.storage_path / f"{report_id}.json"
        with open(file_path, 'w') as f:
            json.dump(content, f, indent=2)
        return str(file_path)
    
    def list_for_project(self, project_id: str) -> List[Dict]:
        """List all reports for a project."""
        reports = []
        for file_path in self.storage_path.glob(f"{project_id}_*.json"):
            with open(file_path) as f:
                reports.append(json.load(f))
        return reports
