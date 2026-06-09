#!/usr/bin/env python3
"""Quick verification of learning loop components."""

import sys
from pathlib import Path

sys.path.insert(0, '/mnt/c/Users/moust/Documents/skin/platform')

print("=" * 60)
print("🔍 VERIFYING LEARNING LOOP COMPONENTS")
print("=" * 60)

# 1. Check imports
print("\n📦 1. Checking imports...")
try:
    from src.skin.learning import (
        AuditableLearningLoop,
        LessonsDatabase,
        FeedbackCollector,
        PatternLearner,
        RecommendationEngine,
        Lesson,
        LessonType,
        LessonStatus,
        Feedback
    )
    print("   ✅ All imports successful")
except Exception as e:
    print(f"   ❌ Import failed: {e}")
    sys.exit(1)

# 2. Check database initialization
print("\n🗄️ 2. Initializing databases...")
try:
    loop = AuditableLearningLoop()
    print(f"   ✅ Lessons DB: {loop.lessons.storage_path}")
    print(f"   ✅ Feedback DB: {loop.feedback.storage_path}")
    print(f"   ✅ Learning log: {loop._learning_log}")
except Exception as e:
    print(f"   ❌ Initialization failed: {e}")

# 3. Check file structure
print("\n📁 3. Checking file structure...")
base = Path("/mnt/c/Users/moust/Documents/skin/platform")
dirs = [
    "src/skin/learning",
    "data/learning/lessons",
    "data/learning/feedback"
]
for d in dirs:
    path = base / d
    if path.exists():
        print(f"   ✅ {d}")
    else:
        print(f"   ❌ {d} missing")

# 4. Check existing agent integration
print("\n🤖 4. Checking agent files...")
agent_files = [
    "src/skin/agents/solara.py",
    "src/skin/agents/sentius.py",
    "src/skin/agents/vigilis.py"
]
for af in agent_files:
    path = base / af
    if path.exists():
        # Check if learning_loop is imported
        with open(path) as f:
            content = f.read()
            if "learning_loop" in content or "AuditableLearningLoop" in content:
                print(f"   ✅ {af} (learning loop integrated)")
            else:
                print(f"   ⚠️ {af} (exists, needs learning loop integration)")
    else:
        print(f"   ❌ {af} (not found)")

print("\n" + "=" * 60)
print("✅ Verification complete")
print("=" * 60)
