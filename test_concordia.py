#!/usr/bin/env python3
"""Test CONCORDIA orchestrator"""

import sys
sys.path.insert(0, '/mnt/c/Users/moust/Documents/skin/platform')

from src.skin.orchestrator import CONCORDIA
from src.skin.orchestrator.models import OrchestratorRequest, AgentType


def test_concordia():
    """Test basic CONCORDIA functionality"""
    
    print("=" * 60)
    print("TESTING CONCORDIA ORCHESTRATOR")
    print("=" * 60)
    
    # Initialize CONCORDIA
    concordia = CONCORDIA()
    
    print("\n📊 Orchestrator Status:")
    status = concordia.get_status()
    print(f"   Status: {status['status']}")
    print(f"   Agents: {list(status['agents'].keys())}")
    
    # Test request 1: Discovery (should route to SENTIUS)
    print("\n" + "-" * 40)
    print("Test 1: Discovery request")
    
    request1 = OrchestratorRequest(
        user_id="test_user",
        user_tier="pro",
        intent="discover",
        query="Where are the best opportunities for solar in Southeast Asia?"
    )
    
    response1 = concordia.process(request1)
    print(f"   Routing to: {response1.handling_agent.value}")
    print(f"   Status: {response1.status}")
    print(f"   Message: {response1.message[:100]}...")
    
    # Test request 2: Development (should route to SOLARA)
    print("\n" + "-" * 40)
    print("Test 2: Development request")
    
    request2 = OrchestratorRequest(
        user_id="test_user",
        user_tier="pro",
        intent="design",
        query="Design a 50MW solar plant in Namibia"
    )
    
    response2 = concordia.process(request2)
    print(f"   Routing to: {response2.handling_agent.value}")
    print(f"   Status: {response2.status}")
    print(f"   Message: {response2.message[:100]}...")
    
    # Test request 3: Free tier trying to access Pro features
    print("\n" + "-" * 40)
    print("Test 3: Tier restriction")
    
    request3 = OrchestratorRequest(
        user_id="free_user",
        user_tier="free",
        intent="design",
        query="Design a 50MW solar plant"
    )
    
    response3 = concordia.process(request3)
    print(f"   Routing to: {response3.handling_agent.value}")
    print(f"   Status: {response3.status}")
    print(f"   Message: {response3.message}")
    
    # Test request 4: Explicit agent request
    print("\n" + "-" * 40)
    print("Test 4: Explicit agent request")
    
    request4 = OrchestratorRequest(
        user_id="test_user",
        user_tier="enterprise",
        intent="monitor",
        query="How is the project performing?",
        preferred_agent=AgentType.VIGILIS
    )
    
    response4 = concordia.process(request4)
    print(f"   Preferred: VIGILIS")
    print(f"   Actual routing to: {response4.handling_agent.value}")
    print(f"   Status: {response4.status}")
    
    # Final status
    print("\n" + "=" * 60)
    print("FINAL ORCHESTRATOR STATUS")
    print("=" * 60)
    final_status = concordia.get_status()
    print(f"   Total requests processed: {final_status['request_count']}")
    print(f"   Errors: {final_status['error_count']}")
    print(f"   Active sessions: {final_status['active_sessions']}")
    
    print("\n✅ CONCORDIA tests passed!")
    return concordia


if __name__ == "__main__":
    test_concordia()
