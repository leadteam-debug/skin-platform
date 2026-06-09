"""VIGILIS - Operational Monitoring Agent"""

import time
from typing import Dict, Any, Optional
from src.skin.orchestrator.models import OrchestratorRequest, OrchestratorResponse, AgentType
from src.skin.governance import YAMUPATAWrapper
from src.skin.governance.capability_filter import normalize_tier
from src.skin.learning import AuditableLearningLoop


class VIGILIS:
    def __init__(self, yamupata_client=None, learning_loop: Optional[AuditableLearningLoop] = None):
        self.name = "VIGILIS"
        self.yamupata = YAMUPATAWrapper(yamupata_client)
        self.learning_loop = learning_loop or AuditableLearningLoop()
        print(f"👁️ {self.name} Agent initialized - Operational Monitoring")

    def handle(self, request: OrchestratorRequest) -> OrchestratorResponse:
        start_time = time.time()

        normalized_tier = normalize_tier(request.user_tier)

        gov = self.yamupata.query(
            user_id=request.user_id,
            user_tier=normalized_tier,
            endpoint="/predictions",
            query=request.query,
        )

        metrics = [
            {"name": "Energy Generation", "actual": 2850, "expected": 2912, "unit": "MWh", "status": "warning"},
            {"name": "Performance Ratio", "actual": 94.2, "expected": 96.0, "unit": "%", "status": "warning"},
            {"name": "Availability", "actual": 98.7, "expected": 97.0, "unit": "%", "status": "normal"},
        ]

        if normalized_tier == "free":
            metrics = metrics[:1]

        return OrchestratorResponse(
            request_id=request.request_id,
            user_id=request.user_id,
            handling_agent=AgentType.VIGILIS,
            routing_decision=None,
            status="success",
            message=f"Retrieved {len(metrics)} performance metrics",
            data={
                "metrics": metrics,
                "governance": gov.to_dict()["governance"]
            },
            processing_time_ms=(time.time() - start_time) * 1000,
            attestation_required=normalized_tier in ["government", "ultra"]
        )
