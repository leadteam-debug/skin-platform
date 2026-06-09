"""Complete technical pipeline tests - beyond basic reference case"""
import pytest
import pandas as pd
import numpy as np
from technical.schemas.weather_input import WeatherInput, SiteConfig, SystemAssumptions
from technical.normalization.canonical import WeatherNormalizer
from technical.simulation.pv_engine import PVSimulator
from technical.validation.validator import TechnicalValidator
from technical.bridge.sam_prep import PySAMBundle
from technical.pipeline import run_technical_pipeline

class TestTechnicalPipeline:
    """Comprehensive testing of the entire technical domain"""
    
    @pytest.fixture
    def sample_weather(self):
        """Realistic weather pattern (not just sine wave)"""
        hours = pd.date_range('2025-06-21', '2025-06-28', freq='h')  # One week in June
        # More realistic: clear sky + clouds simulation
        ghi = [
            0, 0, 0, 10, 50, 150, 300, 500, 700, 850, 900, 920,
            900, 850, 700, 500, 300, 150, 50, 10, 0, 0, 0, 0
        ] * 7  # Repeat for 7 days
        # Add some cloud variability
        for i in range(len(ghi)):
            if np.random.random() > 0.8:  # 20% cloud chance
                ghi[i] = ghi[i] * np.random.uniform(0.3, 0.7)
        
        return WeatherInput(
            timestamp=hours[:len(ghi)],
            ghi=ghi,
            dhi=[x * 0.25 for x in ghi],
            dni=[x * 0.75 for x in ghi],
            temp_air=[25 + 10 * np.sin(np.pi * (h.hour - 12) / 12) for h in hours[:len(ghi)]],
            wind_speed=[3 + 2 * np.sin(np.pi * h.hour / 12) for h in hours[:len(ghi)]],
            source="synthetic_cloudy",
            latitude=37.7749,
            longitude=-122.4194
        )
    
    @pytest.fixture
    def sample_site(self):
        return SiteConfig(
            name="San Francisco Test",
            latitude=37.7749,
            longitude=-122.4194,
            altitude=50,
            timezone="America/Los_Angeles",
            albedo=0.25  # Urban environment
        )
    
    @pytest.fixture
    def sample_system(self):
        return SystemAssumptions(
            module_type="mono_si",
            module_tilt=30,
            module_azimuth=180,
            capacity_dc=5.0,  # 5 MW plant
            inverter_efficiency=0.98,
            losses_total=0.12
        )
    
    def test_1_normalization_cleans_data(self, sample_weather):
        """Normalization should handle missing values and clip extremes"""
        # Introduce some bad data
        sample_weather.ghi[10] = -500  # Impossible negative
        sample_weather.ghi[20] = 2000  # Above extraterrestrial
        
        normalizer = WeatherNormalizer(target_freq='h')
        normalized = normalizer.normalize(sample_weather)
        
        # Check clipping worked
        assert min(normalized.ghi) >= 0, "Negative GHI not clipped"
        assert max(normalized.ghi) <= 1400, "Extreme GHI not clipped"
        
        # Check quality flags
        df = normalized.to_dataframe()
        assert 'quality_flag' in df.columns, "Quality flag missing"
        
        print(f"✅ Normalization: {len(normalized.timestamp)} hours, quality={df['quality_flag'].sum()} flags")
    
    def test_2_simulation_produces_expected_range(self, sample_weather, sample_site, sample_system):
        """Simulation should produce physically plausible outputs"""
        simulator = PVSimulator()
        results = simulator.simulate(sample_weather, sample_site, sample_system)
        
        # Physical plausibility checks
        assert results['ac_power_kw'].min() >= 0, "Negative power"
        assert results['ac_power_kw'].max() <= sample_system.capacity_dc * 1000 * 1.1, "Power exceeds capacity"
        assert results['cell_temperature'].between(-10, 85).all(), "Cell temp out of range"
        assert results['poa_global'].between(0, 1200).all(), "POA irradiance unrealistic"
        
        # Annual metrics should be reasonable
        metrics = simulator.get_annual_metrics(results)
        assert 500 < metrics['annual_energy_mwh'] < 12000, f"Annual energy {metrics['annual_energy_mwh']:.0f} MWh unrealistic"
        assert 5 < metrics['capacity_factor_pct'] < 30, f"CF {metrics['capacity_factor_pct']:.1f}% unrealistic"
        
        print(f"✅ Simulation: {metrics['annual_energy_mwh']:.0f} MWh/year, CF={metrics['capacity_factor_pct']:.1f}%")
    
    def test_3_validation_catches_bad_results(self, sample_weather, sample_site, sample_system):
        """Validation should reject bad simulations"""
        simulator = PVSimulator()
        results = simulator.simulate(sample_weather, sample_site, sample_system)
        
        # Intentionally corrupt results
        results.loc[results.index[0], 'ac_power_kw'] = -100  # Negative power
        
        validator = TechnicalValidator()
        is_valid, violations = validator.validate_simulation(results)
        
        assert not is_valid, "Should reject negative power"
        assert "Negative AC power" in str(violations), "Wrong violation message"
        
        print(f"✅ Validation caught {len(violations)} issues: {violations}")
    
    def test_4_sam_bundle_has_required_fields(self, sample_weather, sample_site, sample_system):
        """SAM bundle should contain all technical metrics finance needs"""
        simulator = PVSimulator()
        results = simulator.simulate(sample_weather, sample_site, sample_system)
        
        bundle = PySAMBundle.create_sam_input(results, sample_system)
        
        # Required fields for finance layer
        required_fields = [
            'system_capacity', 'ac_capacity', 'annual_energy',
            'capacity_factor', 'degradation_rate', 'system_losses'
        ]
        
        for field in required_fields:
            assert field in bundle, f"Missing {field} in SAM bundle"
            assert bundle[field] > 0, f"{field} should be positive"
        
        # Business logic checks
        assert bundle['capacity_factor'] < 35, f"CF {bundle['capacity_factor']:.1f}% unrealistic"
        assert bundle['degradation_rate'] == 0.005, "Wrong degradation rate"
        
        print(f"✅ SAM bundle: {bundle['annual_energy']:.0f} MWh, CF={bundle['capacity_factor']:.1f}%")
    
        """Full pipeline should work end-to-end"""
        # Create a test CSV file
        test_csv = tmp_path / "test_weather.csv"
        df = pd.DataFrame({
            'Timestamp': pd.date_range('2025-01-01', periods=24, freq='h'),
            'GHI': [0, 50, 200, 400, 600, 700, 750, 700, 600, 400, 200, 50] + [0]*12,
            'DHI': [0, 20, 80, 160, 240, 280, 300, 280, 240, 160, 80, 20] + [0]*12,
            'DNI': [0, 30, 120, 240, 360, 420, 450, 420, 360, 240, 120, 30] + [0]*12,
            'Temp': [20]*24,
            'WindSpeed': [2]*24
        })
        df.to_csv(test_csv, index=False)
        
        site = SiteConfig(name="Test", latitude=40.0, longitude=-100.0)
        system = SystemAssumptions(module_tilt=30, capacity_dc=1.0, losses_total=0.14)
        
        # This should run without errors
        sim_results, bundle = run_technical_pipeline(test_csv, site, system)
        
        assert len(sim_results) > 0, "No simulation results"
        assert bundle['annual_energy'] > 0, "Invalid annual energy"
        
        print(f"✅ Pipeline complete: {bundle['annual_energy']:.0f} MWh")
    
    def test_6_regression_against_reference(self, sample_weather, sample_site, sample_system):
        """Regression test - outputs shouldn't change unexpectedly"""
        simulator = PVSimulator()
        results = simulator.simulate(sample_weather, sample_site, sample_system)
        
        # Known good values from previous run (freeze these)
        expected_annual_energy = 7650  # MWh - update with your first run value
        expected_capacity_factor = 17.5  # %
        
        metrics = simulator.get_annual_metrics(results)
        
        # Allow 5% tolerance for minor algorithm changes
        tolerance = 0.05
        assert abs(metrics['annual_energy_mwh'] - expected_annual_energy) / expected_annual_energy < tolerance
        assert abs(metrics['capacity_factor_pct'] - expected_capacity_factor) / expected_capacity_factor < tolerance
        
        print("✅ Regression test passed")

@pytest.mark.performance
def test_performance_large_dataset():
    """Performance test - should handle full year quickly"""
    import time
    
    # Generate full year of data
    hours = pd.date_range('2025-01-01', '2025-12-31 23:00', freq='h')
    weather = WeatherInput(
        timestamp=hours,
        ghi=[np.random.uniform(0, 1000) for _ in hours],
        dhi=[np.random.uniform(0, 300) for _ in hours],
        dni=[np.random.uniform(0, 800) for _ in hours],
        temp_air=[np.random.uniform(-10, 40) for _ in hours],
        wind_speed=[np.random.uniform(0, 15) for _ in hours],
        source="performance_test",
        latitude=40.0,
        longitude=-100.0
    )
    
    start = time.time()
    simulator = PVSimulator()
    site = SiteConfig(name="Test", latitude=40.0, longitude=-100.0)
    system = SystemAssumptions(module_tilt=30, capacity_dc=1.0, losses_total=0.14)
    results = simulator.simulate(weather, site, system)
    elapsed = time.time() - start
    
    assert elapsed < 5.0, f"Full year simulation took {elapsed:.1f}s (should be <5s)"
    print(f"✅ Performance: {elapsed:.1f}s for 8760 hours")
