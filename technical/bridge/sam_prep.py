"""Prepare technical outputs for PySAM - NO FINANCE LOGIC"""
import json
from technical.schemas.weather_input import SystemAssumptions

class PySAMBundle:
    """Create the technical inputs for SAM - finance layer consumes this"""
    
    @staticmethod
    def create_sam_input(simulation_results, system: SystemAssumptions) -> dict:
        """
        Package technical outputs for PySAM consumption
        
        Returns: Dictionary with ONLY technical parameters
        Finance layer adds LCOE, NPV, etc.
        """
        
        # Extract key technical metrics
        annual_energy_mwh = simulation_results['ac_power_kw'].sum() / 1000
        capacity_mw_dc = system.capacity_dc
        capacity_mw_ac = capacity_mw_dc * system.inverter_efficiency
        
        # Technical bundle (no financial assumptions)
        technical_bundle = {
            "system_capacity": capacity_mw_dc,  # MW DC
            "ac_capacity": capacity_mw_ac,       # MW AC
            "annual_energy": annual_energy_mwh,  # MWh/year
            "capacity_factor": (annual_energy_mwh / (capacity_mw_ac * 8760)) * 100,
            "degradation_rate": 0.005,           # 0.5% per year (standard)
            "system_losses": system.losses_total,
            "module_type": system.module_type,
            # Timing
            "in-service_date": "2025-01-01",
            "analysis_period": 25,                # years
        }
        
        # Validate bundle
        assert technical_bundle["capacity_factor"] < 35, "CF > 35% unrealistic"
        assert technical_bundle["annual_energy"] > 0
        
        return technical_bundle
    
    @staticmethod
    def export_to_json(bundle: dict, filepath: str):
        """Save technical bundle for finance layer"""
        with open(filepath, 'w') as f:
            json.dump(bundle, f, indent=2)
        print(f"Technical bundle exported to {filepath}")
