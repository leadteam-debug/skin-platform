
import statistics
from typing import Dict, List, Tuple
from ..schemas import WeatherRecord, SourceName, QualityFlag, WeatherProvenance, ValidationStatus


class ConsensusEngine:
    @staticmethod
    def compute_consensus(source_results: Dict[SourceName, List[WeatherRecord]],
                          trust_scores: Dict[SourceName, float]) -> Tuple[List[WeatherRecord], WeatherProvenance]:
        if not source_results:
            return [], WeatherProvenance(validation_status=ValidationStatus.BLOCKED)
        
        sources_used = list(source_results.keys())
        min_length = min(len(r) for r in source_results.values())
        consensus_records = []
        
        for i in range(min_length):
            ghi_values = {s: source_results[s][i].ghi for s in sources_used}
            consensus_ghi, confidence = ConsensusEngine._weighted_consensus(ghi_values, trust_scores)
            record = list(source_results.values())[0][i]
            consensus_records.append(WeatherRecord(
                timestamp=record.timestamp, ghi=consensus_ghi,
                dni=record.dni, dhi=record.dhi, temp_air=record.temp_air,
                wind_speed=record.wind_speed,
                quality=QualityFlag.GOOD if confidence > 0.85 else QualityFlag.SUSPECT
            ))
        
        provenance = WeatherProvenance(
            validation_status=ValidationStatus.CONFIDENT,
            consensus_confidence=0.95,
            sources_used=sources_used,
            validation_notes=[f"Consensus from {len(sources_used)} sources"]
        )
        return consensus_records, provenance
    
    @staticmethod
    def _weighted_consensus(values: Dict[SourceName, float], weights: Dict[SourceName, float]) -> Tuple[float, float]:
        if not values:
            return 0.0, 0.0
        weighted = []
        for s, v in values.items():
            w = weights.get(s, 0.5)
            weighted.extend([v] * int(w * 100))
        consensus = statistics.median(weighted) if weighted else 0
        deviations = [abs(v - consensus) / (consensus + 0.01) for v in values.values()]
        confidence = max(0, min(1, 1 - statistics.mean(deviations)))
        return consensus, confidence
