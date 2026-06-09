#!/usr/bin/env python3
"""
SKIN Learning Loop - Complete Integration & Verification Script
Merges learning capabilities with existing CAD, Governance, and Agent layers.

Usage:
    python3 integrate_learning_loop.py
    python3 integrate_learning_loop.py --path /path/to/skin/platform
"""

import os
import sys
import json
import hashlib
from pathlib import Path
from datetime import datetime, timezone
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from enum import Enum
import uuid

# ============================================================
# FILE CONTENTS - LEARNING MODULE
# ============================================================

LEARNING_INIT = '''"""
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
'''

LESSONS_DB = '''"""
Lessons learned database - auditable, traceable, versioned.
Every lesson is immutable, with updates creating new versions.
"""

import json
import hashlib
from pathlib import Path
from datetime import datetime, timezone
from typing import Optional, List, Dict, Any
from enum import Enum
from dataclasses import dataclass, field
import uuid


class LessonType(str, Enum):
    SUCCESS = "success"
    FAILURE = "failure"
    CORRECTION = "correction"
    INSIGHT = "insight"
    WARNING = "warning"
    BEST_PRACTICE = "best_practice"


class LessonStatus(str, Enum):
    DRAFT = "draft"
    VALIDATED = "validated"
    APPLIED = "applied"
    OBSOLETE = "obsolete"
    DEPRECATED = "deprecated"


@dataclass
class Lesson:
    """Single lesson learned - fully auditable and immutable once committed"""
    
    id: str
    type: LessonType
    title: str
    description: str
    
    # Context
    project_id: Optional[str] = None
    scenario_id: Optional[str] = None
    assumption_bundle_id: Optional[str] = None
    design_artifact_id: Optional[str] = None
    agent_name: Optional[str] = None
    
    # What happened
    observed_outcome: str = ""
    expected_outcome: Optional[str] = None
    deviation: Optional[str] = None
    
    # Root cause
    root_cause: Optional[str] = None
    contributing_factors: List[str] = field(default_factory=list)
    
    # Resolution
    corrective_action: Optional[str] = None
    preventive_action: Optional[str] = None
    
    # Metrics
    impact_score: float = 0.0
    confidence: float = 1.0
    times_applied: int = 0
    success_rate: float = 0.0
    
    # Provenance
    created_by: str
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    validated_by: Optional[str] = None
    validated_at: Optional[datetime] = None
    source: str = "human"
    
    # Version control
    status: LessonStatus = LessonStatus.DRAFT
    version: int = 1
    parent_lesson_id: Optional[str] = None
    update_reason: Optional[str] = None
    
    # Classification
    tags: List[str] = field(default_factory=list)
    
    def compute_hash(self) -> str:
        """Compute cryptographic hash for audit trail"""
        content = json.dumps({
            "id": self.id,
            "type": self.type.value,
            "title": self.title,
            "version": self.version,
            "parent_lesson_id": self.parent_lesson_id
        }, sort_keys=True)
        return hashlib.sha256(content.encode()).hexdigest()[:16]
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "type": self.type.value,
            "title": self.title,
            "description": self.description,
            "project_id": self.project_id,
            "scenario_id": self.scenario_id,
            "assumption_bundle_id": self.assumption_bundle_id,
            "design_artifact_id": self.design_artifact_id,
            "agent_name": self.agent_name,
            "observed_outcome": self.observed_outcome,
            "expected_outcome": self.expected_outcome,
            "deviation": self.deviation,
            "root_cause": self.root_cause,
            "contributing_factors": self.contributing_factors,
            "corrective_action": self.corrective_action,
            "preventive_action": self.preventive_action,
            "impact_score": self.impact_score,
            "confidence": self.confidence,
            "times_applied": self.times_applied,
            "success_rate": self.success_rate,
            "created_by": self.created_by,
            "created_at": self.created_at.isoformat(),
            "validated_by": self.validated_by,
            "validated_at": self.validated_at.isoformat() if self.validated_at else None,
            "source": self.source,
            "status": self.status.value,
            "version": self.version,
            "parent_lesson_id": self.parent_lesson_id,
            "update_reason": self.update_reason,
            "tags": self.tags,
            "hash": self.compute_hash()
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> "Lesson":
        return cls(
            id=data["id"],
            type=LessonType(data["type"]),
            title=data["title"],
            description=data["description"],
            project_id=data.get("project_id"),
            scenario_id=data.get("scenario_id"),
            assumption_bundle_id=data.get("assumption_bundle_id"),
            design_artifact_id=data.get("design_artifact_id"),
            agent_name=data.get("agent_name"),
            observed_outcome=data.get("observed_outcome", ""),
            expected_outcome=data.get("expected_outcome"),
            deviation=data.get("deviation"),
            root_cause=data.get("root_cause"),
            contributing_factors=data.get("contributing_factors", []),
            corrective_action=data.get("corrective_action"),
            preventive_action=data.get("preventive_action"),
            impact_score=data.get("impact_score", 0),
            confidence=data.get("confidence", 1.0),
            times_applied=data.get("times_applied", 0),
            success_rate=data.get("success_rate", 0),
            created_by=data.get("created_by", "system"),
            created_at=datetime.fromisoformat(data["created_at"]) if data.get("created_at") else datetime.now(timezone.utc),
            validated_by=data.get("validated_by"),
            validated_at=datetime.fromisoformat(data["validated_at"]) if data.get("validated_at") else None,
            source=data.get("source", "human"),
            status=LessonStatus(data.get("status", "draft")),
            version=data.get("version", 1),
            parent_lesson_id=data.get("parent_lesson_id"),
            update_reason=data.get("update_reason"),
            tags=data.get("tags", [])
        )


class LessonsDatabase:
    """Auditable lessons learned database."""
    
    def __init__(self, storage_path: Path = Path("./data/lessons")):
        self.storage_path = storage_path
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self._lessons: Dict[str, Lesson] = {}
        self._load_all()
    
    def _load_all(self):
        for file_path in self.storage_path.glob("*.json"):
            try:
                with open(file_path) as f:
                    data = json.load(f)
                lesson = Lesson.from_dict(data)
                self._lessons[lesson.id] = lesson
            except Exception as e:
                print(f"Warning: Could not load {file_path}: {e}")
    
    def add(self, lesson: Lesson) -> Lesson:
        self._lessons[lesson.id] = lesson
        self._save(lesson)
        return lesson
    
    def get(self, lesson_id: str) -> Optional[Lesson]:
        return self._lessons.get(lesson_id)
    
    def update(self, lesson_id: str, updates: Dict, updated_by: str, reason: str) -> Optional[Lesson]:
        old = self._lessons.get(lesson_id)
        if not old:
            return None
        
        new = Lesson(
            id=f"{old.id}_v{old.version + 1}",
            type=updates.get("type", old.type),
            title=updates.get("title", old.title),
            description=updates.get("description", old.description),
            project_id=updates.get("project_id", old.project_id),
            scenario_id=updates.get("scenario_id", old.scenario_id),
            assumption_bundle_id=updates.get("assumption_bundle_id", old.assumption_bundle_id),
            design_artifact_id=updates.get("design_artifact_id", old.design_artifact_id),
            agent_name=updates.get("agent_name", old.agent_name),
            observed_outcome=updates.get("observed_outcome", old.observed_outcome),
            expected_outcome=updates.get("expected_outcome", old.expected_outcome),
            deviation=updates.get("deviation", old.deviation),
            root_cause=updates.get("root_cause", old.root_cause),
            contributing_factors=updates.get("contributing_factors", old.contributing_factors),
            corrective_action=updates.get("corrective_action", old.corrective_action),
            preventive_action=updates.get("preventive_action", old.preventive_action),
            impact_score=updates.get("impact_score", old.impact_score),
            confidence=updates.get("confidence", old.confidence),
            times_applied=old.times_applied,
            success_rate=old.success_rate,
            created_by=old.created_by,
            created_at=old.created_at,
            validated_by=updates.get("validated_by", old.validated_by),
            validated_at=updates.get("validated_at", old.validated_at),
            source=updates.get("source", old.source),
            status=updates.get("status", old.status),
            version=old.version + 1,
            parent_lesson_id=old.id,
            update_reason=reason,
            tags=updates.get("tags", old.tags)
        )
        
        self._lessons[new.id] = new
        self._save(new)
        
        old.status = LessonStatus.OBSOLETE
        self._save(old)
        
        return new
    
    def validate(self, lesson_id: str, validated_by: str) -> Optional[Lesson]:
        lesson = self._lessons.get(lesson_id)
        if not lesson:
            return None
        
        lesson.status = LessonStatus.VALIDATED
        lesson.validated_by = validated_by
        lesson.validated_at = datetime.now(timezone.utc)
        self._save(lesson)
        return lesson
    
    def record_application(self, lesson_id: str, success: bool) -> Optional[Lesson]:
        lesson = self._lessons.get(lesson_id)
        if not lesson:
            return None
        
        lesson.times_applied += 1
        total_success = lesson.success_rate * (lesson.times_applied - 1) + (1 if success else 0)
        lesson.success_rate = total_success / lesson.times_applied
        lesson.status = LessonStatus.APPLIED
        
        self._save(lesson)
        return lesson
    
    def find_similar(self, context: Dict, limit: int = 10) -> List[Lesson]:
        context_text = f"{context.get('query', '')} {context.get('agent', '')} {context.get('domain', '')}".lower()
        
        relevant = []
        for lesson in self._lessons.values():
            if lesson.status not in [LessonStatus.VALIDATED, LessonStatus.APPLIED]:
                continue
            
            lesson_text = f"{lesson.title} {lesson.description} {' '.join(lesson.tags)}".lower()
            if any(word in lesson_text for word in context_text.split()[:5]):
                relevant.append(lesson)
        
        return sorted(relevant, key=lambda x: x.impact_score, reverse=True)[:limit]
    
    def get_by_project(self, project_id: str) -> List[Lesson]:
        return [l for l in self._lessons.values() if l.project_id == project_id]
    
    def get_by_agent(self, agent_name: str) -> List[Lesson]:
        return [l for l in self._lessons.values() if l.agent_name == agent_name]
    
    def get_statistics(self) -> Dict:
        total = len(self._lessons)
        validated = sum(1 for l in self._lessons.values() if l.status == LessonStatus.VALIDATED)
        applied = sum(1 for l in self._lessons.values() if l.times_applied > 0)
        
        return {
            "total_lessons": total,
            "validated_lessons": validated,
            "applied_lessons": applied,
            "by_type": {t.value: sum(1 for l in self._lessons.values() if l.type == t) for t in LessonType},
            "by_agent": {a: sum(1 for l in self._lessons.values() if l.agent_name == a) 
                        for a in set(l.agent_name for l in self._lessons.values() if l.agent_name)}
        }
    
    def _save(self, lesson: Lesson):
        file_path = self.storage_path / f"{lesson.id}.json"
        with open(file_path, 'w') as f:
            json.dump(lesson.to_dict(), f, indent=2)
'''

FEEDBACK_COLLECTOR = '''"""
Feedback collector - aggregates user feedback to drive improvement.
"""

import json
from pathlib import Path
from datetime import datetime, timezone
from typing import Optional, Dict, Any, List
from dataclasses import dataclass, field
import uuid


@dataclass
class Feedback:
    id: str
    user_id: str
    user_tier: str
    target_type: str
    target_id: str
    rating: int
    comment: Optional[str] = None
    helpful: Optional[bool] = None
    accurate: Optional[bool] = None
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    context: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "user_tier": self.user_tier,
            "target_type": self.target_type,
            "target_id": self.target_id,
            "rating": self.rating,
            "comment": self.comment,
            "helpful": self.helpful,
            "accurate": self.accurate,
            "timestamp": self.timestamp.isoformat(),
            "context": self.context
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> "Feedback":
        return cls(
            id=data["id"],
            user_id=data["user_id"],
            user_tier=data["user_tier"],
            target_type=data["target_type"],
            target_id=data["target_id"],
            rating=data["rating"],
            comment=data.get("comment"),
            helpful=data.get("helpful"),
            accurate=data.get("accurate"),
            timestamp=datetime.fromisoformat(data["timestamp"]),
            context=data.get("context", {})
        )


class FeedbackCollector:
    def __init__(self, storage_path: Path = Path("./data/feedback"), lessons_db=None):
        self.storage_path = storage_path
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self.lessons_db = lessons_db
        self._feedback: List[Feedback] = []
        self._load_all()
    
    def _load_all(self):
        for file_path in self.storage_path.glob("*.json"):
            try:
                with open(file_path) as f:
                    data = json.load(f)
                self._feedback.append(Feedback.from_dict(data))
            except Exception as e:
                print(f"Warning: Could not load {file_path}: {e}")
    
    def submit(self, user_id: str, user_tier: str, target_type: str,
               target_id: str, rating: int, comment: str = None,
               helpful: bool = None, accurate: bool = None,
               context: Dict = None) -> Feedback:
        
        feedback = Feedback(
            id=f"fb_{uuid.uuid4().hex[:8]}",
            user_id=user_id,
            user_tier=user_tier,
            target_type=target_type,
            target_id=target_id,
            rating=rating,
            comment=comment,
            helpful=helpful,
            accurate=accurate,
            context=context or {}
        )
        
        self._feedback.append(feedback)
        self._save(feedback)
        
        # Auto-create lesson from negative feedback
        if rating <= 2 and self.lessons_db:
            self._create_lesson_from_feedback(feedback)
        
        return feedback
    
    def _create_lesson_from_feedback(self, feedback: Feedback):
        from .lessons_db import Lesson, LessonType, LessonStatus
        
        lesson = Lesson(
            id=f"lesson_{uuid.uuid4().hex[:8]}",
            type=LessonType.CORRECTION,
            title=f"User feedback: {feedback.target_type} improvement needed",
            description=feedback.comment or f"User rated {feedback.target_type} {feedback.rating}/5",
            observed_outcome=f"User feedback indicated dissatisfaction with {feedback.target_type}",
            corrective_action="Review and improve based on feedback",
            impact_score=50,
            confidence=0.7,
            created_by=feedback.user_id,
            source="user_feedback",
            tags=[feedback.target_type, "user_feedback"]
        )
        self.lessons_db.add(lesson)
    
    def get_stats_for_target(self, target_id: str) -> Dict:
        relevant = [f for f in self._feedback if f.target_id == target_id]
        if not relevant:
            return {"count": 0, "avg_rating": 0}
        
        return {
            "count": len(relevant),
            "avg_rating": sum(f.rating for f in relevant) / len(relevant),
            "helpful_count": sum(1 for f in relevant if f.helpful is True),
            "accurate_count": sum(1 for f in relevant if f.accurate is True)
        }
    
    def get_improvement_opportunities(self, min_feedback_count: int = 3) -> List[Dict]:
        by_type = {}
        for f in self._feedback:
            if f.target_type not in by_type:
                by_type[f.target_type] = []
            by_type[f.target_type].append(f)
        
        opportunities = []
        for target_type, feedbacks in by_type.items():
            if len(feedbacks) >= min_feedback_count:
                avg_rating = sum(f.rating for f in feedbacks) / len(feedbacks)
                if avg_rating < 3.5:
                    opportunities.append({
                        "target_type": target_type,
                        "feedback_count": len(feedbacks),
                        "avg_rating": avg_rating,
                        "common_issues": self._extract_common_issues(feedbacks)
                    })
        
        return sorted(opportunities, key=lambda x: x["avg_rating"])
    
    def _extract_common_issues(self, feedbacks: List[Feedback]) -> List[str]:
        issues = []
        keywords = ["inaccurate", "wrong", "error", "missing", "incorrect", "slow", "confusing"]
        for f in feedbacks:
            if f.comment:
                for kw in keywords:
                    if kw in f.comment.lower():
                        issues.append(kw)
        return list(set(issues))[:5]
    
    def _save(self, feedback: Feedback):
        file_path = self.storage_path / f"{feedback.id}.json"
        with open(file_path, 'w') as f:
            json.dump(feedback.to_dict(), f, indent=2)
'''

PATTERN_LEARNER = '''"""
Pattern learner - discovers patterns from lessons and feedback.
"""

import json
from pathlib import Path
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
from collections import defaultdict
import uuid


class PatternLearner:
    def __init__(self, lessons_db=None, feedback_collector=None):
        self.lessons_db = lessons_db
        self.feedback_collector = feedback_collector
        self.patterns: List[Dict] = []
    
    def discover_patterns(self) -> List[Dict]:
        patterns = []
        
        if self.lessons_db:
            patterns.extend(self._analyze_tag_patterns())
            patterns.extend(self._analyze_success_patterns())
        
        if self.feedback_collector:
            patterns.extend(self._analyze_improvement_patterns())
        
        self.patterns = patterns
        return patterns
    
    def _analyze_tag_patterns(self) -> List[Dict]:
        if not self.lessons_db:
            return []
        
        lessons = list(self.lessons_db._lessons.values())
        validated = [l for l in lessons if l.status.value in ["validated", "applied"]]
        
        tag_counts = defaultdict(int)
        for lesson in validated:
            for tag in lesson.tags:
                tag_counts[tag] += 1
        
        patterns = []
        for tag, count in tag_counts.items():
            if count >= 2:
                related = [l for l in validated if tag in l.tags]
                patterns.append({
                    "id": f"pattern_{uuid.uuid4().hex[:8]}",
                    "type": "tag_cluster",
                    "name": f"Lessons related to '{tag}'",
                    "frequency": count,
                    "confidence": min(0.9, count / 10),
                    "source_lessons": [l.id for l in related[:3]],
                    "created_at": datetime.now(timezone.utc).isoformat()
                })
        
        return patterns
    
    def _analyze_success_patterns(self) -> List[Dict]:
        if not self.lessons_db:
            return []
        
        lessons = list(self.lessons_db._lessons.values())
        successes = [l for l in lessons if l.type.value == "success" and l.status.value in ["validated", "applied"]]
        
        patterns = []
        if len(successes) >= 2:
            patterns.append({
                "id": f"pattern_{uuid.uuid4().hex[:8]}",
                "type": "success_cluster",
                "name": f"Successful strategies ({len(successes)} documented)",
                "examples": [{"title": l.title, "outcome": l.observed_outcome[:100]} for l in successes[:3]],
                "confidence": min(0.9, len(successes) / 10),
                "created_at": datetime.now(timezone.utc).isoformat()
            })
        
        return patterns
    
    def _analyze_improvement_patterns(self) -> List[Dict]:
        if not self.feedback_collector:
            return []
        
        opportunities = self.feedback_collector.get_improvement_opportunities()
        patterns = []
        for opp in opportunities:
            patterns.append({
                "id": f"pattern_{uuid.uuid4().hex[:8]}",
                "type": "improvement_need",
                "name": f"Improve {opp['target_type']} (avg rating: {opp['avg_rating']:.1f})",
                "target": opp['target_type'],
                "avg_rating": opp['avg_rating'],
                "feedback_count": opp['feedback_count'],
                "common_issues": opp['common_issues'],
                "created_at": datetime.now(timezone.utc).isoformat()
            })
        
        return patterns
    
    def get_recommendations(self, context: Dict) -> List[Dict]:
        recommendations = []
        context_str = str(context).lower()
        
        for pattern in self.patterns:
            if pattern["type"] == "improvement_need":
                if pattern["target"].lower() in context_str:
                    recommendations.append({
                        "type": "improvement_suggestion",
                        "message": f"Consider improving {pattern['target']} based on user feedback",
                        "details": pattern.get("common_issues", []),
                        "confidence": 0.7
                    })
            
            elif pattern["type"] == "tag_cluster":
                if any(tag in context_str for tag in pattern["name"].lower().split()):
                    recommendations.append({
                        "type": "lesson_recommendation",
                        "message": f"Review lessons about {pattern['name']}",
                        "confidence": pattern["confidence"]
                    })
        
        return recommendations
'''

RECOMMENDATION_ENGINE = '''"""
Recommendation engine - provides contextual advice based on learned patterns.
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass
import uuid


@dataclass
class Recommendation:
    id: str
    type: str
    title: str
    description: str
    confidence: float
    source_lesson_ids: List[str]
    applicable_context: List[str]
    created_at: str


class RecommendationEngine:
    def __init__(self, lessons_db=None, pattern_learner=None):
        self.lessons_db = lessons_db
        self.pattern_learner = pattern_learner
        self.recommendations: List[Recommendation] = []
    
    def generate_for_context(self, context: Dict, agent_name: str) -> List[Recommendation]:
        recommendations = []
        
        # Get pattern-based recommendations
        if self.pattern_learner:
            pattern_recs = self.pattern_learner.get_recommendations(context)
            for rec in pattern_recs:
                recommendations.append(Recommendation(
                    id=f"rec_{uuid.uuid4().hex[:8]}",
                    type=rec["type"],
                    title=rec["message"][:50],
                    description=rec["message"],
                    confidence=rec["confidence"],
                    source_lesson_ids=[],
                    applicable_context=[agent_name],
                    created_at=context.get("timestamp", "")
                ))
        
        # Get lesson-based recommendations
        if self.lessons_db:
            similar = self.lessons_db.find_similar(context, limit=3)
            for lesson in similar:
                recommendations.append(Recommendation(
                    id=f"rec_{uuid.uuid4().hex[:8]}",
                    type="lesson_based",
                    title=lesson.title,
                    description=f"Based on lesson: {lesson.description[:100]}",
                    confidence=lesson.confidence,
                    source_lesson_ids=[lesson.id],
                    applicable_context=[agent_name],
                    created_at=lesson.created_at.isoformat()
                ))
        
        return sorted(recommendations, key=lambda x: x.confidence, reverse=True)[:5]
'''

AUDITABLE_LEARNING = '''"""
Auditable Learning Loop - Main orchestrator.
"""

import json
from pathlib import Path
from datetime import datetime, timezone
from typing import Dict, List, Optional, Any
import uuid

from .lessons_db import LessonsDatabase, Lesson, LessonType, LessonStatus
from .feedback_collector import FeedbackCollector, Feedback
from .pattern_learner import PatternLearner
from .recommendation_engine import RecommendationEngine


class AuditableLearningLoop:
    """Main orchestrator for auditable continuous improvement."""
    
    def __init__(self, storage_path: Path = Path("./data/learning")):
        self.storage_path = storage_path
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        self.lessons = LessonsDatabase(storage_path / "lessons")
        self.feedback = FeedbackCollector(storage_path / "feedback", self.lessons)
        self.patterns = PatternLearner(self.lessons, self.feedback)
        self.recommendations = RecommendationEngine(self.lessons, self.patterns)
        
        self._learning_log = self.storage_path / "learning_log.jsonl"
    
    def record_lesson(self, outcome: Dict, user_id: str) -> Lesson:
        lesson = Lesson(
            id=f"lesson_{uuid.uuid4().hex[:8]}",
            type=LessonType(outcome.get("type", "insight")),
            title=outcome.get("title", "Untitled lesson"),
            description=outcome.get("description", ""),
            project_id=outcome.get("project_id"),
            scenario_id=outcome.get("scenario_id"),
            assumption_bundle_id=outcome.get("assumption_bundle_id"),
            design_artifact_id=outcome.get("design_artifact_id"),
            agent_name=outcome.get("agent_name"),
            observed_outcome=outcome.get("observed_outcome", ""),
            expected_outcome=outcome.get("expected_outcome"),
            deviation=outcome.get("deviation"),
            root_cause=outcome.get("root_cause"),
            contributing_factors=outcome.get("contributing_factors", []),
            corrective_action=outcome.get("corrective_action"),
            preventive_action=outcome.get("preventive_action"),
            impact_score=outcome.get("impact_score", 0),
            created_by=user_id,
            source=outcome.get("source", "human"),
            tags=outcome.get("tags", [])
        )
        
        self.lessons.add(lesson)
        self._log("lesson_recorded", {"lesson_id": lesson.id, "user_id": user_id})
        return lesson
    
    def submit_feedback(self, user_id: str, user_tier: str,
                       target_type: str, target_id: str,
                       rating: int, comment: str = None) -> Feedback:
        feedback = self.feedback.submit(
            user_id=user_id,
            user_tier=user_tier,
            target_type=target_type,
            target_id=target_id,
            rating=rating,
            comment=comment
        )
        
        self._log("feedback_submitted", {
            "feedback_id": feedback.id,
            "target_type": target_type,
            "rating": rating,
            "user_id": user_id
        })
        
        return feedback
    
    def learn(self) -> Dict:
        start = datetime.now(timezone.utc)
        
        new_patterns = self.patterns.discover_patterns()
        
        self._log("learning_cycle_completed", {
            "patterns_discovered": len(new_patterns),
            "duration_ms": (datetime.now(timezone.utc) - start).total_seconds() * 1000
        })
        
        return {
            "patterns_discovered": new_patterns,
            "statistics": self.lessons.get_statistics()
        }
    
    def get_advice(self, context: Dict, agent_name: str) -> Dict:
        recommendations = self.recommendations.generate_for_context(context, agent_name)
        
        advice = {
            "agent": agent_name,
            "recommendations": [
                {
                    "id": r.id,
                    "title": r.title,
                    "description": r.description,
                    "confidence": r.confidence
                }
                for r in recommendations
            ],
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        
        self._log("advice_requested", {"agent": agent_name})
        return advice
    
    def validate_lesson(self, lesson_id: str, validator_id: str) -> Dict:
        lesson = self.lessons.validate(lesson_id, validator_id)
        if not lesson:
            return {"error": "Lesson not found"}
        
        self._log("lesson_validated", {"lesson_id": lesson_id, "validator_id": validator_id})
        return {"lesson_id": lesson_id, "status": "validated"}
    
    def apply_lesson(self, lesson_id: str, success: bool) -> Dict:
        lesson = self.lessons.record_application(lesson_id, success)
        if not lesson:
            return {"error": "Lesson not found"}
        
        self._log("lesson_applied", {"lesson_id": lesson_id, "success": success})
        
        return {
            "lesson_id": lesson_id,
            "times_applied": lesson.times_applied,
            "success_rate": lesson.success_rate
        }
    
    def get_report(self) -> Dict:
        return {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "statistics": self.lessons.get_statistics(),
            "improvement_opportunities": self.feedback.get_improvement_opportunities(),
            "patterns": self.patterns.patterns
        }
    
    def _log(self, action: str, details: Dict):
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "action": action,
            "details": details
        }
        with open(self._learning_log, 'a') as f:
            f.write(json.dumps(entry) + '\\n')
'''

# ============================================================
# INTEGRATION WITH EXISTING AGENTS
# ============================================================

AGENT_INTEGRATION = '''"""
Learning loop integration with SOLARA, SENTIUS, and VIGILIS agents.
Add these methods to existing agent classes.
"""

# Add to src/skin/agents/solara.py:

def _handle_feedback(self, request) -> Dict:
    """Handle user feedback submission."""
    data = request.data or {}
    
    feedback = self.learning_loop.submit_feedback(
        user_id=request.user_id,
        user_tier=request.user_tier,
        target_type=data.get("target_type", "general"),
        target_id=data.get("target_id", ""),
        rating=data.get("rating", 3),
        comment=data.get("comment")
    )
    
    return {
        "status": "success",
        "message": "Feedback recorded. Thank you for helping us improve.",
        "data": {"feedback_id": feedback.id, "rating": feedback.rating}
    }

def _handle_advice(self, request) -> Dict:
    """Get advice based on learned patterns."""
    advice = self.learning_loop.get_advice(
        context={"query": request.query, "user_tier": request.user_tier},
        agent_name="SOLARA"
    )
    
    return {
        "status": "success",
        "message": "Here's what we've learned from similar situations",
        "data": advice
    }

def _handle_lesson(self, request) -> Dict:
    """Record a lesson learned from project outcome."""
    lesson = self.learning_loop.record_lesson(
        outcome=request.data or {},
        user_id=request.user_id
    )
    
    return {
        "status": "success",
        "message": f"Lesson '{lesson.title}' recorded.",
        "data": {"lesson_id": lesson.id}
    }


# Add to SOLARA __init__:
"""
def __init__(self, learning_loop=None):
    ...
    self.learning_loop = learning_loop or AuditableLearningLoop()
"""
'''

# ============================================================
# TEST SCRIPT
# ============================================================

TEST_SCRIPT = '''#!/usr/bin/env python3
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
    print("\\n📝 1. Recording a lesson...")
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
    print("\\n⭐ 2. Submitting feedback...")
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
    print("\\n🔄 3. Running learning cycle...")
    results = loop.learn()
    print(f"   Patterns discovered: {len(results['patterns_discovered'])}")
    stats = results['statistics']
    print(f"   Total lessons: {stats['total_lessons']}")
    print(f"   Validated: {stats['validated_lessons']}")
    
    # 4. Validate lesson
    print("\\n✅ 4. Validating lesson...")
    validation = loop.validate_lesson(lesson.id, "senior_engineer")
    print(f"   Status: {validation.get('status', 'error')}")
    
    # 5. Get advice
    print("\\n💡 5. Getting advice...")
    advice = loop.get_advice(
        context={"query": "Design a solar plant in Burkina Faso", "domain": "solar"},
        agent_name="SOLARA"
    )
    print(f"   Recommendations: {len(advice['recommendations'])}")
    for rec in advice['recommendations']:
        print(f"   - {rec['title'][:50]} (confidence: {rec['confidence']:.0%})")
    
    # 6. Apply lesson
    print("\\n🎯 6. Applying lesson...")
    application = loop.apply_lesson(lesson.id, success=True)
    print(f"   Times applied: {application['times_applied']}")
    print(f"   Success rate: {application['success_rate']:.0%}")
    
    # 7. Get report
    print("\\n📊 7. Learning report...")
    report = loop.get_report()
    print(f"   Total lessons: {report['statistics']['total_lessons']}")
    print(f"   By type: {report['statistics']['by_type']}")
    print(f"   Improvement opportunities: {len(report['improvement_opportunities'])}")
    
    print("\\n" + "=" * 60)
    print("✅ Learning loop test complete - all actions audited")
    print("=" * 60)

if __name__ == "__main__":
    main()
'''

# ============================================================
# GENERATION FUNCTION
# ============================================================

def create_file(path: Path, content: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'w') as f:
        f.write(content)
    print(f"  Created: {path}")


def generate_learning_loop(base_path: Path):
    """Generate complete learning loop module."""
    
    learning_dir = base_path / "src" / "skin" / "learning"
    
    print(f"Generating learning loop at: {learning_dir}")
    
    create_file(learning_dir / "__init__.py", LEARNING_INIT)
    create_file(learning_dir / "lessons_db.py", LESSONS_DB)
    create_file(learning_dir / "feedback_collector.py", FEEDBACK_COLLECTOR)
    create_file(learning_dir / "pattern_learner.py", PATTERN_LEARNER)
    create_file(learning_dir / "recommendation_engine.py", RECOMMENDATION_ENGINE)
    create_file(learning_dir / "auditable_learning.py", AUDITABLE_LEARNING)
    
    # Data directories
    data_dirs = ["data/learning/lessons", "data/learning/feedback", "data/patterns"]
    for dir_name in data_dirs:
        (base_path / dir_name).mkdir(parents=True, exist_ok=True)
        print(f"  Created: {base_path / dir_name}/")
    
    # Test script
    test_path = base_path / "test_learning_loop.py"
    create_file(test_path, TEST_SCRIPT)
    
    print("\n" + "=" * 60)
    print("✅ Learning Loop generated successfully!")
    print("=" * 60)
    print("\n📁 Generated structure:")
    print("""
src/skin/learning/
├── __init__.py
├── lessons_db.py          # Versioned lesson storage
├── feedback_collector.py  # User feedback aggregation
├── pattern_learner.py     # Pattern discovery
├── recommendation_engine.py # Context-aware recommendations
└── auditable_learning.py  # Main orchestrator

data/learning/
├── lessons/      # JSON lesson files
├── feedback/     # JSON feedback files
└── learning_log.jsonl  # Audit trail

test_learning_loop.py     # Test script
""")
    
    print("\n🚀 To test the learning loop:")
    print("python3 test_learning_loop.py")
    
    print("\n📝 Integration with agents (add to SOLARA __init__):")
    print("""
from src.skin.learning import AuditableLearningLoop

class SOLARA:
    def __init__(self, learning_loop=None):
        self.learning_loop = learning_loop or AuditableLearningLoop()
    
    def _handle_feedback(self, request):
        return self.learning_loop.submit_feedback(...)
    
    def _handle_advice(self, request):
        return self.learning_loop.get_advice(...)
    
    def _handle_lesson(self, request):
        return self.learning_loop.record_lesson(...)
""")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--path", type=str, default=".", help="Path to SKIN platform root")
    args = parser.parse_args()
    
    base_path = Path(args.path).resolve()
    generate_learning_loop(base_path)
