"""Single Line Diagram generation for PV systems"""

from pathlib import Path
import uuid
from typing import Dict, Any


class SLDGenerator:
    """Generates single line diagrams for electrical systems"""
    
    def __init__(self, output_dir: Path = Path("./data/designs")):
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def generate(self, capacity_mw: float, inverter_count: int = None) -> Dict[str, Any]:
        """Generate single line diagram"""
        if inverter_count is None:
            inverter_count = int(capacity_mw / 2.5)
        
        pdf_path = self.output_dir / f"sld_{uuid.uuid4().hex[:8]}.pdf"
        pdf_path.write_text(f"Single Line Diagram\nCapacity: {capacity_mw} MW\nInverters: {inverter_count}")
        
        return {
            "pdf_path": pdf_path,
            "inverter_count": inverter_count,
            "transformer_specs": {"voltage": "33kV", "capacity_mva": capacity_mw * 1.1}
        }
