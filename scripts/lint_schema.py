#!/usr/bin/env python3
"""Check for schema drift between modules."""
import sys
from pathlib import Path

def check_field_exists(module, class_name, field_name):
    """Check if field exists in a Pydantic model."""
    # Implementation
    pass

def main():
    errors = []
    
    # Check TechnologyAssumptions fields
    from assumptions.schema import TechnologyAssumptions
    
    allowed_fields = {'module_type', 'module_tilt', 'module_azimuth', 
                      'capacity_dc_mw', 'inverter_type', 'inverter_efficiency',
                      'mounting_type', 'temperature_model'}
    
    actual_fields = set(TechnologyAssumptions.model_fields.keys())
    
    extra = actual_fields - allowed_fields
    if extra:
        errors.append(f"❌ Extra fields in TechnologyAssumptions: {extra}")
    
    missing = allowed_fields - actual_fields
    if missing:
        errors.append(f"❌ Missing fields in TechnologyAssumptions: {missing}")
    
    if errors:
        print("\n".join(errors))
        sys.exit(1)
    else:
        print("✅ Schema lint passed")

if __name__ == "__main__":
    main()
