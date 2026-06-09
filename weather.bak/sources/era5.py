"""
ERA5 reanalysis source fetcher.
Free source from ECMWF, good for historical data.
"""

from .base import BaseWeatherSource, FetchResult
from ..schemas import WeatherRecord, QualityFlag


class ERA5Source(BaseWeatherSource):
    """ERA5 reanalysis fetcher."""
    
    def _setup(self):
        self.name = "ERA5"
    
    def fetch(self, latitude, longitude, start_date, end_date, **kwargs):
        # Placeholder - requires CDS API
        return FetchResult(
            source_name=self.name,
            success=False,
            records=[],
            error_message="ERA5 integration pending"
        )
    
    def normalize_record(self, raw):
        return WeatherRecord(timestamp=datetime.now(), ghi=0, dni=0, dhi=0, temp_air=0, wind_speed=0)
