"""Request router - decides which agent handles which request"""

import re
from typing import Optional, Tuple
from .models import AgentType, RoutingDecision, OrchestratorRequest
from .agent_registry import AgentRegistry


class Router:
    """Routes user requests to appropriate specialist agents"""
    
    # Intent patterns for routing
    INTENT_PATTERNS = {
        AgentType.SENTIUS: {
            "keywords": ["opportunity", "market", "trend", "region", "country", "policy", 
                        "regulation", "risk", "assessment", "discover", "where", "location"],
            "patterns": [
                r"where (?:should|to|can) (?:build|develop|invest)",
                r"what (?:is|are) the (?:opportunities|trends)",
                r"risk (?:assessment|analysis|profile)",
                r"market (?:intelligence|analysis|size)"
            ]
        },
        AgentType.SOLARA: {
            "keywords": ["design", "simulate", "finance", "cost", "irr", "npv", "dscr",
                        "technical", "capacity", "module", "inverter", "cad", "drawing",
                        "procurement", "contract", "ppa", "epc", "rfq", "bid"],
            "patterns": [
                r"design (?:a|an) (?:solar|pv|plant)",
                r"what (?:is|will be) the (?:irr|npv|roi)",
                r"how (?:much|many) (?:modules|capacity|inverters)",
                r"generate (?:cad|drawing|layout)"
            ]
        },
        AgentType.VIGILIS: {
            "keywords": ["monitor", "performance", "sla", "alert", "maintenance", 
                        "operation", "actual", "versus", "expected", "tracking", "compliance"],
            "patterns": [
                r"how is (?:the|our) (?:project|plant|asset) (?:performing|doing)",
                r"is (?:the|our) (?:project|plant) meeting (?:target|expectations)",
                r"generate (?:operation|monthly|performance) report",
                r"what (?:alerts|issues) need attention"
            ]
        }
    }
    
    def __init__(self, agent_registry: AgentRegistry):
        self.registry = agent_registry
    
    def route(self, request: OrchestratorRequest) -> RoutingDecision:
        """Determine which agent should handle the request"""
        
        # Check if user explicitly requested an agent
        if request.preferred_agent:
            agent_info = self.registry.get_agent(request.preferred_agent)
            if agent_info and self.registry._check_tier_access(agent_info.tier_required, request.user_tier):
                return RoutingDecision(
                    selected_agent=request.preferred_agent,
                    confidence=1.0,
                    reasoning=f"User explicitly requested {request.preferred_agent.value}"
                )
        
        # Try intent-based routing
        query_lower = request.query.lower()
        
        # Score each agent
        scores = {}
        for agent_type, patterns in self.INTENT_PATTERNS.items():
            score = 0
            # Keyword matching
            for keyword in patterns["keywords"]:
                if keyword in query_lower:
                    score += 1
            
            # Pattern matching
            for pattern in patterns["patterns"]:
                if re.search(pattern, query_lower, re.IGNORECASE):
                    score += 3  # Pattern matches are stronger
            
            # Check tier access
            agent_info = self.registry.get_agent(agent_type)
            if agent_info:
                if not self.registry._check_tier_access(agent_info.tier_required, request.user_tier):
                    score = -1  # Not accessible
            
            scores[agent_type] = score
        
        # Find best agent
        best_agent = max(scores, key=scores.get)
        best_score = scores[best_agent]
        
        if best_score <= 0:
            return RoutingDecision(
                selected_agent=AgentType.CONCORDIA,
                confidence=0.5,
                reasoning="No clear agent match, falling back to CONCORDIA",
                requires_tier_upgrade=self._suggest_upgrade(request.user_tier)
            )
        
        # Check if user tier needs upgrade for this agent
        agent_info = self.registry.get_agent(best_agent)
        if agent_info and not self.registry._check_tier_access(agent_info.tier_required, request.user_tier):
            return RoutingDecision(
                selected_agent=best_agent,
                confidence=scores[best_agent] / 10,
                reasoning=f"Agent {best_agent.value} requires {agent_info.tier_required} tier",
                requires_tier_upgrade=agent_info.tier_required
            )
        
        return RoutingDecision(
            selected_agent=best_agent,
            confidence=min(best_score / 10, 1.0),
            reasoning=f"Matched to {best_agent.value} with score {best_score}"
        )
    
    def _suggest_upgrade(self, current_tier: str) -> Optional[str]:
        """Suggest tier upgrade based on request patterns"""
        tier_order = ["free", "pro", "enterprise", "government", "ultra"]
        current_idx = tier_order.index(current_tier) if current_tier in tier_order else 0
        if current_idx < len(tier_order) - 1:
            return tier_order[current_idx + 1]
        return None
