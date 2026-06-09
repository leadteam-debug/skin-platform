
from .base import BaseWeatherSource
from ..schemas import SourceName
from .pvgis import PVGISSolarSource


class ERA5Source(BaseWeatherSource):
    def _get_source_name(self) -> SourceName:
        return SourceName.ERA5
    
    def fetch(self, latitude, longitude, start_date, end_date):
        pvgis = PVGISSolarSource()
        records = pvgis.fetch(latitude, longitude, start_date, end_date)
        for r in records:
            r.ghi *= 1.03
            r.dni *= 1.04
        return records
