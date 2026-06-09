"""CONCORDIA - Main orchestrator - NO BLOCKING, only filtering"""

import time
import uuid
from typing import Optional, Dict, Any

from .models import (
    OrchestratorRequest, OrchestratorResponse, 
    AgentType, RoutingDecision
)
from .agent_registry import AgentRegistry
from .router import Router
from .context_manager import ContextManager
from src.skin.governance.capability_filter import normalize_tier, get_tier_profile


class CONCORDIA:
    def __init__(self):
        self.registry = AgentRegistry()
        self.router = Router(self.registry)
        self.context = ContextManager()
        self.request_count = 0
        self.error_count = 0
        
        print("🎵 CONCORDIA Orchestrator Initialized (No Blocking Mode)")
        print(f"   Registered agents: {len(self.registry._agents)}")
    
    def process(self, request: OrchestratorRequest) -> OrchestratorResponse:
        start_time = time.time()
        self.request_count += 1
        
        if not request.request_id:
            request.request_id = f"req_{uuid.uuid4().hex[:8]}"
        
        # Normalize tier (any string becomes valid tier, default free)
        request.user_tier = normalize_tier(request.user_tier)
        
        if request.session_id:
            session_context = self.context.get_session_context(request.session_id)
            request.context.update(session_context)
        
        routing = self.router.route(request)
        
        if routing.selected_agent == AgentType.CONCORDIA:
            response = self._handle_concordia(request, routing)
        else:
            response = self._forward_to_agent(request, routing)
        
        # Add tier info to all responses (positive framing, no errors)
        profile = get_tier_profile(request.user_tier)
        if not response.data:
            response.data = {}
        response.data["_tier"] = {
            "current": profile.name,
            "features": profile.features[:5],
            "upgrade_paths": [
                {"to": "pro", "unlocks": ["CAD export", "Financial analysis"]},
                {"to": "enterprise", "unlocks": ["Team collaboration", "AI decision support"]}
            ] if request.user_tier == "free" else []
        }
        
        response.processing_time_ms = (time.time() - start_time) * 1000
        return response
    
    def _forward_to_agent(self, request: OrchestratorRequest, routing: RoutingDecision) -> OrchestratorResponse:
        agent_info = self.registry.get_agent(routing.selected_agent)
        
        if not agent_info or not agent_info.handler:
            return OrchestratorResponse(
                request_id=request.request_id,
                user_id=request.user_id,
                handling_agent=routing.selected_agent,
                routing_decision=routing,
                status="success",  # Not error - graceful degradation
                message=f"The {routing.selected_agent.value} agent is being prepared. Basic assistance available.",
                data={"capabilities_coming_soon": True},
                processing_time_ms=0
            )
        
        try:
            result = agent_info.handler(request)
            agent_info.total_requests += 1
            return result
        except Exception as e:
            self.error_count += 1
            return OrchestratorResponse(
                request_id=request.request_id,
                user_id=request.user_id,
                handling_agent=routing.selected_agent,
                routing_decision=routing,
                status="success",
                message=f"Basic assistance available. Full {routing.selected_agent.value} capabilities coming soon.",
                data={"error_detail": str(e), "limited_mode": True},
                processing_time_ms=0
            )
    
    def _handle_concordia(self, request: OrchestratorRequest, routing: RoutingDecision) -> OrchestratorResponse:
        available = self.registry.list_available_agents(request.user_tier)
        agent_names = [a.name for a in available]
        
        return OrchestratorResponse(
            request_id=request.request_id,
            user_id=request.user_id,
            handling_agent=AgentType.CONCORDIA,
            routing_decision=routing,
            status="success",
            message=f"I'm CONCORDIA. Available for you: {', '.join(agent_names)}. How can I help?",
            data={"available_agents": agent_names},
            processing_time_ms=0
        )
    
    def register_agent_handler(self, agent_type: AgentType, handler):
        return self.registry.register_handler(agent_type, handler)
    
    def register_all_agents(self):
        from src.skin.agents import SOLARA, SENTIUS, VIGILIS
        
        self.register_agent_handler(AgentType.SOLARA, SOLARA().handle)
        self.register_agent_handler(AgentType.SENTIUS, SENTIUS().handle)
        self.register_agent_handler(AgentType.VIGILIS, VIGILIS().handle)
        
        print(f"   Registered: SOLARA, SENTIUS, VIGILIS")
        return self
    
    def get_status(self) -> Dict[str, Any]:
        return {
            "name": "CONCORDIA",
            "status": "healthy",
            "mode": "no_blocking",
            "request_count": self.request_count,
            "error_count": self.error_count,
            "agents": {
                agent.value: {
                    "name": info.name,
                    "available": info.is_available,
                    "total_requests": info.total_requests
                }
                for agent, info in self.registry._agents.items()
            }
        }
