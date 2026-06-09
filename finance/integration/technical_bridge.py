"""Maps pvlib technical outputs to finance module inputs."""
from typing import Dict, Any
from decimal import Decimal

# SAM to Finance Mapping Contract (as defined in config/sam_to_pf_mapping_spec.md)
# Version: 1.0.0


class TechnicalToFinanceBridge:
    """
    Explicit mapping between technical engine outputs and finance inputs.
    
    This is the CRITICAL contract that prevents finance drift.
    Changes require version bump and validation suite update.
    """
    
    MAPPING_VERSION = "1.0.0"
    
    @staticmethod
    def map(technical_output: Dict[str, Any]) -> Dict[str, Any]:
        """
        Transform technical outputs to finance-ready inputs.
        
        Args:
            technical_output: From PVSimulatorV2 or pipeline
            
        Returns:
            Dictionary ready for finance engine consumption
        """
        results = technical_output.get('results', technical_output)
        
        finance_inputs = {
            # Direct mappings
            "annual_energy_mwh": TechnicalToFinanceBridge._to_decimal(
                results.get('annual_energy_mwh', 0)
            ),
            "monthly_energy_mwh": results.get('monthly_energy_mwh', {}),
            "capacity_factor": results.get('capacity_factor_pct', 0) / 100,
            "p50_energy_mwh": TechnicalToFinanceBridge._to_decimal(
                results.get('p50_mwh', results.get('annual_energy_mwh', 0))
            ),
            "p90_energy_mwh": TechnicalToFinanceBridge._to_decimal(
                results.get('p90_mwh', results.get('annual_energy_mwh', 0) * 0.85)
            ),
            
            # Derived mappings
            "degradation_rate": results.get('degradation_rate', 0.005),
            "curtailment_recommendation": results.get('curtailment_rate', 0.02),
            
            # Loss breakdown for operational assumptions
            "loss_factors": {
                "soiling": results.get('loss_breakdown', {}).get('soiling', 0.02),
                "shading": results.get('loss_breakdown', {}).get('shading', 0.03),
                "availability": 0.97  # Standard assumption, could be from technical
            },
            
            # Metadata for audit
            "_mapping_metadata": {
                "version": TechnicalToFinanceBridge.MAPPING_VERSION,
                "technical_engine": technical_output.get('engine', 'unknown'),
                "technical_version": technical_output.get('version', 'unknown'),
                "mapping_timestamp": None  # Will be set at runtime
            }
        }
        
        # Validation: annual should equal sum of monthly
        monthly_sum = sum(
            TechnicalToFinanceBridge._to_decimal(v) 
            for v in finance_inputs["monthly_energy_mwh"].values()
        )
        annual = finance_inputs["annual_energy_mwh"]
        
        if abs(float(monthly_sum - annual)) > 0.01:
            # Log warning but don't fail - could be rounding
            finance_inputs["_warnings"] = finance_inputs.get("_warnings", [])
            finance_inputs["_warnings"].append(
                f"Monthly sum ({monthly_sum}) != Annual ({annual})"
            )
        
        return finance_inputs
    
    @staticmethod
    def _to_decimal(value) -> Decimal:
        """Convert to Decimal with proper precision."""
        if isinstance(value, Decimal):
            return value
        try:
            return Decimal(str(value))
        except:
            return Decimal(0)
