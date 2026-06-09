"""End-to-end test across all three layers"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.skin.orchestrator import CONCORDIA
from src.skin.orchestrator.models import OrchestratorRequest, AgentType
from src.skin.agents import SOLARA, SENTIUS, VIGILIS
from src.skin.learning import AuditableLearningLoop


def test_end_to_end():
    print("=" * 60)
    print("🚀 END-TO-END TEST: Discovery → Development → Operation")
    print("=" * 60)
    
    learning = AuditableLearningLoop(Path("./data/staging/learning"))
    
    solara = SOLARA(learning_loop=learning)
    sentius = SENTIUS(learning_loop=learning)
    vigilis = VIGILIS(learning_loop=learning)
    
    concordia = CONCORDIA()
    concordia.register_agent_handler(AgentType.SOLARA, solara.handle)
    concordia.register_agent_handler(AgentType.SENTIUS, sentius.handle)
    concordia.register_agent_handler(AgentType.VIGILIS, vigilis.handle)
    
    # Phase 1: Discovery (SENTIUS)
    print("\n📡 PHASE 1: Discovery - SENTIUS")
    discovery_request = OrchestratorRequest(
        user_id="test_enterprise",
        user_tier="enterprise",
        intent="discover",
        query="Opportunities in Southeast Asia",
        preferred_agent=AgentType.SENTIUS
    )
    discovery_response = concordia.process(discovery_request)
    print(f"   Status: {discovery_response.status}")
    
    # Phase 2: Development (SOLARA)
    print("\n🔧 PHASE 2: Development - SOLARA")
    dev_request = OrchestratorRequest(
        user_id="test_enterprise",
        user_tier="enterprise",
        intent="design",
        query="Design a 50MW solar plant",
        preferred_agent=AgentType.SOLARA
    )
    dev_response = concordia.process(dev_request)
    print(f"   Status: {dev_response.status}")
    
    # Phase 3: Operation (VIGILIS)
    print("\n📊 PHASE 3: Operation - VIGILIS")
    ops_request = OrchestratorRequest(
        user_id="test_government",
        user_tier="government",
        intent="monitor",
        query="Monthly performance report",
        preferred_agent=AgentType.VIGILIS
    )
    ops_response = concordia.process(ops_request)
    print(f"   Status: {ops_response.status}")
    
    print("\n" + "=" * 60)
    print("📊 E2E TEST SUMMARY")
    print("=" * 60)
    print(f"✅ Discovery: {discovery_response.status}")
    print(f"✅ Development: {dev_response.status}")
    print(f"✅ Operation: {ops_response.status}")
    
    all_passed = all([
        discovery_response.status == "success",
        dev_response.status == "success",
        ops_response.status == "success"
    ])
    
    return all_passed


if __name__ == "__main__":
    success = test_end_to_end()
    sys.exit(0 if success else 1)
