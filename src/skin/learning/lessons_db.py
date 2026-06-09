"""Lessons learned database - auditable, traceable, versioned"""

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
    """Single lesson learned - fully auditable"""
    
    # Required fields (no defaults)
    id: str
    type: LessonType
    title: str
    description: str
    observed_outcome: str
    created_by: str
    
    # Optional fields with defaults
    project_id: Optional[str] = None
    scenario_id: Optional[str] = None
    assumption_bundle_id: Optional[str] = None
    agent_name: Optional[str] = None
    expected_outcome: Optional[str] = None
    deviation: Optional[str] = None
    root_cause: Optional[str] = None
    corrective_action: Optional[str] = None
    preventive_action: Optional[str] = None
    validated_by: Optional[str] = None
    validated_at: Optional[datetime] = None
    parent_lesson_id: Optional[str] = None
    update_reason: Optional[str] = None
    
    # Fields with defaults
    contributing_factors: List[str] = field(default_factory=list)
    tags: List[str] = field(default_factory=list)
    embedding: Optional[List[float]] = None
    impact_score: float = 0.0
    confidence: float = 1.0
    times_applied: int = 0
    success_rate: float = 0.0
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    source: str = "human"
    status: LessonStatus = LessonStatus.DRAFT
    version: int = 1
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "type": self.type.value,
            "title": self.title,
            "description": self.description,
            "project_id": self.project_id,
            "assumption_bundle_id": self.assumption_bundle_id,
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
            "tags": self.tags
        }


class LessonsDatabase:
    """Auditable lessons learned database"""
    
    def __init__(self, storage_path: Path = Path("./data/learning/lessons")):
        self.storage_path = storage_path
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self._lessons: Dict[str, Lesson] = {}
        self._load_all()
    
    def _load_all(self):
        for file_path in self.storage_path.glob("*.json"):
            try:
                with open(file_path) as f:
                    data = json.load(f)
                lesson = Lesson(
                    id=data["id"],
                    type=LessonType(data["type"]),
                    title=data["title"],
                    description=data["description"],
                    observed_outcome=data.get("observed_outcome", ""),
                    created_by=data.get("created_by", "system"),
                    project_id=data.get("project_id"),
                    assumption_bundle_id=data.get("assumption_bundle_id"),
                    agent_name=data.get("agent_name"),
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
                self._lessons[lesson.id] = lesson
            except Exception as e:
                print(f"Error loading lesson {file_path}: {e}")
    
    def add(self, lesson: Lesson) -> Lesson:
        self._lessons[lesson.id] = lesson
        self._save(lesson)
        return lesson
    
    def update(self, lesson_id: str, updates: Dict, updated_by: str, reason: str) -> Optional[Lesson]:
        old = self._lessons.get(lesson_id)
        if not old:
            return None
        
        new = Lesson(
            id=f"{old.id}_v{old.version + 1}",
            type=updates.get("type", old.type),
            title=updates.get("title", old.title),
            description=updates.get("description", old.description),
            observed_outcome=updates.get("observed_outcome", old.observed_outcome),
            created_by=old.created_by,
            project_id=updates.get("project_id", old.project_id),
            agent_name=updates.get("agent_name", old.agent_name),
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
        self._save(lesson)
        return lesson
    
    def find_similar(self, context: Dict, limit: int = 10) -> List[Lesson]:
        relevant = []
        context_text = f"{context.get('query', '')} {context.get('agent', '')}".lower()
        for lesson in self._lessons.values():
            if lesson.status != LessonStatus.VALIDATED:
                continue
            lesson_text = f"{lesson.title} {lesson.description} {' '.join(lesson.tags)}".lower()
            if any(word in lesson_text for word in context_text.split()[:5]):
                relevant.append(lesson)
        return sorted(relevant, key=lambda x: x.impact_score, reverse=True)[:limit]
    
    def get_for_agent(self, agent_name: str, limit: int = 20) -> List[Lesson]:
        return [l for l in self._lessons.values() if l.agent_name == agent_name and l.status == LessonStatus.VALIDATED][:limit]
    
    def get_statistics(self) -> Dict:
        total = len(self._lessons)
        validated = sum(1 for l in self._lessons.values() if l.status == LessonStatus.VALIDATED)
        return {
            "total_lessons": total,
            "validated_lessons": validated,
            "by_type": {t.value: sum(1 for l in self._lessons.values() if l.type == t) for t in LessonType},
            "by_agent": {agent: sum(1 for l in self._lessons.values() if l.agent_name == agent) for agent in set(l.agent_name for l in self._lessons.values() if l.agent_name)}
        }
    
    def _save(self, lesson: Lesson):
        file_path = self.storage_path / f"{lesson.id}.json"
        with open(file_path, 'w') as f:
            json.dump(lesson.to_dict(), f, indent=2)
