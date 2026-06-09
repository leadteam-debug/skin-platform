#!/usr/bin/env python3
"""Full integration test for SKIN platform with learning loop."""

import sys
from pathlib import Path

sys.path.insert(0, '/mnt/c/Users/moust/Documents/skin/platform')

print("=" * 70)
print("🧪 SKIN FULL INTEGRATION TEST")
print("=" * 70)

# 1. Test Learning Loop
print("\n📚 1. Testing Learning Loop...")
from src.skin.learning import AuditableLearningLoop

loop = AuditableLearningLoop()

# Record a lesson
lesson = loop.record_lesson({
    "type": "best_practice",
    "title": "Optimal PV module spacing for high latitudes",
    "description": "For locations above 40° latitude, increase row spacing to 4.5m to prevent winter shading",
    "observed_outcome": "Annual yield improved by 7%",
    "impact_score": 90,
    "tags": ["pv", "spacing", "high_latitude", "optimization"]
}, user_id="integration_test")
print(f"   ✅ Lesson recorded: {lesson.id}")

# Submit feedback
feedback = loop.submit_feedback(
    user_id="test_user",
    user_tier="enterprise",
    target_type="simulation",
    target_id="sim_001",
    rating=5,
    comment="Very accurate results"
)
print(f"   ✅ Feedback recorded: {feedback.id}")

# Run learning
results = loop.learn()
print(f"   ✅ Learning cycle complete: {len(results['patterns_discovered'])} patterns")

# 2. Test SOLARA with Learning
print("\n☀️ 2. Testing SOLARA with Learning Loop...")
from src.skin.agents.solara_with_learning import SOLARA, OrchestratorRequest

solara = SOLARA(learning_loop=loop)

# Get advice
advice_request = OrchestratorRequest(
    query="advice for solar design",
    user_id="test_user",
    user_tier="enterprise"
)
advice_result = solara.process(advice_request)
print(f"   ✅ Advice received: {len(advice_result.get('data', {}).get('recommendations', []))} recommendations")

# 3. Test CAD Generation
print("\n🏗️ 3. Testing CAD Generation...")
cad_request = OrchestratorRequest(
    query="generate cad design",
    user_id="test_user",
    user_tier="enterprise",
    project_id="test_integration_project"
)
cad_result = solara.process(cad_request)
if cad_result.get("status") == "success":
    print(f"   ✅ CAD generated: {cad_result.get('data', {}).get('design_id')}")
    print(f"   📁 Files: {list(cad_result.get('data', {}).get('files', {}).keys())}")
else:
    print(f"   ⚠️ CAD result: {cad_result.get('message')}")

# 4. Test Feedback submission via SOLARA
print("\n⭐ 4. Testing Feedback via SOLARA...")
feedback_request = OrchestratorRequest(
    query="submit feedback",
    user_id="test_user",
    user_tier="enterprise",
    data={
        "target_type": "cad_design",
        "target_id": "test_design_123",
        "rating": 5,
        "comment": "Excellent layout optimization"
    }
)
feedback_result = solara.process(feedback_request)
print(f"   ✅ Feedback submitted: {feedback_result.get('data', {}).get('feedback_id')}")

# 5. Get Learning Report
print("\n📊 5. Learning Report...")
report = loop.get_report()
print(f"   Total lessons: {report['statistics']['total_lessons']}")
print(f"   Validated lessons: {report['statistics']['validated_lessons']}")
print(f"   Lesson types: {report['statistics']['by_type']}")

print("\n" + "=" * 70)
print("✅ FULL INTEGRATION TEST COMPLETE")
print("=" * 70)
print("\n📁 Data locations:")
print(f"   Lessons: data/learning/lessons/")
print(f"   Feedback: data/learning/feedback/")
print(f"   Audit: data/learning/learning_log.jsonl")
print(f"   CAD Designs: data/designs/")
print(f"   Audit trail: data/audit/audit.jsonl")
