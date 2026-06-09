"""Project entity - top-level container"""

from enum import Enum
from typing import Optional, List
from datetime import datetime
from pydantic import Field

from .base import SKINBaseModel, WithProvenance, WithAudit, WithAttestation


class ProjectPhase(str, Enum):
    DISCOVERY = "discovery"
    DEVELOPMENT = "development"
    CONSTRUCTION = "construction"
    OPERATION = "operation"
    DECOMMISSIONING = "decommissioning"


class ProjectStatus(str, Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    ON_HOLD = "on_hold"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    ARCHIVED = "archived"


class Project(SKINBaseModel, WithProvenance, WithAudit, WithAttestation):
    """Top-level project entity"""
    
    name: str
    description: Optional[str] = None
    phase: ProjectPhase = ProjectPhase.DISCOVERY
    status: ProjectStatus = ProjectStatus.DRAFT
    
    current_assumption_bundle_id: Optional[str] = None
    current_design_artifact_id: Optional[str] = None
    
    start_date: Optional[datetime] = None
    expected_completion_date: Optional[datetime] = None
    actual_completion_date: Optional[datetime] = None
    
    budget_usd: Optional[float] = None
    actual_cost_usd: Optional[float] = None
    
    owner: str
    developer: Optional[str] = None
    epc_contractor: Optional[str] = None
    lender: Optional[str] = None
    
    tags: List[str] = Field(default_factory=list)
    
    @property
    def is_bankable(self) -> bool:
        """Check if project meets bankable standards"""
        return (
            self.attestation_status == "approved" and
            self.current_assumption_bundle_id is not None
        )
