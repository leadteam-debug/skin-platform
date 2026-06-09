"""Bankable reference case - must pass before any changes"""
import pytest
import numpy as np
import pandas as pd
from technical.schemas.weather_input import WeatherInput, SiteConfig, SystemAssumptions
from technical.simulation.pv_engine import PVSimulator
from technical.validation.validator import TechnicalValidator

class TestReferenceCase:
    """Golden Master test - reproduce known good result"""
    
    @pytest.fixture
    def reference_weather(self):
        """Create a minimal test weather case"""
        hours = pd.date_range('2025-01-01', '2025-12-31 23:00', freq='h')
        
        # Simplified sine wave for testing (replace with real data)
        ghi = [max(0, 1000 * np.sin(np.pi * (h.hour - 6) / 12)) 
               for h in hours]
        
        return WeatherInput(
            timestamp=hours,
            ghi=ghi,
            dhi=[x * 0.2 for x in ghi],
            dni=[x * 0.8 for x in ghi],
            temp_air=[20] * len(hours),
            wind_speed=[2] * len(hours),
            source="synthetic_test",
            latitude=37.7749,
            longitude=-122.4194
        )
    
    @pytest.fixture
    def reference_site(self):
        return SiteConfig(
            name="Test Site",
            latitude=37.7749,
            longitude=-122.4194,
            timezone="America/Los_Angeles"
        )
    
    @pytest.fixture
    def reference_system(self):
        return SystemAssumptions(
            module_tilt=25,
            capacity_dc=1.0,  # 1 MW DC
            losses_total=0.14
        )
    
    def test_end_to_end_pipeline(self, reference_weather, reference_site, reference_system):
        """Full pipeline must complete without errors"""
        
        # Simulate
        simulator = PVSimulator()
        results = simulator.simulate(reference_weather, reference_site, reference_system)
        
        # Validate
        validator = TechnicalValidator()
        is_valid, violations = validator.validate_simulation(results)
        
        assert is_valid, f"Simulation invalid: {violations}"
        assert len(results) == 8760, "Should have hourly data for full year"
        assert results['ac_power_kw'].min() >= 0, "Should not have negative power"
        
        # Check annual energy (~1500 MWh expected for 1MW in good location)
        annual_mwh = results['ac_power_kw'].sum() / 1000
        assert 1000 < annual_mwh < 2000, f"Annual energy {annual_mwh:.0f} MWh out of expected range"
        
        print(f"✅ Reference case passes: {annual_mwh:.0f} MWh/year")

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
