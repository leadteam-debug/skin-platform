"""
SKIN Auditable Learning Loop
Continuous improvement without losing trust.

Components:
- lessons_db: Versioned lesson storage with validation workflow
- feedback_collector: User feedback aggregation
- pattern_learner: Pattern discovery from lessons
- recommendation_engine: Context-aware recommendations
- auditable_learning: Main orchestrator

Every learning action is auditable and traceable.
"""

from .lessons_db import LessonsDatabase, Lesson, LessonType, LessonStatus
from .feedback_collector import FeedbackCollector, Feedback
from .pattern_learner import PatternLearner
from .recommendation_engine import RecommendationEngine
from .auditable_learning import AuditableLearningLoop

__all__ = [
    "LessonsDatabase",
    "Lesson",
    "LessonType", 
    "LessonStatus",
    "FeedbackCollector",
    "Feedback",
    "PatternLearner",
    "RecommendationEngine",
    "AuditableLearningLoop",
]

__version__ = "1.0.0"
