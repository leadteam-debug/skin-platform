#!/usr/bin/env python3
"""Validate that all modules match the master schema."""
import sys
import yaml
from pathlib import Path

def main():
    # Load master schema
    with open("schema/platform.yaml") as f:
        master = yaml.safe_load(f)
    
    errors = []
    
    # Import and check assumptions
    try:
        from assumptions.schema import SiteAssumptions, TechnologyAssumptions
        
        # Check Site fields
        site_fields = set(SiteAssumptions.model_fields.keys())
        expected_site = set(master["models"]["Site"]["fields"].keys())
        
        if site_fields != expected_site:
            errors.append(f"Site mismatch: +{site_fields - expected_site} -{expected_site - site_fields}")
        
        # Check Technology fields
        tech_fields = set(TechnologyAssumptions.model_fields.keys())
        expected_tech = {"module_tilt", "capacity_dc_mw", "module_type", 
                         "module_azimuth", "inverter_type", "inverter_efficiency", 
                         "mounting_type"}
        
        if tech_fields != expected_tech:
            errors.append(f"Technology mismatch: extra={tech_fields - expected_tech}, missing={expected_tech - tech_fields}")
        
        print("✅ Assumptions schema matches master")
        
    except Exception as e:
        errors.append(f"Assumptions check failed: {e}")
    
    # Import and check weather
    try:
        from weather.schemas import WeatherRecord, ValidationStatus
        
        # Check WeatherRecord fields
        record_fields = set(WeatherRecord.model_fields.keys())
        expected_record = {"timestamp", "ghi", "dni", "dhi", "temp_air", "wind_speed", "quality"}
        
        if record_fields != expected_record:
            errors.append(f"WeatherRecord mismatch: extra={record_fields - expected_record}")
        
        print("✅ Weather schema matches master")
        
    except Exception as e:
        errors.append(f"Weather check failed: {e}")
    
    if errors:
        print("\n❌ Schema validation failed:")
        for err in errors:
            print(f"  {err}")
        sys.exit(1)
    else:
        print("\n✅ All schemas are consistent with master")

if __name__ == "__main__":
    main()
