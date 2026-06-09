"""Collect and process user feedback"""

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
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class FeedbackCollector:
    def __init__(self, storage_path: Path, lessons_db=None):
        self.storage_path = storage_path
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self.lessons_db = lessons_db
        self._feedback: List[Feedback] = []
    
    def submit(self, user_id: str, user_tier: str, target_type: str,
               target_id: str, rating: int, comment: str = None) -> Feedback:
        feedback = Feedback(
            id=f"fb_{uuid.uuid4().hex[:8]}",
            user_id=user_id,
            user_tier=user_tier,
            target_type=target_type,
            target_id=target_id,
            rating=rating,
            comment=comment
        )
        self._feedback.append(feedback)
        self._save(feedback)
        return feedback
    
    def _save(self, feedback: Feedback):
        file_path = self.storage_path / f"{feedback.id}.json"
        with open(file_path, 'w') as f:
            json.dump({"id": feedback.id, "rating": feedback.rating, "comment": feedback.comment}, f)
