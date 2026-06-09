"""Acceptance tests for Phase 1: Master Orchestrator"""
import pytest
import tempfile
from pathlib import Path
from datetime import datetime

from technical.master_orchestrator import SKINMasterOrchestrator, ScenarioStatus
from assumptions.store import AssumptionStore
from assumptions.schema import AssumptionBundle, SiteAssumptions, TechnologyAssumptions, LossAssumptions, WeatherAssumptions, ModuleType, InverterType, MountingType, WeatherSource, TemperatureModel


class TestPhase1Acceptance:
    """Acceptance criteria for Phase 1: Master Orchestrator"""
    
    @pytest.fixture
    def test_bundle(self):
        """Create a test assumption bundle"""
        return AssumptionBundle(
            bundle_id="acceptance_test",
            version=1,
            created_by="pytest",
            description="Acceptance test bundle",
            site=SiteAssumptions(
                name="Test Site",
                latitude=40.0,
                longitude=-100.0,
                elevation=300,
                timezone="America/Chicago",
                albedo=0.25
            ),
            technology=TechnologyAssumptions(
                module_type=ModuleType.MONO_SI,
                module_tilt=25,
                module_azimuth=180,
                capacity_dc_mw=10.0,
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
    def test_weather_file(self):
        """Create a minimal test weather file"""
        import pandas as pd
        import numpy as np
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            hours = pd.date_range('2025-01-01', periods=24, freq='h')
            df = pd.DataFrame({
                'Timestamp': hours,
                'GHI': [max(0, 800 * np.sin(np.pi * (h.hour - 6) / 12)) for h in hours],
                'DHI': [max(0, 200 * np.sin(np.pi * (h.hour - 6) / 12)) for h in hours],
                'DNI': [max(0, 600 * np.sin(np.pi * (h.hour - 6) / 12)) for h in hours],
                'Temp': [25] * 24,
                'WindSpeed': [3] * 24
            })
            df.to_csv(f.name, index=False)
            return Path(f.name)
    
    def test_1_single_scenario_succeeds(self, test_bundle, test_weather_file, tmp_path):
        """AC1: Single-scenario run succeeds with valid inputs"""
        store = AssumptionStore(storage_dir=tmp_path)
        saved = store.create_new_version(test_bundle, "Test")
        
        orchestrator = SKINMasterOrchestrator(store_dir=tmp_path)
        result = orchestrator.run_scenario(
            saved.bundle_id, 
            saved.version, 
            test_weather_file
        )
        
        assert result.status in [ScenarioStatus.SUCCESS, ScenarioStatus.PARTIAL]
        assert result.annual_energy_mwh > 0
        assert result.run_id is not None
        print(f"✅ Single scenario produced {result.annual_energy_mwh:.0f} MWh")
    
    def test_2_invalid_bundle_fails_cleanly(self, test_weather_file):
        """AC2: Invalid bundle/version fails cleanly"""
        orchestrator = SKINMasterOrchestrator()
        result = orchestrator.run_scenario(
            "non_existent_bundle",
            999,
            test_weather_file
        )
        
        assert result.status == ScenarioStatus.FAILED
        assert len(result.validation_errors) > 0
        print(f"✅ Invalid bundle correctly failed: {result.validation_errors[0][:50]}...")
    
    def test_3_output_includes_metadata(self, test_bundle, test_weather_file, tmp_path):
        """AC3: Output includes scenario metadata and validation status"""
        store = AssumptionStore(storage_dir=tmp_path)
        saved = store.create_new_version(test_bundle, "Test")
        
        orchestrator = SKINMasterOrchestrator(store_dir=tmp_path)
        result = orchestrator.run_scenario(
            saved.bundle_id,
            saved.version,
            test_weather_file
        )
        
        output = result.to_dict()
        assert 'scenario_id' in output
        assert 'bundle_id' in output
        assert 'bundle_version' in output
        assert 'run_id' in output
        assert 'status' in output
        assert 'annual_energy_mwh' in output
        assert 'validation_passed' in output
        print("✅ Output includes all required metadata")
    
    def test_4_reproducible_outputs(self, test_bundle, test_weather_file, tmp_path):
        """AC4: Scenario output is reproducible from the same inputs"""
        store = AssumptionStore(storage_dir=tmp_path)
        saved = store.create_new_version(test_bundle, "Test")
        
        orchestrator = SKINMasterOrchestrator(store_dir=tmp_path)
        result1 = orchestrator.run_scenario(saved.bundle_id, saved.version, test_weather_file)
        result2 = orchestrator.run_scenario(saved.bundle_id, saved.version, test_weather_file)
        
        assert abs(result1.annual_energy_mwh - result2.annual_energy_mwh) < 0.01
        assert abs(result1.capacity_factor_pct - result2.capacity_factor_pct) < 0.01
        print(f"✅ Reproducible: {result1.annual_energy_mwh:.0f} MWh = {result2.annual_energy_mwh:.0f} MWh")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
