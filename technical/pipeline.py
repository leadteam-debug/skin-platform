"""End-to-end technical pipeline"""
from technical.ingestion.weather_loader import load_tmy_csv
from technical.normalization.canonical import WeatherNormalizer
from technical.simulation.pv_engine import PVSimulator
from technical.validation.validator import TechnicalValidator
from technical.bridge.sam_prep import PySAMBundle

def run_technical_pipeline(weather_file, site_config, system_config):
    """Weather → Normalize → Simulate → Validate → SAM bundle"""
    raw = load_tmy_csv(weather_file)
    norm = WeatherNormalizer().normalize(raw)
    sim = PVSimulator().simulate(norm, site_config, system_config)
    valid, issues = TechnicalValidator().validate_simulation(sim)
    if not valid:
        raise ValueError(f"Validation failed: {issues}")
    bundle = PySAMBundle.create_sam_input(sim, system_config)
    return sim, bundle
