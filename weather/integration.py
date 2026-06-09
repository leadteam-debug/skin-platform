"""Integration between weather module and assumption store."""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from typing import Optional, Dict, Any
from datetime import datetime

from weather import WeatherPipeline, WeatherRequest, WeatherProvenance, ValidationStatus
from assumptions.store import AssumptionStore
from assumptions.schema import AssumptionBundle


class WeatherAssumptionIntegrator:
    """Link weather data to assumption bundles."""

    def __init__(self, assumptions_path: Path = Path("./assumptions/store")):
        self.pipeline = WeatherPipeline()
        self.store = AssumptionStore(assumptions_path)

    def enrich_bundle_with_weather(self, bundle_id: str, version: int = None) -> Optional[AssumptionBundle]:
        """Add weather provenance to an existing assumption bundle."""
        # Load bundle
        bundle = self.store.load(bundle_id, version)

        # Get weather for this location
        request = WeatherRequest(
            location_id=f"{bundle_id}_weather",
            latitude=bundle.site.latitude,
            longitude=bundle.site.longitude,
            start_date=datetime(2024, 1, 1),
            end_date=datetime(2024, 12, 31),
            require_bankable=False
        )

        response = self.pipeline.request_weather(request)

        # Add weather provenance to bundle
        bundle.weather_provenance = response.provenance

        # Save as new version
        new_version = self.store.save(bundle)

        print(f"✅ Enriched bundle {bundle_id} v{new_version}")
        print(f"   Weather confidence: {response.confidence:.1%}")
        print(f"   Status: {response.status.value}")

        return bundle

    def validate_bankability(self, bundle_id: str, version: int = None) -> Dict[str, Any]:
        """Check if assumptions + weather meet bankability standards."""
        bundle = self.store.load(bundle_id, version)

        result = {
            "bundle_id": bundle_id,
            "version": bundle.version if hasattr(bundle, 'version') else version,
            "is_bankable": False,
            "checks": []
        }

        # Check 1: Weather confidence
        if hasattr(bundle, 'weather_provenance') and bundle.weather_provenance:
            weather_ok = bundle.weather_provenance.is_bankable
            result["checks"].append({
                "name": "Weather Confidence",
                "pass": weather_ok,
                "value": f"{bundle.weather_provenance.consensus_confidence:.1%}",
                "required": "≥ 90%"
            })
        else:
            result["checks"].append({
                "name": "Weather Confidence",
                "pass": False,
                "value": "MISSING",
                "required": "Run weather enrichment first"
            })

        # Check 2: Discount rate
        if hasattr(bundle, 'financial') and hasattr(bundle.financial, 'discount_rate'):
            discount_ok = 0.06 <= bundle.financial.discount_rate <= 0.15
            result["checks"].append({
                "name": "Discount Rate",
                "pass": discount_ok,
                "value": f"{bundle.financial.discount_rate:.1%}",
                "required": "6-15%"
            })

        # Check 3: Debt ratio
        if hasattr(bundle, 'financial') and hasattr(bundle.financial, 'debt_equity_ratio'):
            debt_ok = 0.5 <= bundle.financial.debt_equity_ratio <= 0.8
            result["checks"].append({
                "name": "Debt Ratio",
                "pass": debt_ok,
                "value": f"{bundle.financial.debt_equity_ratio:.1%}",
                "required": "50-80%"
            })

        result["is_bankable"] = all(check["pass"] for check in result["checks"])
        return result


# Quick test
if __name__ == "__main__":
    print("Weather-Assumption Integration Module")
    print("=" * 50)
    
    integrator = WeatherAssumptionIntegrator()
    
    # List available bundles
    print("\nAvailable assumption bundles:")
    bundle_files = list(integrator.store.storage_dir.glob("*_v*.json"))
    
    if bundle_files:
        for bundle_file in bundle_files[:5]:  # Show first 5
            print(f"  - {bundle_file.name}")
        
        # Try to enrich the first bundle found
        first_bundle = bundle_files[0].stem.split('_v')[0]
        print(f"\nTo enrich bundle '{first_bundle}':")
        print(f"  integrator.enrich_bundle_with_weather('{first_bundle}')")
    else:
        print("  No bundles found. Create one first.")
        print("  python3 -c \"from assumptions.schema import AssumptionBundle; ...\"")
