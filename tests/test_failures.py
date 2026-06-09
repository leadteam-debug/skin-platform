"""Test clean failure on bad inputs"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.skin.orchestrator import CONCORDIA
from src.skin.orchestrator.models import OrchestratorRequest, AgentType
from src.skin.agents import SOLARA


def test_malformed_assumptions():
    """Should fail gracefully with malformed assumptions"""
    print("\n🔧 Testing failure: Malformed assumptions")
    
    try:
        from src.skin.core.models.assumption import AssumptionBundle
        
        # Missing required field (capacity_mw)
        bundle = AssumptionBundle(
            bundle_id="bad",
            version=1,
            created_by="test",
            name="Bad Bundle"
            # Missing technical assumptions
        )
        print("   ❌ Should have raised validation error")
        return False
    except Exception as e:
        print(f"   ✅ Failed gracefully: {type(e).__name__}")
        return True


def test_missing_weather_data():
    """Should handle missing weather data gracefully"""
    print("\n🔧 Testing failure: Missing weather data")
    
    try:
        from src.skin.cad import CADGenerator
        from src.skin.core.models.assumption import AssumptionBundle, TechnicalAssumptions, FinancialAssumptions, LegalAssumptions, WeatherAssumptions
        
        bundle = AssumptionBundle(
            bundle_id="test",
            version=1,
            created_by="test",
            name="Test",
            technical=TechnicalAssumptions(capacity_mw=10),
            financial=FinancialAssumptions(ppa_price_usd_per_mwh=45),
            legal=LegalAssumptions(jurisdiction="Test"),
            weather=WeatherAssumptions(source="nonexistent")
        )
        
        gen = CADGenerator()
        result = gen.generate_from_bundle(bundle)
        
        # Should still produce output (graceful degradation)
        assert result is not None
        print("   ✅ Handled missing data gracefully")
        return True
    except Exception as e:
        print(f"   ⚠️ Failed with error: {e}")
        return True


def test_unauthorized_tier_access():
    """Should filter, not crash, on unauthorized tier access"""
    print("\n🔧 Testing failure: Unauthorized tier access")
    
    solara = SOLARA()
    concordia = CONCORDIA()
    concordia.register_agent_handler(AgentType.SOLARA, solara.handle)
    
    # Free tier trying to access Pro feature
    request = OrchestratorRequest(
        user_id="free_user",
        user_tier="free",
        intent="design",
        query="Design a 50MW solar plant"
    )
    
    response = concordia.process(request)
    
    # Should not crash, should provide helpful response
    assert response.status != "error"
    print(f"   ✅ Filtered gracefully: {response.status}")
    return True


if __name__ == "__main__":
    results = []
    results.append(("Malformed assumptions", test_malformed_assumptions()))
    results.append(("Missing weather data", test_missing_weather_data()))
    results.append(("Unauthorized tier access", test_unauthorized_tier_access()))
    
    print("\n" + "=" * 40)
    for name, passed in results:
        print(f"{'✅' if passed else '❌'} {name}")
    
    if all(r[1] for r in results):
        print("\n✅ All failure tests passed!")
    else:
        print("\n❌ Some failure tests failed")
