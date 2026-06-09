"""Capability-based filtering - users see what their tier enables, not errors"""

from typing import Optional, List, Dict, Any
from dataclasses import dataclass, field


# Known tiers - any other string defaults to FREE (no validation errors)
KNOWN_TIERS = {"free", "pro", "enterprise", "government", "ultra"}


@dataclass
class TierProfile:
    name: str
    max_capacity_mw: int
    max_projects: int
    max_scenarios: int
    retention_days: int
    features: List[str]
    limits: Dict[str, Any] = field(default_factory=dict)


# Tier profiles - keyed by string for direct lookup
TIER_PROFILES = {
    "free": TierProfile(
        name="Free",
        max_capacity_mw=10,
        max_projects=1,
        max_scenarios=3,
        retention_days=30,
        features=["technical_simulation", "weather_basic"],
        limits={"simulation_precision": "low", "cad_export": False}
    ),
    "pro": TierProfile(
        name="Professional",
        max_capacity_mw=100,
        max_projects=10,
        max_scenarios=20,
        retention_days=90,
        features=["technical_simulation", "weather_multi_source", "financial_analysis", "cad_export"],
        limits={"simulation_precision": "medium", "cad_export": True}
    ),
    "enterprise": TierProfile(
        name="Enterprise",
        max_capacity_mw=500,
        max_projects=100,
        max_scenarios=100,
        retention_days=1095,
        features=["all_pro_features", "cad_generation_full", "team_collaboration"],
        limits={"simulation_precision": "high", "cad_export": True}
    ),
    "government": TierProfile(
        name="Government",
        max_capacity_mw=1000,
        max_projects=1000,
        max_scenarios=500,
        retention_days=3650,
        features=["all_enterprise_features", "esia_assessment", "certified_reports"],
        limits={"simulation_precision": "certified", "cad_export": True}
    ),
    "ultra": TierProfile(
        name="Ultra",
        max_capacity_mw=9999,
        max_projects=9999,
        max_scenarios=9999,
        retention_days=9125,
        features=["all_government_features", "classified_mode", "autonomous_agents"],
        limits={"simulation_precision": "strategic", "cad_export": True}
    ),
}


def normalize_tier(tier_str: str) -> str:
    """Convert any tier string to a valid tier key, defaulting to 'free'"""
    if not tier_str:
        return "free"
    tier_lower = tier_str.lower()
    if tier_lower in KNOWN_TIERS:
        return tier_lower
    return "free"  # Unknown tiers default to free (no blocking)


def get_tier_profile(tier_str: str) -> TierProfile:
    """Get tier profile for any string, safely defaulting to free"""
    normalized = normalize_tier(tier_str)
    return TIER_PROFILES.get(normalized, TIER_PROFILES["free"])


def is_tier_valid(tier_str: str) -> bool:
    """Check if tier string is valid (not used for blocking, just for info)"""
    return normalize_tier(tier_str) != "free" or tier_str == "free"


class CapabilityFilter:
    def __init__(self):
        self.usage_counts = {}
    
    def get_tier_profile(self, tier_str: str) -> TierProfile:
        return get_tier_profile(tier_str)
    
    def filter_simulation_result(self, result: Dict, tier_str: str) -> Dict:
        profile = self.get_tier_profile(tier_str)
        normalized = normalize_tier(tier_str)
        precision = profile.limits.get("simulation_precision", "low")
        
        filtered = {
            "annual_energy_mwh": result.get("annual_energy_mwh", 0),
            "capacity_factor": result.get("capacity_factor", 0),
            "tier_info": {"your_tier": profile.name, "precision": precision}
        }
        
        if normalized == "free":
            filtered["message"] = "Basic simulation (upgrade to Pro for detailed analysis)"
        elif normalized == "pro":
            filtered["loss_breakdown"] = result.get("loss_breakdown", {})
        else:
            filtered["loss_breakdown"] = result.get("loss_breakdown", {})
            filtered["sensitivity"] = result.get("sensitivity", {})
            filtered["optimizations"] = result.get("optimization_suggestions", [])
        
        return filtered
    
    def filter_cad_output(self, tier_str: str) -> Dict:
        profile = self.get_tier_profile(tier_str)
        normalized = normalize_tier(tier_str)
        can_export = profile.limits.get("cad_export", False)
        
        if not can_export:
            return {
                "available": False,
                "message": "CAD export available in Pro tier",
                "preview": "preview.png",
                "upgrade_hint": "Upgrade to Pro to download DXF files"
            }
        
        return {
            "available": True,
            "formats": ["dxf", "pdf"],
            "message": f"{profile.name} tier CAD export ready"
        }
    
    def filter_procurement(self, tier_str: str) -> Dict:
        normalized = normalize_tier(tier_str)
        if normalized == "free":
            return {"available": False, "message": "Upgrade to Pro for supplier insights"}
        elif normalized == "pro":
            return {"available": True, "suppliers": ["Longi", "Jinko"], "message": "Pro tier: Supplier recommendations"}
        else:
            return {"available": True, "suppliers": ["Longi", "Jinko", "Trina"], "full_data": True}
    
    def filter_ai_response(self, response: str, tier_str: str) -> str:
        normalized = normalize_tier(tier_str)
        if normalized == "free":
            return response + "\n\n💡 Upgrade to Pro for detailed analysis."
        return response
    
    def check_capacity_limit(self, requested_mw: float, tier_str: str) -> tuple[bool, float, str]:
        profile = self.get_tier_profile(tier_str)
        max_capacity = profile.max_capacity_mw
        if requested_mw <= max_capacity:
            return True, requested_mw, ""
        return False, max_capacity, f"Adjusted to {max_capacity}MW (your limit). Upgrade for larger systems."
    
    def get_upgrade_path(self, current_tier: str, desired_feature: str) -> Dict:
        tier_order = ["free", "pro", "enterprise", "government", "ultra"]
        current_norm = normalize_tier(current_tier)
        try:
            current_idx = tier_order.index(current_norm)
        except ValueError:
            current_idx = 0
        
        for next_tier in tier_order[current_idx + 1:]:
            profile = TIER_PROFILES[next_tier]
            if desired_feature in str(profile.features):
                return {"suggested_tier": next_tier, "message": f"Upgrade to {profile.name} for {desired_feature}"}
        
        return {"message": "Contact sales for this capability"}


class TierEnforcer:
    def __init__(self):
        self.filter = CapabilityFilter()
    
    def check_access(self, user_tier: str, feature: str) -> tuple[bool, Optional[str]]:
        """Always returns True - we filter, never block"""
        profile = self.filter.get_tier_profile(user_tier)
        normalized = normalize_tier(user_tier)
        has_feature = feature in profile.features
        
        if has_feature:
            return True, None
        else:
            upgrade = self.filter.get_upgrade_path(user_tier, feature)
            return True, upgrade.get("message")  # Still return True - we filter, not block
    
    def check_rate_limit(self, user_id: str, user_tier: str, feature: str) -> tuple[bool, Optional[str]]:
        return True, None
    
    def record_usage(self, user_id: str, feature: str):
        key = f"{user_id}:{feature}"
        self.filter.usage_counts[key] = self.filter.usage_counts.get(key, 0) + 1
    
    def get_tier_info(self, user_tier: str) -> Dict:
        profile = self.filter.get_tier_profile(user_tier)
        return {"tier": profile.name, "features": profile.features[:5], "limits": profile.limits}

def normalize_tier(tier_str: str) -> str:
    """Convert any tier string to a valid tier key, defaulting to 'free'"""
    if not tier_str:
        return "free"
    tier_lower = tier_str.lower()
    if tier_lower in KNOWN_TIERS:
        return tier_lower
    return "free"  # Unknown tiers default to free (no blocking)


def get_tier_profile(tier_str: str) -> TierProfile:
    """Get tier profile for any string, safely defaulting to free"""
    normalized = normalize_tier(tier_str)
    return TIER_PROFILES.get(normalized, TIER_PROFILES["free"])


def is_tier_valid(tier_str: str) -> bool:
    """Check if tier string is valid (not used for blocking, just for info)"""
    return normalize_tier(tier_str) != "free" or tier_str == "free"


class CapabilityFilter:
    def __init__(self):
        self.usage_counts = {}
    
    def get_tier_profile(self, tier_str: str) -> TierProfile:
        return get_tier_profile(tier_str)
    
    def filter_simulation_result(self, result: Dict, tier_str: str) -> Dict:
        profile = self.get_tier_profile(tier_str)
        normalized = normalize_tier(tier_str)
        precision = profile.limits.get("simulation_precision", "low")
        
        filtered = {
            "annual_energy_mwh": result.get("annual_energy_mwh", 0),
            "capacity_factor": result.get("capacity_factor", 0),
            "tier_info": {"your_tier": profile.name, "precision": precision}
        }
        
        if normalized == "free":
            filtered["message"] = "Basic simulation (upgrade to Pro for detailed analysis)"
        elif normalized == "pro":
            filtered["loss_breakdown"] = result.get("loss_breakdown", {})
        else:
            filtered["loss_breakdown"] = result.get("loss_breakdown", {})
            filtered["sensitivity"] = result.get("sensitivity", {})
            filtered["optimizations"] = result.get("optimization_suggestions", [])
        
        return filtered
    
    def filter_cad_output(self, tier_str: str) -> Dict:
        profile = self.get_tier_profile(tier_str)
        normalized = normalize_tier(tier_str)
        can_export = profile.limits.get("cad_export", False)
        
        if not can_export:
            return {
                "available": False,
                "message": "CAD export available in Pro tier",
                "preview": "preview.png",
                "upgrade_hint": "Upgrade to Pro to download DXF files"
            }
        
        return {
            "available": True,
            "formats": ["dxf", "pdf"],
            "message": f"{profile.name} tier CAD export ready"
        }
    
    def filter_procurement(self, tier_str: str) -> Dict:
        normalized = normalize_tier(tier_str)
        if normalized == "free":
            return {"available": False, "message": "Upgrade to Pro for supplier insights"}
        elif normalized == "pro":
            return {"available": True, "suppliers": ["Longi", "Jinko"], "message": "Pro tier: Supplier recommendations"}
        else:
            return {"available": True, "suppliers": ["Longi", "Jinko", "Trina"], "full_data": True}
    
    def filter_ai_response(self, response: str, tier_str: str) -> str:
        normalized = normalize_tier(tier_str)
        if normalized == "free":
            return response + "\n\n💡 Upgrade to Pro for detailed analysis."
        return response
    
    def check_capacity_limit(self, requested_mw: float, tier_str: str) -> tuple[bool, float, str]:
        profile = self.get_tier_profile(tier_str)
        max_capacity = profile.max_capacity_mw
        if requested_mw <= max_capacity:
            return True, requested_mw, ""
        return False, max_capacity, f"Adjusted to {max_capacity}MW (your limit). Upgrade for larger systems."
    
    def get_upgrade_path(self, current_tier: str, desired_feature: str) -> Dict:
        tier_order = ["free", "pro", "enterprise", "government", "ultra"]
        current_norm = normalize_tier(current_tier)
        try:
            current_idx = tier_order.index(current_norm)
        except ValueError:
            current_idx = 0
        
        for next_tier in tier_order[current_idx + 1:]:
            profile = TIER_PROFILES[next_tier]
            if desired_feature in str(profile.features):
                return {"suggested_tier": next_tier, "message": f"Upgrade to {profile.name} for {desired_feature}"}
        
        return {"message": "Contact sales for this capability"}


class TierEnforcer:
    def __init__(self):
        self.filter = CapabilityFilter()
    
    def check_access(self, user_tier: str, feature: str) -> tuple[bool, Optional[str]]:
        """Always returns True - we filter, never block"""
        profile = self.filter.get_tier_profile(user_tier)
        normalized = normalize_tier(user_tier)
        has_feature = feature in profile.features
        
        if has_feature:
            return True, None
        else:
            upgrade = self.filter.get_upgrade_path(user_tier, feature)
            return True, upgrade.get("message")  # Still return True - we filter, not block
    
    def check_rate_limit(self, user_id: str, user_tier: str, feature: str) -> tuple[bool, Optional[str]]:
        return True, None
    
    def record_usage(self, user_id: str, feature: str):
        key = f"{user_id}:{feature}"
        self.filter.usage_counts[key] = self.filter.usage_counts.get(key, 0) + 1
    
    def get_tier_info(self, user_tier: str) -> Dict:
        profile = self.filter.get_tier_profile(user_tier)
        return {"tier": profile.name, "features": profile.features[:5], "limits": profile.limits}
