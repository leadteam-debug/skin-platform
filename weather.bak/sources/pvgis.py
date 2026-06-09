"""
PVGIS weather source fetcher.
Free source from European Commission, good for Europe/Africa/Asia.
"""

import requests
import pandas as pd
from datetime import datetime
from typing import List, Dict, Optional
from io import StringIO

from .base import BaseWeatherSource, FetchResult
from ..schemas import WeatherRecord, QualityFlag


class PVGISSolarSource(BaseWeatherSource):
    """PVGIS (Photovoltaic Geographical Information System) fetcher."""
    
    def _setup(self):
        self.base_url = "https://re.jrc.ec.europa.eu/api/v5_2/"
        self.name = "PVGIS"
        
    def fetch(
        self,
        latitude: float,
        longitude: float,
        start_date: datetime,
        end_date: datetime,
        **kwargs
    ) -> FetchResult:
        """Fetch hourly data from PVGIS."""
        import time
        start_time = time.time()
        
        try:
            # PVGIS API parameters
            params = {
                "lat": latitude,
                "lon": longitude,
                "startyear": start_date.year,
                "endyear": end_date.year,
                "outputformat": "csv",
                "angle": kwargs.get("tilt", 0),
                "aspect": kwargs.get("azimuth", 0),
                "pvcalculation": 0,  # Just weather, no PV
            }
            
            response = requests.get(
                f"{self.base_url}MRcalc",
                params=params,
                timeout=30
            )
            
            if response.status_code != 200:
                return FetchResult(
                    source_name=self.name,
                    success=False,
                    records=[],
                    error_message=f"HTTP {response.status_code}: {response.text[:100]}"
                )
            
            # Parse CSV response
            df = pd.read_csv(StringIO(response.text), skiprows=3)
            
            # Normalize records
            records = []
            for _, row in df.iterrows():
                record = self.normalize_record(row.to_dict())
                records.append(record)
            
            fetch_duration = time.time() - start_time
            
            return FetchResult(
                source_name=self.name,
                success=True,
                records=records,
                fetch_duration_seconds=fetch_duration,
                raw_data_hash=self._compute_hash(response.text)
            )
            
        except Exception as e:
            return FetchResult(
                source_name=self.name,
                success=False,
                records=[],
                error_message=str(e)
            )
    
    def normalize_record(self, raw: Dict) -> WeatherRecord:
        """Convert PVGIS CSV row to canonical WeatherRecord."""
        # PVGIS columns typically: time, GHI, DNI, DHI, T2m, WS10m
        timestamp = datetime.strptime(raw.get("time", ""), "%Y%m%d:%H%M")
        
        return WeatherRecord(
            timestamp=timestamp,
            ghi=float(raw.get("GHI", 0)),
            dni=float(raw.get("DNI", 0)),
            dhi=float(raw.get("DHI", 0)),
            temp_air=float(raw.get("T2m", 0)),
            wind_speed=float(raw.get("WS10m", 0)),
            quality_flag=QualityFlag.HIGH_CONFIDENCE,
            source_contributions={"PVGIS": float(raw.get("GHI", 0))}
        )
    
    def _compute_hash(self, content: str) -> str:
        """Compute SHA256 hash of raw response."""
        import hashlib
        return hashlib.sha256(content.encode()).hexdigest()[:16]
