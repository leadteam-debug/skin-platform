"""Automatic schema consistency tests."""
import pytest
import yaml
from pathlib import Path

@pytest.fixture
def master_schema():
    with open("schema/platform.yaml") as f:
        return yaml.safe_load(f)

def test_site_assumptions_matches_master(master_schema):
    from assumptions.schema import SiteAssumptions
    
    expected = set(master_schema["models"]["Site"]["fields"].keys())
    actual = set(SiteAssumptions.model_fields.keys())
    
    assert actual == expected, f"Site mismatch: +{actual - expected} -{expected - actual}"

def test_technology_assumptions_matches_master(master_schema):
    from assumptions.schema import TechnologyAssumptions
    
    expected = set(master_schema["models"]["Technology"]["fields"].keys())
    actual = set(TechnologyAssumptions.model_fields.keys())
    
    assert actual == expected, f"Technology mismatch: +{actual - expected} -{expected - actual}"

def test_weather_record_matches_master():
    from weather.schemas import WeatherRecord
    
    required_fields = {"timestamp", "ghi", "dni", "dhi", "temp_air", "wind_speed", "quality"}
    actual = set(WeatherRecord.model_fields.keys())
    
    assert required_fields.issubset(actual), f"Missing fields: {required_fields - actual}"

def test_roundtrip_bundle_serialization():
    from assumptions.schema import AssumptionBundle, SiteAssumptions, TechnologyAssumptions, LossAssumptions, WeatherAssumptions
    from datetime import datetime
    
    bundle = AssumptionBundle(
        bundle_id="test",
        version=1,
        created_at=datetime.now(),
        site=SiteAssumptions(name="Test", latitude=0, longitude=0, timezone="UTC"),
        technology=TechnologyAssumptions(module_tilt=20, capacity_dc_mw=10),
        losses=LossAssumptions(),
        weather=WeatherAssumptions()
    )
    
    data = bundle.model_dump()
    bundle2 = AssumptionBundle(**data)
    
    assert bundle2.bundle_id == "test"
    assert bundle2.technology.capacity_dc_mw == 10

def test_weather_provenance_in_bundle():
    from assumptions.schema import AssumptionBundle, SiteAssumptions, TechnologyAssumptions, LossAssumptions, WeatherAssumptions
    from weather.schemas import WeatherProvenance, ValidationStatus, SourceName
    from datetime import datetime
    
    # Create bundle with weather_provenance
    bundle = AssumptionBundle(
        bundle_id="test_with_weather",
        version=1,
        created_at=datetime.now(),
        site=SiteAssumptions(name="Test", latitude=0, longitude=0, timezone="UTC"),
        technology=TechnologyAssumptions(module_tilt=20, capacity_dc_mw=10),
        losses=LossAssumptions(),
        weather=WeatherAssumptions()
    )
    
    # Add weather provenance
    wp = WeatherProvenance(
        validation_status=ValidationStatus.CONFIDENT,
        consensus_confidence=0.95,
        sources_used=[SourceName.PVGIS, SourceName.NSRDB]
    )
    
    bundle.weather_provenance = wp
    
    # Serialize and deserialize
    data = bundle.model_dump()
    bundle2 = AssumptionBundle(**data)
    
    assert bundle2.weather_provenance is not None
    assert bundle2.weather_provenance.consensus_confidence == 0.95
    assert bundle2.weather_provenance.validation_status == ValidationStatus.CONFIDENT

def test_assumption_bundle_has_all_master_fields(master_schema):
    from assumptions.schema import AssumptionBundle
    
    expected = set(master_schema["models"]["AssumptionBundle"]["fields"].keys())
    actual = set(AssumptionBundle.model_fields.keys())
    
    # All master fields should be present
    missing = expected - actual
    assert not missing, f"Missing fields in AssumptionBundle: {missing}"
    
    # Extra fields are allowed (code can have more than master)
    extra = actual - expected
    if extra:
        print(f"Note: Extra fields in code (not in master): {extra}")
