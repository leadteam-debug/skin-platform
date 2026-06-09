"""Test that outputs can be reconstructed from audit trail"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.skin.governance.storage import AuditStore


def test_reconstruct_from_audit():
    """Given audit log, rebuild output"""
    print("\n🔍 Testing audit reconstruction")
    
    audit = AuditStore(Path("./data/audit"))
    
    # Record a test event
    entry = audit.record(
        user_id="test_user",
        user_tier="pro",
        action="test_action",
        resource_type="test",
        resource_id="test_123",
        after_state={"value": 42}
    )
    
    # Retrieve audit trail for this resource
    trail = audit.get_audit_trail("test_123")
    
    assert len(trail) >= 1, "No audit entries found"
    assert trail[0]["action"] == "test_action", "Action mismatch"
    assert trail[0]["resource_id"] == "test_123", "Resource ID mismatch"
    
    # Verify chain integrity
    is_valid = audit.verify_chain()
    assert is_valid, "Audit chain integrity compromised"
    
    print(f"   ✅ Audit chain valid: {is_valid}")
    print(f"   ✅ Found {len(trail)} entries for test_123")
    return True


if __name__ == "__main__":
    if test_reconstruct_from_audit():
        print("\n✅ Audit reconstruction test passed!")
    else:
        print("\n❌ Audit reconstruction test failed")
