"""
NSRDB (National Solar Radiation Database) source fetcher.
Free source from NREL, best for USA.
"""

import requests
from datetime import datetime
from typing import List, Dict, Optional

from .base import BaseWeatherSource, FetchResult
from ..schemas import WeatherRecord, QualityFlag


class NSRDBSource(BaseWeatherSource):
    """NSRDB API fetcher."""
    
    def _setup(self):
        self.base_url = "https://developer.nrel.gov/api/nsrdb/v2/solar/psm3-download.csv"
        self.name = "NSRDB"
        # Note: Requires API key for production
        self.api_key = os.environ.get("NSRDB_API_KEY", "DEMO_KEY")
    
    def fetch(
        self,
        latitude: float,
        longitude: float,
        start_date: datetime,
        end_date: datetime,
        **kwargs
    ) -> FetchResult:
        """Fetch data from NSRDB."""
        import time
        start_time = time.time()
        
        try:
            # NSRDB API requires year-by-year for full range
            all_records = []
            
            for year in range(start_date.year, end_date.year + 1):
                params = {
                    "api_key": self.api_key,
                    "lat": latitude,
                    "lon": longitude,
                    "year": year,
                    "interval": 30,  # 30-minute
                    "attributes": "ghi,dni,dhi,air_temperature,wind_speed",
                    "leap_day": "false",
                    "utc": "false"
                }
                
                response = requests.get(
                    f"{self.base_url}",
                    params=params,
                    timeout=45
                )
                
                if response.status_code == 200:
                    # Parse CSV response
                    import pandas as pd
                    from io import StringIO
                    df = pd.read_csv(StringIO(response.text), skiprows=2)
                    
                    for _, row in df.iterrows():
                        record = self.normalize_record(row.to_dict())
                        if start_date <= record.timestamp <= end_date:
                            all_records.append(record)
            
            fetch_duration = time.time() - start_time
            
            return FetchResult(
                source_name=self.name,
                success=len(all_records) > 0,
                records=all_records,
                fetch_duration_seconds=fetch_duration
            )
            
        except Exception as e:
            return FetchResult(
                source_name=self.name,
                success=False,
                records=[],
                error_message=str(e)
            )
    
    def normalize_record(self, raw: Dict) -> WeatherRecord:
        """Convert NSRDB to canonical format."""
        timestamp_str = f"{raw.get('Year', 2000)}-{raw.get('Month', 1):02d}-{raw.get('Day', 1):02d} {raw.get('Hour', 0):02d}:{raw.get('Minute', 0):02d}"
        
        try:
            timestamp = datetime.strptime(timestamp_str, "%Y-%m-%d %H:%M")
        except:
            timestamp = datetime.now()
        
        return WeatherRecord(
            timestamp=timestamp,
            ghi=float(raw.get("GHI", 0)),
            dni=float(raw.get("DNI", 0)),
            dhi=float(raw.get("DHI", 0)),
            temp_air=float(raw.get("AirTemperature", 0)),
            wind_speed=float(raw.get("WindSpeed", 0)),
            quality_flag=QualityFlag.HIGH_CONFIDENCE,
            source_contributions={"NSRDB": float(raw.get("GHI", 0))}
        )
    
    def can_fetch(self, latitude: float, longitude: float) -> bool:
        """NSRDB primarily covers USA."""
        # Simplified: between 24°N and 50°N, 125°W and 65°W
        return (24 <= latitude <= 50) and (-125 <= longitude <= -65)
