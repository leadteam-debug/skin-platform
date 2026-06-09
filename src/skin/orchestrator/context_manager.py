"""Session and project context management for CONCORDIA"""

from typing import Dict, Any, Optional
from datetime import datetime, timezone
from collections import defaultdict


class ContextManager:
    """Maintains context across requests and agents"""
    
    def __init__(self):
        # Session contexts (user sessions)
        self._session_contexts: Dict[str, Dict[str, Any]] = defaultdict(dict)
        
        # Project contexts (shared across sessions)
        self._project_contexts: Dict[str, Dict[str, Any]] = defaultdict(dict)
        
        # Conversation history per session
        self._conversation_history: Dict[str, list] = defaultdict(list)
    
    def get_session_context(self, session_id: str) -> Dict[str, Any]:
        """Get context for a user session"""
        return self._session_contexts.get(session_id, {})
    
    def update_session_context(self, session_id: str, updates: Dict[str, Any]):
        """Update session context"""
        self._session_contexts[session_id].update(updates)
    
    def get_project_context(self, project_id: str) -> Dict[str, Any]:
        """Get context for a project"""
        return self._project_contexts.get(project_id, {})
    
    def update_project_context(self, project_id: str, updates: Dict[str, Any]):
        """Update project context"""
        self._project_contexts[project_id].update(updates)
    
    def add_to_conversation(self, session_id: str, role: str, content: str, metadata: Dict = None):
        """Add a message to conversation history"""
        self._conversation_history[session_id].append({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "role": role,  # user, sentius, solara, vigilis, concordia
            "content": content,
            "metadata": metadata or {}
        })
    
    def get_conversation_history(self, session_id: str, limit: int = 10) -> list:
        """Get recent conversation history"""
        history = self._conversation_history.get(session_id, [])
        return history[-limit:]
    
    def clear_session(self, session_id: str):
        """Clear all context for a session"""
        if session_id in self._session_contexts:
            del self._session_contexts[session_id]
        if session_id in self._conversation_history:
            del self._conversation_history[session_id]
    
    def get_active_sessions(self) -> list:
        """Get list of active session IDs"""
        return list(self._session_contexts.keys())
    
    def get_session_summary(self, session_id: str) -> Dict:
        """Get summary of session state"""
        return {
            "session_id": session_id,
            "context_keys": list(self._session_contexts.get(session_id, {}).keys()),
            "conversation_length": len(self._conversation_history.get(session_id, [])),
            "project_ids": list(self._project_contexts.keys())
        }
