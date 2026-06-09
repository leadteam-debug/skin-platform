"""Tier enforcer - now using capability filtering (no hard blocks)"""

from .capability_filter import TierEnforcer, TIER_PROFILES, CapabilityFilter, normalize_tier, get_tier_profile

__all__ = ["TierEnforcer", "TIER_PROFILES", "CapabilityFilter", "normalize_tier", "get_tier_profile"]
