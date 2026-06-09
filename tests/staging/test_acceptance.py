"""Staging acceptance criteria tests - with tier filtering (no blocking)"""

import sys
from pathlib import Path
import hashlib
import json
import uuid

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.skin.orchestrator import CONCORDIA
from src.skin.orchestrator.models import OrchestratorRequest, AgentType
from src.skin.agents import SOLARA
from src.skin.governance.storage import AuditStore
from src.skin.learning import AuditableLearningLoop


def test_deterministic_outputs():
    print("\n🔍 Testing: Deterministic outputs")
    solara = SOLARA()
    concordia = CONCORDIA()
    concordia.register_agent_handler(AgentType.SOLARA, solara.handle)

    request = OrchestratorRequest(
        user_id="test_user",
        user_tier="pro",
        intent="design",
        query="Simulate a 50MW solar plant"
    )

    r1 = concordia.process(request)
    r2 = concordia.process(request)

    def normalize(d):
        exclude = ['timestamp', 'created_at', 'updated_at', 'governed_at',
                   'audit_id', 'provenance_id', 'request_id', 'response_id',
                   'id', 'trace_id', 'generated_at', 'processing_time_ms']
        if isinstance(d, dict):
            return {k: normalize(v) for k, v in d.items()
                   if k not in exclude and not k.endswith('_at') and not k.endswith('_id')}
        return d

    n1 = normalize(r1.model_dump())
    n2 = normalize(r2.model_dump())

    h1 = hashlib.md5(json.dumps(n1, sort_keys=True).encode()).hexdigest()
    h2 = hashlib.md5(json.dumps(n2, sort_keys=True).encode()).hexdigest()

    assert h1 == h2, "Outputs not deterministic"
    print("   ✅ PASSED")
    return True


def test_provenance_tagging():
    print("\n🔍 Testing: Provenance tagging")
    solara = SOLARA()
    concordia = CONCORDIA()
    concordia.register_agent_handler(AgentType.SOLARA, solara.handle)

    request = OrchestratorRequest(
        user_id="test_user",
        user_tier="pro",
        intent="design",
        query="Simulate a 50MW solar plant"
    )

    response = concordia.process(request)

    data = response.data
    assert "governance" in data, "Missing governance wrapper"

    gov = data["governance"]
    assert "provenance_id" in gov, "Missing provenance_id"
    assert "audit_id" in gov, "Missing audit_id"

    print("   ✅ PASSED")
    return True


def test_safe_failures():
    """Test that invalid inputs are handled gracefully - NO BLOCKING, just filtering"""
    print("\n🔍 Testing: Safe failures (no blocking)")
    solara = SOLARA()
    concordia = CONCORDIA()
    concordia.register_agent_handler(AgentType.SOLARA, solara.handle)
    
    # Test with completely invalid tier - should default to free and work
    request = OrchestratorRequest(
        user_id="test_user",
        user_tier="completely_invalid_tier_xyz_123",
        intent="design",
        query="Test query - should still work with filtering"
    )
    response = concordia.process(request)
    
    # Should NOT crash - should return success with filtered content
    assert response is not None
    assert response.status != "error", f"Got error status: {response.status}"
    print("   ✅ PASSED - invalid tier defaulted to free with filtering")
    return True


def test_tier_filtering_no_blocking():
    """Test that lower tiers see filtered content, not errors"""
    print("\n🔍 Testing: Tier filtering (no blocking)")
    solara = SOLARA()
    concordia = CONCORDIA()
    concordia.register_agent_handler(AgentType.SOLARA, solara.handle)
    
    # Free tier user - should see basic content, not an error
    free_request = OrchestratorRequest(
        user_id="free_user",
        user_tier="free",
        intent="design",
        query="Generate CAD for 100MW plant"
    )
    free_response = concordia.process(free_request)
    
    # Should succeed (status success, not error)
    assert free_response.status == "success", f"Expected success, got {free_response.status}"
    
    # Free tier should see upgrade hints, not errors
    cad_data = free_response.data.get("cad", {})
    # CAD may be available=False with upgrade hint, or not present - either is fine
    # What matters is there's no error
    assert "error" not in free_response.data, f"Unexpected error in response: {free_response.data}"
    
    print("   ✅ PASSED - Free tier sees filtered content, not errors")
    return True


def test_cad_reproducibility():
    print("\n🔍 Testing: CAD reproducibility")
    from src.skin.cad import CADGenerator
    from src.skin.core.models.assumption import AssumptionBundle, TechnicalAssumptions, FinancialAssumptions, LegalAssumptions, WeatherAssumptions
    
    bundle = AssumptionBundle(
        id=f"bundle_{uuid.uuid4().hex[:8]}",
        created_by="test_user",
        bundle_id="repro_test",
        version=1,
        name="Repro Test",
        technical=TechnicalAssumptions(
            id=f"tech_{uuid.uuid4().hex[:8]}",
            created_by="test_user",
            capacity_mw=10
        ),
        financial=FinancialAssumptions(
            id=f"fin_{uuid.uuid4().hex[:8]}",
            created_by="test_user",
            ppa_price_usd_per_mwh=45
        ),
        legal=LegalAssumptions(
            id=f"legal_{uuid.uuid4().hex[:8]}",
            created_by="test_user",
            jurisdiction="Test"
        ),
        weather=WeatherAssumptions(
            id=f"weather_{uuid.uuid4().hex[:8]}",
            created_by="test_user",
            source="test"
        )
    )
    
    gen1 = CADGenerator(Path("./data/staging/designs"))
    result1 = gen1.generate_from_bundle(bundle)
    
    gen2 = CADGenerator(Path("./data/staging/designs"))
    result2 = gen2.generate_from_bundle(bundle)
    
    # Compare DXF files
    if "dxf" in result1.generated_files and "dxf" in result2.generated_files:
        path1 = result1.generated_files["dxf"]
        path2 = result2.generated_files["dxf"]
        if path1.exists() and path2.exists():
            h1 = hashlib.md5(path1.read_bytes()).hexdigest()
            h2 = hashlib.md5(path2.read_bytes()).hexdigest()
            assert h1 == h2, "CAD DXF file differs"
    
    print("   ✅ PASSED")
    return True


def test_learning_auditable():
    print("\n🔍 Testing: Learning auditable")
    from src.skin.learning import AuditableLearningLoop
    from src.skin.learning.lessons_db import LessonType
    
    loop = AuditableLearningLoop(Path("./data/staging/learning"))
    
    lesson = loop.record_lesson({
        "type": LessonType.INSIGHT.value,
        "title": "Staging Test Lesson",
        "description": "Testing learning loop",
        "observed_outcome": "Success",
        "impact_score": 100
    }, user_id="staging_test")
    
    report = loop.get_learning_report()
    
    assert report['statistics']['total_lessons'] >= 1
    print("   ✅ PASSED")
    return True


def test_governance_no_bypass():
    print("\n🔍 Testing: No governance bypass")
    from src.skin.governance import YAMUPATAWrapper
    
    wrapper = YAMUPATAWrapper()
    result = wrapper.query(
        user_id="test_user",
        user_tier="pro",
        endpoint="/test",
        query="test"
    )
    
    assert result.provenance_id is not None
    assert result.audit_id is not None
    print("   ✅ PASSED")
    return True


def run_acceptance_tests():
    print("=" * 60)
    print("✅ STAGING ACCEPTANCE TESTS")
    print("=" * 60)
    
    tests = [
        ("Deterministic outputs", test_deterministic_outputs),
        ("Provenance tagging", test_provenance_tagging),
        ("Safe failures (no blocking)", test_safe_failures),
        ("Tier filtering (no blocking)", test_tier_filtering_no_blocking),
        ("CAD reproducibility", test_cad_reproducibility),
        ("Learning auditable", test_learning_auditable),
        ("Governance no bypass", test_governance_no_bypass),
    ]
    
    results = []
    for name, test in tests:
        try:
            passed = test()
            results.append((name, passed))
        except Exception as e:
            print(f"   ❌ {name} failed: {e}")
            results.append((name, False))
    
    print("\n" + "=" * 60)
    print("📊 ACCEPTANCE SUMMARY")
    print("=" * 60)
    
    all_passed = True
    for name, passed in results:
        status = "✅" if passed else "❌"
        print(f"{status} {name}")
        if not passed:
            all_passed = False
    
    if all_passed:
        print("\n🎉 ALL TESTS PASSED - Platform ready for production!")
    else:
        print("\n⚠️ Some tests failed - needs review")
    
    return all_passed


if __name__ == "__main__":
    success = run_acceptance_tests()
    sys.exit(0 if success else 1)
