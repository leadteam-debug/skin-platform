"""
SKIN Weather Ingestion & Validation Layer
Multi-source weather data pipeline with cross-validation and provenance.

Components:
- sources/: Individual source fetchers (PVGIS, NSRDB, Solargis, ERA5)
- validation/: Physics and statistical validation
- consensus/: Cross-source consensus engine
- provenance/: Tracking and hashing
- orchestration/: Async pipeline coordinator
"""

from .orchestration.pipeline import WeatherPipeline
from .consensus.engine import ConsensusEngine
from .validation.physics import PhysicsValidator
from .provenance.tracker import ProvenanceTracker

__version__ = "1.0.0"
__all__ = [
    "WeatherPipeline",
    "ConsensusEngine",
    "PhysicsValidator",
    "ProvenanceTracker",
]
