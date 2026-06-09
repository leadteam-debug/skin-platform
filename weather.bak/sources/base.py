"""
Base classes for weather source fetchers.
"""

from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Tuple
from datetime import datetime
from dataclasses import dataclass

from ..schemas import WeatherRecord, SourceReliability


@dataclass
class FetchResult:
    """Result from a weather source fetch."""
    source_name: str
    success: bool
    records: List[WeatherRecord]
    error_message: Optional[str] = None
    fetch_duration_seconds: float = 0.0
    raw_data_hash: Optional[str] = None


class BaseWeatherSource(ABC):
    """Base class for all weather data sources."""
    
    def __init__(self):
        self.reliability = None
        self._setup()
    
    @abstractmethod
    def _setup(self):
        """Initialize source-specific configuration."""
        pass
    
    @abstractmethod
    def fetch(
        self,
        latitude: float,
        longitude: float,
        start_date: datetime,
        end_date: datetime,
        **kwargs
    ) -> FetchResult:
        """Fetch weather data from source."""
        pass
    
    @abstractmethod
    def normalize_record(self, raw_record: Dict) -> WeatherRecord:
        """Convert source-specific format to canonical WeatherRecord."""
        pass
    
    def get_reliability_score(self) -> float:
        """Get dynamic reliability score for this source."""
        if self.reliability:
            return self.reliability.base_trust * self.reliability.historical_accuracy
        return 0.5
    
    def can_fetch(self, latitude: float, longitude: float) -> bool:
        """Check if source supports this location."""
        # Override in subclasses
        return True
