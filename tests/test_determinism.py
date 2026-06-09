"""Test that same inputs produce same outputs"""

import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.skin.orchestrator import CONCORDIA
from src.skin.orchestrator.models import OrchestratorRequest, AgentType
from src.skin.agents import SOLARA


def normalize_response(data):
    """Remove non-deterministic fields (timestamps, IDs, random values)"""
    if isinstance(data, dict):
        # Remove timestamp-like fields
        exclude_keys = ['timestamp', 'created_at', 'updated_at', 'governed_at', 
                       'audit_id', 'provenance_id', 'request_id', 'response_id',
                       'id', 'trace_id', 'generated_at', 'processing_time_ms']
        
        normalized = {}
        for k, v in data.items():
            if k not in exclude_keys and not k.endswith('_at') and not k.endswith('_id'):
                normalized[k] = normalize_response(v)
        return normalized
    elif isinstance(data, list):
        return [normalize_response(item) for item in data]
    else:
        return data


def test_technical_simulation_determinism():
    """Same bundle should produce same simulation results"""
    print("\n📊 Testing determinism: Technical simulation")

    solara = SOLARA()
    concordia = CONCORDIA()
    concordia.register_agent_handler(AgentType.SOLARA, solara.handle)

    request = OrchestratorRequest(
        user_id="test_user",
        user_tier="pro",
        intent="design",
        query="Simulate a 50MW solar plant"
    )
    
    response1 = concordia.process(request)
    response2 = concordia.process(request)
    
    # Normalize both responses
    norm1 = normalize_response(response1.model_dump())
    norm2 = normalize_response(response2.model_dump())
    
    # Compare normalized data
    hash1 = hashlib.md5(json.dumps(norm1, sort_keys=True).encode()).hexdigest()
    hash2 = hashlib.md5(json.dumps(norm2, sort_keys=True).encode()).hexdigest()
    
    assert hash1 == hash2, f"Non-deterministic: {hash1} != {hash2}"
    print(f"   ✅ Deterministic: {hash1[:16]}...")
    return True


def test_cad_generation_determinism():
    """Same bundle should produce identical CAD files"""
    print("\n📊 Testing determinism: CAD generation")

    from src.skin.cad import CADGenerator
    from src.skin.core.models.assumption import AssumptionBundle, TechnicalAssumptions, FinancialAssumptions, LegalAssumptions, WeatherAssumptions

    bundle = AssumptionBundle(
        bundle_id="determinism_test",
        version=1,
        created_by="test",
        name="Determinism Test",
        project_id="test_project",
        technical=TechnicalAssumptions(capacity_mw=10),
        financial=FinancialAssumptions(ppa_price_usd_per_mwh=45),
        legal=LegalAssumptions(jurisdiction="Test"),
        weather=WeatherAssumptions(source="test")
    )

    gen1 = CADGenerator()
    result1 = gen1.generate_from_bundle(bundle)
    
    gen2 = CADGenerator()
    result2 = gen2.generate_from_bundle(bundle)

    # Compare file content hashes (not file paths which contain random IDs)
    for fmt in result1.generated_files:
        if fmt in result2.generated_files:
            path1 = result1.generated_files[fmt]
            path2 = result2.generated_files[fmt]
            if path1.exists() and path2.exists():
                hash1 = hashlib.md5(path1.read_bytes()).hexdigest()
                hash2 = hashlib.md5(path2.read_bytes()).hexdigest()
                assert hash1 == hash2, f"Non-deterministic CAD for {fmt}"
    
    print(f"   ✅ Deterministic: {len(result1.generated_files)} files match")
    return True


if __name__ == "__main__":
    test_technical_simulation_determinism()
    test_cad_generation_determinism()
    print("\n✅ All determinism tests passed!")
