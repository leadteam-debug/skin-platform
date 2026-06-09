#!/usr/bin/env python3
"""Simple test of learning loop (independent of other modules)"""

import sys
from pathlib import Path

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent))

# Direct import of learning module (bypassing core models)
import importlib.util

# Load learning module directly
learning_path = Path("src/skin/learning/__init__.py")
if learning_path.exists():
    spec = importlib.util.spec_from_file_location("learning", learning_path)
    learning = importlib.util.module_from_spec(spec)
    sys.modules["learning"] = learning
    spec.loader.exec_module(learning)
    
    print("=" * 60)
    print("🧠 TESTING AUDITABLE LEARNING LOOP")
    print("=" * 60)
    
    # Initialize learning loop
    loop = learning.AuditableLearningLoop()
    print("\n✅ Learning loop initialized")
    
    # Record a lesson
    print("\n📝 Recording lesson...")
    lesson = loop.record_lesson({
        "type": "insight",
        "title": "Optimal panel tilt for high-latitude sites",
        "description": "35-degree tilt maximizes winter production",
        "observed_outcome": "15% better winter performance",
        "impact_score": 75,
        "tags": ["solar", "tilt", "high-latitude"]
    }, user_id="test_engineer")
    print(f"   Lesson ID: {lesson.id}")
    
    # Submit feedback
    print("\n⭐ Submitting feedback...")
    feedback = loop.submit_feedback(
        user_id="test_user",
        user_tier="pro",
        target_type="simulation",
        target_id="sim_001",
        rating=5,
        comment="Very accurate!"
    )
    print(f"   Feedback recorded: rating {feedback['rating']}")
    
    # Get learning report
    print("\n📊 Learning report...")
    report = loop.get_learning_report()
    print(f"   Total lessons: {report['statistics']['total_lessons']}")
    print(f"   By type: {report['statistics']['by_type']}")
    
    # Get advice
    print("\n💡 Getting advice...")
    advice = loop.get_advice(
        context={"query": "Design a solar plant in northern region"},
        agent_name="SOLARA"
    )
    print(f"   Relevant lessons: {len(advice['relevant_lessons'])}")
    if advice['relevant_lessons']:
        print(f"   First lesson: {advice['relevant_lessons'][0]['title']}")
    
    print("\n" + "=" * 60)
    print("✅ Learning loop test complete!")
    print("=" * 60)
else:
    print("❌ Learning module not found")
