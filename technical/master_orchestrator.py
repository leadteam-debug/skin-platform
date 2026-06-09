"""
SKIN Master Orchestrator - Control Plane Entry Point

This module is the SOLE entry point for running scenarios.
It contains NO physics logic - only orchestration.

Responsibilities:
- Load assumptions from registry
- Coordinate data plane modules
- Package results
- Handle errors gracefully
- Log all actions for audit
"""

import json
import logging
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import pandas as pd

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ScenarioStatus(Enum):
    """Standardized scenario execution status"""
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    PARTIAL = "partial"


@dataclass
class ScenarioResult:
    """Standardized output from any scenario run"""
    # Identification
    scenario_id: str
    bundle_id: str
    bundle_version: int
    run_id: str
    
    # Status
    status: ScenarioStatus
    started_at: datetime
    completed_at: Optional[datetime] = None
    
    # Technical outputs
    annual_energy_mwh: float = 0.0
    capacity_factor_pct: float = 0.0
    peak_power_kw: float = 0.0
    
    # Validation
    validation_passed: bool = False
    validation_errors: List[str] = field(default_factory=list)
    
    # Evidence
    evidence_links: List[str] = field(default_factory=list)
    
    # Raw data (optional, for debugging)
    simulation_results: Optional[pd.DataFrame] = None
    
    def to_dict(self) -> dict:
        """Convert to JSON-serializable dict"""
        return {
            "scenario_id": self.scenario_id,
            "bundle_id": self.bundle_id,
            "bundle_version": self.bundle_version,
            "run_id": self.run_id,
            "status": self.status.value,
            "started_at": self.started_at.isoformat(),
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "annual_energy_mwh": self.annual_energy_mwh,
            "capacity_factor_pct": self.capacity_factor_pct,
            "peak_power_kw": self.peak_power_kw,
            "validation_passed": self.validation_passed,
            "validation_errors": self.validation_errors,
            "evidence_links": self.evidence_links
        }


class SKINMasterOrchestrator:
    """
    Master Orchestrator - Control plane entry point.
    
    This class coordinates the entire scenario execution workflow.
    It contains NO physics - only orchestration logic.
    """
    
    def __init__(self, store_dir: Path = Path("./assumptions/store")):
        self.store_dir = store_dir
        self._init_data_plane_modules()
    
    def _init_data_plane_modules(self):
        """Initialize data plane modules (lazy loading)"""
        from assumptions.store import AssumptionStore
        from technical.resolution.pvlib_profile import PVLibProfile
        from technical.simulation.pv_engine_v2 import PVSimulatorV2
        from technical.validation.validator import TechnicalValidator
        from technical.ingestion.weather_loader import load_tmy_csv
        
        self.assumption_store = AssumptionStore(storage_dir=self.store_dir)
        self.simulator = PVSimulatorV2()
        self.validator = TechnicalValidator()
        self.load_tmy_csv = load_tmy_csv
    
    def run_scenario(
        self,
        bundle_id: str,
        version: int,
        weather_file: Path,
        run_id: Optional[str] = None
    ) -> ScenarioResult:
        """
        Execute a single scenario end-to-end.
        
        This is the MAIN ENTRY POINT for all scenario execution.
        
        Args:
            bundle_id: Unique identifier for the assumption bundle
            version: Version number of the bundle
            weather_file: Path to CSV weather file
            run_id: Optional custom run ID (auto-generated if not provided)
        
        Returns:
            ScenarioResult with complete execution details
        
        Raises:
            ValueError: If bundle not found or invalid
            FileNotFoundError: If weather file not found
        """
        run_id = run_id or f"{bundle_id}_v{version}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        result = ScenarioResult(
            scenario_id=f"{bundle_id}_v{version}",
            bundle_id=bundle_id,
            bundle_version=version,
            run_id=run_id,
            status=ScenarioStatus.RUNNING,
            started_at=datetime.now()
        )
        
        try:
            logger.info(f"Starting scenario: {result.scenario_id} (run: {run_id})")
            
            # Step 1: Load assumptions (Control Plane)
            logger.debug("Loading assumptions...")
            bundle = self.assumption_store.load(bundle_id, version)
            result.evidence_links.append(f"assumptions/{bundle_id}_v{version}.json")
            
            # Step 2: Resolve to engine profile (Data Plane)
            logger.debug("Resolving to engine profile...")
            from technical.resolution.pvlib_profile import PVLibProfile
            profile = PVLibProfile(bundle)
            engine_params = profile.to_dict()
            
            # Step 3: Load weather (Data Plane)
            logger.debug(f"Loading weather from {weather_file}...")
            if not weather_file.exists():
                raise FileNotFoundError(f"Weather file not found: {weather_file}")
            weather = self.load_tmy_csv(weather_file)
            
            # Step 4: Run simulation (Data Plane)
            logger.debug("Running simulation...")
            simulation_results = self.simulator.simulate(weather, profile)
            
            # Step 5: Validate results (Data Plane)
            logger.debug("Validating results...")
            is_valid, errors = self.validator.validate_simulation(simulation_results)
            result.validation_passed = is_valid
            result.validation_errors = errors
            
            # Step 6: Calculate metrics
            annual_energy = simulation_results['ac_power_kw'].sum() / 1000
            peak_power = simulation_results['ac_power_kw'].max()
            cf = (annual_energy / (peak_power / 1000 * 8760)) * 100 if peak_power > 0 else 0
            
            result.annual_energy_mwh = annual_energy
            result.capacity_factor_pct = cf
            result.peak_power_kw = peak_power
            result.status = ScenarioStatus.SUCCESS if is_valid else ScenarioStatus.PARTIAL
            result.simulation_results = simulation_results if not is_valid else None
            
            logger.info(f"✅ Scenario complete: {annual_energy:.0f} MWh/year, CF={cf:.1f}%")
            
        except FileNotFoundError as e:
            logger.error(f"File not found: {e}")
            result.status = ScenarioStatus.FAILED
            result.validation_errors.append(str(e))
            
        except ValueError as e:
            logger.error(f"Validation error: {e}")
            result.status = ScenarioStatus.FAILED
            result.validation_errors.append(str(e))
            
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            result.status = ScenarioStatus.FAILED
            result.validation_errors.append(f"Unexpected: {str(e)}")
            
        finally:
            result.completed_at = datetime.now()
            logger.info(f"Scenario completed with status: {result.status.value}")
        
        return result
    
    def run_batch(
        self,
        scenarios: List[Tuple[str, int, Path]],
        parallel: bool = False
    ) -> List[ScenarioResult]:
        """
        Run multiple scenarios in batch.
        
        Args:
            scenarios: List of (bundle_id, version, weather_file)
            parallel: If True, run in parallel (max 4 workers)
        
        Returns:
            List of ScenarioResult objects
        """
        results = []
        
        if parallel:
            from concurrent.futures import ThreadPoolExecutor, as_completed
            with ThreadPoolExecutor(max_workers=4) as executor:
                futures = {
                    executor.submit(self.run_scenario, bundle_id, version, weather_file): (bundle_id, version)
                    for bundle_id, version, weather_file in scenarios
                }
                for future in as_completed(futures):
                    results.append(future.result())
        else:
            for bundle_id, version, weather_file in scenarios:
                results.append(self.run_scenario(bundle_id, version, weather_file))
        
        return results
    
    def get_scenario_status(self, run_id: str) -> Optional[dict]:
        """Retrieve status of a previous run"""
        # TODO: Implement persistent storage for run history
        logger.warning("Run history persistence not yet implemented")
        return None


# CLI Entry Point
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="SKIN Master Orchestrator")
    parser.add_argument("--bundle", required=True, help="Bundle ID")
    parser.add_argument("--version", type=int, default=1, help="Bundle version")
    parser.add_argument("--weather", required=True, help="Weather CSV file")
    parser.add_argument("--output", default="results.json", help="Output file")
    
    args = parser.parse_args()
    
    orchestrator = SKINMasterOrchestrator()
    result = orchestrator.run_scenario(args.bundle, args.version, Path(args.weather))
    
    with open(args.output, 'w') as f:
        json.dump(result.to_dict(), f, indent=2)
    
    print(f"✅ Result saved to {args.output}")
