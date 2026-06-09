#!/usr/bin/env python3
"""Test SOLARA agent integrated with CONCORDIA"""

import sys
sys.path.insert(0, '/mnt/c/Users/moust/Documents/skin/platform')

from src.skin.orchestrator import CONCORDIA
from src.skin.orchestrator.models import OrchestratorRequest, AgentType
from src.skin.agents import SOLARA


def main():
    print("=" * 60)
    print("TESTING SOLARA + CONCORDIA + YAMUPATA GOVERNANCE")
    print("=" * 60)

    # Initialize SOLARA
    solara = SOLARA()

    # Initialize CONCORDIA and register SOLARA
    concordia = CONCORDIA()
    concordia.register_agent_handler(AgentType.SOLARA, solara.handle)

    print("\n✅ SOLARA registered with CONCORDIA")

    # Test various requests
    test_cases = [
        {
            "name": "Technical Simulation",
            "user_tier": "pro",
            "query": "Simulate a 50MW solar plant in Namibia"
        },
        {
            "name": "Financial Analysis",
            "user_tier": "enterprise",
            "query": "What is the IRR for a 50MW solar project at $45/MWh PPA?"
        },
        {
            "name": "CAD Generation",
            "user_tier": "enterprise",
            "query": "Generate CAD layout for 50MW solar plant"
        },
        {
            "name": "Procurement",
            "user_tier": "government",
            "query": "Find suppliers for 50MW solar modules"
        },
        {
            "name": "Tier Restriction",
            "user_tier": "free",
            "query": "Design a 50MW solar plant"
        }
    ]

    for test in test_cases:
        print("\n" + "-" * 40)
        print(f"Test: {test['name']}")
        print(f"User Tier: {test['user_tier']}")

        request = OrchestratorRequest(
            user_id="test_user",
            user_tier=test['user_tier'],
            intent="design",
            query=test['query'],
            preferred_agent=AgentType.SOLARA
        )

        response = concordia.process(request)

        print(f"   Status: {response.status}")
        print(f"   Message: {response.message[:80] if response.message else 'No message'}...")
        
        if response.data:
            if "governance" in response.data:
                gov = response.data["governance"]
                print(f"   Confidence: {gov.get('confidence', 'N/A')}")
                print(f"   Attestation Required: {gov.get('attestation_required', False)}")
            elif "simulation" in response.data:
                print(f"   Simulation Energy: {response.data['simulation'].get('annual_energy_mwh', 'N/A')} MWh")
            elif "financial" in response.data:
                print(f"   IRR: {response.data['financial'].get('irr', 'N/A')}")
            elif "cad" in response.data:
                print(f"   CAD Files: {response.data['cad'].get('files', [])}")
        elif response.status == "requires_upgrade":
            print(f"   Upgrade needed: {response.message}")

    print("\n" + "=" * 60)
    print("✅ SOLARA + CONCORDIA + Governance Integration Complete")
    print("=" * 60)

    # Show status
    status = concordia.get_status()
    print(f"\n📊 CONCORDIA Status:")
    print(f"   Total requests: {status['request_count']}")
    print(f"   Agents: {list(status['agents'].keys())}")


if __name__ == "__main__":
    main()
