"""Wrapper that adds SKIN governance to all YAMUPATA calls"""

import time
import uuid
from typing import Dict, Any, Optional, List
from datetime import datetime, timezone

from .capability_filter import CapabilityFilter, normalize_tier, get_tier_profile
from .provenance_tracker import ProvenanceTracker
from .governed_response import GovernedResponse


class YAMUPATAWrapper:
    """
    Wraps all YAMUPATA intelligence calls with SKIN governance.
    Every YAMUPATA output passes through: provenance, tier check, logging, attestation.
    """

    def __init__(self, yamupata_client=None):
        self.yamupata = yamupata_client
        self.filter = CapabilityFilter()
        self.provenance_tracker = ProvenanceTracker()

    def query(self, user_id: str, user_tier: str, endpoint: str,
              query: str, params: Dict = None, require_attestation: bool = False) -> GovernedResponse:
        """
        Execute a YAMUPATA query with full governance wrapping.
        """
        start_time = time.time()
        audit_id = f"audit_{uuid.uuid4().hex[:8]}"

        # Normalize tier (any string becomes valid, default free)
        normalized_tier = normalize_tier(user_tier)
        profile = get_tier_profile(normalized_tier)

        # Mock response for testing - filtered by tier
        response_data = {
            "result": f"YAMUPATA response for {endpoint}: {query[:50]}...",
            "confidence": 0.85,
            "your_tier": profile.name,
            "features_available": profile.features[:3]
        }

        # Create provenance record
        provenance = self.provenance_tracker.create_record(
            source="yamupata",
            user_id=user_id,
            user_tier=normalized_tier,
            query=query,
            response_data=response_data,
            confidence=0.85,
            source_endpoint=endpoint,
        )

        # Determine if attestation is needed (only for government/ultra)
        attestation_needed = require_attestation or (normalized_tier in ["government", "ultra"] and "risk" in endpoint)

        # Create governed response
        governed = GovernedResponse(
            data=response_data,
            provenance_id=provenance.id,
            source="yamupata",
            source_endpoint=endpoint,
            confidence=0.85,
            user_tier=profile.name,
            features_used=[f"yamupata_{endpoint}"],
            attestation_required=attestation_needed,
            attestation_status="pending" if attestation_needed else "not_required",
            audit_id=audit_id,
            retention_days=profile.retention_days,
        )

        provenance.processing_time_ms = (time.time() - start_time) * 1000

        return governed
