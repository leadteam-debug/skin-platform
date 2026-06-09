"""End-to-end test: Assumptions → Resolution → Simulation"""
import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from assumptions.schema import AssumptionBundle, SiteAssumptions, TechnologyAssumptions, LossAssumptions, WeatherAssumptions, ModuleType, InverterType, MountingType, WeatherSource, TemperatureModel
from assumptions.store import AssumptionStore
from assumptions.validator import AssumptionValidator, AssumptionDiff
from technical.resolution.pvlib_profile import PVLibProfile
from technical.simulation.pv_engine_v2 import PVSimulatorV2
from technical.schemas.weather_input import WeatherInput
import pandas as pd
import numpy as np

class TestAssumptionsToSimulation:
    
    @pytest.fixture
    def sample_bundle(self):
        return AssumptionBundle(
            bundle_id="test_burkina_50mw",
            version=1,
            created_by="pytest",
            description="Initial test bundle",
            site=SiteAssumptions(
                name="Burkina Faso Test",
                latitude=12.3714,
                longitude=-1.5197,
                elevation=300,
                timezone="Africa/Ouagadougou",
                albedo=0.25
            ),
            technology=TechnologyAssumptions(
                module_type=ModuleType.MONO_SI,
                module_tilt=25,
                module_azimuth=180,
                capacity_dc_mw=50.0,
                inverter_type=InverterType.CENTRAL,
                inverter_efficiency=0.98,
                mounting_type=MountingType.FIXED_TILT,
                temperature_model=TemperatureModel.SAPM
            ),
            losses=LossAssumptions(
                soiling=0.02,
                shading=0.03,
                snow=0.0,
                mismatch=0.02,
                wiring=0.02,
                availability=0.97,
                degradation_annual=0.005
            ),
            weather=WeatherAssumptions(
                source=WeatherSource.TMY,
                year=2020,
                use_clearsky=False
            )
        )
    
    @pytest.fixture
    def sample_weather(self):
        hours = pd.date_range('2025-01-01', '2025-01-07 23:00', freq='h')
        return WeatherInput(
            timestamp=hours,
            ghi=[max(0, 800 * np.sin(np.pi * (h.hour - 6) / 12)) for h in hours],
            dhi=[max(0, 200 * np.sin(np.pi * (h.hour - 6) / 12)) for h in hours],
            dni=[max(0, 600 * np.sin(np.pi * (h.hour - 6) / 12)) for h in hours],
            temp_air=[30 for _ in hours],
            wind_speed=[3 for _ in hours],
            source="synthetic",
            latitude=12.3714,
            longitude=-1.5197
        )
    
    def test_1_assumption_validation(self, sample_bundle):
        is_valid, errors = AssumptionValidator.validate(sample_bundle)
        assert is_valid, f"Validation failed: {errors}"
        print("✅ Assumption validation passed")
    
    def test_2_assumption_versioning(self, sample_bundle):
        import tempfile
        import shutil
        
        temp_dir = tempfile.mkdtemp()
        store = AssumptionStore(storage_dir=Path(temp_dir))
        
        try:
            # Save first version
            v1 = store.create_new_version(sample_bundle, "Initial")
            assert v1.version == 1, f"Expected version 1, got {v1.version}"
            assert v1.technology.module_tilt == 25
            
            # Create modified bundle for version 2
            v2_bundle = sample_bundle.model_copy(deep=True)
            v2_bundle.technology.module_tilt = 30
            v2_bundle.version = 2
            
            # Save version 2
            v2 = store.create_new_version(v2_bundle, "Increased tilt")
            assert v2.version == 2, f"Expected version 2, got {v2.version}"
            assert v2.technology.module_tilt == 30, "Version 2 should have tilt=30"
            
            # Load version 1 back and verify it's unchanged
            loaded_v1 = store.load("test_burkina_50mw", version=1)
            assert loaded_v1.technology.module_tilt == 25, "Version 1 should still have tilt=25"
            
            # Verify the two versions are different
            assert v1.technology.module_tilt != v2.technology.module_tilt, "Versions should have different tilt values"
            
            # Test diff functionality
            diff = AssumptionDiff.diff(v1, v2)
            assert diff["changed_fields"] is not None, "Diff should have changed_fields"
            # Check that the diff mentions the tilt change (any format)
            diff_str = str(diff)
            has_tilt_change = any("tilt" in field or "30" in field for field in diff["changed_fields"])
            assert has_tilt_change, f"Tilt change not in diff: {diff}"
            
            print(f"✅ Assumption versioning passed - Diff: {diff}")
        finally:
            shutil.rmtree(temp_dir)
    
    def test_3_technology_resolution(self, sample_bundle):
        profile = PVLibProfile(sample_bundle)
        params = profile.to_dict()
        
        assert "module_type" in params
        assert params["sapm_a"] is not None
        assert params["capacity_mw_dc"] == 50.0
        assert params["bundle_id"] == "test_burkina_50mw"
        
        print(f"✅ Resolution: {params['module_type']} → SAPM params (a={params['sapm_a']:.3f})")
    
    def test_4_simulation_with_resolved_profile(self, sample_bundle, sample_weather):
        profile = PVLibProfile(sample_bundle)
        simulator = PVSimulatorV2()
        
        results = simulator.simulate(sample_weather, profile)
        
        assert results['ac_power_kw'].min() >= 0, "Negative power"
        assert results['ac_power_kw'].max() > 0, "No power generated"
        assert results['losses_pct'].mean() > 5, "Losses should be >5%"
        
        print(f"✅ Simulation: Peak power = {results['ac_power_kw'].max():.0f} kW")
    
    def test_5_version_immutability(self, sample_bundle):
        import tempfile
        import shutil
        
        temp_dir = tempfile.mkdtemp()
        store = AssumptionStore(storage_dir=Path(temp_dir))
        
        try:
            saved = store.create_new_version(sample_bundle, "Test")
            original_latitude = saved.site.latitude
            
            # Attempt to modify the loaded object (should not affect stored version)
            saved.site.latitude = 99.9
            
            # Reload from store - should be original
            reloaded = store.load(sample_bundle.bundle_id, version=1)
            assert reloaded.site.latitude == original_latitude, f"Store mutated! Expected {original_latitude}, got {reloaded.site.latitude}"
            
            print("✅ Immutability verified")
        finally:
            shutil.rmtree(temp_dir)

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
