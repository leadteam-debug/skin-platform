
from abc import ABC, abstractmethod
from typing import List, Optional
from datetime import datetime
import hashlib
import json
import time
from ..schemas import WeatherRecord, SourceName, FetchResult


class BaseWeatherSource(ABC):
    def __init__(self):
        self.name = self._get_source_name()
    
    @abstractmethod
    def _get_source_name(self) -> SourceName:
        pass
    
    @abstractmethod
    def fetch(self, latitude: float, longitude: float,
              start_date: datetime, end_date: datetime) -> List[WeatherRecord]:
        pass
    
    def fetch_with_result(self, latitude: float, longitude: float,
                          start_date: datetime, end_date: datetime) -> FetchResult:
        start_ms = time.time() * 1000
        try:
            records = self.fetch(latitude, longitude, start_date, end_date)
            duration_ms = (time.time() * 1000) - start_ms
            data_str = json.dumps([r.model_dump() for r in records], sort_keys=True, default=str)
            data_hash = hashlib.sha256(data_str.encode()).hexdigest()
            return FetchResult(
                source=self.name,
                success=True,
                records=records,
                fetch_duration_ms=duration_ms,
                hash=data_hash
            )
        except Exception as e:
            duration_ms = (time.time() * 1000) - start_ms
            return FetchResult(
                source=self.name,
                success=False,
                error=str(e),
                fetch_duration_ms=duration_ms
            )
