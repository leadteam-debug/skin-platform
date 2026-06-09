
from .base import BaseWeatherSource
from ..schemas import SourceName
from .pvgis import PVGISSolarSource


class NSRDBSource(BaseWeatherSource):
    def _get_source_name(self) -> SourceName:
        return SourceName.NSRDB
    
    def fetch(self, latitude, longitude, start_date, end_date):
        pvgis = PVGISSolarSource()
        records = pvgis.fetch(latitude, longitude, start_date, end_date)
        for r in records:
            r.ghi *= 0.97
            r.dni *= 0.96
        return records
