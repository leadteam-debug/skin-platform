"""Stringing diagram generation for PV systems"""

from typing import List, Dict, Any
from pathlib import Path
import uuid

from src.skin.core.models.design import StringGroup


class StringingDiagramGenerator:
    """Generates stringing diagrams for PV systems"""
    
    def __init__(self, output_dir: Path = Path("./data/designs")):
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def generate(self, total_modules: int, modules_per_string: int = 20) -> Dict[str, Any]:
        """Generate stringing diagram"""
        num_strings = total_modules // modules_per_string
        
        string_groups = []
        for i in range(num_strings):
            string_groups.append(StringGroup(
                string_id=f"STR_{i:04d}",
                module_positions=[],
                inverter_id=f"INV_{i // 10:02d}",
                total_modules=modules_per_string,
                estimated_dc_power_kw=modules_per_string * 0.565
            ))
        
        # Create DXF output
        dxf_path = self.output_dir / f"stringing_{uuid.uuid4().hex[:8]}.dxf"
        dxf_path.write_text(f"Stringing diagram: {num_strings} strings, {modules_per_string} modules per string")
        
        return {
            "dxf_path": dxf_path,
            "string_groups": string_groups,
            "num_strings": num_strings,
            "modules_per_string": modules_per_string
        }
