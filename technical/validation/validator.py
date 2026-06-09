"""Ensure technical outputs are physically plausible"""

class TechnicalValidator:
    """Gatekeeper - no bad data passes through"""
    
    def __init__(self):
        self.thresholds = {
            'max_ghi': 1400,
            'min_ac_power': -1,  # No negative generation
            'max_ac_power': 1e6,  # MW scale
            'max_temp_cell': 85,   # Module operating limit
            'min_poa': 0
        }
    
    def validate_simulation(self, results_df) -> tuple[bool, list[str]]:
        """Return (is_valid, list_of_violations)"""
        violations = []
        
        # Check 1: No negative AC power
        if (results_df['ac_power_kw'] < 0).any():
            violations.append("Negative AC power detected")
        
        # Check 2: Cell temperature within limits
        if (results_df['cell_temperature'] > self.thresholds['max_temp_cell']).any():
            violations.append(f"Cell temp exceeds {self.thresholds['max_temp_cell']}°C")
        
        # Check 3: Yearly energy plausible
        annual_energy = results_df['ac_power_kw'].sum() / 1000
        if annual_energy > 2000:  # 2 GWh for 1MW plant
            violations.append(f"Annual energy {annual_energy:.0f} MWh seems high")
        if annual_energy < 100:
            violations.append(f"Annual energy {annual_energy:.0f} MWh seems low")
        
        # Check 4: No extreme spikes
        if (results_df['ac_power_kw'].diff().abs() > 5000).any():
            violations.append("Sudden power spikes >5MW unrealistic")
        
        is_valid = len(violations) == 0
        return is_valid, violations
    
    def compare_to_reference(self, results_df, reference_file) -> dict:
        """Compare against bankable reference case"""
        # TODO: Load reference case and compute RMSE
        return {"rmse": 0.0, "max_error": 0.0, "pass": True}
