"""Run multiple simulations in parallel for sensitivity analysis"""
from concurrent.futures import ProcessPoolExecutor, as_completed
from typing import List, Dict

class ParallelSimulator:
    """Run multiple PV simulations efficiently"""
    
    def __init__(self, max_workers=None):
        self.max_workers = max_workers or 4
    
    def run_sensitivity_analysis(self, base_config, variation_ranges: Dict):
        """
        Run simulations across parameter variations
        
        Example:
        variations = {
            'module_tilt': [20, 25, 30, 35],
            'capacity_dc': [0.8, 1.0, 1.2]
        }
        """
        # Generate all combinations
        from itertools import product
        keys = list(variation_ranges.keys())
        values = list(variation_ranges.values())
        
        results = {}
        for combo in product(*values):
            config = base_config.copy()
            for i, key in enumerate(keys):
                config[key] = combo[i]
            
            # Run simulation for this config
            results[str(combo)] = self._run_single(config)
        
        return results
    
    @staticmethod
    def _run_single(config):
        """Run single simulation (to be implemented)"""
        # This will call your PVSimulator
        pass
    
    def batch_simulate(self, scenarios: List[Dict]):
        """Run multiple scenarios in parallel"""
        results = []
        with ProcessPoolExecutor(max_workers=self.max_workers) as executor:
            futures = {executor.submit(self._run_single, s): s 
                      for s in scenarios}
            for future in as_completed(futures):
                results.append(future.result())
        return results
