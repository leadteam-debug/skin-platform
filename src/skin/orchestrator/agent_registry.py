"""Registry of available specialist agents"""

from typing import Dict, Optional, List, Callable, Any
from dataclasses import dataclass, field
from enum import Enum

from .models import AgentType, OrchestratorRequest, OrchestratorResponse


@dataclass
class AgentInfo:
    """Information about a registered agent"""
    agent_type: AgentType
    name: str
    description: str
    capabilities: List[str]
    tier_required: str  # minimum tier to access
    handler: Optional[Callable] = None
    is_available: bool = True
    health_status: str = "healthy"
    
    # Performance metrics
    total_requests: int = 0
    avg_response_ms: float = 0


class AgentRegistry:
    """Registry for all specialist agents (SENTIUS, SOLARA, VIGILIS)"""
    
    def __init__(self):
        self._agents: Dict[AgentType, AgentInfo] = {}
        self._initialize_agents()
    
    def _initialize_agents(self):
        """Register the three specialist agents"""
        
        self._agents[AgentType.SENTIUS] = AgentInfo(
            agent_type=AgentType.SENTIUS,
            name="SENTIUS",
            description="Discovery intelligence - market analysis, opportunity scoring, risk assessment",
            capabilities=[
                "market_intelligence",
                "policy_analysis", 
                "opportunity_scoring",
                "academic_synthesis",
                "pattern_detection"
            ],
            tier_required="free"
        )
        
        self._agents[AgentType.SOLARA] = AgentInfo(
            agent_type=AgentType.SOLARA,
            name="SOLARA",
            description="Development engine - technical design, financial modeling, CAD generation",
            capabilities=[
                "technical_simulation",
                "financial_analysis",
                "cad_generation",
                "procurement_support",
                "contract_drafting"
            ],
            tier_required="pro"
        )
        
        self._agents[AgentType.VIGILIS] = AgentInfo(
            agent_type=AgentType.VIGILIS,
            name="VIGILIS",
            description="Operation monitoring - performance tracking, SLA compliance, alerts",
            capabilities=[
                "performance_monitoring",
                "sla_tracking",
                "alert_generation",
                "maintenance_optimization",
                "renewal_planning"
            ],
            tier_required="enterprise"
        )
    
    def register_handler(self, agent_type: AgentType, handler: Callable):
        """Register a handler function for an agent"""
        if agent_type in self._agents:
            self._agents[agent_type].handler = handler
            return True
        return False
    
    def get_agent(self, agent_type: AgentType) -> Optional[AgentInfo]:
        """Get agent information"""
        return self._agents.get(agent_type)
    
    def get_agent_for_capability(self, capability: str, user_tier: str) -> Optional[AgentType]:
        """Find the best agent for a given capability"""
        for agent_type, info in self._agents.items():
            if capability in info.capabilities:
                if self._check_tier_access(info.tier_required, user_tier):
                    return agent_type
        return None
    
    def _check_tier_access(self, required_tier: str, user_tier: str) -> bool:
        """Check if user tier meets requirement"""
        tier_order = ["free", "pro", "enterprise", "government", "ultra"]
        required_idx = tier_order.index(required_tier) if required_tier in tier_order else 0
        user_idx = tier_order.index(user_tier) if user_tier in tier_order else 0
        return user_idx >= required_idx
    
    def list_available_agents(self, user_tier: str) -> List[AgentInfo]:
        """List agents available to a user tier"""
        available = []
        for agent in self._agents.values():
            if self._check_tier_access(agent.tier_required, user_tier):
                available.append(agent)
        return available
    
    def get_capabilities_summary(self) -> Dict[str, List[str]]:
        """Get summary of all agent capabilities"""
        return {
            agent.value: info.capabilities
            for agent, info in self._agents.items()
        }
