"""SENTIUS - Discovery Intelligence Agent"""

import time
from typing import Dict, Any, Optional
from src.skin.orchestrator.models import OrchestratorRequest, OrchestratorResponse, AgentType
from src.skin.governance import YAMUPATAWrapper
from src.skin.governance.capability_filter import normalize_tier
from src.skin.learning import AuditableLearningLoop


class SENTIUS:
    def __init__(self, yamupata_client=None, learning_loop: Optional[AuditableLearningLoop] = None):
        self.name = "SENTIUS"
        self.yamupata = YAMUPATAWrapper(yamupata_client)
        self.learning_loop = learning_loop or AuditableLearningLoop()
        print(f"🔍 {self.name} Agent initialized - Discovery Intelligence")

    def handle(self, request: OrchestratorRequest) -> OrchestratorResponse:
        start_time = time.time()

        normalized_tier = normalize_tier(request.user_tier)

        gov = self.yamupata.query(
            user_id=request.user_id,
            user_tier=normalized_tier,
            endpoint="/intelligence",
            query=request.query,
        )

        # Filter opportunities based on tier
        opportunities = [
            {"location": "Vietnam", "score": 87, "confidence": 0.85},
            {"location": "Indonesia", "score": 82, "confidence": 0.80},
            {"location": "Philippines", "score": 71, "confidence": 0.75},
        ]

        if normalized_tier == "free":
            opportunities = opportunities[:1]

        return OrchestratorResponse(
            request_id=request.request_id,
            user_id=request.user_id,
            handling_agent=AgentType.SENTIUS,
            routing_decision=None,
            status="success",
            message=f"Found {len(opportunities)} opportunities",
            data={
                "opportunities": opportunities,
                "governance": gov.to_dict()["governance"]
            },
            processing_time_ms=(time.time() - start_time) * 1000,
            attestation_required=normalized_tier in ["government", "ultra"]
        )
