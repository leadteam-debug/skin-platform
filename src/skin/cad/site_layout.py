"""Site layout generation for PV systems"""

from pathlib import Path
import uuid
from typing import Dict, Any, List, Tuple


class SiteLayoutGenerator:
    """Generates site layout drawings for PV systems"""
    
    def __init__(self, output_dir: Path = Path("./data/designs")):
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def generate(self, capacity_mw: float, site_area_hectares: float = 100) -> Dict[str, Any]:
        """Generate site layout"""
        modules_needed = int(capacity_mw * 1000 / 0.565)
        
        # Calculate layout dimensions
        modules_per_row = int((modules_needed ** 0.5))
        rows = (modules_needed + modules_per_row - 1) // modules_per_row
        spacing = 3.5
        
        site_width = modules_per_row * 2.2
        site_height = rows * spacing
        
        # Create DXF output
        dxf_path = self.output_dir / f"site_layout_{uuid.uuid4().hex[:8]}.dxf"
        pdf_path = self.output_dir / f"site_layout_{uuid.uuid4().hex[:8]}.pdf"
        
        dxf_path.write_text(f"Site layout: {modules_needed} modules, {rows} rows, {modules_per_row} columns")
        pdf_path.write_text(f"PDF preview of {dxf_path.name}")
        
        return {
            "dxf_path": dxf_path,
            "pdf_path": pdf_path,
            "total_modules": modules_needed,
            "rows": rows,
            "columns": modules_per_row,
            "site_width_m": site_width,
            "site_height_m": site_height,
            "land_area_hectares": site_width * site_height / 10000
        }
