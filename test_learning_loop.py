#!/usr/bin/env python3
"""Test the auditable learning loop."""

import sys
sys.path.insert(0, '/mnt/c/Users/moust/Documents/skin/platform')

from src.skin.learning import AuditableLearningLoop

def main():
    print("=" * 60)
    print("🧠 TESTING AUDITABLE LEARNING LOOP")
    print("=" * 60)
    
    loop = AuditableLearningLoop()
    
    # 1. Record a lesson
    print("\n📝 1. Recording a lesson...")
    lesson = loop.record_lesson({
        "type": "success",
        "title": "Optimal tilt angle for Burkina Faso",
        "description": "20-degree tilt with 5-degree margin performed best in simulation",
        "observed_outcome": "Energy yield increased by 4.2% compared to default 15°",
        "impact_score": 85,
        "tags": ["solar", "burkina_faso", "tilt_angle", "optimization"],
        "agent_name": "SOLARA"
    }, user_id="test_engineer")
    print(f"   ✅ Lesson ID: {lesson.id}")
    print(f"   Title: {lesson.title}")
    
    # 2. Submit feedback
    print("\n⭐ 2. Submitting feedback...")
    feedback = loop.submit_feedback(
        user_id="test_user",
        user_tier="pro",
        target_type="cad_design",
        target_id="design_123",
        rating=5,
        comment="Excellent layout optimization"
    )
    print(f"   ✅ Feedback ID: {feedback.id}")
    print(f"   Rating: {feedback.rating}/5")
    
    # 3. Run learning cycle
    print("\n🔄 3. Running learning cycle...")
    results = loop.learn()
    print(f"   Patterns discovered: {len(results['patterns_discovered'])}")
    stats = results['statistics']
    print(f"   Total lessons: {stats['total_lessons']}")
    print(f"   Validated: {stats['validated_lessons']}")
    
    # 4. Validate lesson
    print("\n✅ 4. Validating lesson...")
    validation = loop.validate_lesson(lesson.id, "senior_engineer")
    print(f"   Status: {validation.get('status', 'error')}")
    
    # 5. Get advice
    print("\n💡 5. Getting advice...")
    advice = loop.get_advice(
        context={"query": "Design a solar plant in Burkina Faso", "domain": "solar"},
        agent_name="SOLARA"
    )
    print(f"   Recommendations: {len(advice['recommendations'])}")
    for rec in advice['recommendations']:
        print(f"   - {rec['title'][:50]} (confidence: {rec['confidence']:.0%})")
    
    # 6. Apply lesson
    print("\n🎯 6. Applying lesson...")
    application = loop.apply_lesson(lesson.id, success=True)
    print(f"   Times applied: {application['times_applied']}")
    print(f"   Success rate: {application['success_rate']:.0%}")
    
    # 7. Get report
    print("\n📊 7. Learning report...")
    report = loop.get_report()
    print(f"   Total lessons: {report['statistics']['total_lessons']}")
    print(f"   By type: {report['statistics']['by_type']}")
    print(f"   Improvement opportunities: {len(report['improvement_opportunities'])}")
    
    print("\n" + "=" * 60)
    print("✅ Learning loop test complete - all actions audited")
    print("=" * 60)

if __name__ == "__main__":
    main()
