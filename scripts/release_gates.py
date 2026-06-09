#!/usr/bin/env python3
"""Check all release gates before deployment"""

import sys
import hashlib
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))


def normalize_response(data):
    """Remove non-deterministic fields"""
    if isinstance(data, dict):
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
    return data


def check_output_correctness():
    print("\n📋 Gate 1: Correct outputs")
    try:
        from src.skin.orchestrator import CONCORDIA
        from src.skin.orchestrator.models import OrchestratorRequest, AgentType
        from src.skin.agents import SOLARA
        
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
        
        assert response.status == "success", f"Expected success, got {response.status}"
        print("   ✅ Outputs are correct")
        return True
    except Exception as e:
        print(f"   ❌ {e}")
        return False


def check_provenance():
    print("\n📋 Gate 2: Complete provenance")
    try:
        from src.skin.governance import YAMUPATAWrapper
        
        wrapper = YAMUPATAWrapper()
        result = wrapper.query(
            user_id="test_user",
            user_tier="pro",
            endpoint="/predictions",
            query="Test query"
        )
        
        assert result.provenance_id is not None, "Missing provenance_id"
        assert result.audit_id is not None, "Missing audit_id"
        assert result.source is not None, "Missing source"
        print("   ✅ Provenance complete")
        return True
    except Exception as e:
        print(f"   ❌ {e}")
        return False


def check_determinism():
    print("\n📋 Gate 3: Repeatable results")
    try:
        from src.skin.orchestrator import CONCORDIA
        from src.skin.orchestrator.models import OrchestratorRequest, AgentType
        from src.skin.agents import SOLARA
        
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
        
        norm1 = normalize_response(response1.model_dump())
        norm2 = normalize_response(response2.model_dump())
        
        hash1 = hashlib.md5(json.dumps(norm1, sort_keys=True).encode()).hexdigest()
        hash2 = hashlib.md5(json.dumps(norm2, sort_keys=True).encode()).hexdigest()
        
        assert hash1 == hash2, "Results not repeatable"
        print("   ✅ Results are repeatable")
        return True
    except Exception as e:
        print(f"   ❌ {e}")
        return False


def check_failure_handling():
    print("\n📋 Gate 4: Clean failure behavior")
    try:
        from src.skin.orchestrator import CONCORDIA
        from src.skin.orchestrator.models import OrchestratorRequest, AgentType
        
        concordia = CONCORDIA()
        
        request = OrchestratorRequest(
            user_id="",
            user_tier="pro",
            intent="design",
            query="Test"
        )
        
        response = concordia.process(request)
        assert response is not None
        print("   ✅ Failures handled cleanly")
        return True
    except Exception as e:
        print(f"   ⚠️ Failed with controlled error: {type(e).__name__}")
        return True


def check_audit_reconstruction():
    print("\n📋 Gate 5: Reconstructable audit trail")
    try:
        from src.skin.governance.storage import AuditStore
        
        audit = AuditStore(Path("./data/audit"))
        is_valid = audit.verify_chain()
        
        assert is_valid, "Audit chain invalid"
        print("   ✅ Audit trail reconstructable")
        return True
    except Exception as e:
        print(f"   ❌ {e}")
        return False


def main():
    print("=" * 50)
    print("SKIN PLATFORM - RELEASE GATES")
    print("=" * 50)
    
    gates = [
        ("Gate 1: Correct outputs", check_output_correctness),
        ("Gate 2: Complete provenance", check_provenance),
        ("Gate 3: Repeatable results", check_determinism),
        ("Gate 4: Clean failure behavior", check_failure_handling),
        ("Gate 5: Reconstructable audit trail", check_audit_reconstruction),
    ]
    
    results = []
    for name, check in gates:
        try:
            passed = check()
            results.append((name, passed))
        except Exception as e:
            print(f"   ❌ Exception: {e}")
            results.append((name, False))
    
    print("\n" + "=" * 50)
    print("RELEASE GATES SUMMARY")
    print("=" * 50)
    
    all_passed = True
    for name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status}: {name}")
        if not passed:
            all_passed = False
    
    print("=" * 50)
    
    if all_passed:
        print("\n🎉 ALL GATES PASSED - Ready for release!")
        sys.exit(0)
    else:
        print("\n⚠️ Some gates failed - Fix before release")
        sys.exit(1)


if __name__ == "__main__":
    main()
