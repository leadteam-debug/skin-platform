"""Core CAD generation engine - no CAD workspace, just generated artifacts"""

from pathlib import Path
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
import uuid

from src.skin.core.models.design import DesignArtifact, ModuleLayout, BillOfMaterials, DesignType
from src.skin.core.models.assumption import AssumptionBundle


class CADGenerationResult:
    def __init__(self, design_artifact, generated_files, processing_time_ms, trace_id, source_assumption_bundle_id):
        self.design_artifact = design_artifact
        self.generated_files = generated_files
        self.processing_time_ms = processing_time_ms
        self.trace_id = trace_id
        self.source_assumption_bundle_id = source_assumption_bundle_id


class CADGenerator:
    def __init__(self, output_dir: Path = Path("./data/designs")):
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def generate_from_bundle(self, bundle: AssumptionBundle, user_id: str = "system") -> CADGenerationResult:
        trace_id = f"cad_trace_{uuid.uuid4().hex[:12]}"
        start_time = datetime.now()
        
        from .site_layout import SiteLayoutGenerator
        from .stringing import StringingDiagramGenerator
        from .sld import SLDGenerator
        from .bom import BOMGenerator
        
        capacity_mw = bundle.technical.capacity_mw
        
        # Generate site layout
        site_gen = SiteLayoutGenerator(self.output_dir)
        layout = site_gen.generate(capacity_mw)
        
        # Generate stringing diagram
        stringing_gen = StringingDiagramGenerator(self.output_dir)
        stringing = stringing_gen.generate(int(capacity_mw * 1000 / 0.565))
        
        # Generate SLD
        sld_gen = SLDGenerator(self.output_dir)
        sld = sld_gen.generate(capacity_mw)
        
        # Generate BOM
        bom_gen = BOMGenerator(self.output_dir)
        bom = bom_gen.generate(capacity_mw)
        
        design_artifact = DesignArtifact(
            id=f"design_{uuid.uuid4().hex[:8]}",
            created_by=user_id,
            project_id=bundle.project_id or "unknown",
            assumption_bundle_id=bundle.bundle_id,
            name=f"Design from {bundle.name} v{bundle.version}",
            design_type=DesignType.COMPLETE_SET,
            created_by_agent="SOLARA",
            generation_params={"trace_id": trace_id}
        )
        
        generated_files = {
            "dxf": layout["dxf_path"],
            "pdf": layout["pdf_path"],
            "stringing_dxf": stringing["dxf_path"],
            "sld_pdf": sld["pdf_path"],
            "bom_json": bom["json_path"],
            "bom_csv": bom["csv_path"]
        }
        
        processing_time_ms = (datetime.now() - start_time).total_seconds() * 1000
        
        return CADGenerationResult(
            design_artifact=design_artifact,
            generated_files=generated_files,
            processing_time_ms=processing_time_ms,
            trace_id=trace_id,
            source_assumption_bundle_id=bundle.bundle_id
        )
