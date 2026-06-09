"""
Main weather ingestion pipeline orchestrator.
Handles async fetching, validation, and consensus.
"""

import asyncio
import hashlib
import json
from datetime import datetime
from typing import List, Dict, Optional, Any
from enum import Enum
from dataclasses import dataclass, field

from ..schemas import WeatherDataset, WeatherProvenance, ValidationStatus, QualityFlag
from ..sources.pvgis import PVGISSolarSource
from ..sources.nsrdb import NSRDBSource
from ..validation.physics import PhysicsValidator
from ..consensus.engine import ConsensusEngine


class PipelineStatus(Enum):
    IDLE = "IDLE"
    FETCHING = "FETCHING"
    VALIDATING = "VALIDATING"
    CONSENSUS = "CONSENSUS"
    COMPLETE = "COMPLETE"
    FAILED = "FAILED"


@dataclass
class PipelineState:
    """State of the weather pipeline for a location."""
    location_id: str
    status: PipelineStatus
    primary_complete: bool = False
    background_complete: bool = False
    consensus_confidence: float = 0.0
    validation_status: ValidationStatus = ValidationStatus.PENDING
    error_message: Optional[str] = None
    progress_percent: float = 0.0


class WeatherPipeline:
    """Main orchestrator for weather data ingestion."""
    
    def __init__(self):
        self.sources = {
            "PVGIS": PVGISSolarSource(),
            "NSRDB": NSRDBSource(),
        }
        self.validator = PhysicsValidator()
        self.consensus_engine = ConsensusEngine()
        self._active_pipelines: Dict[str, PipelineState] = {}
    
    def request_weather(
        self,
        location_id: str,
        latitude: float,
        longitude: float,
        start_date: datetime,
        end_date: datetime,
        user_tier: str = "free"
    ) -> PipelineState:
        """Initiate weather fetch (returns immediately with status)."""
        
        state = PipelineState(
            location_id=location_id,
            status=PipelineStatus.FETCHING,
            progress_percent=10
        )
        self._active_pipelines[location_id] = state
        
        # Start async processing
        asyncio.create_task(
            self._process_weather(
                location_id, latitude, longitude,
                start_date, end_date, user_tier
            )
        )
        
        return state
    
    async def _process_weather(
        self,
        location_id: str,
        latitude: float,
        longitude: float,
        start_date: datetime,
        end_date: datetime,
        user_tier: str
    ):
        """Background async processing."""
        
        state = self._active_pipelines.get(location_id)
        
        try:
            # Phase A: Primary source (blocking for user)
            state.status = PipelineStatus.FETCHING
            state.progress_percent = 20
            
            primary_source = self.sources["PVGIS"]
            primary_result = primary_source.fetch(
                latitude, longitude, start_date, end_date
            )
            
            if not primary_result.success:
                state.status = PipelineStatus.FAILED
                state.error_message = primary_result.error_message
                return
            
            state.primary_complete = True
            state.progress_percent = 50
            state.status = PipelineStatus.VALIDATING
            
            # Validate primary data
            validation_results, availability = self.validator.validate_timeseries(
                primary_result.records
            )
            
            corrected_records = self.validator.interpolate_invalid(validation_results)
            
            # Phase B: Background sources
            state.status = PipelineStatus.FETCHING
            state.progress_percent = 60
            
            background_results = {}
            for name, source in self.sources.items():
                if name != "PVGIS" and source.can_fetch(latitude, longitude):
                    result = source.fetch(latitude, longitude, start_date, end_date)
                    if result.success:
                        # Validate background source
                        bg_validated, _ = self.validator.validate_timeseries(result.records)
                        bg_corrected = self.validator.interpolate_invalid(bg_validated)
                        background_results[name] = bg_corrected
            
            state.progress_percent = 80
            state.status = PipelineStatus.CONSENSUS
            
            # Phase C: Cross-validation
            trust_scores = {
                "PVGIS": 0.88,
                "NSRDB": 0.92,
            }
            
            # Build source values per timestamp
            all_sources = {"PVGIS": corrected_records}
            all_sources.update(background_results)
            
            consensus_results = []
            for i, primary_record in enumerate(corrected_records):
                source_values = {"PVGIS": {
                    'ghi': primary_record.ghi,
                    'dni': primary_record.dni,
                    'dhi': primary_record.dhi
                }}
                
                for src_name, src_records in background_results.items():
                    if i < len(src_records):
                        source_values[src_name] = {
                            'ghi': src_records[i].ghi,
                            'dni': src_records[i].dni,
                            'dhi': src_records[i].dhi
                        }
                
                consensus = self.consensus_engine.process_timestamp(
                    source_values,
                    trust_scores,
                    primary_record.timestamp.isoformat()
                )
                consensus_results.append(consensus)
            
            # Determine final validation status
            final_status = self.consensus_engine.determine_validation_status(consensus_results)
            
            # Create provenance
            provenance = WeatherProvenance(
                sources_used=list(set([r.sources_used[0] if r.sources_used else "PVGIS" for r in consensus_results[:5]])),
                consensus_confidence=sum(r.confidence for r in consensus_results) / len(consensus_results),
                validation_status=final_status,
                primary_source="PVGIS",
                cross_validated_at=datetime.now(),
                raw_data_hashes={},
                consensus_algorithm_version="1.0.0",
                validation_notes=[f"Source agreement: {len(r.sources_used)} sources" for r in consensus_results[:3]]
            )
            
            # Create final dataset
            dataset = WeatherDataset(
                location_id=location_id,
                latitude=latitude,
                longitude=longitude,
                elevation=0,
                timezone="UTC",
                start_date=start_date,
                end_date=end_date,
                interval_minutes=60,
                records=corrected_records,
                provenance=provenance
            )
            
            # Store result (in production, save to database)
            state.status = PipelineStatus.COMPLETE
            state.progress_percent = 100
            state.consensus_confidence = provenance.consensus_confidence
            state.validation_status = final_status
            
            # Trigger alert if low confidence
            if final_status in [ValidationStatus.DEGRADED, ValidationStatus.CONFLICT]:
                await self._send_alert(location_id, final_status, provenance.consensus_confidence)
            
        except Exception as e:
            state.status = PipelineStatus.FAILED
            state.error_message = str(e)
    
    async def _send_alert(self, location_id: str, status: ValidationStatus, confidence: float):
        """Send alert for low confidence weather data."""
        # In production: send email, in-app notification, webhook
        print(f"⚠️ ALERT: Weather data for {location_id} has {status.value} status (confidence: {confidence:.1%})")
    
    def get_status(self, location_id: str) -> Optional[PipelineState]:
        """Get current pipeline status."""
        return self._active_pipelines.get(location_id)
    
    def can_proceed_to_finance(self, location_id: str) -> bool:
        """Check if weather data is reliable enough for finance calculations."""
        state = self.get_status(location_id)
        if not state:
            return False
        
        return state.validation_status in [
            ValidationStatus.CONFIDENT,
            ValidationStatus.DEGRADED  # Allowed with warning
        ]
