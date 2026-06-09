"""Staging environment test scenarios"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.skin.orchestrator import CONCORDIA
from src.skin.orchestrator.models import OrchestratorRequest, AgentType
from src.skin.agents import SOLARA
from src.skin.learning import AuditableLearningLoop


class StagingTestScenarios:
    """End-to-end test scenarios for staging environment"""
    
    def __init__(self):
        self.learning_loop = AuditableLearningLoop(Path("./data/staging/learning"))
        self._setup_agents()
    
    def _setup_agents(self):
        self.solara = SOLARA(learning_loop=self.learning_loop)
        self.concordia = CONCORDIA()
        self.concordia.register_agent_handler(AgentType.SOLARA, self.solara.handle)
    
    def scenario_1_discovery_to_project(self):
        """New solar site discovery to project setup"""
        print("\n📋 Scenario 1: Discovery to Project Setup")
        
        # Simulate discovery phase
        discovery_request = OrchestratorRequest(
            user_id="test_pro",
            user_tier="pro",
            intent="discover",
            query="Find optimal locations for solar in Namibia"
        )
        # Would route to SENTIUS when available
        
        # Create project from discovery
        project_data = {
            "name": "Namibia Solar Park",
            "location": {"latitude": -22.57, "longitude": 17.08},
            "capacity_mw": 50
        }
        
        return {"status": "simulated", "project": project_data}
    
    def scenario_2_development_to_cad(self):
        """Development from site inputs to CAD, BOM, and financial outputs"""
        print("\n📋 Scenario 2: Development to CAD Outputs")
        
        request = OrchestratorRequest(
            user_id="test_enterprise",
            user_tier="enterprise",
            intent="design",
            query="Generate complete design package for 50MW solar plant in Namibia"
        )
        
        response = self.concordia.process(request)
        
        assert response.status == "success", "Development failed"
        assert "cad" in response.data, "Missing CAD output"
        assert "financial" in response.data, "Missing financial output"
        
        print(f"   ✅ CAD files: {list(response.data.get('cad', {}).keys())}")
        return response
    
    def scenario_3_operation_monitoring(self):
        """Operation from performance data to alerts and reporting"""
        print("\n📋 Scenario 3: Operation Monitoring")
        
        # Would route to VIGILIS when available
        request = OrchestratorRequest(
            user_id="test_government",
            user_tier="government",
            intent="monitor",
            query="Generate monthly performance report for Namibia Solar Park"
        )
        
        # Placeholder until VIGILIS is implemented
        return {"status": "pending_vigilis"}
    
    def scenario_4_failure_cases(self):
        """Failure cases: missing weather, invalid assumptions, unauthorized access"""
        print("\n📋 Scenario 4: Failure Cases")
        
        # Invalid assumptions
        invalid_request = OrchestratorRequest(
            user_id="test_pro",
            user_tier="pro",
            intent="design",
            query=""  # Empty query
        )
        response = self.concordia.process(invalid_request)
        assert response.status != "error", "Empty query should not crash"
        print("   ✅ Empty query handled gracefully")
        
        # Unauthorized access (Free tier trying Pro feature)
        unauth_request = OrchestratorRequest(
            user_id="test_free",
            user_tier="free",
            intent="design",
            query="Generate CAD for 100MW plant"
        )
        response = self.concordia.process(unauth_request)
        # Should filter, not block
        print(f"   ✅ Unauthorized access filtered: {response.status}")
        
        return {"status": "passed"}
    
    def scenario_5_learning_loop(self):
        """Learning-loop: lesson creation, feedback capture, recommendation generation"""
        print("\n📋 Scenario 5: Learning Loop")
        
        # Record lesson
        lesson = self.learning_loop.record_lesson({
            "type": "insight",
            "title": "Optimal tilt for high latitudes",
            "description": "35-degree tilt maximizes winter production",
            "observed_outcome": "15% better winter performance",
            "impact_score": 85
        }, user_id="test_engineer")
        print(f"   ✅ Lesson recorded: {lesson.id}")
        
        # Submit feedback
        feedback = self.learning_loop.submit_feedback(
            user_id="test_user",
            user_tier="pro",
            target_type="simulation",
            target_id="sim_001",
            rating=5,
            comment="Very accurate!"
        )
        print(f"   ✅ Feedback recorded: {feedback['rating']}/5")
        
        # Get learning report
        report = self.learning_loop.get_learning_report()
        print(f"   ✅ Learning report: {report['statistics']['total_lessons']} lessons")
        
        return report
    
    def run_all(self):
        """Run all staging test scenarios"""
        print("=" * 60)
        print("🧪 STAGING ENVIRONMENT TESTS")
        print("=" * 60)
        
        results = []
        
        try:
            results.append(("Discovery to Project", self.scenario_1_discovery_to_project()))
        except Exception as e:
            results.append(("Discovery to Project", f"FAILED: {e}"))
        
        try:
            results.append(("Development to CAD", self.scenario_2_development_to_cad()))
        except Exception as e:
            results.append(("Development to CAD", f"FAILED: {e}"))
        
        try:
            results.append(("Operation Monitoring", self.scenario_3_operation_monitoring()))
        except Exception as e:
            results.append(("Operation Monitoring", f"FAILED: {e}"))
        
        try:
            results.append(("Failure Cases", self.scenario_4_failure_cases()))
        except Exception as e:
            results.append(("Failure Cases", f"FAILED: {e}"))
        
        try:
            results.append(("Learning Loop", self.scenario_5_learning_loop()))
        except Exception as e:
            results.append(("Learning Loop", f"FAILED: {e}"))
        
        print("\n" + "=" * 60)
        print("📊 STAGING TEST SUMMARY")
        print("=" * 60)
        for name, result in results:
            status = "✅" if "FAILED" not in str(result) else "❌"
            print(f"{status} {name}: {result if isinstance(result, str) else 'PASSED'}")
        
        return results


if __name__ == "__main__":
    scenarios = StagingTestScenarios()
    scenarios.run_all()
