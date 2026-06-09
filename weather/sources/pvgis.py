
import numpy as np
from datetime import datetime, timedelta
from typing import List
from .base import BaseWeatherSource
from ..schemas import WeatherRecord, QualityFlag, SourceName


class PVGISSolarSource(BaseWeatherSource):
    def _get_source_name(self) -> SourceName:
        return SourceName.PVGIS
    
    def fetch(self, latitude: float, longitude: float,
              start_date: datetime, end_date: datetime) -> List[WeatherRecord]:
        records = []
        current = start_date
        while current <= end_date:
            doy = current.timetuple().tm_yday
            hour = current.hour
            declination = 23.45 * np.sin(2 * np.pi * (doy - 81) / 365)
            lat_rad = np.radians(latitude)
            dec_rad = np.radians(declination)
            hour_angle = np.radians(15 * (hour - 12))
            sin_elev = np.sin(lat_rad) * np.sin(dec_rad) + np.cos(lat_rad) * np.cos(dec_rad) * np.cos(hour_angle)
            elev = np.degrees(np.arcsin(max(-1, min(1, sin_elev))))
            if elev > 0:
                ghi = 1000 * np.sin(np.radians(elev)) * (0.7 + 0.2 * abs(np.sin(np.radians(latitude))))
                dni = ghi * 0.85
                dhi = ghi * 0.15
                temp = 25 + 15 * np.sin(np.radians(elev))
                wind = 3 + 2 * np.random.random()
            else:
                ghi = dni = dhi = 0
                temp = 15
                wind = 2
            records.append(WeatherRecord(
                timestamp=current, ghi=float(ghi), dni=float(dni), dhi=float(dhi),
                temp_air=float(temp), wind_speed=float(wind), quality=QualityFlag.GOOD
            ))
            current += timedelta(hours=1)
        return records
