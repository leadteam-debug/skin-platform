"""Main orchestrator for the auditable learning loop"""

import json
from pathlib import Path
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
import uuid

from .lessons_db import LessonsDatabase, Lesson, LessonType, LessonStatus
from .feedback_collector import FeedbackCollector
from .pattern_learner import PatternLearner
from .recommendation_engine import RecommendationEngine


class AuditableLearningLoop:
    """
    Main learning loop orchestrator.
    Every learning action is auditable and traceable.
    """
    
    def __init__(self, storage_path: Path = Path("./data/learning")):
        self.storage_path = storage_path
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        self.lessons = LessonsDatabase(storage_path / "lessons")
        self.feedback = FeedbackCollector(storage_path / "feedback", self.lessons)
        self.patterns = PatternLearner(self.lessons, self.feedback)
        self.recommendations = RecommendationEngine(self.lessons, self.patterns)
        
        self._learning_log = self.storage_path / "learning_log.jsonl"
        
        print("🧠 Auditable Learning Loop initialized")
    
    def record_lesson(self, outcome: Dict, user_id: str) -> Lesson:
        """Record a lesson learned from project outcome"""
        
        lesson = Lesson(
            id=f"lesson_{uuid.uuid4().hex[:8]}",
            type=LessonType(outcome.get("type", "insight")),
            title=outcome.get("title", "Untitled lesson"),
            description=outcome.get("description", ""),
            observed_outcome=outcome.get("observed_outcome", ""),
            created_by=user_id,
            project_id=outcome.get("project_id"),
            agent_name=outcome.get("agent_name"),
            expected_outcome=outcome.get("expected_outcome"),
            deviation=outcome.get("deviation"),
            root_cause=outcome.get("root_cause"),
            corrective_action=outcome.get("corrective_action"),
            preventive_action=outcome.get("preventive_action"),
            impact_score=outcome.get("impact_score", 0),
            source=outcome.get("source", "human"),
            tags=outcome.get("tags", [])
        )
        
        self.lessons.add(lesson)
        self._log_action("lesson_recorded", {"lesson_id": lesson.id, "user_id": user_id})
        return lesson
    
    def submit_feedback(self, user_id: str, user_tier: str,
                       target_type: str, target_id: str,
                       rating: int, comment: str = None) -> Dict:
        """Submit user feedback"""
        
        feedback = self.feedback.submit(
            user_id=user_id,
            user_tier=user_tier,
            target_type=target_type,
            target_id=target_id,
            rating=rating,
            comment=comment
        )
        
        self._log_action("feedback_submitted", {
            "feedback_id": feedback.id,
            "target_type": target_type,
            "rating": rating
        })
        
        return {"feedback_id": feedback.id, "rating": rating}
    
    def learn(self) -> Dict:
        """Run the learning loop"""
        
        start_time = datetime.now(timezone.utc)
        new_patterns = self.patterns.discover_patterns()
        recommendations = self.recommendations.generate({"scope": "all"})
        
        self._log_action("learning_cycle_completed", {
            "patterns_discovered": len(new_patterns),
            "recommendations_generated": len(recommendations)
        })
        
        return {
            "patterns_discovered": new_patterns,
            "recommendations": recommendations,
            "learning_stats": self.lessons.get_statistics()
        }
    
    def get_advice(self, context: Dict, agent_name: str) -> Dict:
        """Get advice based on learned lessons"""
        
        similar = self.lessons.find_similar(context)
        agent_lessons = self.lessons.get_for_agent(agent_name)
        
        advice = {
            "context": context,
            "agent": agent_name,
            "relevant_lessons": [
                {"id": l.id, "title": l.title, "type": l.type.value, "confidence": l.confidence}
                for l in similar[:5]
            ],
            "agent_specific_count": len(agent_lessons),
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        
        self._log_action("advice_requested", {"agent": agent_name})
        return advice
    
    def validate_lesson(self, lesson_id: str, validator_id: str) -> Dict:
        lesson = self.lessons.validate(lesson_id, validator_id)
        if not lesson:
            return {"error": "Lesson not found"}
        self._log_action("lesson_validated", {"lesson_id": lesson_id, "validator_id": validator_id})
        return {"lesson_id": lesson_id, "status": "validated"}
    
    def apply_lesson(self, lesson_id: str, success: bool) -> Dict:
        lesson = self.lessons.record_application(lesson_id, success)
        if not lesson:
            return {"error": "Lesson not found"}
        self._log_action("lesson_applied", {"lesson_id": lesson_id, "success": success})
        return {"lesson_id": lesson_id, "times_applied": lesson.times_applied, "success_rate": lesson.success_rate}
    
    def get_learning_report(self) -> Dict:
        stats = self.lessons.get_statistics()
        return {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "statistics": stats,
            "recent_lessons": [
                {"id": l.id, "title": l.title, "type": l.type.value}
                for l in list(self.lessons._lessons.values())[-10:]
            ]
        }
    
    def _log_action(self, action: str, details: Dict):
        entry = {"timestamp": datetime.now(timezone.utc).isoformat(), "action": action, "details": details}
        with open(self._learning_log, 'a') as f:
            f.write(json.dumps(entry) + '\n')
