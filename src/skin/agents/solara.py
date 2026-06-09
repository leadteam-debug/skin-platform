"""SOLARA - Development Layer Agent with capability filtering (no blocking)"""

import time
from typing import Dict, Any, Optional
from src.skin.orchestrator.models import OrchestratorRequest, OrchestratorResponse, AgentType
from src.skin.governance import YAMUPATAWrapper
from src.skin.governance.capability_filter import CapabilityFilter, normalize_tier
from src.skin.learning import AuditableLearningLoop


class SOLARA:
    def __init__(self, yamupata_client=None, learning_loop: Optional[AuditableLearningLoop] = None):
        self.name = "SOLARA"
        self.yamupata = YAMUPATAWrapper(yamupata_client)
        self.filter = CapabilityFilter()
        self.learning_loop = learning_loop or AuditableLearningLoop()
        print(f"☀️ {self.name} Agent initialized - capability filtering (no blocking)")

    def handle(self, request: OrchestratorRequest) -> OrchestratorResponse:
        start_time = time.time()

        # Normalize tier (any string becomes valid)
        normalized_tier = normalize_tier(request.user_tier)

        # Check capacity limit - adjust, don't block
        requested_mw = self._extract_capacity(request.query)
        if requested_mw > 0:
            is_within_limit, adjusted_mw, message = self.filter.check_capacity_limit(requested_mw, normalized_tier)
            if not is_within_limit:
                print(f"   ⚠️ {message}")

        query_lower = request.query.lower()

        if any(w in query_lower for w in ["simulate", "technical", "pv", "solar", "energy"]):
            result = self._technical(request, normalized_tier)
        elif any(w in query_lower for w in ["finance", "irr", "npv", "dscr", "roi", "cost"]):
            result = self._financial(request, normalized_tier)
        elif any(w in query_lower for w in ["cad", "drawing", "layout", "dxf", "design"]):
            result = self._cad(request, normalized_tier)
        elif any(w in query_lower for w in ["procurement", "rfq", "vendor", "supplier", "bid"]):
            result = self._procurement(request, normalized_tier)
        else:
            result = self._general(request, normalized_tier)

        return OrchestratorResponse(
            request_id=request.request_id,
            user_id=request.user_id,
            handling_agent=AgentType.SOLARA,
            routing_decision=None,
            status=result.get("status", "success"),
            message=result.get("message", "Processed by SOLARA"),
            data=result.get("data", {}),
            processing_time_ms=(time.time() - start_time) * 1000,
            attestation_required=result.get("attestation_required", False),
        )

    def _technical(self, request: OrchestratorRequest, tier: str) -> Dict[str, Any]:
        gov = self.yamupata.query(
            user_id=request.user_id,
            user_tier=tier,
            endpoint="/predictions",
            query=request.query,
        )

        simulation_data = {
            "annual_energy_mwh": 125000,
            "capacity_factor": 0.285,
            "loss_breakdown": {"soiling": 0.02, "shading": 0.03, "temperature": 0.05},
            "sensitivity": {"irr_range": [0.12, 0.16]},
            "optimization_suggestions": ["Increase tilt by 5°", "Reduce spacing by 2m"]
        }

        filtered_simulation = self.filter.filter_simulation_result(simulation_data, tier)

        return {
            "status": "success",
            "message": filtered_simulation.get("message", "Technical simulation complete"),
            "data": {
                "simulation": {k: v for k, v in filtered_simulation.items() if k != "message"},
                "governance": gov.to_dict()["governance"]
            },
            "attestation_required": gov.attestation_required
        }

    def _cad(self, request: OrchestratorRequest, tier: str) -> Dict[str, Any]:
        gov = self.yamupata.query(
            user_id=request.user_id,
            user_tier=tier,
            endpoint="/ai/research",
            query=request.query,
        )

        filtered_cad = self.filter.filter_cad_output(tier)

        return {
            "status": "success",
            "message": filtered_cad.get("message", "CAD generation complete"),
            "data": {
                "cad": filtered_cad,
                "governance": gov.to_dict()["governance"]
            },
            "attestation_required": tier in ["government", "ultra"]
        }

    def _procurement(self, request: OrchestratorRequest, tier: str) -> Dict[str, Any]:
        gov = self.yamupata.query(
            user_id=request.user_id,
            user_tier=tier,
            endpoint="/intelligence",
            query=request.query,
        )

        filtered_procurement = self.filter.filter_procurement(tier)

        return {
            "status": "success",
            "message": filtered_procurement.get("message", "Procurement analysis complete"),
            "data": {
                "procurement": filtered_procurement,
                "governance": gov.to_dict()["governance"]
            },
            "attestation_required": True
        }

    def _financial(self, request: OrchestratorRequest, tier: str) -> Dict[str, Any]:
        gov = self.yamupata.query(
            user_id=request.user_id,
            user_tier=tier,
            endpoint="/forecast",
            query=request.query,
        )

        profile = self.filter.get_tier_profile(tier)

        return {
            "status": "success",
            "message": "Financial analysis complete",
            "data": {
                "financial": {
                    "irr": 0.142,
                    "npv_usd": 42_000_000,
                    "dscr_min": 1.42,
                    "tier_info": profile.limits
                },
                "governance": gov.to_dict()["governance"]
            },
            "attestation_required": gov.attestation_required
        }

    def _general(self, request: OrchestratorRequest, tier: str) -> Dict[str, Any]:
        gov = self.yamupata.query(
            user_id=request.user_id,
            user_tier=tier,
            endpoint="/nlq",
            query=request.query,
        )

        filtered_response = self.filter.filter_ai_response(
            gov.data.get("result", "I'm SOLARA, your development assistant."),
            tier
        )

        return {
            "status": "success",
            "message": filtered_response,
            "data": {
                "response": gov.data,
                "governance": gov.to_dict()["governance"]
            },
            "attestation_required": False
        }

    def _extract_capacity(self, query: str) -> float:
        import re
        match = re.search(r'(\d+)\s*(?:MW|mw|megawatt)', query)
        if match:
            return float(match.group(1))
        return 0
