"""
SOLARA Agent - Solar Design & CAD Generation
Now with auditable learning loop integration.
"""

from pathlib import Path
from typing import Dict, Any, Optional
from dataclasses import dataclass

# Import learning loop
from src.skin.learning import AuditableLearningLoop
from src.skin.cad import CADGenerator
from src.skin.governance.storage import AuditStore, BundleStore


@dataclass
class OrchestratorRequest:
    """Request from orchestrator to agent."""
    query: str
    user_id: str
    user_tier: str
    project_id: Optional[str] = None
    data: Optional[Dict] = None
    context: Optional[Dict] = None


class SOLARA:
    """
    SOLARA - Solar Design & CAD Generation Agent.
    Handles technical design, CAD generation, and continuous learning.
    """
    
    def __init__(self, learning_loop: Optional[AuditableLearningLoop] = None):
        self.name = "SOLARA"
        self.version = "2.0.0"
        
        # Initialize learning loop
        self.learning_loop = learning_loop or AuditableLearningLoop()
        
        # Initialize other components
        self.cad_generator = CADGenerator()
        self.audit_store = AuditStore()
        self.bundle_store = BundleStore()
        
        print(f"☀️ {self.name} v{self.version} initialized with learning loop")
        print(f"   Learning path: {self.learning_loop.storage_path}")
    
    def process(self, request: OrchestratorRequest) -> Dict[str, Any]:
        """Main entry point for processing requests."""
        
        # Get advice from learning loop before processing
        advice = self.learning_loop.get_advice(
            context={
                "query": request.query,
                "user_tier": request.user_tier,
                "domain": "solar_design"
            },
            agent_name=self.name
        )
        
        # Route to appropriate handler
        if "cad" in request.query.lower() or "design" in request.query.lower():
            result = self._handle_cad_generation(request)
        elif "feedback" in request.query.lower():
            result = self._handle_feedback(request)
        elif "lesson" in request.query.lower():
            result = self._handle_lesson(request)
        elif "advice" in request.query.lower():
            result = self._handle_advice(request)
        else:
            result = self._handle_general(request)
        
        # Add advice to response if relevant
        if advice.get("recommendations") and result.get("status") == "success":
            result["learning_advice"] = advice["recommendations"][:2]
        
        return result
    
    def _handle_cad_generation(self, request: OrchestratorRequest) -> Dict:
        """Generate CAD from assumption bundle."""
        from src.skin.core.models.assumption import AssumptionBundle
        
        # Get or create bundle
        bundle = self._get_assumption_bundle(request)
        
        try:
            # Generate CAD
            result = self.cad_generator.generate_from_bundle(
                bundle,
                user_id=request.user_id
            )
            
            # Record audit
            self.audit_store.record(
                user_id=request.user_id,
                user_tier=request.user_tier,
                action="generate_cad",
                resource_type="design_artifact",
                resource_id=result.design_artifact.id,
                after_state=result.to_dict(),
                agent_name=self.name
            )
            
            return {
                "status": "success",
                "message": f"CAD drawings generated successfully",
                "data": {
                    "design_id": result.design_artifact.id,
                    "files": {k: str(v) for k, v in result.generated_files.items()},
                    "modules": result.design_artifact.module_layout.total_modules if result.design_artifact.module_layout else 0,
                    "trace_id": result.trace_id
                }
            }
        except Exception as e:
            # Record failure as lesson
            self.learning_loop.record_lesson({
                "type": "failure",
                "title": "CAD generation failed",
                "description": str(e),
                "observed_outcome": "CAD generation error",
                "impact_score": 80,
                "tags": ["cad", "error", "generation"],
                "agent_name": self.name
            }, user_id=request.user_id)
            
            return {
                "status": "error",
                "message": f"CAD generation failed: {str(e)}"
            }
    
    def _handle_feedback(self, request: OrchestratorRequest) -> Dict:
        """Handle user feedback submission."""
        data = request.data or {}
        
        feedback = self.learning_loop.submit_feedback(
            user_id=request.user_id,
            user_tier=request.user_tier,
            target_type=data.get("target_type", "general"),
            target_id=data.get("target_id", ""),
            rating=data.get("rating", 3),
            comment=data.get("comment")
        )
        
        return {
            "status": "success",
            "message": "Feedback recorded. Thank you for helping us improve.",
            "data": {
                "feedback_id": feedback.id,
                "rating": feedback.rating
            }
        }
    
    def _handle_lesson(self, request: OrchestratorRequest) -> Dict:
        """Record a lesson learned."""
        data = request.data or {}
        
        lesson = self.learning_loop.record_lesson({
            "type": data.get("type", "insight"),
            "title": data.get("title", "Untitled lesson"),
            "description": data.get("description", ""),
            "observed_outcome": data.get("observed_outcome", ""),
            "impact_score": data.get("impact_score", 0),
            "tags": data.get("tags", []),
            "agent_name": self.name
        }, user_id=request.user_id)
        
        return {
            "status": "success",
            "message": f"Lesson '{lesson.title}' recorded.",
            "data": {"lesson_id": lesson.id}
        }
    
    def _handle_advice(self, request: OrchestratorRequest) -> Dict:
        """Get advice based on learned patterns."""
        advice = self.learning_loop.get_advice(
            context={
                "query": request.query,
                "user_tier": request.user_tier,
                "domain": "solar_design"
            },
            agent_name=self.name
        )
        
        return {
            "status": "success",
            "message": "Here's what we've learned from similar situations",
            "data": advice
        }
    
    def _handle_general(self, request: OrchestratorRequest) -> Dict:
        """Handle general queries."""
        return {
            "status": "success",
            "message": f"SOLARA is ready. I can help with CAD design, solar optimization, and project feedback.",
            "capabilities": ["cad_generation", "feedback_collection", "lesson_recording", "advice"]
        }
    
    def _get_assumption_bundle(self, request: OrchestratorRequest):
        """Get or create assumption bundle."""
        from src.skin.core.models.assumption import (
            AssumptionBundle, TechnicalAssumptions, FinancialAssumptions,
            LegalAssumptions, WeatherAssumptions
        )
        
        # Try to load existing
        if request.project_id:
            bundle = self.bundle_store.load(request.project_id)
            if bundle:
                return AssumptionBundle(**bundle)
        
        # Create default bundle
        return AssumptionBundle(
            bundle_id=request.project_id or "demo_project",
            version=1,
            created_by=request.user_id,
            name=f"Project {request.project_id or 'Demo'}",
            technical=TechnicalAssumptions(
                capacity_mw=50,
                module_type="mono_si",
                module_tilt=20,
                module_azimuth=180,
                inverter_type="string",
                mounting_type="fixed",
                dc_ac_ratio=1.2,
                degradation_rate=0.005
            ),
            financial=FinancialAssumptions(
                ppa_price_usd_per_mwh=45,
                discount_rate=0.10,
                debt_ratio=0.70,
                debt_interest_rate=0.08,
                debt_tenor_years=15,
                tax_rate=0.25
            ),
            legal=LegalAssumptions(
                jurisdiction="International",
                ppa_term_years=20
            ),
            weather=WeatherAssumptions(source="pvgis", year=2024)
        )


# Quick test
if __name__ == "__main__":
    solara = SOLARA()
    
    # Test advice
    request = OrchestratorRequest(
        query="advice for solar design in Burkina Faso",
        user_id="test_user",
        user_tier="pro"
    )
    result = solara.process(request)
    print(result)
