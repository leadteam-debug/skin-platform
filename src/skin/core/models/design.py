"""
Design artifacts data models for CAD generation.
"""

from datetime import datetime
from typing import List, Dict, Optional, Any
from enum import Enum
from dataclasses import dataclass, field
from pydantic import BaseModel


class DesignType(str, Enum):
    SITE_LAYOUT = "site_layout"
    STRINGING_DIAGRAM = "stringing_diagram"
    SINGLE_LINE_DIAGRAM = "single_line_diagram"
    COMPLETE_SET = "complete_set"


class CADFormat(str, Enum):
    DXF = "dxf"
    DWG = "dwg"
    PDF = "pdf"
    JSON = "json"
    CSV = "csv"


@dataclass
class ModulePosition:
    x: float
    y: float
    row: int
    col: int
    module_id: Optional[str] = None


@dataclass
class StringGroup:
    string_id: str
    module_positions: List[ModulePosition]
    inverter_id: str
    total_modules: int
    estimated_dc_power_kw: float


@dataclass
class ModuleLayout:
    total_modules: int
    total_strings: int
    module_positions: List[ModulePosition]
    strings: List[StringGroup]
    land_area_hectares: float
    ground_coverage_ratio: float
    spacing_ns_meters: float
    spacing_ew_meters: float


@dataclass
class CombinerBox:
    box_id: str
    string_ids: List[str]
    location_x: float
    location_y: float
    dc_rating_kw: float


@dataclass
class InverterStation:
    inverter_id: str
    combiner_boxes: List[CombinerBox]
    location_x: float
    location_y: float
    dc_rating_kw: float
    ac_rating_kw: float


@dataclass
class SingleLineDiagram:
    inverter_count: int
    combiner_boxes: List[CombinerBox]
    string_connections: List[Dict]
    transformer_specs: Dict[str, Any]
    mv_switchgear_count: int = 1
    hv_transformer: Optional[Dict] = None


@dataclass
class BillOfMaterials:
    modules: Dict[str, int]
    inverters: Dict[str, int]
    racking_kg: float
    dc_cable_meters: float
    ac_cable_meters: float
    combiner_boxes: int
    
    @property
    def total_modules_count(self) -> int:
        return sum(self.modules.values())
    
    @property
    def total_inverter_count(self) -> int:
        return sum(self.inverters.values())


@dataclass
class DesignArtifact:
    id: str
    created_by: str
    project_id: str
    assumption_bundle_id: str
    name: str
    design_type: DesignType
    created_by_agent: str = "SOLARA"
    created_at: datetime = field(default_factory=datetime.now)
    module_layout: Optional[ModuleLayout] = None
    single_line_diagram: Optional[SingleLineDiagram] = None
    bill_of_materials: Optional[BillOfMaterials] = None
    cad_files: Dict[str, str] = field(default_factory=dict)
    generation_params: Dict[str, Any] = field(default_factory=dict)
