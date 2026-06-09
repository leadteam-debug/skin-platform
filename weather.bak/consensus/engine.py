"""
Cross-source consensus engine with outlier detection.
"""

import numpy as np
from typing import Dict, List, Tuple, Any
from dataclasses import dataclass
from collections import defaultdict

from ..schemas import WeatherRecord, ValidationStatus, QualityFlag


@dataclass
class ConsensusResult:
    """Result of consensus calculation for a timestamp."""
    timestamp: str
    consensus_ghi: float
    consensus_dni: float
    consensus_dhi: float
    confidence: float  # 0-1
    sources_used: List[str]
    outliers_rejected: Dict[str, float]  # source -> z-score
    quality_flag: QualityFlag
    requires_review: bool


class ConsensusEngine:
    """Compute weighted consensus across multiple weather sources."""
    
    def __init__(self, outlier_threshold: float = 3.5):
        """
        Args:
            outlier_threshold: Modified Z-score threshold for outlier detection
        """
        self.outlier_threshold = outlier_threshold
    
    def compute_weighted_median(self, values_by_source: Dict[str, float], trust_scores: Dict[str, float]) -> float:
        """Compute weighted median (robust to outliers)."""
        weighted_values = []
        for source, value in values_by_source.items():
            weight = int(trust_scores.get(source, 0.8) * 100)
            weighted_values.extend([value] * weight)
        
        weighted_values.sort()
        n = len(weighted_values)
        
        if n == 0:
            return 0
        elif n % 2 == 0:
            return (weighted_values[n//2 - 1] + weighted_values[n//2]) / 2
        else:
            return weighted_values[n//2]
    
    def median_absolute_deviation(self, values: List[float]) -> float:
        """Calculate Median Absolute Deviation."""
        median = np.median(values)
        abs_devs = [abs(v - median) for v in values]
        return np.median(abs_devs)
    
    def detect_outliers(
        self,
        values_by_source: Dict[str, float],
        consensus: float
    ) -> Dict[str, float]:
        """Detect outliers using Modified Z-Score."""
        values = list(values_by_source.values())
        
        if len(values) < 3:
            return {}  # Need at least 3 sources for reliable outlier detection
        
        mad = self.median_absolute_deviation(values)
        
        if mad == 0:
            return {}  # All values identical
        
        outliers = {}
        for source, value in values_by_source.items():
            z_score = 0.6745 * (value - consensus) / mad
            if abs(z_score) > self.outlier_threshold:
                outliers[source] = z_score
        
        return outliers
    
    def compute_confidence(
        self,
        valid_values: List[float],
        consensus: float,
        num_sources: int,
        num_outliers: int
    ) -> float:
        """Compute confidence score based on source agreement."""
        if not valid_values:
            return 0.0
        
        # Coefficient of variation (lower = better agreement)
        cv = np.std(valid_values) / np.mean(valid_values) if np.mean(valid_values) > 0 else 1.0
        
        # Base confidence from CV
        if cv < 0.02:  # <2% variation
            base_confidence = 0.99
        elif cv < 0.05:  # <5% variation
            base_confidence = 0.95
        elif cv < 0.10:  # <10% variation
            base_confidence = 0.85
        else:
            base_confidence = 0.70
        
        # Penalty for rejected outliers
        outlier_penalty = num_outliers / max(num_sources, 1) * 0.1
        
        # Bonus for more sources
        source_bonus = min((num_sources - 1) * 0.02, 0.10) if num_sources > 1 else 0
        
        confidence = base_confidence - outlier_penalty + source_bonus
        return max(0.0, min(1.0, confidence))
    
    def process_timestamp(
        self,
        source_values: Dict[str, Dict[str, float]],
        trust_scores: Dict[str, float],
        timestamp: str
    ) -> ConsensusResult:
        """Process a single timestamp across sources."""
        
        # Extract GHI values
        ghi_values = {}
        for source, values in source_values.items():
            if 'ghi' in values and values['ghi'] is not None:
                ghi_values[source] = values['ghi']
        
        if not ghi_values:
            return ConsensusResult(
                timestamp=timestamp,
                consensus_ghi=0,
                consensus_dni=0,
                consensus_dhi=0,
                confidence=0.0,
                sources_used=[],
                outliers_rejected={},
                quality_flag=QualityFlag.PHYSICS_FAIL,
                requires_review=True
            )
        
        # Step 1: Compute initial consensus (unweighted median)
        initial_consensus = np.median(list(ghi_values.values()))
        
        # Step 2: Detect outliers
        outliers = self.detect_outliers(ghi_values, initial_consensus)
        
        # Step 3: Filter outliers
        valid_sources = {k: v for k, v in ghi_values.items() if k not in outliers}
        
        # Step 4: Compute weighted consensus
        consensus = self.compute_weighted_median(valid_sources, trust_scores)
        
        # Step 5: Compute confidence
        confidence = self.compute_confidence(
            list(valid_sources.values()),
            consensus,
            len(ghi_values),
            len(outliers)
        )
        
        # Determine quality flag and review requirement
        if confidence >= 0.95:
            quality_flag = QualityFlag.HIGH_CONFIDENCE
            requires_review = False
        elif confidence >= 0.85:
            quality_flag = QualityFlag.MEDIUM_CONFIDENCE
            requires_review = False
        elif confidence >= 0.70:
            quality_flag = QualityFlag.LOW_CONFIDENCE
            requires_review = True
        else:
            quality_flag = QualityFlag.OUTLIER_DETECTED
            requires_review = True
        
        # Also compute DNI and DHI consensus if available
        dni_consensus = self._consensus_for_field(source_values, 'dni', trust_scores, outliers)
        dhi_consensus = self._consensus_for_field(source_values, 'dhi', trust_scores, outliers)
        
        return ConsensusResult(
            timestamp=timestamp,
            consensus_ghi=consensus,
            consensus_dni=dni_consensus,
            consensus_dhi=dhi_consensus,
            confidence=confidence,
            sources_used=list(valid_sources.keys()),
            outliers_rejected=outliers,
            quality_flag=quality_flag,
            requires_review=requires_review
        )
    
    def _consensus_for_field(
        self,
        source_values: Dict[str, Dict[str, float]],
        field: str,
        trust_scores: Dict[str, float],
        outliers: Dict[str, float]
    ) -> float:
        """Compute consensus for a specific field."""
        values = {}
        for source, data in source_values.items():
            if source not in outliers and field in data and data[field] is not None:
                values[source] = data[field]
        
        if not values:
            return 0.0
        
        return self.compute_weighted_median(values, trust_scores)
    
    def determine_validation_status(
        self,
        consensus_results: List[ConsensusResult]
    ) -> ValidationStatus:
        """Determine overall dataset validation status."""
        if not consensus_results:
            return ValidationStatus.BLOCKED
        
        # Count issues
        low_confidence = sum(1 for r in consensus_results if r.confidence < 0.70)
        requires_review = sum(1 for r in consensus_results if r.requires_review)
        total = len(consensus_results)
        
        if low_confidence / total > 0.20:  # >20% low confidence
            return ValidationStatus.CONFLICT
        elif requires_review / total > 0.10:  # >10% need review
            return ValidationStatus.DEGRADED
        elif any(r.quality_flag == QualityFlag.PHYSICS_FAIL for r in consensus_results):
            return ValidationStatus.BLOCKED
        elif len(consensus_results[0].sources_used) <= 1:
            return ValidationStatus.DEGRADED
        else:
            return ValidationStatus.CONFIDENT
