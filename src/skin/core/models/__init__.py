"""SKIN Canonical Data Model - Core entities"""

from .base import (
    SKINBaseModel,
    VersionedModel,
    ImmutableModel,
    WithProvenance,
    WithAudit,
    WithAttestation,
)

from .assumption import (
    AssumptionBundle,
    AssumptionType,
    TechnicalAssumptions,
    FinancialAssumptions,
    LegalAssumptions,
    WeatherAssumptions,
    RiskAssumptions,
)

from .design import (
    DesignArtifact,
    DesignType,
    CADFormat,
    ModuleLayout,
    ModulePosition,
    StringGroup,
    SingleLineDiagram,
    BillOfMaterials,
)

from .project import Project, ProjectPhase, ProjectStatus

__all__ = [
    "SKINBaseModel",
    "VersionedModel",
    "ImmutableModel",
    "WithProvenance",
    "WithAudit",
    "WithAttestation",
    "AssumptionBundle",
    "AssumptionType",
    "TechnicalAssumptions",
    "FinancialAssumptions",
    "LegalAssumptions",
    "WeatherAssumptions",
    "RiskAssumptions",
    "DesignArtifact",
    "DesignType",
    "CADFormat",
    "ModuleLayout",
    "ModulePosition",
    "StringGroup",
    "SingleLineDiagram",
    "BillOfMaterials",
    "Project",
    "ProjectPhase",
    "ProjectStatus",
]
