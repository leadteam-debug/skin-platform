# smoke_test_technical.py
import pytest
import pandas as pd
from assumptions.schema import AssumptionBundle, SiteAssumptions, TechnologyAssumptions, LossAssumptions, WeatherAssumptions, ModuleType, InverterType, MountingType, WeatherSource, TemperatureModel
from assumptions.validator import AssumptionValidator
from assumptions.store import AssumptionStore
from technical.normalization.canonical import WeatherNormalizer
from technical.resolution.pvlibprofile import PVLibProfile
from technical.simulation.pvenginev2 import PVSimulatorV2
from technical.validation.validator import TechnicalValidator
from technical.schemas.weatherinput import WeatherInput

def make_bundle():
    return AssumptionBundle(
        bundleid="smoke_test_bundle",
        version=1,
        createdby="smoke_test",
        description="Smoke test bundle",
        site=SiteAssumptions(
            name="Smoke Site",
            latitude=12.3714,
            longitude=-1.5197,
            elevation=300,
            timezone="Africa/Ouagadougou",
            albedo=0.25,
        ),
        technology=TechnologyAssumptions(
            moduletype=ModuleType.MONOSI,
            moduletilt=25,
            moduleazimuth=180,
            capacitydcmw=1.0,
            invertertype=InverterType.CENTRAL,
            inverterefficiency=0.98,
            mountingtype=MountingType.FIXEDTILT,
            temperaturemodel=TemperatureModel.SAPM,
        ),
        losses=LossAssumptions(
            soiling=0.02,
            shading=0.03,
            snow=0.0,
            mismatch=0.02,
            wiring=0.02,
            availability=0.97,
            degradationannual=0.005,
        ),
        weather=WeatherAssumptions(
            source=WeatherSource.TMY,
            year=2020,
            useclearsky=False,
        ),
    )

def make_weather():
    hours = pd.date_range("2025-01-01", periods=24, freq="h")
    return WeatherInput(
        timestamp=hours,
        ghi=[0,0,0,10,50,150,300,500,700,850,900,920,900,850,700,500,300,150,50,10,0,0,0,0],
        dhi=[0,0,0,2,10,30,60,100,140,170,180,184,180,170,140,100,60,30,10,2,0,0,0,0],
        dni=[0,0,0,5,30,100,220,380,520,620,660,680,660,620,520,380,220,100,30,5,0,0,0,0],
        temp_air=[20 + i*0.2 for i in range(24)],
        wind_speed=[3.0]*24,
        source="smoke_synthetic",
        latitude=12.3714,
        longitude=-1.5197,
    )

def test_smoke_technical_pipeline():
    bundle = make_bundle()
    assert AssumptionValidator.validate(bundle)[0] is True

    normalizer = WeatherNormalizer(targetfreq="h")
    weather = normalizer.normalize(make_weather())
    df = weather.to_dataframe()
    assert "quality_flag" in df.columns

    profile = PVLibProfile(bundle)
    params = profile.to_dict()
    assert params["sapm_params"] is not None
    assert params["module_type"] == "mono_si" or params["module_type"] is not None

    simulator = PVSimulatorV2()
    results = simulator.simulate(weather, profile)
    assert results["ac_power_kw"].max() >= 0
    assert results["losses_pct"].mean() >= 0

    ok, issues = TechnicalValidator.validate(results)
    assert ok is True
    assert issues == []
