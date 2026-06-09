"""Bill of Materials generation for PV systems"""

from pathlib import Path
import json
import uuid
from typing import Dict, Any


class BOMGenerator:
    """Generates Bill of Materials for PV systems"""
    
    def __init__(self, output_dir: Path = Path("./data/designs")):
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def generate(self, capacity_mw: float, module_model: str = "JKM565N-72HL4-V") -> Dict[str, Any]:
        """Generate Bill of Materials"""
        modules_needed = int(capacity_mw * 1000 / 0.565)
        
        bom_data = {
            "modules": {module_model: modules_needed},
            "inverters": {"SUN2000-200KTL-H2": modules_needed // 20 // 10},
            "racking_kg": modules_needed * 15,
            "dc_cable_meters": modules_needed * 2.5,
            "ac_cable_meters": capacity_mw * 200,
            "combiner_boxes": modules_needed // 200
        }
        
        json_path = self.output_dir / f"bom_{uuid.uuid4().hex[:8]}.json"
        csv_path = self.output_dir / f"bom_{uuid.uuid4().hex[:8]}.csv"
        
        with open(json_path, 'w') as f:
            json.dump(bom_data, f, indent=2)
        
        csv_path.write_text("Item,Quantity,Unit\n"
                          f"Modules,{modules_needed},pcs\n"
                          f"Inverters,{modules_needed // 20 // 10},pcs\n"
                          f"Racking,{bom_data['racking_kg']},kg\n"
                          f"DC Cable,{bom_data['dc_cable_meters']},m\n"
                          f"AC Cable,{bom_data['ac_cable_meters']},m")
        
        return {
            "json_path": json_path,
            "csv_path": csv_path,
            "bom_data": bom_data
        }
