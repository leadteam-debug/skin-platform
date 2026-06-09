
from typing import Dict, Optional
from datetime import datetime
from ..schemas import WeatherRequest, WeatherResponse, WeatherDataset, WeatherProvenance, ValidationStatus, SourceName
from ..sources import PVGISSolarSource, NSRDBSource, ERA5Source
from ..validation.physics import PhysicsValidator
from ..consensus.engine import ConsensusEngine


class WeatherPipeline:
    def __init__(self):
        self.sources = {
            SourceName.PVGIS: PVGISSolarSource(),
            SourceName.NSRDB: NSRDBSource(),
            SourceName.ERA5: ERA5Source(),
        }
        self.validator = PhysicsValidator()
        self.consensus_engine = ConsensusEngine()
        self.trust_scores = {SourceName.PVGIS: 0.88, SourceName.NSRDB: 0.92, SourceName.ERA5: 0.85}
        self._cache = {}
    
    def request_weather(self, request: WeatherRequest) -> WeatherResponse:
        cache_key = f"{request.location_id}_{request.start_date}_{request.end_date}"
        if not request.force_refresh and cache_key in self._cache:
            return self._cache[cache_key]
        
        source_results = {}
        for name, source in self.sources.items():
            result = source.fetch_with_result(request.latitude, request.longitude, request.start_date, request.end_date)
            if result.success and result.records:
                source_results[name] = result.records
        
        if not source_results:
            return WeatherResponse(
                request_id=cache_key, location_id=request.location_id,
                status=ValidationStatus.BLOCKED, confidence=0.0, errors=["No sources available"]
            )
        
        consensus_records, provenance = self.consensus_engine.compute_consensus(source_results, self.trust_scores)
        
        dataset = WeatherDataset(
            location_id=request.location_id, latitude=request.latitude, longitude=request.longitude,
            start_date=request.start_date, end_date=request.end_date, records=consensus_records
        )
        
        response = WeatherResponse(
            request_id=cache_key, location_id=request.location_id, status=provenance.validation_status,
            confidence=provenance.consensus_confidence, dataset=dataset, provenance=provenance
        )
        self._cache[cache_key] = response
        return response
    
    def get_status(self, location_id: str) -> Optional[WeatherProvenance]:
        for r in self._cache.values():
            if r.location_id == location_id and r.provenance:
                return r.provenance
        return None
